"""Offline LonghornSofaOS home screen. Open the existing store in the same session."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import sys
import subprocess
import tempfile

from PySide6.QtCore import QTimer, Qt, QRectF, QPointF
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QApplication, QFileDialog, QWidget
from tv_apps import import_project, installed

from catalog import Flatpak, Preview
from setup_apps import STATE
from sofa import Store, box, text, KEY, LEFT, CENTER
from sunset import CREAM, ORANGE, INK, landscape, polygon

TILES = ("Netflix", "YouTube TV", "Jellyfin", "VLC", "Firefox", "App Store", "Settings", "KDE")
TAGS = ("SAMSUNG TV", "SAMSUNG TV", "MEDIA SERVER", "VIDEO", "WEB BROWSER",
        "APPS", "STATUS + SETUP", "BIGSCREEN")
WEB = {"Netflix": "https://www.netflix.com/", "YouTube TV": "https://tv.youtube.com/"}
PACKAGES = {"Jellyfin": "org.jellyfin.JellyfinDesktop", "VLC": "org.videolan.VLC",
            "Firefox": "org.mozilla.firefox"}
BACK = (KEY.Key_Back, KEY.Key_Backspace, KEY.Key_Escape)
OK = (KEY.Key_Return, KEY.Key_Enter, KEY.Key_Select, KEY.Key_Space)
GOLD = "#ffad65"
MUTED = "#cebca9"
PANEL = "#282321"


def icon(p, index, x, y, color):
    p.save()
    p.translate(x, y)
    pen = QPen(QColor(color), 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
               Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    if index == 0:
        p.drawRoundedRect(-19, -13, 38, 25, 4, 4)
        p.drawLine(-9, 18, 9, 18)
        polygon(p, color, (-4, -7), (-4, 6), (6, 0))
    elif index == 1:
        p.drawRoundedRect(-14, -11, 28, 22, 5, 5)
        for side in (-1, 1):
            p.drawArc(-21, -21, 42, 42, (150 if side < 0 else -30)*16, 60*16)
        polygon(p, color, (-3, -6), (-3, 6), (6, 0))
    elif index == 2:
        for r in (20, 8):
            polygon(p, color if r == 20 else PANEL, (0, -r), (-r, r-4), (r, r-4))
    elif index == 3:
        p.drawLine(-19, 16, 19, 16)
        polygon(p, color, (-14, 11), (-10, 1), (10, 1), (14, 11))
        polygon(p, color, (-8, -3), (-3, -18), (3, -18), (8, -3))
    elif index == 4:
        p.drawEllipse(QPointF(), 17, 17)
        p.drawEllipse(QPointF(), 8, 17)
        p.drawLine(-17, 0, 17, 0)
    elif index == 5:
        for a in (-15, 3):
            for b in (-15, 3):
                p.drawRoundedRect(a, b, 12, 12, 2, 2)
    elif index == 6:
        for a, b in ((-10, 7), (0, -6), (10, 4)):
            p.drawLine(-16, a, 16, a)
            p.drawLine(b, a-3, b, a+3)
    else:
        p.drawRoundedRect(-16, -16, 24, 32, 2, 2)
        p.drawLine(-6, 0, 19, 0)
        p.drawLine(12, -7, 19, 0)
        p.drawLine(12, 7, 19, 0)
    p.restore()


class Home(QWidget):
    def __init__(self, backend):
        super().__init__()
        self.backend = backend
        self.preview = isinstance(backend, Preview)
        self.selected = self.choice = 0
        self.panel = self.notice = ""
        self.store = None
        self.temporary_apps = None
        self.library = None if self.preview else STATE / "tv-apps"
        self.apps = installed(self.library) if self.library else []
        self.app_index = 0
        self.setWindowTitle("LonghornSofaOS Home")
        self.resize(1152, 648)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update)
        self.timer.start(2000)

    def log(self):
        if self.preview:
            return ["Preview mode", "App changes last until you exit.", "No downloads on Windows."]
        if not Path("/etc/sofaos/persistent").exists():
            return ["Automatic setup is off.", "Live sessions discard changes at shutdown."]
        try:
            return (STATE / "setup.log").read_text(encoding="utf-8").splitlines()[-4:]
        except OSError:
            return ["Waiting for viewer setup…"]

    def options(self):
        if self.panel in WEB:
            return ("Back", "Open in Firefox")
        if self.panel == "Settings":
            return ("Back", "App Store", "TV apps", "Full screen" if not self.isFullScreen() else "Windowed")
        if self.panel == "TV apps":
            return ("Back", "Import folder", "Open") if self.apps else ("Back", "Import folder")
        if self.panel == "KDE":
            return ("Cancel", "Exit preview" if self.preview else "Return to KDE")
        return ("Back", "App Store")

    def open_store(self):
        self.notice = ""
        if self.store is None:
            self.store = Store(self.backend)
        else:
            self.store.detail = False
            self.store.confirm = ""
            self.store.refresh()
        self.store.showFullScreen() if self.isFullScreen() else self.store.show()
        self.store.raise_()
        self.store.activateWindow()

    def open_app(self, name, url=None):
        self.panel = ""
        if self.preview:
            self.notice = "Preview only   /   " + name + ("   " + url if url else " opens on Linux")
            return
        try:
            process = self.backend.launch(PACKAGES[name], *(["--new-window", url] if url else []))
        except OSError:
            self.panel = name
            return
        self.notice = "Starting " + name + "   /   Close the window or press Alt+F4 to return"
        def check():
            if process.poll() not in (0, None):
                self.notice = name + " could not start. Check Settings or App Store."
            self.update()
        QTimer.singleShot(2500, check)

    def import_tv_app(self):
        folder = QFileDialog.getExistingDirectory(self, "Select a trusted TV web app folder")
        if not folder:
            return
        if self.library is None:
            self.temporary_apps = tempfile.TemporaryDirectory()
            self.library = Path(self.temporary_apps.name)
            QApplication.instance().aboutToQuit.connect(self.temporary_apps.cleanup)
        try:
            self.apps.append(import_project(Path(folder), self.library))
        except (OSError, ValueError) as error:
            self.notice = str(error)
            return
        self.app_index = len(self.apps) - 1
        self.choice = 2
        self.notice = "Imported " + self.apps[self.app_index][0]

    def open_tv_app(self):
        name, entry = self.apps[self.app_index]
        root = entry.relative_to(self.library).parts[0]
        command = [sys.executable, str(Path(__file__).with_name("tv_player.py")),
                   str(self.library / root), str(entry)]
        if self.isFullScreen():
            command.append("--fullscreen")
        try:
            player = subprocess.Popen(command)
        except OSError as error:
            self.notice = str(error)
            return
        self.notice = name + "   /   Back or Escape to return"
        def check_player():
            if player.poll() is None:
                QTimer.singleShot(500, check_player)
            else:
                self.notice = "Could not open " + name if player.returncode else ""
                self.update()
        QTimer.singleShot(500, check_player)

    def toggle(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    def activate(self):
        if self.panel:
            action = self.options()[self.choice]
            panel, self.panel = self.panel, ""
            if action in ("TV apps", "Import folder", "Open"):
                self.panel = "TV apps"
                self.notice = ""
                if action == "TV apps":
                    self.choice = 0
                elif action == "Import folder":
                    self.import_tv_app()
                else:
                    self.open_tv_app()
                return
            if action == "Open in Firefox":
                self.open_app("Firefox", WEB[panel])
            elif action == "App Store":
                self.open_store()
            elif action in ("Return to KDE", "Exit preview"):
                self.close()
            elif action in ("Full screen", "Windowed"):
                self.toggle()
            return
        name = TILES[self.selected]
        self.choice = 0
        self.notice = ""
        if name == "App Store":
            self.open_store()
        elif name in PACKAGES:
            self.open_app(name)
        else:
            self.panel = name

    def keyPressEvent(self, event):
        key = event.key()
        if event.isAutoRepeat() and key in BACK + OK:
            return
        if key in BACK:
            self.panel, self.choice = (("", 0) if self.panel else ("KDE", 0))
            self.notice = ""
        elif key in OK:
            self.activate()
        elif key == KEY.Key_F11:
            self.toggle()
        elif self.panel:
            if self.panel == "TV apps" and self.apps and key in (KEY.Key_Up, KEY.Key_Down):
                step = 1 if key == KEY.Key_Down else -1
                self.app_index = (self.app_index + step) % len(self.apps)
                self.choice = 2
                self.notice = ""
            step = {KEY.Key_Right: 1, KEY.Key_Left: -1}.get(key, 0)
            self.choice = max(0, min(self.choice + step, len(self.options()) - 1))
        else:
            row, column = divmod(self.selected, 4)
            row += {KEY.Key_Down: 1, KEY.Key_Up: -1}.get(key, 0)
            column += {KEY.Key_Right: 1, KEY.Key_Left: -1}.get(key, 0)
            if row in range(2) and column in range(4):
                self.selected = row * 4 + column
                self.notice = ""
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#151312"))
        scale = min(self.width()/1280, self.height()/720)
        p.translate((self.width()-1280*scale)/2, (self.height()-720*scale)/2)
        p.scale(scale, scale)
        for i, height in enumerate((12, 23, 31, 20)):
            box(p, 50+i*8, 40-height/2, 5, height, 2, GOLD)
        text(p, 91, 13, 335, 52, "LonghornSofaOS", 29, CREAM, True)
        mode = "PREVIEW" if self.preview else "HOME"
        text(p, 345, 15, 220, 52, "/   " + mode, 16, MUTED, True)
        text(p, 700, 15, 532, 50, datetime.now().strftime("%a, %b %d     %I:%M %p"),
             21, CREAM, True, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        if self.panel:
            self.draw_panel(p)
        else:
            landscape(p)
            for i, label in enumerate(TILES):
                x, y = 48 + i%4*300, 327 + i//4*157
                focus = self.selected == i
                fg = INK if focus else CREAM
                box(p, x, y, 284, 141, 17, CREAM if focus else PANEL)
                if focus:
                    p.setPen(QPen(QColor(GOLD), 3))
                    p.setBrush(Qt.BrushStyle.NoBrush)
                    p.drawRoundedRect(x-5, y-5, 294, 151, 21, 21)
                icon(p, i, x+41, y+42, ORANGE if focus else GOLD)
                text(p, x+78, y+20, 201, 44, TAGS[i], 16, ORANGE if focus else MUTED, True)
                text(p, x+22, y+72, 251, 53, label, 32, fg, True)
        text(p, 50, 645, 1180, 52, self.notice or "← ↑ ↓ →   Move       OK   Select       Back   Return       F11   Full screen",
             20, GOLD if self.notice else MUTED)
        p.end()

    def draw_panel(self, p):
        box(p, 48, 80, 1184, 547, 20, PANEL)
        title = self.panel
        if title in WEB:
            lines = ["01   Press Home on the Samsung remote.",
                     "02   In Smart Hub, open " + title + " if available.",
                     "03   To return, choose Sources or Connected Devices → LonghornSofaOS HDMI.",
                     "Firefox fallback   /   Close its window with Alt+F4 to come back.",
                     "Playback and quality vary. A keyboard or mouse may be needed."]
            title += "   /   Samsung TV guide"
        elif title == "KDE":
            lines = (["Close the preview and reset simulated app changes?"] if self.preview else
                     ["Leave LonghornSofaOS Home for Plasma Bigscreen?",
                      "To return, open LonghornSofaOS Home or press Alt+F2 and run sofa-home."])
        elif title == "TV apps":
            lines = ["Import a trusted web app folder with config.xml or index.html.",
                     "Imports last until exit." if self.preview else
                     "Imports saved for this user." if Path("/etc/sofaos/persistent").exists() else
                     "Live sessions reset at shutdown."]
            if self.apps:
                lines += ["Up / Down to choose an app",
                          f"{self.app_index + 1} of {len(self.apps)}   {self.apps[self.app_index][0]}"]
        elif title == "Settings":
            title = "Settings   /   App setup"
            lines = self.log() + ["Manage apps in App Store. Use KDE for network, display and audio."]
        else:
            lines = ["Could not open " + title + ". Check App Store or Settings."]
        text(p, 89, 110, 1060, 82, title, 45, CREAM, True)
        font = QFont("Consolas" if sys.platform == "win32" else "DejaVu Sans Mono")
        font.setPixelSize(22)
        p.setFont(font)
        for i, line in enumerate(lines):
            p.setPen(QColor(GOLD if i == 0 else CREAM))
            p.drawText(QRectF(93, 202+i*56, 1090, 52), LEFT,
                       p.fontMetrics().elidedText("> " + line, Qt.TextElideMode.ElideRight, 1085))
        width = 255 if len(self.options()) == 4 else 305
        for i, name in enumerate(self.options()):
            active = self.choice == i
            x = 90 + (width + 22) * i
            box(p, x, 516, width, 74, 12, CREAM if active else "#433832")
            text(p, x, 516, width, 74, name, 25, INK if active else CREAM, True, CENTER)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--fullscreen", action="store_true")
    parser.add_argument("--autostart", action="store_true")
    args = parser.parse_args()
    if args.autostart and os.environ.get("USER") != "viewer":
        sys.exit()
    qt = QApplication([])
    home = Home(Preview() if args.preview or sys.platform != "linux" else Flatpak())
    home.showFullScreen() if args.fullscreen else home.show()
    sys.exit(qt.exec())
