"""
🧙 ShortAction — Assistant de création d'une combinaison (5 étapes).

1. Nombre de touches (1 à 8)
2. Conditions d'utilisation
3. Choix des touches (capture, manuel, clavier à l'écran, signalement)
4. Nom, description, action et conditions supplémentaires
5. Récapitulatif et enregistrement (persistant, même après redémarrage)

Le même assistant sert à « Modifier » une combinaison existante.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QFileDialog, QFrame, QGridLayout,
    QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPlainTextEdit, QPushButton,
    QRadioButton, QSpinBox, QStackedWidget, QVBoxLayout, QWidget,
)

from ..core import actions
from ..core.i18n import t
from ..core.models import Condition, Combinaison
from .capture import ChampTouches

# Clé i18n d'un paramètre -> clé du dictionnaire action_params
_CLE_PARAMETRE = {
    "actions.param_application": "application",
    "actions.param_url": "url",
    "actions.param_chemin": "chemin",
    "actions.param_commande": "commande",
    "actions.param_texte": "texte",
    "actions.param_message": "message",
}


class AssistantCombinaison(QDialog):
    """Fenêtre modale guidant la création (ou la modification) d'une combinaison."""

    def __init__(self, parent, magasin, combinaison: Combinaison = None):
        super().__init__(parent)
        self.magasin = magasin
        self.combinaison = combinaison
        self.modification = combinaison is not None

        self.setWindowTitle(t("assistant.titre_modifier") if self.modification
                            else t("assistant.titre"))
        self.setMinimumWidth(560)
        self.setModal(True)

        principale = QVBoxLayout(self)
        principale.setContentsMargins(24, 20, 24, 20)
        principale.setSpacing(14)

        self.titre_etape = QLabel("", self)
        self.titre_etape.setStyleSheet("font-size:17px; font-weight:700;")
        principale.addWidget(self.titre_etape)

        self.pages = QStackedWidget(self)
        principale.addWidget(self.pages)
        self._construire_etape1()
        self._construire_etape2()
        self._construire_etape3()
        self._construire_etape4()
        self._construire_etape5()

        # -- boutons de navigation --
        ligne = QHBoxLayout()
        self.bouton_annuler = QPushButton(t("assistant.annuler"), self)
        self.bouton_annuler.setObjectName("Secondaire")
        self.bouton_annuler.clicked.connect(self.reject)
        ligne.addWidget(self.bouton_annuler)
        ligne.addStretch(1)
        self.bouton_precedent = QPushButton(t("assistant.precedent"), self)
        self.bouton_precedent.setObjectName("Secondaire")
        self.bouton_precedent.clicked.connect(self._etape_precedente)
        ligne.addWidget(self.bouton_precedent)
        self.bouton_suivant = QPushButton(t("assistant.suivant"), self)
        self.bouton_suivant.setObjectName("Principal")
        self.bouton_suivant.clicked.connect(self._etape_suivante)
        ligne.addWidget(self.bouton_suivant)
        principale.addLayout(ligne)

        if self.modification:
            self._remplir_depuis_combinaison()
        self._afficher_etape(0)

    # -- construction des étapes --

    def _carte(self, contenu: QWidget) -> QWidget:
        carte = QFrame()
        carte.setObjectName("Carte")
        disposition = QVBoxLayout(carte)
        disposition.setContentsMargins(18, 18, 18, 18)
        disposition.setSpacing(10)
        disposition.addWidget(contenu)
        return carte

    def _construire_etape1(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        introduction = QLabel(t("assistant.etape1_intro"), page)
        introduction.setWordWrap(True)
        disposition.addWidget(introduction)
        self.champ_nb_touches = QSpinBox(page)
        self.champ_nb_touches.setRange(1, 8)
        self.champ_nb_touches.setValue(2)
        disposition.addWidget(self.champ_nb_touches, alignment=Qt.AlignmentFlag.AlignLeft)
        aide = QLabel(t("assistant.etape1_aide"), page)
        aide.setObjectName("PetitTexte")
        aide.setWordWrap(True)
        disposition.addWidget(aide)
        self.pages.addWidget(self._carte(page))

    def _construire_etape2(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        introduction = QLabel(t("assistant.etape2_intro"), page)
        introduction.setWordWrap(True)
        disposition.addWidget(introduction)

        self.radio_toutes = QRadioButton(t("assistant.condition_toutes"), page)
        self.radio_toutes.setChecked(True)
        disposition.addWidget(self.radio_toutes)

        self.radio_applications = QRadioButton(t("assistant.condition_applications"), page)
        disposition.addWidget(self.radio_applications)
        self.champ_applications = QLineEdit(page)
        self.champ_applications.setPlaceholderText(t("assistant.condition_applications_exemple"))
        self.champ_applications.setEnabled(False)
        disposition.addWidget(self.champ_applications)
        self.radio_applications.toggled.connect(self.champ_applications.setEnabled)

        self.radio_shortaction = QRadioButton(t("assistant.condition_shortaction"), page)
        disposition.addWidget(self.radio_shortaction)

        self.radio_personnalisee = QRadioButton(t("assistant.condition_personnalisee"), page)
        disposition.addWidget(self.radio_personnalisee)
        self.champ_expression = QPlainTextEdit(page)
        self.champ_expression.setPlaceholderText(t("assistant.condition_personnalisee_exemple"))
        self.champ_expression.setFixedHeight(70)
        self.champ_expression.setEnabled(False)
        disposition.addWidget(self.champ_expression)
        self.radio_personnalisee.toggled.connect(self.champ_expression.setEnabled)

        self.pages.addWidget(self._carte(page))

    def _construire_etape3(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        introduction = QLabel(t("assistant.etape3_intro"), page)
        introduction.setWordWrap(True)
        disposition.addWidget(introduction)
        self.champ_touches = ChampTouches(page)
        disposition.addWidget(self.champ_touches)
        disposition.addStretch(1)
        self.pages.addWidget(self._carte(page))

    def _construire_etape4(self):
        page = QWidget()
        disposition = QVBoxLayout(page)

        disposition.addWidget(QLabel(t("assistant.etape4_nom"), page))
        self.champ_nom = QLineEdit(page)
        self.champ_nom.setPlaceholderText(t("assistant.etape4_nom_exemple"))
        disposition.addWidget(self.champ_nom)

        disposition.addWidget(QLabel(t("assistant.etape4_description"), page))
        self.champ_description = QLineEdit(page)
        disposition.addWidget(self.champ_description)

        disposition.addWidget(QLabel(t("assistant.etape4_action"), page))
        self.choix_action = QComboBox(page)
        for type_action in actions.types_disponibles():
            self.choix_action.addItem(t(actions.ACTIONS[type_action][0]), type_action)
        self.choix_action.currentIndexChanged.connect(self._afficher_parametres_action)
        disposition.addWidget(self.choix_action)

        self.panneau_params = QWidget(page)
        self.disposition_params = QGridLayout(self.panneau_params)
        self.disposition_params.setContentsMargins(0, 0, 0, 0)
        disposition.addWidget(self.panneau_params)

        self.case_active = QCheckBox(t("assistant.etape4_active"), page)
        self.case_active.setChecked(True)
        disposition.addWidget(self.case_active)
        self.pages.addWidget(self._carte(page))

    def _construire_etape5(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        introduction = QLabel(t("assistant.etape5_intro"), page)
        introduction.setWordWrap(True)
        disposition.addWidget(introduction)
        self.recapitulatif = QPlainTextEdit(page)
        self.recapitulatif.setReadOnly(True)
        self.recapitulatif.setFixedHeight(230)
        disposition.addWidget(self.recapitulatif)
        self.pages.addWidget(self._carte(page))

    # -- paramètres dynamiques de l'action --

    def _afficher_parametres_action(self):
        while self.disposition_params.count():
            element = self.disposition_params.takeAt(0)
            if element.widget():
                element.widget().deleteLater()
        self._champs_params = {}
        type_action = self.choix_action.currentData()
        for index, (cle_i18n, type_champ) in enumerate(actions.schema(type_action)):
            nom_cle = _CLE_PARAMETRE.get(cle_i18n, cle_i18n)
            self.disposition_params.addWidget(QLabel(t(cle_i18n)), index, 0)
            champ = QLineEdit()
            if type_champ == "chemin":
                bouton = QPushButton("…")
                bouton.setObjectName("Secondaire")
                bouton.setFixedWidth(32)

                def _parcourir(champ=champ, bouton=bouton):
                    chemin, _ = QFileDialog.getOpenFileName(
                        self, t("assistant.choisir_chemin"), "", "")
                    if chemin:
                        champ.setText(chemin)
                bouton.clicked.connect(_parcourir)
                ligne = QHBoxLayout()
                ligne.addWidget(champ)
                ligne.addWidget(bouton)
                conteneur = QWidget()
                conteneur.setLayout(ligne)
                self.disposition_params.addWidget(conteneur, index, 1)
            else:
                self.disposition_params.addWidget(champ, index, 1)
            self._champs_params[nom_cle] = champ

    def _valeurs_params(self) -> dict:
        return {cle: champ.text().strip()
                for cle, champ in getattr(self, "_champs_params", {}).items()
                if champ.text().strip()}

    # -- navigation --

    def _afficher_etape(self, index: int):
        self.pages.setCurrentIndex(index)
        self.titre_etape.setText(t(f"assistant.etape{index + 1}_titre"))
        self.bouton_precedent.setVisible(index > 0)
        dernier = index == self.pages.count() - 1
        self.bouton_suivant.setText(t("assistant.enregistrer") if dernier
                                    else t("assistant.suivant"))
        if dernier:
            self._remplir_recapitulatif()

    def _etape_precedente(self):
        self._afficher_etape(max(0, self.pages.currentIndex() - 1))

    def _etape_suivante(self):
        index = self.pages.currentIndex()
        if index == 0:
            self._afficher_etape(1)
        elif index == 2:
            if not self.champ_touches.touches:
                QMessageBox.warning(self, t("assistant.touches_manquantes"),
                                    t("assistant.touches_manquantes_texte"))
                return
            nombre = int(self.champ_nb_touches.value())
            if len(self.champ_touches.touches) != nombre:
                reponse = QMessageBox.question(
                    self, t("assistant.nombre_inhabituel"),
                    t("assistant.nombre_inhabituel_texte",
                      annonce=str(nombre), reel=str(len(self.champ_touches.touches))),
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if reponse != QMessageBox.StandardButton.Yes:
                    return
            self._afficher_etape(3)
        elif index == 3:
            if not self.champ_nom.text().strip():
                QMessageBox.warning(self, t("assistant.nom_manquant"),
                                    t("assistant.nom_manquant_texte"))
                return
            if not getattr(self, "_champs_params", None):
                self._afficher_parametres_action()
            self._afficher_etape(4)
        else:
            self._enregistrer()

    # -- données --

    def _condition(self) -> Condition:
        if self.radio_applications.isChecked():
            noms = [x.strip() for x in self.champ_applications.text().split(",") if x.strip()]
            return Condition(type="applications", applications=noms)
        if self.radio_shortaction.isChecked():
            return Condition(type="shortaction")
        if self.radio_personnalisee.isChecked():
            return Condition(type="personnalisee",
                             expression=self.champ_expression.toPlainText().strip())
        return Condition(type="toutes")

    def _combinaison(self) -> Combinaison:
        if self.combinaison is None:
            self.combinaison = Combinaison(nom="")
        combinaison = self.combinaison
        combinaison.nom = self.champ_nom.text().strip()
        combinaison.description = self.champ_description.text().strip()
        combinaison.touches = list(self.champ_touches.touches)
        combinaison.action_type = self.choix_action.currentData() or "rien"
        combinaison.action_params = self._valeurs_params()
        combinaison.condition = self._condition()
        combinaison.active = self.case_active.isChecked()
        return combinaison

    def _remplir_depuis_combinaison(self):
        combinaison = self.combinaison
        self.champ_nb_touches.setValue(max(1, min(8, len(combinaison.touches))))
        condition = combinaison.condition
        boutons = {"toutes": self.radio_toutes, "applications": self.radio_applications,
                   "shortaction": self.radio_shortaction,
                   "personnalisee": self.radio_personnalisee}
        if condition.type in boutons:
            boutons[condition.type].setChecked(True)
        self.champ_applications.setText(", ".join(condition.applications))
        self.champ_expression.setPlainText(condition.expression)
        self.champ_touches.definir(combinaison.touches)
        self.champ_nom.setText(combinaison.nom)
        self.champ_description.setText(combinaison.description)
        index = self.choix_action.findData(combinaison.action_type)
        if index >= 0:
            self.choix_action.setCurrentIndex(index)
        self._afficher_parametres_action()
        for cle, valeur in (combinaison.action_params or {}).items():
            if cle in getattr(self, "_champs_params", {}):
                self._champs_params[cle].setText(str(valeur))
        self.case_active.setChecked(combinaison.active)

    def _remplir_recapitulatif(self):
        combinaison = self._combinaison()
        lignes = [
            f"{t('assistant.recap_nom')} : {combinaison.nom}",
            f"{t('assistant.recap_description')} : {combinaison.description or '—'}",
            f"{t('assistant.recap_touches')} : {combinaison.touches_affichage}",
            f"{t('assistant.recap_action')} : {t(actions.ACTIONS.get(combinaison.action_type, ('', ''))[0])}"
            + (f" ({', '.join(f'{k}={v}' for k, v in combinaison.action_params.items())})"
               if combinaison.action_params else ""),
            f"{t('assistant.recap_condition')} : {self._libelle_condition(combinaison.condition)}",
            f"{t('assistant.recap_active')} : {'✔' if combinaison.active else '✖'}",
        ]
        self.recapitulatif.setPlainText("\n\n".join(lignes))

    @staticmethod
    def _libelle_condition(condition: Condition) -> str:
        libelles = {"toutes": t("assistant.condition_toutes"),
                    "shortaction": t("assistant.condition_shortaction"),
                    "personnalisee": t("assistant.condition_personnalisee")}
        if condition.type == "applications":
            return t("assistant.recap_applications",
                     liste=", ".join(condition.applications) or "—")
        return libelles.get(condition.type, condition.type)

    def _enregistrer(self):
        combinaison = self._combinaison()
        conflits = self.magasin.conflits()
        for autre in self.magasin.liste():
            if autre.id != combinaison.id and autre.combo == combinaison.combo:
                QMessageBox.warning(
                    self, t("assistant.conflit"),
                    t("assistant.conflit_texte", nom=autre.nom))
        if self.modification:
            self.magasin.modifier(combinaison)
        else:
            self.magasin.ajouter(combinaison)
        self.accept()
