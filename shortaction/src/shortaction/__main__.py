"""Point d'entrée : `python -m shortaction`."""

import sys


def main():
    from .app import lancer_application
    return lancer_application()


if __name__ == "__main__":
    sys.exit(main())
