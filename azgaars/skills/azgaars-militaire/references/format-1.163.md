# Format des sauvegardes `.map` — FMG 1.163.0

Référence : Azgaar's Fantasy Map Generator au commit `6724489453d619e035779b131d612e0676ac5eb4` (étiquette `v1.163.0`, 2026-12-19). La table des blocs (section 2) cite ce commit. Les renvois `fichier:ligne` des sections 4 à 7 désignent, sauf mention contraire, le code de la 1.159.0 : les fonctions citées gardent leur nom, leur ligne a pu bouger. Les exemples viennent de cartes générées (Nucaland, Cercy, Solevoli) et d'Aganland.

Hiérarchie des sources : code de FMG > wiki > changelog > mémoire.

## 0 ter. Ce qui change en 1.164.0 (prime sur la suite de ce fichier)

Commit FMG `2d77578cf10b91b6abd47253885c4448afc5dca3` (étiquette `v1.164.0`).

- Bloc 5 (image SVG) : toujours vide. Le nombre de blocs (57) ne change pas.
- Calque `debug` renommé `controls` (calque permanent).
- 1.163.2 : courbe de côte (`coastline.curve`) dans les réglages et les traits géographiques.
- Biens : `biome` de retour dans `multipliers` et dans `distribution` (`biome(…)`) ; `biomeOutput` reste abandonné.
- Une carte 1.163 est une ancienne carte : lue par conversion (`legacy.py`), jamais écrite.

## 0. Ce qui change entre la 1.159.0 et la 1.163.0

**Le format change, à nombre de blocs égal (57)** : les **biomes** (bloc 3) et les **bases de noms** (bloc 31) sont maintenant dans les réglages (bloc 1, `biomes` et `nameBases`) ; leurs anciens blocs sont vides. Le climat est refait, et ce qui dépendait d'un numéro de biome dépend d'une **classe de Köppen** (« Cfb », « BWh »…). Migrations : `src/services/migrations/map-update.ts` et `options-update.ts`, qui remplacent `auto-update.ts`.

| Sujet | Depuis | Changement | Effet sur le plugin |
|---|---|---|---|
| Biomes | 1.163.0 | `settings.biomes` ; champs nouveaux `types` (`water`, `desert`, `forest`, `wetland`, `ice`, `nomadic`) et `rules` (climats, altitude, température, pluie qui donnent ce biome à la génération). La mer se reconnaît au type `water`, plus au numéro 0 | `entities.biomes(m)`, famille `biomes` de `fmg_extract.py` ; « terrestre » = biome sans le type `water` |
| Bases de noms | 1.160.0 | `settings.nameBases` ne garde que les bases ajoutées ou modifiées ; les autres sont fournies avec FMG. `culture.base` est un **identifiant** (`"french"`), plus un numéro | `entities.name_bases(m)`, famille `name_bases` ; `set_culture_base(culture, "french")` |
| Noms porteurs de sens (« Semantic names ») | 1.160.0 | champ facultatif `meaning` sur villes, états, provinces, rivières et éléments géographiques : ce que le nom veut dire (`pattern`, `tokens`, `origin` = base) ; réglage `settings.names.mode` (`semantic`, `chain`, `pick`). Renommer à la main fait un nom propre : `{"pattern":"proper","tokens":["~Nom"],"origin":base}` | `rename` pose ce sens comme FMG |
| Nom complet d'un état | 1.160.0 | un état dont le nom contient déjà sa forme (« Nugas Ulus ») garde ce nom ; un même nom donne toujours le même adjectif (tirage propre au nom) | `state_full_name`, `get_adjective` portés à l'identique, tirage compris |
| Types d'unités, groupes de villes | 1.163.0 | liste `biomes` → `koppen` (codes de classes) | `set_unit_type` accepte `koppen`, refuse `biomes` |
| Groupe d'une ville | 1.163.0 | un groupe peut dépendre du climat de la cellule, que FMG calcule mois par mois et n'enregistre pas | `set_capital` et tout recalcul de groupe sont **refusés** quand le groupe dépend du climat |
| Biens | 1.163.0 | `biomeOutput` → `koppenOutput` ; multiplicateur `biome` → `koppen` ; distribution : `biome(…)` → `koppen("Cfb", "D")`, et `minPrec(mm)`, `maxPrec(mm)` en plus | `set_good_production`, `add_good`, `check_distribution` ; les anciennes écritures sont refusées avec l'équivalent |
| Histoire | 1.162.0 | une guerre, une alliance ou une vassalité peut être ajoutée en cours, finie, rouverte ou changée de camp à la main, sans effet sur la diplomatie ; un début déplacé après la fin entraîne la fin | `add_event`, `update_event` |
| Entretien d'un état | 1.162.0 | `state.upkeep` (0 à 1), réglé par l'utilisateur, l'emporte sur le calcul | lu (`upkeepSet`) et pris en compte dans les forces ; pas d'opération pour le régler |
| Zones | 1.162.0 | `impassable: true` : les routes contournent la zone | lu ; pas d'opération |
| Climat et calendrier | 1.163.0 | `climate.winds` : vents par latitude (`{latitude, direction}`) ; `monsoons`, `gyres`, `anomalies` ; `lore.calendar.month` et `day` | lus dans `block:settings` |
| Calques | 1.163.0 | `koppen`, `winds`, `currents` en plus | acceptés par `set_active_layers` (la liste vient de la carte) |
| Réparations au chargement | 1.163.0 | les cellules d'une rivière qui ne lui sont pas rattachées le deviennent | `REPAIR_RIVER_CELLS` (avertissement) |

### Anciennes versions : ce que la lib sait lire

Un bloc ajouté l'a toujours été **à la fin** : un numéro garde son sens d'une version à l'autre. Nombre de blocs : **39** en 1.108, **46** en 1.134, **53** en 1.152, **56** en 1.157 et 1.158, **57** depuis la 1.159.

Une carte de la **1.108 à la 1.162** se lit à travers une conversion **en mémoire** (`lib/fmg/legacy.py`), qui porte les migrations déterministes de FMG : `m.get("…")` rend la forme actuelle, `m.raw_block(n)` les octets du fichier, `m.converted` vaut vrai et `m.conversion_remarks` dit ce qui manque. Elle reste **en lecture seule** : pour l'éditer, l'ouvrir dans FMG puis la ré-enregistrer. Avant la 1.108, seul le diagnostic répond.

| Donnée ancienne | Jusqu'à | Conversion |
|---|---|---|
| Réglages en texte séparé par des barres, options en JSON au 20ᵉ champ ; coordonnées au bloc 2 | 1.151 | `settings` |
| Biens au bloc 41 ; effectifs des régiments **en hommes** ; taxes et trésor directement sur l'état ; échanges un par un | 1.156 | `settings.goods` ; points ; `state.economy` ; échanges sommés |
| Notes au bloc 4 (`{id, name, legend}`) | 1.151 | sur l'entité décrite |
| Biomes en texte (couleurs, habitabilité, noms) | 1.138 | liste de biomes |
| Groupe de chaque ville écrit seulement dans le dessin | 1.108 | `burg.group` |
| Règles de mesure en texte au bloc 33 | 1.137 | bloc 46 |
| `campaigns` des états, chronique sur `states[0].diplomacy` | 1.158 | événements (guerres connues et « Relations history ») |

Ne sont **pas** convertis, et sont annoncés absents : ce que FMG calcule, tire au hasard ou invente pour une ancienne carte (économie avant la 1.124, développement, budgets, dates des conflits sans date), et ce qui n'était que dans le dessin (étiquettes libres avant la 1.140, calques avant la 1.144, légendes avant la 1.156, glace avant la 1.111).

## 0 bis. Ce qui avait changé entre la 1.158.0 et la 1.159.0

**Le format change** : un **57ᵉ bloc** (n° 56, `events`) contient l'histoire de la carte, la **Chronique**. Un palier de migration (`auto-update.ts:2324`, `migrateHistory`) convertit à l'ouverture d'une carte ancienne les `campaigns` des états et la chronique des relations (`states[0].diplomacy`) en événements, puis les supprime. Deux cartes enregistrées en 1.159.0 se relisent à l'octet par la lib, et les éditions de l'histoire ont été comparées à l'octet avec le code de FMG lui-même (voir `constats.md`).

