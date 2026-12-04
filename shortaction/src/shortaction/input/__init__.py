"""
⌨️ ShortAction — Choix du backend de détection clavier.

- macOS   : CGEventTap (pyobjc) — permission « Suivi de la saisie » requise
- Windows : bibliothèque `keyboard` (optionnelle, voir requirements-windows.txt)
- sinon   : backend de simulation (l'interface reste utilisable, et la page
            Test peut capturer les touches localement via Qt)
"""

import os
import sys


def creer_backend(parametres=None):
    """Crée le backend le plus adapté au système (ou celui demandé par les réglages)."""
    preference = getattr(parametres, "backend", "auto") if parametres else "auto"
    candidates = []

    if preference in ("auto", "macos") and sys.platform == "darwin":
        from .macos import BackendMacOS
        candidates.append(BackendMacOS)
    if preference in ("auto", "windows") and os.name == "nt":
        from .windows import BackendWindows
        candidates.append(BackendWindows)
    if preference == "simulation":
        from .simulation import BackendSimulation
        candidates.append(BackendSimulation)

    for classe in candidates:
        try:
            backend = classe()
        except Exception:  # noqa: BLE001
            continue
        if backend.disponible():
            return backend

    if preference == "auto":
        # Aucun backend système disponible : on retombe sur la simulation
        from .simulation import BackendSimulation
        return BackendSimulation()
    return None
