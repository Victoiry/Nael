"""
⚙️ ShortAction — Page Paramètres.

Huit catégories, conformément au cahier des charges :
Général, Apparence, Langue, Clavier, Combinaisons, Tutoriel, Données, Avancé.
"""

import subprocess
import sys

import PySide6
from PySide6 import QtCore
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCheckBox, QColorDialog, QComboBox, QFileDialog, QFrame, QGridLayout,
    QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMessageBox, QPushButton,
    QSlider, QTabWidget, QVBoxLayout, QWidget,
)

from .. import __version__
from ..core.i18n import LANGUES, t
from ..core.settings import chemin_parametres, sauvegarder_parametres
from ..core.store import dossier_donnees

from . import liste as module_liste


class PageReglages(QWidget):
    """Toutes les préférences de ShortAction."""

    apparence_changee = Signal()      # à reconnecter : QSS + tailles
    langue_changee = Signal(str)      # code de langue
    profil_change = Signal(str)       # nom du profil

    def __init__(self, parent, contexte):
        super().__init__(parent)
        self.contexte = contexte          # objet Application (moteur, magasin…)
        self.parametres = contexte.parametres

        disposition = QVBoxLayout(self)
        disposition.setContentsMargins(0, 0, 0, 0)

        titre = QLabel(t("reglages.titre"), self)
        titre.setStyleSheet("font-size:20px; font-weight:700;")
        disposition.addWidget(titre)

        self.onglets = QTabWidget(self)
        disposition.addWidget(self.onglets, 1)
        self._construire_general()
        self._construire_apparence()
        self._construire_langue()
        self._construire_clavier()
        self._construire_combinaisons()
        self._construire_tutoriel()
        self._construire_donnees()
        self._construire_avance()

    # -- helpers --

    def _carte(self, disposition: QVBoxLayout):
        carte = QFrame()
        carte.setObjectName("Carte")
        disposition_carte = QVBoxLayout(carte)
        disposition_carte.setContentsMargins(18, 18, 18, 18)
        disposition_carte.setSpacing(10)
        disposition.addWidget(carte)
        disposition.addStretch(1)
        return disposition_carte

    def _sauvegarder(self):
        sauvegarder_parametres(self.parametres)

    # -- Général --

    def _construire_general(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        contenu = self._carte(disposition)

        contenu.addWidget(QLabel(t("reglages.profil"), page))
        ligne = QHBoxLayout()
        self.choix_profil = QComboBox(page)
        self.choix_profil.currentTextChanged.connect(self._changer_profil)
        ligne.addWidget(self.choix_profil)
        bouton_nouveau = QPushButton(t("reglages.profil_nouveau"), page)
        bouton_nouveau.setObjectName("Secondaire")
        bouton_nouveau.clicked.connect(self._nouveau_profil)
        ligne.addWidget(bouton_nouveau)
        contenu.addLayout(ligne)
        aide = QLabel(t("reglages.profil_aide"), page)
        aide.setObjectName("PetitTexte")
        aide.setWordWrap(True)
        contenu.addWidget(aide)

        self.case_notifications = QCheckBox(t("reglages.notifications"), page)
        self.case_notifications.setChecked(self.parametres.notifications)
        self.case_notifications.toggled.connect(self._sur_notifications)
        contenu.addWidget(self.case_notifications)

        if sys.platform == "darwin":
            info = QLabel(t("reglages.lancement_auto_macos"), page)
            info.setObjectName("PetitTexte")
            info.setWordWrap(True)
            contenu.addWidget(info)

        self.onglets.addTab(page, t("reglages.onglet_general"))
        self._rafraichir_profils()

    def _changer_profil(self, nom: str):
        if nom and nom != self.parametres.profil:
            self.parametres.profil = nom
            self._sauvegarder()
            self.profil_change.emit(nom)

    def _nouveau_profil(self):
        nom, ok = QInputDialog.getText(self, t("reglages.profil_nouveau"),
                                       t("reglages.profil_nom_demande"))
        if not ok:
            return
        nom = nom.strip()
        if not nom or nom.lower() in ("default", "défaut"):
            QMessageBox.warning(self, t("reglages.profil_invalide"),
                                t("reglages.profil_invalide_texte"))
            return
        self.contexte.changer_profil(nom)
        self._rafraichir_profils(nouveau=nom)

    def _rafraichir_profils(self, nouveau: str = None):
        self.choix_profil.blockSignals(True)
        self.choix_profil.clear()
        profils = self.contexte.magasin.profils_disponibles()
        self.choix_profil.addItems(profils)
        cible = nouveau or self.parametres.profil
        index = self.choix_profil.findText(cible)
        if index >= 0:
            self.choix_profil.setCurrentIndex(index)
        self.choix_profil.blockSignals(False)

    def _sur_notifications(self, actif: bool):
        self.parametres.notifications = actif
        self._sauvegarder()

    # -- Apparence --

    def _construire_apparence(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        contenu = self._carte(disposition)

        contenu.addWidget(QLabel(t("reglages.theme"), page))
        self.choix_theme = QComboBox(page)
        self.choix_theme.addItem(t("reglages.theme_clair"), "clair")
        self.choix_theme.addItem(t("reglages.theme_sombre"), "sombre")
        index = self.choix_theme.findData(self.parametres.theme)
        if index >= 0:
            self.choix_theme.setCurrentIndex(index)
        self.choix_theme.currentIndexChanged.connect(self._sur_theme)
        contenu.addWidget(self.choix_theme)

        contenu.addWidget(QLabel(t("reglages.couleur_accent"), page))
        ligne_accent = QHBoxLayout()
        self.apercu_accent = QLabel(page)
        self.apercu_accent.setFixedSize(26, 26)
        ligne_accent.addWidget(self.apercu_accent)
        bouton_accent = QPushButton(t("reglages.couleur_choisir"), page)
        bouton_accent.setObjectName("Secondaire")
        bouton_accent.clicked.connect(self._choisir_accent)
        ligne_accent.addWidget(bouton_accent)
        contenu.addLayout(ligne_accent)
        self._peindre_apercu_accent()

        contenu.addWidget(QLabel(t("reglages.taille"), page))
        self.curseur_taille = QSlider(Qt.Orientation.Horizontal, page)
        self.curseur_taille.setRange(80, 150)
        self.curseur_taille.setSingleStep(5)
        self.curseur_taille.setValue(self.parametres.taille_interface)
        self.curseur_taille.valueChanged.connect(self._sur_taille)
        self.curseur_taille.sliderReleased.connect(self._curseur_taille_relache)
        contenu.addWidget(self.curseur_taille)
        self.label_taille = QLabel(f"{self.parametres.taille_interface} %", page)
        contenu.addWidget(self.label_taille)

        contenu.addWidget(QLabel(t("reglages.densite"), page))
        self.choix_densite = QComboBox(page)
        self.choix_densite.addItem(t("reglages.densite_compacte"), "compacte")
        self.choix_densite.addItem(t("reglages.densite_confortable"), "confortable")
        index = self.choix_densite.findData(self.parametres.densite)
        if index >= 0:
            self.choix_densite.setCurrentIndex(index)
        self.choix_densite.currentIndexChanged.connect(self._sur_densite)
        contenu.addWidget(self.choix_densite)

        self.case_animations = QCheckBox(t("reglages.animations"), page)
        self.case_animations.setChecked(self.parametres.animations)
        self.case_animations.toggled.connect(self._sur_animations)
        contenu.addWidget(self.case_animations)

        self.onglets.addTab(page, t("reglages.onglet_apparence"))

    def _peindre_apercu_accent(self):
        self.apercu_accent.setStyleSheet(
            f"background:{self.parametres.couleur_accent}; border-radius:13px;")

    def _choisir_accent(self):
        couleur = QColorDialog.getColor(QColor(self.parametres.couleur_accent), self,
                                        t("reglages.couleur_choisir"))
        if couleur.isValid():
            self.parametres.couleur_accent = couleur.name()
            self._peindre_apercu_accent()
            self._sauvegarder()
            self.apparence_changee.emit()

    def _sur_theme(self, _index):
        self.parametres.theme = self.choix_theme.currentData() or "clair"
        self._sauvegarder()
        self.apparence_changee.emit()

    def _sur_taille(self, valeur: int):
        self.label_taille.setText(f"{valeur} %")

    def _curseur_taille_relache(self, valeur: int):
        self.parametres.taille_interface = valeur
        self._sauvegarder()
        self.apparence_changee.emit()

    def _sur_densite(self, _index):
        self.parametres.densite = self.choix_densite.currentData() or "confortable"
        self._sauvegarder()
        self.apparence_changee.emit()

    def _sur_animations(self, actif: bool):
        self.parametres.animations = actif
        self._sauvegarder()

    # -- Langue --

    def _construire_langue(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        contenu = self._carte(disposition)
        contenu.addWidget(QLabel(t("reglages.langue"), page))
        self.choix_langue = QComboBox(page)
        for code, nom in LANGUES.items():
            self.choix_langue.addItem(nom, code)
        index = self.choix_langue.findData(self.parametres.langue)
        if index >= 0:
            self.choix_langue.setCurrentIndex(index)
        self.choix_langue.currentIndexChanged.connect(self._sur_langue)
        contenu.addWidget(self.choix_langue)
        aide = QLabel(t("reglages.langue_aide"), page)
        aide.setObjectName("PetitTexte")
        aide.setWordWrap(True)
        contenu.addWidget(aide)
        self.onglets.addTab(page, t("reglages.onglet_langue"))

    def _sur_langue(self, _index):
        code = self.choix_langue.currentData()
        if code and code != self.parametres.langue:
            self.parametres.langue = code
            self._sauvegarder()
            self.langue_changee.emit(code)

    # -- Clavier --

    def _construire_clavier(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        contenu = self._carte(disposition)

        contenu.addWidget(QLabel(t("reglages.backend"), page))
        self.choix_backend = QComboBox(page)
        self.choix_backend.addItem(t("reglages.backend_auto"), "auto")
        self.choix_backend.addItem("macOS (CGEventTap)", "macos")
        self.choix_backend.addItem("Windows (keyboard)", "windows")
        self.choix_backend.addItem(t("reglages.backend_simulation"), "simulation")
        index = self.choix_backend.findData(self.parametres.backend)
        if index >= 0:
            self.choix_backend.setCurrentIndex(index)
        self.choix_backend.currentIndexChanged.connect(self._sur_backend)
        contenu.addWidget(self.choix_backend)
        aide = QLabel(t("reglages.backend_aide"), page)
        aide.setObjectName("PetitTexte")
        aide.setWordWrap(True)
        contenu.addWidget(aide)

        self.case_entree_securisee = QCheckBox(t("reglages.avertir_entree_securisee"), page)
        self.case_entree_securisee.setChecked(self.parametres.avertir_entree_securisee)
        self.case_entree_securisee.toggled.connect(self._sur_entree_securisee)
        contenu.addWidget(self.case_entree_securisee)

        self.onglets.addTab(page, t("reglages.onglet_clavier"))

    def _sur_backend(self, _index):
        self.parametres.backend = self.choix_backend.currentData() or "auto"
        self._sauvegarder()

    def _sur_entree_securisee(self, actif: bool):
        self.parametres.avertir_entree_securisee = actif
        self._sauvegarder()

    # -- Combinaisons --

    def _construire_combinaisons(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        contenu = self._carte(disposition)

        contenu.addWidget(QLabel(t("reglages.tri_defaut"), page))
        self.choix_tri = QComboBox(page)
        for cle, libelle in (("modifie_le", "liste.tri_modifie"),
                             ("nom", "liste.tri_nom"),
                             ("touches", "liste.tri_touches"),
                             ("utilisations", "liste.tri_utilisations")):
            self.choix_tri.addItem(t(libelle), cle)
        index = self.choix_tri.findData(self.parametres.tri)
        if index >= 0:
            self.choix_tri.setCurrentIndex(index)
        self.choix_tri.currentIndexChanged.connect(self._sur_tri)
        contenu.addWidget(self.choix_tri)

        contenu.addWidget(QLabel(t("reglages.colonnes"), page))
        self.cases_colonnes = {}
        for cle, libelle in module_liste.COLONNES:
            case = QCheckBox(t(libelle), page)
            case.setChecked(cle in self.parametres.colonnes_visibles)
            case.toggled.connect(lambda actif, c=cle: self._sur_colonne(c, actif))
            self.cases_colonnes[cle] = case
            contenu.addWidget(case)

        self.onglets.addTab(page, t("reglages.onglet_combinaisons"))

    def _sur_tri(self, _index):
        self.parametres.tri = self.choix_tri.currentData() or "modifie_le"
        self._sauvegarder()

    def _sur_colonne(self, cle: str, actif: bool):
        visibles = list(self.parametres.colonnes_visibles)
        if actif and cle not in visibles:
            visibles.append(cle)
        if not actif and cle in visibles:
            visibles.remove(cle)
        self.parametres.colonnes_visibles = visibles
        self._sauvegarder()

    # -- Tutoriel --

    def _construire_tutoriel(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        contenu = self._carte(disposition)

        bouton = QPushButton(t("reglages.tutoriel_revoir"), page)
        bouton.setObjectName("Principal")
        bouton.clicked.connect(self.contexte.lancer_tutoriel)
        contenu.addWidget(bouton, alignment=Qt.AlignmentFlag.AlignLeft)

        self.case_tutoriel_prochain = QCheckBox(t("reglages.tutoriel_reafficher"), page)
        self.case_tutoriel_prochain.setChecked(not self.parametres.tutoriel_vu)
        self.case_tutoriel_prochain.toggled.connect(self._sur_tutoriel_prochain)
        contenu.addWidget(self.case_tutoriel_prochain)

        self.onglets.addTab(page, t("reglages.onglet_tutoriel"))

    def _sur_tutoriel_prochain(self, coche: bool):
        self.parametres.tutoriel_vu = not coche
        self._sauvegarder()

    # -- Données --

    def _construire_donnees(self):
        page = QWidget()
        disposition = QVBoxLayout(page)
        contenu = self._carte(disposition)

        contenu.addWidget(QLabel(t("reglages.donnees_emplacement"), page))
        ligne = QHBoxLayout()
        champ_chemin = QLineEdit(str(dossier_donnees()), page)
        champ_chemin.setReadOnly(True)
        ligne.addWidget(champ_chemin)
        bouton_ouvrir = QPushButton(t("reglages.ouvrir_dossier"), page)
        bouton_ouvrir.setObjectName("Secondaire")
        bouton_ouvrir.clicked.connect(self._ouvrir_dossier_donnees)
        ligne.addWidget(bouton_ouvrir)
        contenu.addLayout(ligne)

        ligne_export = QHBoxLayout()
        bouton_exporter = QPushButton(t("reglages.profil_exporter"), page)
        bouton_exporter.setObjectName("Secondaire")
        bouton_exporter.clicked.connect(self._exporter_profil)
        ligne_export.addWidget(bouton_exporter)
        bouton_importer = QPushButton(t("reglages.profil_importer"), page)
        bouton_importer.setObjectName("Secondaire")
        bouton_importer.clicked.connect(self._importer_profil)
        ligne_export.addWidget(bouton_importer)
        contenu.addLayout(ligne_export)

        ligne_reglages = QHBoxLayout()
        bouton_export_reglages = QPushButton(t("reglages.reglages_exporter"), page)
        bouton_export_reglages.setObjectName("Secondaire")
        bouton_export_reglages.clicked.connect(self._exporter_reglages)
        ligne_reglages.addWidget(bouton_export_reglages)
        bouton_import_reglages = QPushButton(t("reglages.reglages_importer"), page)
        bouton_import_reglages.setObjectName("Secondaire")
        bouton_import_reglages.clicked.connect(self._importer_reglages)
        ligne_reglages.addWidget(bouton_import_reglages)
        contenu.addLayout(ligne_reglages)

        bouton_reinitialiser = QPushButton(t("reglages.tout_reinitialiser"), page)
        bouton_reinitialiser.setObjectName("Danger")
        bouton_reinitialiser.clicked.connect(self._tout_reinitialiser)
        contenu.addWidget(bouton_reinitialiser, alignment=Qt.AlignmentFlag.AlignLeft)

        self.onglets.addTab(page, t("reglages.onglet_donnees"))

    def _ouvrir_dossier_donnees(self):
        dossier = dossier_donnees()
        dossier.mkdir(parents=True, exist_ok=True)
        if sys.platform == "darwin":
            subprocess.Popen(["open", str(dossier)])
        elif sys.platform.startswith("win"):
            subprocess.Popen(["explorer", str(dossier)])
        else:
            subprocess.Popen(["xdg-open", str(dossier)])

    def _exporter_profil(self):
        chemin, _ = QFileDialog.getSaveFileName(
            self, t("reglages.profil_exporter"), "shortaction-profil.json", "*.json")
        if not chemin:
            return
        try:
            self.contexte.magasin.exporter(chemin)
            QMessageBox.information(self, t("reglages.exporte"),
                                    t("reglages.exporte_texte", chemin=chemin))
        except OSError as erreur:
            QMessageBox.critical(self, "✖", str(erreur))

    def _importer_profil(self):
        chemin, _ = QFileDialog.getOpenFileName(
            self, t("reglages.profil_importer"), "", "*.json")
        if not chemin:
            return
        try:
            ajoutes = self.contexte.magasin.importer(chemin)
        except (OSError, ValueError) as erreur:
            QMessageBox.critical(self, "✖", str(erreur))
            return
        QMessageBox.information(self, t("reglages.importe"),
                                t("reglages.importe_texte", nombre=str(ajoutes)))
        self._rafraichir_profils()
        self.contexte.tout_rafraichir()

    def _exporter_reglages(self):
        chemin, _ = QFileDialog.getSaveFileName(
            self, t("reglages.reglages_exporter"), "shortaction-parametres.json", "*.json")
        if chemin:
            chemin_parametres().parent.mkdir(parents=True, exist_ok=True)
            import json
            from pathlib import Path
            Path(chemin).write_text(
                json.dumps(self.parametres.to_dict(), ensure_ascii=False, indent=2),
                encoding="utf-8")

    def _importer_reglages(self):
        from ..core.settings import Parametres
        chemin, _ = QFileDialog.getOpenFileName(
            self, t("reglages.reglages_importer"), "", "*.json")
        if not chemin:
            return
        import json
        try:
            donnees = json.loads(open(chemin, encoding="utf-8").read())
        except (OSError, json.JSONDecodeError):
            QMessageBox.critical(self, "✖", t("reglages.fichier_invalide"))
            return
        self.contexte.appliquer_parametres(Parametres.from_dict(donnees))

    def _tout_reinitialiser(self):
        premiere = QMessageBox.question(
            self, t("reglages.tout_reinitialiser"),
            t("reglages.tout_reinitialiser_confirmation"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if premiere != QMessageBox.StandardButton.Yes:
            return
        seconde = QMessageBox.question(
            self, t("reglages.tout_reinitialiser"),
            t("reglages.tout_reinitialiser_confirmation_2"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if seconde != QMessageBox.StandardButton.Yes:
            return
        self.contexte.reinitialiser_tout()
        QMessageBox.information(self, t("reglages.reinitialise"),
                                t("reglages.reinitialise_texte"))

    # -- Avancé --

    def _construire_avance(self):
        page = QWidget()
        disposition = QVBoxLayout(page)

        titre_info = QLabel(t("reglages.infos_techniques"), page)
        titre_info.setStyleSheet("font-weight:700;")
        disposition.addWidget(titre_info)
        from PySide6.QtWidgets import QPlainTextEdit
        self.champ_infos = QPlainTextEdit(page)
        self.champ_infos.setReadOnly(True)
        self.champ_infos.setFixedHeight(150)
        disposition.addWidget(self.champ_infos)

        titre_perm = QLabel(t("reglages.permissions_macos"), page)
        titre_perm.setStyleSheet("font-weight:700;")
        disposition.addWidget(titre_perm)
        ligne_perm = QHBoxLayout()
        bouton_verifier = QPushButton(t("reglages.permission_verifier"), page)
        bouton_verifier.setObjectName("Secondaire")
        bouton_verifier.clicked.connect(self._verifier_permission)
        ligne_perm.addWidget(bouton_verifier)
        bouton_demander = QPushButton(t("reglages.permission_demander"), page)
        bouton_demander.setObjectName("Secondaire")
        bouton_demander.clicked.connect(self._demander_permission)
        ligne_perm.addWidget(bouton_demander)
        bouton_reglages = QPushButton(t("reglages.permission_ouvrir"), page)
        bouton_reglages.setObjectName("Secondaire")
        bouton_reglages.clicked.connect(self._ouvrir_reglages_macos)
        ligne_perm.addWidget(bouton_reglages)
        disposition.addLayout(ligne_perm)
        self.label_permission = QLabel("", page)
        self.label_permission.setObjectName("PetitTexte")
        self.label_permission.setWordWrap(True)
        disposition.addWidget(self.label_permission)

        titre_journal = QLabel(t("reglages.journal"), page)
        titre_journal.setStyleSheet("font-weight:700;")
        disposition.addWidget(titre_journal)
        from PySide6.QtWidgets import QListWidget
        self.liste_journal = QListWidget(page)
        self.liste_journal.setFixedHeight(160)
        disposition.addWidget(self.liste_journal)
        bouton_effacer = QPushButton(t("reglages.journal_effacer"), page)
        bouton_effacer.setObjectName("Secondaire")
        bouton_effacer.clicked.connect(
            lambda: (self.liste_journal.clear(), self.contexte.effacer_journal()))
        disposition.addWidget(bouton_effacer, alignment=Qt.AlignmentFlag.AlignLeft)
        disposition.addStretch(1)

        self.rafraichir_infos()
        self.onglets.addTab(page, t("reglages.onglet_avance"))

    def rafraichir_infos(self):
        moteur = self.contexte.moteur
        backend = moteur.backend.nom if moteur.backend else t("reglages.aucun")
        combinaison = self.contexte.magasin.liste()
        self.champ_infos.setPlainText(
            f"ShortAction {__version__}\n"
            f"Python {sys.version.split()[0]} · Qt {QtCore.__version__} · PySide {PySide6.__version__}\n"
            f"{t('reglages.plateforme')} : {sys.platform}\n"
            f"{t('reglages.backend_courant')} : {backend}\n"
            f"{t('reglages.donnees')} : {dossier_donnees()}\n"
            f"{t('reglages.combinaisons_count', nombre=str(len(combinaison)))}\n"
            f"{t('reglages.profil_courant')} : {self.contexte.magasin.profil}"
        )

    def _verifier_permission(self):
        moteur = self.contexte.moteur
        if moteur.backend is None:
            from ..input import creer_backend
            moteur.backend = creer_backend(self.parametres)
        if moteur.backend is None:
            self.label_permission.setText("✖ " + t("reglages.aucun"))
            return
        statut = moteur.backend.statut_permissions()
        if statut.get("ok"):
            self.label_permission.setText("✔ " + t("reglages.permission_ok"))
        else:
            self.label_permission.setText("✖ " + statut.get("message", ""))

    def _demander_permission(self):
        moteur = self.contexte.moteur
        if moteur.backend is not None and moteur.backend.demander_permission():
            self.label_permission.setText(t("reglages.permission_demandee"))
        else:
            self.label_permission.setText(t("reglages.permission_indisponible"))

    def _ouvrir_reglages_macos(self):
        if sys.platform == "darwin":
            subprocess.Popen([
                "open",
                "x-apple.systempreferences:com.apple.preference.security?Privacy_ListenEvent",
            ])
        else:
            self.label_permission.setText(t("reglages.permission_indisponible"))
