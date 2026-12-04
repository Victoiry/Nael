#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
⏱️ Minuteur Pomodoro — la technique 25 min / 5 min, dans ton terminal.

Utilisation :
    python pomodoro.py                          -> session classique : 4 cycles de 25/5
    python pomodoro.py --travail 50 --pause 10  -> sessions longues
    python pomodoro.py --cycles 2               -> seulement 2 cycles
    python pomodoro.py --silencieux             -> pas de bip à la fin des phases
    python pomodoro.py --travail 0.05 --pause 0.03 --cycles 1   -> test éclair 😄

Ctrl+C pour tout arrêter proprement.
Aucune dépendance : juste Python 3 !
"""

import argparse
import math
import sys
import time

# --- Couleurs du terminal ---
COULEURS_ON = sys.stdout.isatty()


def c(texte, code):
    return f"\033[{code}m{texte}\033[0m" if COULEURS_ON else texte


def vert(t):  return c(t, "32")
def jaune(t): return c(t, "33")
def rouge(t): return c(t, "31")
def cyan(t):  return c(t, "36")
def gras(t):  return c(t, "1")


LARGEUR_BARRE = 30


def compte_a_rebours(duree_secondes: float, etiquette: str, emoji: str, silencieux: bool = False):
    """Affiche un compte à rebours sur une seule ligne, avec barre de progression."""
    debut = time.monotonic()
    fin = debut + duree_secondes
    while True:
        restant = max(0.0, fin - time.monotonic())
        minutes, secondes = divmod(math.ceil(restant), 60)
        if duree_secondes > 0:
            avances = 1 - restant / duree_secondes
        else:
            avances = 1
        barre = "█" * int(LARGEUR_BARRE * avances) + "░" * (LARGEUR_BARRE - int(LARGEUR_BARRE * avances))
        sys.stdout.write(f"\r{emoji} {etiquette} {minutes:02d}:{secondes:02d} {barre}")
        sys.stdout.flush()
        if restant <= 0:
            break
        time.sleep(min(0.25, restant))
    sys.stdout.write("\n")
    if not silencieux:
        print("\a", end="", flush=True)  # petit bip terminal
        time.sleep(0.05)


def main():
    parseur = argparse.ArgumentParser(description="⏱️ Minuteur Pomodoro")
    parseur.add_argument("--travail", type=float, default=25, help="durée d'une session de concentration (minutes)")
    parseur.add_argument("--pause", type=float, default=5, help="durée d'une pause (minutes)")
    parseur.add_argument("--cycles", type=int, default=4, help="nombre de cycles travail/pause")
    parseur.add_argument("--silencieux", action="store_true", help="pas de bip sonore")
    args = parseur.parse_args()

    if args.travail <= 0 or args.pause < 0:
        print(rouge("✖ Les durées doivent être positives."))
        sys.exit(1)
    if args.cycles < 1:
        print(rouge("✖ Il faut au moins 1 cycle."))
        sys.exit(1)

    print(gras("🍅 Session Pomodoro — bon courage !"))
    cycles_finis = 0
    minutes_concentration = 0.0
    minutes_pause = 0.0
    try:
        for numero in range(1, args.cycles + 1):
            print(cyan(f"\n— Cycle {numero}/{args.cycles} : concentration ({args.travail:g} min) —"))
            compte_a_rebours(args.travail * 60, "TRAVAIL", "🔥", args.silencieux)
            cycles_finis += 1
            minutes_concentration += args.travail
            if numero < args.cycles:
                print(cyan(f"— Pause ({args.pause:g} min) — étire-toi ! ☕"))
                compte_a_rebours(args.pause * 60, "PAUSE  ", "☕", args.silencieux)
                minutes_pause += args.pause
    except KeyboardInterrupt:
        print(rouge("\n\n⏹️  Session interrompue — pas de panique."))

    print(vert(f"\n📊 Bilan : {cycles_finis} cycle(s) terminé(s), "
               f"{minutes_concentration:g} min de concentration, {minutes_pause:g} min de pause."))


if __name__ == "__main__":
    main()
