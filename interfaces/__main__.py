#!/usr/bin/env python3
"""Point d'entrée graphique : python -m interfaces --projet calculette."""

import argparse
import sys


def main() -> int:
    parseur = argparse.ArgumentParser(description="Interface graphique")
    parseur.add_argument("--projet", help="identifiant du programme")
    parseur.add_argument(
        "--smoke",
        "--verification-paquet",
        action="store_true",
        help="vérifie les ressources sans ouvrir de fenêtre",
    )
    args = parseur.parse_args()

    projet = args.projet
    if not projet:
        from interfaces.noyau import projet_par_defaut
        projet = projet_par_defaut()
    if not projet:
        print("✖ Aucun projet précisé", file=sys.stderr)
        return 2

    if args.smoke:
        from interfaces.noyau import verifier_interface
        try:
            message = verifier_interface(projet)
        except Exception as erreur:  # noqa: BLE001
            print(f"✖ {erreur}", file=sys.stderr)
            return 1
        print(message)
        return 0

    from interfaces.lanceur import lancer
    return lancer(projet)


if __name__ == "__main__":
    raise SystemExit(main())
