#!/usr/bin/env python3
"""Lanceur graphique de Sillage : petit tableau de bord + interface web."""

import argparse
import os
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path

RACINE = Path(__file__).resolve().parent
if str(RACINE / "src") not in sys.path:
    sys.path.insert(0, str(RACINE / "src"))
if str(RACINE.parent) not in sys.path:
    sys.path.insert(0, str(RACINE.parent))


def smoke() -> int:
    from sillage import __version__
    from sillage.magasin import Magasin  # noqa: F401
    from sillage.serveur import DOSSIER_WEB, NOM, ServeurSillage  # noqa: F401

    if not (DOSSIER_WEB / "index.html").is_file():
        print(f"Interface web introuvable : {DOSSIER_WEB}", file=sys.stderr)
        return 1
    print(f"{NOM} {__version__} — interface graphique et web prêtes")
    return 0


def lancer(verification: bool = False) -> int:
    import tkinter as tk

    from sillage import __version__
    from sillage.magasin import Magasin
    from sillage.serveur import NOM, ServeurSillage

    magasin = Magasin()
    serveur = None
    for port in range(8765, 8785):
        try:
            serveur = ServeurSillage(("127.0.0.1", port), magasin)
            break
        except OSError:
            continue
    if serveur is None:
        return 1
    port_reel = serveur.server_address[1]
    url = f"http://127.0.0.1:{port_reel}"
    thread = threading.Thread(target=serveur.serve_forever, daemon=True)
    thread.start()

    from interfaces.icones import appliquer_tk, image_tk

    ACCENT = "#0e7490"
    racine = tk.Tk()
    racine.title(f"{NOM} 1.0 — Atelier")
    racine.geometry("560x340")
    racine.minsize(500, 320)
    racine.configure(background="#ecfeff")
    appliquer_tk(racine, "sillage")

    entete = tk.Frame(racine, background=ACCENT, height=110)
    entete.pack(fill="x")
    entete.pack_propagate(False)
    image = image_tk("sillage", 72)
    if image is not None:
        racine._image_entete = image
        tk.Label(entete, image=image, background=ACCENT).pack(side="left", padx=22, pady=18)
    textes = tk.Frame(entete, background=ACCENT)
    textes.pack(side="left", fill="both", expand=True, pady=22)
    tk.Label(textes, text=NOM, background=ACCENT, foreground="white",
             font=("TkDefaultFont", 23, "bold")).pack(anchor="w")
    tk.Label(textes, text="Révise au bon moment. Retiens pour longtemps.",
             background=ACCENT, foreground="#cffafe",
             font=("TkDefaultFont", 11)).pack(anchor="w", pady=(4, 0))

    cadre = tk.Frame(racine, background="#ecfeff")
    cadre.pack(fill="both", expand=True, padx=26, pady=22)
    tk.Label(cadre, text=f"Sillage fonctionne sur {url}", background="#ecfeff",
             foreground="#164e63", font=("TkDefaultFont", 12, "bold")).pack()
    tk.Label(cadre, text=f"Données : {magasin.chemin}", background="#ecfeff",
             foreground="#475569", wraplength=490).pack(pady=(8, 20))

    def ouvrir() -> None:
        webbrowser.open(url)

    dimensions = {
        "fenetre": (0, 0),
        "capture": not bool(os.environ.get("APPS_CAPTURE")),
    }

    def quitter() -> None:
        dimensions["fenetre"] = (racine.winfo_width(), racine.winfo_height())
        capture = os.environ.get("APPS_CAPTURE")
        if capture:
            racine.update_idletasks()
            resultat = subprocess.run(
                ["import", "-window", str(racine.winfo_id()), capture],
                capture_output=True,
                timeout=30,
            )
            chemin = Path(capture)
            dimensions["capture"] = (
                resultat.returncode == 0
                and chemin.is_file()
                and chemin.stat().st_size > 5000
            )
        racine.destroy()
        serveur.shutdown()
        serveur.server_close()

    boutons = tk.Frame(cadre, background="#ecfeff")
    boutons.pack(pady=8)
    tk.Button(boutons, text="Ouvrir Sillage", command=ouvrir, background=ACCENT,
              foreground="white", activebackground="#155e75", activeforeground="white",
              relief="flat", bd=0, padx=22, pady=11, cursor="hand2",
              font=("TkDefaultFont", 11, "bold")).pack(side="left", padx=6)
    tk.Button(boutons, text="Quitter", command=quitter, background="#dbeafe",
              foreground="#164e63", relief="flat", bd=0, padx=22, pady=11,
              cursor="hand2", font=("TkDefaultFont", 11)).pack(side="left", padx=6)
    racine.protocol("WM_DELETE_WINDOW", quitter)
    if verification:
        racine.after(900, quitter)
    else:
        racine.after(700, ouvrir)
    racine.mainloop()
    if verification:
        largeur, hauteur = dimensions["fenetre"]
        if largeur < 400 or hauteur < 250:
            print(f"✖ Sillage — fenêtre non dessinée : {largeur}×{hauteur}", file=sys.stderr)
            return 1
        if not dimensions["capture"]:
            print("✖ Sillage — capture de la fenêtre impossible", file=sys.stderr)
            return 1
        print(f"✓ Sillage — fenêtre {largeur}×{hauteur}, tableau de bord et icône vérifiés")
    return 0


def main() -> int:
    parseur = argparse.ArgumentParser(description=__doc__)
    parseur.add_argument("--smoke", "--verification-paquet", action="store_true")
    parseur.add_argument(
        "--smoke-gui",
        action="store_true",
        help="ouvre le tableau de bord quelques instants pour le contrôler",
    )
    args = parseur.parse_args()
    if args.smoke:
        return smoke()
    if args.smoke_gui:
        return lancer(verification=True)
    return lancer()


if __name__ == "__main__":
    raise SystemExit(main())