| Sujet | Changement | Effet sur le plugin |
|---|---|---|
| Histoire (Chronique) | Bloc 56 : liste d'événements datés (`war`, `battle`, `alliance`, `vassalage`, `custom`), voir 5 « Histoire ». Remplace la chronique des relations et les `campaigns` des états | module `fmg.events` : lecture, `add_event`, `update_event`, `remove_event`, `set_event_note` ; famille `events` de `fmg_extract.py` ; `set_chronicle_entry` retiré |
| Diplomatie | `States.setRelation` n'écrit plus de ligne de chronique : une guerre, une alliance ou une vassalité **en cours suit la relation** (`Events.followRelations`) : passer deux états à `Enemy` ouvre une guerre datée de l'année courante, les en sortir la finit ; défaire le jour même retire l'événement généré | `set_relation` porte `followRelations` (comparé à l'octet avec FMG) |
| Actes générés | `Burgs.setCapital`, la cession et l'indépendance d'une province, la fusion d'états s'inscrivent dans l'histoire (`Events.logAct`) | `set_capital` inscrit l'acte « X moves its capital to Y » ; les autres actes ne sont pas des opérations de la lib |
| Types d'unités | `power` disparaît : chaque type a `attack`, `defense`, `speed` (km/h), `range` (m, 0 au corps à corps) et `morale`. La puissance (entretien, forces d'un état) se calcule : `(attack + defense) / 2 × √((speed + 4,3) / 8,6) × (1 + range / 680) × morale` (`getUnitPower`, `military-units.ts:10`). Un type ancien est converti au chargement en gardant sa puissance (`upgradeLegacyMilitaryUnit`) | `unit_power`, `set_unit_type` (champs nouveaux ; un `power` seul est converti comme FMG) ; emblème par défaut d'un régiment = type qui pèse le plus en troupes × puissance |
| Régiments et batailles | Une bataille jouée garde ses régiments (`regiments: [{state, i}]`) ; dissoudre un régiment l'en retire (`dropRegiments`), le rattacher les transmet (`moveRegiments`). `split` arrondit la position du nouveau régiment au centième | `remove_regiment`, `attach_regiment`, `split_regiment` portés |
| Simulateur de bataille | Batailles animées sur le terrain de la carte, bataillons, généraux, tactiques, météo, jour et nuit, ordres, rediffusion ; ses réglages sont dans le navigateur, pas dans le fichier. L'entretien ne pèse plus qu'en racine carrée sur la puissance au combat | skill `azgaars-bataille` |
| Biens | Option `clustering` d'un bien (0 à 1, absent = 0,5 : chance qu'un gisement tombe à côté du précédent) ; fonctions de distribution `minPop(n)`, `maxPop(n)` | `set_good_production`, `add_good`, `check_distribution` |
| Réparations au chargement | Points d'une rivière qui ne suivent pas ses cellules retirés ; liaisons de route depuis ou vers une cellule absente retirées ; histoire réparée (numéros, liens vers un événement ou un régiment absent, bataille recalée sur sa cellule) | voir 7.1 |
| Guerres et régiments | 30 % des régiments d'un état en guerre restent à leur base à la génération | rien à porter |


## 1. Structure du fichier

- Le fichier est du texte UTF-8, **57 blocs séparés par `\r\n`** (CRLF), sans CRLF final (moins avant la 1.159.0 : voir « Anciennes versions »).
- Seul le bloc 5 (SVG) contient des sauts de ligne, et ce sont des `\n` simples. **Toujours lire en binaire et découper sur `b"\r\n"`** : un découpage sur `\n` ou une lecture en mode texte casse le fichier.
- FMG accepte aussi le même contenu compressé en gzip, ou encodé en base64 quand les 10 premiers caractères ne contiennent pas `|` (`load.ts:209-229`).
- FMG refuse un fichier de moins de 10 blocs, une version antérieure à 0.70.0 et une version plus récente que la sienne. Une version plus ancienne que la sienne passe par ses migrations (`src/services/migrations/`).

### En-tête (bloc 0)

```
1.163.0|File can be loaded in azgaar.github.io/Fantasy-Map-Generator|2026-12-20|563328767|1920|911|1794528346771
```

Version, licence, date, seed, largeur, hauteur, identifiant de carte (horodatage de création). La date est écrite **sans zéros de remplissage** : « 2026-1-5 » est possible. FMG réécrit l'en-tête à chaque sauvegarde ; la lib n'y touche jamais.

## 2. Les 57 blocs

Cette table est produite par `lib/fmg/layout.py`. `python cli/fmg_layout_check.py` la compare au code de FMG.

<!-- table-des-blocs:debut -->
| Bloc | Nom | Contenu | Forme | Catégorie | Écriture | Source |
|---|---|---|---|---|---|---|
| 0 | `header` | version\|licence\|date\|seed\|largeur\|hauteur\|identifiant de carte | text | en-tête | non | save.ts:148, load.ts:207 |
| 1 | `settings` | réglages de la carte : unités, climat, biomes, bases de noms, biens, types d'unités militaires, ères, groupes de villes… | json | primaire | oui | save.ts:149, load.ts:281 |
| 2 | `legacy_coordinates` | anciennes coordonnées, désormais dans settings.geography.coordinates | empty | obsolète | non | save.ts:150, jamais relu |
| 3 | `legacy_biomes` | anciens biomes, désormais settings.biomes (FMG 1.163.0) ; voir entities.biomes | empty | obsolète | non | save.ts:151, jamais relu |
| 4 | `legacy_notes` | anciennes notes, désormais portées par chaque entité (champ note) | empty | obsolète | non | save.ts:152, jamais relu |
| 5 | `svg` | image SVG : FMG l'écrit encore mais ne la relit pas, et annonce sa suppression | svg | vestige | non | save.ts:153, jamais relu |
| 6 | `grid` | grille : spacing, cellsX, cellsY, boundary, points, features | json | géométrie | non | save.ts:154, load.ts:306 |
| 7 | `grid_h` | hauteur | csv u8, par cellule (grid) | géométrie | non | save.ts:155, load.ts:310 |
| 8 | `grid_prec` | précipitations | csv u8, par cellule (grid) | géométrie | non | save.ts:156, load.ts:311 |
| 9 | `grid_f` | élément géographique de la grille | csv u16, par cellule (grid) | géométrie | non | save.ts:157, load.ts:312 |
| 10 | `grid_t` | distance à la côte | csv i8, par cellule (grid) | géométrie | non | save.ts:158, load.ts:313 |
| 11 | `grid_temp` | température | csv i8, par cellule (grid) | géométrie | non | save.ts:159, load.ts:314 |
| 12 | `features` | éléments géographiques : océans, îles, lacs | json | géométrie | non | save.ts:160, load.ts:317 |
| 13 | `cultures` | cultures | json | primaire | oui | save.ts:161, load.ts:318 |
| 14 | `states` | états, avec leurs régiments (military) et leur économie ; depuis la 1.159.0, l'état 0 n'a plus de chronique | json | mixte | oui | save.ts:162, load.ts:319 |
| 15 | `burgs` | villes | json | mixte | oui | save.ts:163, load.ts:320 |
| 16 | `cell_biome` | biome | csv u8, par cellule (pack) | géométrie | non | save.ts:164, load.ts:327 |
| 17 | `cell_burg` | ville de la cellule : index inverse de burgs[].cell | csv u16, par cellule (pack) | index dérivé | entretien seulement | save.ts:165, load.ts:328 |
| 18 | `cell_conf` | confluence | csv u16, par cellule (pack) | géométrie | non | save.ts:166, load.ts:329 |
| 19 | `cell_culture` | culture | csv u16, par cellule (pack) | géométrie (peinture) | entretien seulement | save.ts:167, load.ts:330 |
| 20 | `cell_fl` | débit | csv u16, par cellule (pack) | géométrie | non | save.ts:168, load.ts:331 |
| 21 | `cell_pop` | population rurale, en points, arrondie à 4 décimales | csv f32, par cellule (pack) | géométrie | non | save.ts:169, load.ts:332 |
| 22 | `cell_r` | rivière | csv u16, par cellule (pack) | géométrie | non | save.ts:170, load.ts:333 |
| 23 | `legacy_cell_road` | ancien pack.cells.road | empty | obsolète | non | save.ts:171, jamais relu |
| 24 | `cell_s` | attrait de la cellule | csv i16, par cellule (pack) | géométrie | non | save.ts:172, load.ts:335 |
| 25 | `cell_state` | état | csv u16, par cellule (pack) | géométrie (peinture) | entretien seulement | save.ts:173, load.ts:336 |
| 26 | `cell_religion` | religion | csv u16, par cellule (pack) | géométrie (peinture) | entretien seulement | save.ts:174, load.ts:337 |
| 27 | `cell_province` | province | csv u16, par cellule (pack) | géométrie (peinture) | entretien seulement | save.ts:175, load.ts:338 |
| 28 | `legacy_cell_crossroad` | ancien pack.cells.crossroad | empty | obsolète | non | save.ts:176, jamais relu |
| 29 | `religions` | religions | json | primaire | oui | save.ts:177, load.ts:321 |
| 30 | `provinces` | provinces | json | primaire | oui | save.ts:178, load.ts:322 |
| 31 | `legacy_name_bases` | anciennes bases de noms, désormais settings.nameBases (FMG 1.160.0) ; voir entities.name_bases | empty | obsolète | non | save.ts:179, jamais relu |
| 32 | `rivers` | rivières | json | géométrie | non | save.ts:180, load.ts:323 |
| 33 | `legacy_rulers` | anciennes règles, désormais measurers | empty | obsolète | non | save.ts:181, jamais relu |
| 34 | `fonts` | polices utilisées : recalculées à chaque sauvegarde à partir des styles et des notes | json | dérivé | non | save.ts:182, load.ts:291 |
| 35 | `markers` | marqueurs | json | primaire | oui | save.ts:183, load.ts:324 |
| 36 | `cell_routes` | liaisons cellule → cellule → route | json | dérivé | non | save.ts:184, load.ts:341 |
| 37 | `routes` | routes | json | géométrie | non | save.ts:185, load.ts:325 |
| 38 | `zones` | zones, dont les rebelles ; les cellules sont de la géométrie | json | mixte | oui | save.ts:186, load.ts:326 |
| 39 | `ice` | glace | json | géométrie | non | save.ts:187, load.ts:342 |
| 40 | `cell_good` | gisement de bien ; en v1, seulement l'ajout ponctuel d'un gisement | csv u16, par cellule (pack) | primaire | oui | save.ts:188, load.ts:343 |
| 41 | `legacy_goods` | anciens biens, désormais settings.goods | empty | obsolète | non | save.ts:189, jamais relu |
| 42 | `markets` | marchés | json | mixte | oui | save.ts:190, load.ts:345 |
| 43 | `deals` | échanges : [ville, marché, bien, type, unités, prix, taxe, tarif, transport] | json | dérivé | entretien seulement | save.ts:191, load.ts:346 |
| 44 | `cell_market` | marché de la cellule | csv u16, par cellule (pack) | dérivé | non | save.ts:192, load.ts:347 |
| 45 | `legacy_custom_icons` | anciennes icônes, désormais settings.customIcons | empty | obsolète | non | save.ts:193, jamais relu |
| 46 | `measurers` | règles de mesure | json | primaire | oui | save.ts:194, load.ts:350 |
| 47 | `added_labels` | étiquettes ajoutées à la main ; celles des entités sont dans state.label et burg.label | json | primaire | oui | save.ts:195, load.ts:351 |
| 48 | `styles` | styles ; lecture seule en v1 | json | primaire | non | save.ts:196, load.ts:363 |
| 49 | `relief` | icônes de relief | json | géométrie | non | save.ts:197, load.ts:352 |
| 50 | `layers` | calques : order et active | json | primaire | oui | save.ts:198, load.ts:369 |
| 51 | `graph_override` | sommets déplacés à la main | json | géométrie | non | save.ts:199, load.ts:370 |
| 52 | `journeys` | voyages ; les segments et leurs points sont de la géométrie | json | mixte | oui | save.ts:200, load.ts:353 |
| 53 | `legends` | légendes | json | primaire | oui | save.ts:201, load.ts:354 |
| 54 | `cell_prosperity` | prospérité | csv u8, par cellule (pack) | dérivé | non | save.ts:202, load.ts:348 |
| 55 | `cell_development` | développement ; entretien seulement : remis à 0 quand une ville supprimée laisse sa cellule vide | csv u8, par cellule (pack) | primaire | entretien seulement | save.ts:203, load.ts:349 |
| 56 | `events` | histoire de la carte (Chronique) : guerres, batailles, alliances, vassalités, événements libres ; FMG 1.159.0 | json | primaire | oui | save.ts:204, load.ts:355 |
<!-- table-des-blocs:fin -->

