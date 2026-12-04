#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
📝 Mini To-Do — une liste de tâches pratique dans le terminal.

Utilisation :
    python todo.py "Acheter du pain"     -> ajoute une tâche directement
    python todo.py liste                 -> affiche les tâches
    python todo.py finir 1               -> marque la tâche 1 comme terminée
    python todo.py supprimer 2           -> supprime la tâche 2
    python todo.py tout-fini             -> marque tout comme terminé
    python todo.py aide                  -> affiche l'aide
    python todo.py                       -> mode interactif (menu)

Les tâches sont sauvegardées dans todo.json :
- version script  : à côté de todo.py
- version exe/app : dans les dados de l'utilisateur (voir _chemin_sauvegarde)
Aucune dépendance : juste Python 3 !
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path


def _chemin_sauvegarde() -> Path:
    """Renvoie l'emplacement de todo.json.

    - Version script  (python todo.py) : à côté du script.
    - Version exe/app (PyInstaller)    : dans les dados de l'utilisateur,
      car __file__ pointerait vers un dossier temporaire qui est
      supprimé à la fermeture du programme.
    """
    if getattr(sys, "frozen", False):  # Programme compilé (.exe / .app)
        if os.name == "nt":  # Windows
            base = Path(os.environ.get("APPDATA", str(Path.home())))
        else:  # macOS / Linux
            base = Path.home() / "Library" / "Application Support"
        dossier = base / "MiniToDo"
    else:  # Script Python classique
        dossier = Path(__file__).resolve().parent
    dossier.mkdir(parents=True, exist_ok=True)
    return dossier / "todo.json"


# --- Emplacement du fichier de sauvegarde ---
FICHIER = _chemin_sauvegarde()

# S'assurer que l'affichage UTF-8 ne provoque pas de plantage
# (vieille console Windows, sortie redirigée dans un fichier, etc.)
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# --- Couleurs du terminal (désactivées si le terminal ne les gère pas) ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    """Entoure un texte d'un code couleur ANSI (ou le renvoie tel quel)."""
    if not COULEURS_ON:
        return texte
    return f"\033[{code}m{texte}\033[0m"


def vert(t):   return c(t, "32")
def jaune(t):  return c(t, "33")
def rouge(t):  return c(t, "31")
def cyan(t):   return c(t, "36")
def gras(t):   return c(t, "1")


# --- Gestion des tâches dans le fichier JSON ---

