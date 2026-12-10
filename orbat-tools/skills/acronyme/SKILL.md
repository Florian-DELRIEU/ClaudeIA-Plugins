---
name: acronyme
description: "Nomenclature militaire modulaire V4 (extensions V5 en cours) : codes maison de Florian pour types, rôles et armements. Déclencher IMPÉRATIVEMENT pour /acronyme, un acronyme militaire, un code de véhicule, d'unité, de navire, d'aéronef, de structure ou de personnage ; nommer, classifier, identifier, vérifier ou étendre un élément du système, même depuis un matériel réel ; vaisseaux spatiaux du projet sci-fi Cosmotter ; même simple : « c'est quoi le code pour X ? », « Y entre-t-il en conflit avec Z ? », « comment noter un transport de troupes ? ». Libellés d'unités réelles et nomenclature de formations → orbat-nommage ; ORBAT JSON entier → orbat-acronymize."
metadata:
  version: "1.1"
---

# Système de Nomenclature Militaire V4

*Version 1.1 — dernière révision : 2026-11-09.*

> ⚠️ **Avant toute proposition ou validation de code** : lire `decisions.md` (état courant : décisions établies, cas confirmés, désambiguïsation positionnelle, collectifs, codes non résolus) et appliquer `procedures.md` (8 procédures de validation). Ne jamais rouvrir un cas tranché ni reproduire un revirement.
> **Outils obligatoires** : avant de proposer un code `X`, `python scripts/check.py --code X` (existe-t-il ? sous quels sens ? doublon ?) ; après toute modification du skill, `python scripts/build_index.py` puis `python scripts/check.py` (0 erreur exigée).
> `chronologie.md` (historique daté) : **ne pas le lire en entier**, y chercher un code précis (`grep -n "CODE" chronologie.md`).

## Principe général

Format : `{Type(Précision)} - {Rôle/Armement} - {Rôle/Armement} - …`. Le **Type** donne la catégorie (véhicule, unité, structure) ; les **Rôles/Armements** suivent par importance décroissante. L'ordre est sémantique : `L.AA-REC` ≠ `REC-L.AA`.

## Règles cardinales (gouvernance globale)

Elles priment sur toute interprétation locale.

### 1. Combinabilité totale, sans jugement sémantique

Tout Type et tout Rôle/Armement se combinent librement (un **bassin unique** pour les Types, un pour les Rôles/Armements, cross-domaine). Le système ne valide que la justesse **structurelle** (séparateur, doublon interdit, fusion déclarée…), jamais la plausibilité. La question est « comprend-on ce que ça signifie ? », pas « est-ce sensé ? » : `MT-CAS`, `BB-AGR`, `A-FUC` sont valides. **Ne jamais** déclarer invalide une combinaison pour absurdité : seule une faute de construction invalide.

### 2. Officiel vs Alternatif (lecture vs écriture)

Un acronyme à plusieurs notations a **UN SEUL officiel**, choisi dans l'ordre : 1) **strictement unique** dans son bassin, même hors contexte (non négociable, sauf liste fermée ci-dessous) ; 2) **le plus compact** des candidats uniques (départage par cohérence).
- **Lecture** : décoder l'officiel **et** toutes ses alternatives. **Écriture** : l'officiel seul.
- Les alternatives peuvent se heurter entre elles (le contexte tranche) : ne signaler que les collisions entre **officiels** (`procedures.md` P2).

**Exceptions — liste fermée (2026-10-10)** : officiels pour plusieurs sens d'un même bassin, départagés par la **position** ou le **Type porteur**. Pour Florian, « ce sont plus une réécriture du même acronyme dans une section différente, mais ça signifie la même chose ». Ne pas les signaler en P2, ne pas les rouvrir, rien ajouter sans Florian (détail : `decisions.md` § 2 et § 3).

