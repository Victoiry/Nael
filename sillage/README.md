# 🌊 Sillage

**Révise au bon moment. Retiens pour longtemps.**

![Illustration Sillage](docs/visuel.png)

**Sillage** est une application locale de mémorisation par répétition espacée.
Elle transforme ce que vous voulez apprendre en cartes, puis planifie chaque
révision au moment où elle devient utile. Pas de compte, pas de cloud, pas de
publicité : vos données restent dans un fichier sur votre appareil.

## ✨ Ce que Sillage sait faire

- 🃏 **Paquets et cartes** : recto, verso, astuce, tags, couleur et icône ;
- 🧠 **Répétition espacée SM-2** : quatre réponses, intervalles progressifs et
  reprogrammation des cartes oubliées ;
- 🎯 **Sessions guidées** : cartes dues d'abord, puis nouvelles cartes, avec
  quotas quotidiens réglables ;
- 📊 **Tableau de bord** : session du jour, série, rétention, activité de la
  semaine et échéances à venir ;
- 📈 **Statistiques par paquet** : cartes apprises, matures et taux de réussite ;
- ⌨️ **Raccourcis clavier** : Espace pour révéler, 1 à 4 pour répondre ;
- 🌙 **Thème clair, sombre ou automatique** ;
- 🔁 **Import/export JSON et export CSV** ;
- 🎁 **Trois paquets de démonstration** pour essayer sans rien préparer ;
- 🔒 **100 % local** : aucune donnée ne part sur Internet.

## 🚀 Lancer Sillage

Prérequis : **Python 3.9 ou plus récent**. Aucune dépendance à installer.

### Sans installation

```bash
cd sillage
python main.py
```

### Installation locale (recommandée)

```bash
cd sillage
python -m pip install .
sillage                 # lance l'application
```

Le navigateur s'ouvre sur **http://127.0.0.1:8765**. Sillage fonctionne aussi
sans connexion Internet : le serveur est sur votre machine.

Options utiles :

```bash
python main.py --port 9000          # choisir un autre port
python main.py --sans-navigateur    # ne pas ouvrir le navigateur
python main.py --donnees ~/sillage  # choisir le dossier de données
python main.py --hote 0.0.0.0       # accès réseau local (réseau de confiance)
```

## 🎮 Une session de révision

1. Cliquez sur **Réviser** ;
2. lisez le recto et cherchez la réponse ;
3. appuyez sur **Espace** pour révéler le verso ;
4. notez votre souvenir :

| Touche | Réponse | Prochaine échéance (exemple) |
|---|---|---|
| `1` | À revoir | 10 minutes |
| `2` | Difficile | 1 jour |
| `3` | Bien | 1 jour, puis 6 jours |
| `4` | Facile | 2 jours, puis 8 jours |

Chaque bouton affiche le délai exact avant de cliquer. Les cartes notées
« À revoir » reviennent en fin de session.

## 🧠 Comment Sillage planifie

Chaque carte possède son propre état : nombre de réussites, intervalle,
facteur de facilité et échéance. Sillage utilise une variante de **SM-2** :

- une bonne réponse allonge l'intervalle ;
- une réponse difficile le ralentit ;
- un oubli reprogramme la carte à court terme ;
- les cartes faciles progressent plus vite.

Détails et limites : [docs/algorithme.md](docs/algorithme.md).

## 💾 Où sont mes données ?

| Système | Emplacement |
|---|---|
| macOS | `~/Library/Application Support/Sillage/sillage.json` |
| Windows | `%APPDATA%\Sillage\sillage.json` |
| Linux | `~/.local/share/sillage/sillage.json` |

Le fichier est écrit de façon atomique et une sauvegarde `.bak` est conservée.
La variable `SILLAGE_DONNEES` ou l'option `--donnees` permet de choisir un autre
dossier.

Depuis **Réglages → Vos données**, vous pouvez exporter une sauvegarde JSON,
exporter les cartes en CSV ou restaurer un fichier.

## 🏗️ Architecture

```text
sillage/
├── main.py                 point d'entrée
├── src/sillage/
│   ├── modeles.py          données et validation
│   ├── ordonnanceur.py     algorithme SM-2 pur
│   ├── magasin.py          persistance JSON + import/export
│   ├── statistiques.py     indicateurs et progression
│   ├── demo.py             paquets de démonstration
│   ├── serveur.py          serveur HTTP local + API JSON
│   └── web/                interface (HTML, CSS, JS, sans framework)
├── tests/                  tests unitaires et tests HTTP
└── docs/                   algorithme, API, illustrations
```

Le moteur ne dépend d'aucun framework. L'interface communique avec le serveur
local via une API JSON documentée dans [docs/api.md](docs/api.md).

## 🧪 Tests

```bash
cd sillage
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Les 38 tests couvrent l'algorithme, la persistance, les quotas, les
statistiques, l'API HTTP et les fichiers statiques.

## 🔐 Confidentialité et sécurité

- écoute sur `127.0.0.1` par défaut ;
- aucune requête vers un service externe ;
- aucune exécution de contenu importé ;
- validation des chemins de fichiers et en-têtes de sécurité (CSP, nosniff) ;
- export JSON lisible : vous restez propriétaire de vos données.

## 🤝 Contribuer

Voir [CONTRIBUTING.md](CONTRIBUTING.md). Les idées, corrections et nouveaux
paquets d'exemple sont les bienvenus.

## 📄 Licence

[MIT](LICENSE) — libre et gratuit.