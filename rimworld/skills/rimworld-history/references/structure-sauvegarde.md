# Où sont les données dans une sauvegarde `.rws` (RimWorld 1.7)

Relevé le 21 déc. 2026 sur « Technopelle 2.rws » (143 Mo, 1.7.5041, 262 mods). Racine : `savegame`.

## Méta et temps

| Donnée | Chemin |
|---|---|
| Version du jeu | `meta/gameVersion` |
| Mods actifs | `meta/modIds/li`, `meta/modNames/li` (même ordre) |
| Ticks de partie | `game/tickManager/ticksGame` |
| Début de partie (ticks absolus) | `game/tickManager/gameStartAbsTick` |
| Graine du monde, tuile de départ | `game/world/info/seedString`, `game/info/startingTile` |
| Pions proposés au départ | `game/info/startingAndOptionalPawns/li` (`Thing_<id>`) |

Identifiant de partie du script : empreinte de graine + tuile + `gameStartAbsTick` + faction joueur.

## Journaux du jeu

| Donnée | Chemin | Temps |
|---|---|---|
| Lettres, messages, dialogues | `game/history/archive/archivables/li` (`Class` = StandardLetter, NewQuestLetter, ChoiceLetter_*, Message, ArchivedDialog) | lettres : `arrivalTick` (ticks de partie) ; messages : `startingTick` ; dialogues : `createdTick` ; absent = tick 0 |
| Récits (tales) | `game/taleManager/tales/li` (`def`, `id`, `pawnData` / `firstPawnData` / `secondPawnData` avec nom complet) | `date` en ticks **absolus** |
| Journal social | `game/playLog/entries/li` (`intDef`, `initiator`, `recipient`, `logID`, `rulesInit0` si Psychology) | `ticksAbs` |
| Journal de combat | `game/battleLog/battles/li/entries/li` (`Class` BattleLogEntry_*, `transitionDef`, `ruleDef`) | `ticksAbs` |
| Quêtes | `game/questManager/quests/li` (`name`, `description`, `appearanceTick`, `acceptanceTick`) | ticks de partie |
| Graphiques | `game/history/autoRecorderGroups/li/recorders/li` : `records` = base64 de float32 petit-boutiste ; `recordsDeflate` = même chose compressé en deflate brut | ≈ 1 point / 30 000 ticks |

## Monde et pions

| Donnée | Chemin |
|---|---|
| Factions | `game/world/factionManager/allFactions/li` (`loadID` → `Faction_<loadID>`, `def`, `name`, `relations`) |
| Faction joueur | `def` = PlayerColony, PlayerTribe, GravshipCrew… ; son `name` peut être vide (prendre alors le nom de la colonie) |
| Idéologies | `game/world/ideoManager/ideos/li` (`id` → `Ideo_<id>`) ; idéologie de la faction : `ideos/primaryIdeo` |
| Pions | tout élément `thing` ou `li` ayant `kindDef` et `ageTracker`, où qu'il soit |
| — sur la carte | `game/maps/li/things/thing` |
| — morts | `game/world/worldPawns/pawnsDead/li` (pas de date de mort) |
| — pions du monde | `pawnsAlive`, `pawnsMothballed` (ex. candidats de départ non retenus, proches) |
| — hors carte avec la colonie | `game/world/worldObjects/worldObjects/li/occupants/li` (avant-postes, caravanes, vaisseau) |
| Fiche d'un pion | `name` (NameTriple first/nick/last ou NameSingle), `story/childhood`, `story/adulthood`, `story/traits/allTraits/li`, `skills/skills/li` (niveau absent = 0), `social/directRelations/li`, `healthTracker/hediffSet/hediffs/li`, `ideo/ideo`, `genes/xenotype`, `guest/hostFaction` (prisonnier), `guest/slaveFaction` (esclave) |
| Compteurs (records) | `records/records/vals/li` : valeurs **sans nom**, inexploitables sans les définitions du jeu |
| Noms de pions disparus | `game/relationshipRecords/records/values/li` |
| Déjà vu par le joueur | `social/everSeenByPlayer` du pion : écrit seulement s'il vaut `False` ; absent = déjà vu |
| Pions d'une caravane | `worldObjects/li[@Class="Caravan"]/pawns/innerList/li` : références `Thing_<id>` ; les fiches sont dans `worldPawns/pawnsAlive` |
| Éléments cachés | quête : `hidden` = `True` ; état de santé : `visible` = `False` ; étranger recruté : bloc `creepjoiner` (ne jamais extraire) |
| Bâtiments du joueur | `maps/li/things/thing` avec `faction` = faction du joueur, hors `Pawn` : `id`, `pos` « (x, 0, z) », `health`, `stuff`, `spawnedTick` (tick de construction) |
| Bâtiments rangés | `Class="MinifiedThing"` : l'objet et son `id` d'origine sont dans `innerContainer/innerList/li` |
| Lieu d'une lettre | `lookTargets/targets/li` : « (x, 0, z), Map_<uniqueID> » ou `Thing_<id>` |

## Mods

| Mod | Emplacement | Contenu |
|---|---|---|
| Colony History (`cruesoe.colonyhistory`) | `li Class="ColonyHistory.ColonyHistoryRecord"` dans les composants du jeu | `entries/li` : `tick`, `category` (Message, Research, Arrival, Death, Relationship, Milestone, Era…), `kind`, `label`, `text`, `pawnIds`, `pawnNames`, `value`, `reconstructed` ; plus `knownMembers`, `peakWealth`… |
| RimLore (`cavan.rimlore`) | `li Class="ColonyChronicle.ChronicleComponent"` + dossier `Rimlore/<colonie>_<id8>/chronicle-data.js` | dans la sauvegarde : `entries/li` (`tick`, `category`, `subtype`, `label`, `text`, `date`, `pawnIds`) ; dans le JS : une ligne `C({...});` par objet, `t` = session, event, combat, battle, snap (fiche complète d'un colon, en français), ideo |
| RimStory (`mlie.rimstory`) | `li Class="RimStory.Saves"` | `RS_EventsLog/li` (grandes menaces : faction + date en texte), `RS_DeadPawns/li` (souvent `null`) |
| RimLogging | dossier `RimLogging/*.log` hors sauvegarde | journal technique (erreurs, patches), pas d'histoire de colonie |

Volumes mesurés : Colony History ≈ 48 Ko et RimLore ≈ 92 Ko dans une sauvegarde de 134 Mo de texte, après environ 18 jours de jeu.
