import os
from pathlib import Path
import sys
import time
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "store"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtTest import QTest
from home import QApplication, Home, KEY, Preview, WEB


class HomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = QApplication.instance() or QApplication([])

    def setUp(self):
        self.home = Home(Preview())
        self.home.show()

    def tearDown(self):
        self.home.close()

    def press(self, *keys):
        for key in keys:
            QTest.keyClick(self.home, getattr(KEY, "Key_" + key))
        self.assertFalse(self.home.grab().isNull())

    def test_grid_and_exit_confirmation(self):
        self.press("Left", "Up", "Down", "Right", "Right", "Right", "Right")
        self.assertEqual(self.home.selected, 7)
        self.press("Select", "Return")
        self.assertTrue(self.home.isVisible())
        self.press("Back", "Right", "Backspace")
        self.assertFalse(self.home.panel)
        self.press("Escape", "Right", "Enter")
        self.assertFalse(self.home.isVisible())

    def test_native_first_and_explicit_web_fallback(self):
        self.home.backend = Mock()
        self.home.preview = False
        for index, (service, url) in enumerate(WEB.items()):
            self.home.selected = index
            self.press("Return")
            self.assertEqual(self.home.panel, service)
            self.assertEqual(self.home.options()[self.home.choice], "Back")
            self.press("Return")
            self.home.backend.launch.assert_not_called()
            self.press("Return", "Right", "Return")
            self.home.backend.launch.assert_called_once_with("org.mozilla.firefox", "--new-window", url)
            self.home.backend.reset_mock()

    def test_settings_and_store_return(self):
        self.press("Down", "Right", "Right", "Select")
        self.assertEqual(self.home.panel, "Settings")
        self.press("Right", "Return")
        store = self.home.store
        self.assertIs(store.backend, self.home.backend)
        deadline = time.monotonic() + 5
        while store.job and time.monotonic() < deadline:
            QTest.qWait(10)
        self.assertIsNone(store.job)
        QTest.keyClick(store, KEY.Key_Escape)
        self.assertFalse(store.isVisible())
        self.assertTrue(self.home.isVisible())

    def test_preview_does_not_launch(self):
        with patch("catalog.subprocess.Popen") as launch:
            self.press("Return", "Right", "Return")
            self.assertIn("Preview", self.home.notice)
            self.press("Down", "Return")
            launch.assert_not_called()
