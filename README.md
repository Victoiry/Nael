# 🎮 Mes projets

Des petits projets simples et utiles par **Victoiry** — un dossier par projet.

## 📁 Organisation du dépôt

| Dossier | Projet |
|---|---|
| `minitodo/` | 📝 **Mini To-Do** — liste de tâches dans le terminal |
| `mots-de-passe/` | 🔐 **Générateur de mots de passe** sécurisés |
| `pomodoro/` | ⏱️ **Minuteur Pomodoro** (25 min / 5 min) |
| `tri-fichiers/` | 🗂️ **Tri-fichiers** — range un dossier par type de fichier |
| `convertisseur/` | 📐 **Convertisseur d'unités** |
| `hachage/` | 🔑 **Hachage** — empreintes de fichiers et textes |
| `calculette/` | 🧮 **Calculette** sécurisée |
| `garcon-runner/` | 🏃 **Petit Garçon Runner** — jeu arcade (pygame) |

💡 Tous les outils de la boîte à outils marchent avec **Python 3 seul** — aucune dépendance à installer.

## ⬇️ Téléchargements (Mini To-Do, prêts à l'emploi)

→ **[GitHub Releases](https://github.com/Victoiry/Nael/releases)**

| Plateforme | Fichier |
|---|---|
| 🪟 Windows | `todolist.exe` (dans `todolist-windows.zip`) |
| 🍎 macOS (Intel **et** Apple Silicon) | `MiniToDo.app` (dans `MiniToDo-mac.zip`) |

> 🍎 **Première ouverture sur Mac** : l'app n'est pas signée par Apple.
> Si macOS la bloque : clic droit sur `MiniToDo.app` → **Ouvrir** → **Ouvrir**,
> ou *Réglages Système → Confidentialité & Sécurité → « Ouvrir quand même »*.

---

## 🧰 La boîte à outils

### 🔐 Générateur de mots de passe (`mots-de-passe/`)

Des mots de passe solides générés avec le module `secrets` (cryptographiquement sûr),
avec estimation de la force (entropie) et copie dans le presse-papiers.

```bash
python motdepasse.py                     # 1 mot de passe de 16 caractères
python motdepasse.py -l 24 -n 5          # 5 mots de passe de 24 caractères
python motdepasse.py --sans-symboles     # lettres + chiffres seulement
python motdepasse.py --copier            # copie dans le presse-papiers
```

### ⏱️ Minuteur Pomodoro (`pomodoro/`)

La technique 25 min de concentration / 5 min de pause, avec compte à rebours,
barre de progression, bip en fin de phase et bilan de session.

```bash
python pomodoro.py                       # session classique : 4 cycles de 25/5
python pomodoro.py --travail 50 --pause 10
python pomodoro.py --cycles 2 --silencieux
```

### 🗂️ Tri-fichiers (`tri-fichiers/`)

Range un dossier en sous-dossiers par catégorie : Images, Documents, Vidéos,
Musiques, Archives, Code, Exécutables, Autres. **Simulation par défaut** — il faut
`--appliquer` pour déplacer. Fichiers cachés et dossiers sont ignorés, et les noms
en conflit reçoivent un numéro : `photo(1).jpg`.

```bash
python tri-fichiers.py ~/Téléchargements              # simulation (rien n'est bougé)
python tri-fichiers.py ~/Téléchargements --appliquer  # trie vraiment
```

### 📐 Convertisseur d'unités (`convertisseur/`)

Longueurs, masses, températures, temps, données et vitesses — en français, hors ligne.

```bash
python convertisseur.py 5 km en mi        # 5 km = 3.106855961 mi
python convertisseur.py 100 c en f        # 100 °C = 212 °F
python convertisseur.py 2,5 go en mo      # la virgule décimale fonctionne
python convertisseur.py --liste           # toutes les unités connues
python convertisseur.py                   # mode interactif (menus)
```

### 🔑 Hachage (`hachage/`)

Empreintes (checksums) MD5, SHA-1, SHA-256 et SHA-512 d'un fichier ou d'un texte,
avec mode vérification. Utile pour vérifier qu'un fichier n'a pas été altéré.

```bash
python hachage.py facture.pdf                 # les 4 empreintes du fichier
python hachage.py facture.pdf --algo sha256   # seulement SHA-256
python hachage.py --texte "bonjour"           # hacher du texte
python hachage.py photo.jpg --verifier <sha256>
```

### 🧮 Calculette (`calculette/`)

Évalue des expressions mathématiques **de façon sécurisée** (aucune instruction du
système ne peut être exécutée — testé !) : opérateurs, parenthèses, fonctions
(`sqrt`, `sin`, `cos`, `ln`, `log`, `round`, `min`, `max`…) et constantes (`pi`, `e`, `tau`).

```bash
python calculette.py "2 + 3 * (4 - 1)"    # 11
python calculette.py "sqrt(16) + pi"      # 7.14159265359
python calculette.py                      # mode interactif
```

---

## 📝 Mini To-Do (`minitodo/`)

Un mini logiciel de liste de tâches dans le terminal.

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
