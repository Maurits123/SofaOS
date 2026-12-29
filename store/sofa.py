"""LonghornSofaOS TV store. All dimensions are relative to a 1280 x 720 display."""
import argparse
from datetime import datetime
import sys

from PySide6.QtCore import Qt, QRectF, QPointF, QThread, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QLinearGradient, QPolygonF
from PySide6.QtWidgets import QApplication, QWidget

from catalog import APPS, Flatpak, Preview

MINT = "#95ffcf"
WHITE = "#f3f6ff"
MUTED = "#adb9ca"
KEY = Qt.Key
CENTER = Qt.AlignmentFlag.AlignCenter
LEFT = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter


class Job(QThread):
    result = Signal(object, str)

    def __init__(self, parent, function):
        super().__init__(parent)
        self.function = function

    def run(self):
        try:
            installed = self.function()
        except Exception as exc:
            self.result.emit(None, str(exc))
        else:
            self.result.emit(installed, "")


def text(p, x, y, w, h, line, size, color=WHITE, bold=False, align=LEFT):
    font = QFont("Segoe UI" if sys.platform == "win32" else "Noto Sans")
    font.setPixelSize(size)
    font.setWeight(QFont.Weight.DemiBold if bold else QFont.Weight.Normal)
    p.setFont(font)
    p.setPen(QColor(color))
    p.drawText(QRectF(x, y, w, h), align, line)


def box(p, x, y, w, h, radius, color, border=None):
    p.setPen(QPen(QColor(border), 4) if border else Qt.PenStyle.NoPen)
    p.setBrush(QColor(color) if isinstance(color, str) else color)
    p.drawRoundedRect(QRectF(x, y, w, h), radius, radius)


def symbol(p, name, x, y, scale=1):
    p.save()
    p.translate(x, y)
    p.scale(scale, scale)
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(QColor(WHITE), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                  Qt.PenJoinStyle.RoundJoin))
    if name == "play":
        p.drawPolygon(QPolygonF([QPointF(-16, -23), QPointF(22, 0), QPointF(-16, 23)]))
    elif name == "sound":
        for i, h in enumerate((6, 14, 23, 10, 17, 6)):
            p.drawLine(9*i-22, -h, 9*i-22, h)
    elif name == "film":
        p.drawRoundedRect(QRectF(-24, -18, 48, 36), 5, 5)
        for j in (-9, 9):
            p.drawLine(-23, j, 23, j)
        for i in (-12, 0, 12):
            p.drawLine(i, -16, i, -10)
            p.drawLine(i, 16, i, 10)
    elif name == "sun":
        p.drawEllipse(QPointF(), 12, 12)
        for _ in range(8):
            p.drawLine(0, 20, 0, 25)
            p.rotate(45)
    elif name == "cards":
        p.rotate(15)
        p.drawRoundedRect(QRectF(-13, -20, 30, 40), 4, 4)
        p.drawLine(-21, -12, -21, 14)
        p.drawEllipse(QPointF(2, 0), 4, 4)
    elif name == "map":
        for i in range(3):
            p.drawPolygon(QPolygonF([QPointF((i+a)*15-22, b+5*((i+a) % 2))
                                     for a, b in [(0, -20), (1, -20), (1, 15), (0, 15)]]))
    else:
        p.drawEllipse(QPointF(), 22, 22)
        if name == "clock":
            p.drawLine(0, -13, 0, 0)
            p.drawLine(0, 0, 10, 6)
        else:
            p.drawEllipse(QPointF(), 10, 22)
            p.drawLine(-22, 0, 22, 0)
    p.restore()


