---
name: orbat-nommage
description: "Conventions de nommage des formations militaires réelles (Allemagne, États-Unis, Royaume-Uni, URSS-Russie, France, XIXᵉ s. à nos jours), organisation de mission (Kampfgruppe, Task Force, BTG, GTIA), vocabulaire des échelons. Déclencher IMPÉRATIVEMENT pour /orbat-nommage, /orbat-nom ; nommer ou numéroter une unité réelle ou dans le style d'une armée ; décoder 3./IR 9, B/1-5 IN, II./AR 155, 501e RCC, TEILE/PIONIER-REGIMENT 2 ; « J » sauté, « Abteilung », « squadron » US vs UK, « escadron » ; un échelon dans une autre langue ; une nomenclature maison pour un ORBAT fictif. Codes et acronymes du système de Florian → acronyme ; structure et effectifs → orbat-historique."
metadata:
  version: "1.0"
---

# ORBAT Nommage — conventions de désignation des formations

Décrire, décoder et appliquer les **mécaniques de nommage** des unités (compagnie → régiment → division) de plusieurs armées et époques, et en dériver une nomenclature maison cohérente. Objet : le **libellé** de l'unité, pas son contenu (structure et effectifs : `orbat-tools:orbat-historique` ; codes maison : `orbat-tools:acronyme` ; fichier ORBAT : `orbat-tools:orbat-json` / `orbat-xlsx`).

## Cadre général — les 6 axes de décision

Toute nomenclature réelle se ramène à six choix : **grille de lecture de tout le reste et base de toute règle maison**. Face à une demande, répondre d'abord aux 6 axes, puis décliner.

| # | Axe | Question posée |
|---|-----|----------------|
| A1 | **Codage de l'échelon** | Numéro, lettre, nom propre ou titre d'honneur à chaque niveau ? |
| A2 | **Continuité de la numérotation** | Les sous-unités repartent-elles de 1 à chaque échelon, ou la numérotation est-elle continue à travers l'unité mère ? |
| A3 | **Encodage de l'arme** | L'arme est-elle dans le nom ? Si oui, **avant ou après** le numéro ? |
| A4 | **Séparateur typographique** | `.` `/` `-` virgule, fraction… |
| A5 | **Élément de commandement** | Comment nomme-t-on l'état-major / la compagnie de commandement ? |
| A6 | **Couche organisation de mission** | Une désignation temporaire (task force / groupement) par-dessus la structure fixe ? |

## Tableau de synthèse (6 axes × 5 nations)

