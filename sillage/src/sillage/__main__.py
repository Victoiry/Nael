# -*- coding: utf-8 -*-
"""Permet de lancer Sillage avec `python -m sillage`."""

import sys

from .serveur import main

if __name__ == "__main__":
    sys.exit(main())