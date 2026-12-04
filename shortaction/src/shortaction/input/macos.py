"""
🍎 ShortAction — Backend macOS : CGEventTap (Quartz).

Points importants (voir docs/macos-permissions.md) :
- la permission « Suivi de la saisie » (Input Monitoring) est requise ;
- en mode écoute seule (listen-only), ShortAction OBSERVE les touches sans
  jamais les bloquer ni les modifier — le clavier reste 100 % normal ;
- l'« Entrée sécurisée » (champs de mot de passe) coupe silencieusement les
  event taps : on la détecte et on prévient l'utilisateur ;
- un tap peut être désactivé par le système (timeout) : on le réactive.
"""

import importlib
import re
import subprocess

from .base import BackendClavier, EvenementClavier
from ..core.models import MODIFIATEURS, normaliser_touche

try:
    import Quartz  # type: ignore
    PYOBJC = True
except Exception:  # noqa: BLE001
    Quartz = None
    PYOBJC = False

try:
    from AppKit import NSWorkspace  # type: ignore
except Exception:  # noqa: BLE001
    NSWorkspace = None


# Table de keycodes macOS (disposition US) — lettres, chiffres, fonctions et
# touches de navigation. Les touches non listées sont résolues dynamiquement
# (voir _caractere), et à défaut nommées « touche<code> » (sélection manuelle
# possible dans l'assistant, conformément au cahier des charges).
CODES_TOUCHE = {
    0: "a", 1: "s", 2: "d", 3: "f", 4: "h", 5: "g", 6: "z", 7: "x", 8: "c", 9: "v",
    11: "b", 12: "q", 13: "w", 14: "e", 15: "r", 16: "y", 17: "t",
    18: "1", 19: "2", 20: "3", 21: "4", 22: "5", 23: "6", 24: "7", 25: "8", 26: "9", 27: "0",
    28: "enter", 29: "tab", 30: "space", 36: "enter", 48: "tab", 49: "space",
    51: "backspace", 53: "esc", 117: "delete",
    123: "left", 124: "right", 125: "down", 126: "up",
    115: "home", 119: "end", 116: "pageup", 121: "pagedown",
    122: "f1", 120: "f2", 99: "f3", 118: "f4", 96: "f5", 97: "f6",
    98: "f7", 100: "f8", 101: "f9", 109: "f10", 103: "f11", 111: "f12",
    45: "capslock",
}

# Masques de drapeaux (flags) -> nom de modificateur
MASQUES_MODIFICATEURS = (
    ("kCGEventFlagMaskShift", "shift"),
    ("kCGEventFlagMaskControl", "ctrl"),
    ("kCGEventFlagMaskAlternate", "alt"),
    ("kCGEventFlagMaskCommand", "cmd"),
    ("kCGEventFlagMaskSecondaryFn", "fn"),
)


def _entree_securisee():
    """Détecte l'entrée sécurisée macOS. True/False, ou None si inconnu."""
    for nom_module in ("Quartz", "HIServices", "ApplicationServices", "Carbon"):
        try:
            module = importlib.import_module(nom_module)
            fonction = getattr(module, "IsSecureEventInputEnabled", None)
            if callable(fonction):
                return bool(fonction())
        except Exception:  # noqa: BLE001
            continue
    # Repli : inspection de IOConsoleUsers via ioreg
    try:
        resultat = subprocess.run(
            ["ioreg", "-l", "-d", "1", "-w", "0", "-k", "IOConsoleUsers"],
            capture_output=True, text=True, timeout=3,
        )
        recherche = re.search(r'"kCGSSessionSecureInputPID"=(\d+)', resultat.stdout)
        if recherche:
            return recherche.group(1) != "0"
    except Exception:  # noqa: BLE001
        pass
    return None


def _application_premier_plan() -> str:
    try:
        if NSWorkspace is None:
            return ""
        application = NSWorkspace.sharedWorkspace().frontmostApplication()
        return application.localizedName() or "" if application else ""
    except Exception:  # noqa: BLE001
        return ""


