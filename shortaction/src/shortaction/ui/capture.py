"""
⌨️ ShortAction — Champ de capture des touches.

Composant utilisé par l'assistant de création :
- capture clavier locale (quand la fenêtre ShortAction a le focus) ;
- saisie manuelle (texte, ex. « cmd+shift+f8 ») en repli ;
- clavier à l'écran (souris) pour les touches difficiles à presser ;
- bouton « cette touche ne fonctionne pas » pour signaler un problème.
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QCheckBox, QFileDialog, QFrame, QGridLayout, QHBoxLayout, QInputDialog,
    QLabel, QLineEdit, QMessageBox, QPushButton, QVBoxLayout, QWidget,
)

from ..core.i18n import t
from ..core.models import MODIFIATEURS, decomposer_combinaison, normaliser_touche

# Touches de la classe Qt -> nom canonique ShortAction
_TOUCHES_QT = {
    Qt.Key.Key_Return: "enter", Qt.Key.Key_Enter: "enter",
    Qt.Key.Key_Escape: "esc", Qt.Key.Key_Backspace: "backspace",
    Qt.Key.Key_Delete: "delete", Qt.Key.Key_Tab: "tab", Qt.Key.Key_Space: "space",
    Qt.Key.Key_Up: "up", Qt.Key.Key_Down: "down",
    Qt.Key.Key_Left: "left", Qt.Key.Key_Right: "right",
    Qt.Key.Key_PageUp: "pageup", Qt.Key.Key_PageDown: "pagedown",
    Qt.Key.Key_Home: "home", Qt.Key.Key_End: "end",
    Qt.Key.Key_Insert: "insert", Qt.Key.Key_CapsLock: "capslock",
}
for _num in range(1, 13):  # F1..F12
    touche_qt = getattr(Qt.Key, f"Key_F{_num}", None)
    if touche_qt is not None:
        _TOUCHES_QT[touche_qt] = f"f{_num}"

# Modificateurs vus dans QKeyEvent.modifiers()
_MODIFICATEURS_QT = (
    (Qt.KeyboardModifier.ShiftModifier, "shift"),
    (Qt.KeyboardModifier.ControlModifier, "ctrl"),
    (Qt.KeyboardModifier.AltModifier, "alt"),
    (Qt.KeyboardModifier.MetaModifier, "cmd"),
)

# Touches « simples » proposées au clavier à l'écran (repli souris)
TOUCHES_ECRAN_MODIFIATEURS = [("⌘ cmd", "cmd"), ("⌃ ctrl", "ctrl"), ("⌥ alt", "alt"),
                              ("⇧ shift", "shift"), ("fn", "fn")]
TOUCHES_ECRAN_FONCTIONS = [(f"F{i}", f"f{i}") for i in range(1, 13)]
TOUCHES_ECRAN_SPECIALES = [
    ("↩", "enter"), ("⎋ esc", "esc"), ("⌫", "backspace"), ("⌦", "delete"),
    ("tab", "tab"), ("espace", "space"),
    ("←", "left"), ("↑", "up"), ("↓", "down"), ("→", "right"),
    ("page préc.", "pageup"), ("page suiv.", "pagedown"), ("début", "home"), ("fin", "end"),
    ("vol +", "volumeup"), ("vol −", "volumedown"), ("muet", "mute"),
    ("lecture", "playpause"), ("piste suiv.", "nexttrack"), ("piste préc.", "prevtrack"),
]


def touche_devenement_qt(evenement: QKeyEvent):
    """Convertit un QKeyEvent en (nom_canonique, drapeaux_modificateurs)."""
    drapeaux = {nom for masque, nom in _MODIFICATEURS_QT
                if evenement.modifiers() & masque}
    touche = _TOUCHES_QT.get(evenement.key())
    if touche is None:
        texte = evenement.text()
        if texte and texte.isprintable() and len(texte) == 1:
            touche = texte.lower()
        else:
            touche = {Qt.Key.Key_Control: "ctrl", Qt.Key.Key_Shift: "shift",
                      Qt.Key.Key_Alt: "alt", Qt.Key.Key_Meta: "cmd"}.get(evenement.key())
    return touche, drapeaux


class ChampTouches(QWidget):
    """Affiche la combinaison en cours de création et la fait saisir."""

    combo_changee = Signal(list)   # liste canonique, ex. ["cmd","shift","f8"]

    def __init__(self, parent=None, touches_initiales=None):
        super().__init__(parent)
        self._touches = list(touches_initiales or [])
        self._construction = QVBoxLayout(self)
        self._construction.setSpacing(10)

        # -- zone d'affichage --
        self.affichage = QLineEdit(self)
        self.affichage.setObjectName("ChampTouches")
        self.affichage.setReadOnly(True)
        self.affichage.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.affichage.setMinimumHeight(64)
        self._construction.addWidget(self.affichage)

        self.info = QLabel(t("capture.aide"), self)
        self.info.setObjectName("PetitTexte")
        self.info.setWordWrap(True)
        self.info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._construction.addWidget(self.info)

        # -- clavier à l'écran (souris) --
        self.bouton_ecran = QPushButton(t("capture.clavier_ecran"), self)
        self.bouton_ecran.setObjectName("Lien")
        self.bouton_ecran.setCheckable(True)
        self.bouton_ecran.clicked.connect(self._bascule_clavier_ecran)
        self._construction.addWidget(self.bouton_ecran, alignment=Qt.AlignmentFlag.AlignCenter)

        self.panneau_ecran = QWidget(self)
        self.panneau_ecran.setVisible(False)
        grille = QGridLayout(self.panneau_ecran)
        grille.setSpacing(6)
        ligne = 0
        for libelle, nom in TOUCHES_ECRAN_MODIFIATEURS:
            bouton = QPushButton(libelle, self.panneau_ecran)
            bouton.setObjectName("Secondaire")
            bouton.clicked.connect(lambda _, n=nom: self._ajouter_nouvelle(n))
            grille.addWidget(bouton, 0, ligne)
            ligne += 1
        for rang, groupe in enumerate((TOUCHES_ECRAN_FONCTIONS, TOUCHES_ECRAN_SPECIALES)):
            for colonne, (libelle, nom) in enumerate(groupe):
                bouton = QPushButton(libelle, self.panneau_ecran)
                bouton.setObjectName("Secondaire")
                bouton.clicked.connect(lambda _, n=nom: self._ajouter_nouvelle(n))
                grille.addWidget(bouton, rang + 1, colonne)
        self._construction.addWidget(self.panneau_ecran)

        # -- saisie manuelle --
        ligne_manuelle = QHBoxLayout()
        self.champ_manuel = QLineEdit(self)
        self.champ_manuel.setPlaceholderText(t("capture.manuel_exemple"))
        self.champ_manuel.returnPressed.connect(self._ajouter_manuel)
        bouton_manuel = QPushButton(t("capture.manuel_ajouter"), self)
        bouton_manuel.setObjectName("Secondaire")
        bouton_manuel.clicked.connect(self._ajouter_manuel)
        ligne_manuelle.addWidget(self.champ_manuel)
        ligne_manuelle.addWidget(bouton_manuel)
        self._construction.addLayout(ligne_manuelle)

        self.erreur_manuel = QLabel("", self)
        self.erreur_manuel.setObjectName("PetitTexte")
        self.erreur_manuel.setStyleSheet("color:#d9534f;")
        self._construction.addWidget(self.erreur_manuel)

        # -- signalement + effacement --
        ligne_bas = QHBoxLayout()
        bouton_signaler = QPushButton(t("capture.signaler"), self)
        bouton_signaler.setObjectName("Lien")
        bouton_signaler.clicked.connect(self._signaler_probleme)
        bouton_effacer = QPushButton(t("capture.effacer"), self)
        bouton_effacer.setObjectName("Lien")
        bouton_effacer.clicked.connect(self.effacer)
        ligne_bas.addWidget(bouton_signaler)
        ligne_bas.addStretch(1)
        ligne_bas.addWidget(bouton_effacer)
        self._construction.addLayout(ligne_bas)

        self._rafraichir_affichage()

    # -- API --

    @property
    def touches(self) -> list:
        return list(self._touches)

    def effacer(self):
        self._touches = []
        self._rafraichir_affichage()
        self.combo_changee.emit([])

    def definir(self, touches):
        self._touches = list(touches or [])
        self._rafraichir_affichage()
        self.combo_changee.emit(list(self._touches))

    # -- interne --

    def _libelle(self, touches) -> str:
        from ..core.models import Combinaison
        if not touches:
            return t("capture.vide")
        temporaire = Combinaison(nom="", touches=touches)
        return temporaire.touches_affichage

    def _rafraichir_affichage(self):
        self.affichage.setText(self._libelle(self._touches))
        self.combo_changee.emit(list(self._touches))

    def _ajouter_nouvelle(self, nom: str):
        """Ajout via le clavier à l'écran (modificateurs cumulés, autre touche remplace)."""
        if nom in MODIFIATEURS:
            if nom not in self._touches:
                self._touches.append(nom)
        else:
            autres = [x for x in self._touches if x not in MODIFIATEURS]
            self._touches = [x for x in self._touches if x in MODIFIATEURS] + [nom]
            if not autres:
                pass
        self._touches = _sans_doublons(self._touches)
        self._rafraichir_affichage()

    def _ajouter_manuel(self):
        texte = self.champ_manuel.text().strip()
        if not texte:
            return
        inconnues = []
        nouvelles = []
        for part in texte.replace(",", "+").replace(" ", "+").split("+"):
            part = part.strip()
            if not part:
                continue
            nom = normaliser_touche(part)
            if not nom:
                inconnues.append(part)
            elif nom not in nouvelles:
                nouvelles.append(nom)
        if inconnues:
            self.erreur_manuel.setText(
                t("capture.manuel_inconnu", touches=", ".join(inconnues)))
            return
        if not nouvelles:
            return
        self.erreur_manuel.setText("")
        self.champ_manuel.clear()
        self._touches = _sans_doublons(self._touches + nouvelles)
        self._rafraichir_affichage()

    def _bascule_clavier_ecran(self):
        visible = not self.panneau_ecran.isVisible()
        self.panneau_ecran.setVisible(visible)

    def _signaler_probleme(self):
        QMessageBox.information(self, t("capture.signaler_titre"),
                                t("capture.signaler_texte"))

    # -- capture clavier --

    def keyPressEvent(self, evenement: QKeyEvent):
        touche, drapeaux = touche_devenement_qt(evenement)
        if touche == "esc":
            # Échap : efface la combinaison courante
            self.effacer()
            evenement.accept()
            return
        if touche is None:
            super().keyPressEvent(evenement)
            return
        touches = list(drapeaux)
        if touche not in MODIFIATEURS:
            touches.append(touche)
        elif touche not in touches:
            touches.append(touche)
        self._touches = _sans_doublons(touches)
        self._rafraichir_affichage()
        evenement.accept()


def _sans_doublons(touches):
    vus = set()
    resultat = []
    for touche in touches:
        if touche not in vus:
            vus.add(touche)
            resultat.append(touche)
    return resultat
