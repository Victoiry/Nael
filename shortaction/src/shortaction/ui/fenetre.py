"""
🏠 ShortAction — Fenêtre principale.

Barre latérale (Tableau de bord → Créer une combinaison → Test,
Paramètres épinglé en bas), tableau de bord avec statistiques et liste
des combinaisons, cablage du moteur de raccourcis et premier lancement
(tutoriel + question Windows).
"""

import sys
from collections import deque

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QButtonGroup, QFrame, QGridLayout, QHBoxLayout, QLabel, QMainWindow,
    QMessageBox, QPushButton, QScrollArea, QSizePolicy, QStackedWidget,
    QVBoxLayout, QWidget,
)

from .. import __version__
from ..core.i18n import t, traducteur
from ..core.models import Combinaison
from ..core.settings import Parametres, sauvegarder_parametres
from ..core.stats import Statistiques
from ..core.store import Magasin, dossier_donnees
from .assistant import AssistantCombinaison
from .graphique import GrapheBarres
from .liste import ListeCombinaisons
from .reglages import PageReglages
from .test import PageTest
from .theme import construire_qss
from .tutoriel import Tutoriel


def _carte(titre: str, parent=None) -> tuple:
    """Petite carte avec un titre ; renvoie (carte, disposition)."""
    carte = QFrame(parent)
    carte.setObjectName("Carte")
    disposition = QVBoxLayout(carte)
    disposition.setContentsMargins(18, 14, 18, 14)
    disposition.setSpacing(6)
    etiquette = QLabel(titre, carte)
    etiquette.setObjectName("CarteTitre")
    disposition.addWidget(etiquette)
    return carte, disposition


