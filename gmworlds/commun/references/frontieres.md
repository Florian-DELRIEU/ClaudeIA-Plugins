# Frontières : qui fait quoi

Quatre ensembles se ressemblent par leurs noms. Cette page dit lequel utiliser.

| Je veux… | J'utilise | Pourquoi |
|---|---|---|
| **Décrire et décider** un État (régime, lois, économie, société, culture, armée, diplomatie, personnages, synthèse) ; générer, reprendre, actualiser ou recalculer `moteur/` | **gmworlds** (`gmworlds-moteur`, puis un skill `gmworlds-<domaine>`) | Il lit la carte sans la modifier et écrit le dossier `moteur/` |
| **Modifier la carte** (.map) : renommer, changer un budget, une taxe, un embargo, lever un régiment, poser un marqueur ; **mettre en forme les notes HTML** depuis `moteur/` | **Azgaars** (`azgaars-editer`, `-economie`, `-militaire`, `-annotations`, `-note`…) | Il écrit un nouveau fichier .map ; gmworlds ne le fait jamais |
| **Tirer un événement** au hasard pour une campagne (incident, crise, rumeur à l'échelle d'un monde ou d'une région) | **`jdr:gm-worlds`** (plugin jdr) | Packs d'époque et tirages ; il ne décrit pas les États de la carte |

## Pièges de confusion

- **`gmworlds` ≠ `jdr:gm-worlds`** : le premier décrit et décide, le second tire des événements. Ils restent séparés ; `jdr:gm-worlds` peut lire `moteur/` comme contexte, sans le modifier.
- **`gmworlds-economie` ≠ `azgaars-economie`** : `gmworlds-economie` décide l'orientation et les secteurs d'un État dans la fiche ; `azgaars-economie` explique et modifie l'économie FMG de la carte (taxes, budget, dette, prix).
- **Changer la carte** (guerre déclarée, traité, régiment levé) : Azgaars. Ensuite, la carte ayant changé, gmworlds **actualise** `moteur/` (mode actualisation de `gmworlds-moteur`).
- **Mettre en forme une note** : Azgaars. Il lit la fiche de `moteur/etats/` et écrit le HTML ; gmworlds n'écrit jamais dans la carte.

## Ce que chaque côté lit et écrit

| | Carte (.map) | `moteur/` | `moteur/banque/` | `docs/` (ancienne banque) |
|---|---|---|---|---|
| gmworlds | lit | écrit | écrit | lit en repli, jamais écrit |
| Azgaars | lit et écrit (nouveau fichier) | lit | lit ; écrit avec l'accord de Florian | lit en repli |
| `jdr:gm-worlds` | lit | lit (contexte) | — | — |

Détail de la banque : `banque.md`.
