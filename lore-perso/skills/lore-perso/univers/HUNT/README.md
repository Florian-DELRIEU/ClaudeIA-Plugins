# Univers HUNT — Hunt: Showdown 1896, adaptation en JDR

Dossier dédié à l'adaptation en jeu de rôle de l'univers de Hunt: Showdown 1896 (Crytek) : le lore défini avec Florian, et le compendium des éléments du jeu (traits, armes, munitions, créatures...). **Un fichier par type de données**, pour ajouter ou modifier facilement.

Particularité : contrairement aux autres univers (deux fichiers fiches.md + timeline.md), HUNT est découpé en plusieurs fichiers. Le fichier `timeline.md` suit le format standard du skill ; les autres sont décrits ci-dessous. Pour consulter cet univers, lire d'abord ce README.

## Étiquettes de source

Chaque élément (ligne de tableau, entrée de liste ou fiche) porte l'une de ces trois étiquettes :

| Étiquette | Sens |
|---|---|
| `jeu` | Vient de Hunt: Showdown (wiki communautaire, guide officiel de Crytek). Voir jeu-sources.md. |
| `mon lore` | Lore de Florian : dit par lui, ou proposé en séance puis explicitement validé par lui. |
| `ajout personnel` | Tout le reste : propositions faites en séance et non confirmées explicitement, défauts retenus faute de réponse, déductions de jeu, pistes de réserve non retenues, et tout ajout ultérieur fait à la main hors du lore dicté. |

Quand c'est utile, une précision suit l'étiquette (« non confirmé », « proposé, non retenu »). Les étiquettes ne sont **pas** un statut canon : le champ « Statut » des fiches reste vide tant que Florian ne le remplit pas, et aucun ID de continuité (colonne Timeline) n'est attribué. Pour reclasser un élément (par exemple passer un `ajout personnel` en `mon lore` après validation), il suffit de changer l'étiquette.

Format de l'étiquette :
- Tableaux : colonne « Source » (ou mention en fin de ligne).
- Listes : tag entre crochets en fin de ligne, par exemple `[mon lore]`.
- Fiches (boss, contrats, profils) : ligne `- Source : ...`.

## Les fichiers

### Lore (jeu → adaptation)
| Fichier | Contenu |
|---|---|
| lore-intentions.md | But du projet, repères du jeu, souhaits de Florian, monde avant la bascule |
| lore-origine.md | Cause du basculement (pactes de chamans), nuance adoptée, quatre idées de départ |
| lore-zones.md | Zones corrompues : forme, taille, zones ancrées et flottantes |
| lore-monde-ordinaire.md | Réaction du monde ordinaire (défaut non confirmé) |
| lore-chasseurs.md | Les chasseurs de primes, origines, financement, organisation |
| lore-corruption-chasseurs.md | Réceptivité occulte, jauge de corruption, signes, point de bascule |
| lore-contrats.md | Types de contrats (fiches) |
| lore-rivalite.md | Raisons de la rivalité mortelle, cinq profils de tempérament (fiches) |
| lore-points-ouverts.md | Flou volontaire, questions restant à définir |
| timeline.md | Chronologie de la bascule (format standard) + notes de cohérence |

### Compendium du jeu (toutes les entrées : `jeu`)
| Fichier | Contenu |
|---|---|
| jeu-vision-occulte.md | Vision occulte (Dark Sight) |
| jeu-traits.md | Règles des traits et ~61 traits actifs, traits d'événement et retirés |
| jeu-armes.md | Armes par classe de munitions, spéciales, mêlée (emplacements, mécanisme, capacité, prix, rareté) |
| jeu-munitions.md | Munitions de base, personnalisées, de fusil, propres aux armes spéciales |
| jeu-creatures.md | Infectés (Grunts), Marqués, meutes, saisonniers |
| jeu-boss.md | Boss permanents et cibles sauvages (fiches) |
| jeu-statuts.md | Effets de statut |
| jeu-sources.md | Légende de rareté, limites des données, concordance des sources, liens |

## Comment ajouter ou modifier

- **Nouvel élément de lore** : l'ajouter au fichier du type concerné (ou créer `lore-<sujet>.md` et l'ajouter à la liste ci-dessus), avec son étiquette. S'il s'agit d'un événement daté, ajouter aussi une ligne à timeline.md.
- **Nouvelle arme, créature, trait...** : ajouter une ligne dans le fichier `jeu-*` correspondant avec l'étiquette `mon lore` ou `ajout personnel` si l'élément n'existe pas dans le jeu (par exemple une arme maison).
- **Élément du jeu modifié par Florian** : laisser la ligne d'origine en `jeu` et ajouter la version modifiée en dessous avec l'étiquette adaptée, pour garder la trace de l'original.
- **Écart avec le jeu** : le noter dans timeline.md, section « Notes de cohérence » (exemple actuel : la Vision occulte est universelle dans le jeu mais graduée dans le lore).

## Sources documentaires d'origine
- Recueil du lore (Claude Doc) : https://claude.ai/artifact/Y77QzHrtuBLbAkNwy4wE6z
- Compendium du jeu (Claude Doc) : https://claude.ai/artifact/NucHNcMwHQWnBZ5TSSiHJ6
- Données du jeu consultées le 26 octobre 2026 ; sources web détaillées dans jeu-sources.md.
