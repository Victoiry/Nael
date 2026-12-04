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
    if "--debug" in sys.argv:
        import logging
        logging.basicConfig(level=logging.DEBUG)

    from shortaction.app import lancer_application
    return lancer_application()


if __name__ == "__main__":
    sys.exit(main())
