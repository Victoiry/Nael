"""Icônes des applications, utilisables avec Tkinter et Qt."""

from __future__ import annotations

import sys
from pathlib import Path


def chemin_icone(projet: str) -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        racine = Path(sys._MEIPASS)
    else:
        racine = Path(__file__).resolve().parents[1]
    return racine / "icones" / f"{projet}.png"


def appliquer_tk(fenetre, projet: str) -> None:
    """Applique l'icône à une fenêtre Tk, sans échouer si elle manque."""
    try:
        import tkinter as tk

        chemin = chemin_icone(projet)
        if chemin.is_file():
            image = tk.PhotoImage(file=str(chemin))
            fenetre.iconphoto(True, image)
            fenetre._icone_reference = image
    except Exception:
        pass


def image_tk(projet: str, taille: int = 64):
    """Renvoie une image Tk prête à afficher dans l'en-tête."""
    try:
        import tkinter as tk

        chemin = chemin_icone(projet)
        if chemin.is_file():
            image = tk.PhotoImage(file=str(chemin))
            if taille and image.width() > taille:
                facteur = max(1, image.width() // taille)
                image = image.subsample(facteur, facteur)
            return image
    except Exception:
        pass
    return None


def appliquer_qt(application, projet: str) -> None:
    """Applique l'icône à une application PySide6."""
    try:
        from PySide6.QtGui import QIcon

        chemin = chemin_icone(projet)
        if chemin.is_file():
            application.setWindowIcon(QIcon(str(chemin)))
    except Exception:
        pass
