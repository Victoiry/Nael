# 📚 Documentation technique — ShortAction

## Architecture

ShortAction suit une architecture modulaire en trois couches, volontairement
sans dépendance croisée :

```
┌─────────────────────────────────────────────────────────┐
│ ui/ (PySide6)                                           │
│   fenêtre, tableau de bord, assistant, test, réglages   │
│        │ signaux/slots          │ appels directs        │
│        ▼                            ▼                   │
│ core/ (Python pur)             input/ (backends)        │
│   models, store, settings,       base (contrat),        │
│   i18n, actions, stats,          macos (CGEventTap),    │
│   engine (moteur)                windows (keyboard),    │
│                                  simulation             │
└─────────────────────────────────────────────────────────┘
```

**Règle d'or** : `core/` n'importe jamais PySide6 ni aucun module `ui/`.
Le moteur (`core/engine.py`) fonctionne en ligne de commande et se teste
sans affichage (voir `tests/test_engine.py`).

## Cycle de vie d'une touche pressée

1. Le **backend clavier** (`input/`) reçoit l'événement système et l'émet
   sous forme de `EvenementClavier` normalisé (`touche`, `etat`,
   `application`).
2. Le **moteur** (`core/engine.py`) met à jour l'ensemble des touches
   enfoncées, calcule la combinaison courante (forme canonique
   `cmd+shift+f8`) et cherche une correspondance dans le **magasin**
   (`core/store.py`).
3. Si une combinaison correspond, ses **conditions** sont vérifiées
   (toutes les applications / certaines / ShortAction actif / personnalisée).
4. Les **statistiques** sont incrémentées (`core/stats.py`), puis l'**action**
   est exécutée dans un fil d'arrière-plan (`core/actions.py`) — l'interface
   n'est jamais bloquée.
5. Des **rappels** (`sur_reconnue`, `sur_evenement`, `sur_statut`) informent
   l'interface en temps réel (page Test, tableau de bord, journal).

## Formes des données

Combinaison canonique : modificatifs dans l'ordre `cmd, ctrl, alt, shift, fn`,
puis les autres touches — ex. `cmd+shift+f8`. L'affichage utilise la notation
macOS (⌃⌥⇧⌘). Les alias sont acceptés à la saisie (`⌘`, `Command`, `WIN`,
`Maj`, `Esc`…).

Fichiers de données (voir `core/store.py` et `core/settings.py`) :

| Fichier | Contenu |
|---|---|
| `combinaisons.json` | combinaisons du profil « default » |
| `combinaisons-<profil>.json` | combinaisons d'un autre profil |
| `parametres.json` | réglages (thème, langue, colonnes…) |
| `statistiques.json` | compteurs par jour et par combinaison |

Écritures **atomiques** (fichier temporaire puis `replace`) : une coupure
de courant ne corrompt jamais vos données.

## Détection clavier sur macOS (CGEventTap)

- Le tap est créé en mode **écoute seule** (`kCGEventTapOptionListenOnly`) :
  ShortAction *voit* les touches, il ne les bloque ni ne les modifie jamais.
- Permission requise : **Suivi de la saisie** (Input Monitoring,
  `kTCCServiceListenEvent`). Vérification/demande via
  `CGPreflightListenEventAccess` / `CGRequestListenEventAccess`.
- **Tap désactivé par le système** (`kCGEventTapDisabledByTimeout`) : le
  rappel du tap le réactive automatiquement.
- **Entrée sécurisée** (champs de mot de passe) : macOS coupe silencieusement
  les event taps. ShortAction le détecte (`IsSecureEventInputEnabled`, repli
  `ioreg`) et affiche un avertissement — il ne force jamais rien.
- La boucle d'événements de Qt n'est pas un CFRunLoop : un `QTimer` appelle
  `BackendMacOS.pomper()` (`CFRunLoopRunInMode`) toutes les 15 ms pour que
  les événements soient délivrés.

Détails et dépannage : [macos-permissions.md](macos-permissions.md).

## Windows

Le backend optionnel utilise la bibliothèque [`keyboard`](https://pypi.org/project/keyboard/)
(écoute globale, rien n'est bloqué). Installation :
`pip install -r requirements-windows.txt`, puis Paramètres → Clavier.

## Internationalisation

`core/i18n.py` charge `translations/<lang>.json`. Repli automatique :
langue de l'interface → anglais → clé brute. Les 6 langues partagent
**exactement** le même jeu de clés (vérifié par `tools/ecrire_langues.py`).

## Compilation (PyInstaller)

- `scripts/compiler-macos.sh` : construit un `.app` (architecture de la
  machine ; pour un binaire universel, lancer le script sur Intel puis sur
  Apple Silicon et combiner avec `lipo`, ou utiliser Lipo dans CI).
- `scripts/compiler-windows.bat` : construit un `.exe` sur Windows.
- Le workflow GitHub Actions `.github/workflows/build-shortaction.yml`
  automatise les deux dans `main`.

Notes :
- les fichiers `translations/*.json` doivent être ajoutés au bundle
  (`--add-data`), l'app les cherche à côté du paquet ;
- sur macOS, la signature ad-hoc (`codesign --sign -`) est appliquée après
  la compilation ; **recompiler change l'identité du binaire** et la
  permission « Suivi de la saisie » doit être réaccordée (c'est une
  limitation de macOS, pas un bug).

## Pistes d'avenir

- évaluation des conditions « personnalisées » (aujourd'hui enregistrées) ;
- supports multimédias (touches volume/lecture) via `systemDefined` ;
- import des règles Karabiner-Elements ;
- démonstration « conflit avec les raccourcis système » dans l'assistant.