#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
⏱️ Chrono — un chronomètre qui survit à la fermeture du terminal.

Utilisation :
    python chrono.py demarrer   -> démarre le chronomètre
    python chrono.py tour       -> note un temps intermédiaire
    python chrono.py statut     -> affiche le temps écoulé
    python chrono.py arret      -> arrête : affiche le résultat et efface
    python chrono.py reset      -> oublie tout

L'état est sauvegardé dans chrono.json (à côté du script, ignoré par Git),
donc tu peux fermer le terminal entre deux commandes sans rien perdre.
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

def _chemin_sauvegarde() -> Path:
    """Fichier de données persistant, aussi en version compilée."""
    if getattr(sys, "frozen", False):
        if os.name == "nt":
            base = Path(os.environ.get("APPDATA", str(Path.home())))
        else:
            base = Path.home() / "Library" / "Application Support"
        dossier = base / "Nael" / "Chrono"
    else:
        dossier = Path(__file__).resolve().parent
    dossier.mkdir(parents=True, exist_ok=True)
    return dossier / "chrono.json"


FICHIER = _chemin_sauvegarde()

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def rouge(t): return c(t, "31")
def cyan(t):  return c(t, "36")
def gras(t):  return c(t, "1")


AIDE = """
⏱️ AIDE — Chrono

  demarrer   démarre le chronomètre
  tour       note un temps intermédiaire
  statut     affiche le temps écoulé
  arret      arrête et affiche le résultat
  reset      efface tout
"""


def charger() -> dict:
    if not FICHIER.exists():
        return {"demarrage": None, "tours": []}
    try:
        etat = json.loads(FICHIER.read_text(encoding="utf-8"))
        if isinstance(etat, dict) and "tours" in etat:
            return etat
    except (json.JSONDecodeError, OSError):
        pass
    return {"demarrage": None, "tours": []}


def sauvegarder(etat: dict):
    FICHIER.write_text(json.dumps(etat, ensure_ascii=False, indent=2), encoding="utf-8")


def formater(secondes: float) -> str:
    """125.4 -> 00:02:05,4"""
    secondes = max(0.0, secondes)
    heures, reste = divmod(int(secondes), 3600)
    minutes, secondes_entieres = divmod(reste, 60)
    dixiemes = int((secondes - int(secondes)) * 10)
    return f"{heures:02d}:{minutes:02d}:{secondes_entieres:02d},{dixiemes}"


def en_cours(etat: dict):
    """Renvoie le temps écoulé en secondes si le chrono tourne, sinon None."""
    if not etat.get("demarrage"):
        return None
    try:
        debut = datetime.fromisoformat(etat["demarrage"])
    except ValueError:
        return None
    return (datetime.now() - debut).total_seconds()


def main():
    args = [a.lower() for a in sys.argv[1:]]
    commande = args[0] if args else "aide"
    etat = charger()

    if commande in ("aide", "help", "--help", "-h"):
        print(AIDE)
        return

    if commande == "demarrer":
        if etat.get("demarrage"):
            ecoule = en_cours(etat) or 0
            print(cyan(f"⏱️  Tourne déjà depuis {formater(ecoule)} (reset pour repartir)."))
            return
        etat["demarrage"] = datetime.now().isoformat()
        etat["tours"] = []
        sauvegarder(etat)
        print(vert("▶️  Chrono démarré ! (« tour » pour des temps intermédiaires, « arret » pour finir)"))
        return

    if commande == "reset":
        sauvegarder({"demarrage": None, "tours": []})
        print(vert("🧹 Chrono remis à zéro."))
        return

    # Les commandes suivantes exigent un chrono qui tourne
    ecoule = en_cours(etat)
    if ecoule is None:
        print(rouge("✖ Le chrono ne tourne pas — lance « python chrono.py demarrer »."))
        sys.exit(1)

    if commande == "tour":
        etat["tours"].append(datetime.now().isoformat())
        sauvegarder(etat)
        print(cyan(f"🚩 Tour n°{len(etat['tours'])} noté à {formater(ecoule)}"))
        return

    if commande == "statut":
        print(f"⏱️  Temps écoulé : {gras(formater(ecoule))} "
              f"({len(etat['tours'])} tour(s) noté(s))")
        return

    if commande == "arret":
        print(gras("🏁 Arrêt du chrono"))
        print(f"   Temps total : {gras(formater(ecoule))}")
        precedent = datetime.fromisoformat(etat["demarrage"])
        if etat["tours"]:
            print("   Temps intermédiaires :")
            for iso in etat["tours"]:
                moment = datetime.fromisoformat(iso)
                depuis_depart = (moment - precedent).total_seconds()
                print(f"     • {formater(depuis_depart)}")
                precedent = moment
        sauvegarder({"demarrage": None, "tours": []})
        return

    print(rouge(f"✖ Commande inconnue : « {commande} »."))
    print(AIDE)
    sys.exit(1)


if __name__ == "__main__":
    main()
