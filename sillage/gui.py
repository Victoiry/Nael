#!/usr/bin/env python3
"""Lanceur graphique de Sillage : petit tableau de bord + interface web."""

import argparse
import sys
import threading
import webbrowser
from pathlib import Path

RACINE = Path(__file__).resolve().parent
if str(RACINE / "src") not in sys.path:
    sys.path.insert(0, str(RACINE / "src"))


def smoke() -> int:
    from sillage import __version__
    from sillage.magasin import Magasin  # noqa: F401
    from sillage.serveur import DOSSIER_WEB, NOM, ServeurSillage  # noqa: F401

    if not (DOSSIER_WEB / "index.html").is_file():
        print(f"Interface web introuvable : {DOSSIER_WEB}", file=sys.stderr)
        return 1
    print(f"{NOM} {__version__} — interface graphique et web prêtes")
    return 0


def lancer() -> int:
    import tkinter as tk
    from tkinter import ttk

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

    racine = tk.Tk()
    racine.title(f"{NOM} {__version__}")
    racine.geometry("520x260")
    racine.minsize(460, 240)

    cadre = ttk.Frame(racine, padding=28)
    cadre.pack(fill="both", expand=True)
    ttk.Label(cadre, text=f"🌊 {NOM}", font=("TkDefaultFont", 22, "bold")).pack()
    ttk.Label(
        cadre,
        text="Révise au bon moment. Retiens pour longtemps.",
        font=("TkDefaultFont", 12),
    ).pack(pady=(6, 18))
    ttk.Label(cadre, text=f"Sillage fonctionne sur {url}").pack()
    ttk.Label(cadre, text=f"Données : {magasin.chemin}", wraplength=450).pack(pady=(6, 18))

    def ouvrir() -> None:
        webbrowser.open(url)

    def quitter() -> None:
        racine.destroy()
        serveur.shutdown()
        serveur.server_close()

    boutons = ttk.Frame(cadre)
    boutons.pack(pady=8)
    ttk.Button(boutons, text="Ouvrir Sillage", command=ouvrir).pack(side="left", padx=6)
    ttk.Button(boutons, text="Quitter", command=quitter).pack(side="left", padx=6)
    racine.protocol("WM_DELETE_WINDOW", quitter)
    racine.after(700, ouvrir)
    racine.mainloop()
    return 0


def main() -> int:
    parseur = argparse.ArgumentParser(description=__doc__)
    parseur.add_argument("--smoke", "--verification-paquet", action="store_true")
    args = parseur.parse_args()
    if args.smoke:
        return smoke()
    return lancer()


if __name__ == "__main__":
    raise SystemExit(main())
