#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
💶 Dépenses — suis tes dépenses simplement.

Utilisation :
    python depenses.py ajouter 12.50 "courses au marché"  -> ajoute une dépense
    python depenses.py liste                              -> liste (mois en cours)
    python depenses.py liste --tout                       -> toutes les dépenses
    python depenses.py liste --mois 2026-11               -> un mois précis
    python depenses.py total                              -> récap du mois en cours
    python depenses.py supprimer 3                        -> supprime la dépense n°3
    python depenses.py                                    -> mode interactif

La virgule décimale est acceptée (12,50).
Sauvegarde dans depenses.json (à côté du script, ignoré par Git).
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
        dossier = base / "Nael" / "Depenses"
    else:
        dossier = Path(__file__).resolve().parent
    dossier.mkdir(parents=True, exist_ok=True)
    return dossier / "depenses.json"


FICHIER = _chemin_sauvegarde()

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def jaune(t): return c(t, "33")
def rouge(t): return c(t, "31")
def cyan(t):  return c(t, "36")
def gras(t):  return c(t, "1")


def charger() -> list:
    if not FICHIER.exists():
        return []
    try:
        return json.loads(FICHIER.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        print(rouge("⚠ depenses.json illisible, je repars de zéro."))
        return []


def sauvegarder(depenses):
    FICHIER.write_text(json.dumps(depenses, ensure_ascii=False, indent=2), encoding="utf-8")


def euros(montant: float) -> str:
    return f"{montant:.2f}".replace(".", ",") + " €"


def parse_montant(texte: str) -> float:
    propre = texte.replace(" ", "").replace("€", "").replace(",", ".")
    return float(propre)


def ajouter(depenses, montant_txt: str, libelle: str):
    try:
        montant = parse_montant(montant_txt)
    except ValueError:
        print(rouge(f"✖ Montant invalide : « {montant_txt} » (ex : 12.50 ou 12,50)"))
        return depenses
    if montant <= 0:
        print(rouge("✖ Le montant doit être positif."))
        return depenses
    maintenant = datetime.now()
    depenses.append({
        "montant": round(montant, 2),
        "libelle": libelle.strip().strip('"').strip("'") or "Dépense",
        "date": maintenant.strftime("%d/%m/%Y %H:%M"),
        "mois": maintenant.strftime("%Y-%m"),
    })
    sauvegarder(depenses)
    print(vert(f"✔ Dépense ajoutée : {euros(montant)} — {depenses[-1]['libelle']}"))
    return depenses


def afficher(depenses, mois=None, tout=False):
    if tout:
        selection = list(enumerate(depenses))
        titre = "toutes les dépenses"
    else:
        mois = mois or datetime.now().strftime("%Y-%m")
        selection = [(i, d) for i, d in enumerate(depenses) if d.get("mois") == mois]
        titre = f"mois {mois}"
    if not selection:
        print(cyan(f"🎉 Aucune dépense pour {titre}."))
        return
    print(gras(f"💶 {titre.capitalize()} ({len(selection)} dépense(s))"))
    print(c("─" * 56, "90"))
    total = 0.0
    for i, d in selection:
        total += d["montant"]
        print(f"{i + 1:>3}. {d['date']}   {euros(d['montant']):>12}   {d['libelle']}")
    print(c("─" * 56, "90"))
    print(gras(f"     Total : {euros(total)}"))


def total(depenses, mois=None):
    mois = mois or datetime.now().strftime("%Y-%m")
    du_mois = [d for d in depenses if d.get("mois") == mois]
    if not du_mois:
        print(cyan(f"Aucune dépense en {mois}."))
        return
    sommes = [d["montant"] for d in du_mois]
    moyenne = sum(sommes) / len(sommes)
    plus_grosses = sorted(du_mois, key=lambda d: d["montant"], reverse=True)[:3]
    print(gras(f"📊 Récap de {mois}"))
    print(f"  Dépenses      : {len(du_mois)}")
    print(f"  Total         : {gras(euros(sum(sommes)))}")
    print(f"  En moyenne    : {euros(moyenne)} par dépense")
    if plus_grosses:
        print(f"  Plus grosses   :")
        for d in plus_grosses:
            print(f"    • {euros(d['montant']):>12}  {d['libelle']}")


def supprimer(depenses, numero):
    if not 1 <= numero <= len(depenses):
        print(rouge(f"✖ Pas de dépense n°{numero} (tu en as {len(depenses)})."))
        return depenses
    depense = depenses.pop(numero - 1)
    sauvegarder(depenses)
    print(rouge(f"🗑 Dépense supprimée : {euros(depense['montant'])} — {depense['libelle']}"))
    return depenses


AIDE = """
💶 AIDE — Dépenses

  ajouter <montant> <libellé>   -> ajoute une dépense
  liste [--tout | --mois AAAA-MM]
  total [--mois AAAA-MM]
  supprimer <numéro>
  (sans argument : mode interactif)
"""


def executer(depenses, mots):
    """Exécute une commande (liste de mots). Renvoie (depenses, continuer?)."""
    if not mots:
        return depenses, True
    commande = mots[0].lower()
    reste = mots[1:]

    if commande in ("quit", "quitter", "q"):
        return depenses, False
    if commande in ("aide", "help", "?"):
        print(AIDE)
    elif commande == "ajouter" and reste:
        depenses = ajouter(depenses, reste[0], " ".join(reste[1:]))
    elif commande == "liste":
        tout = "--tout" in reste
        mois = None
        if "--mois" in reste:
            index = reste.index("--mois")
            if index + 1 < len(reste):
                mois = reste[index + 1]
            else:
                print(rouge("✖ --mois attend un mois au format AAAA-MM."))
                return depenses, True
        afficher(depenses, mois=mois, tout=tout)
    elif commande == "total":
        mois = None
        if "--mois" in reste:
            index = reste.index("--mois")
            if index + 1 < len(reste):
                mois = reste[index + 1]
        total(depenses, mois=mois)
    elif commande in ("supprimer", "rm", "del") and reste:
        try:
            depenses = supprimer(depenses, int(reste[0]))
        except ValueError:
            print(rouge("✖ Usage : supprimer <numéro>"))
    else:
        print(rouge(f"✖ Commande non comprise. Tape « aide »."))
    return depenses, True


def main():
    args = sys.argv[1:]
    depenses = charger()

    if not args:
        print(gras("💶 Dépenses — mode interactif (« aide » ou « quit »)"))
        while True:
            try:
                entree = input(cyan("\n➜ ")).strip()
            except (EOFError, KeyboardInterrupt):
                print("\nÀ bientôt ! 👋")
                return
            if not entree:
                continue
            depenses, continuer = executer(depenses, entree.split())
            if not continuer:
                print("À bientôt ! 👋")
                return
        return

    depenses, _continuer = executer(depenses, args)
    if args[0].lower() in ("ajouter", "supprimer"):
        afficher(depenses, tout=True)


if __name__ == "__main__":
    main()
