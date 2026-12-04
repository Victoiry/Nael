"""
🧪 ShortAction — Backend de simulation.

Utile pour développer et tester l'interface sans capture système
(Linux, Windows sans la biblio « keyboard », démonstrations…).
La page Test sait aussi capturer les touches localement via Qt,
même sans backend.
"""

from .base import BackendClavier, EvenementClavier
from ..core.models import normaliser_touche


class BackendSimulation(BackendClavier):
    """Backend factice : on lui injecte des événements avec `simuler()`."""

    nom = "simulation"

    def __init__(self):
        self._rappel = None
        self._actif = False

    def disponible(self) -> bool:
        return True

    def demarrer(self, rappel) -> bool:
        self._rappel = rappel
        self._actif = True
        return True

    def arreter(self):
        self._actif = False
        self._rappel = None

    def simuler(self, touche: str, etat: str = "pressed", application: str = ""):
        """Injecte un événement (pour les tests et la page Test)."""
        if self._actif and self._rappel is not None:
            self._rappel(EvenementClavier(
                touche=normaliser_touche(touche),
                etat=etat,
                application=application,
            ))
