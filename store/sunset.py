"""Original vector artwork for the 1280 × 720 SofaOS canvas."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainterPath, QPen, QPolygonF

CREAM = "#fff2d9"
ORANGE = "#bf480d"
INK = "#1c1716"


def polygon(p, color, *points):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))


def longhorn(p, x, y, scale=1):
    p.save()
    p.translate(x, y)
    p.scale(scale, scale)
    for side in (-1, 1):
        p.save()
        p.scale(side, 1)
        horn = QPainterPath(QPointF(34, -44))
        horn.cubicTo(93, -70, 150, -12, 222, -93)
        horn.cubicTo(187, -9, 103, -32, 43, -10)
        horn.closeSubpath()
        p.fillPath(horn, QColor(INK))
        polygon(p, INK, (42, -7), (102, -19), (83, 5), (54, 10))
        polygon(p, INK, (-1, -57), (33, -51), (56, -14), (38, 27),
                (28, 77), (12, 90), (-1, 90))
        polygon(p, "#f1964b", (24, -3), (42, -10), (35, 0))
        polygon(p, "#cc5620", (16, 5), (30, 21), (21, 55))
        polygon(p, "#e97c38", (0, 62), (20, 62), (25, 74), (9, 82), (0, 82))
        polygon(p, INK, (10, 71), (19, 66), (19, 73))
        p.restore()
    polygon(p, CREAM, (-11, -43), (0, -34), (11, -43), (0, 4))
    p.restore()


def landscape(p):
    p.save()
    path = QPainterPath()
    path.addRoundedRect(QRectF(48, 78, 1184, 224), 22, 22)
    p.setClipPath(path)
    sky = QLinearGradient(470, 240, 1232, 90)
    sky.setColorAt(0, QColor("#aa380a"))
    sky.setColorAt(.57, QColor("#e4772b"))
    sky.setColorAt(1, QColor("#ffa955"))
    p.fillPath(path, sky)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor("#ffdb91"))
    p.drawEllipse(QPointF(944, 201), 109, 109)
    for x, y, w in [(703, 138, 106), (1040, 119, 103), (775, 157, 51), (1143, 135, 42)]:
        polygon(p, "#ffc16e", (x, y), (x + w, y - 5), (x + w * .8, y + 1))
    polygon(p, "#b94718", (450, 290), (622, 230), (641, 222), (651, 190),
            (715, 187), (725, 220), (812, 248), (991, 229), (1062, 193),
            (1129, 191), (1143, 162), (1186, 162), (1205, 197), (1240, 209),
            (1240, 304), (450, 304))
    polygon(p, "#873014", (390, 302), (651, 246), (758, 262), (799, 230),
            (854, 235), (916, 273), (1055, 242), (1143, 223), (1222, 182),
            (1240, 185), (1240, 304))
    polygon(p, "#5a2519", (510, 303), (705, 282), (829, 290), (935, 279),
            (1069, 286), (1236, 230), (1236, 305))
    for x, y, s in [(687, 288, .7), (1174, 256, 1), (1138, 267, .48)]:
        p.save()
        p.translate(x, y)
        p.scale(s, s)
        p.setPen(QPen(QColor("#5a2519"), 9, Qt.PenStyle.SolidLine,
                      Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.drawLine(0, 0, 0, -58)
        p.drawPolyline(QPolygonF([QPointF(-14, -33), QPointF(-14, -19),
                                  QPointF(15, -19), QPointF(15, -44)]))
        p.restore()
    longhorn(p, 944, 194, .94)
    p.restore()
