# 🎮 Mes petits programmes

Deux petits projets simples et utiles par **Victoiry** !

---

## 📝 Mini To-Do — la liste de tâches

Un mini logiciel de liste de tâches dans le terminal, écrit en Python 3 (aucune dépendance à installer).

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

### Sauvegarde

Les tâches sont sauvegardées automatiquement dans `todo.json`, créé à côté du script
(ce fichier est ignoré par Git pour garder tes données personnelles hors du dépôt).

---

## 🏃 Petit Garçon Runner — le jeu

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

1. Téléchargez le fichier `garcon runner.exe`
2. Double-cliquez pour lancer le jeu
3. Amusez-vous ! 🎮

Le code source du jeu est dans `garcon runner source.py` (nécessite [pygame](https://www.pygame.org/)).

---

## 📝 Auteur

Victoiry

---

Amusez-vous bien ! 🚀
