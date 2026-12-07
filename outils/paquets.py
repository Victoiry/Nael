#!/usr/bin/env python3
"""Catalogue, tests et construction des paquets des applications.

Commandes :
    python outils/paquets.py lister
    python outils/paquets.py matrice
    python outils/paquets.py generer-versions
    python outils/paquets.py tester-sources [--projet ID]
    python outils/paquets.py construire --projet ID
    python outils/paquets.py tester-artefact --projet ID

Les exécutables Windows (.exe) et les installateurs macOS (.pkg) sont
produits dans le dossier ``dist/`` de chaque projet par GitHub Actions.
"""

from __future__ import annotations

import argparse
import json
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
FICHIER_CATALOGUE = RACINE / "programmes.json"


def catalogue() -> dict:
    return json.loads(FICHIER_CATALOGUE.read_text(encoding="utf-8"))


def programmes() -> list[dict]:
    return catalogue()["programmes"]


def trouver(projet: str) -> dict:
    for programme in programmes():
        if programme["id"] == projet:
            return programme
    raise SystemExit(f"Projet inconnu : {projet}")


def nom_paquet(programme: dict) -> str:
    """Nom demandé : <NomDuProjet><VersionCourte>, ex. Calculette1.0."""
    return f"{programme['nom']}{programme['version_courte']}"


def chemin_version(programme: dict) -> Path:
    return RACINE / programme["dossier"] / nom_paquet(programme)


def generer_versions() -> None:
    for programme in programmes():
        chemin = chemin_version(programme)
        chemin.parent.mkdir(parents=True, exist_ok=True)
        contenu = (
            f"{programme['nom']} {programme['version_courte']}\n"
            f"Version complete : {programme['version']}\n"
            f"Dossier : {programme['dossier']}\n"
            f"Point d'entree : {programme['entree']}\n"
            f"Interface : graphique\n"
            f"Collection : Atelier\n"
            f"Paquets : {nom_paquet(programme)}.exe (Windows), "
            f"{nom_paquet(programme)}.pkg (macOS universel Intel/Apple Silicon)\n"
        )
        chemin.write_text(contenu, encoding="utf-8")
        print(f"✓ {chemin.relative_to(RACINE)}")


def verifier_versions() -> None:
    manquants = [str(chemin_version(p).relative_to(RACINE)) for p in programmes()
                 if not chemin_version(p).is_file()]
    if manquants:
        raise SystemExit("Fichiers de version manquants : " + ", ".join(manquants))
    print(f"✓ {len(programmes())} fichiers de version présents")


def _environnement(programme: dict | None = None) -> dict:
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["NO_COLOR"] = "1"
    env.setdefault("SDL_VIDEODRIVER", "dummy")
    env.setdefault("SDL_AUDIODRIVER", "dummy")
    # Les tests de paquets doivent ouvrir une vraie fenêtre native sur
    # Windows et macOS. Offscreen n’est utile que sur un Linux sans affichage.
    if sys.platform.startswith("linux") and not env.get("DISPLAY"):
        env.setdefault("QT_QPA_PLATFORM", "offscreen")
    else:
        env.pop("QT_QPA_PLATFORM", None)
    if programme and programme.get("pythonpath"):
        env["PYTHONPATH"] = str(RACINE / programme["pythonpath"])
    return env


