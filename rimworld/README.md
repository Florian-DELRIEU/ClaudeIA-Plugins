# RimWorld

Deux skills pour suivre une partie de RimWorld.

| Skill | Version | Rôle |
|---|---|---|
| `/rimworld-history` | 0.1.5 | Extrait et conserve l'histoire d'une colonie depuis ses sauvegardes `.rws` : événements, morts, interactions, changements de la carte. |
| `/rimworld-profil` | 1.1.0 | Décrit les colons par 8 aspects indépendants (niveau, répartition, sommet, potentiel, mental, rendement, corps, disponibilité), avec les traits et implants des mods de Florian. |

## Contenu

- `skills/rimworld-history/` : procédure, format de la chronique, structure d'une sauvegarde, 3 scripts Python.
- `skills/rimworld-profil/` : règles, barème des bonus et malus, méthode d'établissement des règles, script de calcul.

## Versions

- **0.2.0** : `/rimworld-profil` 1.1.0, 8 aspects à la place des 6 profils, répartition par écart-type, note en étoiles supprimée.
- **0.1.0** : première version, réunit les deux skills sans modifier leur contenu.

Toute mise à jour d'un skill augmente sa version et celle du plugin.
