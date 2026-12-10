---
name: orbat-json
description: "Lit, écrit, restructure et analyse les ORBAT JSON d'orbat-mapper.app (`type: \"ORBAT-mapper\"`) ; décode et compose les sidc APP-6D/2525. Pour /orbat-json, /orbat, /orbat_maker, /orbat-compact, un `.json` ou une image d'ORBAT ou de symboles militaires : créer, lire, compter matériel, personnel, ravitaillement, image → JSON, scénario temporel (déroulement d'une bataille), géoréférencer une carte historique, condenser, regrouper sous un nouvel échelon, visibilité par zoom ; « combien de chars ? », « lis cet ORBAT », « c'est quoi ce symbole ? ». Interface du site → orbat-app ; classeur ODIN → orbat-xlsx ; conversion en acronymes → orbat-acronymize ; symbole personnalisé → orbat-symboles."
metadata:
  version: "1.1"
---

# ORBAT JSON — lecture, écriture, restructuration (format orbat-mapper.app)

Libellés réels des formations (vocabulaire et numérotation d'échelons par armée) → `orbat-nommage`. Origine du skill et historique de ses règles : `references/historique-decisions.md`.

## Source unique des acronymes — `orbat-tools:acronyme`

> 🔴 **RÈGLE ABSOLUE (Florian, août 2026) — dès qu'un acronyme est nécessaire,
> invoquer `orbat-tools:acronyme`** (outil `Skill`), quel que soit le champ (`name`,
> `shortName`, `equipment`, `personnel`, `description`) et l'échelon. Aucune autre
> source : ni mémoire, ni codes vus plus haut dans la conversation, ni ORBAT
> antérieur, ni table locale, ni sigle « évident ». Le besoin d'un acronyme est le
> déclencheur : on s'arrête, on charge le skill, on cherche, puis on écrit.

1. Invoquer le skill — étape d'exécution, jamais dispensée au motif qu'on « connaît
   le système ».
2. Chercher dans l'ordre de `references/naming.md` § 7.1 (`../acronyme/references/INDEX.md`
   → lexiques → tables thématiques → `METHODE.md`).
3. Code trouvé → l'écrire tel quel. Code absent → **ne rien inventer** : cas § 7.2,
   soumis à Florian, on attend son arbitrage.

Ce skill ne contient **aucune liste d'acronymes**, ni dans les `.md` ni en dur dans
les scripts (elle divergerait dès la prochaine décision dans `acronyme`). Il n'y a
**aucune exception** : l'ancienne table d'abréviations de prose du champ `name` est
supprimée — `name` s'écrit en mots français entiers ou avec un code officiel
(naming.md § 7.6).

**Lecture ou écriture.** Pour **lire** un ORBAT existant (Tâches 1, 3, 5), s'appuyer
sur les descriptions du catalogue du fichier ; ne charger `acronyme` que si Florian
demande de décoder ou valider un code (un ORBAT reçu peut employer des codes hors
système). Pour **écrire** (Tâche 4, toute nouvelle entrée de catalogue, tout
`shortName`, tout code cité en `description`), charger `acronyme` systématiquement,
en étape 1.

## Références (à lire selon la tâche)

- `references/format.md` — structure exacte, à lire dès qu'on manipule un fichier réel. En bref : `sides[] → groups[] → subUnits[]…` ; chaque unité porte `id`, `name`, `sidc` (20 chiffres) et optionnellement `equipment`/`personnel` en `[{name, count}]` qui réfèrent aux catalogues racine. Sommer = parcourir un sous-arbre et additionner.
- `references/sidc.md` (grammaire des 20 chiffres) et `references/symbologie.md` (couches du symbole et **contexte historique** : à lire pour tout ORBAT historique).
- `references/naming.md` — `name`/`shortName`/`description` (Règles 1-7), contrôle de conformité (Règle 8).
- `references/restructuration.md` (Tâches 7-9) · `references/scenario.md` (Tâche 10) · `references/georef.md` (carte source en pleine résolution, géoréférencement).
- `references/exemples.md` — demandes types et tâche correspondante, en cas de doute d'aiguillage.

Les fichiers réels peuvent peser des dizaines de Mo (30 000+ unités) : **toujours
passer par les scripts ou Python**, jamais à l'œil. `sidc_dictionary.json` (499
entrées) ne se lit pas en entier : `sidc_lookup.py`.

## Outils fournis (`scripts/`)

