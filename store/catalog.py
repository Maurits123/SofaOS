"""Application catalogue and user-scoped Flatpak operations."""
from dataclasses import dataclass
import subprocess

from flathub import REPO, check_remote, user_repo


@dataclass(frozen=True)
class App:
    name: str
    package: str
    category: str
    description: str
    color: str
    symbol: str


APPS = (
    App("Jellyfin", "org.jellyfin.JellyfinDesktop", "Media",
        "Bring movies and shows from your own Jellyfin server to the big screen.", "#8556e4", "play"),
    App("Firefox", "org.mozilla.firefox", "Browser",
        "Browse the web from the couch. Keep a keyboard and pointer nearby.", "#db5346", "globe"),
    App("Kasts", "org.kde.kasts", "Podcasts",
        "Follow podcasts and listen to your queue across devices.", "#188881", "sound"),
    App("VLC", "org.videolan.VLC", "Video",
        "Play local video files, music and network streams.", "#d38026", "film"),
    App("Weather", "org.kde.kweather", "Forecast",
        "Check the forecast before you head outside.", "#326ac5", "sun"),
    App("KPatience", "org.kde.kpat", "Games",
        "Settle in for a round of solitaire. A mouse is recommended.", "#b64679", "cards"),
    App("Maps", "org.gnome.Maps", "Travel",
        "Explore the world with OpenStreetMap. Best with a pointer.", "#218655", "map"),
    App("Clock", "org.kde.kclock", "Utilities",
        "Set alarms and timers or check the time around the world.", "#5260ab", "clock"),
)
BY_ID = {app.package: app for app in APPS}


class Flatpak:
    def __init__(self, executable="flatpak"):
        self.exe = executable

    def command(self, action, *args):
        return [self.exe, action, "--user", *args]

    def _call(self, action, *args):
        result = subprocess.run(self.command(action, *args), text=True, capture_output=True,
                                timeout=1800, stdin=subprocess.DEVNULL)
        if result.returncode:
            raise RuntimeError(result.stderr.strip() or result.stdout.strip() or "Flatpak failed.")
        return result.stdout

    def installed(self):
        return set(self._call("list", "--app", "--columns=application").splitlines()) & BY_ID.keys()

    def ensure_remote(self):
        self._call("remote-add", "--if-not-exists", "flathub", REPO)
        check_remote(user_repo())

    def apply(self, action, package):
        if package not in BY_ID or action not in ("install", "remove", "update"):
            raise ValueError("Unknown app or operation")
        if action == "install":
            self.ensure_remote()
            self._call("install", "--noninteractive", "-y", "--app", "flathub", package)
        else:
            self._call("uninstall" if action == "remove" else "update",
                       "--noninteractive", "-y", "--app", package)
        return self.installed()

    def launch(self, package, *args):
        if package not in BY_ID:
            raise ValueError("Unknown app")
        return subprocess.Popen(self.command("run", package, *args), start_new_session=True)


class Preview:
    """Ephemeral simulation, including for Linux when explicitly requested."""
    def __init__(self):
        self.apps = {APPS[3].package}

    def installed(self):
        return self.apps.copy()

    def apply(self, action, package):
        if package not in BY_ID or action not in ("install", "remove", "update"):
            raise ValueError("Unknown app or operation")
        if action == "install":
            self.apps.add(package)
        if action == "remove":
            self.apps.discard(package)
        return self.installed()