| Axe | 🇩🇪 Allemagne | 🇺🇸 États-Unis | 🇬🇧 Royaume-Uni | 🇷🇺 URSS/Russie | 🇫🇷 France |
|-----|:---:|:---:|:---:|:---:|:---:|
| **A1** Bataillon | 🔢 romain | 🔢 arabe | 🔢 arabe | 🔢 arabe | 🔢 arabe |
| **A1** Compagnie | 🔢 arabe | 🔤 lettre (J sauté) | 🔤 lettre / 🏷️ nom | 🔢 arabe | 🔢 arabe |
| **A2** Numérotation cie | ➡️ continue (WWII/NVA) · 🔄 remise à 0 (RFA) | ➡️ continue | variable | 🔄 par unité | 🔄 remise à 0 · réserve continue |
| **A3** Arme dans le nom | ✍️ oui, **après** n° | ✍️ oui | 🏷️ identité régimentaire | ✍️ oui | ✍️ **sigle**, ordinal **devant** |
| **A4** Séparateur | `.` `/` | `-` `/` | virgule / « of » | virgule | ordinal « e » · fraction `/` (génie 1914-18, FR-5) |
| **A5** Commandement | Stabskompanie (SK) | HHC/HHT/HHB | HQ Company | cellule *upravlenie*/*shtab* + unité de transmissions (RU-10) | Cie/escadron de commandement |
| **A6** Couche mission | Kampfgruppe | Task Force / Team | Battlegroup | OMG / BTG | GTIA / SGTIA |
| **Honneurs** | rare | surnoms d'unité | 🎖️ dans le nom | 🎖️ empilés dans le nom | 🎖️ sur le drapeau (hors nom) |

**Légende :** 🔢 numéro · 🔤 lettre · 🏷️ nom propre/tradition · ➡️ continue · 🔄 remise à zéro · ✍️ arme encodée dans le libellé · 🎖️ titre d'honneur.

**Organisation de mission (A6)** : une **surcouche** temporaire, jamais un remplacement de la désignation permanente (les unités constitutives gardent leur nom). Pour le critère doctrinal US (FM 3-90.2), la logique de nommage par nation et les groupements OTAN (JTF / CTF / CJTF), lis `references/organisation-mission.md`.

## Fichiers de référence

Lire le fichier pertinent **avant de répondre**, plutôt que de citer de mémoire :
- `references/nations.md` : **table de référence unique du vocabulaire des échelons** pour tout le plugin (FR/US/UK/DE/RU, du groupe de combat au groupe d'armées, variantes par arme ; `orbat-historique` y renvoie), **règles typographiques transverses** (TR-1…TR-6 : forme du numéro selon l'échelon, place de l'arme, termes non traduits) et **règles codées par nation** (DE-1…DE-16, US-1…US-13, UK-1…UK-7, RU-1…RU-10, FR-1…FR-14), avec exemples canoniques.
- `references/pieges.md` : pièges, faux amis et collisions (« squadron » US ≠ UK, « troop » US ≠ UK, « Gruppe » à trois sens, « escadron » avant/après 1815, « Abteilung », lettre « J », numérotation continue allemande, renumérotations françaises), **points où les sources divergent**, deux annexes de décodage d'exemples réels (dont les cas d'école WARNO).
- `references/sources.md` : sources par nation et par fiabilité (🥇 institutionnel · 🥈 encyclopédique · 🥉 communautaire), note de fiabilité à respecter avant d'affirmer un « pourquoi », sources effectivement lues, **pistes non couvertes**.
- `references/organisation-mission.md` : groupements temporaires (Kampfgruppe, Task Force / Team, Battlegroup, OMG / BTG, GTIA / SGTIA, JTF / CTF / CJTF), champ « task force » de la symbologie APP-6.

**Périmètre :** formations **terrestres**. Seule exception, la Luftwaffe (DE-15, même notation à slash allemande). Ne pas extrapoler aux marines ni aux forces aériennes modernes.

## Procédures

### Décoder une désignation existante

1. Repérer l'**école** au séparateur et au type de chiffre : `./` + romain → 🇩🇪 ; lettre de compagnie → 🇺🇸/🇬🇧 ; ordinal devant + sigle → 🇫🇷 ; empilement d'honneurs ou `v/ch` → 🇷🇺.
2. Ouvrir `references/nations.md` à la section de la nation, appliquer les règles dans l'ordre A1 → A6.
3. Vérifier systématiquement `references/pieges.md` avant de conclure : la plupart des erreurs de lecture viennent de là (7ᵉ compagnie ≠ 7ᵉ bataillon, squadron US ≠ UK…).
4. Restituer : échelon, arme, unité mère, et ce que le libellé **ne dit pas**.

### Nommer une unité « à la manière de » X

1. Fixer nation et époque (Wehrmacht ≠ Bundeswehr, France d'avant 1815 ≠ après).
2. Dérouler les 6 axes depuis le tableau de synthèse, puis les règles détaillées de la nation.
3. Produire le nom **long officiel** et la **contraction d'usage** quand l'école en a une (`3./IR 9`, `B/1-5 IN` ; `18/1` seulement pour le génie français de 1914-18, FR-5).
4. Signaler toute collision créée (numéro déjà pris, lettre interdite).

### Construire une nomenclature maison (ORBAT fictif)

1. Faire choisir une valeur pour chacun des 6 axes, en proposant une école existante comme base plutôt que d'inventer à vide.
2. Vérifier la **cohérence interne** : A2 « continue » impose de figer le nombre de sous-unités par échelon ; A3 « arme après le numéro » interdit l'ordinal en tête.
3. Écrire la règle en codes numérotés réutilisables (format de `references/nations.md`), avec 3 exemples déclinés du haut en bas de la hiérarchie.
4. Si le projet de Florian utilise déjà le système de codes maison, croiser avec `orbat-tools:acronyme` avant de figer : ce skill donne la *forme* du libellé, `acronyme` donne les *codes*.

## Règles de rigueur

- Jamais une règle nationale de mémoire seule quand un détail précis est en jeu : ouvrir `references/nations.md`.
- **Nation ou époque hors corpus** (Italie, Japon, Autriche-Hongrie, Pologne, armées non européennes…, ou période non couverte) : **recherche web obligatoire**, URL lues citées, grille des 6 axes appliquée au résultat. Rien de solide, ou outil web indisponible : le dire et donner une réponse marquée **« non vérifié »**, jamais une extrapolation silencieuse depuis une école voisine.
- Un ORBAT **daté** se lit avec le vocabulaire de sa date (*Eskadron* avant la Wehrmacht, *Schwadron* ensuite ; *escadron* avant/après 1815). Une désignation n'est valable qu'à une **date** : toujours situer l'époque avant de trancher.
- **La mécanique** de chaque système concorde entre toutes les sources ; les *justifications historiques* beaucoup moins. Distinguer les deux et signaler une explication qui relève du folklore (cas type : le « J » sauté aux États-Unis).
