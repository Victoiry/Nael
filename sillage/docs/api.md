# 🔌 API locale de Sillage

L'interface utilise une API JSON servie sur `http://127.0.0.1:8765`.
Elle est accessible aux scripts locaux, mais le serveur n'écoute que sur la
machine par défaut.

Toutes les réponses JSON sont en UTF-8. Les erreurs ont la forme
`{"erreur": "message"}` avec un code HTTP 400, 404 ou 500.

## État et statistiques

| Méthode | Route | Description |
|---|---|---|
| GET | `/api/sante` | version et disponibilité |
| GET | `/api/etat` | paquets, compteurs, paramètres et statistiques |
| GET | `/api/statistiques` | indicateurs détaillés |

## Paquets

| Méthode | Route | Description |
|---|---|---|
| GET | `/api/paquets` | liste des paquets et compteurs |
| POST | `/api/paquets` | créer `{nom, description, couleur, icone}` |
| GET | `/api/paquets/<id>` | paquet et ses cartes |
| PATCH | `/api/paquets/<id>` | modifier les champs fournis |
| DELETE | `/api/paquets/<id>` | supprimer en cascade |

## Cartes

| Méthode | Route | Description |
|---|---|---|
| GET | `/api/cartes?paquet_id=<id>` | liste des cartes |
| POST | `/api/cartes` | créer `{paquet_id, recto, verso, astuce, tags}` |
| PATCH | `/api/cartes/<id>` | modifier recto, verso, astuce ou tags |
| DELETE | `/api/cartes/<id>` | supprimer la carte et son historique |

## Sessions et révisions

| Méthode | Route | Description |
|---|---|---|
| GET | `/api/session?paquet_id=<id>&limite=50` | cartes à réviser + délais des 4 boutons |
| POST | `/api/revisions` | enregistrer `{carte_id, note, duree_ms}` |

`note` vaut 0 (à revoir), 1 (difficile), 2 (bien) ou 3 (facile).

## Réglages et données

| Méthode | Route | Description |
|---|---|---|
| GET/PATCH | `/api/parametres` | quotas, objectif, thème, animations, astuces |
| GET | `/api/export` | sauvegarde JSON complète |
| GET | `/api/export.csv?paquet_id=<id>` | cartes au format CSV |
| POST | `/api/import` | `{donnees, mode}` avec mode `remplacer` ou `fusionner` |
| POST | `/api/demo` | ajouter les paquets d'exemple |
| POST | `/api/reinitialiser` | effacer, avec `{confirmation: "EFFACER"}` |

Exemple avec `curl` :

```bash
curl -s http://127.0.0.1:8765/api/etat | python -m json.tool

curl -s -X POST http://127.0.0.1:8765/api/paquets \
  -H 'Content-Type: application/json' \
  -d '{"nom":"Histoire","icone":"🏛️"}'
```