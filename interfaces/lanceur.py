"""Interface graphique Tkinter commune aux applications."""

from __future__ import annotations

import re
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from interfaces.noyau import executer, programme
from interfaces.specs import DESCRIPTIONS, SPECS

ANSI = re.compile(r"\x1b\[[0-9;]*m")


class ApplicationGraphique:
    def __init__(self, projet: str):
        self.projet = projet
        self.meta = programme(projet)
        self.spec = SPECS[projet]
        self.variables: dict[str, tk.Variable] = {}
        self.zones: dict[str, tk.Text] = {}

        self.racine = tk.Tk()
        self.racine.title(f"{self.meta['nom']} {self.meta['version_courte']}")
        self.racine.minsize(720, 540)
        self.racine.geometry("820x640")

        style = ttk.Style(self.racine)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("Titre.TLabel", font=("TkDefaultFont", 20, "bold"))
        style.configure("SousTitre.TLabel", font=("TkDefaultFont", 11))
        style.configure("Action.TButton", font=("TkDefaultFont", 12, "bold"), padding=8)

        conteneur = ttk.Frame(self.racine, padding=20)
        conteneur.pack(fill="both", expand=True)

        ttk.Label(
            conteneur,
            text=f"{self.meta['nom']} {self.meta['version_courte']}",
            style="Titre.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            conteneur,
            text=DESCRIPTIONS.get(projet, ""),
            style="SousTitre.TLabel",
            wraplength=760,
        ).pack(anchor="w", pady=(4, 18))

        formulaire = ttk.LabelFrame(conteneur, text="Paramètres", padding=14)
        formulaire.pack(fill="x")
        self._construire_formulaire(formulaire)

        actions = ttk.Frame(conteneur)
        actions.pack(fill="x", pady=14)
        self.bouton = ttk.Button(
            actions, text="Exécuter", style="Action.TButton", command=self.lancer
        )
        self.bouton.pack(side="left")
        ttk.Button(actions, text="Effacer le résultat", command=self.effacer).pack(
            side="left", padx=10
        )
        self.statut = ttk.Label(actions, text="Prêt")
        self.statut.pack(side="right")

        cadre_sortie = ttk.LabelFrame(conteneur, text="Résultat", padding=10)
        cadre_sortie.pack(fill="both", expand=True)
        self.sortie = tk.Text(
            cadre_sortie,
            wrap="word",
            font=("TkFixedFont", 11),
            background="#101418",
            foreground="#e8edf2",
            insertbackground="#e8edf2",
            relief="flat",
            padx=12,
            pady=12,
        )
        defilement = ttk.Scrollbar(cadre_sortie, orient="vertical", command=self.sortie.yview)
        self.sortie.configure(yscrollcommand=defilement.set)
        self.sortie.pack(side="left", fill="both", expand=True)
        defilement.pack(side="right", fill="y")
        self.sortie.insert(
            "1.0",
            "Bienvenue ! Renseigne les paramètres puis clique sur « Exécuter ».",
        )
        self.sortie.configure(state="disabled")

        self.racine.bind("<Return>", lambda _event: self.lancer())

    def _construire_formulaire(self, parent: ttk.Frame) -> None:
        for ligne, champ in enumerate(self.spec["champs"]):
            identifiant = champ["id"]
            type_champ = champ["type"]
            ttk.Label(parent, text=champ["label"]).grid(
                row=ligne, column=0, sticky="nw", padx=(0, 12), pady=6
            )
            defaut = champ.get("defaut", "")
            if defaut == "~":
                defaut = str(Path.home())

            if type_champ == "choix":
                variable = tk.StringVar(value=str(defaut))
                widget = ttk.Combobox(
                    parent,
                    textvariable=variable,
                    values=champ["options"],
                    state="readonly",
                )
                widget.grid(row=ligne, column=1, sticky="ew", pady=6)
                self.variables[identifiant] = variable
            elif type_champ == "case":
                variable = tk.BooleanVar(value=bool(defaut))
                widget = ttk.Checkbutton(parent, variable=variable)
                widget.grid(row=ligne, column=1, sticky="w", pady=6)
                self.variables[identifiant] = variable
            elif type_champ == "zone":
                zone = tk.Text(parent, height=5, wrap="word", font=("TkDefaultFont", 11))
                zone.insert("1.0", str(defaut))
                zone.grid(row=ligne, column=1, sticky="ew", pady=6)
                self.zones[identifiant] = zone
            else:
                variable = tk.StringVar(value=str(defaut))
                widget = ttk.Entry(parent, textvariable=variable)
                widget.grid(row=ligne, column=1, sticky="ew", pady=6)
                self.variables[identifiant] = variable
                if type_champ in {"fichier", "dossier"}:
                    ttk.Button(
                        parent,
                        text="Parcourir…",
                        command=lambda v=variable, t=type_champ: self._parcourir(v, t),
                    ).grid(row=ligne, column=2, padx=(8, 0), pady=6)
        parent.columnconfigure(1, weight=1)

    def _parcourir(self, variable: tk.StringVar, type_champ: str) -> None:
        if type_champ == "fichier":
            chemin = filedialog.askopenfilename()
        else:
            chemin = filedialog.askdirectory()
        if chemin:
            variable.set(chemin)

    def _valeurs(self) -> dict:
        valeurs = {identifiant: variable.get() for identifiant, variable in self.variables.items()}
        for identifiant, zone in self.zones.items():
            valeurs[identifiant] = zone.get("1.0", "end").rstrip("\n")
        return valeurs

    def effacer(self) -> None:
        self.sortie.configure(state="normal")
        self.sortie.delete("1.0", "end")
        self.sortie.configure(state="disabled")

    def lancer(self) -> None:
        if str(self.bouton.cget("state")) == "disabled":
            return
        self.bouton.configure(state="disabled")
        self.statut.configure(text="Exécution…")
        self.effacer()
        valeurs = self._valeurs()
        threading.Thread(target=self._executer, args=(valeurs,), daemon=True).start()

    def _executer(self, valeurs: dict) -> None:
        try:
            code, texte = executer(self.projet, valeurs)
            texte = ANSI.sub("", texte).strip()
            if not texte:
                texte = "✓ Terminé (aucune sortie)."
            if code:
                texte = f"{texte}\n\n[Code de sortie : {code}]"
        except Exception as erreur:  # noqa: BLE001 — affiché à l'utilisateur
            texte = f"✖ {type(erreur).__name__} : {erreur}"
        self.racine.after(0, lambda: self._afficher(texte))

    def _afficher(self, texte: str) -> None:
        self.sortie.configure(state="normal")
        self.sortie.delete("1.0", "end")
        self.sortie.insert("1.0", texte)
        self.sortie.configure(state="disabled")
        self.bouton.configure(state="normal")
        self.statut.configure(text="Prêt")

    def demarrer(self) -> int:
        self.racine.mainloop()
        return 0


def lancer(projet: str) -> int:
    return ApplicationGraphique(projet).demarrer()
