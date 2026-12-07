# 🤝 Contribuer à ShortAction

Merci de votre intérêt ! ShortAction est un projet **100 % open source**
(licence MIT) et les contributions sont les bienvenues — gros comme petits
choses : typo, traduction, correctif, nouvelle action, nouvelle langue…

## Par où commencer

```bash
git clone https://github.com/Victoiry/Projet.git
cd Projet/shortaction
python3 -m venv .venv && source .venv/bin/activate   # (ou --break-system-packages)
pip install -r requirements.txt
PYTHONPATH=src python3 -m unittest discover -s tests -v   # les tests doivent passer
python main.py                                            # lance l'interface
```

Sans PySide6 ni clavier système, l'application tourne quand même en backend
« simulation » — parfait pour travailler sur l'interface.

## Architecture (vue rapide)

```
src/shortaction/
├── core/           logique sans Qt : modèles, persistance, moteur, i18n, actions
├── input/          backends de détection clavier (macOS, Windows, simulation)
├── ui/             interface PySide6 (fenêtre, assistant, test, réglages…)
translations/       un fichier JSON par langue (mêmes clés partout)
tests/              tests unitaires (unittest, sans dépendance)
tools/              scripts de gestion des traductions
docs/               documentation technique + guide des permissions macOS
```

Principes :

1. **Le cœur (`core/`) n'importe jamais PySide6** : il doit rester testable
   et réutilisable (script en ligne de commande, futur serveur, etc.).
2. **Les backends clavier sont branchables** : ajoutez-en un dans `input/`
   en respectant `BackendClavier` (voir `input/base.py`), puis déclarez-le
   dans `input/__init__.py`.
3. **Tous les textes passent par `t("cle")`** : jamais de chaîne codée en
   dur dans l'interface.
4. **Jamais de blocage de touches** : ShortAction écoute, il ne modifie
   jamais votre clavier. Les contributions qui interceptent ou remappent
   des touches seront refusées (ceci est un gestionnaire de *raccourcis*,
   pas un remapper — voir Karabiner pour ça).

## Ajouter une action

1. ouvrez `src/shortaction/core/actions.py` ;
2. ajoutez une entrée dans `ACTIONS` (clé i18n du libellé + schéma de
   paramètres) ;
3. gérez son exécution dans `_executer()` ;
4. ajoutez les clés i18n dans les 6 fichiers de `translations/`.

## Ajouter une langue

Voir « Ajouter une langue » dans [README.md](README.md). En résumé : copier
`en.json`, traduire, déclarer dans `LANGUES`, vérifier avec `tools/`.

## Signaler un bug

Ouvrez une Issue avec le modèle « Bug report » : version de ShortAction,
système, capture d'écran si possible, étapes pour reproduire.

## Pull Requests

1. clonez le dépôt, créez une branche depuis `main`,
2. codez, testez (`unittest`), et gardez le style existant (commentaires
   en français, noms en français, accentuation respectée) ;
3. décrivez votre contribution dans la PR.

Merci, et bon plaisir de contributor ! 🎉