class Store(QWidget):
    def __init__(self, backend):
        super().__init__()
        self.backend = backend
        self.preview = isinstance(backend, Preview)
        self.selected = 0
        self.detail = False
        self.choice = 0
        self.confirm = ""
        self.message = ""
        self.job = None
        self.installed = set()
        self.ready = False
        self.setWindowTitle("LonghornSofaOS   /   App store")
        self.resize(1152, 648)
        self.clock = QTimer(self)
        self.clock.timeout.connect(self.update)
        self.clock.start(10000)
        self.refresh()

    def refresh(self):
        self.work(self.backend.installed, "Reading apps…", "")

    def work(self, fn, status, done):
        self.message = status
        self.job = Job(self, fn)

        def finish(installed, error):
            self.ready = installed is not None
            if self.ready:
                self.installed = installed
            self.message = done if self.ready else "Error: " + " ".join(error.split())[:85]
            self.choice = 0
            self.update()

        def cleanup():
            self.job.deleteLater()
            self.job = None
            self.update()

        self.job.result.connect(finish)
        self.job.finished.connect(cleanup)
        self.job.start()
        self.update()

    @property
    def app(self):
        return APPS[self.selected]

    def options(self):
        if self.confirm:
            return ["Cancel", "Confirm"]
        if not self.ready:
            return ["Retry"]
        if self.app.package in self.installed:
            return ["Open", "Update", "Remove"]
        return ["Install"]

    def activate(self):
        if not self.detail:
            self.detail = True
            self.choice = 0
            return
        action = self.options()[self.choice].lower()
        app = self.app
        if action == "retry":
            self.refresh()
        elif action == "open":
            if self.preview:
                self.message = "Preview only. Open the Linux version to run apps."
            else:
                try:
                    self.process = self.backend.launch(app.package)
                    self.message = "Starting " + app.name + "…"
                    QTimer.singleShot(1800, self.check_launch)
                except OSError as exc:
                    self.message = str(exc)[:86]
        elif action == "cancel":
            self.confirm = ""
            self.choice = 0
        elif action == "confirm":
            op = self.confirm
            self.confirm = ""
            self.choice = 0
            done = {"install": " installed", "remove": " removed", "update": " updated"}[op]
            self.work(lambda: self.backend.apply(op, app.package), "Working on " + app.name + "…",
                      app.name + done + (" in preview" if self.preview else ""))
        else:
            self.confirm = action
            self.choice = 0

    def check_launch(self):
        if self.process.poll() not in (None, 0):
            self.message = "Launch failed. Check the app with Flatpak."
        elif self.message.startswith("Starting "):
            self.message = ""
        self.update()

    def closeEvent(self, event):
        if self.job:
            event.ignore()
        else:
            super().closeEvent(event)

    def keyPressEvent(self, event):
        key = event.key()
        if self.job:
            return
        if key in (KEY.Key_Escape, KEY.Key_Backspace, KEY.Key_Back):
            if self.confirm:
                self.confirm = ""
                self.choice = 0
            elif self.detail:
                self.detail = False
                if self.ready:
                    self.message = ""
            else:
                self.close()
        elif key in (KEY.Key_Return, KEY.Key_Enter, KEY.Key_Select, KEY.Key_Space):
            if not event.isAutoRepeat():
                self.activate()
        elif key == KEY.Key_F11:
            self.showNormal() if self.isFullScreen() else self.showFullScreen()
        elif key == KEY.Key_R and not self.confirm:
            self.refresh()
        elif self.detail:
            delta = {KEY.Key_Left: -1, KEY.Key_Right: 1}.get(key, 0)
            self.choice = min(max(0, self.choice + delta), len(self.options()) - 1)
        else:
            delta = {KEY.Key_Up: -4, KEY.Key_Down: 4, KEY.Key_Left: -1, KEY.Key_Right: 1}.get(key, 0)
            if 0 <= self.selected + delta < len(APPS):
                self.selected += delta
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor("#0a0f1b"))
        scale = min(self.width()/1280, self.height()/720)
        p.translate((self.width()-1280*scale)/2, (self.height()-720*scale)/2)
        p.scale(scale, scale)
        sky = QLinearGradient(0, 0, 1250, 700)
        sky.setColorAt(0, QColor("#121c32"))
        sky.setColorAt(1, QColor("#090d18"))
        p.fillRect(QRectF(0, 0, 1280, 720), sky)
        for i, height in enumerate((17, 33, 25)):
            box(p, 65 + i*11, 62-height/2, 7, height, 3, MINT)
        text(p, 108, 38, 350, 46, "LonghornSofaOS", 29, bold=True)
        text(p, 645, 40, 435, 44, "WINDOWS PREVIEW" if self.preview and sys.platform == "win32"
             else "PREVIEW" if self.preview else "FLATHUB", 16, MINT, True,
             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        text(p, 1085, 37, 130, 46, datetime.now().strftime("%I:%M %p").lstrip("0"), 21,
             align=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        if self.detail:
            self.draw_detail(p)
        else:
            self.draw_catalog(p)
        status = self.message or ("Preview changes reset on exit" if self.preview else "User apps  /  Flathub")
        if self.confirm:
            status = "Select Confirm to continue or Back to cancel"
        text(p, 65, 627, 1150, 38, status, 19, MINT if self.message else MUTED)
        text(p, 65, 665, 1150, 32, "Arrows   Move         OK   Select         Back   " +
             ("Return" if self.detail else "Close") + "         R   Refresh", 17, MUTED)
        p.end()

    def draw_catalog(self, p):
        text(p, 64, 103, 560, 67, "App store", 49, bold=True)
        text(p, 800, 119, 415, 50, f"{len(self.installed)} of {len(APPS)} installed", 21,
             MUTED, align=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        for i, app in enumerate(APPS):
            x, y = 65 + (i % 4)*292, 205 + (i//4)*213
            if i == self.selected:
                box(p, x-7, y-7, 288, 204, 22, "#101629", MINT)
            tone = QColor(app.color)
            wash = QLinearGradient(x, y, x+205, y+187)
            wash.setColorAt(0, tone.lighter(115))
            wash.setColorAt(1, tone.darker(205))
            box(p, x, y, 274, 190, 16, wash)
            p.save()
            p.setClipRect(QRectF(x+20, y+1, 252, 186))
            for r in (55, 76, 97, 118):
                p.setPen(QPen(QColor(255, 255, 255, 22), 2))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawEllipse(QPointF(x+227, y+23), r, r)
            p.restore()
            symbol(p, app.symbol, x+53, y+53)
            text(p, x+23, y+102, 235, 41, app.name, 29, bold=True)
            text(p, x+24, y+141, 230, 30, app.category, 18)
            if app.package in self.installed:
                box(p, x+151, y+18, 106, 31, 15, "#d6101a24")
                text(p, x+151, y+18, 106, 31, "Installed", 15, MINT, True, CENTER)

    def draw_detail(self, p):
        app = self.app
        box(p, 65, 161, 360, 360, 38, app.color)
        symbol(p, app.symbol, 245, 341, 3.5)
        text(p, 485, 161, 730, 41, app.category.upper(), 19, MINT, True)
        title = self.confirm.capitalize() + " " + app.name + "?" if self.confirm else app.name
        text(p, 484, 201, 730, 76, title, 49, bold=True)
        desc = app.description
        if self.confirm:
            desc = ("This only changes the preview until you exit." if self.preview else {
                "install": "Add Flathub if needed and install this app and its dependencies for your account. Its default permissions will apply.",
                "remove": "Uninstall this app for your account and keep its local data.",
                "update": "Check for updates and apply the latest available version for your account."
            }[self.confirm])
        text(p, 486, 282, 716, 116, desc, 23, WHITE, False, LEFT | Qt.TextFlag.TextWordWrap)
        text(p, 486, 398, 720, 36, app.package, 18, MUTED)
        for i, label in enumerate(self.options()):
            active = i == self.choice
            box(p, 486 + 193*i, 460, 178, 61, 30, MINT if active else "#2b364f")
            text(p, 486 + 193*i, 460, 178, 61, label, 21, "#091824" if active else WHITE, True, CENTER)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--fullscreen", action="store_true")
    args = parser.parse_args()
    qt = QApplication([])
    store = Store(Preview() if args.preview or sys.platform != "linux" else Flatpak())
    store.showFullScreen() if args.fullscreen else store.show()
    sys.exit(qt.exec())
