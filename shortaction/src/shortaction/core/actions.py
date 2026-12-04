"""
🎯 ShortAction — Catalogue des actions exécutables par les combinaisons.

Chaque action possède un type, un libellé (clé i18n) et un schéma de
paramètres utilisé par l'assistant de création. L'exécution se fait
toujours en arrière-plan pour ne jamais bloquer l'interface.
"""

import json
import os
import shlex
import subprocess
import sys
import threading
import webbrowser

# type -> (clé i18n du libellé, [(clé i18n du paramètre, type_de_champ), ...])
ACTIONS = {
    "rien":            ("actions.rien", []),
    "ouvrir_app":      ("actions.ouvrir_app", [("actions.param_application", "texte")]),
    "ouvrir_url":      ("actions.ouvrir_url", [("actions.param_url", "texte")]),
    "ouvrir_chemin":   ("actions.ouvrir_chemin", [("actions.param_chemin", "chemin")]),
    "lancer_commande": ("actions.lancer_commande", [("actions.param_commande", "commande")]),
    "ecrire_texte":    ("actions.ecrire_texte", [("actions.param_texte", "texte")]),
    "notification":    ("actions.notification", [("actions.param_message", "texte")]),
}


def types_disponibles() -> list:
    return list(ACTIONS)


def schema(type_action: str) -> list:
    """Schéma des paramètres d'une action : [(clé_i18n, type_champ), ...]."""
    return ACTIONS.get(type_action, ("", []))[1]


class ActionImpossible(Exception):
    """L'action ne peut pas s'exécuter (paramètre manquant, plateforme…)."""


def _executer(type_action: str, params: dict) -> str:
    """Exécute l'action et renvoie un petit résumé. Lève ActionImpossible."""
    if not type_action or type_action == "rien":
        return "aucune action"

    if type_action == "ouvrir_url":
        url = (params.get("url") or "").strip()
        if not url:
            raise ActionImpossible("URL manquante")
        webbrowser.open(url)
        return url

    if type_action == "ouvrir_app":
        application = (params.get("application") or "").strip()
        if not application:
            raise ActionImpossible("nom d'application manquant")
        if sys.platform == "darwin":
            subprocess.Popen(["open", "-a", application])
        elif os.name == "nt":
            subprocess.Popen(["cmd", "/c", "start", "", application])
        else:
            subprocess.Popen(["gio", "open", application])
        return application

    if type_action == "ouvrir_chemin":
        chemin = os.path.expanduser((params.get("chemin") or "").strip())
        if not chemin:
            raise ActionImpossible("chemin manquant")
        if not os.path.exists(chemin):
            raise ActionImpossible(f"chemin introuvable : {chemin}")
        if sys.platform == "darwin":
            subprocess.Popen(["open", chemin])
        elif os.name == "nt":
            os.startfile(chemin)  # noqa: S606
        else:
            webbrowser.open(f"file://{chemin}")
        return chemin

    if type_action == "lancer_commande":
        commande = (params.get("commande") or "").strip()
        if not commande:
            raise ActionImpossible("commande manquante")
        if os.name == "nt":
            subprocess.Popen(commande, shell=True)
        else:
            subprocess.Popen(shlex.split(commande))
        return commande

    if type_action == "ecrire_texte":
        texte = params.get("texte") or ""
        if sys.platform != "darwin":
            raise ActionImpossible("simulation de frappe : macOS uniquement pour l'instant")
        subprocess.Popen([
            "osascript", "-e",
            f'tell application "System Events" to keystroke {json.dumps(texte)}',
        ])
        return "texte tapé"

    if type_action == "notification":
        message = (params.get("message") or "").strip() or "ShortAction"
        if sys.platform == "darwin":
            subprocess.Popen([
                "osascript", "-e",
                f'display notification {json.dumps(message)} with title "ShortAction"',
            ])
        else:
            print(f"🔔 ShortAction : {message}")
        return message

    raise ActionImpossible(f"action inconnue : {type_action}")


def executer_en_arriere_plan(type_action: str, params: dict, sur_fin=None):
    """Exécute l'action dans un fil d'arrière-plan (ne bloque jamais l'interface).

    `sur_fin(ok, resultat, erreur)` est appelé dans le fil d'arrière-plan.
    """
    def _travail():
        try:
            resultat = _executer(type_action, params)
            if sur_fin:
                sur_fin(True, resultat, "")
        except ActionImpossible as erreur:
            if sur_fin:
                sur_fin(False, "", str(erreur))
        except Exception as erreur:  # noqa: BLE001
            if sur_fin:
                sur_fin(False, "", f"{type(erreur).__name__} : {erreur}")

    threading.Thread(target=_travail, daemon=True).start()
