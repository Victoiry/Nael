"""
🎓 ShortAction — Tutoriel de bienvenue.

Dialog modal montré au premier lancement (proposé, jamais imposé) et
relançable depuis les Paramètres → Tutoriel.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from ..core.i18n import t


class Tutoriel(QDialog):
    """Petit tutoriel en plusieurs pages."""

    PAGES = ("bienvenue", "tableau", "creer", "conditions", "touches",
             "test", "parametres")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("tutoriel.titre"))
        self.setModal(True)
        self.setMinimumWidth(520)

        disposition = QVBoxLayout(self)
        disposition.setContentsMargins(24, 20, 24, 20)
        disposition.setSpacing(14)

        self.pages = QStackedWidget(self)
        for nom in self.PAGES:
            page = QWidget()
            page_disposition = QVBoxLayout(page)
            titre = QLabel(t(f"tutoriel.{nom}_titre"), page)
            titre.setStyleSheet("font-size:17px; font-weight:700;")
            page_disposition.addWidget(titre)
            texte = QLabel(t(f"tutoriel.{nom}_texte"), page)
            texte.setWordWrap(True)
            texte.setTextFormat(Qt.TextFormat.RichText)
            page_disposition.addWidget(texte)
            page_disposition.addStretch(1)
            self.pages.addWidget(page)
        disposition.addWidget(self.pages)

        self.compteur = QLabel("", self)
        self.compteur.setObjectName("PetitTexte")
        disposition.addWidget(self.compteur, alignment=Qt.AlignmentFlag.AlignRight)

        ligne = QHBoxLayout()
        self.bouton_fermer = QPushButton(t("tutoriel.fermer"), self)
        self.bouton_fermer.setObjectName("Secondaire")
        self.bouton_fermer.clicked.connect(self.reject)
        ligne.addWidget(self.bouton_fermer)
        ligne.addStretch(1)
        self.bouton_precedent = QPushButton(t("tutoriel.precedent"), self)
        self.bouton_precedent.setObjectName("Secondaire")
        self.bouton_precedent.clicked.connect(self._precedent)
        ligne.addWidget(self.bouton_precedent)
        self.bouton_suivant = QPushButton(t("tutoriel.suivant"), self)
        self.bouton_suivant.setObjectName("Principal")
        self.bouton_suivant.clicked.connect(self._suivant)
        ligne.addWidget(self.bouton_suivant)
        disposition.addLayout(ligne)

        self._afficher(0)

    def _afficher(self, index: int):
        self.pages.setCurrentIndex(index)
        self.compteur.setText(f"{index + 1} / {len(self.PAGES)}")
        self.bouton_precedent.setVisible(index > 0)
        dernier = index == len(self.PAGES) - 1
        self.bouton_suivant.setText(t("tutoriel.commencer") if dernier
                                    else t("tutoriel.suivant"))

    def _precedent(self):
        self._afficher(max(0, self.pages.currentIndex() - 1))

    def _suivant(self):
        if self.pages.currentIndex() == len(self.PAGES) - 1:
            self.accept()
        else:
            self._afficher(self.pages.currentIndex() + 1)
