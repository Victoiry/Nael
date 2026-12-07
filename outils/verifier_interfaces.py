#!/usr/bin/env python3
"""Ouvre les 23 interfaces sous Xvfb, les contrôle et enregistre des captures.

Utilisé par la CI Linux. Nécessite python3-tk, xvfb et ImageMagick (`import`).
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from interfaces.lanceur import ApplicationGraphique, autoverifier  # noqa: E402
from interfaces.noyau import charger_catalogue  # noqa: E402


def _capturer(application: ApplicationGraphique, destination: Path) -> None:
    application.racine.update()
    commande = [
        "import",
        "-window",
        str(application.racine.winfo_id()),
        str(destination),
    ]
    resultat = subprocess.run(commande, capture_output=True, text=True, timeout=30)
    if resultat.returncode or not destination.is_file() or destination.stat().st_size < 5000:
        raise AssertionError(
            f"capture impossible : {resultat.stderr[-1000:]}"
        )


def _verifier_image(chemin: Path, largeur_min: int = 400) -> None:
    from PIL import Image

    with Image.open(chemin) as image:
        if image.width < largeur_min or image.height < 300:
            raise AssertionError(f"capture trop petite : {image.size}")
        if image.convert("RGB").getcolors(maxcolors=1_000_000) is None:
            raise AssertionError("capture illisible")


def _tester_generiques(captures: Path) -> int:
    total = 0
    for programme in charger_catalogue()["programmes"]:
        if programme.get("interface") != "graphique":
            continue
        identifiant = programme["id"]
        application = ApplicationGraphique(identifiant)
        try:
            messages = autoverifier(application)
            chemin = captures / f"{identifiant}.png"
            _capturer(application, chemin)
            _verifier_image(chemin, 500 if identifiant == "calculette" else 700)
            print(f"✓ {identifiant} — " + " ; ".join(messages), flush=True)
            total += 1
        finally:
            try:
                application.racine.destroy()
            except Exception:
                pass
    return total


def _tester_speciales(captures: Path) -> int:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["QT_DEBUG_PLUGINS"] = "1"
    commandes = [
        ("garcon-runner", [sys.executable, str(RACINE / "garcon-runner" / "garcon runner source.py"), "--smoke-gui"]),
        ("sillage", [sys.executable, str(RACINE / "sillage" / "gui.py"), "--smoke-gui"]),
        ("shortaction", [sys.executable, str(RACINE / "shortaction" / "main.py"), "--smoke-gui"]),
    ]
    for identifiant, commande in commandes:
        env["APPS_CAPTURE"] = str(captures / f"{identifiant}.png")
        resultat = subprocess.run(
            commande,
            cwd=RACINE,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=90,
        )
        sortie = resultat.stdout + resultat.stderr
        print(sortie, end="", flush=True)
        if resultat.returncode:
            raise AssertionError(f"{identifiant} : {sortie[-3000:]}")
        chemin = captures / f"{identifiant}.png"
        if not chemin.is_file() or chemin.stat().st_size < 5000:
            raise AssertionError(f"{identifiant} : capture absente")
        _verifier_image(chemin, 500)
        print(f"✓ {identifiant} — capture {chemin.stat().st_size} octets", flush=True)
    return len(commandes)


def main() -> int:
    parseur = argparse.ArgumentParser(description=__doc__)
    parseur.add_argument("--captures", required=True, help="dossier des captures PNG")
    args = parseur.parse_args()
    captures = Path(args.captures)
    captures.mkdir(parents=True, exist_ok=True)
    total = _tester_generiques(captures)
    total += _tester_speciales(captures)
    manifeste = {
        "captures": sorted(p.name for p in captures.glob("*.png")),
        "total": total,
    }
    (captures / "manifeste.json").write_text(
        json.dumps(manifeste, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if total != 23:
        print(f"✖ {total} interfaces contrôlées au lieu de 23", file=sys.stderr)
        return 1
    print(f"✓ {total} interfaces ouvertes, contrôlées et capturées")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
