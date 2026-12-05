# 🌊 Sillage

> **Révise au bon moment. Retiens pour longtemps.**

**Sillage** est une application locale de mémorisation par répétition espacée.
Elle planifie chaque carte au moment où vous êtes sur le point de l'oublier,
sans compte, sans cloud et sans distraction.

> 🚧 Projet en construction : le moteur d'apprentissage est publié ; l'interface
> web, les sessions de révision et les statistiques arrivent dans les prochaines
> itérations.

## Ce qui est déjà là

- 🧠 moteur de répétition espacée inspiré de **SM-2** (4 réponses, facteur de
  facilité, intervalles progressifs, cartes en échec reprogrammées) ;
- 🗃️ stockage local JSON avec écritures atomiques et sauvegarde `.bak` ;
- 🃏 paquets, cartes, tags, astuces et paramètres ;
- 📅 quotas de nouvelles cartes et de révisions par jour ;
- 📊 statistiques : série de jours, rétention, activité et échéances ;
- 🔁 import/export JSON, modes remplacement et fusion ;
- ✅ 27 tests unitaires, sans dépendance.

## Démarrage rapide (moteur)

```bash
cd sillage
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Exemple d'utilisation du moteur

```python
from sillage.magasin import Magasin
from sillage.ordonnanceur import previsualiser

magasin = Magasin("mes-donnees.json")
paquet = magasin.creer_paquet("Capitales", icone="🌍")
carte = magasin.creer_carte(paquet.id, "Capitale du Japon ?", "Tokyo")

print(previsualiser(carte))
# {0: '10 min', 1: '1 jour', 2: '1 jour', 3: '2 jours'}

carte, revision = magasin.enregistrer_revision(carte.id, note=2)
print(carte.echeance)  # prochaine révision, dans un jour
```

## Architecture

```text
src/sillage/
├── modeles.py         paquets, cartes, révisions, paramètres
├── ordonnanceur.py    algorithme de planification (pur, testable)
├── magasin.py         persistance JSON atomique + import/export
└── statistiques.py    série, rétention, activité, échéances
```

Le moteur ne dépend d'aucune bibliothèque et ne fait aucun appel réseau.
Voir [docs/algorithme.md](docs/algorithme.md) pour le détail du calcul.

## Licence

[MIT](LICENSE) — libre et gratuit.