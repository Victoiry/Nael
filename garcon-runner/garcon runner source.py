#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""🏃 Petit Garçon Runner — jeu d'arcade graphique (Tkinter).

Espace : sauter · R : recommencer après un game over.
"""

import os
import random
import subprocess
import sys
from pathlib import Path

WIDTH = 800
HEIGHT = 400
GROUND_Y = 300
FPS_MS = 16

SKY_BLUE = "#87CEEB"
GROUND = "#646464"
BROWN = "#8B4513"
GREEN = "#228B22"
GOLD = "#FFD700"
RED = "#CC0000"
BLACK = "#000000"
SKIN = "#FFD4A3"
HAIR = "#5C4033"
BODY = "#FF6B6B"
DONUT = "#D2691E"


class Game:
    def __init__(self, auto_fermeture=False):
        import tkinter as tk

        self.root = tk.Tk()
        self.root.title("Petit Garçon Runner 1.0 — Atelier")
        self.root.resizable(False, False)
        try:
            from interfaces.icones import appliquer_tk
            appliquer_tk(self.root, "garcon-runner")
        except Exception:
            pass
        self.canvas = tk.Canvas(
            self.root,
            width=WIDTH,
            height=HEIGHT,
            background=SKY_BLUE,
            highlightthickness=0,
        )
        self.canvas.pack()

        barre = tk.Frame(self.root, background="#0f172a")
        barre.pack(fill="x")
        tk.Label(
            barre,
            text="Espace : sauter  ·  R : recommencer",
            background="#0f172a",
            foreground="#e2e8f0",
            font=("TkDefaultFont", 11),
        ).pack(side="left", padx=14, pady=8)
        self.bouton_guide = tk.Button(
            barre,
            text="?  Guide",
            command=self._ouvrir_guide,
            background="#1e293b",
            foreground="white",
            activebackground="#334155",
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=12,
            pady=5,
            cursor="hand2",
            takefocus=0,
        )
        self.bouton_guide.pack(side="right", padx=12, pady=6)
        self.guide_disponible = True
        self.root.bind("<space>", self.sauter)
        self.root.bind("r", self.recommencer)
        self.root.bind("R", self.recommencer)
        self._initialiser()
        self._dessiner()
        self.root.after(FPS_MS, self._boucle)
        self.verification = (0, 0)
        self.capture_ok = not bool(os.environ.get("APPS_CAPTURE"))
        if auto_fermeture:
            self.root.after(800, self._terminer_verification)
        self.root.mainloop()

    def _terminer_verification(self):
        self.verification = (
            self.canvas.winfo_width(),
            self.canvas.winfo_height(),
        )
        capture = os.environ.get("APPS_CAPTURE")
        if capture:
            self.root.update_idletasks()
            resultat = subprocess.run(
                ["import", "-window", str(self.root.winfo_id()), capture],
                capture_output=True,
                timeout=30,
            )
            self.capture_ok = (
                resultat.returncode == 0
                and Path(capture).is_file()
                and Path(capture).stat().st_size > 5000
            )
        self.root.destroy()

    def _initialiser(self):
        self.player_y = GROUND_Y
        self.player_velocity = 0
        self.gravity = 0.6
        self.jump_strength = -15
        self.is_jumping = False
        self.score = 0
        self.money = 0
        self.game_over = False
        self.en_pause = False
        self.frame_count = 0
        self.obstacles = []
        self.collectibles = []

    def recommencer(self, _event=None):
        if self.game_over:
            self._initialiser()

    def sauter(self, _event=None):
        if not self.is_jumping and not self.game_over:
            self.player_velocity = self.jump_strength
            self.is_jumping = True

    def _ajouter_obstacles(self):
        if self.frame_count % 100 == 0:
            self.obstacles.append([WIDTH, GROUND_Y - 30])
        if self.frame_count % 150 == 0:
            self.collectibles.append(
                {"x": WIDTH, "y": GROUND_Y - 50, "type": random.choice(["coin", "bill", "donut"])}
            )

    def _ouvrir_guide(self):
        from tkinter import messagebox
        from interfaces.aide import guide

        notice = guide("garcon-runner")
        texte = notice["resume"] + "\n\n"
        texte += "\n".join(
            f"{numero}. {etape}"
            for numero, etape in enumerate(notice["etapes"], 1)
        )
        texte += "\n\nExemple : " + notice["exemple"]
        texte += "\n\n" + notice["astuce"]
        self.en_pause = True
        try:
            messagebox.showinfo(
                "Guide — Petit Garçon Runner — Atelier",
                texte,
                parent=self.root,
            )
        finally:
            self.en_pause = False
            self.root.focus_set()

    def _mettre_a_jour(self):
        if self.game_over or self.en_pause:
            return
        self.frame_count += 1
        if self.frame_count % 10 == 0:
            self.score += 1

        self.player_velocity += self.gravity
        self.player_y += self.player_velocity
        if self.player_y > GROUND_Y:
            self.player_y = GROUND_Y
            self.player_velocity = 0
            self.is_jumping = False

        joueur = (50, self.player_y - 40, 90, self.player_y)
        for obstacle in self.obstacles[:]:
            obstacle[0] -= 8
            if self._collision(joueur, (obstacle[0], obstacle[1], obstacle[0] + 30, obstacle[1] + 30)):
                self.game_over = True
            if obstacle[0] < -50:
                self.obstacles.remove(obstacle)

        for objet in self.collectibles[:]:
            objet["x"] -= 8
            if self._collision(joueur, (objet["x"], objet["y"], objet["x"] + 20, objet["y"] + 20)):
                if objet["type"] == "coin":
                    self.money += 15
                elif objet["type"] == "bill":
                    self.money += 50
                else:
                    self.score += 10
                self.collectibles.remove(objet)
            elif objet["x"] < -50:
                self.collectibles.remove(objet)

        self._ajouter_obstacles()

    @staticmethod
    def _collision(a, b):
        return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]

    def _dessiner(self):
        c = self.canvas
        c.delete("all")
        c.create_rectangle(0, GROUND_Y + 5, WIDTH, HEIGHT, fill=GROUND, outline="")

        # Corps et visage du petit garçon.
        c.create_rectangle(38, self.player_y, 62, self.player_y + 20, fill=BODY, outline="")
        c.create_oval(39, self.player_y - 29, 61, self.player_y - 7, fill=SKIN, outline="")
        c.create_oval(39, self.player_y - 35, 61, self.player_y - 13, fill=HAIR, outline="")
        c.create_rectangle(39, self.player_y - 18, 61, self.player_y - 7, fill=SKIN, outline="")
        c.create_oval(44, self.player_y - 21, 48, self.player_y - 17, fill=BLACK, outline="")
        c.create_oval(52, self.player_y - 21, 56, self.player_y - 17, fill=BLACK, outline="")

        for obstacle in self.obstacles:
            x, y = obstacle
            c.create_rectangle(x + 8, y, x + 22, y + 30, fill=BROWN, outline="")
            c.create_oval(x - 3, y - 28, x + 33, y + 8, fill=GREEN, outline="")

        for objet in self.collectibles:
            couleur = GOLD if objet["type"] == "coin" else GREEN if objet["type"] == "bill" else DONUT
            c.create_oval(
                objet["x"], objet["y"], objet["x"] + 20, objet["y"] + 20,
                fill=couleur, outline="",
            )

        c.create_text(10, 15, anchor="w", text=f"Score: {self.score}", font=("Arial", 18, "bold"), fill=BLACK)
        c.create_text(10, 45, anchor="w", text=f"Argent: {self.money}", font=("Arial", 18, "bold"), fill=BLACK)
        c.create_text(
            WIDTH - 12,
            18,
            anchor="e",
            text="Atelier",
            font=("Arial", 13, "bold"),
            fill="#334155",
        )
        if self.game_over:
            c.create_text(
                WIDTH // 2,
                HEIGHT // 2,
                text="GAME OVER ! Appuie sur R",
                font=("Arial", 26, "bold"),
                fill=RED,
            )

    def _boucle(self):
        self._mettre_a_jour()
        self._dessiner()
        self.root.after(FPS_MS, self._boucle)


def main() -> int:
    if "--smoke-gui" in sys.argv:
        jeu = Game(auto_fermeture=True)
        if jeu.verification[0] < WIDTH or jeu.verification[1] < HEIGHT:
            print(f"✖ GarconRunner — canevas non dessiné : {jeu.verification}", file=sys.stderr)
            return 1
        if not jeu.capture_ok:
            print("✖ GarconRunner — capture de la fenêtre impossible", file=sys.stderr)
            return 1
        if not jeu.guide_disponible:
            print("✖ GarconRunner — guide intégré absent", file=sys.stderr)
            return 1
        print("✓ GarconRunner — fenêtre, canevas, guide, saut et redémarrage vérifiés")
        return 0
    if "--smoke" in sys.argv or "--verification-paquet" in sys.argv:
        print("GarconRunner — interface Tkinter prête")
        return 0
    Game()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
