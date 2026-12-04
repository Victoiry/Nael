# 🎮 Mes projets

Des petits projets simples et utiles par **Victoiry** — un dossier par projet.

## 📁 Organisation du dépôt

| Dossier | Projet |
|---|---|
| `minitodo/` | 📝 **Mini To-Do** — liste de tâches dans le terminal |
| `garcon-runner/` | 🏃 **Petit Garçon Runner** — jeu arcade (pygame) |

## ⬇️ Téléchargements (prêts à l'emploi, sans installer Python)

→ **[GitHub Releases](https://github.com/Victoiry/Nael/releases)**

| Plateforme | Fichier |
|---|---|
| 🪟 Windows | `todolist.exe` (dans `todolist-windows.zip`) |
| 🍎 macOS (Intel **et** Apple Silicon) | `MiniToDo.app` (dans `MiniToDo-mac.zip`) |

> 🍎 **Première ouverture sur Mac** : l'app n'est pas signée par Apple.
> Si macOS la bloque : clic droit sur `MiniToDo.app` → **Ouvrir** → **Ouvrir**,
> ou *Réglages Système → Confidentialité & Sécurité → « Ouvrir quand même »*.

---

## 📝 Mini To-Do (`minitodo/`)

Un mini logiciel de liste de tâches dans le terminal, écrit en Python 3 (aucune dépendance).

### Utilisation

```bash
python todo.py "Acheter du pain"   # ➜ ajouter une tâche directement
python todo.py liste               # ➜ voir la liste
python todo.py finir 1             # ➜ cocher la tâche n°1
python todo.py supprimer 2         # ➜ supprimer la tâche n°2
python todo.py tout-fini           # ➜ tout cocher d'un coup
python todo.py                     # ➜ mode interactif (menu)
python todo.py aide                # ➜ l'aide
```

Sur Windows, double-clique sur `todolist.exe` : une fenêtre de terminal s'ouvre,
tape le texte d'une tâche puis Entrée pour l'ajouter (`quit` pour fermer).

### Sauvegarde

- Version script : `todo.json` à côté de `todo.py` (ignoré par Git).
- Version exe : `%APPDATA%\MiniToDo\todo.json`.
- Version app Mac : `~/Library/Application Support/MiniToDo/todo.json`.

---

## 🏃 Petit Garçon Runner (`garcon-runner/`)

Un jeu arcade simple et amusant où vous jouez un petit garçon qui court et saute !

### 🎮 Comment jouer

- **ESPACE** = Sauter
- **R** = Recommencer après Game Over
- Évitez les arbres 🌳
- Collectez les pièces 🪙, les billets 💵 et les donuts 🍩

### 📊 Scoring

- **Score** : points au fil du temps
- **Donut** : +10 points
- **Pièce** : +15 argent
- **Billet** : +50 argent

### 🔧 Installation & Lancement

1. Téléchargez le fichier `garcon runner.exe` (dans ce dossier)
2. Double-cliquez pour lancer le jeu
3. Amusez-vous ! 🎮

Le code source du jeu est dans `garcon runner source.py` (nécessite [pygame](https://www.pygame.org/)).

---

## 📝 Auteur

Victoiry

---

Amusez-vous bien ! 🚀