### Catégories

| Catégorie | Sens | Ce que fait la lib |
|---|---|---|
| en-tête | Réécrit par FMG à chaque sauvegarde | Ne le modifie jamais |
| primaire | Donnée saisie, ou générée une fois | L'édite par son API, sauf mention « lecture seule en v1 » |
| mixte | Entrées éditables et sous-champs recalculés par FMG | Édite les entrées, protège les sous-champs dérivés |
| dérivé | Recalculé par FMG (économie, routes par cellule, polices) | Ne l'édite jamais |
| index dérivé | Index inverse d'un autre bloc | Le tient à jour elle-même |
| géométrie | Forme du monde | Lecture seule |
| géométrie (peinture) | Appartenance des cellules à un état, une culture… | Lecture seule, sauf la remise à 0 des références à une entité supprimée |
| vestige | Encore écrit, jamais relu | Recopie ses octets tels quels |
| obsolète | Toujours vide | Le laisse vide |

**Entretien seulement** (blocs 17, 19, 25, 26, 27, 43 et 55) : lors d'une suppression, la lib remet à 0 les références à l'entité supprimée, retire ses échanges du bloc 43, ou remet à 0 le développement d'une cellule que plus personne n'habite (bloc 55, `Development.vacate`), exactement comme les fonctions `remove` de FMG. Aucune autre écriture.

### Ce que le fichier ne contient pas

