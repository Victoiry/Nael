"""
🪟 ShortAction — Backend Windows optionnel (bibliothèque `keyboard`).

Activation : `pip install -r requirements-windows.txt`, puis régler
« Clavier → Backend » sur « windows » dans les Paramètres.

Comme sur macOS, la détection se fait en écoute : rien n'est bloqué.
"""

from .base import BackendClavier, EvenementClavier
from ..core.models import normaliser_touche

try:
    import keyboard  # type: ignore
    KEYBOARD_OK = True
except Exception:  # noqa: BLE001
    KEYBOARD_OK = False


class BackendWindows(BackendClavier):
    """Détection clavier globale via la bibliothèque `keyboard`."""

    nom = "Windows (keyboard)"

    def __init__(self):
        self._branches = False

    def disponible(self) -> bool:
        return KEYBOARD_OK

    def statut_permissions(self) -> dict:
        if not KEYBOARD_OK:
            return {"ok": False, "peut_demander": False,
                    "message": "bibliothèque « keyboard » non installée "
                               "(pip install -r requirements-windows.txt)"}
        return {"ok": True, "peut_demander": False, "message": ""}

    def demarrer(self, rappel) -> bool:
        if not KEYBOARD_OK:
            return False

        def _vers_rappel(nom_touche: str, type_bruit: str):
            if rappel is None:
                return
            rappel(EvenementClavier(
                touche=normaliser_touche(nom_touche),
                etat="pressed" if type_bruit == "down" else "released",
            ))

        try:
            keyboard.on_press(lambda e: _vers_rappel(e.name, "down"))
            keyboard.on_release(lambda e: _vers_rappel(e.name, "up"))
            self._branches = True
            return True
        except Exception:  # noqa: BLE001
            return False

    def arreter(self):
        if self._branches and KEYBOARD_OK:
            try:
                keyboard.unhook_all()
            except Exception:  # noqa: BLE001
                pass
            self._branches = False