| Code | Sens départagés | Départage |
|---|---|---|
| `TA` | Tank amphibie (Type) · Observation artillerie (Rôle) · Acquisition (groupement) | Position |
| `RAD` | Guidage `(RAD)` · Transmission `-RAD` (groupement) · Radar (Rôle naval) | Position |
| `T` | Tank (Type) · Torpilleur (Rôle isolé) · Traçante (suffixe `.T`) | Position |
| `MUN` | Cargaison de munitions (véhicule) · Élément d'approvisionnement (personnel) | Type porteur |
| `CAV` | Monture (Type) · Cavalerie (Rôle/groupement) | Position |
| `G` | Obusier (armement) · Gunship (rôle aérien) | Type porteur |
| `F` | Fusil (armement) · Fusilier (rôle) | Type porteur |
| `C` | Canon · Canonnier (Rôles) ; Croiseur (Type naval) | Position / Type porteur |
| `ART` | Artillerie · Bombardement côtier | Type porteur |
| `MA` | Marines (groupement) · Soutien amphibie (Rôle naval) | Domaine |
| `EXC` | Extraction (groupement) · Exploitation-minage (structure) | Domaine |
| `ESC` | Escadron (terrestre/maritime) · Escadrille (aérien) | Domaine |

<!-- exceptions-regle-2: TA RAD T MUN CAV G F C ART MA EXC ESC -->

> Convention de travail : `*` devant l'officiel retenu dans les listes de travail (ex. `-B / *ARM`), retiré une fois l'officialisation faite.

### 3. Type par défaut pour tout acronyme isolé

Le premier élément est **toujours** un Type : un acronyme **seul** se lit comme un Type, même s'il existe aussi en Rôle (`CA` seul = **Croiseur lourd**, pas Canon Automatique).
- **Lecture** : code isolé existant en Type et en Rôle → Type. Code n'existant **qu'en** Rôle → lu comme ce Rôle **seulement si Florian a signalé** que le contexte permet d'omettre le Type ; sinon, Type sous-entendu.
- **Écriture** : toujours inclure le Type ; jamais un code Rôle seul sauf ordre explicite.

### 4. Aucune réservation par contexte (époque, univers, thème)

Une table, section ou titre (« Médiéval », « SF », « Cosmotter »…) n'est qu'un classement de confort, **jamais** une contrainte d'usage : un acronyme sert dans n'importe quelle époque ou univers dès que ce qu'il décrit correspond.
- Seule une restriction **écrite dans la description de l'acronyme lui-même** indique un contexte (ex. `VOL` = « souvent 1800s », `infanterie.md`), et reste une indication typique, pas un verrou.
- Les univers fictifs (Warhammer 40K, Cosmotter…) ont fait naître des acronymes (surtout spatiaux) sans les réserver (§ Extensions spatiales).
- `lexique.json` / `lexique-40k.json` sont des **outils de recherche par contexte de matériel**, pas des définitions concurrentes : un code a le même sens dans les deux.

> Actée le 2026-08-16 (`decisions.md` § 1, `chronologie.md`).

## Autorité de validation — Florian seul

**Claude vérifie, ne valide ni n'ajoute jamais unilatéralement** : il identifie les conflits, signale les redondances, propose des alternatives argumentées. Adopter un acronyme et le journaliser (lexique, table) appartient à Florian seul. Sans sa confirmation, un acronyme discuté reste une **proposition vérifiée** : ni « Décisions établies », ni lexique, ni acquis ensuite. Étapes concrètes : `procedures.md`.

## Workflow de vérification

À chaque acronyme proposé ou demandé :
1. **Catégorie** : Type ? Rôle ? Armement ? Structure ?
2. **Conflit** dans la même catégorie : `python scripts/check.py --code X` (pas deux officiels identiques hors exceptions de la règle 2, `procedures.md` P2).
3. **Cohérence positionnelle** (un même acronyme en Type et en Rôle est permis).
4. **Décisions établies** (`decisions.md` § 1) ; cas confirmés (§ 2) et non résolus (§ 5).
5. **Séparateur** : `-` reconditionnement · `/` coexistence distincte · `.` fusion.
6. **Alternatives** justifiées en cas de conflit.
7. **Redondances** (ex. `AN` superflu si l'armement implique l'anti-navire ; non-redondance Type→Rôle).
8. **Absence au lexique** (2026-07-30) : si le code ou un composant `parts` ne figure ni dans `identification/lexique.json`, ni dans `lexique-40k.json`, ni dans `chassis-types.md`, le dire, jamais en silence. Ex. « `X-Y` n'existe pas encore au lexique : composé à la volée, à journaliser si tu valides ».

## Grammaire — résumé

Dès qu'on compose un code, lire **`references/grammaire.md`** (règles complètes, exemples, cas limites).

