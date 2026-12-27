"""Fail closed if the viewer's Flathub remote or signing key was changed."""
from configparser import ConfigParser
import os
from pathlib import Path
import subprocess
import tempfile

URL = "https://dl.flathub.org/repo/"
REPO = URL + "flathub.flatpakrepo"
FINGERPRINT = "6E5C05D979C76DAF93C081354184DD4D907A7CAE"


def user_repo():
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    return Path(os.environ.get("FLATPAK_USER_DIR") or data / "flatpak") / "repo"


def check_remote(repo):
    config = ConfigParser(interpolation=None, delimiters=("=",))
    with (repo / "config").open(encoding="utf-8") as file:
        config.read_file(file)
    section = 'remote "flathub"'
    if not config.has_section(section):
        raise RuntimeError("Missing user Flathub remote")
    remote = config[section]
    if (remote.get("url") not in (URL, URL.rstrip("/"))
            or remote.get("gpg-verify") != "true"
            or remote.get("gpg-verify-summary") != "true"
            or remote.get("gpgkeypath") or remote.get("metalink")
            or remote.get("tls-permissive", "false") != "false"
            or remote.get("xa.disable", "false") != "false"):
        raise RuntimeError("Check Flathub URL and signature verification settings")
    with tempfile.TemporaryDirectory() as home:
        result = subprocess.run(
            ["gpg", "--no-options", "--homedir", home, "--batch", "--with-colons",
             "--show-keys", str(repo / "flathub.trustedkeys.gpg")],
            capture_output=True, text=True, timeout=20)
    records = [line.split(":") for line in result.stdout.splitlines()]
    primary = [records[i + 1][9] for i, row in enumerate(records[:-1])
               if row[0] == "pub" and records[i + 1][0] == "fpr"]
    if result.returncode or primary != [FINGERPRINT]:
        raise RuntimeError("Check the Flathub signing key")
