# Forces armées : types d'unités, artillerie, écarts avec FMG

Complément du SKILL.md d'`azgaars-militaire`. Sections 1 à 3 : à lire avant de créer ou modifier un type (`set_unit_type`), ou pour expliquer la puissance d'une unité. Section 4 : « répartir l'artillerie ». Section 5 : ce qui diffère de FMG.

## 1. Champs d'un type

Exemple : `set_unit_type({"name": "elephants", "icon": "🐘", "rural": 0.01, "urban": 0, "crew": 2, "attack": 3, "defense": 2.5, "speed": 6, "range": 0, "morale": 1, "type": "mounted", "separate": 0})` — remplace le type du même nom s'il existe ; un type donné à l'ancienne avec `power` seul est converti comme FMG le fait (caractéristiques du type par défaut de même genre, mises à l'échelle).

- `icon`, `name` ;
- `rural` et `urban` : part de la population levée, ≥ 0 ;
- `crew` : > 0, hommes par unité ;
- caractéristiques de combat de FMG 1.159, toutes ≥ 0 : `attack`, `defense`, `speed` (km/h en bataille), `range` (portée de tir en mètres, 0 au corps à corps), `morale` (1 = ordinaire, plus bas rompt plus tôt) ;
- `type` : melee, ranged, mounted, machinery, naval, armored, aviation, magical ou levies, d'après `references/wiki/Military-Forces.md` ;
- `separate` : 0 ou 1 (unités à part, comme une flotte) ;
- en option, les listes `koppen` (classes de Köppen où l'unité est levée, comme `["Cfb", "Dfb"]` ; remplace `biomes` depuis FMG 1.163), `states`, `cultures`, `religions`, `goods` (numéros des biens qui l'équipent).

Un champ inconnu ou invalide est refusé : FMG remplacerait en silence tous les types par ceux par défaut.

## 2. Puissance

Depuis FMG 1.159, elle n'est plus saisie mais calculée :

`(attack + defense) / 2 × √((speed + 4,3) / 8,6) × (1 + range / 680) × morale`

Elle fixe l'entretien et les forces d'un état ; `fmg_extract.py CARTE units` la donne (`power`).

Repères des types par défaut (attack/defense/speed/range/morale → puissance) : levées 0,5/0,5/4,3/0/0,5 → 0,25 ; infanterie 1/1/4,3/0/1 → 1 ; archers 1,1/0,42/4,3/160/0,8 → 0,75 ; cavalerie 1,5/1,4/12,6/0/1,2 → 2,44 ; artillerie 16/3,1/1,8/380/0,8 → 10 ; flotte 46/31,2/3,1/270/1 → 50.

Le `type` décide du comportement dans le simulateur : cavalier (mounted, aviation), tireur (ranged, ou toute unité avec une portée), engin (machinery, naval), ligne (le reste) — voir `azgaars-bataille`.

## 3. Quand les nouveaux réglages s'appliquent

Les nouveaux réglages de types (rural, urban, crew, caractéristiques, goods…) ne valent que pour les régiments créés ensuite ou après un relevé des troupes dans FMG.

Depuis FMG 1.158, valider l'éditeur des types d'unités **ne régénère plus les armées** : un type renommé garde ses troupes, un type retiré perd les siennes, et un dialogue propose *Update* (relève à nouveau les types changés, les troupes rejoignant le régiment le plus proche), *Regenerate* (tout recréer) ou *Keep* (rien jusqu'au prochain recalcul).

Le plugin fait la partie sans relevé : `set_unit_type`, `rename_unit_type` et `remove_unit_type` ne touchent ni aux effectifs ni aux régiments, sauf que les régiments restés sur l'icône par défaut de leur type principal suivent sa nouvelle icône, comme dans FMG. Pour relever les troupes à partir des nouveaux réglages, ouvre la carte dans FMG (*Update* ou *Regenerate*).

## 4. Répartir l'artillerie

« Répartir l'artillerie de X » (batteries sous les formations de combat, le reste en réserve) : suis `../azgaars-note/references/repartition-artillerie.md`. Les totaux de canons et la taille des batteries ne changent pas ; la réserve est un nouveau régiment FMG (`add_regiment`, type `artillerie`), et les formations d'origine perdent les canons correspondants (`set_regiment_units`). Ne lève la réserve qu'après validation de Florian, et montre d'abord le résultat en `--dry-run`.

## 5. Ce qui diffère de FMG

- Un régiment levé ici est posé **sur le lieu connu choisi**, pas au centre exact de sa cellule comme dans FMG : sans effet sur les combats ni sur l'économie.
- FMG écrit à un régiment levé ou scindé une **note d'historique inventée au hasard** ; ici, seule la note donnée est écrite. Propose-en une à Florian s'il veut de l'historique.
