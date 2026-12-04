"""
🧠 ShortAction — Moteur de raccourcis : détection, correspondance, actions.

Le moteur colle le magasin (combinaisons), le backend clavier, les
statistiques et l'exécution des actions. Il est volontairement
« headless » (sans Qt) pour être testable automatiquement.

L'interface branche des rappels :
- `sur_reconnue(combinaison)` : une combinaison a été déclenchée,
- `sur_evenement(type, message)` : journal d'événements (page Test),
- `sur_statut(actif, message)`  : démarrer/arrêter la capture.
"""

from . import actions
from .models import MODIFIATEURS, normaliser_combinaison


class MoteurRaccourcis:
    """Moteur principal de ShortAction."""

    def __init__(self, magasin, stats, parametres, backend=None):
        self.magasin = magasin
        self.stats = stats
        self.parametres = parametres
        self.backend = backend
        self.actif = False            # la capture système est-elle branchée ?
        self.mode_actif = True        # interruption utilisateur (« ShortAction actif »)
        self.touche_pressee = set()   # touches actuellement enfoncées
        self.dernier_erreur = ""
        self.sur_reconnue = None
        self.sur_evenement = None
        self.sur_statut = None

    # -- utilitaires --

    def _informer(self, type_evenement: str, message: str):
        if self.sur_evenement:
            self.sur_evenement(type_evenement, message)

    def basculer_mode_actif(self):
        """Active/désactive le mode « ShortAction actif » (pause/reprise)."""
        self.mode_actif = not self.mode_actif
        self._informer("info",
                       "ShortAction activé" if self.mode_actif else "ShortAction en pause")
        return self.mode_actif

    def combinaison_courante(self) -> str:
        """Forme canonique de la combinaison actuellement enfoncée."""
        return normaliser_combinaison(self.touche_pressee)

    # -- cycle de vie --

    def demarrer(self) -> bool:
        if self.actif:
            return True
        if self.backend is None:
            from ..input import creer_backend
            self.backend = creer_backend(self.parametres)
        if self.backend is None:
            self.dernier_erreur = "aucun backend clavier disponible"
            self._informer("erreur", self.dernier_erreur)
            if self.sur_statut:
                self.sur_statut(False, self.dernier_erreur)
            return False
        statut = self.backend.statut_permissions()
        if not statut.get("ok", False):
            message = statut.get("message") or "permissions manquantes"
            self.dernier_erreur = message
            self._informer("permission", message)
            if self.sur_statut:
                self.sur_statut(False, message)
            return False
        ok = bool(self.backend.demarrer(self.traiter_evenement))
        self.actif = ok
        if self.sur_statut:
            self.sur_statut(ok, "" if ok else "le démarrage de la capture a échoué")
        if ok:
            self._informer("info", f"capture démarrée ({self.backend.nom})")
        return ok

    def arreter(self):
        if self.backend is not None:
            self.backend.arreter()
        self.actif = False
        self.touche_pressee = set()
        if self.sur_statut:
            self.sur_statut(False, "")

    # -- traitement des événements clavier --

    def traiter_evenement(self, evenement):
        """Reçoit un `EvenementClavier` (backend système ou capture locale)."""
        touche = evenement.touche
        appui = evenement.etat == "pressed"
        if appui:
            self.touche_pressee.add(touche)
        else:
            self.touche_pressee.discard(touche)

        if getattr(evenement, "type_evenement", "touche") == "touche":
            libelle = "enfoncée" if appui else "relâchée"
            self._informer("touche", f"{touche} ({libelle})")

        # Seule une touche « principale » enfoncée déclenche une combinaison
        if not appui or touche in MODIFIATEURS:
            return

        combo = normaliser_combinaison(self.touche_pressee)
        if not combo:
            return
        combinaison = self._trouver(combo)
        if combinaison is None:
            return
        application = getattr(evenement, "application", "") or ""
        if not combinaison.verifier_conditions(application, self.mode_actif):
            self._informer("ignorée", f"{combinaison.nom} : conditions non remplies")
            return

        self.stats.enregistrer(combinaison.id)
        self._informer("reconnue", f"{combinaison.nom} ({combo})")
        if self.sur_reconnue:
            self.sur_reconnue(combinaison)
        actions.executer_en_arriere_plan(
            combinaison.action_type,
            combinaison.action_params,
            sur_fin=self._sur_fin_action,
        )

    def _sur_fin_action(self, ok: bool, resultat: str, erreur: str):
        if ok:
            self._informer("action", f"✔ {resultat}")
        else:
            self.dernier_erreur = erreur
            self._informer("erreur", f"✖ {erreur}")

    def _trouver(self, combo: str):
        for combinaison in self.magasin.liste():
            if combinaison.combo == combo:
                return combinaison
        return None
