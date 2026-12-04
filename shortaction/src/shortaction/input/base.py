"""
🧱 ShortAction — Interface commune des backends clavier.

Un backend détecte les touches du clavier (globalement si possible) et
notifie le moteur via un rappel `EvenementClavier`.
"""

from dataclasses import dataclass


@dataclass
class EvenementClavier:
    """Un événement clavier normalisé."""

    touche: str            # nom canonique (« cmd », « f8 », « a »…)
    etat: str              # « pressed » | « released »
    type_evenement: str = "touche"  # touche | info | permission
    application: str = ""  # application au premier plan (macOS)
    brut: str = ""         # information brute, pour la page Test


class BackendClavier:
    """Contrat à respecter par un backend de détection clavier."""

    nom = "inconnu"

    def disponible(self) -> bool:
        """Le backend peut-il fonctionner sur cette machine ?"""
        raise NotImplementedError

    def statut_permissions(self) -> dict:
        """{"ok": bool, "message": str, "peut_demander": bool}"""
        return {"ok": True, "message": "", "peut_demander": False}

    def demander_permission(self) -> bool:
        """Déclenche la demande de permission système si possible."""
        return False

    def demarrer(self, rappel) -> bool:
        """Commence la capture. `rappel(EvenementClavier)` est appelé à chaque touche."""
        raise NotImplementedError

    def arreter(self):
        """Arrête la capture et libère les ressources."""

    def description(self) -> str:
        return self.nom
