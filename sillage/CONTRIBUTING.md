# 🤝 Contribuer à Sillage

Merci de vouloir améliorer Sillage ! Le projet privilégie la simplicité :
Python standard côté serveur, HTML/CSS/JS sans framework côté interface.

## Lancer les tests

```bash
cd sillage
PYTHONPATH=src python3 -m unittest discover -s tests -v
node --check src/sillage/web/app.js
```

## Principes

- **local d'abord** : aucune dépendance réseau à l'exécution ;
- **moteur pur** : `ordonnanceur.py` ne touche ni au disque ni à l'interface ;
- **données portables** : le format JSON doit rester lisible et exportable ;
- **accessibilité** : navigation clavier, contrastes et réduction des animations ;
- **pas de surprise** : jamais de suppression sans confirmation.

## Ajouter une fonctionnalité

1. ajouter un test qui décrit le comportement ;
2. implémenter dans le module concerné ;
3. vérifier que les 38 tests passent ;
4. documenter dans `docs/` si l'API ou le format change.

## Ajouter des cartes d'exemple

Les paquets de démonstration sont dans `src/sillage/demo.py`. Gardez des
questions courtes, des réponses exactes et des astuces facultatives.

## Style

- commentaires et textes utilisateur en français ;
- noms de variables explicites ;
- pas de dépendance sans discussion préalable ;
- les textes injectés dans l'interface doivent passer par `echapper()` ou
  `multiligne()`.

Licence MIT : vos contributions restent libres.