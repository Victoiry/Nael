# ⌨️ ShortAction

> Transforme n'importe quelle combinaison de touches en action.
> **macOS d'abord, Windows en option — 100 % gratuit, 100 % open source.**

[![Licence MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%20%2B-green.svg)]()
[![Langues](https://img.shields.io/badge/langues-fr%20en%20it%20es%20zh%20de-orange.svg)]()

ShortAction vous laisse créer vos propres raccourcis clavier (« combinaisons »)
et leur associer une action : ouvrir une application, ouvrir une URL, lancer
une commande, taper du texte, afficher une notification… Le tout avec une
interface moderne en 6 langues, et **sans jamais intercepter vos touches dans
les champs de mot de passe** (entrée sécurisée macOS respectée).

![Tableau de bord](docs/captures/tableau-de-bord.png)

## ✨ Fonctionnalités

- 🎛️ **Assistant de création en 5 étapes** : nombre de touches (1 à 8),
  conditions d'utilisation, choix des touches, nom + action, enregistrement
  (persistant après redémarrage).
- 📊 **Tableau de bord** : combinaisons créées, dernières utilisées,
  statistiques de la semaine, modifications récentes.
- 📋 **Liste personnalisable** : tri, filtres, ordre, colonnes visibles,
  recherche — et « Modifier » / « Supprimer » sur chaque ligne.
- 🧪 **Page Test** : démarrage de la capture en un clic, affichage en temps
  réel des touches pressées (ex. `⇧⌘F8`), confirmation quand une combinaison
  enregistrée est reconnue, journal des événements.
- ⌨️ **Saisie des touches à la demande** : capture clavier, saisie manuelle,
  clavier à l'écran (souris), signalement « cette touche ne fonctionne pas ».
- 🎨 **Interface entièrement personnalisable** : thème clair/sombre, couleur
  d'accent, taille, densité, animations, langue.
- 👤 **Profils multiples** : un jeu de combinaisons par contexte
  (« Maison », « Travail »…), export/import en un clic.
- 🌍 **6 langues** : français, anglais, italien, espagnol, chinois, allemand —
  ajouter une langue = un fichier JSON.
- 🔒 **Sûr par conception** : écoute seule des touches (rien n'est bloqué ni
  modifié), aucune saisie interceptée dans les champs sécurisés, aucune
  télémesure, aucune donnée envoyée nulle part.

## 🖥️ Installation

### macOS (recommandé)

```bash
git clone https://github.com/Victoiry/Projet.git
cd Projet/shortaction
pip install -r requirements.txt -r requirements-macos.txt
python main.py
```

Au premier lancement, macOS demande la permission **« Suivi de la saisie »**
(Réglages Système → Confidentialité et sécurité). Sans elle, la page Test
fonctionne quand même en capture locale. 👉 [Guide des permissions](docs/macos-permissions.md)

### Windows (optionnel)

```bash
pip install -r requirements.txt -r requirements-windows.txt
python main.py
```

Puis dans **Paramètres → Clavier**, choisissez « Windows (keyboard) ».

### Linux (démo)

```bash
pip install -r requirements.txt
python main.py   # backend « simulation » : l'interface reste complète
```

## 🔨 Compiler une application (.app / .exe)

PyInstaller est utilisé pour créer une application autonome :

```bash
pip install pyinstaller
# macOS (.app universel) :
scripts/compiler-macos.sh
# Windows (.exe) :
scripts/compiler-windows.bat
```

Les deux scripts produisent un archive dans `dist/`. Voir
[docs/technique.md](docs/technique.md) pour le détail.

## 🧪 Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## 🌍 Ajouter une langue

1. copier `translations/en.json` vers `translations/xx.json` et traduire ;
2. déclarer la langue dans `LANGUES` (`src/shortaction/core/i18n.py`) ;
3. vérifier : `python3 tools/extraction_cles.py > tools/cles_attendues.txt`
   puis relancer `tools/fusioner.py` + `tools/ecrire_langues.py`.

C'est tout — l'architecture est ouverte aux contributions sans recompiler
l'application (voir [CONTRIBUTING.md](CONTRIBUTING.md)).

## 📁 Où sont stockées mes données ?

- macOS : `~/Library/Application Support/ShortAction/`
- Windows : `%APPDATA%\ShortAction\`
- Linux : `~/.config/ShortAction/`

`combinaisons.json`, `parametres.json`, `statistiques.json` — exportables
depuis **Paramètres → Données**.

## 🤝 Contribuer

Les Pull Requests sont les bienvenues : lire [CONTRIBUTING.md](CONTRIBUTING.md).
Les bugs se signalent via les [Issues GitHub](https://github.com/Victoiry/Projet/issues).

## 📄 Licence

[MIT](LICENSE) — libre gratuit à vie, pour vous et pour tout le monde.

---

*🇬🇧 English below.*

---

# ⌨️ ShortAction

> Turn any key combination into an action.
> **macOS first, Windows optional — 100 % free, 100 % open source.**

ShortAction lets you create your own keyboard shortcuts and bind an action to
them: open an application, open a URL, run a command, type text, show a
notification… With a modern interface in 6 languages, and **never intercepting
your keys in password fields** (macOS secure input is respected).

## Features

- 🎛️ **5-step creation wizard**: number of keys (1 to 8), usage conditions,
  key selection, name + action, saving (persistent across restarts).
- 📊 **Dashboard**: shortcuts created, recently used, weekly stats, recent edits.
- 📋 **Customizable list**: sorting, filters, order, visible columns, search —
  plus Edit / Delete on every row.
- 🧪 **Test page**: one-click capture start, real-time display of pressed keys
  (e.g. `⇧⌘F8`), confirmation when a saved shortcut is recognized, event log.
- 🎨 **Fully customizable UI**: light/dark theme, accent color, size, density,
  animations, language.
- 👤 **Multiple profiles**: one set of shortcuts per context ("Home", "Work"…),
  one-click export/import.
- 🌍 **6 languages**: French, English, Italian, Spanish, Chinese, German —
  adding a language means adding a JSON file.
- 🔒 **Safe by design**: listen-only key taps (nothing is blocked or modified),
  no typing captured in secure fields, zero telemetry.

## Install

```bash
git clone https://github.com/Victoiry/Projet.git
cd Projet/shortaction
pip install -r requirements.txt          # + -r requirements-macos.txt on macOS
python main.py
```

On first launch, macOS asks for the **Input Monitoring** permission. The Test
page still works without it (local capture). See
[docs/macos-permissions.md](docs/macos-permissions.md).

## Build

```bash
pip install pyinstaller
scripts/compiler-macos.sh        # .app (macOS)
scripts/compiler-windows.bat     # .exe (Windows)
```

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Contributing & license

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under the [MIT License](LICENSE).