def _executer(commande: list[str], *, cwd: Path | None = None,
              env: dict | None = None, timeout: int = 30) -> subprocess.CompletedProcess:
    return subprocess.run(
        commande,
        cwd=str(cwd or RACINE),
        env=env,
        input="",
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def _preparer_dossier_test(programme: dict, dossier: Path) -> None:
    for nom, contenu in programme.get("test", {}).get("fichiers", {}).items():
        (dossier / nom).write_text(contenu, encoding="utf-8")


def _tester_commande(programme: dict, commande: list[str], *, timeout: int = 30) -> None:
    test = programme.get("test", {})
    with tempfile.TemporaryDirectory(prefix=f"apps-{programme['id']}-") as temporaire:
        dossier = Path(temporaire)
        _preparer_dossier_test(programme, dossier)
        cwd = dossier if test.get("dossier_temporaire") or test.get("fichiers") else RACINE
        resultat = _executer(
            commande + [str(a) for a in test.get("args", [])],
            cwd=cwd,
            env=_environnement(programme),
            timeout=timeout,
        )
        sortie = resultat.stdout + resultat.stderr
        attendu = test.get("code", 0)
        if resultat.returncode != attendu:
            raise AssertionError(
                f"code {resultat.returncode} (attendu {attendu})\n{sortie[-3000:]}"
            )
        for texte in test.get("contient", []):
            if texte.lower() not in sortie.lower():
                raise AssertionError(f"« {texte} » absent de la sortie\n{sortie[-3000:]}")


def _tester_tests_unitaires(programme: dict) -> None:
    chemin = programme.get("tests_unitaires")
    if not chemin:
        return
    resultat = _executer(
        [sys.executable, "-m", "unittest", "discover", "-s", chemin],
        env=_environnement(programme),
        timeout=180,
    )
    if resultat.returncode:
        raise AssertionError((resultat.stdout + resultat.stderr)[-4000:])


def _est_application_graphique(programme: dict) -> bool:
    return programme["type"] in {"gui", "jeu", "web"}


def _commande_interface_source(programme: dict) -> list[str] | None:
    interface = programme.get("interface")
    if interface == "graphique":
        return [sys.executable, "-m", "interfaces", "--projet", programme["id"], "--smoke"]
    if interface == "sillage":
        return [sys.executable, str(RACINE / "sillage" / "gui.py"), "--smoke"]
    if programme["id"] == "shortaction":
        return [sys.executable, str(RACINE / "shortaction" / "main.py"), "--smoke"]
    if programme["type"] == "jeu":
        return [sys.executable, str(RACINE / programme["entree"]), "--smoke"]
    return None


def tester_source(programme: dict) -> None:
    _tester_tests_unitaires(programme)

    if programme["type"] == "jeu":
        source = RACINE / programme["entree"]
        compile(source.read_text(encoding="utf-8-sig"), str(source), "exec")
    elif programme.get("test"):
        _tester_commande(
            programme,
            [sys.executable, str(RACINE / programme["entree"])],
            timeout=45,
        )

    commande_interface = _commande_interface_source(programme)
    if commande_interface:
        resultat = _executer(commande_interface, env=_environnement(programme), timeout=45)
        if resultat.returncode:
            raise AssertionError((resultat.stdout + resultat.stderr)[-3000:])


def _artefacts(programme: dict) -> tuple[Path, Path | None, Path | None]:
    """Renvoie (artefact exécutable, paquet macOS, application macOS)."""
    base = nom_paquet(programme)
    dist = RACINE / programme["dossier"] / "dist"
    if sys.platform == "win32":
        return dist / f"{base}.exe", None, None
    if sys.platform == "darwin":
        if _est_application_graphique(programme):
            app = dist / f"{base}.app"
            executable = app / "Contents" / "MacOS" / base
            return executable, dist / f"{base}.pkg", app
        return dist / base, dist / f"{base}.pkg", None
    return dist / base, None, None


def _tester_lancement_graphique(executable: Path) -> None:
    """Un programme graphique/jeu est valide s'il reste actif 5 secondes."""
    processus = subprocess.Popen(
        [str(executable)],
        cwd=str(RACINE),
        env=_environnement(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        sortie, erreurs = processus.communicate(timeout=6)
        texte = (sortie + erreurs).decode("utf-8", errors="replace")
        if processus.returncode != 0:
            raise AssertionError(f"arrêt immédiat, code {processus.returncode}\n{texte[-3000:]}")
    except subprocess.TimeoutExpired:
        processus.kill()
        processus.wait()



def _est_macho(chemin: Path) -> bool:
    """Détecte les binaires Mach-O (y compris les binaires universels)."""
    try:
        with chemin.open("rb") as fichier:
            magique = fichier.read(4)
    except OSError:
        return False
    return magique in {
        b"\xfe\xed\xfa\xce", b"\xce\xfa\xed\xfe",
        b"\xfe\xed\xfa\xcf", b"\xcf\xfa\xed\xfe",
        b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca",
    }


def _verifier_application_universelle(application: Path) -> None:
    """Contrôle toutes les tranches Mach-O, pas seulement le lanceur."""
    binaires = [p for p in application.rglob("*") if p.is_file() and _est_macho(p)]
    if not binaires:
        raise AssertionError(f"aucun binaire Mach-O trouvé dans {application}")
    for binaire in binaires:
        resultat = _executer(["lipo", "-info", str(binaire)], timeout=30)
        info = resultat.stdout + resultat.stderr
        if resultat.returncode or "x86_64" not in info or "arm64" not in info:
            raise AssertionError(f"binaire non universel : {binaire} : {info}")
    print(f"✓ {application.name} : {len(binaires)} binaires universels x86_64 + arm64")

def tester_artefact(programme: dict) -> None:
    executable, paquet, application = _artefacts(programme)
    if not executable.is_file() or executable.stat().st_size == 0:
        raise AssertionError(f"exécutable absent ou vide : {executable}")
    if sys.platform == "darwin":
        if not paquet or not paquet.is_file() or paquet.stat().st_size == 0:
            raise AssertionError(f"paquet .pkg absent ou vide : {paquet}")
        resultat = _executer(["pkgutil", "--payload-files", str(paquet)], timeout=60)
        if resultat.returncode:
            raise AssertionError(resultat.stdout + resultat.stderr)
        if application and not application.is_dir():
            raise AssertionError(f"application absente : {application}")
        if os.environ.get("APPS_UNIVERSEL") == "1" and application:
            _verifier_application_universelle(application)

    if _est_application_graphique(programme):
        # Ouvre réellement la fenêtre (et teste ses commandes) : une simple
        # vérification des ressources ne suffit pas pour une application GUI.
        resultat = _executer([str(executable), "--smoke-gui"], timeout=60)
        if resultat.returncode:
            raise AssertionError((resultat.stdout + resultat.stderr)[-3000:])
    elif programme.get("test"):
        _tester_commande(programme, [str(executable)], timeout=45)


def _commande_pyinstaller(programme: dict) -> list[str]:
    base = nom_paquet(programme)
    dossier = RACINE / programme["dossier"]
    interface = programme.get("interface")
    if interface == "graphique":
        entree = RACINE / "interfaces" / "__main__.py"
    elif interface == "sillage":
        entree = RACINE / "sillage" / "gui.py"
    else:
        entree = RACINE / programme["entree"]

    commande = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm", "--clean", "--onefile",
        "--name", base,
        "--distpath", str(dossier / "dist"),
        "--workpath", str(dossier / "build" / "pyinstaller"),
        "--specpath", str(dossier),
        "--runtime-hook", str(RACINE / "outils" / "runtime_utf8.py"),
    ]
    commande.append("--windowed" if _est_application_graphique(programme) else "--console")
    if sys.platform == "darwin" and os.environ.get("APPS_UNIVERSEL") == "1":
        commande += ["--target-arch", "universal2"]
    commande += ["--paths", str(RACINE)]

    # Icônes propres à chaque application (fenêtre et paquet).
    icone_png = RACINE / "icones" / f"{programme['id']}.png"
    if icone_png.is_file():
        commande += ["--add-data", f"{icone_png}{os.pathsep}icones"]
        if sys.platform == "win32":
            icone_native = RACINE / "icones" / f"{programme['id']}.ico"
        elif sys.platform == "darwin":
            icone_native = RACINE / "icones" / f"{programme['id']}.icns"
        else:
            icone_native = icone_png
        if icone_native.is_file():
            commande += ["--icon", str(icone_native)]

    for chemin in programme.get("chemins", []):
        commande += ["--paths", str(RACINE / chemin)]
    for donnee in programme.get("donnees", []):
        source = str(RACINE / donnee["source"])
        commande += ["--add-data", f"{source}{os.pathsep}{donnee['destination']}"]

    if interface == "graphique":
        # Le lanceur graphique embarque le moteur, le catalogue et son identité.
        config = dossier / "build" / "projet.json"
        config.parent.mkdir(parents=True, exist_ok=True)
        config.write_text(
            json.dumps({"projet": programme["id"]}, ensure_ascii=False),
            encoding="utf-8",
        )
        commande += [
            "--add-data", f"{RACINE / 'programmes.json'}{os.pathsep}.",
            "--add-data", f"{RACINE / programme['entree']}{os.pathsep}programme",
            "--add-data", f"{config}{os.pathsep}.",
        ]

    for module in programme.get("collecte", []):
        commande += ["--collect-all", module]
    commande.append(str(entree))
    return commande


def _construire_pkg_macos(programme: dict) -> None:
    base = nom_paquet(programme)
    dossier = RACINE / programme["dossier"]
    dist = dossier / "dist"
    paquet = dist / f"{base}.pkg"
    identifiant = f"fr.victoiry.apps.{programme['id']}"
    if paquet.exists():
        paquet.unlink()

    if _est_application_graphique(programme):
        application = dist / f"{base}.app"
        if not application.is_dir():
            raise SystemExit(f"Application macOS non produite : {application}")
        # Un paquet « root » installe toujours exactement dans
        # /Applications/<app>, sans relocalisation par macOS.
        racine_paquet = dist / "pkg-root"
        if racine_paquet.exists():
            shutil.rmtree(racine_paquet)
        destination = racine_paquet / "Applications"
        destination.mkdir(parents=True)
        shutil.copytree(application, destination / application.name, symlinks=True)

        # Sans cela, macOS peut « relocaliser » l'installation vers une
        # copie existante de l'app au lieu de l'installer dans /Applications.
        composants = dist / "composants.plist"
        subprocess.run([
            "pkgbuild", "--analyze", "--root", str(racine_paquet), str(composants),
        ], check=True)
        with composants.open("rb") as fichier:
            description = plistlib.load(fichier)
        for composant in description:
            composant["BundleIsRelocatable"] = False
        with composants.open("wb") as fichier:
            plistlib.dump(description, fichier)

        subprocess.run([
            "pkgbuild", "--root", str(racine_paquet),
            "--component-plist", str(composants),
            "--install-location", "/",
            "--identifier", identifiant,
            "--version", programme["version"],
            str(paquet),
        ], check=True)
        shutil.rmtree(racine_paquet)
        composants.unlink(missing_ok=True)
        return

    executable = dist / base
    if not executable.is_file():
        raise SystemExit(f"Exécutable macOS non produit : {executable}")
    racine_paquet = dist / "pkg-root"
    if racine_paquet.exists():
        shutil.rmtree(racine_paquet)
    destination = racine_paquet / "usr" / "local" / "bin"
    destination.mkdir(parents=True)
    cible = destination / base
    shutil.copy2(executable, cible)
    cible.chmod(0o755)
    subprocess.run([
        "pkgbuild", "--root", str(racine_paquet),
        "--install-location", "/",
        "--identifier", identifiant,
        "--version", programme["version"],
        str(paquet),
    ], check=True)
    shutil.rmtree(racine_paquet)


def construire(programme: dict) -> None:
    verifier_versions()
    subprocess.run(_commande_pyinstaller(programme), cwd=str(RACINE), check=True)
    if sys.platform == "darwin":
        _construire_pkg_macos(programme)
    executable, paquet, _ = _artefacts(programme)
    print(f"✓ {executable.relative_to(RACINE)}")
    if paquet:
        print(f"✓ {paquet.relative_to(RACINE)}")


def installer_dependances(programme: dict) -> None:
    dependances = list(programme.get("dependances", []))
    if sys.platform == "darwin":
        dependances += programme.get("dependances_macos", [])
    if dependances:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", *dependances],
            cwd=str(RACINE),
            check=True,
        )
    print(f"✓ dépendances de {programme['id']}")


def tester_installe(programme: dict) -> None:
    """Teste le programme après installation du .pkg (macOS)."""
    base = nom_paquet(programme)
    if sys.platform != "darwin":
        return tester_artefact(programme)
    if _est_application_graphique(programme):
        applications = sorted(Path("/Applications").glob(f"{base}*.app"))
        if not applications:
            raise AssertionError(
                f"application installée introuvable : /Applications/{base}*.app"
            )
        dossier_macos = applications[0] / "Contents" / "MacOS"
        executables = [p for p in dossier_macos.iterdir() if p.is_file()] if dossier_macos.is_dir() else []
        if not executables:
            raise AssertionError(f"exécutable installé introuvable dans {dossier_macos}")
        executable = executables[0]
    else:
        executable = Path("/usr/local/bin") / base
    if not executable.is_file():
        raise AssertionError(f"programme installé introuvable : {executable}")
    if _est_application_graphique(programme):
        # Ouvre réellement la fenêtre (et teste ses commandes) : une simple
        # vérification des ressources ne suffit pas pour une application GUI.
        resultat = _executer([str(executable), "--smoke-gui"], timeout=60)
        if resultat.returncode:
            raise AssertionError((resultat.stdout + resultat.stderr)[-3000:])
    elif programme.get("test"):
        _tester_commande(programme, [str(executable)], timeout=45)


def main() -> int:
    parseur = argparse.ArgumentParser(description=__doc__)
    sous = parseur.add_subparsers(dest="commande", required=True)
    sous.add_parser("lister")
    sous.add_parser("matrice")
    sous.add_parser("generer-versions")
    sous.add_parser("verifier-versions")
    for nom in ("tester-sources", "construire", "tester-artefact",
                "installer-dependances", "tester-installe"):
        p = sous.add_parser(nom)
        p.add_argument("--projet", help="identifiant du projet (défaut : tous)")
    args = parseur.parse_args()

    if args.commande == "lister":
        for programme in programmes():
            print(f"{programme['id']:16} {nom_paquet(programme):24} {programme['type']}")
        return 0
    if args.commande == "matrice":
        print(json.dumps({"projet": [p["id"] for p in programmes()]}))
        return 0
    if args.commande == "generer-versions":
        generer_versions()
        return 0
    if args.commande == "verifier-versions":
        verifier_versions()
        return 0

    selection = [trouver(args.projet)] if args.projet else programmes()
    echecs = []
    for programme in selection:
        try:
            if args.commande == "tester-sources":
                tester_source(programme)
            elif args.commande == "construire":
                construire(programme)
            elif args.commande == "tester-artefact":
                tester_artefact(programme)
            elif args.commande == "installer-dependances":
                installer_dependances(programme)
            elif args.commande == "tester-installe":
                tester_installe(programme)
            print(f"✓ {programme['id']} — {args.commande}")
        except Exception as erreur:  # noqa: BLE001 — rapport lisible en CI
            echecs.append(programme["id"])
            print(f"✖ {programme['id']} — {erreur}", file=sys.stderr)
    if echecs:
        print("Échecs : " + ", ".join(echecs), file=sys.stderr)
        return 1
    print(f"✓ {len(selection)} programme(s) — {args.commande}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
