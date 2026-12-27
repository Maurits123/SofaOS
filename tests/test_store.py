import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "store"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtTest import QTest
from catalog import APPS, BY_ID, Flatpak, Preview, REPO
from sofa import Store, QApplication, KEY


class BackendTests(unittest.TestCase):
    def test_catalog_uniqueness(self):
        self.assertEqual(len(APPS), len(BY_ID))
        self.assertEqual(len(APPS), 8)

    def test_rejects_unlisted_app(self):
        with self.assertRaises(ValueError):
            Flatpak().apply("install", "example.app")
        with self.assertRaises(ValueError):
            Flatpak().launch("--invalid")
        with self.assertRaises(ValueError):
            Flatpak().apply("erase", APPS[1].package)

    @patch("catalog.subprocess.run")
    @patch("catalog.check_remote")
    def test_user_scoped_commands(self, check, run):
        app = APPS[1].package
        run.return_value = subprocess.CompletedProcess([], 0, app + "\nother.app\n", "")
        backend = Flatpak()
        self.assertEqual(backend.apply("install", app), {app})
        check.assert_called_once()
        backend.apply("update", app)
        backend.apply("remove", app)
        commands = [x.args[0] for x in run.call_args_list]
        self.assertTrue(all(c[2] == "--user" for c in commands))
        self.assertEqual(commands[0][-2:], ["flathub", REPO])
        self.assertEqual(commands[1][-2:], ["flathub", app])
        self.assertEqual([c[1] for c in commands],
                         ["remote-add", "install", "list", "update", "list", "uninstall", "list"])

    @patch("catalog.subprocess.run")
    def test_failure_stops_install(self, run):
        run.return_value = subprocess.CompletedProcess([], 1, "", "network failure")
        with self.assertRaisesRegex(RuntimeError, "network failure"):
            Flatpak().apply("install", APPS[1].package)
        self.assertEqual(run.call_count, 1)

    @unittest.skipUnless(shutil.which("flatpak"), "Needs a Linux host with Flatpak")
    def test_real_flatpak_inventory(self):
        self.assertIsInstance(Flatpak().installed(), set)
        for operation in ("install", "uninstall", "update"):
            output = subprocess.check_output(["flatpak", operation, "--help"], text=True)
            for option in ("--app", "--noninteractive", "--user"):
                self.assertIn(option, output)


class RemoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = QApplication.instance() or QApplication([])

    def wait(self):
        limit = time.monotonic() + 5
        while self.ui.job and time.monotonic() < limit:
            QTest.qWait(10)
        self.assertIsNone(self.ui.job)

    def setUp(self):
        self.ui = Store(Preview())
        self.ui.show()
        self.wait()

    def tearDown(self):
        self.wait()
        self.ui.close()

    def keys(self, *keys):
        for key in keys:
            QTest.keyClick(self.ui, getattr(KEY, "Key_" + key))
            self.wait()
        self.assertFalse(self.ui.grab().isNull())

    def test_select_and_back(self):
        self.keys("Down", "Right", "Return")
        self.assertEqual(self.ui.selected, 5)
        self.assertTrue(self.ui.detail)
        self.keys("Backspace")
        self.assertFalse(self.ui.detail)

    def test_cancel_then_install_update_remove(self):
        package = self.ui.app.package
        self.keys("Return", "Return", "Return")
        self.assertNotIn(package, self.ui.installed)
        self.keys("Return", "Right", "Return")
        self.assertIn(package, self.ui.installed)
        self.keys("Right", "Return", "Right", "Return")
        self.assertIn("updated", self.ui.message)
        self.keys("Right", "Right", "Return", "Right", "Return")
        self.assertNotIn(package, self.ui.installed)

    def test_retry(self):
        with patch.object(self.ui.backend, "installed", side_effect=RuntimeError("offline")):
            self.keys("R", "Return")
            self.assertEqual(self.ui.options(), ["Retry"])
            self.assertIn("offline", self.ui.message)
        self.keys("Return")
        self.assertTrue(self.ui.ready)
