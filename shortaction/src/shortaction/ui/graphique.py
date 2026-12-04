"""
📈 ShortAction — Petit graphe en barres (7 derniers jours).

Widget de dessin simple, sans dépendance externe.
"""

import datetime

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget


class GrapheBarres(QFrame):
    """Barres verticales avec libellés de jours et valeurs."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Carte")
        self.titres = []      # libellés courts (lundi -> "lun"…)
        self.valeurs = []     # entiers >= 0
        self.couleur = "#4f8cff"
        self.setMinimumHeight(150)

    def definir_donnees(self, titres, valeurs, couleur=None):
        self.titres = list(titres)
        self.valeurs = [max(0, int(v)) for v in valeurs]
        if couleur:
            self.couleur = couleur
        self.update()

    def paintEvent(self, _evenement):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        largeur, hauteur = self.width(), self.height()

        from ..core.i18n import t
        painter.setPen(QColor(self.palette().text().color()))
        painter.drawText(QRectF(0, 6, largeur, 22), Qt.AlignmentFlag.AlignLeft,
                         t("dashboard.graphe_titre"))

        marge_basse = 26
        marge_haute = 40
        zone_hauteur = max(10, hauteur - marge_basse - marge_haute)
        nombre = max(1, len(self.valeurs))
        largeur_barre = min(46, (largeur - 20) / nombre - 10)
        maximum = max(self.valeurs or [0]) or 1

        base = hauteur - marge_basse
        depart = (largeur - (largeur_barre + 8) * nombre + 8) / 2

        police = self.font()
        police.setPointSizeF(max(7.5, police.pointSizeF() - 1))

        for index, valeur in enumerate(self.valeurs):
            x = depart + index * (largeur_barre + 8)
            hauteur_barre = int(zone_hauteur * valeur / maximum) if valeur else 3
            couleur = QColor(self.couleur)
            if valeur == 0:
                couleur.setAlpha(70)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(couleur)
            painter.drawRoundedRect(QRectF(x, base - hauteur_barre, largeur_barre,
                                           hauteur_barre), 4, 4)

            painter.setPen(QColor(self.palette().windowText().color()))
            painter.setFont(police)
            if valeur:
                painter.drawText(QRectF(x - 4, base - hauteur_barre - 18,
                                        largeur_barre + 8, 14),
                                 Qt.AlignmentFlag.AlignCenter, str(valeur))
            titre = self.titres[index] if index < len(self.titres) else ""
            painter.setPen(QColor(140, 140, 140))
            painter.drawText(QRectF(x - 6, base + 4, largeur_barre + 12, 18),
                             Qt.AlignmentFlag.AlignCenter, titre)
        painter.end()