def charger():
    """Lit todo.json et renvoie la liste des tâches."""
    if not FICHIER.exists():
        return []
    try:
        return json.loads(FICHIER.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        print(rouge("⚠ Fichier todo.json illisible, je repars de zéro."))
        return []


def sauvegarder(taches):
    """Écrit la liste des tâches dans todo.json."""
    FICHIER.write_text(
        json.dumps(taches, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def ajouter(taches, texte):
    texte = texte.strip()
    if not texte:
        print(rouge("✖ La tâche ne peut pas être vide."))
        return taches
    taches.append({
        "texte": texte,
        "faite": False,
        "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
    })
    sauvegarder(taches)
    print(vert(f"✔ Tâche ajoutée : « {texte} »"))
    return taches


def afficher(taches):
    """Affiche la liste numérotée des tâches."""
    if not taches:
        print(cyan("🎉 Aucune tâche ! Profite ou ajoute-en une : "))
        print(cyan("   python todo.py \"Ma prochaine tâche\""))
        return

    a_faire = [t for t in taches if not t["faite"]]
    finies = [t for t in taches if t["faite"]]
    print(gras(f"📝 Ma liste de tâches  ({len(a_faire)} à faire, {len(finies)} terminée(s))"))
    print(c("─" * 46, "90"))
    for i, t in enumerate(taches, 1):
        numero = gras(f"{i:>2}.")
        if t["faite"]:
            etat, texte = vert("✔"), c(t["texte"], "90")
        else:
            etat, texte = jaune("⬜"), t["texte"]
        print(f"{numero} {etat} {texte}  {c('(' + t['date'] + ')', '90')}")
    print(c("─" * 46, "90"))


def finir(taches, numero):
    """Marque la tâche numéro N comme terminée."""
    if not 1 <= numero <= len(taches):
        print(rouge(f"✖ Pas de tâche n°{numero}. (tu en as {len(taches)})"))
        return taches
    taches[numero - 1]["faite"] = True
    sauvegarder(taches)
    print(vert(f"✔ Bien joué ! « {taches[numero - 1]['texte']} » est terminée."))
    return taches


def supprimer(taches, numero):
    """Supprime la tâche numéro N."""
    if not 1 <= numero <= len(taches):
        print(rouge(f"✖ Pas de tâche n°{numero}. (tu en as {len(taches)})"))
        return taches
    tache = taches.pop(numero - 1)
    sauvegarder(taches)
    print(rouge(f"🗑 Tâche supprimée : « {tache['texte']} »"))
    return taches


def tout_fini(taches):
    """Marque toutes les tâches comme terminées."""
    if not taches:
        print(cyan("Rien à cocher !"))
        return taches
    for t in taches:
        t["faite"] = True
    sauvegarder(taches)
    print(vert("✔ Toutes les tâches sont terminées. Champion ! 🏆"))
    return taches


AIDE = """
📝 AIDE — Mini To-Do

  python todo.py "Ajouter du lait"   ➜ ajoute une tâche
  python todo.py liste               ➜ affiche toutes les tâches
  python todo.py finir 3             ➜ coche la tâche n°3
  python todo.py supprimer 2         ➜ supprime la tâche n°2
  python todo.py tout-fini           ➜ coche tout d'un coup
  python todo.py                     ➜ mode interactif (menu)
  python todo.py aide                ➜ cette aide

💾 Sauvegarde automatique dans todo.json (à côté du script).
"""


# --- Mode interactif ---

def interactif():
    taches = charger()
    print(gras("📝 Mini To-Do — mode interactif (tape « aide » ou « quit »)"))
    while True:
        try:
            entree = input(cyan("\n➜ ta commande : ")).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nÀ bientôt ! 👋")
            return

        if not entree:
            afficher(taches)
        elif entree in ("quit", "quitter", "q"):
            print("À bientôt ! 👋")
            return
        elif entree in ("aide", "help", "?"):
            print(AIDE)
        elif entree == "liste" or entree == "l":
            afficher(taches)
        elif entree.startswith("finir "):
            try:
                taches = finir(taches, int(entree.split()[1]))
            except ValueError:
                print(rouge("✖ Exemple : finir 3"))
        elif entree.startswith("supprimer "):
            try:
                taches = supprimer(taches, int(entree.split()[1]))
            except ValueError:
                print(rouge("✖ Exemple : supprimer 2"))
        elif entree == "tout-fini":
            taches = tout_fini(taches)
        else:
            taches = ajouter(taches, entree)


# --- Point d'entrée : commandes en ligne de commande ---

def main():
    args = sys.argv[1:]
    taches = charger()

    if not args:
        interactif()
        return

    commande = args[0].lower()

    if commande in ("liste", "l", "ls", "show"):
        afficher(taches)
    elif commande in ("aide", "help", "--help", "-h"):
        print(AIDE)
    elif commande == "finir" and len(args) > 1:
        try:
            taches = finir(taches, int(args[1]))
        except ValueError:
            print(rouge("✖ Usage : python todo.py finir <numéro>"))
    elif commande in ("supprimer", "rm", "del") and len(args) > 1:
        try:
            taches = supprimer(taches, int(args[1]))
        except ValueError:
            print(rouge("✖ Usage : python todo.py supprimer <numéro>"))
    elif commande == "tout-fini":
        taches = tout_fini(taches)
    elif commande in ("ajouter", "add", "+") and len(args) > 1:
        taches = ajouter(taches, " ".join(args[1:]))
    else:
        # Tout le reste est considéré comme le texte de la tâche
        taches = ajouter(taches, " ".join(args))

    afficher(taches)


if __name__ == "__main__":
    main()
