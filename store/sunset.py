"""Offline Texas football artwork and home screen drawing helpers."""
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainterPath, QPolygonF

CREAM = "#fff2d9"
ORANGE = "#bf480d"
INK = "#1c1716"


def polygon(p, color, *points):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))


# DKR from Texas Athletics, Manning from Fox Sports, Williams from MySA, team mark from ESPN.
BANNER = QImage(str(Path(__file__).with_name("texas-football.jpg")))


def landscape(p):
    p.save()
    bounds = QRectF(48, 78, 1184, 224)
    path = QPainterPath()
    path.addRoundedRect(bounds, 22, 22)
    p.setClipPath(path)
    p.setRenderHint(p.RenderHint.SmoothPixmapTransform)
    p.drawImage(bounds, BANNER)
    p.restore()