class FenetrePrincipale(QMainWindow):
    """Fenêtre unique de ShortAction (tableau de bord + navigation)."""

    def __init__(self, application_qt, demarrer_capture=True):
        super().__init__()
        self.qapp = application_qt

        # -- contexte applicatif --
        self.parametres = Parametres()
        try:
            from ..core.settings import charger_parametres
            self.parametres = charger_parametres()
        except Exception:  # noqa: BLE001
            pass
        traducteur.changer_langue(self.parametres.langue)

        from ..core.engine import MoteurRaccourcis
        self.magasin = Magasin(profil=self.parametres.profil)
        self.stats = Statistiques()
        self.moteur = MoteurRaccourcis(self.magasin, self.stats, self.parametres)
        self.journal = deque(maxlen=200)

        self.setWindowTitle(f"ShortAction 1.0 — Atelier")
        self.resize(1060, 700)
        self.setMinimumSize(860, 580)

        self._construire()
        self._cabler_moteur()
        if demarrer_capture:
            self._demarrer_capture_init()

        # pompage du run loop macOS + surveillance de l'entrée sécurisée
        self._minuteur_macos = QTimer(self)
        self._minuteur_macos.timeout.connect(self._pomper_backend)
        self._minuteur_macos.start(15)
        self._minuteur_securise = QTimer(self)
        self._minuteur_securise.timeout.connect(self._verifier_entree_securisee)
        self._minuteur_securise.start(2000)

    # ==================================================================
    # Construction de l'interface
    # ==================================================================

    def _construire(self):
        central = QWidget()
        disposition = QHBoxLayout(central)
        disposition.setContentsMargins(0, 0, 0, 0)
        disposition.setSpacing(0)

        # -- barre latérale --
        barre = QFrame()
        barre.setObjectName("BarreLaterale")
        barre.setFixedWidth(248)
        barre_disposition = QVBoxLayout(barre)
        barre_disposition.setContentsMargins(14, 18, 14, 14)
        barre_disposition.setSpacing(6)

        titre = QLabel("⌨️ ShortAction", barre)
        titre.setStyleSheet("font-size:17px; font-weight:700; padding:4px 6px;")
        barre_disposition.addWidget(titre)
        sous_titre = QLabel(f"v{__version__} · Atelier", barre)
        sous_titre.setObjectName("PetitTexte")
        sous_titre.setStyleSheet("padding:0 6px 10px 6px;")
        barre_disposition.addWidget(sous_titre)

        self.groupe_nav = QButtonGroup(self)
        self.groupe_nav.setExclusive(True)
        self.boutons_nav = {}
        for cle, icone, libelle in (
            ("tableau", "📊", t("nav.tableau")),
            ("creer", "✨", t("nav.creer")),
            ("test", "🧪", t("nav.test")),
        ):
            bouton = QPushButton(f"{icone}  {libelle}", barre)
            bouton.setObjectName("NavBouton")
            bouton.setCheckable(True)
            bouton.setCursor(Qt.CursorShape.PointingHandCursor)
            self.groupe_nav.addButton(bouton)
            bouton.clicked.connect(lambda _, c=cle: self._afficher_page(c))
            barre_disposition.addWidget(bouton)
            self.boutons_nav[cle] = bouton
        barre_disposition.addStretch(1)

        # état de la capture (cliquable pour démarrer/arrêter)
        self.bouton_capture = QPushButton(barre)
        self.bouton_capture.setObjectName("EtatCapture")
        self.bouton_capture.setCursor(Qt.CursorShape.PointingHandCursor)
        self.bouton_capture.clicked.connect(self._basculer_capture_globale)
        barre_disposition.addWidget(self.bouton_capture)

        # Paramètres épinglé en bas
        self.bouton_parametres = QPushButton(f"⚙️  {t('nav.parametres')}", barre)
        self.bouton_parametres.setObjectName("NavBouton")
        self.bouton_parametres.setCheckable(True)
        self.bouton_parametres.setCursor(Qt.CursorShape.PointingHandCursor)
        self.bouton_parametres.clicked.connect(lambda: self._afficher_page("reglages"))
        barre_disposition.addWidget(self.bouton_parametres)

        disposition.addWidget(barre)

        # -- pages --
        self.pages = QStackedWidget()
        self.page_tableau = self._construire_tableau_de_bord()
        self.pages.addWidget(self._entourer_de_marge(self.page_tableau))
        self.page_creer = self._construire_page_creation()
        self.pages.addWidget(self.page_creer)
        self.page_test = PageTest(self, self.moteur)
        self.pages.addWidget(self._entourer_de_marge(self.page_test))
        self.page_reglages = PageReglages(self, self)
        self.page_reglages.apparence_changee.connect(self.appliquer_apparence)
        self.page_reglages.langue_changee.connect(self._langue_changee)
        self.page_reglages.profil_change.connect(self._profil_change)
        self.pages.addWidget(self.page_reglages)
        disposition.addWidget(self.pages, 1)

        self.setCentralWidget(central)
        self._afficher_page("tableau")

    def _entourer_de_marge(self, widget: QWidget) -> QWidget:
        contenant = QWidget()
        disposition = QVBoxLayout(contenant)
        disposition.setContentsMargins(24, 20, 24, 20)
        disposition.addWidget(widget)
        return contenant

    # -- tableau de bord --

    def _construire_tableau_de_bord(self) -> QWidget:
        page = QWidget()
        disposition = QVBoxLayout(page)
        disposition.setContentsMargins(0, 0, 0, 0)
        disposition.setSpacing(14)

        titre = QLabel(t("dashboard.titre"), page)
        titre.setStyleSheet("font-size:20px; font-weight:700;")
        disposition.addWidget(titre)

        defileur = QScrollArea()
        defileur.setWidgetResizable(True)
        defileur.setFrameShape(QFrame.Shape.NoFrame)
        contenu = QWidget()
        contenu_disposition = QVBoxLayout(contenu)
        contenu_disposition.setContentsMargins(0, 0, 0, 0)
        contenu_disposition.setSpacing(14)

        # cartes de statistiques
        grille = QGridLayout()
        grille.setSpacing(12)
        self.carte_total, self.disposition_total = _carte(t("dashboard.combinaisons_creees"), contenu)
        self.carte_aujourdhui, self.disposition_aujourdhui = _carte(t("dashboard.utilisees_aujourdhui"), contenu)
        self.carte_disponibles, self.disposition_disponibles = _carte(t("dashboard.combinaisons_disponibles"), contenu)
        self.carte_derniere, self.disposition_derniere = _carte(t("dashboard.derniere_utilisee"), contenu)
        for colonne, carte in enumerate((self.carte_total, self.carte_aujourdhui,
                                         self.carte_disponibles, self.carte_derniere)):
            grille.addWidget(carte, 0, colonne)
        contenu_disposition.addLayout(grille)

        # graphe 7 jours
        self.graphe = GrapheBarres(contenu)
        self.graphe.setMaximumHeight(190)
        contenu_disposition.addWidget(self.graphe)

        # deux listes : dernières utilisées / récemment modifiées
        ligne_listes = QHBoxLayout()
        carte_recentes, disposition_recentes = _carte(t("dashboard.dernieres_utilisees"), contenu)
        self.liste_recentes = QVBoxLayout()
        disposition_recentes.addLayout(self.liste_recentes)
        carte_modifiees, disposition_modifiees = _carte(t("dashboard.modifiees_recemment"), contenu)
        self.liste_modifiees = QVBoxLayout()
        disposition_modifiees.addLayout(self.liste_modifiees)
        ligne_listes.addWidget(carte_recentes)
        ligne_listes.addWidget(carte_modifiees)
        contenu_disposition.addLayout(ligne_listes)

        # liste complète des combinaisons
        titre_liste = QLabel(t("dashboard.vos_combinaisons"), contenu)
        titre_liste.setStyleSheet("font-size:15px; font-weight:700;")
        contenu_disposition.addWidget(titre_liste)
        self.liste = ListeCombinaisons(contenu, self.magasin, self.stats, self.parametres)
        self.liste.ouvrir_assistant.connect(self._lancer_assistant)
        contenu_disposition.addWidget(self.liste, 1)

        contenu_disposition.addStretch(1)
        defileur.setWidget(contenu)
        disposition.addWidget(defileur, 1)
        return page

    def _construire_page_creation(self) -> QWidget:
        page = QWidget()
        disposition = QVBoxLayout(page)
        disposition.setContentsMargins(0, 0, 0, 0)
        disposition.setSpacing(16)

        titre = QLabel(t("nav.creer"), page)
        titre.setStyleSheet("font-size:20px; font-weight:700;")
        disposition.addWidget(titre)

        carte, disposition_carte = _carte(t("creer.aide_titre"), page)
        texte = QLabel(t("creer.aide_texte"), carte)
        texte.setWordWrap(True)
        disposition_carte.addWidget(texte)
        bouton = QPushButton("✨  " + t("creer.nouvelle"), carte)
        bouton.setObjectName("Principal")
        bouton.setCursor(Qt.CursorShape.PointingHandCursor)
        bouton.clicked.connect(self._lancer_assistant)
        disposition_carte.addWidget(bouton, alignment=Qt.AlignmentFlag.AlignLeft)
        disposition.addWidget(carte)

        carte_tuto, disposition_tuto = _carte(t("creer.tutoriel_titre"), page)
        texte_tuto = QLabel(t("creer.tutoriel_texte"), carte_tuto)
        texte_tuto.setWordWrap(True)
        disposition_tuto.addWidget(texte_tuto)
        bouton_tuto = QPushButton(t("creer.voir_tutoriel"), carte_tuto)
        bouton_tuto.setObjectName("Secondaire")
        bouton_tuto.clicked.connect(self.lancer_tutoriel)
        disposition_tuto.addWidget(bouton_tuto, alignment=Qt.AlignmentFlag.AlignLeft)
        disposition.addWidget(carte_tuto)
        disposition.addStretch(1)
        return page

    # ==================================================================
    # Navigation
    # ==================================================================

    def _afficher_page(self, nom: str):
        index = {"tableau": 0, "creer": 1, "test": 2, "reglages": 3}[nom]
        self.pages.setCurrentIndex(index)
        for cle, bouton in self.boutons_nav.items():
            actif = cle == nom
            bouton.setChecked(actif)
            bouton.setProperty("actif", actif)
            bouton.style().unpolish(bouton)
            bouton.style().polish(bouton)
        actif_reglages = nom == "reglages"
        self.bouton_parametres.setChecked(actif_reglages)
        self.bouton_parametres.setProperty("actif", actif_reglages)
        self.bouton_parametres.style().unpolish(self.bouton_parametres)
        self.bouton_parametres.style().polish(self.bouton_parametres)
        if nom == "tableau":
            self.rafraichir_tableau()
        if nom == "reglages":
            self.page_reglages.rafraichir_infos()

    # ==================================================================
    # Moteur : cablage, capture, journal
    # ==================================================================

    def _cabler_moteur(self):
        """Branche les rappels du moteur sur l'interface courante."""

        def _sur_evenement(type_evenement, message):
            self.journal.append((type_evenement, message))
            if self.page_test is not None:
                self.page_test.afficher_evenement(type_evenement, message)

        def _sur_reconnue(combinaison):
            if self.page_test is not None:
                self.page_test.afficher_reconnue(combinaison)
            self.rafraichir_tableau()

        self.moteur.sur_evenement = _sur_evenement
        self.moteur.sur_reconnue = _sur_reconnue
        self.moteur.sur_statut = self._sur_statut_capture

    def _sur_statut_capture(self, actif: bool, message: str):
        if self.page_test is not None:
            self.page_test.maj_statut(actif, message)
            if actif:
                self.page_test.reinitialiser_detection()
        if actif:
            self.bouton_capture.setText("🟢  " + t("nav.capture_active"))
        else:
            detail = f" — {message}" if message else ""
            self.bouton_capture.setText("⚪  " + t("nav.capture_arretee") + detail)
        self.bouton_capture.setToolTip(t("nav.capture_aide"))

    def _basculer_capture_globale(self):
        if self.moteur.actif:
            self.moteur.arreter()
        else:
            self.moteur.demarrer()

    def _demarrer_capture_init(self):
        def _demarrer():
            if not self.moteur.demarrer():
                message = self.moteur.dernier_erreur
                if sys.platform == "darwin" and "Suivi" in (message or ""):
                    self.bouton_capture.setToolTip(
                        t("reglages.permission_manque_aide"))
        QTimer.singleShot(400, _demarrer)

    def _pomper_backend(self):
        backend = self.moteur.backend
        pomper = getattr(backend, "pomper", None) if backend else None
        if callable(pomper):
            try:
                pomper()
            except Exception:  # noqa: BLE001
                pass

    def _verifier_entree_securisee(self):
        if not self.moteur.actif or not self.parametres.avertir_entree_securisee:
            return
        try:
            from ..input.macos import _entree_securisee
            if _entree_securisee() is True:
                self.page_test.etat.setText(t("test.entree_securisee"))
        except Exception:  # noqa: BLE001
            pass

    # ==================================================================
    # Actions
    # ==================================================================

    def _lancer_assistant(self, combinaison=None):
        assistant = AssistantCombinaison(self, self.magasin, combinaison)
        if assistant.exec():
            self.magasin = Magasin(profil=self.parametres.profil)  # recharger
            self.moteur.magasin = self.magasin
            self.liste = self._reconstruire_liste()
            self.rafraichir_tableau()
            QMessageBox.information(self, "✔", t("assistant.enregistre"))

    def _reconstruire_liste(self):
        """Remplace la liste du tableau de bord par une neuve (nouveau profil…)."""
        ancien = self.liste
        parent = ancien.parentWidget()
        disposition = parent.layout() if parent is not None else None
        index = disposition.indexOf(ancien) if disposition is not None else -1
        nouveau = ListeCombinaisons(parent, self.magasin, self.stats, self.parametres)
        nouveau.ouvrir_assistant.connect(self._lancer_assistant)
        if disposition is not None and index >= 0:
            disposition.takeAt(index)
            disposition.insertWidget(index, nouveau)
        ancien.setParent(None)
        ancien.deleteLater()
        return nouveau

    # -- contexte utilisé par la page Réglages --

    def changer_profil(self, nom: str):
        self.parametres.profil = nom
        sauvegarder_parametres(self.parametres)
        self._profil_change(nom)

    def _profil_change(self, nom: str):
        self.magasin = Magasin(profil=nom)
        self.moteur.magasin = self.magasin
        self.liste = self._reconstruire_liste()
        self.rafraichir_tableau()

    def tout_rafraichir(self):
        self.rafraichir_tableau()
        self.page_reglages.rafraichir_infos()

    def effacer_journal(self):
        self.journal.clear()

    def appliquer_parametres(self, nouveaux: Parametres):
        for champ in nouveaux.to_dict():
            setattr(self.parametres, champ, getattr(nouveaux, champ))
        sauvegarder_parametres(self.parametres)
        self.appliquer_apparence()
        self._reconstruire()
        QMessageBox.information(self, "✔", t("reglages.reglages_importes"))

    def reinitialiser_tout(self):
        import shutil
        dossier = dossier_donnees()
        if dossier.exists():
            for fichier in dossier.glob("*.json"):
                fichier.unlink(missing_ok=True)
            for sous_dossier in dossier.iterdir():
                if sous_dossier.is_dir():
                    shutil.rmtree(sous_dossier, ignore_errors=True)
        self.parametres = Parametres()
        sauvegarder_parametres(self.parametres)
        traducteur.changer_langue(self.parametres.langue)
        self.moteur.arreter()
        self.magasin = Magasin()
        self.stats = Statistiques()
        self.moteur.magasin = self.magasin
        self.moteur.stats = self.stats
        self._reconstruire()
        self._demarrer_capture_init()

    def _reconstruire(self):
        """Reconstruit toute l'interface (changement de langue, réinitialisation…)."""
        ancien_central = self.centralWidget()
        if ancien_central is not None:
            ancien_central.setParent(None)
            ancien_central.deleteLater()
        self._construire()
        self._cabler_moteur()
        self.appliquer_apparence()

    def _langue_changee(self, code: str):
        traducteur.changer_langue(code)
        self._reconstruire()
        QMessageBox.information(self, "✔", t("reglages.langue_appliquee"))

    def appliquer_apparence(self):
        self.qapp.setStyleSheet(construire_qss(self.parametres))

    def lancer_tutoriel(self):
        tutoriel = Tutoriel(self)
        tutoriel.exec()

    # ==================================================================
    # Tableau de bord : rafraîchissement
    # ==================================================================

    def rafraichir_tableau(self):
        combinaisons = self.magasin.liste()
        actives = [c for c in combinaisons if c.active]

        def _grand_chiffre(disposition, valeur: str):
            while disposition.count() > 1:
                item = disposition.takeAt(1)
                if item.widget():
                    item.widget().deleteLater()
            chiffre = QLabel(valeur)
            chiffre.setObjectName("GrandChiffre")
            disposition.addWidget(chiffre)

        _grand_chiffre(self.disposition_total, str(len(combinaisons)))
        _grand_chiffre(self.disposition_aujourdhui, str(self.stats.total_aujourdhui()))
        _grand_chiffre(self.disposition_disponibles, str(len(actives)))

        derniers = self.stats.derniers_utilises()
        noms = {c.id: c for c in combinaisons}
        if derniers and derniers[0] in noms:
            derniere = noms[derniers[0]]
            _grand_chiffre(self.disposition_derniere, derniere.touches_affichage or "—")
            self.disposition_derniere.itemAt(1).widget().setToolTip(derniere.nom)
        else:
            _grand_chiffre(self.disposition_derniere, "—")

        # graphe des 7 derniers jours
        historique = self.stats.par_jour(7)
        import datetime
        titres = [datetime.date.fromisoformat(str(date)).strftime("%d/%m")
                  for date, _ in historique]
        self.graphe.definir_donnees(titres, [total for _, total in historique],
                                    self.parametres.couleur_accent)

        # listes
        self._remplir_liste_simple(self.liste_recentes, [
            (noms[i].nom, f"{noms[i].touches_affichage} · "
             + t("dashboard.utilisees_fois", nombre=str(self.stats.utilisations_aujourdhui(i))))
            for i in derniers[:5] if i in noms])
        modifiees = sorted(combinaisons, key=lambda c: c.modifie_le, reverse=True)[:5]
        self._remplir_liste_simple(self.liste_modifiees, [
            (c.nom, c.touches_affichage) for c in modifiees])

        # liste complète
        if hasattr(self, "liste") and self.liste is not None:
            self.liste._rafraichir()

    def _remplir_liste_simple(self, disposition: QVBoxLayout, entrees: list):
        while disposition.count():
            item = disposition.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        if not entrees:
            vide = QLabel(t("dashboard.aucune"))
            vide.setObjectName("PetitTexte")
            disposition.addWidget(vide)  # addWidget définit le parent
            return
        for titre, detail in entrees:
            ligne = QLabel(f"<b>{titre}</b><br><span style='font-size:11px; color:#888;'>{detail}</span>")
            ligne.setTextFormat(Qt.TextFormat.RichText)
            ligne.setWordWrap(True)
            disposition.addWidget(ligne)  # addWidget définit le parent

    # ==================================================================
    # Premier lancement
    # ==================================================================

    def premier_lancement(self):
        """Question Windows (sur macOS) puis proposition du tutoriel."""
        if (sys.platform == "darwin" and not self.parametres.support_windows_propose):
            reponse = QMessageBox.question(
                self, t("premier.lancement_titre"),
                t("premier.lancement_texte"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            self.parametres.support_windows_propose = True
            if reponse == QMessageBox.StandardButton.Yes:
                QMessageBox.information(
                    self, t("premier.windows_titre"), t("premier.windows_texte"))
        sauvegarder_parametres(self.parametres)

        if not self.parametres.tutoriel_vu:
            reponse = QMessageBox.question(
                self, t("premier.tutoriel_titre"), t("premier.tutoriel_proposition"),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            self.parametres.tutoriel_vu = True
            sauvegarder_parametres(self.parametres)
            if reponse == QMessageBox.StandardButton.Yes:
                Tutoriel(self).exec()
