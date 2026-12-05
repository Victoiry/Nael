# 🧠 L'algorithme de Sillage

Sillage utilise une variante de **SM-2**, l'algorithme popularisé par
SuperMemo et Anki. Il est volontairement simple, explicable et entièrement
local.

## Les quatre réponses

| Bouton | Note interne | Effet |
|---|---:|---|
| **À revoir** | 0 | échec : retour à 10 minutes, compteur de réussites remis à zéro |
| **Difficile** | 1 | petit allongement, facteur de facilité diminué |
| **Bien** | 2 | intervalle normal, facteur inchangé |
| **Facile** | 3 | intervalle allongé, facteur de facilité augmenté |

Le facteur de facilité commence à **2,5**, reste entre **1,3 et 3,0** et
évolue selon la formule SM-2 :

```text
EF' = EF + (0,1 − (5 − q) × (0,08 + (5 − q) × 0,02))
```

avec `q` valant 1, 3, 4 ou 5 selon la réponse.

## Les intervalles

| Situation | Difficile | Bien | Facile |
|---|---:|---:|---:|
| première réussite | 1 jour | 1 jour | 2 jours |
| deuxième réussite | 6 jours | 6 jours | 8 jours |
| suivantes | intervalle × 1,2 | intervalle × EF | intervalle × EF × 1,25 |

L'intervalle maximal est de **10 ans**. Une carte notée « À revoir »
revient après **10 minutes**, puis reprend un cycle normal dès qu'elle est
russie.

## Les quotas quotidiens

- **nouvelles cartes** : 20 par jour par défaut ;
- **révisions** : 200 par jour par défaut ;
- l'ordre d'une session privilégie les cartes en retard, puis les nouvelles.

Ces réglages se modifient dans les paramètres.

## Pourquoi ce n'est pas du hasard

Chaque carte porte son propre état : `repetitions`, `intervalle`, `facteur`,
`echeance`, `lapses` et `total_revisions`. Deux cartes apprises le même jour
peuvent donc avoir des trajectoires complètement différentes selon vos
réponses.

## Limites assumées

SM-2 est un modèle simple, pas une mesure médicale de la mémoire. Sillage ne
prétend pas prédire parfaitement votre cerveau : il propose un rythme
régulier que vous pouvez ajuster en choisissant « Difficile » ou « Facile ».
Les algorithmes plus récents (FSRS, etc.) pourront être ajoutés plus tard
sans changer les données de base.