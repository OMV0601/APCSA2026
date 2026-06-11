import sys
import random
from PyQt5.QtWidgets import QApplication, QWidget
from PyQt5.QtCore    import Qt, QPoint, QPointF, QRectF
from PyQt5.QtGui     import QPainter, QColor, QBrush, QPen, QRadialGradient

from config import SPOTLIGHT_RADIUS, SPOTLIGHT_DARKNESS, CONFETTI_COUNT

_CONFETTI_COLORS = [
    QColor(220,  30,  30),
    QColor(255, 140,   0),
    QColor(255, 220,   0),
    QColor( 50, 200,  50),
    QColor( 30, 100, 255),
    QColor(180,  30, 220),
    QColor(255,  80, 180),
    QColor(  0, 200, 220),
]


class _Particle:
    def __init__(self, screen_w, screen_h):
        self.sw = screen_w
        self.sh = screen_h
        self._spawn()

    def _spawn(self):
        self.x     = random.randint(0, self.sw)
        self.y     = random.randint(-80, -10)
        self.vx    = random.uniform(-1.5, 1.5)
        self.vy    = random.uniform(4, 9)
        self.w     = random.randint(8, 16)
        self.h     = random.randint(5, 11)
        self.color = random.choice(_CONFETTI_COLORS)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.y > self.sh + 20:
            self._spawn()


_app = None

def get_app():
    global _app
    if _app is None:
        _app = QApplication.instance() or QApplication(sys.argv)
    return _app


class OverlayWindow(QWidget):
    def __init__(self, screen_w, screen_h):
        get_app()
        super().__init__()

        self.setWindowFlags(
            Qt.FramelessWindowHint       |
            Qt.WindowStaysOnTopHint      |
            Qt.Tool                      |
            Qt.WindowTransparentForInput
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setGeometry(0, 0, screen_w, screen_h)

        self._dot_pos     = None
        self._dot_active  = False
        self._spotlight_on = False

        self._strokes = []
        self._current = []

        self._confetti_active = False
        self._particles = [_Particle(screen_w, screen_h) for _ in range(CONFETTI_COUNT)]

    def set_dot(self, x, y):
        self._dot_pos    = QPoint(x, y)
        self._dot_active = True
        self.update()

    def hide_dot(self):
        self._dot_active = False
        self.update()

    def set_spotlight_enabled(self, enabled):
        self._spotlight_on = enabled
        self.update()

    @property
    def spotlight_on(self):
        return self._spotlight_on

    def start_stroke(self, x, y):
        self._current = [QPoint(x, y)]
        self.update()

    def extend_stroke(self, x, y):
        self._current.append(QPoint(x, y))
        self.update()

    def end_stroke(self):
        if len(self._current) > 1:
            self._strokes.append(list(self._current))
        self._current = []
        self.update()

    def clear_annotations(self):
        self._strokes = []
        self._current = []
        self.update()

    def has_annotations(self):
        return bool(self._strokes or self._current)

    def start_confetti(self):
        self._confetti_active = True

    def stop_confetti(self):
        self._confetti_active = False
        for p in self._particles:
            p._spawn()
        self.update()

    def tick_confetti(self):
        if self._confetti_active:
            for p in self._particles:
                p.update()
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 0))

        if self._spotlight_on and self._dot_active and self._dot_pos:
            self._paint_spotlight(painter)

        if self._confetti_active:
            self._paint_confetti(painter)

        self._paint_annotations(painter)

        if self._dot_active and self._dot_pos and not self._spotlight_on:
            self._paint_dot(painter)

    def _paint_spotlight(self, painter):
        cx = float(self._dot_pos.x())
        cy = float(self._dot_pos.y())
        r  = float(SPOTLIGHT_RADIUS)

        painter.fillRect(self.rect(), QColor(0, 0, 0, SPOTLIGHT_DARKNESS))

        gradient = QRadialGradient(QPointF(cx, cy), r)
        gradient.setColorAt(0.0, QColor(0, 0, 0, 255))
        gradient.setColorAt(0.6, QColor(0, 0, 0, 255))
        gradient.setColorAt(1.0, QColor(0, 0, 0, 0))

        painter.setCompositionMode(QPainter.CompositionMode_DestinationOut)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(gradient))
        painter.drawEllipse(self._dot_pos, int(r), int(r))

        painter.setCompositionMode(QPainter.CompositionMode_SourceOver)
        painter.setBrush(QBrush(QColor(255, 80, 80, 160)))
        painter.drawEllipse(self._dot_pos, 8, 8)

    def _paint_annotations(self, painter):
        pen = QPen(QColor(220, 0, 0, 210), 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        painter.setPen(pen)
        for stroke in self._strokes:
            for i in range(1, len(stroke)):
                painter.drawLine(stroke[i - 1], stroke[i])
        if self._current:
            pen.setColor(QColor(255, 50, 50, 240))
            painter.setPen(pen)
            for i in range(1, len(self._current)):
                painter.drawLine(self._current[i - 1], self._current[i])

    def _paint_confetti(self, painter):
        painter.setPen(Qt.NoPen)
        for p in self._particles:
            painter.setBrush(QBrush(p.color))
            painter.drawRect(QRectF(p.x, p.y, p.w, p.h))

    def _paint_dot(self, painter):
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(QColor(255, 50, 50, 80)))
        painter.drawEllipse(self._dot_pos, 18, 18)
        painter.setBrush(QBrush(QColor(220, 0, 0, 230)))
        painter.drawEllipse(self._dot_pos, 10, 10)
