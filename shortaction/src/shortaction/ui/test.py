"""
🧪 ShortAction — Page Test.

- gros bouton « Démarrer la capture » ;
- affichage en temps réel des touches détectées (ex. « ⌥ + F8 ») ;
- bannière de confirmation quand une combinaison enregistrée est reconnue ;
- liste des derniers événements clavier ;
- arrêt à tout moment.

La page capture aussi les touches localement (fenêtre ShortAction focalisée),
ce qui permet de tester sans permission système ni backend disponible.
"""

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QListWidget, QPushButton, QVBoxLayout, QWidget,
)

from ..core.i18n import t
from ..core.models import Combinaison
from .capture import touche_devenement_qt


class PageTest(QWidget):
    """Page de test des combinaisons, avec capture en temps réel."""

    def __init__(self, parent, moteur):
        super().__init__(parent)
        self.moteur = moteur
        self._maximum_evenements = 200

        disposition = QVBoxLayout(self)
        disposition.setContentsMargins(0, 0, 0, 0)
        disposition.setSpacing(12)

        # -- bouton principal --
        self.bouton_capture = QPushButton(t("test.demarrer"), self)
        self.bouton_capture.setObjectName("Principal")
        self.bouton_capture.setMinimumHeight(46)
        self.bouton_capture.clicked.connect(self._basculer_capture)
        disposition.addWidget(self.bouton_capture)

        self.etat = QLabel("", self)
        self.etat.setObjectName("PetitTexte")
        self.etat.setWordWrap(True)
        disposition.addWidget(self.etat)

        # -- touches détectées --
        carte_detection = QFrame(self)
        carte_detection.setObjectName("Carte")
        disposition_carte = QVBoxLayout(carte_detection)
        disposition_carte.setContentsMargins(20, 14, 20, 14)
        etiquette = QLabel(t("test.touche_courante"), carte_detection)
        etiquette.setObjectName("CarteTitre")
        disposition_carte.addWidget(etiquette)
        self.touche_courante = QLabel("—", carte_detection)
        self.touche_courante.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.touche_courante.setStyleSheet("font-size:30px; font-weight:700;")
        disposition_carte.addWidget(self.touche_courante)
        disposition.addWidget(carte_detection)

        # -- bannière de combinaison reconnue --
        self.bandeau = QLabel("", self)
        self.bandeau.setObjectName("BandeauReconnue")
        self.bandeau.setWordWrap(True)
        self.bandeau.setVisible(False)
        disposition.addWidget(self.bandeau)
        self._minuteur_bandeau = QTimer(self)
        self._minuteur_bandeau.setSingleShot(True)
        self._minuteur_bandeau.timeout.connect(lambda: self.bandeau.setVisible(False))

        # -- événements récents --
        etiquette_evenements = QLabel(t("test.evenements"), self)
        disposition.addWidget(etiquette_evenements)
        self.liste_evenements = QListWidget(self)
        disposition.addWidget(self.liste_evenements, 1)

    # -- capture --

    def _basculer_capture(self):
        if self.moteur.actif:
            self.moteur.arreter()
        else:
            self.moteur.demarrer()

    def maj_statut(self, actif: bool, message: str):
        self.bouton_capture.setText(t("test.arreter") if actif else t("test.demarrer"))
        backend = self.moteur.backend.nom if self.moteur.backend else "?"
        if actif:
            texte = t("test.statut_actif", backend=backend)
        elif message:
            texte = t("test.statut_arrete", message=message)
        else:
            texte = t("test.statut_inactif", backend=backend)
        self.etat.setText(texte)

    def afficher_evenement(self, type_evenement: str, message: str):
        if type_evenement == "touche":
            combo = self.moteur.combinaison_courante()
            if combo:
                from ..core.models import Combinaison as C
                affiche = C(nom="", touches=combo.split("+")).touches_affichage
                self.touche_courante.setText(affiche)
            else:
                self.touche_courante.setText("—")
            return
        symboles = {"info": "ℹ️", "erreur": "✖", "permission": "🔒",
                    "reconnue": "✅", "ignorée": "🚫", "action": "🎯", "touche": ""}
        prefixe = symboles.get(type_evenement, "")
        item_texte = f"{prefixe} {message}".strip() if prefixe else message
        self.liste_evenements.insertItem(0, item_texte)
        if self.liste_evenements.count() > self._maximum_evenements:
            self.liste_evenements.takeItem(self.liste_evenements.count() - 1)

    def afficher_reconnue(self, combinaison: Combinaison):
        self.bandeau.setText(t("test.reconnue",
                               nom=combinaison.nom,
                               touches=combinaison.touches_affichage))
        self.bandeau.setVisible(True)
        self._minuteur_bandeau.start(2500)

    def reinitialiser_detection(self):
        self.touche_courante.setText("—")
        self.moteur.touche_pressee = set()

    # -- capture locale (focus fenêtre) --

    def keyPressEvent(self, evenement: QKeyEvent):
        if not self.moteur.actif:
            super().keyPressEvent(evenement)
            return
        touche, drapeaux = touche_devenement_qt(evenement)
        if touche is None:
            super().keyPressEvent(evenement)
            return
        from ..input.base import EvenementClavier
        # état « relâchée » simulé juste après l'appui
        self.moteur.traiter_evenement(EvenementClavier(touche=touche, etat="pressed"))
        if touche not in ("cmd", "ctrl", "alt", "shift", "fn"):
            self.moteur.traiter_evenement(EvenementClavier(touche=touche, etat="released"))
        evenement.accept()
