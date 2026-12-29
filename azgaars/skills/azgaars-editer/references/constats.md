# Constats vérifiés

Faits établis sur le code de FMG, sur les cartes de test et sur l'environnement, avec leur date.
Les exemples viennent des cartes générées (Nucaland, Cercy, Solevoli). Ce fichier est publié avec le plugin : il ne contient que des faits sur FMG. Les relevés propres au projet (machine, dépôt, compatibilité avec d'autres skills) sont dans `projet/constats-projet.md`, jamais publié.

## Banc de rechargement (E3, 2026-11-11)

`node tools/reload_check.mjs <carte.map>` charge une carte dans FMG 1.157.0 servi en local et pilote Edge par le Playwright du clone de FMG. Aucun navigateur n'est téléchargé. Les requêtes vers l'extérieur sont bloquées. Une carte se charge en 1 à 2 secondes ; un passage complet prend environ 6 secondes.

### Référence des 6 cartes de test

| Carte | Chargée | Règles d'intégrité enfreintes | Réparations | Point fixe |
|---|---|---|---|---|
| Nucaland 12-15 | oui | aucune | 0 | oui |
| Cercy 12-16 | oui | `burg-routes` (1) | 0 | oui |
| Solevoli 12-17 | oui | aucune | 0 | oui |
| Solevoli 12-41 | oui | aucune | 0 | oui |
| Solevoli 03-25 | oui | `journey-steps` (2) | 0 | oui |
| Ancienne carte migrée | oui | `burg-positions`, `burg-routes` | 0 | oui, à l'ordre des clés près dans le bloc 1 |

Lecture :
- **Des cartes sorties de FMG enfreignent déjà ses propres règles.** Le critère commun D19 compare donc toujours à la carte source, jamais à zéro.
- **« Charger puis sauvegarder ne modifie rien » est confirmé** sur les 5 cartes neuves : tous les blocs sauf 0 (date) et 5 (SVG) reviennent à l'octet.
- Sur l'ancienne carte migrée, FMG **réordonne les clés** de quelques objets des réglages (`burgs.groups[]`, `labels.groups[]`) selon son schéma, sans changer aucune valeur ni la longueur du bloc. Le banc tolère cet écart seulement s'il existait déjà sur la carte source.

### Pouvoir de détection

- Carte dont le bloc 15 est tronqué : FMG la refuse (`SyntaxError` dans `JSON.parse`), le banc rend KO.
- Ville 935 de Solevoli déplacée dans le JSON sans mise à jour du bloc 17 : **FMG la charge sans erreur ni réparation**, et le point fixe tient. Seul `MapIntegrity.check()` la signale (`burg-cells`, `cell-burgs`). Le critère D19 rend KO.
- Paire Solevoli 12-17 → 12-41 (changements faits par FMG lui-même) : D19 tenu.

### Étude : édition pilotée par FMG

Essai sur Solevoli 12-17 : `--call "FMG.Burgs.move(935, 689.47, 801.31)"` puis `--resave`.
- FMG place la ville en cellule **7498**, comme dans 12-41.
- Seuls les blocs 15 et 17 changent. Dans le bloc 15, seuls `cell`, `x`, `y` de la ville 935 changent. Le bloc 17 obtenu est identique à celui de 12-41.
- Ni routes, ni développement, ni marché ne bougent ici : la cellule d'arrivée était déjà sur le réseau de routes, et dans le même état.

Conclusion : l'édition pilotée **fonctionne** pour un déplacement de ville, avec tous les invariants garantis par FMG. Elle n'existe que là où le banc tourne (Claude Code, dépôt de développement). En faire un mode du plugin reste une décision à prendre après la livraison 0.1.

## Positions empruntables (E8, 2026-11-11)

Le fichier ne contient pas la géométrie des cellules : pour placer quelque chose, la lib emprunte un triplet `(x, y, cellule)` déjà écrit par FMG. Mesure au banc de la part des points réellement situés dans leur cellule (`FMG.Pack.findCell(x, y) === cellule`) :

| Source | Carte neuve (Solevoli 03-25) | Ancienne carte migrée |
|---|---|---|
| Marqueurs | 100 sur 100 | 287 sur 287 |
| Villes | 1 029 sur 1 029 | 407 sur 466 |
| Ancres de routes (premier point d'un passage dans une cellule) | 4 650 sur 4 650 | 8 999 sur 9 153 |
| Ancres de voyages | 119 sur 119 | — |
| Tous les points de routes, méandres compris | 4 859 sur 5 078 | — |
| **Régiments** (position affichée) | **53 sur 125** | 8 sur 17 |

Conséquences pour le catalogue (`lib/fmg/positions.py`) :
- sources retenues, de la plus sûre à la moins sûre : marqueurs, villes, ancres de routes, ancres de voyages ;
- **les régiments ne sont pas une source** : FMG décale leurs boîtes pour l'affichage. Un régiment peut en revanche être posé sur n'importe quelle position du catalogue, FMG n'exigeant de lui qu'une cellule valide ;
- les points de méandre d'une route sont écartés : ils portent la cellule de l'ancre précédente mais débordent souvent sur la voisine ;
- sur une ancienne carte migrée, une position empruntée à une ville ou à une route peut être décalée (les 59 villes déjà signalées par `burg-positions`). Seul le banc ou FMG peut le vérifier.

## Régénérations (code de FMG, vérifié le 2026-11-12)

Dans FMG, Tools → Regenerate (`src/app/map-commands.ts`) :

| Régénération | Ce qu'elle refait | Et les régiments ? |
|---|---|---|
| Economy (`regenerateEconomy`, ligne 953) | selon les cases cochées : biens par défaut, gisements, marchés, territoires des marchés, production (la journée économique) | **jamais touchés** |
| States (`regenerateStates`, ligne 923) | états, provinces, puis armées | **tous recréés** (`Military.regenerate`, après l'économie) |
| Military (`regenerateMilitary`, ligne 987) | armées | **tous recréés** |
| Burgs (`regenerateBurgs`, ligne 945) | villes, marchés, production | — |

Dans l'interface, valider l'éditeur des types d'unités **ne régénère plus les armées depuis la 1.158** (wiki, page Military-Forces) : les régiments sont gardés (`Military.setRoster`), un type renommé garde ses troupes, un type retiré les perd, et un dialogue propose *Update* (relever les types changés), *Regenerate* ou *Keep*. En 1.157, la même validation régénérait toutes les armées. Le plugin modifie les types d'unités sans toucher aux effectifs ni aux régiments (sauf l'icône par défaut, que les régiments suivent).

## Limites connues de la v1 (acceptées par Florian le 2026-11-13)

- **Accord lib / FMG sur une carte très incohérente** : sur une carte qui porte beaucoup de violations à la fois (17 dans l'essai de la revue C0.1), l'accord entre les contrôles de la lib et la vérification de FMG n'est pas vérifié au banc ; il l'est sur les cartes réelles et sur chaque corruption synthétique.
- **Grands entiers et moitiés UTF-16** : un entier au-delà de 2⁵³, ou une moitié de caractère UTF-16 isolée dans un texte, ne sont pas traités exactement comme JavaScript. Aucune carte réelle n'en contient.
- **API Python directe** : les garde-fous `maintain`, `allow_derived` et les types stricts ne valent qu'à l'entrée de `fmg_edit.py` ; un appel direct de la lib peut les contourner. Les skills passent toujours par `fmg_edit.py`.
- **Plus strict que FMG, exprès** : noms sans `<`, `>`, `"` ni entité HTML ; réparation qui ne renumérote pas un tableau décalé et ne reconstruit pas un bloc 17 qui contredit une ville.

## Mise à jour vers FMG 1.158.0 (2026-11-15)

Commit `18795e9b8884b86787190993e6a41b55487b97af` (version 1.158.0, 2026-11-12), comparé au commit `4b34afc` de la 1.157.0.

**Cartes réelles en 1.158.0** (Aganland 15-11 17h17 et 17h42, enregistrées par FMG 1.158.0) :
- 56 blocs, tous les contrôles de la lib passent, aucun diagnostic ;
- tous les blocs relus puis réécrits par la lib redonnent le fichier à l'octet ;
- aucun bien n'a `depositYield` (champ optionnel, absent = 1) ; la couche des icônes de villes, les étiquettes et une troisième couche portent `zoomSize` (`natural`, `arithmetic`, `geometric`) ;
- le bien « Harnesses » est conservé : le renommage en « Tack » ne touche que les cartes neuves et « Restore default goods ».

**Code de FMG comparé** (`git diff 4b34afc 18795e9`) : `save.ts` (blocs de données inchangés), `auto-update.ts` et `map-integrity.ts` (identiques : aucun palier de migration), `map-repair.ts` (trois réparations ajoutées), `goods-generator.ts` et `output.ts` (`depositYield`), `taxes.ts`, `trade.ts` et `state-orders.ts` (tarifs et embargos suivent l'état de la ville), `markets-generator.ts` (plus de cas particulier pour l'eau), `military-generator.ts` (`setRoster`, `recompose`, `getEmblem`), `military-units.ts` et `data/goods.ts` (Harnesses devient Tack), styles (`zoomSize`).

**Portage vérifié** : `getEmblem` retrouve l'icône par défaut des 44 régiments de Nucaland et des 106 de Cercy (150 sur 150, unités par défaut). Sur Aganland, 12 régiments sur 111 sont sur leur emblème par défaut : les autres ont été créés avec d'autres icônes de types, modifiées ensuite par `set_unit_type` sans toucher aux régiments, ce qui est l'état que FMG 1.158 attend (seuls ceux restés sur l'emblème par défaut suivent). Essai d'édition sur Aganland 17h42 : `rename_unit_type` (77 régiments), `set_good_production` avec `depositYield`, `add_good` avec `depositYield` ; fichier écrit puis relu, seuls les blocs 1 et 14 changent, l'ordre des clés d'un bien (`depositYield` juste après `deposits`) respecte l'éditeur.

**Non fait ici** (outils et banc du dépôt de développement, absents de la copie construite) : `fmg_layout_check.py` et `fmg_since.py`, la suite de tests, le banc de rechargement dans FMG 1.158.0 (`tests/test_bench*.py`, `test_repair.py`). Les 3 réparations ajoutées et le portage de `rename_unit_type` n'ont donc pas été confrontés au banc. À faire dans une session Claude Code ouverte dans le dépôt.

**Cartes 1.157.0** : désormais « plus anciennes » que la version supportée, donc en lecture seule dans le plugin (le format est pourtant identique). Les ouvrir et les ré-enregistrer dans FMG 1.158 suffit.

## Mise à jour vers FMG 1.159.0 (2026-11-26)

Commit `27f484f36a7570ca3698c0758f9a751acc0db92d` (étiquette `v1.159.0`, 2026-11-26), comparé au commit `18795e9` de la 1.158.0.

**Cartes réelles en 1.159.0** (Aganland 26-11, enregistrée par Florian, avec trois batailles jouées dans le nouveau simulateur, et la même carte exportée par le connecteur depuis l'application) :
- 57 blocs, tous les contrôles de la lib passent, aucun diagnostic ;
- tous les blocs JSON relus puis réécrits par la lib redonnent le fichier à l'octet, bloc 56 compris (batailles avec rediffusion de plusieurs dizaines de Ko) ;
- les types d'unités n'ont plus `power` : les six types d'Aganland ont été convertis par FMG en gardant leur puissance (2, 3, 2,5, 18, 60, 0,5) ;
- l'ancienne chronique est devenue l'événement « Relations history » ; 35 événements : 19 guerres (5 en cours), 12 vassalités, 3 batailles, 1 libre.

**Code de FMG comparé** (`git diff 18795e9 27f484f`) : `save.ts` et `load.ts` (bloc 56 `events`), `auto-update.ts` (palier 1.159.0, `migrateHistory`, et conversion des types d'unités), `map-repair.ts` (points de rivière, liaisons de routes vers une cellule absente, histoire), `events.ts` et `dates.ts` (nouveaux), `states-generator.ts` (`setRelation` → `followRelations`, plus de chronique ni de `campaigns`), `burgs-generator.ts` (`setCapital` → `logAct`), `provinces-generator.ts` (cession, indépendance), `military-generator.ts` (`remove`, `attach`, `split`, `getEmblem`, `getBattleUpkeep` en racine carrée, réserve de 30 %), `military-units.ts` (`getUnitPower`, `upgradeLegacyMilitaryUnit`, nouveaux types par défaut), `options-schema.ts` (`militaryUnit`, réglages du simulateur), `goods-generator.ts` et `good-editor.ts` (`clustering`, `minPop`, `maxPop`), `notes.ts` (note d'un événement). `map-integrity.ts` est identique.

**Banc différentiel avec le code de FMG** (vitest dans un clone de la 1.159.0, `pack` et `options` chargés depuis Aganland) : les mêmes éditions jouées par FMG (`States.setRelation`, `Events.add`, `Events.update`, `Events.remove`, `Events.logAct`, `Military.remove`) et par la lib donnent un bloc 56 **identique à l'octet** et la même diplomatie, sur deux séquences (paix, déclaration de guerre défaite le jour même puis refaite, alliance puis vassalité, retour à la neutralité, ajout daté à la minute, déplacement de date, changement de genre, notes, suppressions avec parties, refus attendus). `getUnitPower` et `upgradeLegacyMilitaryUnit` donnent les mêmes valeurs pour tous les types, `getEmblem` le même emblème pour les 111 régiments.

**Non fait ici** : le banc de rechargement complet dans l'application (charger une carte éditée dans FMG puis la ré-enregistrer) n'a pas pu être lancé depuis le chat ; `split_regiment`, `set_capital` (groupe des villes) et `clustering` n'ont pas été confrontés à FMG au-delà de la lecture du code.

**Cartes 1.158.0** : désormais « plus anciennes », donc en lecture seule (56 blocs, sans histoire). Les ouvrir et les ré-enregistrer dans FMG 1.159 suffit : FMG convertit leurs guerres, vassalités et chronique.

## Mise à jour vers FMG 1.163.0 (2026-12-20)

Commit `6724489453d619e035779b131d612e0676ac5eb4` (étiquette `v1.163.0`, 2026-12-19), comparé au commit `27f484f` de la 1.159.0. Les versions 1.160.0 à 1.162.1 sont couvertes par la même comparaison.

**Cartes** : 12 cartes au format 1.163.0, écrites par FMG 1.163.0 servi en local : une carte neuve, et onze cartes de versions plus anciennes qu'il a migrées (1.108.12, 1.134.0, 1.152.1, quatre en 1.157.0, une en 1.158.0, une en 1.159.0, deux en 1.161.0, dont celles de Florian). Aucune n'a encore été enregistrée depuis le site de FMG.
- 57 blocs, table conforme (57/57, types 20/20), aucun diagnostic d'erreur ;
- tous les blocs relus puis réécrits par la lib redonnent le fichier à l'octet ;
- FMG recharge et ré-enregistre à l'identique (blocs 0 et 5 à part) neuf d'entre elles. Pour les trois venues d'avant la 1.153 (1.108.12, 1.134.0, 1.152.1), il réordonne des clés du bloc 1 (groupes d'étiquettes) au premier ré-enregistrement, sans qu'on les ait éditées.

**Banc différentiel dans l'application** (FMG 1.163.0 piloté dans Edge) : 61 éditions jouées par FMG et par la lib sur quatre cartes (neuve, 1.157.0, 1.161.0 et 1.134.0 migrées). 60 fichiers identiques à l'octet, blocs 0 et 5 à part ; le 61ᵉ diffère par le seul réordonnancement ci-dessus. Les 61 fichiers de la lib se rechargent sans réparation ni règle d'intégrité de plus que leur source. Couvert : noms et sens, adjectifs, base de culture, capitale, villes, états, provinces, cultures, religions, régiments, types d'unités, biens par climat, gisements, histoire, diplomatie, marqueurs, zones, étiquettes, règles, légendes, calques, finances, tarifs, marchés.

**Adjectifs d'états** : `getAdjective` tire au sort dans une suite propre au nom (FNV-1a puis mulberry32). Le portage donne le même adjectif que FMG pour 1 508 noms sur 1 508.

**Anciennes cartes** (`legacy.py`), comparées à la carte migrée par FMG, pour 11 cartes : états, provinces, cultures, religions, régiments, marqueurs, zones, rivières, routes et notes identiques ; villes identiques, sauf `production` sur la carte 1.108.12 (FMG écrit une liste vide, la lib laisse le champ absent). Écarts voulus :
- histoire : la lib garde toutes les guerres passées (FMG n'en garde qu'un échantillon) et n'invente pas de date pour les conflits et vassalités qui n'en ont pas ;
- marchés et biens d'une carte d'avant la 1.124 : absents (FMG les génère) ;
- densité des icônes de biomes, prix du transport et développement des biens d'avant la 1.157 : non calculés ;
- règles sonores des bases de noms personnalisées : non converties.

Ne sont pas confrontées à une vraie carte les versions intermédiaires sans carte de test (1.109 à 1.133, 1.135 à 1.151, 1.153 à 1.156, 1.160, 1.162) : elles suivent les mêmes paliers.

**Constats sur FMG**
- La classe de Köppen d'une cellule n'est pas dans le fichier : FMG la tire du climat de chaque mois, qu'il recalcule au chargement. Le fichier ne garde que la température et la pluie de l'année (blocs 8 et 11).
- Les versions 1.108.12 et 1.134.0 n'ont pas d'étiquette : commits `538cc34` et `4b89b39`.
- `isSafeHtml` (contrôle des notes) est identique à la 1.159.0.

## Passage à la 1.164.0 (2026-12-29)

Carte générée par FMG 1.164.0 (graine 424242) : 57 blocs, contrôles sans erreur, blocs JSON réécrits à l'octet. Huit cas comparés à FMG lancé en local (aucune édition, renommer une ville et un État, population, bâtiment, note, relation, multiplicateur de biome) : aucun écart hors en-tête, avant comme après rechargement, `FMG.MapIntegrity.check()` vide. Les autres éditions n'ont pas été refaites au banc ; le wiki embarqué reste celui de la 1.163.0.
