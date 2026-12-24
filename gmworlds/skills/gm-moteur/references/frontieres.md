# Frontières : qui fait quoi

Plusieurs ensembles se ressemblent par leurs noms. Cette page dit lequel utiliser.

| Je veux… | J'utilise | Pourquoi |
|---|---|---|
| **Décrire et décider** un État (régime, lois, économie, société, culture, armée, diplomatie, personnages, synthèse) ; générer, reprendre, actualiser ou recalculer `moteur/` | **gmworlds** (`gm-moteur`, puis un skill `gm-<domaine>`) | Il lit la carte sans la modifier et écrit le dossier `moteur/` |
| **Modifier la carte** (.map) : renommer, changer un budget, une taxe, un embargo, lever un régiment, poser un marqueur ; **mettre en forme les notes HTML** depuis `moteur/` | **Azgaars** (`azgaars-editer`, `-economie`, `-militaire`, `-annotations`, `-note`…) | Il écrit un nouveau fichier .map ; gmworlds ne le fait jamais |
| **Tirer un événement** au hasard pour une campagne (incident, crise, rumeur à l'échelle d'un monde ou d'une région) | **`jdr:jdr-worlds`** (plugin jdr) | Packs d'époque et tirages ; il ne décrit pas les États de la carte |
| Voisins, distances, trajets, atlas du monde | `azgaars-geographie` | gmworlds lit l'atlas, ne le calcule pas |
| **Jouer** un État ou une faction (réactions, débats, négociations, décisions), relayer entre discussions | **`gm-incarnation`** (gmworlds) | Il lit les fiches à travers un filtre et ne modifie ni la carte ni `moteur/` |

## Pièges de confusion

- **`gmworlds` ≠ `jdr:jdr-worlds`** : le premier décrit et décide, le second tire des événements. Ils restent séparés ; `jdr:jdr-worlds` peut lire `moteur/` comme contexte, sans le modifier.
- **`gm-economie` ≠ `azgaars-economie`** : `gm-economie` décide l'orientation et les secteurs d'un État dans la fiche ; `azgaars-economie` explique et modifie l'économie FMG de la carte (taxes, budget, dette, prix).
- **`gm-incarnation` ≠ `jdr:jdr-caractere`** : le premier fait délibérer et décider un État ; le second fait parler un personnage, en partie de JDR ou ailleurs.
- **Changer la carte** (guerre déclarée, traité, régiment levé) : Azgaars. Ensuite, la carte ayant changé, gmworlds **actualise** `moteur/` (mode actualisation de `gm-moteur`).
- **Mettre en forme une note** : Azgaars. Il lit la fiche de `moteur/etats/` et écrit le HTML ; gmworlds n'écrit jamais dans la carte.

## Ce que chaque côté lit et écrit

| | Carte (.map) | `moteur/` | `moteur/banque/` | `docs/` (ancienne banque) |
|---|---|---|---|---|
| gmworlds | lit | écrit | écrit | lit en repli, jamais écrit |
| Azgaars | lit et écrit (nouveau fichier) | lit | lit ; écrit avec l'accord de Florian | lit en repli |
| `gm-incarnation` | lit | lit (filtré) ; écrit seulement dans `incarnations/`, à côté | lit (filtré) | lit en repli |
| `jdr:jdr-worlds` | lit | lit (contexte) | — | — |

Détail de la banque : `banque.md`.
