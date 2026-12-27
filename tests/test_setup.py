import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "store"))
from catalog import Flatpak, Preview
from flathub import FINGERPRINT, URL, check_remote, user_repo
from setup_apps import DEFAULTS, setup


class SetupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name)
        self.backend = Preview()
        self.backend.apps.clear()

    def test_boot_then_removal(self):
        setup(self.backend, self.state, self.fail)
        self.assertEqual(self.backend.apps, set(DEFAULTS))
        self.backend.apply("remove", DEFAULTS[1])
        with patch.object(self.backend, "installed", side_effect=AssertionError):
            setup(self.backend, self.state, self.fail)
        self.assertNotIn(DEFAULTS[1], self.backend.apps)

    def test_interrupted_attempt_and_bounded_retry(self):
        self.backend.apps.add(DEFAULTS[0])
        delays = []

        def reconnect(seconds):
            delays.append(seconds)
            if len(delays) == 5:
                self.backend.apply = normal

        normal = self.backend.apply
        with patch.object(self.backend, "apply", side_effect=RuntimeError("offline")):
            setup(self.backend, self.state, reconnect)
        self.assertEqual(delays, [15, 60, 300, 900, 900])
        self.assertEqual(self.backend.apps, set(DEFAULTS))
        self.assertIn("offline", (self.state / "setup.log").read_text())

    def test_resume_after_shutdown(self):
        normal = self.backend.apply
        def interrupted(action, app):
            if app == DEFAULTS[1]:
                raise KeyboardInterrupt
            return normal(action, app)
        with patch.object(self.backend, "apply", side_effect=interrupted):
            with self.assertRaises(KeyboardInterrupt):
                setup(self.backend, self.state)
        self.backend.apps.clear()
        setup(self.backend, self.state, self.fail)
        self.assertEqual(self.backend.apps, set(DEFAULTS[1:]))

    def test_reject_remote_before_install(self):
        with patch.object(Flatpak, "_call") as call, patch(
                "catalog.check_remote", side_effect=RuntimeError("unverified")):
            with self.assertRaisesRegex(RuntimeError, "unverified"):
                Flatpak().apply("install", DEFAULTS[0])
            self.assertEqual(call.call_count, 1)

    @patch("flathub.subprocess.run")
    def test_remote_policy(self, run):
        config = self.state / "config"
        good = ('[remote "flathub"]\nurl=' + URL +
                '\ngpg-verify=true\ngpg-verify-summary=true\n')
        for bad in (good.replace(URL, "https://example.org/repo/"),
                    good.replace("gpg-verify=true", "gpg-verify=false"),
                    good.replace("gpg-verify-summary=true", ""),
                    good + "gpgkeypath=/tmp/keys\n", good + "xa.disable=true\n"):
            with self.subTest(config=bad), self.assertRaises(RuntimeError):
                config.write_text(bad, encoding="utf-8")
                check_remote(self.state)
        run.assert_not_called()
        config.write_text(good, encoding="utf-8")
        key = "pub::::::::::\nfpr:::::::::" + FINGERPRINT + ":\n"
        for records in ("", key.replace(FINGERPRINT, "0"*40), key + key):
            with self.subTest(records=records), self.assertRaises(RuntimeError):
                run.return_value = subprocess.CompletedProcess([], 0, records, "")
                check_remote(self.state)
        run.return_value = subprocess.CompletedProcess([], 0, key, "")
        check_remote(self.state)

    @unittest.skipUnless(os.environ.get("SOFA_TEST_FLATHUB") == "1" and shutil.which("flatpak"),
                         "Opt in to networked Flathub metadata verification")
    def test_isolated_remote(self):
        with patch.dict(os.environ, {"FLATPAK_USER_DIR": str(self.state / "flatpak"),
                                     "XDG_DATA_HOME": str(self.state / "data"),
                                     "HOME": str(self.state)}):
            backend = Flatpak()
            backend.ensure_remote()
            for app in DEFAULTS:
                backend._call("remote-info", "flathub", app)
            print("Verified Flathub metadata for all three apps")
            subprocess.run(backend.command("remote-modify", "--no-gpg-verify", "flathub"),
                           check=True)
            with self.assertRaises(RuntimeError):
                check_remote(user_repo())