`python3 scripts/<outil> --help` fait foi pour les options. Ces scripts sont **la
seule copie** du plugin : `orbat-xlsx` et `orbat-acronymize` les importent
(localisation automatique ; `ORBAT_TOOLS_ROOT` = racine du plugin, en repli).

> **Travailler sur une copie : copier le dossier du plugin ENTIER**, jamais
> `scripts/` seul (`cp -r <plugin>/orbat-tools <travail>/`). Les scripts lisent
> `../references/` (dictionnaire sidc) et le skill `acronyme` voisin : copié seul,
> `sidc_lookup.py` échoue (dictionnaire introuvable) et `short_names.py` ne trouve
> plus les codes.

| Script | Usage |
|---|---|
| `aggregate.py ORBAT [--unit U] [--kind equipment\|personnel\|supplies\|all] [--at DATE\|--final] [--json]` | Somme le matériel/personnel/ravitaillement, d'un sous-arbre, à un instant donné |
| `timeline.py ORBAT [--unit U] [--events]` | Récit d'un scénario : jalons, journal d'une unité, éléments disparus |
| `validate.py ORBAT` | Structure réimportable : ids, sidc, catalogues, codes en double, `state` lisible, descriptions vides ; timeline (ordre, doublons d'instant, codes hors catalogue, ressource négative) |
| `conformite.py ORBAT [--source totaux.json] [--at DATE] [--unit ID]` | Rapport de conformité Règle 8 ; code de sortie 1 si écarts |
| `sidc_lookup.py TERME [--set NN] [--limit N]` · `--code NNNNNN [--set NN]` · `--decode SIDC20` | Chercher une entité dans `sidc_dictionary.json` ou décoder un sidc |
| `short_names.py ORBAT [--all] [--dry-run] [--output OUT]` | Génère les `shortName` (naming.md Règle 2, §§ 7.5, 7.7) |
| `new_orbat.py --name N --out F` | Enveloppe vierge ; en bibliothèque : `build_sidc`, `make_unit`, `make_group`, `make_org_unit`, `make_side`, `new_orbat`, puis `orbat_lib.save` |
| `add_legends.py ORBAT` | Légende `**CODE : Nom réel**` agrégée par échelon (blocs Équipement / Personnel), déduite du catalogue ; prose conservée, idempotent (défaut) |
| `add_local_legends.py ORBAT SPEC [--avec-quantites]` | Légende par feuille depuis une table fournie, overrides d'hétérogénéité ; quantités seulement sur demande ; format de spec dans la docstring (naming.md Règle 6) |
| `condense_orbat.py ORBAT TABLE --target ECHELON` | Condensation + élémentarisation (Tâche 7) |
| `group_units.py ORBAT SPEC` | Regroupement sous un nouvel échelon (Tâche 8) |
| `apply_relative_visibility.py ORBAT [--profil standard\|tactique]` | Visibilité par zoom selon la profondeur relative (Tâche 9) ; `tactique` pour une bataille de quelques km |
| `scenario_lib.py` | Module (pas de CLI) : écrire une timeline — `add_state`, `remove_from_map`, `set_events`, `sort_states`, `scenario_issues` (Tâche 10) |
| `georef.py POINTS [--convertir PIX] [--sortie OUT]` | Géoréférencer une carte historique : calage sur points d'appui, rapport de qualité, conversion pixels → lat/lon (`references/georef.md`) |
| `snapshot_map.py ORBAT [--at T]… [--trajets] [--out HTML]` | Page Leaflet de contrôle : unités placées à chaque instant, un bouton par jalon (Tâche 10) |
| `legends.py`, `orbat_lib.py` | Modules (pas de CLI) : `legends.py` est le **seul** endroit qui met en forme une légende |

Les scripts qui écrivent écrasent le fichier par défaut ; `--dry-run` / `--output`
quand ils les proposent.

## Tâche 1 — Lire / comprendre un ORBAT JSON

1. Lire `references/format.md` si pas déjà fait.
2. Charger avec `orbat_lib.load` ; aperçu : nom, version, nombre d'unités, tailles des
   catalogues, arborescence des camps/groupes.
3. Répondre. Pour une hiérarchie, indenter par profondeur et afficher l'échelon
   (depuis le `sidc`, Tâche 6).

## Tâche 2 — Lire un ORBAT depuis une IMAGE → JSON importable

Mode par défaut choisi par Florian : **reconstruire un JSON réimportable**.

1. Analyser l'image : hiérarchie, et pour chaque symbole l'**échelon** (barres/points
   au-dessus du cadre) et le **type** (icône interne) — `sidc.md`, `symbologie.md`.
2. Composer chaque `sidc` avec `build_sidc`. Pour l'entité, chercher un code déjà
   employé par Florian : `sidc_lookup.py "<terme>"` (ou `--code`) ; choisir le plus
   proche et signaler les incertitudes plutôt que deviner.
3. Construire l'arbre selon la Tâche 4 (helpers, nommage, `validate.py`).
4. Livrer le `.json` (`present_files`) + résumé des choix et des points à confirmer.

**Image hébergée sur le web** (tableau d'ordre de bataille, carte) : toujours lire
l'**original en pleine résolution** (Blogger : `/s0/` dans l'URL ; hébergeur bloqué
depuis le terminal : capture par zones dans le navigateur) — recette et formule de
conversion dans `references/georef.md` § 1.

## Tâche 3 — Agréger le matériel (tout ou partie)

`aggregate.py` ; « une partie » = un sous-arbre (`--unit` avec le nom, exact puis
partiel, ou l'`id`). Le script résout les codes via le catalogue et trie par quantité
décroissante. Regroupements plus fins (catégorie, côté, échelon) :
`orbat_lib.iter_units` / `subtree_units` / `aggregate`.

## Tâche 4 — Écrire / générer un ORBAT → toujours import-ready

Florian veut **toujours** un JSON directement réimportable. Procédure par défaut, à
appliquer sans qu'il la redemande ; détail et justifications dans
`references/naming.md`, cette check-list n'en est que l'ordre d'exécution :

0. **Dater la source** (année, armée, théâtre) et lire `symbologie.md` pour tout ORBAT
   historique ou tout terme d'arme traditionnel (cavalerie, dragons, hussards,
   train…) : « Cavalerie » 1914 = chevaux, « Cavalry » 1975 = reco blindée. Doute →
   demander à Florian (symbologie.md §§ 3.3, 5).
1. **Passe d'identification du matériel, avant toute construction** : invoquer
   `orbat-tools:acronyme`, résoudre chaque ligne de la source vers un code existant
   (Règle 7 § 7.1) ; cas sans code → rien d'inventé, liste soumise à Florian **avant**
   de générer (§ 7.2).
2. **Structure** : clarifier camp, échelon racine, composition si besoin, sinon
   proposer une structure raisonnable.
3. **Construire** avec `new_orbat.py`. `make_group()` réservé à la tête de
   `side.groups` ; tout niveau intermédiaire passe par `make_org_unit()`/`make_unit()`
   (piège d'import, `format.md` § Group). ⚠️ `equipment=`/`personnel=` = liste de
   **tuples** `(code, count)`, jamais de dicts : un dict lève `TypeError` (garde-fou
   contre un désassemblage silencieux) — corriger l'appel, ne jamais contourner.
4. **Catalogues** : déclarer tout code employé ; la `description` commence par la
   désignation réelle (Règle 5) — sauf code partagé entre plusieurs camps du fichier
   (Règle 5, piège codes partagés → Règle 6).
5. **Nommage** : `name` sans parenthèses (Règle 1), en mots français entiers ou code
   officiel (§ 7.6), sans répéter la formation mère (§ 7.7) ; `shortName` acronymique
   numéroté partout (Règle 2, § 7.5 — `BT` bataillon ≠ `BAT` batterie, `ARM` et non
   `-B`) → `short_names.py`, qui reprend entre guillemets la désignation propre
   finale (`20e REG-INF "Kaunitz"`, § 7.5). Mots d'échelon d'une source anglaise :
   Règle 4. Puis `orbat_lib.mark_empty_subtrees` pour les branches entièrement vides
   (Règle 3 ; les états-majors — sidc position 8 = QG — n'en reçoivent jamais).
6. **Descriptions et légendes** : phrase de contexte d'abord, surtout aux bas échelons
   (§ 7.4), puis légende canonique `**CODE : Désignation réelle**` sans quantité
   (§ 7.3). Outil : `add_legends.py` par défaut ; `add_local_legends.py` si code
   partagé entre camps, hétérogénéité locale ou compte par ligne demandé (Règle 6).
   Après `mark_empty_subtrees`, avant `validate.py` ; un code dont le catalogue ne
   donne pas de nom réel est signalé — corriger le catalogue.
7. **Vérifier et livrer** : `validate.py` (0 erreur ; il ne contrôle que la structure),
   **puis** contrôle de conformité à la source (Règle 8, `conformite.py`) ; corriger
   d'office, rejouer ; livrer avec `present_files` **et** le rapport en 3 blocs
   ✅ vérifié / ⚠️ corrigé / 🔴 non résolu (§ 8.4) — jamais sans.

> ⚠️ **Renommer n'est pas fusionner.** Faire converger plusieurs codes vers un seul
> peut laisser deux lignes du même code dans une unité (totaux justes, anomalie
> invisible). `apply_rename_map.py` et `condense_orbat.py` fusionnent eux-mêmes ; pour
> toute correction à la main ou par script ad hoc, appeler `orbat_lib.merge_items` et
> relancer `validate.py`, qui le détecte.

## Tâche 5 — Lire un scénario temporel (positions, mouvements, ressources)

Scénarios animés : `state[]` par unité, catégorie `supplies`, `events` (modèle complet
dans `format.md`).

1. Vue d'ensemble : `timeline.py ORBAT` (jalons + unités actives).
2. Une unité : `timeline.py ORBAT --unit "<nom>"` (positions, itinéraires `via`,
   titres, consommations).
3. Ressources à un instant : `aggregate.py --at "<date ISO>"` ou `--final` (`update` =
   absolu, `diff` = delta) ; comparer base vs instant T montre pertes et consommations.
4. Calculs sur mesure : `orbat_lib.resource_at`, `position_at`, `unit_timeline`,
   `scenario_events`.
5. **Détachements temporaires** : un `state` qui finit par `location: null` sans perte
   associée = réembarquement/regroupement dans la mère, pas une destruction
   (`format.md` § « Convention observée », `orbat_lib.vanished_elements`, affiché par
   `timeline.py`). Chercher un `update`/`diff` négatif au même moment avant de
   conclure à une perte.

## Tâche 6 — Décoder ou construire un symbole (sidc)

- **Décoder** : `sidc_lookup.py --decode <sidc 20 chiffres>` (identité, set, statut,
  QG, échelon ou mobilité, entité, modificateurs) ; expliquer avec `sidc.md`
  et `symbologie.md`.
- **Construire** : décomposer en couches (fonction → icône, capacité → secteur 1,
  mobilité → secteur 2, échelon), chercher l'entité avec `sidc_lookup.py`, assembler
  avec `build_sidc` ; jamais d'entité inventée (symbologie.md § 5). Cavalerie =
  diagonale seule `121300` ; les entrées cavalerie en `120500`/`120501` du
  dictionnaire sont un mauvais précédent (sidc.md).

## Tâches 7 à 9 — Restructuration (détail : `references/restructuration.md`)

- **Tâche 7 — Condensation + élémentarisation** : fusionner les échelons sous un
  niveau cible (peloton par défaut) et compter le personnel par élément, table validée
  par Florian → `condense_orbat.py`.
- **Tâche 8 — Regroupement** : insérer un nouvel échelon entre des unités-sœurs et
  leur parent → `group_units.py`.
- **Tâche 9 — Visibilité par zoom** : bandes `minZoom`/`maxZoom` selon la profondeur
  relative de chaque camp → `apply_relative_visibility.py`. Profil `standard`
  (théâtre) par défaut ; `--profil tactique` pour une bataille de quelques
  kilomètres (bornes des deux profils : `restructuration.md` § Tâche 9).

## Tâche 10 — Écrire un scénario temporel (lire `references/scenario.md` avant de commencer)

Transformer une bataille documentée (récit, ordre de bataille, cartes) en scénario
jouable puis rejouable, dans cet ordre :

1. **Source** : faits datés, **toutes** les cartes en pleine résolution (Tâche 2),
   contradictions **posées à Florian avant de construire** (scenario.md § 1).
2. **ORBAT de départ** (Tâche 4) ; ne placer que ce qui est physiquement présent
   (§ 2). Positions converties par `georef.py`, ponts et gués comme points d'appui.
3. **Chronologie** avec `scenario_lib` : une entrée par instant, `via`, pertes en
   `diff`, capture = perte puis `remove_from_map`, `sort_states` à la fin (§ 3).
   Pertes : faits nommés tels quels, reste réparti ; totaux finaux = source.
4. **Contrôles** (§ 4) : `validate.py` (0 erreur, 0 avertissement), `snapshot_map.py
   --trajets` instant par instant, `timeline.py` relu contre le récit, rapport en
   trois blocs (naming.md § 8.4).

## Catégories de ressources

**`equipment`** (véhicules, armes lourdes), **`personnel`** (escouades, équipes) et
**`supplies`** (munitions, carburant ; catalogue `supplyCategories`) se somment de la
même façon ; `--kind all` couvre les trois.
