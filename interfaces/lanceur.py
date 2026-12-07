"""Interfaces graphiques soignées des applications de l’Atelier."""

from __future__ import annotations

import queue
import re
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from interfaces.aide import guide
from interfaces.icones import appliquer_tk, image_tk
from interfaces.marque import NOM, SLOGAN, etiquette_version, nom_affiche, titre
from interfaces.noyau import executer, programme
from interfaces.specs import DESCRIPTIONS, SPECS, construire
from interfaces.theme import ACCENTS, BORDURE, CARTE, FOND, SECONDAIRE, TEXTE

ANSI = re.compile(r"\x1b\[[0-9;]*m")


class ApplicationGraphique:
    """Fenêtre Tkinter commune, déclinée avec l’identité de chaque outil."""

    def __init__(self, projet: str):
        self.projet = projet
        self.meta = programme(projet)
        self.nom_affiche = nom_affiche(projet, self.meta["nom"])
        self.spec = SPECS[projet]
        self.notice = guide(projet)
        self.accent = ACCENTS.get(projet, "#4f46e5")
        self.variables: dict[str, tk.Variable] = {}
        self.zones: dict[str, tk.Text] = {}
        self.est_calculette = projet == "calculette"
        self.fenetre_guide: tk.Toplevel | None = None
        self.messages: queue.Queue = queue.Queue()

        self.racine = tk.Tk()
        self.racine.title(titre(self.nom_affiche, self.meta["version_courte"]))
        self.racine.configure(background=FOND)
        appliquer_tk(self.racine, projet)

        if self.est_calculette:
            self.racine.geometry("540x860")
            self.racine.minsize(480, 780)
        else:
            self.racine.geometry("920x740")
            self.racine.minsize(780, 620)

        self._configurer_styles()
        self._entete()
        if self.est_calculette:
            self._interface_calculette()
        else:
            self._interface_generique()
        self.racine.protocol("WM_DELETE_WINDOW", self.racine.destroy)
        self.racine.after(50, self._lire_messages)

    # ------------------------------------------------------------------
    # Structure et identité visuelle
    # ------------------------------------------------------------------
    def _configurer_styles(self) -> None:
        style = ttk.Style(self.racine)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TCombobox", padding=7)
        style.configure("TCheckbutton", background=CARTE, foreground=TEXTE)
        style.configure("TScrollbar", background=BORDURE, troughcolor=FOND)
        try:
            self.racine.tk.call("tk", "scaling", 1.15)
        except tk.TclError:
            pass

    def _entete(self) -> None:
        entete = tk.Frame(self.racine, background=self.accent, height=120)
        entete.pack(fill="x")
        entete.pack_propagate(False)

        tk.Label(
            entete,
            text=etiquette_version(self.meta["version_courte"]),
            background=self.accent,
            foreground="#e0e7ff",
            font=("TkDefaultFont", 9, "bold"),
        ).place(relx=1.0, x=-22, y=13, anchor="ne")

        image = image_tk(self.projet, 72)
        if image is not None:
            self._image_entete = image
            tk.Label(entete, image=image, background=self.accent, bd=0).pack(
                side="left", padx=(24, 15), pady=22
            )

        textes = tk.Frame(entete, background=self.accent)
        textes.pack(side="left", fill="both", expand=True, pady=23)
        tk.Label(
            textes,
            text=self.nom_affiche,
            background=self.accent,
            foreground="white",
            font=("TkDefaultFont", 23, "bold"),
        ).pack(anchor="w")
        sous_titre = tk.Label(
            textes,
            text=DESCRIPTIONS.get(self.projet, SLOGAN),
            background=self.accent,
            foreground="#e2e8f0",
            font=("TkDefaultFont", 11),
            justify="left",
            anchor="w",
        )
        sous_titre.pack(anchor="w", fill="x", pady=(4, 0), padx=(0, 18))
        entete.bind(
            "<Configure>",
            lambda event: sous_titre.configure(
                wraplength=max(240, event.width - 190)
            ),
        )

    def _carte(self, parent, titre_carte: str, avec_guide: bool = False) -> tk.Frame:
        cadre = tk.Frame(
            parent,
            background=CARTE,
            highlightbackground=BORDURE,
            highlightthickness=1,
            bd=0,
        )
        cadre.pack(fill="x", pady=(0, 14))
        ligne = tk.Frame(cadre, background=CARTE)
        ligne.pack(fill="x", padx=18, pady=(14, 8))
        tk.Label(
            ligne,
            text=titre_carte,
            background=CARTE,
            foreground=TEXTE,
            font=("TkDefaultFont", 12, "bold"),
        ).pack(side="left")
        if avec_guide:
            self._bouton_petit(ligne, "?  Guide", self._ouvrir_guide).pack(side="right")
        return cadre

    # ------------------------------------------------------------------
    # Formulaire générique
    # ------------------------------------------------------------------
    def _interface_generique(self) -> None:
        conteneur = tk.Frame(self.racine, background=FOND)
        conteneur.pack(fill="both", expand=True, padx=22, pady=18)

        formulaire = self._carte(conteneur, "1  ·  Paramètres", avec_guide=True)
        self._construire_formulaire(formulaire)

        actions = tk.Frame(conteneur, background=FOND)
        actions.pack(fill="x", pady=(0, 14))
        self.bouton = self._bouton(actions, "Exécuter", self.lancer, principal=True)
        self.bouton.pack(side="left")
        self._bouton(actions, "Effacer", self.effacer).pack(side="left", padx=9)
        self._bouton(actions, "Comment ça marche ?", self._ouvrir_guide).pack(side="left")
        self.statut = tk.Label(
            actions,
            text="●  Prêt",
            background=FOND,
            foreground="#15803d",
            font=("TkDefaultFont", 10, "bold"),
        )
        self.statut.pack(side="right")

        cadre_sortie = tk.Frame(
            conteneur,
            background=CARTE,
            highlightbackground=BORDURE,
            highlightthickness=1,
            bd=0,
        )
        cadre_sortie.pack(fill="both", expand=True)
        ligne = tk.Frame(cadre_sortie, background=CARTE)
        ligne.pack(fill="x", padx=16, pady=(12, 4))
        tk.Label(
            ligne,
            text="2  ·  Résultat",
            background=CARTE,
            foreground=TEXTE,
            font=("TkDefaultFont", 12, "bold"),
        ).pack(side="left")
        tk.Label(
            ligne,
            text="lecture seule",
            background=CARTE,
            foreground=SECONDAIRE,
            font=("TkDefaultFont", 9),
        ).pack(side="right")

        self.sortie = tk.Text(
            cadre_sortie,
            wrap="word",
            font=("TkFixedFont", 11),
            background="#f8fafc",
            foreground=TEXTE,
            insertbackground=TEXTE,
            relief="flat",
            padx=14,
            pady=12,
            bd=0,
            spacing1=2,
            spacing3=2,
        )
        defilement = ttk.Scrollbar(cadre_sortie, orient="vertical", command=self.sortie.yview)
        self.sortie.configure(yscrollcommand=defilement.set)
        self.sortie.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=(4, 12))
        defilement.pack(side="right", fill="y", padx=(0, 8), pady=(4, 12))
        self.sortie.tag_configure("erreur", foreground="#b91c1c")
        self.sortie.tag_configure("succes", foreground="#166534")
        self._ecrire_sortie(
            f"{self.notice['resume']}\n\n"
            "Renseigne les paramètres, puis clique sur « Exécuter ».\n"
            "Le bouton « Comment ça marche ? » explique chaque étape."
        )

    def _construire_formulaire(self, parent: tk.Frame) -> None:
        grille = tk.Frame(parent, background=CARTE)
        grille.pack(fill="x", padx=18, pady=(0, 16))
        for ligne, champ in enumerate(self.spec["champs"]):
            identifiant = champ["id"]
            type_champ = champ["type"]
            tk.Label(
                grille,
                text=champ["label"],
                background=CARTE,
                foreground=TEXTE,
                font=("TkDefaultFont", 10, "bold"),
                anchor="w",
                justify="left",
            ).grid(row=ligne, column=0, sticky="nw", padx=(0, 16), pady=8)
            defaut = champ.get("defaut", "")
            if defaut == "~":
                defaut = str(Path.home())

            if type_champ == "choix":
                variable = tk.StringVar(value=str(defaut))
                widget = ttk.Combobox(
                    grille,
                    textvariable=variable,
                    values=champ["options"],
                    state="readonly",
                    font=("TkDefaultFont", 10),
                )
                widget.grid(row=ligne, column=1, sticky="ew", pady=8)
                widget.bind("<Return>", lambda _event: self.lancer())
                self.variables[identifiant] = variable
            elif type_champ == "case":
                variable = tk.BooleanVar(value=bool(defaut))
                widget = tk.Checkbutton(
                    grille,
                    variable=variable,
                    text="Activé",
                    background=CARTE,
                    activebackground=CARTE,
                    foreground=SECONDAIRE,
                    selectcolor="#f8fafc",
                    activeforeground=TEXTE,
                    bd=0,
                    highlightthickness=0,
                    font=("TkDefaultFont", 10),
                    cursor="hand2",
                )
                widget.grid(row=ligne, column=1, sticky="w", pady=8)
                self.variables[identifiant] = variable
            elif type_champ == "zone":
                zone = tk.Text(
                    grille,
                    height=5,
                    wrap="word",
                    font=("TkDefaultFont", 10),
                    background="#f8fafc",
                    foreground=TEXTE,
                    insertbackground=TEXTE,
                    relief="solid",
                    bd=1,
                    highlightbackground=BORDURE,
                    highlightcolor=self.accent,
                    highlightthickness=1,
                    padx=10,
                    pady=9,
                )
                zone.insert("1.0", str(defaut))
                zone.grid(row=ligne, column=1, sticky="ew", pady=8)
                self.zones[identifiant] = zone
            else:
                variable = tk.StringVar(value=str(defaut))
                widget = tk.Entry(
                    grille,
                    textvariable=variable,
                    font=("TkDefaultFont", 10),
                    background="#f8fafc",
                    foreground=TEXTE,
                    insertbackground=TEXTE,
                    relief="solid",
                    bd=1,
                    highlightbackground=BORDURE,
                    highlightcolor=self.accent,
                    highlightthickness=1,
                )
                widget.grid(row=ligne, column=1, sticky="ew", pady=8, ipady=7)
                widget.bind("<Return>", lambda _event: self.lancer())
                self.variables[identifiant] = variable
                if type_champ in {"fichier", "dossier"}:
                    self._bouton_petit(
                        grille,
                        "Parcourir…",
                        lambda v=variable, t=type_champ: self._parcourir(v, t),
                    ).grid(row=ligne, column=2, padx=(9, 0), pady=8)
        grille.columnconfigure(1, weight=1)
        self.racine.bind("<Control-Return>", lambda _event: self.lancer())

    def _bouton(self, parent, texte: str, commande, principal: bool = False) -> tk.Button:
        return tk.Button(
            parent,
            text=texte,
            command=commande,
            background=self.accent if principal else "#e2e8f0",
            foreground="white" if principal else TEXTE,
            activebackground=self.accent if principal else "#cbd5e1",
            activeforeground="white" if principal else TEXTE,
            disabledforeground="#94a3b8",
            font=("TkDefaultFont", 11, "bold" if principal else "normal"),
            relief="flat",
            bd=0,
            padx=22,
            pady=10,
            cursor="hand2",
            takefocus=0,
        )

    def _bouton_petit(self, parent, texte: str, commande) -> tk.Button:
        return tk.Button(
            parent,
            text=texte,
            command=commande,
            background="#eef2ff",
            foreground=self.accent,
            activebackground="#e0e7ff",
            activeforeground=self.accent,
            relief="flat",
            bd=0,
            padx=11,
            pady=6,
            cursor="hand2",
            takefocus=0,
            font=("TkDefaultFont", 9, "bold"),
        )

    def _parcourir(self, variable: tk.StringVar, type_champ: str) -> None:
        chemin = (
            filedialog.askopenfilename()
            if type_champ == "fichier"
            else filedialog.askdirectory()
        )
        if chemin:
            variable.set(chemin)

    def _valeurs(self) -> dict:
        valeurs = {
            identifiant: variable.get()
            for identifiant, variable in self.variables.items()
        }
        for identifiant, zone in self.zones.items():
            valeurs[identifiant] = zone.get("1.0", "end").rstrip("\n")
        return valeurs

    def _ecrire_sortie(self, texte: str, code: int = 0) -> None:
        self.sortie.configure(state="normal")
        self.sortie.delete("1.0", "end")
        self.sortie.insert("1.0", texte)
        if code:
            self.sortie.tag_add("erreur", "1.0", "end")
        self.sortie.configure(state="disabled")

    def effacer(self) -> None:
        self._ecrire_sortie("Résultat effacé. Tu peux relancer l’application.")
        self.statut.configure(text="●  Prêt", foreground="#15803d")

    def lancer(self) -> None:
        if str(self.bouton.cget("state")) == "disabled":
            return
        self.bouton.configure(state="disabled")
        self.statut.configure(text="●  Exécution…", foreground="#b45309")
        self._ecrire_sortie("Traitement en cours…")
        valeurs = self._valeurs()
        threading.Thread(
            target=self._executer,
            args=(valeurs,),
            daemon=True,
        ).start()

    def _executer(self, valeurs: dict) -> None:
        try:
            code, texte = executer(self.projet, valeurs)
            texte = ANSI.sub("", texte).strip()
            if not texte:
                texte = "✓ Terminé (aucune sortie)."
            if code:
                texte = f"{texte}\n\n[Code de sortie : {code}]"
        except Exception as erreur:  # noqa: BLE001 — affiché dans l’interface
            code = 1
            texte = f"✖ {type(erreur).__name__} : {erreur}"
        self.messages.put(("execution", (code, texte)))

    def _afficher(self, code: int, texte: str) -> None:
        self._ecrire_sortie(texte, code)
        self.bouton.configure(state="normal")
        self.statut.configure(
            text="●  Terminé" if not code else "●  À vérifier",
            foreground="#15803d" if not code else "#b91c1c",
        )

    # ------------------------------------------------------------------
    # Guide intégré
    # ------------------------------------------------------------------
    def _ouvrir_guide(self) -> None:
        if self.fenetre_guide is not None and self.fenetre_guide.winfo_exists():
            self.fenetre_guide.deiconify()
            self.fenetre_guide.lift()
            self.fenetre_guide.focus_force()
            return

        fenetre = tk.Toplevel(self.racine)
        fenetre.title(f"Guide — {self.nom_affiche} — {NOM}")
        fenetre.configure(background=FOND)
        fenetre.geometry("620x650")
        fenetre.minsize(480, 480)
        fenetre.transient(self.racine)
        appliquer_tk(fenetre, self.projet)
        self.fenetre_guide = fenetre

        entete = tk.Frame(fenetre, background=self.accent)
        entete.pack(fill="x")
        image = image_tk(self.projet, 56)
        if image is not None:
            fenetre._image_guide = image
            tk.Label(entete, image=image, background=self.accent).pack(
                side="left", padx=20, pady=18
            )
        textes = tk.Frame(entete, background=self.accent)
        textes.pack(side="left", fill="both", expand=True, pady=20)
        tk.Label(
            textes,
            text=f"Comment utiliser {self.nom_affiche} ?",
            background=self.accent,
            foreground="white",
            font=("TkDefaultFont", 17, "bold"),
        ).pack(anchor="w")
        tk.Label(
            textes,
            text=etiquette_version(self.meta["version_courte"]),
            background=self.accent,
            foreground="#e0e7ff",
            font=("TkDefaultFont", 9, "bold"),
        ).pack(anchor="w", pady=(4, 0))

        corps = tk.Frame(fenetre, background=FOND)
        corps.pack(fill="both", expand=True, padx=22, pady=20)
        tk.Label(
            corps,
            text=self.notice["resume"],
            background=FOND,
            foreground=TEXTE,
            font=("TkDefaultFont", 11),
            wraplength=550,
            justify="left",
        ).pack(anchor="w", pady=(0, 16))

        tk.Label(
            corps,
            text="Dans cette fenêtre",
            background=FOND,
            foreground=TEXTE,
            font=("TkDefaultFont", 12, "bold"),
        ).pack(anchor="w")
        for numero, etape in enumerate(self.notice["etapes"], 1):
            ligne = tk.Frame(corps, background=FOND)
            ligne.pack(fill="x", anchor="w", pady=5)
            tk.Label(
                ligne,
                text=str(numero),
                background=self.accent,
                foreground="white",
                font=("TkDefaultFont", 10, "bold"),
                width=2,
                padx=5,
                pady=3,
            ).pack(side="left", anchor="n")
            tk.Label(
                ligne,
                text=etape,
                background=FOND,
                foreground=TEXTE,
                font=("TkDefaultFont", 10),
                wraplength=490,
                justify="left",
            ).pack(side="left", anchor="nw", padx=(10, 0))

        if self.notice.get("exemple"):
            tk.Label(
                corps,
                text="Exemple",
                background=FOND,
                foreground=TEXTE,
                font=("TkDefaultFont", 12, "bold"),
            ).pack(anchor="w", pady=(14, 5))
            tk.Label(
                corps,
                text=self.notice["exemple"],
                background="#eef2ff",
                foreground=self.accent,
                font=("TkFixedFont", 11, "bold"),
                wraplength=540,
                justify="left",
                padx=12,
                pady=10,
            ).pack(fill="x", anchor="w")
        if self.notice.get("astuce"):
            tk.Label(
                corps,
                text="💡 " + self.notice["astuce"],
                background=FOND,
                foreground=SECONDAIRE,
                font=("TkDefaultFont", 10),
                wraplength=550,
                justify="left",
            ).pack(anchor="w", pady=(16, 12))
        self._bouton(corps, "J’ai compris", fenetre.destroy, principal=True).pack(anchor="e")

    # ------------------------------------------------------------------
    # Calculette : clavier graphique toujours visible
    # ------------------------------------------------------------------
    def _interface_calculette(self) -> None:
        conteneur = tk.Frame(self.racine, background=FOND)
        conteneur.pack(fill="both", expand=True, padx=20, pady=16)

        afficheur = tk.Frame(
            conteneur,
            background=CARTE,
            highlightbackground=BORDURE,
            highlightthickness=1,
        )
        afficheur.pack(fill="x", pady=(0, 12))
        ligne = tk.Frame(afficheur, background=CARTE)
        ligne.pack(fill="x", padx=18, pady=(13, 0))
        tk.Label(
            ligne,
            text="EXPRESSION",
            background=CARTE,
            foreground=SECONDAIRE,
            font=("TkDefaultFont", 9, "bold"),
        ).pack(side="left")
        self._bouton_petit(ligne, "?  Guide", self._ouvrir_guide).pack(side="right")

        self.expression_var = tk.StringVar(value="2 + 3 * (4 - 1)")
        self.expression = tk.Entry(
            afficheur,
            textvariable=self.expression_var,
            font=("TkDefaultFont", 24, "bold"),
            background=CARTE,
            foreground=TEXTE,
            insertbackground=TEXTE,
            relief="flat",
            justify="right",
            bd=0,
        )
        self.expression.pack(fill="x", padx=18, pady=(4, 0), ipady=5)
        self.resultat_var = tk.StringVar(value="11")
        tk.Label(
            afficheur,
            textvariable=self.resultat_var,
            background=CARTE,
            foreground=self.accent,
            font=("TkDefaultFont", 29, "bold"),
            anchor="e",
            justify="right",
            wraplength=470,
        ).pack(fill="x", padx=20, pady=(0, 15))

        clavier = tk.Frame(conteneur, background=FOND)
        clavier.pack(fill="both", expand=True)
        touches = [
            [("C", "clear"), ("(", "("), (")", ")"), ("⌫", "back")],
            [("7", "7"), ("8", "8"), ("9", "9"), ("÷", "/")],
            [("4", "4"), ("5", "5"), ("6", "6"), ("×", "*")],
            [("1", "1"), ("2", "2"), ("3", "3"), ("−", "-")],
            [("0", "0"), (".", "."), ("%", "%"), ("+", "+")],
            [("x²", "**2"), ("√", "sqrt("), ("π", "pi"), ("^", "**")],
            [("sin(", "sin("), ("cos(", "cos("), ("ln(", "ln("), ("=", "=")],
            [("e", "e"), ("tan(", "tan("), ("log(", "log("), ("τ", "tau")],
        ]
        self.touches: dict[str, tk.Button] = {}
        self.touches_texte: list[str] = []
        for ligne, rangee in enumerate(touches):
            clavier.rowconfigure(ligne, weight=1)
            for colonne, (texte, valeur) in enumerate(rangee):
                clavier.columnconfigure(colonne, weight=1)
                est_egal = valeur == "="
                est_action = valeur in {"clear", "back"}
                est_operateur = valeur in {"/", "*", "-", "+", "**", "%"}
                bouton = tk.Button(
                    clavier,
                    text=texte,
                    command=lambda v=valeur: self._touche(v),
                    background=(
                        self.accent
                        if est_egal
                        else "#fee2e2"
                        if est_action
                        else "#e0e7ff"
                        if est_operateur
                        else CARTE
                    ),
                    foreground=(
                        "white"
                        if est_egal
                        else "#b91c1c"
                        if est_action
                        else self.accent
                        if est_operateur
                        else TEXTE
                    ),
                    activebackground=self.accent if est_egal else "#dbeafe",
                    activeforeground="white" if est_egal else TEXTE,
                    font=("TkDefaultFont", 15, "bold" if est_egal or est_action else "normal"),
                    relief="flat",
                    bd=0,
                    highlightbackground=BORDURE,
                    highlightthickness=1,
                    cursor="hand2",
                    takefocus=0,
                )
                bouton.grid(
                    row=ligne,
                    column=colonne,
                    sticky="nsew",
                    padx=4,
                    pady=3,
                    ipady=7,
                )
                self.touches[texte] = bouton
                self.touches_texte.append(texte)

        historique = tk.Frame(
            conteneur,
            background=CARTE,
            highlightbackground=BORDURE,
            highlightthickness=1,
        )
        historique.pack(fill="x", pady=(10, 0))
        tk.Label(
            historique,
            text="HISTORIQUE",
            background=CARTE,
            foreground=SECONDAIRE,
            font=("TkDefaultFont", 9, "bold"),
        ).pack(anchor="w", padx=12, pady=(9, 0))
        self.historique = tk.Text(
            historique,
            height=4,
            wrap="word",
            font=("TkFixedFont", 10),
            background=CARTE,
            foreground=SECONDAIRE,
            relief="flat",
            padx=12,
            pady=8,
            bd=0,
        )
        self.historique.pack(fill="x")
        self.historique.insert("1.0", "Les derniers calculs apparaîtront ici.")
        self.historique.configure(state="disabled")

        self.expression.bind("<Return>", lambda _event: self._calculer())
        self.expression.bind("<KP_Enter>", lambda _event: self._calculer())
        self.expression.bind("<Escape>", lambda _event: self._touche("clear"))

    def _touche(self, valeur: str) -> None:
        if valeur == "clear":
            self.expression_var.set("")
            self.resultat_var.set("0")
        elif valeur == "back":
            self.expression_var.set(self.expression_var.get()[:-1])
        elif valeur == "=":
            self._calculer()
        else:
            self.expression_var.set(self.expression_var.get() + valeur)
            self.resultat_var.set("?")
        self.expression.focus_set()
        self.expression.icursor("end")

    def _calculer(self) -> None:
        expression = self.expression_var.get().strip()
        if not expression:
            self.resultat_var.set("0")
            return
        self.resultat_var.set("…")
        threading.Thread(
            target=self._calculer_fond,
            args=(expression,),
            daemon=True,
        ).start()

    def _calculer_fond(self, expression: str) -> None:
        try:
            code, texte = executer("calculette", {"expression": expression})
            texte = ANSI.sub("", texte).strip()
        except Exception as erreur:  # noqa: BLE001
            code, texte = 1, f"{type(erreur).__name__} : {erreur}"
        self.messages.put(("calcul", (expression, texte, code)))

    def _afficher_calcul(self, expression: str, texte: str, code: int) -> None:
        self.resultat_var.set("Erreur" if code else texte)
        ligne = f"{expression} = {texte}"
        self.historique.configure(state="normal")
        contenu = self.historique.get("1.0", "end").strip()
        if contenu == "Les derniers calculs apparaîtront ici.":
            contenu = ""
        self.historique.delete("1.0", "end")
        self.historique.insert("1.0", (ligne + "\n" + contenu).strip())
        self.historique.tag_add("erreur" if code else "succes", "1.0", "2.0")
        self.historique.tag_configure("erreur", foreground="#b91c1c")
        self.historique.tag_configure("succes", foreground=self.accent)
        self.historique.configure(state="disabled")
        self.expression.focus_set()
        self.expression.icursor("end")

    # ------------------------------------------------------------------
    # Boucle de messages (aucun appel Tk depuis les threads)
    # ------------------------------------------------------------------
    def _lire_messages(self) -> None:
        try:
            for _ in range(20):
                type_message, contenu = self.messages.get_nowait()
                if type_message == "execution":
                    self._afficher(*contenu)
                elif type_message == "calcul":
                    self._afficher_calcul(*contenu)
        except queue.Empty:
            pass
        try:
            if self.racine.winfo_exists():
                self.racine.after(50, self._lire_messages)
        except tk.TclError:
            pass

    def demarrer(self) -> int:
        self.expression.focus_set() if self.est_calculette else None
        self.racine.mainloop()
        return 0


