"""Logique indépendante de Tkinter : catalogue, arguments et exécution."""

from __future__ import annotations

import contextlib
import io
import json
import os
import runpy
import shlex
import sys
import threading
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
# Les moteurs historiques utilisent sys.argv, le dossier courant et stdout :
# un verrou évite que deux clics rapides mélangent deux exécutions.
_VERROU_EXECUTION = threading.RLock()


def racine_ressources() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return RACINE


def charger_catalogue() -> dict:
    chemin = racine_ressources() / "programmes.json"
    return json.loads(chemin.read_text(encoding="utf-8"))


def projet_par_defaut() -> str | None:
    chemin = racine_ressources() / "projet.json"
    if not chemin.is_file():
        return None
    try:
        return json.loads(chemin.read_text(encoding="utf-8")).get("projet")
    except (OSError, json.JSONDecodeError):
        return None


def programme(projet: str) -> dict:
    for element in charger_catalogue()["programmes"]:
        if element["id"] == projet:
            return element
    raise ValueError(f"Programme inconnu : {projet}")


def chemin_script(projet: str) -> Path:
    element = programme(projet)
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return racine_ressources() / "programme" / Path(element["entree"]).name
    return RACINE / element["entree"]


def verifier_interface(projet: str) -> str:
    from interfaces.specs import SPECS

    element = programme(projet)
    script = chemin_script(projet)
    if not script.is_file():
        raise FileNotFoundError(f"Script embarqué introuvable : {script}")
    if projet not in SPECS:
        raise ValueError(f"Aucune interface définie pour {projet}")
    if not (racine_ressources() / "programmes.json").is_file():
        raise FileNotFoundError("Catalogue programmes.json introuvable")
    return f"{element['nom']} {element['version_courte']} — interface prête"


def decouper(texte: str) -> list[str]:
    if not texte.strip():
        return []
    try:
        return shlex.split(texte)
    except ValueError:
        return texte.split()


def construire_arguments(projet: str, valeurs: dict) -> list[str]:
    from interfaces.specs import construire

    return construire(projet, valeurs)


def executer(projet: str, valeurs: dict) -> tuple[int, str]:
    """Exécute le moteur du programme et renvoie (code, sortie texte)."""
    script = chemin_script(projet)
    arguments = construire_arguments(projet, valeurs)
    sortie = io.StringIO()
    with _VERROU_EXECUTION:
        ancien_argv = sys.argv
        ancien_cwd = Path.cwd()
        code = 0
        try:
            sys.argv = [str(script), *arguments]
            # Les outils de fichiers travaillent dans le dossier choisi par
            # l'utilisateur via leurs arguments, pas dans le bundle.
            os.chdir(Path.home())
            with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(sortie):
                try:
                    runpy.run_path(str(script), run_name="__main__")
                except SystemExit as sortie_systeme:
                    code = int(sortie_systeme.code or 0)
                except Exception as erreur:  # noqa: BLE001 — affiché dans l'interface
                    code = 1
                    print(f"✖ {type(erreur).__name__} : {erreur}")
        finally:
            sys.argv = ancien_argv
            os.chdir(ancien_cwd)
        return code, sortie.getvalue()
