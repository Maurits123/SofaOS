"""One-time app installation for the persistent viewer session."""
from configparser import Error as ConfigError
from datetime import datetime
import os
from pathlib import Path
import subprocess
import time

from catalog import BY_ID, Flatpak

DEFAULTS = ("org.mozilla.firefox", "org.jellyfin.JellyfinDesktop", "org.videolan.VLC")
DELAYS = (15, 60, 300, 900)
STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "sofaos"


def record(state, message):
    line = datetime.now().strftime("%H:%M:%S  ") + message
    print(line, flush=True)
    log = state / "setup.log"
    previous = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
    temp = state / "setup.tmp"
    temp.write_text("\n".join(previous[-39:] + [line]) + "\n", encoding="utf-8")
    temp.replace(log)


def setup(backend, state=STATE, sleep=time.sleep):
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    attempt = 0
    while True:
        pending = [app for app in DEFAULTS if not (state / app).exists()]
        if not pending:
            record(state, "Initial setup complete")
            return
        for app in pending:
            name = BY_ID[app].name
            try:
                if app not in backend.installed():
                    record(state, "Installing " + name)
                    if app not in backend.apply("install", app):
                        raise RuntimeError("Install not confirmed")
                # Never reconcile after success. Removing an app is a user choice.
                (state / app).touch()
                record(state, name + " ready")
            except (OSError, ConfigError, RuntimeError, subprocess.SubprocessError) as error:
                detail = " ".join(str(error).split())[:120]
                record(state, name + " failed. " + detail)
        if all((state / app).exists() for app in DEFAULTS):
            record(state, "Initial setup complete")
            return
        delay = DELAYS[min(attempt, len(DELAYS) - 1)]
        record(state, f"Retry in {delay} seconds")
        sleep(delay)
        attempt += 1


if __name__ == "__main__":
    setup(Flatpak())