def _attendre(application: ApplicationGraphique, condition, secondes: float = 5.0) -> None:
    """Pompe les événements Tk jusqu’à la condition, sans mainloop imbriquée."""
    limite = time.monotonic() + secondes
    while time.monotonic() < limite:
        application.racine.update()
        if condition():
            return
        time.sleep(0.015)
    raise AssertionError("délai dépassé pendant le test de l’interface")


def autoverifier(application: ApplicationGraphique) -> list[str]:
    """Contrôle réel de la fenêtre : widgets, aide, exécution et clavier."""
    import interfaces.lanceur as module

    resultats = []
    application.racine.update()
    if NOM not in application.racine.title():
        raise AssertionError("le nom Atelier est absent du titre")
    if not application.racine.winfo_exists():
        raise AssertionError("la fenêtre n’a pas été créée")
    resultats.append("fenêtre ouverte et identité Atelier présente")

    application._ouvrir_guide()
    application.racine.update()
    if application.fenetre_guide is None or not application.fenetre_guide.winfo_exists():
        raise AssertionError("le guide intégré ne s’ouvre pas")
    application.fenetre_guide.destroy()
    resultats.append("guide d’utilisation ouvert")

    if application.est_calculette:
        attendues = {"0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "+", "=", "C", "⌫"}
        manquantes = attendues - set(application.touches_texte)
        if manquantes:
            raise AssertionError(f"touches absentes : {sorted(manquantes)}")
        application._touche("clear")
        for valeur in ("1", "2", "+", "3"):
            application._touche(valeur)
        if application.expression_var.get() != "12+3":
            raise AssertionError("les touches n’écrivent pas dans l’expression")
        application._calculer()
        _attendre(application, lambda: application.resultat_var.get() == "15")
        if "12+3 = 15" not in application.historique.get("1.0", "end"):
            raise AssertionError("le calcul n’apparaît pas dans l’historique")
        resultats.append("clavier visible et calcul 12 + 3 = 15 vérifié")
    else:
        attendus = len(application.spec["champs"])
        obtenus = len(application.variables) + len(application.zones)
        if obtenus != attendus:
            raise AssertionError(f"formulaire incomplet : {obtenus}/{attendus} champs")
        construire(application.projet, application._valeurs())
        vrai_executer = module.executer
        module.executer = lambda _projet, _valeurs: (0, "✓ Aperçu de l’interface")
        try:
            application.lancer()
            _attendre(
                application,
                lambda: "Aperçu de l’interface" in application.sortie.get("1.0", "end"),
            )
        finally:
            module.executer = vrai_executer
        if str(application.bouton.cget("state")) == "disabled":
            raise AssertionError("le bouton Exécuter est resté bloqué")
        resultats.append("formulaire, bouton Exécuter et zone Résultat vérifiés")
    return resultats


def lancer(projet: str) -> int:
    return ApplicationGraphique(projet).demarrer()