class BackendMacOS(BackendClavier):
    """Détection clavier globale via CGEventTap (écoute seule)."""

    nom = "macOS (CGEventTap)"

    def __init__(self):
        self._tap = None
        self._rappel = None
        self._drapeaux_precedents = 0
        self._source = None

    def disponible(self) -> bool:
        return PYOBJC and sys_platform_darwin()

    def statut_permissions(self) -> dict:
        if not PYOBJC:
            return {"ok": False, "peut_demander": False,
                    "message": "pyobjc non installé (pip install -r requirements-macos.txt)"}
        if not hasattr(Quartz, "CGPreflightListenEventAccess"):
            # macOS très ancien : on tente quand même (le tap échouera s'il n'a pas la permission)
            return {"ok": True, "peut_demander": False,
                    "message": ""}
        try:
            accorde = bool(Quartz.CGPreflightListenEventAccess())
        except Exception:  # noqa: BLE001
            accorde = False
        if accorde:
            return {"ok": True, "peut_demander": False, "message": ""}
        return {"ok": False, "peut_demander": True,
                "message": "permission « Suivi de la saisie » requise "
                           "(Réglages Système → Confidentialité et sécurité → Suivi de la saisie)"}

    def demander_permission(self) -> bool:
        try:
            if hasattr(Quartz, "CGRequestListenEventAccess"):
                Quartz.CGRequestListenEventAccess()
                return True
        except Exception:  # noqa: BLE001
            pass
        return False

    def demarrer(self, rappel) -> bool:
        if not self.disponible():
            return False
        self._rappel = rappel
        masque = Quartz.kCGEventKeyDown | Quartz.kCGEventFlagsChanged
        try:
            tap = Quartz.CGEventTapCreate(
                Quartz.kCGSessionEventTap,
                Quartz.kCGHeadInsertEventTap,
                Quartz.kCGEventTapOptionListenOnly,
                masque,
                self._callback,
                None,
            )
        except Exception:  # noqa: BLE001
            tap = None
        if not tap:
            self._rappel = None
            return False
        self._tap = tap
        try:
            self._source = Quartz.CFMachPortCreateRunLoopSource(None, tap, 0)
            Quartz.CFRunLoopAddSource(
                Quartz.CFRunLoopGetCurrent(), self._source, Quartz.kCFRunLoopCommonModes)
            Quartz.CGEventTapEnable(tap, True)
        except Exception:  # noqa: BLE001
            self.arreter()
            return False
        return True

    def arreter(self):
        try:
            if self._tap is not None and hasattr(Quartz, "CFMachPortInvalidate"):
                Quartz.CFMachPortInvalidate(self._tap)
        except Exception:  # noqa: BLE001
            pass
        self._tap = None
        self._source = None
        self._rappel = None
        self._drapeaux_precedents = 0

    def pomper(self):
        """Laisse le run loop traiter les événements en attente.

        À appeler régulièrement depuis un QTimer : l'event loop de Qt
        n'est pas un CFRunLoop, sans cela les événements du tap ne
        seraient jamais délivrés.
        """
        try:
            Quartz.CFRunLoopRunInMode(Quartz.kCFRunLoopDefaultMode, 0.002, False)
        except Exception:  # noqa: BLE001
            pass

    # -- interne --

    def _emettre(self, touche: str, etat: str):
        if self._rappel is not None:
            self._rappel(EvenementClavier(
                touche=normaliser_touche(touche), etat=etat,
                application=_application_premier_plan(),
            ))

    def _synchroniser_modificateurs(self, drapeaux: int):
        """Émet les transitions de modificatifs entre deux états de drapeaux."""
        for nom_masque, nom in MASQUES_MODIFICATEURS:
            masque = getattr(Quartz, nom_masque, 0)
            maintenant = bool(drapeaux & masque) if masque else False
            auparavant = bool(self._drapeaux_precedents & masque) if masque else False
            if maintenant and not auparavant:
                self._emettre(nom, "pressed")
            elif auparavant and not maintenant:
                self._emettre(nom, "released")
        self._drapeaux_precedents = drapeaux

    def _caractere(self, event) -> str:
        """Tente de retrouver le caractère d'un keyDown (toute disposition)."""
        try:
            evenement_nsevent = _convertir_nsevent(event)
            if evenement_nsevent is not None:
                caractere = evenement_nsevent.charactersIgnoringModifiers()
                if caractere:
                    return str(caractere)
        except Exception:  # noqa: BLE001
            pass
        return ""

    def _callback(self, proxy, type_event, event, reference):  # noqa: ARG002
        try:
            # Tap désactivé par le système -> on le réactive (voir docs)
            if type_event in (getattr(Quartz, "kCGEventTapDisabledByTimeout", -1),
                              getattr(Quartz, "kCGEventTapDisabledByUserInput", -2)):
                if self._tap is not None:
                    Quartz.CGEventTapEnable(self._tap, True)
                return event

            if type_event == Quartz.kCGEventFlagsChanged:
                self._synchroniser_modificateurs(int(event.getFlags()))
                return event

            if type_event == Quartz.kCGEventKeyDown:
                drapeaux = int(event.getFlags())
                self._synchroniser_modificateurs(drapeaux)
                keycode = int(event.getKeyCode())
                touche = CODES_TOUCHE.get(keycode) or self._caractere(event) \
                    or f"touche{keycode}"
                self._emettre(touche, "pressed")
            return event
        except Exception:  # noqa: BLE001
            return event


def sys_platform_darwin() -> bool:
    import sys
    return sys.platform == "darwin"


_convertir_nsevent = None


def _charger_conversion_nsevent():
    """Charge NSEvent.eventWithCGEvent_ si disponible (détection des caractères)."""
    global _convertir_nsevent
    try:
        from AppKit import NSEvent  # type: ignore
        _convertir_nsevent = NSEvent.eventWithCGEvent_
    except Exception:  # noqa: BLE001
        _convertir_nsevent = None


_charger_conversion_nsevent()
