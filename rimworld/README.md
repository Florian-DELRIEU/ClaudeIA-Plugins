# RimWorld

Trois skills pour suivre une partie de RimWorld.

| Skill | Version | Rôle |
|---|---|---|
| `/rimworld-history` | 0.2.0 | Extrait et conserve l'histoire d'une colonie depuis ses sauvegardes `.rws` : événements, morts, interactions, changements de la carte, images du mod Progress Renderer. |
| `/rimworld-profil` | 1.1.0 | Décrit les colons par 8 aspects indépendants (niveau, répartition, sommet, potentiel, mental, rendement, corps, disponibilité), avec les traits et implants des mods de Florian. |
| `/rimworld-compat` | 0.1.1 | Note la compatibilité d'un mod avec la liste de mods activée. |

## Contenu

- `skills/rimworld-history/` : procédure, format de la chronique, structure d'une sauvegarde, 7 scripts Python.
- `skills/rimworld-profil/` : règles, barème des bonus et malus, méthode d'établissement des règles, script de calcul.
- `skills/rimworld-compat/` : méthode, grille de notes et un script de vérification.

## Versions

- **0.5.1** : `/rimworld-compat` 0.1.1, ignorer les faux bandeaux des copies de pages Steam.
- **0.5.0** : nouveau skill `/rimworld-compat` 0.1.0.
- **0.4.0** : `/rimworld-history` 0.2.0, sorties lisibles et filtrables (chronologie, fiches, `evenements.csv`), noms français, consultation ciblée, XML format 3.
- **0.3.0** : `/rimworld-history` 0.1.6, images du mod Progress Renderer (tri par seed, frise recadrée sur la colonie).
- **0.2.0** : `/rimworld-profil` 1.1.0, 8 aspects à la place des 6 profils, répartition par écart-type, note en étoiles supprimée.
- **0.1.0** : première version, réunit les deux skills sans modifier leur contenu.

Toute mise à jour d'un skill augmente sa version et celle du plugin.
