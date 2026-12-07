#!/usr/bin/env python3
"""
⌨️ ShortAction — point de lancer depuis la racine du projet.

Usage :
    python main.py            # lance l'interface
    python main.py --debug    # affiche la journalisation détaillée
"""

import sys
from pathlib import Path

# Rend le paquet importable sans installation (`python main.py`)
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))


def main() -> int:
    if "--verification-paquet" in sys.argv or "--smoke" in sys.argv:
        from shortaction.core.i18n import DOSSIER_TRANSLATIONS
        fichiers = sorted(DOSSIER_TRANSLATIONS.glob("*.json"))
        if not fichiers:
            print(f"Traductions introuvables : {DOSSIER_TRANSLATIONS}", file=sys.stderr)
            return 1
        print(f"ShortAction {__import__('shortaction').__version__} — "
              f"{len(fichiers)} traductions OK")
        return 0

    if "--smoke-gui" in sys.argv:
        from shortaction.app import verifier_interface
        return verifier_interface()

    if "--debug" in sys.argv:
        import logging
        logging.basicConfig(level=logging.DEBUG)

    from shortaction.app import lancer_application
    return lancer_application()


if __name__ == "__main__":
    sys.exit(main())
