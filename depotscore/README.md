# 🩺 DepotScore

**Vérifie la complétude de dépôts GitHub et leur attribue un score sur 100.**
Pour chaque dépôt, il indique :

- 🎯 **à quoi il sert** (description GitHub, sinon résumé du README) ;
- 🏆 **son score de complétude** sur 100, avec le détail des critères ;
- 🔧 **ce qu'il manque** pour le rendre plus propre ;
- 🔗 **sa page GitHub** ;
- ⬇️ **un lien de téléchargement** : le bon fichier d'une release si possible,
  sinon le ZIP du code source.

Aucune dépendance : Python 3 seul, hors ligne pour la notation.

## 🚀 Utilisation

```bash
# tous les dépôts publics d'un compte
python depotscore.py Victoiry

# un seul dépôt, sous plusieurs formes
python depotscore.py Victoiry/Projet
python depotscore.py https://github.com/Victoiry/Projet

# tous vos dépôts (publics et privés) via votre session GitHub
python depotscore.py --moi

# détail de chaque critère
python depotscore.py Victoiry --details

# rapport Markdown prêt à coller dans une issue ou un README
python depotscore.py --moi --format markdown -o rapport.md

# rapport JSON exploitable par un script
python depotscore.py --moi --format json -o rapport.json

# choisir le lien de téléchargement pour une plateforme
python depotscore.py Victoiry/Projet --plateforme windows
python depotscore.py Victoiry/Projet --plateforme macos
python depotscore.py Victoiry/Projet --plateforme linux
python depotscore.py Victoiry/Projet --plateforme source

# filtrer
python depotscore.py Victoiry --sans-forks --sans-archives --limite 20
```

Plusieurs cibles sont acceptées : `python depotscore.py Victoiry python/cpython`.
Un fichier de cibles est aussi possible (`--fichier depots.txt`, une cible par
ligne, `#` pour les commentaires).

## 🧮 Comment le score est calculé

Le score mesure la **complétude et la facilité de prise en main**, pas la
popularité ni la qualité du code. Il est volontairement simple et transparent.

| Critère | Points | Ce qui est vérifié |
|---|---:|---|
| Présentation | 10 | description GitHub claire |
| README | 20 | présent, puis assez étoffé |
| Licence | 15 | licence détectée par GitHub ou fichier LICENSE |
| Contenu | 10 | le dépôt n'est pas vide |
| Documentation d'usage | 10 | sections installation et utilisation/exemples |
| Tests | 10 | dossier `tests/`, fichiers `test_*.py`, `*.spec.js`… |
| Intégration continue | 5 | workflow `.github/workflows/*.yml` |
| Release | 15 | release avec fichiers (10 si release sans fichiers) |
| Maintenance | 5 | dernier envoi récent (3 si moins de 2 ans) |
| **Total** | **100** | |

Notes : **A** ≥ 90, **B** ≥ 75, **C** ≥ 60, **D** ≥ 40, **E** en dessous.

## ⬇️ Quel lien de téléchargement ?

1. **Release avec fichiers** : le fichier adapté à la plateforme (`--plateforme`
   ou détection automatique), en évitant les `.sha256`, `.blockmap`, etc. ;
2. **Release sans fichier** : l'archive ZIP du code de cette version ;
3. **Aucune release** : le ZIP de la branche par défaut — clairement annoncé
   comme *code source*, pas comme programme prêt à installer.

Les autres fichiers de la release restent disponibles dans le champ
`autres_liens` du rapport JSON.

## 🔑 Limite de l'API et dépôts privés

L'API GitHub non authentifiée est limitée à 60 requêtes par heure. Pour
analyser un compte entier ou vos dépôts privés, utilisez l'une de ces options :

```bash
# le plus simple : l'outil réutilise votre session gh, sans afficher le jeton
gh auth login

# ou une variable d'environnement (jamais écrite dans le rapport)
export GITHUB_TOKEN=votre_jeton
```

Aucun jeton n'est jamais enregistré ni affiché. `--moi` récupère le compte
authentifié et inclut ses dépôts privés.

## 🧪 Tests

```bash
cd depotscore
python -m unittest discover -s tests -v
```

Les tests simulent l'API : ils fonctionnent hors ligne et ne touchent à
aucun dépôt.

## 🔒 Sécurité

- aucun code de dépôt n'est exécuté ni téléchargé : seules les métadonnées,
  l'arborescence, le README et les releases sont lus ;
- les noms de comptes et de dépôts sont validés avant tout appel ;
- les liens de pagination doivent rester sur `https://api.github.com` ;
- le token ne figure dans aucune sortie.

## Licence

MIT, comme le reste de la boîte à outils.