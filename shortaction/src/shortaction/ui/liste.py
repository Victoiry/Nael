"""
📋 ShortAction — Liste des combinaisons.

Table personnalisable : tri, filtre, ordre, colonnes visibles, recherche.
Chaque ligne affiche (au minimum) le nom, la description, la touche
principale, le nombre d'utilisations du jour, et les boutons
« Modifier » / « Supprimer ».
"""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView, QCheckBox, QComboBox, QFrame, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMenu, QMessageBox, QPushButton, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from ..core import actions
from ..core.i18n import t
from ..core.models import Combinaison

# colonnes disponibles (clé, libellé i18n)
COLONNES = (
    ("nom", "liste.colonne_nom"),
    ("description", "liste.colonne_description"),
    ("touches", "liste.colonne_touches"),
    ("utilisations", "liste.colonne_utilisations"),
    ("action", "liste.colonne_action"),
    ("conditions", "liste.colonne_conditions"),
    ("modifie_le", "liste.colonne_modifie_le"),
)


def _date_courte(timestamp: float) -> str:
    import datetime
    return datetime.datetime.fromtimestamp(timestamp).strftime("%d/%m/%Y")


class ListeCombinaisons(QFrame):
    """Page/liste des combinaisons, avec outils de personnalisation."""

    ouvrir_assistant = Signal(object)   # Combinaison ou None (création)

    def __init__(self, parent, magasin, stats, parametres):
        super().__init__(parent)
        self.magasin = magasin
        self.stats = stats
        self.parametres = parametres

        disposition = QVBoxLayout(self)
        disposition.setContentsMargins(0, 0, 0, 0)
        disposition.setSpacing(12)

        # -- barre d'outils --
        outils = QHBoxLayout()
        self.champ_recherche = QLineEdit()
        self.champ_recherche.setPlaceholderText(t("liste.rechercher"))
        self.champ_recherche.textChanged.connect(self._rafraichir)
        outils.addWidget(self.champ_recherche, 2)

        self.choix_filtre = QComboBox()
        self.choix_filtre.addItems([
            t("liste.filtre_toutes"), t("liste.filtre_actives"),
            t("liste.filtre_inactives"), t("liste.filtre_avec_action"),
            t("liste.filtre_sans_action"),
        ])
        self.choix_filtre.currentIndexChanged.connect(self._rafraichir)
        outils.addWidget(self.choix_filtre, 1)

        self.choix_tri = QComboBox()
        for cle, libelle in (("modifie_le", "liste.tri_modifie"),
                             ("nom", "liste.tri_nom"),
                             ("touches", "liste.tri_touches"),
                             ("utilisations", "liste.tri_utilisations")):
            self.choix_tri.addItem(t(libelle), cle)
        self.choix_tri.currentIndexChanged.connect(self._rafraichir)
        outils.addWidget(self.choix_tri, 1)

        self.bouton_ordre = QPushButton("↓", self)
        self.bouton_ordre.setObjectName("Secondaire")
        self.bouton_ordre.setFixedWidth(36)
        self.bouton_ordre.setToolTip(t("liste.ordre_inverto"))
        self.bouton_ordre.clicked.connect(self._inverser_ordre)
        outils.addWidget(self.bouton_ordre)

        self.bouton_colonnes = QPushButton(t("liste.colonnes"), self)
        self.bouton_colonnes.setObjectName("Secondaire")
        self.bouton_colonnes.clicked.connect(self._menu_colonnes)
        outils.addWidget(self.bouton_colonnes)

        disposition.addLayout(outils)

        # -- table --
        self.table = QTableWidget()
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        disposition.addWidget(self.table, 1)

        self.message_vide = QLabel(t("liste.vide"), self)
        self.message_vide.setObjectName("PetitTexte")
        self.message_vide.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disposition.addWidget(self.message_vide)

        self._rafraichir()

    # -- données --

    def combinaisons_filtrees(self):
        recherche = self.champ_recherche.text().strip().lower()
        resultat = self.magasin.liste()
        index_filtre = self.choix_filtre.currentIndex()
        if index_filtre == 1:
            resultat = [c for c in resultat if c.active]
        elif index_filtre == 2:
            resultat = [c for c in resultat if not c.active]
        elif index_filtre == 3:
            resultat = [c for c in resultat if c.action_type != "rien"]
        elif index_filtre == 4:
            resultat = [c for c in resultat if c.action_type == "rien"]
        if recherche:
            resultat = [c for c in resultat
                        if recherche in c.nom.lower()
                        or recherche in c.description.lower()
                        or recherche in c.combo.lower()
                        or recherche in c.touches_affichage.lower()]
        cle_tri = self.choix_tri.currentData() or "modifie_le"
        if cle_tri == "nom":
            resultat.sort(key=lambda c: c.nom.lower())
        elif cle_tri == "touches":
            resultat.sort(key=lambda c: c.combo)
        elif cle_tri == "utilisations":
            resultat.sort(key=lambda c: self.stats.utilisations_aujourdhui(c.id))
        else:
            resultat.sort(key=lambda c: c.modifie_le)
        if self.parametres.ordre_desc:
            resultat.reverse()
        return resultat

    # -- affichage --

    def _colonnes_visibles(self):
        visibles = [cle for cle, _ in COLONNES if cle in self.parametres.colonnes_visibles]
        return visibles or ["nom"]

    def _entete(self, cle: str) -> str:
        return t(dict(COLONNES)[cle])

    def _rafraichir(self):
        combinaisons = self.combinaisons_filtrees()
        colonnes = self._colonnes_visibles()
        colonnes_totales = len(colonnes) + 2  # + actions

        self.table.clear()
        self.table.setColumnCount(colonnes_totales)
        entetes = [self._entete(cle) for cle in colonnes] + ["", ""]
        self.table.setHorizontalHeaderLabels(entetes)

        self.table.setRowCount(len(combinaisons))
        for ligne, combinaison in enumerate(combinaisons):
            utilisations = self.stats.utilisations_aujourdhui(combinaison.id)
            valeurs = []
            for cle in colonnes:
                if cle == "nom":
                    valeurs.append(self._item_texte(combinaison.nom))
                elif cle == "description":
                    valeurs.append(self._item_texte(combinaison.description or "—"))
                elif cle == "touches":
                    valeur = self._item_texte(combinaison.touches_affichage)
                    valeur.setToolTip(combinaison.combo)
                    valeurs.append(valeur)
                elif cle == "utilisations":
                    valeur = self._item_texte(str(utilisations))
                    valeur.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    valeurs.append(valeur)
                elif cle == "action":
                    valeurs.append(self._item_texte(
                        t(actions.ACTIONS.get(combinaison.action_type, ("?", []))[0])))
                elif cle == "conditions":
                    valeurs.append(self._item_texte(self._libelle_condition(combinaison)))
                elif cle == "modifie_le":
                    valeurs.append(self._item_texte(_date_courte(combinaison.modifie_le)))
                else:
                    valeurs.append(self._item_texte(""))
            for colonne, item in enumerate(valeurs):
                self.table.setItem(ligne, colonne, item)

            bouton_modifier = QPushButton(t("liste.modifier"), self.table)
            bouton_modifier.setObjectName("Lien")
            bouton_modifier.clicked.connect(
                lambda _, c=combinaison: self.ouvrir_assistant.emit(c))
            self.table.setCellWidget(ligne, len(colonnes), bouton_modifier)

            bouton_supprimer = QPushButton(t("liste.supprimer"), self.table)
            bouton_supprimer.setObjectName("Lien")
            bouton_supprimer.setStyleSheet("color:#d9534f;")
            bouton_supprimer.clicked.connect(
                lambda _, c=combinaison: self._demander_suppression(c))
            self.table.setCellWidget(ligne, len(colonnes) + 1, bouton_supprimer)

        self.message_vide.setVisible(len(combinaisons) == 0)
        self.table.setVisible(len(combinaisons) > 0)

    def _item_texte(self, texte: str) -> QTableWidgetItem:
        item = QTableWidgetItem(texte)
        item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
        return item

    @staticmethod
    def _libelle_condition(combinaison: Combinaison) -> str:
        condition = combinaison.condition
        if condition.type == "applications":
            return t("liste.condition_applications",
                     liste=", ".join(condition.applications) or "—")
        if condition.type == "shortaction":
            return t("liste.condition_shortaction")
        if condition.type == "personnalisee":
            return t("liste.condition_personnalisee")
        return t("liste.condition_toutes")

    # -- interactions --

    def _demander_suppression(self, combinaison: Combinaison):
        reponse = QMessageBox.question(
            self, t("liste.supprimer"),
            t("liste.supprimer_confirmation", nom=combinaison.nom),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reponse == QMessageBox.StandardButton.Yes:
            self.magasin.supprimer(combinaison.id)
            self._rafraichir()

    def _inverser_ordre(self):
        self.parametres.ordre_desc = not self.parametres.ordre_desc
        self.bouton_ordre.setText("↑" if self.parametres.ordre_desc else "↓")
        self._rafraichir()

    def _menu_colonnes(self):
        menu = QMenu(self)
        for cle, libelle in COLONNES:
            action_menu = menu.addAction(t(libelle))
            action_menu.setCheckable(True)
            action_menu.setChecked(cle in self.parametres.colonnes_visibles)

            def _basculer(cochee, choix=cle):
                visibles = set(self.parametres.colonnes_visibles)
                if cochee:
                    visibles.add(choix)
                else:
                    visibles.discard(choix)
                self.parametres.colonnes_visibles = [c for c, _ in COLONNES if c in visibles]
                self._rafraichir()

            action_menu.triggered.connect(_basculer)
        menu.exec(self.bouton_colonnes.mapToGlobal(self.bouton_colonnes.rect().bottomLeft()))
