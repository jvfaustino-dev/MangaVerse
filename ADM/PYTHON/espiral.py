
import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QLinearGradient, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QFrame

RAIO_BORDA = 20


def _espiral(p, cx, cy, raio_max, passo, giros_sentido=1, cor_centro=(235, 235, 235),
             cor_borda=(38, 38, 38), esp_min=1.5, esp_max=11.0, alfa=255):
    """Espiral de Arquimedes em faixas: clara no centro, escurecendo para fora."""
    a = passo / (2 * math.pi)
    theta_max = raio_max / a
    passos = int(theta_max * 9)
    ant = None
    for i in range(passos + 1):
        t = theta_max * i / passos
        r = a * t
        x = cx + giros_sentido * r * math.cos(t)
        y = cy + r * math.sin(t)
        if ant is not None:
            f = min(r / raio_max, 1.0)
            cor = QColor(
                int(cor_centro[0] + (cor_borda[0] - cor_centro[0]) * f),
                int(cor_centro[1] + (cor_borda[1] - cor_centro[1]) * f),
                int(cor_centro[2] + (cor_borda[2] - cor_centro[2]) * f),
                alfa,
            )
            pen = QPen(cor, esp_min + (esp_max - esp_min) * f)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            p.setPen(pen)
            p.drawLine(QPointF(ant[0], ant[1]), QPointF(x, y))
        ant = (x, y)


class PainelEspiral(QFrame):
    """Painel esquerdo: fundo preto com um grande redemoinho cinza."""

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        # recorte com cantos arredondados so no lado esquerdo
        r = RAIO_BORDA
        clip = QPainterPath()
        clip.moveTo(r, 0)
        clip.lineTo(w, 0)
        clip.lineTo(w, h)
        clip.lineTo(r, h)
        clip.arcTo(QRectF(0, h - 2 * r, 2 * r, 2 * r), 270, -90)
        clip.lineTo(0, r)
        clip.arcTo(QRectF(0, 0, 2 * r, 2 * r), 180, -90)
        clip.closeSubpath()
        p.setClipPath(clip)

        # fundo preto com leve degrade para cinza escuro
        g = QLinearGradient(0, 0, w, h)
        g.setColorAt(0.0, QColor("#050505"))
        g.setColorAt(1.0, QColor("#1c1c1c"))
        p.fillPath(clip, QBrush(g))

        # redemoinho principal (canto inferior direito, cortado pela borda)
        _espiral(p, w * 0.78, h * 0.80, max(w, h) * 1.05, passo=30,
                 cor_centro=(240, 240, 240), cor_borda=(34, 34, 34), esp_max=13)
        # redemoinho pequeno invertido (canto superior esquerdo, bem discreto)
        _espiral(p, w * 0.10, h * 0.30, max(w, h) * 0.40, passo=20, giros_sentido=-1,
                 cor_centro=(120, 120, 120), cor_borda=(28, 28, 28), esp_max=7, alfa=170)

        # veu escuro atras do texto para manter a leitura
        v = QLinearGradient(0, 0, 0, h)
        v.setColorAt(0.0, QColor(0, 0, 0, 150))
        v.setColorAt(0.55, QColor(0, 0, 0, 90))
        v.setColorAt(1.0, QColor(0, 0, 0, 0))
        p.fillRect(QRectF(0, 0, w, h), QBrush(v))
        p.end()


class PainelFormulario(QFrame):
    """Painel direito: fundo grafite com uma espiral fantasma no canto."""

    def paintEvent(self, ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()

        r = RAIO_BORDA
        clip = QPainterPath()
        clip.moveTo(0, 0)
        clip.lineTo(w - r, 0)
        clip.arcTo(QRectF(w - 2 * r, 0, 2 * r, 2 * r), 90, -90)
        clip.lineTo(w, h - r)
        clip.arcTo(QRectF(w - 2 * r, h - 2 * r, 2 * r, 2 * r), 0, -90)
        clip.lineTo(0, h)
        clip.closeSubpath()
        p.setClipPath(clip)
        p.fillPath(clip, QBrush(QColor("#111111")))

        _espiral(p, w * 1.02, h * -0.02, min(w, h) * 0.75, passo=22,
                 cor_centro=(90, 90, 90), cor_borda=(22, 22, 22), esp_max=6, alfa=200)
        p.end()