| Séparateur | Sens | Exemple |
|---|---|---|
| `-` | Rupture de configuration (reconditionnement obligatoire) ; délimite aussi Type↔Rôle | `AA - CAS - REC` |
| `/` | Coexistence distincte, simultanée | `REC / MG` |
| `.` | Fusion : un seul objet, deux natures | `SW.PW` |
| `()` | Précision circonstancielle (propulsion, cargaison, variante) | `A(J-SS)`, `TR(H₂O)` |

- **Gabarits** : `.L` / `.M` / `.H` / `.SH`, seuls universels, fusionnés par `.` sur tout Type ou armement (`CH.L`, `C.H`, `V.H`). Les codes à lettre collée (`VL`, `TL`, `LMG`…) sont des atomes déclarés, jamais un modèle.
- **Calibre** : `ACR.#` (`C.90`, `CA.20`) ; `ACR#` collé = nombre physique (roues, pattes) ; `#ACR` = nombre de tubes.
- **Portée** : `___` (court, sans code) · `MRG` · `LRG` · `SLRG` · `XRG`.
- **Fusions** : atomiques, non chaînables, existent seulement si déclarées ; non-redondance Type→Rôle (`TD-AT` est une faute) ; `SPG` et `ART` exclusifs.
- **Doublons** : jamais deux officiels identiques dans un bassin (hors règle 2) ; Type et Rôle peuvent partager un code, la position tranche.
- **Pas de grammaire générative `V*`** (supprimée le 2026-08-09) : chaque code `V*` est déclaré.

## Renvois

- **Décoder** : `references/INDEX.md` (index généré par bassin, officiels et alternatifs, `scripts/build_index.py`) ; `scripts/check.py --code X` (tous les sens d'un code) ; `scripts/tables.py` (lecteur des tables, partagé avec `orbat-json`). Tables : `references/terrestres.md` (terrestres et hélicoptères), `aeriens.md`, `maritimes.md` (navires et vaisseaux spatiaux), `infanterie.md` (personnages, grades, rôles, armes, munitions), `structures.md` (bâtiments, zones), `groupements.md` (échelons, types d'unités), `materiaux.md` (matériaux, ressources), `grammaire.md` (**règles de composition** : séparateurs, duplication, gabarits, portée, notation numérique, fusions, `C`/`CA`, calibre).
- **Attribuer un code à un matériel réel** : `identification/lexique.json` (registre désignation réelle ↔ code, **à consulter en premier**) ; `lexique-40k.json` (univers fictifs, 40K, Cosmotter : outil de recherche, pas frontière de sens, règle n°4) ; `METHODE.md` (châssis → Type, pipeline, arbitrage « plus évident ») ; `chassis-types.md` (table châssis → Type, multi-nations) ; `personnel.md` (éléments de personnel) ; `entrainement.md` (mode entraînement : noms → identification notée sur 5).
- **Gouvernance** : `decisions.md` (**à lire avant toute proposition**) ; `chronologie.md` (journal daté : motifs, revirements, fichiers touchés ; par recherche seulement) ; `procedures.md` (**8 procédures** quand Florian acte une décision).
- **Hors périmètre** : libellés d'unités réelles → `orbat-nommage` (fait foi pour le vocabulaire des échelons réels) ; ORBAT entier → `orbat-acronymize` ; structure du JSON → `orbat-json`.

## Extensions spatiales (introduites via le projet Cosmotter)

Cosmotter a été l'**occasion** de ces acronymes, sans les **réserver** (règle n°4) : `VG` Antigrav · `TG` Char antigrav · `SC` Spacecraft · `ORB` Orbiteur · `CS` Capital ship · `SF` Chantier naval.
Transposition doctrinale naval → spatial (logiques, pas des acronymes) : géographie côtière et menaces en 2D ne se transposent **pas** telles quelles ; sous-marin → vaisseau furtif et hiérarchie d'escorte **se transposent**.

## Philosophie de conception

S'appuyer sur la terminologie militaire existante quand c'est naturel (LMG, SPAA, MBT, BLR…), adapter ou remplacer un acronyme trop long, redondant ou mal intégrable ; un sigle « brut » (MEDEVAC) reste **exceptionnel et localisé**.
- **Concision** : le sens implicite de l'outil ou du Type n'est pas répété (`BLR` implique breacher, pas de `BRH.BLR` ; famille BRH dans `references/grammaire.md`).
- **Non-redondance** : un rôle déjà porté par le Type n'est pas réécrit.