FMG reconstruit le graphe des cellules au chargement (`load.ts:307-317`). **Ne sont pas sauvegardés** : la position des cellules, leurs voisins, leur hauteur, l'élément géographique de chaque cellule du graphe « pack », les sommets. Conséquences :
- on ne peut pas calculer hors de FMG quelle cellule contient un point (x, y) ;
- on ne peut pas savoir si une cellule est terrestre autrement que par son biome (bloc 16 ; un biome de `types` `water` est de l'eau), ni connaître son climat mois par mois, donc sa classe de Köppen ;
- le champ `feature` d'une ville ne peut pas être recalculé.

Le SVG (bloc 5) n'est **jamais relu** : FMG redessine la carte entière à partir des données (`load.ts:304`). Un texte périmé dans le SVG est sans effet.

### Deux tailles de tableaux par cellule

Les blocs 7 à 11 ont un nombre par cellule de la **grille** d'origine (10 005 sur Solevoli). Les blocs 16 et suivants ont un nombre par cellule du graphe **pack** (8 710 sur Solevoli). FMG les relit dans des tableaux typés : une valeur hors plage reboucle en silence (300 dans un `u8` devient 44).

## 3. Sous-champs dérivés des blocs mixtes

FMG recalcule ces champs. La lib les lit, mais ne les écrit pas librement.

| Bloc | Champs | Origine |
|---|---|---|
| 14 états | `cells`, `area`, `burgs`, `rural`, `urban`, `neighbors` | Statistiques (`States.collectStatistics`) |
| 14 états | `pole` | Position de l'étiquette, tirée de la géométrie |
| 14 états | `economy.collected`, `economy.spent`, `economy.pocketed`, `economy.treasury` | Sorties de l'économie |
| 15 villes | `product`, `production`, `treasury`, `pollTaxPaid` | Sorties de l'économie |
| 15 villes | `state`, `feature`, `port` | Découlent de la cellule (état de la cellule, élément géographique, plan d'eau voisin) |
| 15 villes | `plaza` | Lié aux marchés : un centre de marché garde sa plaza |
| 15 villes | `group` | Tiré des règles de `settings.burgs.groups`, sauf choix explicite |
| 30 provinces | `pole`, `area`, `rural`, `urban`, `burgs` | Géométrie et statistiques de l'éditeur |
| 13 cultures, 29 religions | `cells`, `area`, `rural`, `urban` | Statistiques des éditeurs |
| 1 réglages | `biomes[].cells`, `area`, `rural`, `urban` | Retirés au chargement d'une ancienne carte s'ils existent |
| 42 marchés | `goods` (stocks et prix), `feePaid`, `rural` | Sorties de l'économie |
| 38 zones | `cells` | Géométrie |
| 52 voyages | `segments` | Géométrie (tracé) |

## 4. Unités

- **Population d'une ville** : `population` est en points. Habitants = points × `settings.units.population.scale` × `settings.units.population.urbanization.rate`. FMG arrondit les points à 4 décimales (`burgs-generator.ts:971-977`). Sur Solevoli : 12 points × 1 000 × 1 = 12 000 habitants.
- **Population rurale** (bloc 21) : en points aussi, sans le facteur d'urbanisation.
- **Régiments** : `a` (total) et `u` (par type d'unité) sont en **points de population** depuis la 1.157.0 (`auto-update.ts:2180-2188`), arrondis à 3 décimales ; `a` est la somme de `u`. Effectif = points × `settings.units.population.scale`. Sur Solevoli : `"levies": 5.06` vaut 5 060 hommes.
- L'échelle change d'une carte à l'autre (1 000 sur les cartes neuves, 10 000 sur une carte plus ancienne) : **toujours la lire dans les réglages**.
- **Économie** : tout est par jour, dans la monnaie de `settings.units.money.unit`.

## 5. Schémas des entités

Dans chaque tableau d'entités, **l'élément 0 est réservé** et sa forme varie : `0` dans les cartes neuves pour les villes et les provinces, mais `{"tags":[]}` pour les villes d'une carte migrée. Ne jamais le lire comme une entité. Une entité supprimée reste dans le tableau avec `removed: true` : les index ne bougent pas.

Certains tableaux ne sont **pas indexés par `i`** : marqueurs, rivières, routes, zones, marchés, voyages. On cherche par `i`, jamais par position.

### Ville (bloc 15, type `Burg`, `burgs-generator.ts:33`)

```json
{"cell":7498,"x":689.47,"y":801.31,"i":935,"state":17,"culture":7,"name":"Ville nouvelle","feature":1,
 "capital":1,"tags":["test1"],"population":12,"type":"Lake","coa":{…},"citadel":1,"walls":1,"shanty":1,
 "temple":1,"group":"capital","pollTaxPaid":0.24,"treasury":18.75,"product":38.66,"production":[…],
 "plaza":1,"note":"<p>…</p>","adjustments":[{"name":"Sousous","value":20}]}
```

| Champ | Sens |
|---|---|
| `cell`, `x`, `y` | Cellule et position. La cellule doit être celle qui contient le point, être terrestre, et n'appartenir qu'à cette ville |
| `state`, `culture` | État (celui de la cellule) et culture |
| `capital` | 1 pour la capitale de son état, sinon 0 |
| `port` | Identifiant du plan d'eau sur lequel la ville est un port ; absent ou 0 sinon |
| `population` | En points (voir Unités) |
| `type` | Type de culture géographique : `Generic`, `River`, `Lake`, `Naval`, `Nomadic`, `Hunting`, `Highland` |
| `citadel`, `walls`, `plaza`, `shanty`, `temple` | Bâtiments, 0 ou 1 |
| `group` | Groupe d'affichage (`capital`, `city`, `town`…), défini dans `settings.burgs.groups` |
| `coa` | Blason |
| `note` | Note en HTML |
| `tags` | Étiquettes libres |
| `adjustments` | Lignes nommées de revenu ou de coût par jour : `[{name, value}]`. Entrée de l'économie, conservée par la régénération |
| `lock`, `removed`, `link`, `label` | Verrou, suppression, lien vers un plan de ville, étiquette personnalisée |
| `product`, `production`, `treasury`, `pollTaxPaid` | Sorties de l'économie |

### État (bloc 14, type `State`, `states-generator.ts:35`)

Clés d'un état vivant : `i`, `name`, `fullName`, `form`, `formName`, `type`, `color`, `culture`, `capital` (identifiant de ville), `center` (cellule de la capitale), `expansionism`, `coa`, `tags`, `diplomacy`, `provinces`, `military`, `alert`, `economy`, plus les sous-champs dérivés de la section 3. Facultatifs : `note`, `label`, `lock`, `removed`.

**Diplomatie** : `states[i].diplomacy[j]` est la relation de l'état `i` envers l'état `j` ; `"x"` pour lui-même et pour l'état 0. Relations : `Ally`, `Friendly`, `Neutral`, `Suspicion`, `Enemy`, `Unknown`, `Rival`, `Vassal`, `Suzerain` (liste complète dans `src/data/diplomacy.ts:15`). La relation inverse est identique, sauf `Vassal` ↔ `Suzerain` (`diplomacy.ts:84`).

**Chronique** : jusqu'à la 1.158.0, `states[0].diplomacy` portait la chronique (listes de phrases) et chaque état ses `campaigns`. Depuis la 1.159.0, l'état 0 n'a plus de `diplomacy`, les états plus de `campaigns`, et l'histoire est le bloc 56 (ci-dessous). L'ancienne chronique d'une carte migrée devient un événement libre nommé « Relations history ».

**Économie** (`StateFinance`, `states-generator.ts:72`) :

```json
{"salesTax":0.06,"pollTax":0.03,"marketFee":60,"adjustments":[],
 "budget":{"court":20,"administration":13,"infrastructure":10,"military":70,"corruption":17},
 "collected":18.91,"spent":{"court":3.15,"administration":2.01,"infrastructure":1.57,"military":11},
 "pocketed":3.55,"treasury":-2.37,
 "tariffs":[{"states":"all","goods":"all","rate":0.05},{"states":[2,9],"goods":"all","rate":0},
            {"states":[3,6],"goods":"all","rate":"embargo"}]}
```

Entrées : `salesTax`, `pollTax`, `marketFee`, `adjustments`, `budget` (pourcentages entiers, peuvent dépasser 100 au total), `tariffs`. Sorties : `collected`, `spent`, `pocketed`, `treasury`.

### Régiment (dans `states[i].military[]`, type `Regiment`, `military-generator.ts:14`)

```json
{"i":0,"a":6.92,"cell":1439,"x":338.85,"y":116.51,"bx":350.01,"by":128.28,
 "u":{"levies":5.06,"cavalry":0.177,"infantry":0.682,"artillery":0.063,"archers":0.938},
 "n":0,"name":"1st (Bineters) Regiment","icon":"glyph-1fa93","state":1,"tags":[],"note":"…"}
```

`i` est unique dans l'état. `a` et `u` sont en points (voir Unités). `x`, `y` : position ; `bx`, `by` : position de base ; `cell` : une cellule valide. `n` : 1 pour une flotte. Chaque clé de `u` est le `name` d'un type d'unité de `settings.military.units`. La note est du texte avec des `\r\n` à l'intérieur de la chaîne JSON, sans danger puisque la chaîne est échappée.

### Histoire (bloc 56, type `MapEvent`, `src/model/story/events.ts:13`) — FMG 1.159.0

Liste d'événements **rangés par date de début** (à date égale, dans l'ordre d'ajout). `i` est unique, attribué comme le plus grand + 1 ; on cherche par `i`, jamais par position.

```json
{"type":"war","name":"Fiupia-Castefian War","start":"532","attackers":[21,18],"defenders":[6,2,7],"tags":["war"],"auto":true,"i":17}
{"type":"vassalage","name":"Pesey under Castefia","start":"508","suzerain":6,"vassal":8,"tags":["vassalage"],"auto":true,"i":20}
{"type":"custom","name":"Fiupia moves its capital to Miinena","start":"532","end":"532","states":[21],"tags":["capital"],"act":"capital:21","auto":true,"i":35}
{"type":"battle","name":"Battle of Velca","start":"532-12-29T15:00","end":"532-12-29T17:12","parent":17,"cell":4948,"x":1136.64,"y":673.3,
 "attackers":[6],"defenders":[21],"winner":"attackers","status":["attackers decisive victory","defenders disastrous defeat"],
 "tags":["battle"],"replay":{…},"regiments":[{"state":6,"i":2},{"state":21,"i":0}],"i":34}
```

- **Champs communs** : `i`, `type`, `name`, `start`, `end` (absent tant que l'événement dure), `parent` (l'événement dont il fait partie : la guerre d'une bataille), `note` (HTML des notes), `tags`, `auto` (`true` tant que l'événement est généré et non modifié ; une modification le retire).
- **Dates** (`dates.ts`) : texte `"120"`, `"120-03"`, `"120-03-14"` ou `"120-03-14T10:00"` ; année négative avant l'ère ; calendrier de 365 jours sans jour bissextile. Une partie absente compte comme la première pour l'ordre. Une fin ne précède jamais le début (comparées à la précision de la moins précise).
- **Par genre** : guerre et bataille `attackers`, `defenders` (numéros d'états ; le premier est le chef) ; alliance `states` (deux états) ; vassalité `suzerain`, `vassal` ; événement libre `states` facultatif et, s'il vient d'un acte généré, `act` (« capital:21 », « cession:12 », « independence:4 », « annexation:3 ») ; bataille `cell`, `x`, `y`, `winner` (`attackers`, `defenders` ou `null`), `status` (deux phrases), et pour une bataille jouée `replay` (la recette pour la rejouer : troupes, dés, météo, ordres) et `regiments`.
- **Relations en cours** : une guerre, une alliance ou une vassalité sans fin **suit la diplomatie** (`followRelations`) : changer la relation l'ouvre ou la finit. Depuis la 1.162.0, on peut aussi en ajouter, en finir, en rouvrir une ou changer ses camps à la main ; la diplomatie des états n'en est pas changée. Une bataille jouée garde ses camps, son résultat et son lieu.
- **Année courante** : `settings.lore.calendar.year` (avec `month` et `day` depuis la 1.163.0, qui ne datent que le climat affiché). Changer l'année dans l'éditeur du lore décale toute l'histoire (`Events.shiftYears`).

### Province (bloc 30), culture (bloc 13), religion (bloc 29)

- Province : `i`, `state`, `center` (cellule), `burg` (ville capitale, 0 si aucune), `name`, `formName`, `fullName`, `color`, `coa`, `tags` ; facultatifs `note`, `label`, `lock`, `removed`.
- Culture : `i`, `name`, `base` (identifiant d'une base de noms, comme `"french"` ; un numéro avant la 1.160.0), `shield`, `code`, `center` (cellule), `color`, `type`, `expansionism`, `development`, `origins`, `tags` ; facultatifs `note`, `lock`, `removed`.
- Religion : `i`, `name`, `type`, `form`, `deity`, `culture`, `center` (cellule), `color`, `code`, `expansion`, `expansionism`, `origins`, `tags` ; facultatifs `note`, `lock`, `removed`.

### Marqueur (bloc 35, type `Marker`, `markers-generator.ts:82`)

```json
{"icon":"glyph-1f30b","type":"volcanoes","dx":52,"px":13,"x":65.17,"y":285.42,"cell":3294,"i":0,
 "name":"Warghambe Volcano","tags":[],"note":"Dormant volcano. Height: 3600m."}
```

`cell` doit être la cellule sous le point (`x`, `y`). Les identifiants `i` sont uniques ; FMG renumérote les doublons au chargement et trie le tableau par `i`. Facultatifs : `dy`, `size`, `pin`, `fill`, `stroke`, `iconFill`, `iconStroke`, `hidden`, `lock`, `pinned`.

### Zone (bloc 38, type `Zone`, `zones-generator.ts:29`)

`{"i","name","type","cells":[…],"color","tags","note"}` ; facultatif `hidden`. Types rencontrés : `Invasion`, `Rebels`, `Proselytism`, `Crusade`, `Disease`, `Eruption`, `Flood`, `Tsunami`, `Famine`. Les rebelles sont des zones.

### Marché (bloc 42) et échange (bloc 43) (`src/types/economy.ts:45, 70`)

```json
{"i":1,"centerBurgId":14,"color":"#80b1d3","goods":{"1":{"stock":0,"price":1.13},"4":{"stock":1.97,"price":6.18}},
 "feePaid":…,"rural":{…}}
```

Facultatifs : `name`, `note`. Un échange est un tableau de 9 nombres :

```
[ville, marché, bien, type, unités, prix, taxe, tarif, transport]     ex. [14,49,8,1,2.5,1.382,0.1,0,1.04]
```

Types : 0 vente, 1 intrant, 2 demande, 3 conservé, 4 commande d'état. Prix et transport sont par unité ; taxe et tarif sont des totaux. Une carte dont l'économie n'a jamais été calculée a des marchés aux `goods` vides, aucun échange, et aucune ville avec `product`.

### Voyage (bloc 52, `src/types/journey.ts`)

```json
{"i":0,"name":"The Broken Blades","type":"Mercenary contract","color":"#…","segments":[
  {"i":0,"name":"Getting supplies in Fokenil","from":2509,"to":2509,"transport":"Stay","speed":0,
   "distance":0,"points":[[1180.78,204.5,2509]],"duration":20}, …]}
```

Chaque point est `[x, y, cellule]`. Voyage : `i`, `name`, `type`, `color`, `segments` ; facultatifs `visible`, `lock`, `note`. Segment : `i`, `name`, `from`, `to` (cellules), `transport` (nom d'un transport de `settings.transports`), `speed` (km/h), `distance` (pixels), `points` ; facultatifs `duration` (heures), `custom`, `color`, `avoidRoads`, `visible`, `note`.

### Annotations

- Règle de mesure (bloc 46) : `{"type":"Ruler","points":[[x,y],…]}`.
- Étiquette ajoutée (bloc 47, `added-labels.ts:7`) : `{"i","x","y","label":{…},"note"}`, où `label` suit le type `Label` (`labels-generator.ts:27`) : `text`, `group`, `hidden`, `dx`, `dy`, `fontSize`, `letterSpacing`, `pathPoints`, `startOffset`.
- Légende (bloc 53, `src/types/legend.ts`) : `{"name":"titre unique","items":[[id,"couleur","libellé"],…]}`.
- Calques (bloc 50) : `{"order":[…tous les calques…],"active":[…ceux affichés…]}`. Chaque nom de `active` doit figurer dans `order`.

### Réglages (bloc 1)

Clés : `biomes`, `burgs`, `climate`, `coastline`, `cultures`, `customIcons`, `eras`, `geography`, `goods`, `graph`, `labels`, `lore`, `military`, `nameBases`, `names`, `relief`, `seed`, `style`, `transports`, `units`.

FMG relit les réglages à travers un schéma (`options-model.ts:351-353`). **Une valeur invalide peut être remplacée en silence par la valeur par défaut**, et l'ordre des clés est normalisé à la sauvegarde suivante.

Type d'unité militaire (`military.units[]`) :

```json
{"icon":"glyph-2694-fe0f","name":"infantry","rural":0.25,"urban":0.2,"crew":1,"attack":1,"defense":1,"speed":4.3,"range":0,"morale":1,"type":"melee","separate":0,"koppen":["Cfb","Dfb"],"goods":[59]}
```

`koppen` (classes de Köppen où l'unité est levée), `states`, `cultures`, `religions` et `goods` sont facultatifs.

Depuis la 1.159.0, `power` est remplacé par `attack`, `defense`, `speed` (km/h), `range` (m) et `morale` (≥ 0), dans cet ordre (`options-schema.ts:74`). Types par défaut : levées 0,5/0,5/4,3/0/0,5 ; infanterie 1/1/4,3/0/1 ; archers 1,1/0,42/4,3/160/0,8 ; cavalerie 1,5/1,4/12,6/0/1,2 ; artillerie 16/3,1/1,8/380/0,8 ; flotte 46/31,2/3,1/270/1. Le `type` (melee, ranged, mounted, machinery, naval, armored, aviation, magical, levies) dit comment l'unité se comporte au combat.

Bien (`goods[]`) :

```json
{"i":1,"name":"Wood","tags":["construction","fuel"],"icon":"goods-wood","color":"#966F33","value":1,
 "carriage":0.5,"deposits":[2,4],"distribution":"koppen(\"Af\", \"Am\", \"C\", \"D\")","unit":"pile",
 "demandCoverage":{"utilities":0.4,"construction":0.8},"multipliers":{"cultureType":{"Hunting":2}},
 "koppenOutput":{"Af":0.07,"Cfb":0.06,"Dfc":0.1}}
```

`koppenOutput` : unités qu'un point de population rurale produit par jour, selon la classe de Köppen de sa cellule (avant la 1.163.0 : `biomeOutput`, par numéro de biome).

Biome (`biomes[]`, indexé par `i`) :

```json
{"i":3,"name":"Savanna","color":"#d2d082","habitability":22,"development":-1,"iconsDensity":120,"icons":{"acacia":{"weight":1},"grass":{"weight":9}},
 "cost":60,"rules":[{"koppen":["BSh"]},{"koppen":["Aw"],"prec":[null,1300]}]}
```

`types` (absent : terre ordinaire) et `rules` sont facultatifs. Une règle donne le biome à la génération quand tout ce qu'elle nomme est vrai : `koppen`, `height` (20 à 100), `temp` (°C de l'année), `prec` (mm par an), où `null` ouvre une borne. Changer une règle ne change pas les cellules déjà peintes.

Classes de Köppen : `Af Am Aw` (tropical), `BWh BWk` (désert), `BSh BSk` (semi-aride), `Csa` à `Cfc` (tempéré), `Dsa` à `Dfd` (continental), `ET EF` (polaire).

Base de noms (`nameBases[]`) : `id`, `name`, `length` ([min, max]), `places.names`, et facultatifs `waters`, `people`, `rules`, `lexicon`, `patterns`, `grammar`, `extends`.

Champ optionnel depuis la 1.158.0 : `depositYield` (nombre ≥ 0, placé juste après `deposits`), le multiplicateur de ce que donne chaque gisement. Absent = 1, et jamais écrit pour un bien sans distribution. Depuis la 1.159.0 : `clustering` (0 à 1, juste après `depositYield`), la chance qu'un gisement tombe à côté du précédent ; absent = 0,5, et jamais écrit sans distribution. Distribution : fonctions `minPop(n)` et `maxPop(n)` en plus (population rurale de la cellule).

Les icônes sont des identifiants (`glyph-…`, `goods-…`). Une icône personnalisée est une data-URI rangée dans `customIcons` : ne jamais l'afficher en entier.

## 6. Opérations d'écriture et fonctions FMG de référence

Règle (D20 du plan) : avant d'écrire une opération, lire la fonction FMG correspondante et porter ses validations et ses effets. La colonne « Porté par la lib » est remplie au fil des étapes E11 à E15.

| Opération | Fonction FMG | Effets de FMG | Porté par la lib |
|---|---|---|---|
| Renommer une ville | `Burgs.rename` (`burgs-generator.ts:963`) | nom non vide (espaces retirés) ; `meaning` devient un nom propre dans la base de la culture (1.160) ; `label.text` suit s'il existe | **oui** : `rename("burg", …)` |
| Population d'une ville | `Burgs.setPopulation` (`:971`) | habitants ≥ 0 ; points = habitants / échelle / taux d'urbanisation, arrondi à 4 décimales | **oui** : `set_burg_population` |
| Type d'une ville | `Burgs.setType` (`:986`) | un des 7 types de culture | **oui** : `set_type("burg", …)` |
| Bâtiment d'une ville | `Burgs.setBuilding` (`:991`) | citadelle, plaza, bidonville, temple, murs (0 ou 1) ; refuse de retirer la plaza d'un centre de marché | **oui** : `set_burg_building` |
| Culture d'une ville | `Burgs.setCulture` (`:1000`) | refuse une culture absente ou supprimée | **oui** : `set_burg_culture` |
| Groupe d'une ville | `Burgs.setGroup` (`:980`) | un groupe existant et non supprimé | **oui** : `set_burg_group` |
| Port | `Burgs.setPort` (`:1007`) | retirer : `port = 0` ; ajouter : plan d'eau tiré de la géométrie | **retirer seulement** ; ajouter un port demande la géométrie → FMG |
| Capitale | `Burgs.setCapital` (`:1034`) | refusé en terres neutres ; rien si déjà capitale ; acte inscrit dans l'histoire (`Events.logAct`, « X moves its capital to Y », 1.159) ; `state.capital`, `state.center` = cellule de la ville, `capital` des deux villes, `group` recalculé pour les deux (`defineGroup`, `:540`, qui lit les groupes des réglages, le climat de Köppen et la religion de la cellule, et le rang de population) | **oui** : `set_capital`, avec portage de `defineGroup` ; refusé si le groupe d'une des deux villes dépend du climat, absent du fichier |
| Ajustements d'une ville | `Burgs.setAdjustments` (`:1080`) | lignes `{name, value}` ; nom texte (espaces retirés), valeur arrondie au centième ; effet à la prochaine régénération de l'économie | **oui** : `set_adjustments` ; économie marquée périmée |
| Verrou, lien | `Burgs.setLocked` (`:1085`), `setLink` (`:1092`) | `lock` ajouté ou retiré ; lien `http(s)://` ou retiré | **oui** : `set_locked`, `set_burg_link` |
| Blason | `Emblems.set` (`emblems-generator.ts:518`) | ville, état ou province vivants ; blason héraldique dans le vocabulaire du générateur (`requireHeraldic`, `:591` : teintures, écu, partition, lignes, pièces, meubles) ou `{icon}` d'une icône connue ; la place de l'emblème (`size`, `x`, `y`) est conservée | **oui** : `set_emblem` ; listes extraites du code par `tools/extract_heraldry.py`. Comme FMG, refuse le meuble `inescutcheon` que FMG génère pourtant lui-même (vérifié au banc) |
| Étiquettes (tags) | `Tags.set` (`tags.ts:64`) | liste ou texte séparé par `,` ou `;` ; minuscules, lettres, chiffres, espaces et `_'.-` seulement ; sans doublon | **oui** : `set_tags` (refusé pour l'état 0, comme `States.setTags`) |
| Note | `Notes.write` (`notes.ts:28`) | HTML du sous-ensemble de l'éditeur de notes (`isSafeHtml`) ; vide → note retirée | **oui** : `set_note` |
| Déplacer une ville | `Burgs.move` (`:1050`) | cellule tirée de (x, y) par la géométrie ; refus en mer ; `state` et `feature` de la cellule, bloc 17, développement, centres d'état et de province, cellule de marché, plan d'eau du port, **connexion aux routes** | **non** (D16) → FMG. Effet par effet, depuis une position empruntée : `state` (bloc 25), centres d'état et de province, cellule de marché d'un centre (bloc 44) et remise à zéro de l'étiquette sont calculables ; `feature` seulement si la position vient d'une autre ville ; **le plan d'eau du port, `Routes.connect` (nouveaux tronçons de route) et `Development.settle` (voisins de la cellule) ne le sont pas** |
| Créer une ville | `Burgs.add` (`:796`) | comme ci-dessus, plus nom tiré de la base de noms, population, blason, bâtiments, groupe | **non** (D16) → FMG |
| Supprimer une ville | `Burgs.remove` (`:1110`) | refus pour une capitale ou un centre de marché ; bloc 17 à 0 ; développement de la cellule à 0 si plus personne n'y vit (`Development.vacate`) ; `removed` ; `note` et `coa` retirés ; `province.burg` à 0 ; échanges de la ville retirés du bloc 43 | **oui** : `remove("burg", …)` ; refuse en plus une ville verrouillée (FMG la réparerait au chargement suivant) |
| Renommer un état | `States.rename` (`states-generator.ts:1170`) | nom ; nom complet et étiquette : l'ancien nom remplacé comme mot entier, sinon nom complet reconstruit (`getFullName`) | **oui** ; `getAdjective` de FMG est en partie aléatoire : la lib applique toujours la première règle qui convient, l'un des résultats possibles de FMG |
| Couleur, nom complet, forme | `recolor` (`:1180`), `setFullName` (`:1185`), `setForm` (`:1190`) | couleur HEX ; forme de gouvernement déduite du nom de forme ; nom complet reconstruit | **oui** ; couleur en HEX seulement, gardée telle qu'écrite comme dans FMG (qui accepte aussi les noms CSS) |
| Culture, type, expansionnisme d'un état | `setCulture` (`:1202`), `setType` (`:1209`), `setExpansionism` (`:1214`) | culture vivante ; un des 7 types ; 0 à 99 | **oui** |
| Relation diplomatique | `States.setRelation` (`:1196`) | deux états vivants et différents ; relation connue ; relation inverse (Vassal ↔ Suzerain) ; si la relation change, `Events.followRelations` (`events.ts:413`) : guerre, alliance ou vassalité ouverte, rouverte (finie aujourd'hui) ou finie à l'année courante ; un événement généré commencé aujourd'hui est retiré | **oui** : `set_relation` (comparé à l'octet avec FMG) |
| Chronique (jusqu'à la 1.158) | `States.setChronicleEntry` | retirée en 1.159.0 | `set_chronicle_entry` refuse et renvoie aux événements |
| Ajouter un événement | `Events.add` (`events.ts:228`) | nom, genre, dates valides ; parent existant ; camps en numéros d'états ; une bataille a un lieu ; sans fin, l'événement est en cours (relations comprises, 1.162) ; étiquettes normalisées ; rangé par date | **oui** : `add_event` (une bataille écrite à la main reçoit `winner` et `status`, comme l'éditeur) |
| Modifier un événement | `Events.update` (`:244`) | champs permis seulement ; un début déplacé après la fin entraîne la fin (1.162) ; une bataille jouée garde camps, résultat, lieu ; changer de genre garde nom, dates, parent, note ; l'événement devient celui de l'utilisateur (`auto` retiré) | **oui** : `update_event`, `set_event_note` (comparé à l'octet avec FMG) |
| Supprimer un événement | `Events.remove` (`:254`) | avec ses parties | **oui** : `remove_event` ; plus strict que FMG : refuse une relation en cours que la diplomatie des états soutient encore |
| Supprimer un état | `States.remove` (`:1342`) | villes rendues neutres, capitale déclassée, provinces supprimées, cellules à 0, voisins, tarifs, **statistiques recalculées** (`collectStatistics`, surfaces des cellules) | **non** : les statistiques demandent la géométrie → FMG |
| Créer un état | `States.add` (`:1261`) | demande des cellules | **hors périmètre** (D17) → FMG |
| Province : nom, couleur, nom complet, forme | `Provinces.rename` (`provinces-generator.ts:343`), `recolor`, `setFullName`, `setForm` | comme pour un état ; nom complet = « nom forme » | **oui** |
| Capitale de province | `Provinces.setCapital` (`:374`) | ville vivante située dans la province (bloc 27) ; `burg` et `center` | **oui** : `set_province_capital` |
| Supprimer une province | `Provinces.remove` (`:460`) | cellules de la province à 0 ; retirée de la liste de son état ; remplacée par `{i, removed}` | **oui** |
| Culture : nom, ascendance, couleur, type, base de noms, expansionnisme, développement | `Cultures.rename` (`cultures-generator.ts:1540`) à `setDevelopment` (`:1582`) | nom et code abrégé recalculé (`abbreviate`) ; base de noms existante, par son identifiant (1.160) ; 0 à 99 ; développement entier de 1 à 100 | **oui** |
| Supprimer une culture | `Cultures.remove` (`:1595`) | refus pour la culture 0 ; villes, états, religions et cellules passés à 0 ; `removed` ; origines des autres cultures nettoyées | **oui** |
| Religion : nom, couleur, divinité, type, forme, expansion, expansionnisme | `Religions.rename` (`religions-generator.ts:1278`) à `setExpansionism` (`:1314`) | nom et code abrégé ; divinité vide → `null` ; type et expansion dans leurs listes | **oui** |
| Supprimer une religion | `Religions.remove` (`:1321`) | refus pour la religion 0 ; cellules à 0 ; `removed` ; origines nettoyées | **oui** |
| Lever un régiment | `Military.add` (`military-generator.ts:773`) puis `setUnits` | état vivant (pas les terres neutres) ; cellule tirée de (x, y) ; régiment au **centre de la cellule** ; flotte si la cellule est en mer ; `i` = plus grand + 1 ; nom « 1st (Province) Regiment » (`getName`, `:648`) ; icône « 🛡️ » ; note d'historique tirée au hasard (`generateNote`) | **oui**, sur une position empruntée : `military.add_regiment`. Écarts : le régiment est posé à la position empruntée (le centre de la cellule n'est pas dans le fichier ; FMG accepte un régiment hors du centre) ; aucune note n'est inventée. Mer approchée par le biome 0 |
| Effectifs | `Military.setUnits` (`:806`) | en hommes par type ; type connu (ou déjà présent dans le régiment) ; entier ≥ 0 ; un nombre inchangé garde ses points exacts, sinon points = hommes / échelle ; `a` = somme (`d3.sum`) | **oui** : `set_regiment_units` |
| Alerte de guerre | `Military.setAlert` (`:829`) | alerte arrondie au centième ; chaque effectif de l'état multiplié par le rapport, arrondi au millième | **oui** : `set_alert` |
| Nom, icône, flotte, angle | `Military.rename`, `setIcon`, `setNaval`, `rotate` (`:761-862`) | nom non vide ; icône comme pour un marqueur ; angle de -180 à 180, au centième | **oui** |
| Déplacer, base | `Military.move`, `setBase` (`:854`, `:870`) | x, y (ou bx, by) au centième ; **la cellule ne change pas** | **oui**, sur une position empruntée |
| Scinder | `Military.split` (`:904`) | deux moitiés (hommes arrondis à l'inférieur) ; le nouveau régiment 6 unités plus bas, au centième (plus si la place est prise) ; `i` = plus grand + 1 ; note tirée au hasard | **oui** : `split_regiment` ; sans note inventée |
| Rattacher, dissoudre | `Military.attach` (`:944`), `remove` (`:791`) | troupes ajoutées à la cible ; note de fusion datée ; régiment retiré ; 1.159 : ses batailles passent à la cible (`moveRegiments`) ou l'oublient (`dropRegiments`) | **oui** |
| Types d'unités | `Military.setRoster` (`military-generator.ts:255`) et schéma `militaryUnit` des réglages (`options-schema.ts:74`, 1.159) ; un type invalide ferait remettre les types par défaut au chargement (`parseSections`) | champs icon, name, rural, urban (≥ 0), crew (> 0), attack, defense, speed, range, morale (≥ 0), type, separate (entier), listes koppen (au lieu de biomes, 1.163), states, cultures, religions, goods ; un type à `power` seul converti (`upgradeLegacyMilitaryUnit`) | **oui** : `set_unit_type` (ajoute ou remplace par nom ; clés écrites dans l'ordre du schéma, que FMG impose au chargement), `rename_unit_type` (les régiments suivent le nouveau nom, gardent troupes et ordre des unités), `remove_unit_type` (refusé si des troupes de ce type restent, ou pour le dernier type ; retire des régiments les clés à 0 de ce type). Les trois font suivre aux régiments restés sur leur emblème par défaut (`recompose`, `getEmblem` `:976` : type qui pèse le plus en troupes × puissance depuis la 1.159, port comparé avec FMG sur les 111 régiments d'Aganland). Écart : FMG supprime en silence les troupes d'un type retiré et dissout les régiments vidés ; la lib refuse tant qu'il reste des troupes. Pas de relevé automatique des types changés (`raiseUnits`) : il faut régénérer le Militaire dans FMG |
| Poser un marqueur | `Markers.place` (`markers-generator.ts:287`) | cellule tirée de (x, y) ; x, y arrondis au centième ; un type configuré par FMG (39 types : ruines, volcans…) génère nom et légende au hasard ; un type libre exige une note ; icône « ❓ » par défaut ; `i` = dernier + 1 | **types libres seulement**, sur une position empruntée (D16) : `annotations.add_marker` ; un type configuré → FMG |
| Modifier un marqueur | `Markers.rename`, `setType`, `setIcon`, `setHidden`, `setPinned`, `setLocked`, `setAppearance` (`:220-285`) | nom et type non vides ; icône : identifiant gardé, texte converti en glyphe ; apparence bornée (taille 1-500, icône 1-50, décalages 0-100, épingle connue, couleurs HEX), `null` rend la valeur par défaut | **oui** |
| Déplacer un marqueur | `Markers.move` (`:244`) | cellule tirée de (x, y) ; x, y arrondis au dixième | **oui**, sur une position empruntée |
| Supprimer un marqueur | `Markers.remove` (`:307`) | retiré du tableau | **oui** |
| Zone : nom, couleur, type, masquée | `Zones.rename`, `recolor`, `setType`, `setHidden` (`zones-generator.ts:68-88`) | nom et type non vides ; couleur HEX | **oui** ; les cellules d'une zone sont de la géométrie (D12) |
| Supprimer une zone | `Zones.remove` (`:129`) | retirée du tableau | **oui** |
| Voyage : nom, type, couleur, masqué, verrou | `Journeys.rename` … `setLocked` (`journeys-generator.ts:114-141`) | masqué : `visible = false` | **oui** ; segments et tracés hors périmètre (D12) ; créer un voyage n'est pas demandé |
| Supprimer un voyage | `Journeys.remove` (`:108`) | retiré du tableau | **oui** |
| Étiquette ajoutée | `AddedLabels.place`, `rename`, `remove` (`added-labels.ts:33-52`) | point de la carte ; groupe de type « added » (par défaut « added ») ; `i` = plus grand + 1 | **oui**, sur une position empruntée |
| Règle de mesure | `Measurers.create`, `remove` (`measurers-generator.ts`) | type et points (x, y) | **oui** ; points dans les limites de la carte |
| Légende | `Legends.set`, `remove` (`legends.ts`) | boîte au titre unique ; lignes `[id, couleur, libellé]` remplacées | **oui** ; couleurs HEX et libellés non vides exigés |
| Calques affichés | `Layers.set`, `Layers.state` (`renderers/layers.ts:157, 222`) | enregistrés dans l'ordre des calques, sans les calques permanents (ocean, landmass, coastline, fogging, debug, legend) | **oui** |
| Taxes | `States.setTaxes` (`states-generator.ts:1475`) | état gouverné (pas les terres neutres) ; taxe sur les ventes de 0 à 1, capitation ≥ 0, au dix-millième | **oui** : `economy.set_taxes` |
| Corruption, budget, licence de marché | `States.setCorruption`, `setBudget`, `setMarketFee` (`:1486-1511`) | pourcentages entiers de 0 à 100 (cour, administration, infrastructure, armée) ; licence ≥ 0, arrondie | **oui** |
| Tarifs | `States.setTariffs` (`:1513`) | règles `{states, goods, rate}` ; états et biens inconnus retirés en silence ; règle vide abandonnée ; taux de 0 à 10 au dix-millième, ou « embargo ». Depuis la 1.158 la règle s'applique à l'état de la **ville** qui importe (voir section 0) | **oui** : `set_tariffs` |
| Ajustements d'un état | `States.setAdjustments` (`:1588`) | comme pour une ville | **oui** : `entities.set_adjustments("state", …)` |
| Réglages d'un bien | `Goods.rename`, `setIcon`, `recolor`, `setPrice`, `setCarriage`, `setDevelopment`, `setUnit`, `setTags`, `setProduction` (`goods-generator.ts:197-326`) | validations de chaque champ ; règles de production : gisements [min, max], rendement des gisements (`depositYield`, ≥ 0, 1.158), regroupement (`clustering`, 0 à 1, 1.159), recettes de biens existants, production par climat de Köppen (`koppenOutput`, 1.163), multiplicateurs, couverture des besoins | **oui** |
| Ajouter un bien | éditeur des biens (`good-editor.ts`, création ; pas de fonction du modèle) | numéro : à partir du dernier bien, le premier libre qu'aucun type d'unité n'équipe ; ordre des champs de l'éditeur (`depositYield` juste après `deposits`, écrit seulement avec une distribution et s'il diffère de 1) ; gisements placés au hasard (`regeneratePlacement`) | **oui** : `add_good`, sans placement au hasard (gisements posés par `add_deposit`). La **distribution** (code que FMG exécute) n'est acceptée que si elle suit en entier la grammaire des distributions de FMG (appels de `getMethods`, `&&`, `||`, `!`, parenthèses ; chiffres et blancs ASCII). Écarts mineurs avec l'éditeur : transport par défaut = valeur / 10 (l'éditeur reprend celui d'un bien par défaut du même nom), multiplicateurs gardés tels que donnés |
| Poser, retirer un gisement | placement de FMG, ou peinture dans l'éditeur des biens (`goods-editor.ts:595`) | numéro du bien dans le bloc 40 ; la peinture rend aussi le bien visible sur le calque des biens | **oui** : `add_deposit` (cellule libre seulement, sans changer l'affichage), `remove_deposit` |
| Marché : nom, couleur | `Markets.rename`, `recolor` (`markets-generator.ts:260-275`) | nom vide → celui de la ville centre ; couleur HEX ou hachure | **oui** |
| Supprimer un bien | `Goods.remove` (`:328`) | gisements, recettes, échanges, production des villes et stocks des marchés | **non** pour l'instant : touche de nombreuses sorties de l'économie → FMG |

Écarts mineurs connus, sans carte réparée par FMG à la clé : les espaces retirés et les minuscules suivent Python (`strip`, `lower`), qui diffère de JavaScript sur quelques caractères de contrôle rares ; `abbreviate` compte en caractères là où JavaScript compte en unités UTF-16 ; un titre de légende perd ses espaces de bord ; une étiquette ajoutée exige une position empruntée (FMG accepte tout point de la carte) ; les notes refusent aussi les commentaires HTML (plus strict que FMG, voir `fmg_rules.is_safe_html`).

**Textes libres** (noms, noms complets, formes, types de zone et de marqueur, libellés, divinité, ascendance, unité d'un bien, lien de ville…) : la lib refuse `<`, `>`, `"` et les entités HTML (`&lt;`, `&#60;`…), alors que `requireName` de FMG ne demande qu'un texte non vide. C'est plus strict que FMG, exprès : plusieurs éditeurs de FMG insèrent ces textes tels quels dans leur HTML, entre guillemets doubles (`burgs-overview.ts:446` : `data-name="${b.name}"`), et un nom piégé y exécuterait du code (revue C0.4, M4). L'apostrophe et l'esperluette seule restent permises (`fmg_rules.require_plain_text`).

## 7. Ce que FMG vérifie, et ce que la lib en reprend

`python fmg_check.py "Ma carte.map"` applique les contrôles de `lib/fmg/checks.py`. Trois niveaux : **erreur** (carte abîmée, ne pas l'éditer), **avertissement** (à savoir ; FMG charge la carte, et des cartes sorties de FMG sont dans ce cas), info.

### 7.1 Réparations de FMG au chargement (`src/services/io/map-repair.ts`)

À chaque chargement, FMG corrige d'office les défauts ci-dessous. Une carte saine n'en déclenche aucun. La lib les **détecte** (elle ne les corrige pas ici) et les classe tous en erreur : une édition ne doit jamais en créer.

| Ce que FMG fait | Code de la lib |
|---|---|
| Arrête le chargement si les tableaux par cellule n'ont pas la bonne longueur | `STRUCTURE` |
| Supprime une rivière de moins de 2 cellules | `REPAIR_RIVER_SHORT` |
| Remet à 0 les cellules attribuées à un état, une province, une culture, une religion, une ville ou une rivière absent ou supprimé | `cell-owners`, `cell-burgs`, `REPAIR_CELL_RIVER` |
| Convertit `capital` booléen en nombre | `REPAIR_BURG_CAPITAL_TYPE` |
| Retire le verrou de la ville 0 ou d'une ville supprimée | `REPAIR_BURG_LOCK` |
| Supprime une ville sans cellule ou sans coordonnées | `REPAIR_BURG_PLACE` |
| Remet à 0 un port négatif | `REPAIR_BURG_PORT` |
| Replace une ville dont la cellule est hors de la carte | `REPAIR_BURG_CELL` |
| Rend neutre une ville rattachée à un état absent ou supprimé | `REPAIR_BURG_STATE` |
| Déclasse les capitales en trop ou en terres neutres ; nomme une capitale à un état qui n'en a pas | `REPAIR_CAPITALS` |
| Supprime une province rattachée à un état absent ou supprimé | `REPAIR_PROVINCE_STATE` |
| Supprime une route de moins de 2 points, et les liaisons vers une route inexistante | `REPAIR_ROUTE_SHORT`, `REPAIR_ROUTE_LINK` |
| Renumérote les marqueurs au même identifiant | `REPAIR_MARKER_ID` |
| 1.163 : rattache à une rivière les cellules qu'elle traverse et qui ne lui étaient pas attribuées | `REPAIR_RIVER_CELLS` (avertissement : la hauteur de la cellule n'est pas dans le fichier) |
| 1.159 : retire les points d'une rivière qui n'en a pas autant que de cellules | `REPAIR_RIVER_POINTS` |
| 1.159 : retire les liaisons de route depuis ou vers une cellule absente | `REPAIR_ROUTE_CELL` |
| 1.159 : histoire : renumérote un événement au numéro invalide ou en double, retire le lien vers un événement ou un régiment absent | `REPAIR_EVENT_ID`, `REPAIR_EVENT_PARENT`, `REPAIR_EVENT_REGIMENT` |
| 1.159 : recale une bataille sur la cellule qui contient son point | non repris : demande la géométrie des cellules |
| 1.158 : recale un marqueur sur la cellule qui contient son point (`Pack.findCell`) | non repris : demande la géométrie des cellules. Sans risque pour les marqueurs posés par la lib, qui empruntent un triplet (x, y, cellule) écrit par FMG |
| 1.158 : recale une route entière dont un point est à plus de 2 espacements de sa cellule | non repris, pour la même raison |
| 1.158 : rattache à sa base un régiment dont la cellule n'existe pas | `regiment-cells` (erreur) |
| Signale, sans corriger, un transport de voyage absent des réglages | `JOURNEY_TRANSPORT` (avertissement) |
| Signale, sans corriger, une cellule rattachée à un élément géographique inexistant | non repris : l'élément géographique d'une cellule n'est pas dans le fichier |

### 7.1 bis Réparations de la lib (`lib/fmg/repair.py`, `fmg_repair.py`)

Réparations sûres seulement, dans un nouveau fichier, et seulement si le résultat ne porte plus aucune erreur :

- fichier gzip ou base64 réécrit en clair ;
- fichier tout en LF : les blocs JSON et par cellule n'ont jamais de saut de ligne (JSON les échappe), seul le dessin en a ; les 5 premières lignes sont donc les blocs 0 à 4, les 51 dernières les blocs 6 à 56, le reste le dessin, qui doit commencer par `<svg` et finir par `</svg>` ; CRLF remis entre les blocs ;
- CRLF du dessin ramenés à LF ; saut de ligne parasite retiré d'un bloc JSON (signalé s'il était dans un texte) ;
- `NaN` remplacé par `null` dans un bloc JSON, par une lecture jeton par jeton qui ne touche pas aux textes ; **refusé** dans le bloc 1 (le schéma de FMG remettrait en silence la valeur par défaut : `year`, `scale`…, revue C0.4 m1) et pour des coordonnées (`x`, `y`, `bx`, `by`) ; 0 dans un bloc par cellule ;
- `i` remis à la position d'une entité indexée quand il est **isolé** (ses voisines sont justes). Une suite d'entités décalées, un décalage en fin de tableau, ou une ville que le bloc 17 désigne par son `i` faux, c'est une entité retirée du milieu du tableau : renuméroter réattribuerait en silence les capitales de province, les centres de marché et les échanges (revue C0.4 M1) ; non réparable ;
- bloc 17 reconstruit à partir des villes quand rien ne le contredit (ville absente du bloc 17, numéro de ville morte ou inconnue). Quand le bloc 17 place une ville ailleurs que dans la cellule de son champ `cell`, et jamais dans celle-ci, rien ne dit lequel est faux (la géométrie n'est pas dans le fichier) : non réparable, la ville est nommée (revue C0.4 M2).

Tout le reste est déclaré non réparable, avec le conseil de charger la carte dans FMG (réparations du tableau ci-dessus) puis de la ré-enregistrer ; quand FMG ne pourrait pas ouvrir le fichier (nombre de blocs, bloc illisible, `NaN` refusé), avec celui de récupérer une sauvegarde antérieure ou l'autosauvegarde du navigateur. Chaque carte réparée tient le critère D19 au banc.

### 7.2 Règles d'intégrité (`src/model/map-integrity.ts`)

FMG vérifie 36 règles après chaque chargement. **Elles ne bloquent jamais** : une carte qui en enfreint se charge, avec un avertissement dans la console. Des cartes sorties de FMG en enfreignent déjà (voir `constats.md`).

La lib reprend, sous le même nom, 23 règles calculables sans la géométrie des cellules ; deux autres (`cell-arrays`, `cell-values`) sont couvertes par le contrôle de structure (code `STRUCTURE`). Sur les 6 cartes de test, elle rend pour chacune le même verdict que FMG, avec le même nombre de cas (vérifié au banc).

| Règle | Sens | Niveau dans la lib |
|---|---|---|
| `burg-cells` | La cellule d'une ville lui est réservée dans le bloc 17, n'est partagée avec aucune autre, et est terrestre | erreur |
| `cell-burgs` | Une cellule du bloc 17 désigne une ville vivante, placée sur cette cellule | erreur |
| `state-capitals` | Un état vivant a une capitale vivante | erreur |
| `state-centers` | Le centre d'un état est la cellule de sa capitale | erreur |
| `state-provinces` | Un état ne liste que des provinces vivantes | erreur |
| `province-capitals` | La capitale d'une province est une ville vivante | erreur |
| `regiment-cells` | Un régiment est sur une cellule de la carte | erreur |
| `zone-cells` | Une zone ne contient que des cellules de la carte | erreur |
| `market-centers` | Le centre d'un marché est une ville vivante | erreur |
| `cell-owners` | Les cellules désignent des états, cultures, provinces et religions vivants | erreur |
| `cell-arrays`, `cell-values` | Chaque tableau par cellule couvre toutes les cellules ; la population est un nombre | erreur (via `STRUCTURE`) |
| `burg-routes` | Une ville est sur le réseau de routes | avertissement |
| `burg-markets` | La cellule d'une ville appartient à un marché | avertissement |
| `province-centers` | Le centre d'une province est dans la province, ou sur sa capitale | avertissement |
| `culture-centers`, `religion-centers` | Le centre est une cellule terrestre | avertissement |
| `route-links` | Les liaisons de cellules suivent des routes existantes | avertissement |
| `river-cells`, `river-ends`, `river-parent`, `river-unique`, `river-outlet` | Cohérence interne d'une rivière | avertissement |
| `lake-links` | Un lac est relié à des rivières existantes | avertissement |
| `feature-data` | Un élément géographique a un nom, et un groupe s'il n'est pas un océan | avertissement |

« Terrestre » est approché par le biome : un biome dont les `types` contiennent `water` est de l'eau. FMG teste la hauteur, que le fichier ne contient pas.

**Onze règles demandent la géométrie et ne se vérifient qu'au banc ou dans FMG** : `burg-positions` (une ville est dans sa cellule), `burg-features`, `marker-cells` (un marqueur est dans sa cellule), `journey-points`, `journey-steps`, `route-points`, `route-steps`, `route-cache`, `river-points`, `river-ownership`, `river-sea`.

### 7.3 Contrôles propres à la lib

| Code | Sens | Niveau |
|---|---|---|
| `BLOCK_COUNT`, `BAD_HEADER`, `STRUCTURE` | Nombre de blocs, en-tête, bloc illisible, valeur hors de la plage de son type, `NaN` | erreur |
| `OLD_FORMAT`, `NEWER_VERSION` | Version autre que la version supportée. Une ancienne carte est contrôlée après conversion : ses défauts, que FMG répare en l'ouvrant, sont tous des avertissements | avertissement |
| `CULTURE_BASE` | Culture dont la base de noms n'existe pas (FMG prend alors la première) | avertissement |
| `NEWER_VERSION_UNKNOWN_LAYOUT` | Version plus récente dont la structure n'est pas celle de la 1.163 (nombre de blocs, bloc illisible) : rien n'est lu au-delà | erreur |
| `CONTAINER` | Fichier fourni en gzip ou en base64 : il est lu, et serait réécrit en clair | information |
| `SVG_CRLF` | Fins de ligne CRLF dans le dessin (bloc 5) : normalisées en LF à la lecture, comme FMG | avertissement |
| `ENTITY_SHAPE` | Une entité n'a pas la forme minimale que supposent les règles (élément vide, `i` absent, `u` d'un régiment mal typé, échange qui n'a pas 9 nombres, réglage indispensable absent) ; les règles ne sont alors pas évaluées | erreur |
| `CHECK_CRASH` | Une donnée imprévue a interrompu une règle : le diagnostic le dit au lieu de planter | erreur |
| `INDEX_MISMATCH` | Le champ `i` d'un état, d'une ville, d'une province, d'une culture ou d'une religion n'est pas sa position | erreur |
| `DUPLICATE_ID` | Identifiants en double parmi les zones, rivières, routes, marchés ou voyages | erreur |
| `BURG_CULTURE` | Ville rattachée à une culture absente ou supprimée | erreur |
| `REGIMENT_ID`, `REGIMENT_STATE` | Identifiant de régiment en double dans un état ; régiment rangé dans un autre état | erreur |
| `MARKER_CELL` | Marqueur sur une cellule hors de la carte | erreur |
| `CELL_GOOD`, `GOODS_ID` | Gisement d'un bien absent des réglages ; biens au même identifiant | erreur |
| `LAYERS_ACTIVE` | Calque actif absent de la liste des calques | erreur |
| `REGIMENT_TOTAL`, `UNKNOWN_UNIT` | Total d'un régiment différent de la somme de ses unités ; type d'unité absent des réglages | avertissement |
| `STATE_CULTURE`, `DIPLOMACY_LENGTH`, `CELL_MARKET`, `JOURNEY_CELL`, `JOURNEY_TRANSPORT` | Références douteuses sans effet connu sur le chargement | avertissement |
| `UNIT_TRAITS` | Type d'unité sans caractéristiques de combat (ni `power` ancien, ni les cinq champs actuels) | erreur |
| `EVENT_STATE` | Événement qui nomme un état absent de la carte | avertissement |
| `ECONOMY_NOT_COMPUTED` | Aucune ville n'a de production : les valeurs économiques sont absentes, pas nulles | avertissement |

### 7.4 Avant et après une édition

`python fmg_check.py "Carte_edit.map" --compare "Carte.map"` ne retient que ce que l'édition a fait apparaître ou aggravé. C'est l'équivalent hors ligne du critère du banc : une édition correcte n'ajoute rien, même sur une carte qui portait déjà des avertissements.

## 8. Pièges

- **Fins de ligne** : lecture binaire, découpage sur `b"\r\n"`. Jamais de mode texte, jamais de `splitlines()`.
- **Surrogates isolés** : des notes de marqueurs contiennent des moitiés de caractères UTF-16, écrites `\ud802` dans le JSON. Les relire puis les réécrire demande de les ré-échapper ; les afficher demande `errors="backslashreplace"`.
- **Nombres** : FMG écrit ses nombres comme JavaScript. `0.00001` s'écrit `0.00001` (Python écrirait `1e-05`). `NaN` et `Infinity` n'existent pas en JSON : FMG ne relirait pas le fichier.
- **Ordre des clés** : JavaScript range d'abord les clés entières, en ordre croissant, puis les autres dans l'ordre d'insertion. À respecter quand on ajoute une clé à `market.goods`, à un multiplicateur par numéro ou aux liaisons de routes.
- **Élément 0** de forme variable, tableaux non indexés par `i`, entités `removed` : voir la section 5.
- **Régénérations** (`src/app/map-commands.ts`) : régénérer l'Économie recalcule production, échanges et trésoreries, et ne touche jamais aux armées. Régénérer les États ou le Militaire recrée tous les régiments. Régénérer les Villes reconstruit les marchés et recalcule la production. Rien n'est recalculé à un simple chargement.
- **Carte incohérente acceptée** : FMG charge sans erreur ni réparation une ville dont la cellule ne correspond pas au bloc 17. Seul son vérificateur d'intégrité le signale.
