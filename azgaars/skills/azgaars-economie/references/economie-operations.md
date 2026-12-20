# Opérations de l'économie : détails et cas rares

Complément du SKILL.md d'`azgaars-economie` (sections 2 et 4). Le tableau « demande → opération » reste dans le SKILL.md ; ici, les détails à lire quand la demande les touche.

## 1. Tarifs et embargos (`set_tariffs`)

`set_tariffs(état, [{"states": "all", "goods": [12], "rate": 0.2}, {"states": [5], "goods": "all", "rate": "embargo"}])` — taux de 0 à 10 ; remplace toutes les règles ; un état ou un bien inconnu est retiré en silence, comme dans FMG.

**Depuis FMG 1.158**, c'est l'état de la *ville* qui importe qui compte, pas celui de son marché : une ville frontalière dont le marché est centré dans un autre état importe donc chez elle, et un embargo de l'un ou l'autre état coupe tout échange avec les marchés de l'autre, le marché propre de la ville compris.

## 2. Ajouter un bien (`add_good`)

Exemple complet :

```
add_good({"name": "Malepierre", "icon": "goods-clay", "color": "#62ff57", "value": 4, "carriage": 0.4, "unit": "Conteneur", "tags": ["dangereux"], "demandCoverage": {"construction": 0.1}})
```

Rend son numéro. Un nouveau bien prend le numéro suivant le dernier bien, en sautant ceux qu'un type d'unité équipe encore.

Besoins (`demandCoverage`) : food, utilities, construction, military, luxury. Multiplicateurs par `cultureType`, `culture`, `state`, `religion`, `koppen` (classe de Köppen, FMG 1.163), `zone`.

## 3. Règles de production (`set_good_production`)

```
set_good_production(bien, {"deposits": [1, 3], "depositYield": 2, "koppenOutput": {"Cfb": 0.05}, "multipliers": {"cultureType": {"Highland": 2}}, "demandCoverage": {"luxury": 1}, "recipes": [{"1": 2}], "clustering": 0.8})
```

- Une clé à `null` est retirée.
- `koppenOutput` (FMG 1.163, remplace `biomeOutput`) : unités qu'un point de population rurale produit par jour, par classe de Köppen de la cellule.
- `clustering` (FMG 1.159, de 0 à 1, absent = 0,5) : chance qu'un gisement tombe à côté du précédent du même bien (0 les disperse, 1 les groupe en une tache) ; pris en compte au prochain placement des gisements dans FMG.
- `depositYield` (FMG 1.158, ≥ 0, absent = 1) multiplie ce que donne chaque gisement du bien : 0,1 pour un dixième, 4 pour quatre fois ; `add_good` l'accepte aussi (gardé seulement avec une distribution et s'il diffère de 1).
- Le nom du bien par défaut « Harnesses » est devenu « Tack » dans FMG 1.158, mais une carte existante garde le sien.

## 4. Distribution d'un bien (champ `distribution` d'`add_good`)

Où ses gisements apparaissent. C'est une expression que FMG **exécute**. Elle n'est acceptée qu'avec les fonctions de FMG (`random`, `nth`, `minPop`, `maxPop` (FMG 1.159 : population rurale de la cellule au moins, au plus), `minHabitability`, `habitability`, `elevation`, `koppen`, `minHeight`, `maxHeight`, `minTemp`, `maxTemp`, `minPrec`, `maxPrec` (FMG 1.163 : mm de pluie par an), `shore`, `type`, `river`), des nombres, des textes entre guillemets, `&&`, `||`, `!` et des parenthèses, par exemple `koppen("Cfb", "D") && random(30)`. Détail de chaque fonction : `references/wiki/Economy.md`, « Deposits and distributions ».

`koppen(…)` prend des classes (`"Cfb"`) ou des groupes (`"BW"` les déserts, `"C"` tout le tempéré), entre guillemets. FMG a traduit ainsi les biomes par défaut en ouvrant une ancienne carte :

| Biome | Classes de Köppen |
|---|---|
| 1 Hot desert | BWh |
| 2 Cold desert | BWk |
| 3 Savanna | Aw, BSh |
| 4 Grassland | BSk |
| 5 Tropical seasonal forest | Am, Aw, Cwa |
| 6 Temperate deciduous forest | Csa, Csb, Cwb, Cfa, Cfb, Dsa, Dsb, Dwa, Dwb, Dfa, Dfb |
| 7 Tropical rainforest | Af, Am |
| 8 Temperate rainforest | Cfb, Cfc |
| 9 Taiga | Csc, Cwc, Cfc, Dsc, Dsd, Dwc, Dwd, Dfc, Dfd |
| 10 Tundra | ET |
| 11 Glacier | EF |
| 12 Wetland | aucune : tiré des pluies et de l'altitude (`minPrec`, `maxHeight`) |

## 5. Pièges rares

- Un gisement posé ici ne rend pas le bien visible sur le calque des biens : dans FMG, coche-le dans l'éditeur des biens si Florian veut le voir.

## 6. Champs des finances d'un état

Les finances détaillées d'un état sont dans `block:states` (`fmg_extract.py CARTE block:states`), champ `economy` : `salesTax`, `pollTax`, `marketFee`, `budget`, `tariffs`, `adjustments`, et les sorties `collected`, `spent`, `pocketed`, `treasury`.
