#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🎲 Des — dés, pile ou face et tirages au sort.

Utilisation :
    python des.py                          -> lance 1 dé 6 faces
    python des.py 2d6+3                    -> 2 dés 6 faces + 3 (notation de jeu)
    python des.py pile                     -> pile ou face (ou : face)
    python des.py choix pizza burger sushi -> tire un choix au sort
    python des.py tirage 1 100             -> nombre aléatoire entre 1 et 100

Aléatoire fourni par `secrets` (sans tricher !).
Aucune dépendance : juste Python 3 !
"""

import re
import secrets
import sys

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def rouge(t): return c(t, "31")
def gras(t):  return c(t, "1")


MOTIF_DE = re.compile(r"^(\d*)d(\d+)([+-]\d+)?$", re.IGNORECASE)
MAX_DES = 100

AIDE = """
🎲 AIDE — Des

  python des.py                 -> 1 dé 6 faces
  python des.py 2d6+3           -> 2 dés + 3 (notation : NdX±M)
  python des.py pile            -> pile ou face
  python des.py choix A B C     -> tirage au sort parmi les choix
  python des.py tirage 1 100    -> aléatoire entre min et max
"""


def lancer_des(nb_des: int, faces: int, modificateur: int = 0):
    """Renvoie (lancers, total)."""
    lancers = [secrets.randbelow(faces) + 1 for _ in range(nb_des)]
    return lancers, sum(lancers) + modificateur


def main():
    args = sys.argv[1:]

    if not args:
        lancers, total = lancer_des(1, 6)
        print(f"🎲 Dé : {gras(str(total))}")
        return

    entree = " ".join(args).strip().lower()

    if entree in ("aide", "help", "--help", "-h"):
        print(AIDE)
        return

    # Pile ou face
    if entree in ("pile", "face"):
        resultat = secrets.choice(["pile", "face"])
        emoji = "👑" if resultat == "pile" else "🌸"
        print(f"🪙 {emoji} {gras(resultat.upper())} !")
        return

    # Notion de dé : 6, 2d6, 2d6+3, d20-2…
    match = MOTIF_DE.match(entree)
    if match:
        nb_des = int(match.group(1)) if match.group(1) else 1
        faces = int(match.group(2))
        modificateur = int(match.group(3)) if match.group(3) else 0
        if not 1 <= nb_des <= MAX_DES:
            print(rouge(f"✖ Maximum {MAX_DES} dés d'un coup."))
            sys.exit(1)
        if faces < 2:
            print(rouge("✖ Un dé doit avoir au moins 2 faces."))
            sys.exit(1)
        lancers, total = lancer_des(nb_des, faces, modificateur)
        des_texte = ", ".join(str(l) for l in lancers)
        bonus = f" {match.group(3)}" if modificateur else ""
        print(f"🎲 {nb_des}d{faces}{bonus} → [{des_texte}]{bonus} = {gras(str(total))}")
        return

    # Tirage au sort parmi des choix
    if entree.startswith("choix"):
        choix = entree[len("choix"):].split()
        if len(choix) < 2:
            print(rouge("✖ Donne au moins 2 choix. Exemple : choix pizza burger sushi"))
            sys.exit(1)
        gagnant = secrets.choice(choix)
        print(f"🎯 Tirage au sort parmi {len(choix)} choix → {gras(gagnant)} !")
        return

    # Nombre aléatoire dans un intervalle
    if entree.startswith(("tirage", "aleatoire", "aléatoire")):
        suite = entree.split()[1:]
        if len(suite) != 2:
            print(rouge("✖ Usage : tirage <min> <max>  (ex : tirage 1 100)"))
            sys.exit(1)
        try:
            mini, maxi = int(suite[0]), int(suite[1])
        except ValueError:
            print(rouge("✖ min et max doivent être des entiers."))
            sys.exit(1)
        if mini > maxi:
            mini, maxi = maxi, mini
        resultat = secrets.randbelow(maxi - mini + 1) + mini
        print(f"🔢 Aléatoire entre {mini} et {maxi} → {gras(str(resultat))}")
        return

    print(rouge(f"✖ Je ne comprends pas « {' '.join(args)} »."))
    print(AIDE)
    sys.exit(1)


if __name__ == "__main__":
    main()
