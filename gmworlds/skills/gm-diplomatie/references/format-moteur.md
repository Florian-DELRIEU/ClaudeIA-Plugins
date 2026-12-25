# Format du dossier `moteur/` — contrat gmworlds ↔ Azgaars

Version du contrat : **1.0** (gmworlds 0.2.0) ; fiche d'État en **1.5** depuis gmworlds 0.31.0 (1.5 : variantes régionales dans `militaire`, adaptations dans `forces` ; 1.4 : identité des armées dans `militaire` ; 1.3 depuis 0.15.0 (1.1 : gmworlds 0.11.0 (champs facultatifs ajoutés, une fiche 1.0 reste valide ; 1.2 : partis et mouvements ; 1.3 : valeurs calculées écrites dans la fiche, voir ci-dessous ; une fiche plus ancienne reste valide, un lecteur plus ancien tolère les champs nouveaux). Ce document fait foi avec les schémas de `schemas/`.

Le moteur gmworlds écrit ces fichiers ; le plugin Azgaars les lit pour écrire les notes HTML, sans jamais appeler le moteur. Le moteur ne modifie jamais la carte.

## 1. Arborescence

```
<Monde>/
  <Monde>.map                carte actuelle (jamais modifiée par le moteur)
  moteur/
    index.json               point d'entrée : version, carte lue, profils, liste des fiches
    README.md                échelles et sens de lecture
    profil.json              profil résolu utilisé pour cette génération
    faits.json               faits extraits de la carte (script, jamais à la main)
    corrections.json         décisions de Florian, gagnent toujours
    propositions.md          changements de Structure ou de banque en attente d'accord
    etats/<id>-<slug>.json   une fiche par État (ex. 24-mshiris.json)
    banque/                  banque du monde (ancienne docs/, noms inchangés) : fait foi
      personnages.md  (relations.csv  attitudes.csv  liens-dirigeants.csv copiés de docs/)
    tableaux/                TOUS les CSV générés depuis les fiches (régénérés à chaque écriture, jamais édités)
      puissance.csv  finances.csv  relations.csv  attitudes.csv
    extensions/*.json        lois, régimes, groupes… propres à ce monde
    archives/<n>-<AAAA-MM-JJ>/  fiches et index de la génération précédente
```

- `<id>` : numéro FMG de l'État. L'État 0 (terres neutres) n'a pas de fiche. Les numéros ne sont pas contigus : toujours identifier par numéro, jamais par position.
- `<slug>` : nom en minuscules sans accents, mots séparés par des tirets (`gmw.chemins.slug`).

## 2. Versions

- Chaque fichier JSON porte `"format": "gmworlds-<type>/<MAJEUR>.<MINEUR>"`. Types : `etat`, `index`, `corrections`, `profil`, `faits` (ajouté en gmworlds 0.3.0).
- **MINEUR + 1** : un champ facultatif est ajouté. Un lecteur plus ancien accepte le fichier ; les champs qu'il ne connaît pas deviennent des avertissements.
- **MAJEUR + 1** : rupture. Un lecteur qui ne connaît pas ce MAJEUR **refuse** le fichier et le dit.
- Validateur : `gmw/schema.py` (`python schema.py fichier.json`). Il refuse aussi un champ inconnu de la même version (faute de frappe) : un champ propre à une extension va dans `autres`.

## 3. Règles communes

- **JSON** : UTF-8 sans BOM, indentation 2, clés en français sans accents en camelCase, nombres bruts (`140.28`, jamais `"140,3"`). La mise en forme française est le travail d'Azgaars.
- **Fractions** (`part`, `taxeVentes`, `partPopulation`, `partDepenses`) : de 0 à 1. Seul `corruptionPct` est en pourcentage (0 à 100).
- **Chiffre absent** : le champ est omis, jamais mis à zéro (ex. économie non calculée dans la carte).
- **CSV** : séparateur `;`, UTF-8 avec BOM, fins de ligne CRLF, aucun `;` ni retour à la ligne dans un texte (Excel en français).
- **Couche** : chaque section appartient à une seule couche (tableau du §4). Elle décide si le moteur peut la réécrire seul : Structure seulement avec l'accord de Florian, Dynamique par glissements limités, Conjoncture et Événements recalculés librement.
- **Provenance** : chaque section porte `meta` : `source` (une valeur ou une liste de valeurs parmi `carte`, `regle`, `jugement`, `lore`, `banque`, `correction`), `generation` (entier ≥ 1), `note` facultative.
- **Extensibilité (D17)** : les listes (lois, groupes, strates, secteurs…) acceptent toute valeur définie dans le profil résolu ; chaque section et chaque élément acceptent un objet libre `autres`. Un lecteur affiche les entrées qu'il ne connaît pas de façon générique (libellé + valeur), sans les ignorer ni planter.

**Valeurs calculées (1.3, gmworlds 0.15.0).** Un lecteur (Azgaars) ne calcule rien : il lit. La fiche porte donc elle-même le `niveau` de chaque groupe de la scène, le `poids` et le `niveau` de chaque parti. Le script `gmw_section.py` les écrit (et les remet à jour après une correction ou un glissement de poids) ; le vérificateur V26 les contrôle.

## 4. Fiche d'État — `etats/<id>-<slug>.json` (`gmworlds-etat/1.5`)

Racine : `format`, `id` (≥ 1), `nom`, `generation` obligatoires ; sections facultatives (une fiche en cours de génération est valide) ; `autres`.

| Section | Couche | Source habituelle | Champs (tous facultatifs sauf mention) |
|---|---|---|---|
| `identite` | Structure | carte + jugement | `nom`, `nomComplet`, `forme`, `capitale {id, nom*}`, `population {totale*, urbaine, rurale}`, `villes`, `cultureDominante {id, nom*, part}`, `religionDominante {id, nom*, part}` |
| `politique` | Structure | jugement | `regime`, `regimeId`, `souverain`, `gouvernement`, `legislatif {organe*, id, designation, role}`, `organes [{id, nom*, nature*, composition, designation, role*}]`, `processusLegislatif`, `glossaire [{terme*, definition*}]`, `lois [{domaine*, option, regime*, consequence}]` |
| `scene` | Dynamique | jugement | `groupes*` `[{id, nom*, type*, porteurs, chef, leviers, revendications [texte], orientation*, poids*, tendance*, position*, libellePosition, niveau*, approbation, raison}]` : `niveau` (influence, **écrit par le script d'après le poids**, obligatoire en 1.3), `approbation` (7 noms) et `raison` sont facultatifs (1.2) |
| `partis` | Dynamique | jugement | `modePartis*`, `electionsAns` (entier, ou `null` : aucune élection), `partis*` `[{id*, nom*, forme*, groupes*` (ids de groupes de `scene`)`, plateforme, chef, position*, libellePosition, poids*, niveau*}]` (1.2 ; `poids` et `niveau` écrits par le script en 1.3 : somme des poids des groupes du parti et niveau qui en découle) |
| `mouvements` | Dynamique | jugement | `mouvements*` `[{id, nom*, type*` (id d'un type du profil)`, categorie*, porteurs, chef, leviers, orientation*, demandes [{domaine*, option*}], soutien*` (% de la population)`, radicalisme*, tendance*, position, libellePosition, pressions [{groupe*, effet*, intensite*, pourquoi}]}]` (1.2) |
| `societe` | Structure | carte + jugement | `synthese`, `urbanisation`, `tensions [texte]`, `strates [{id, nom*, part, tendance, note, conditions}]`, `cultures [{id, nom*, part, statut*}]`, `religions [{id, nom*, part, statut*}]` |
| `economie` | Structure | jugement | `orientation`, `secteurs [{id, nom*, note, acteurs, tendance}]`, `atoutDurable`, `ressources [texte]`, `echanges`, `infrastructures` |
| `finances` | Conjoncture | carte + règle | `recettes`, `rangRecettes`, `solde`, `rangSolde`, `corruptionPct`, `detourne`, `taxeVentes`, `capitation`, `depenses [{poste*, montant*, part}]`, `dette {texte*, source*}` |
| `culture` | Structure | jugement | `arts`, `sciences`, `traditions`, `langues`, `valeurs`, `education`, `rayonnement {niveau*, tendance, note}` |
| `militaire` | Structure | jugement | `recrutement`, `recrutementId`, `doctrine`, `commandement`, `equipement`, `marine`, `moral`, `menaces [texte]` ; depuis 1.4 : `traits [texte]`, `influences [texte]`, `doctrineDetail {terre, mer, air}`, `armement {infanterie, mobile, artillerie, naval, aerien}`, `modeles [{nom*, famille, description*}]`, `esthetique {uniformes, couleurs, coiffes, insignes, materiel}`, `traditions`, `devise`, `unitesEmblematiques [{nom*, description*}]`, `atouts [texte]`, `faiblesses [texte]` ; depuis 1.5 : `variantes [{territoire*, cause*, description*}]` |
| `forces` | Conjoncture | carte + règle | `effectif`, `partPopulation`, `rang`, `regiments`, `formationsNavales`, `partDepenses`, `emploi` ; depuis 1.5 : `adaptations [{cause*, effet*, portee*, fin*, depuis}]` (2 au plus), `aSurveiller [texte]` (jugement) |
| `diplomatie` | Conjoncture | carte + banque | `strategie`, `relations*` `[{etat*, nom, statutFMG*, relation, attitude, mesureCommerciale, enjeu}]` |
| `personnages` | Structure | banque | `fiches*` `[{nom*, role}]` : noms des fiches de `banque/personnages.md` |
| `synthese` | Conjoncture | règle + jugement | `puissance {categorie*, rang*, sur*, indice}`, `atouts [texte]`, `fragilites [texte]` (une phrase chacun, appuyée sur un fait de la carte), `enjeux [texte]`, `climat {humeur*, cause, tendance}`, `statut` |
| `evenements` | Événements | lore | `liste*` `[{titre*, lien, resume*}]`, `lien` = `evenements/<nom>.md` (relatif à la carte) |

`*` = obligatoire. Chaque section exige aussi `meta`.

### Valeurs fermées

- `scene.groupes[].position` : `pouvoir`, `opposition`, `reprimee`, `toleree` (mêmes clés que `notes_etat.py` d'Azgaars).
- `scene.groupes[].type` : `milieu`, `ideologique`.
- `scene.groupes[].niveau` : `dominant`, `puissant`, `influent`, `marginal`, `infime` (seuils de poids dans `regles.json` › `scene.niveaux` : 40, 20, 5, 1, 0). Absent : déduit du poids. S'il est écrit, le poids doit tomber dans sa fourchette (V05).
- `scene.groupes[].approbation` : `radical`, `hostile`, `mecontent`, `neutre`, `satisfait`, `favorable`, `loyal` (les trois premiers contre le pouvoir en place, les trois derniers pour). Jamais de valeur chiffrée dans la fiche ; `raison` dit en une phrase la loi ou le fait.
- `partis.modePartis` : `interdits`, `unique`, `factions-tolerees`, `restreint`, `libre` ; il doit figurer dans `regimes[].partis.modes` du profil. `partis.partis[].position` : mêmes clés que `scene.groupes[].position`, la même pour tous les groupes d'un parti. Un parti n'a pas de poids : c'est la somme des poids de ses groupes (jamais saisie), et son niveau suit les mêmes seuils.
- `mouvements.mouvements[].categorie` : `ideologique`, `pan-national`, `culturel`, `culturel-majoritaire`, `religieux`. `radicalisme` : `passif`, `agitateur`, `protestataire`, `emeutier`. `pressions[].effet` : `renforce`, `affaiblit`, `radicalise`, `divise`, `ralliement` ; `intensite` de 1 à 3. Un mouvement est hors du total de poids de `scene` : son poids est son `soutien`.
- Tendance (partout) : `↑++` `↑+` `↑` `↑−` `→` `↓−` `↓` `↓+` `↓++`. Le signe moins est `−` (U+2212), pas le tiret `-`.
- `finances.dette.source` : une valeur de `meta.source` (en pratique `lore` : FMG ne stocke ni réserve ni dette ; son « trésor » est un solde, nommé `solde`).

Les règles de cohérence (poids de la scène qui totalisent environ 100, chiffres égaux à la carte, rangs…) ne sont pas dans le schéma : elles relèvent du vérificateur (`gmw_verifier.py`, règles V01 à V27 (V19 à V25 : partis, mouvements et approbation, gmworlds 0.13.0 ; V26 : valeurs calculées, gmworlds 0.15.0 ; V27 : homonymes, gmworlds 0.41.0) de `references/regles.md`).

### Exemple (extrait)

```json
{
  "format": "gmworlds-etat/1.0",
  "id": 24,
  "nom": "Mshiris",
  "generation": 1,
  "scene": {
    "meta": {"source": "jugement", "generation": 1},
    "groupes": [
      {"nom": "Cour du grand-duc", "type": "milieu", "orientation": "Maintenir l'autorité d'Obafemi II",
       "poids": 30, "tendance": "→", "position": "pouvoir", "libellePosition": "Au pouvoir"}
    ]
  },
  "finances": {
    "meta": {"source": "carte", "generation": 1},
    "recettes": 140.28, "rangRecettes": 16, "solde": -16.51, "rangSolde": 23,
    "depenses": [{"poste": "armee", "montant": 84.4, "part": 0.63}],
    "dette": {"texte": "Dette croissante auprès des banquiers fereviliens", "source": "lore"}
  }
}
```

L'exemple complet est `tests/exemples/24-mshiris.json`.

## 5. Point d'entrée — `index.json` (`gmworlds-index/1.0`)

| Champ | Contenu |
|---|---|
| `plugin`* | `gmworlds <version>` qui a écrit le dossier |
| `generation`*, `genere`* | numéro de génération, date-heure `AAAA-MM-JJTHH:MM:SS` |
| `mode`* | `creation`, `actualisation` ou `recalcul` |
| `carte`* | `fichier`*, `versionFMG`*, `annee`, `ere`, `empreinte`* (`sha256:<64 hex>` du fichier `.map`) |
| `profils`* | ids des profils empilés, dans l'ordre |
| `etats`* | `[{id, nom, fichier, origine}]`, `fichier` = `etats/<id>-<slug>.json` |
| `banque` | `origine` (`docs` : copiée de `docs/` ; `moteur` : valeurs initiales du moteur), `copieeLe` |
| `verification` | `erreurs`, `avertissements` (nombres) |
| `avertissements` | textes, dont l'avertissement de version de carte (une fois par génération) |

**Règle de lecture pour Azgaars** : utiliser `moteur/` seulement si `index.json` existe, si son MAJEUR est connu et si `carte.empreinte` égale l'empreinte de la carte ouverte. Sinon, le signaler et proposer une actualisation ; ne rien remplacer sans l'accord de Florian.

## 6. Corrections — `corrections.json` (`gmworlds-corrections/1.0`)

```json
{
  "format": "gmworlds-corrections/1.0",
  "corrections": [
    {"etat": 24, "champ": "politique.regime", "valeur": "Grand-duché constitutionnel", "depuis": "2026-12-12", "note": "choix de Florian"},
    {"etat": 24, "champ": "scene.groupes[nom=Armée].poids", "valeur": 15, "depuis": "2026-12-12"},
    {"etat": 5, "champ": "politique.lois[domaine=suffrage]", "verrou": true, "depuis": "2026-12-12"}
  ]
}
```

- `valeur` impose une valeur ; `verrou: true` fige la valeur actuelle. Chaque correction a l'un ou l'autre.
- `champ` : chemin à points ; `[clé=valeur]` choisit un élément de liste.
- Les corrections gagnent toujours : elles sont appliquées après chaque décision du moteur, puis les domaines dépendants sont recalculés. Une proposition de `propositions.md` acceptée par Florian devient une correction.

## 7. Profil — `profil.json` (`gmworlds-profil/1.0`)

Racine : `id` (minuscules, chiffres, tirets), `type` (`socle`, `epoque`, `univers`, `genre`, `extension`, `monde`), `nom` ; puis `herite`, `inspiration`, `technologie {niveau, effets}`, `vocabulaire`, `regimes`, `legislatifs [{id, nom, nature, composition, designation, role}]`, `glossaire [{terme, definition}]`, `lois [{domaine, libelle, options}]`, `groupes`, `strates`, `secteurs`, `recrutement`, `echelles`, `regles` (surcharge de `regles.json`), `retirer` ; depuis le format 1.1 : `partis`, `mouvements`.
- **Partis d'un régime** (`regimes[].partis`) : `modes` (modes admis parmi `interdits`, `unique`, `factions-tolerees`, `restreint`, `libre`), `defaut` (mode le plus courant, dans `modes`), `max` (nombre maximal de partis ; 0 : aucun ; absent : pas de plafond ; `unique` vaut 1), `elections` (périodicité en années, ou `null` : aucune). Le moteur choisit le mode par jugement dans cette liste ; la loi de suffrage ne fait que le moduler (sans suffrage, pas plus que des factions).
- **`partis`** (vocabulaire) : `formes` (mots locaux : parti, faction de cour, ordre, ligue, clan…, listes unies à l'empilement) et `regroupement` (`libre`, ou `imposee` quand la loi fixe les regroupements).
- **`mouvements`** (types) : `[{id, nom, categorie, groupeAssocie` (id d'un groupe du profil)`, veut [{domaine, option}], refuse [{domaine, option}], conditions, radicalisation}]` ; `veut` et `refuse` citent des domaines et options de loi du profil résolu.

- Élément (régime, groupe, option…) : `id`, `nom`, puis au besoin `conditions`, `effets`, `obsolete`, et tout champ utile au jugement. Une liste simple peut contenir des textes.
- Un `id` publié ne change jamais : on le marque `"obsolete": true`.
- Une liste ajoutée par une extension (nouveau domaine) est acceptée.
- Profils livrés : `profils/socle/`, `profils/epoques/<id>/`, `profils/univers/<id>/`, `profils/genres/<id>/` (chacun `profil.json` + `profil.md`) ; `gmw_profil.py --lister` les liste.
- Héritage et empilement (`gmw_profil.py --resoudre ID [ID…] --moteur DOSSIER`, module `gmw/profils.py`) :
  - `herite` applique d'abord le parent ; les profils demandés s'appliquent dans l'ordre, puis `moteur/extensions/*.json` (ordre alphabétique) ;
  - `retirer` s'applique avant les ajouts : `"id"` (toutes les listes, options de loi comprises), `"regimes:id"` (une liste), `"lois.<domaine>:id"` (une option d'un domaine) ;
  - liste : un élément de même clé (`id`, sinon `domaine`, sinon le texte) remplace l'ancien à sa place, les autres s'ajoutent ; pour une loi de même domaine, les champs sont remplacés et les `options` s'ajoutent ;
  - objet : fusion champ par champ (texte remplacé, liste unie), sauf `echelles` où chaque échelle se remplace en entier ; texte de premier niveau : le dernier gagne.
- Profil résolu (`moteur/profil.json`) : même format, `type: "monde"`, `herite: null`, `id` = id demandé (plusieurs : joints par `--`), `nom` = noms joints par ` + `, `pile` = ids appliqués dans l'ordre, sans `retirer`.

## 8. Banque et tableaux croisés (CSV)

- **Matrices** `relations.csv` et `attitudes.csv` : asymétriques, en-tête `Vue de \ Vers` (ligne = vue de, colonne = vers). Celles de la banque (`banque/`, copiées de `docs/`) font foi et ne changent que par proposition acceptée. Celles de `tableaux/` sont **toujours** générées depuis les fiches (`diplomatie.relations[]`), banque copiée ou non. Lecture (gmworlds, Azgaars ≥ 1.13.0) : `banque/<fichier>`, sinon `tableaux/<fichier>`.
- Échelles (placées dans le profil `socle`, qu'un univers peut adapter) :
  - Relation : Guerre, Hostile, Froide, Correcte, Cordiale, Amicale, Alliée ; hors échelle : Suzerain / Vassal, Tuteur / Sous tutelle.
  - Attitude : Belliqueuse, Hostile, Méfiante, Indifférente, Cordiale, Coopérative ; tutelle : Dominatrice, Protectrice, Loyale, Conciliante, Émancipatrice.
  - Lien entre personnages : nature (Famille, Dynastie, Politique, Financière, Militaire, Religieuse, Personnelle, Autre), affinité (Inimitié → Confiance), emprise (Aucune, Influence, Emprise).
- `tableaux/puissance.csv` : `id;etat;population;puissance_militaire;recettes;industrie;indice;rang;categorie`
- `tableaux/finances.csv` : `id;etat;recettes;rang_recettes;solde;rang_solde;corruption_pct;taxe_ventes;capitation;part_armee`
- **`solde`** (CSV et `finances.solde` des fiches) : **revenu net d'une période type** (le « trésor » de FMG : recettes − dépenses − corruption), pas une réserve. Négatif = déficit sur la période ; un solde faible ou négatif ne veut pas dire que le pays est au bord de la ruine (réserves et dettes viennent du lore). Lecture : `references/jugement.md` (seuils solde / recettes).
- **Jamais de CSV obsolète** : tous les CSV de `tableaux/` sont régénérés après chaque écriture d'une fiche ou des faits (`gmw_section.py`, `gmw_moteur.py`, `gmw_faits.py`) ; le vérificateur signale tout écart (V15, erreur). Ne jamais les éditer à la main ; après une modification manuelle d'une fiche : `gmw_tableaux.py`.
- Ancien emplacement (gmworlds < 0.9.0, banque d'origine moteur) : des matrices générées peuvent exister dans `banque/` ; elles sont tenues identiques à celles de `tableaux/` tant qu'elles existent (rien n'est supprimé).

## 9. Faits — `faits.json` (`gmworlds-faits/1.0`)

Écrit par `gmw_faits.py` depuis la carte, **jamais à la main** ; relu par le moteur et le vérificateur. Calculs et seuils : `references/regles.md`.

- Racine : `format`, `plugin`, `genere`, `carte {fichier, versionFMG, annee, ere, empreinte}`, `economieCalculee`, `regles` (rappel de la formule et des catégories), `guerres [{a, b}]`, `etats`, `avertissements`.
- Par État (`etats[]`, identifié par `id`) : `nom`, `nomComplet`, `forme`, `formeFMG`, `typeFMG`, `capitale {id, nom}`, `population {totale, urbaine, rurale}`, `villes`, `ports`, `provinces`, `cultures` et `religions` `[{id, nom, part, cellules, classe}]` (classe : `unanime`, `dominante`, `relative`, `minorite`, `trace`), `biomes`, `industrie`, `agressivite`, `stabiliteEstimee` (estimations d'Azgaars), `guerres`, `statut` (`en-guerre`, `en-paix`), `forces {effectif, partPopulation, puissanceMilitaire, regiments, formationsNavales, alerte, partDepenses, rang}`, `finances {recettes, rangRecettes, solde, rangSolde, corruptionPct, detourne, taxeVentes, capitation, droitMarche, depensesTotal, depenses [{poste, montant, part}], commerce [{etat, taux}], commerceParBien}` (absent si l'économie n'est pas calculée), `puissance {indice, indiceExact, rang, sur, categorie}`, `diplomatie [{etat, nom, statutFMG}]`.
- Postes de dépense : `armee`, `cour`, `administration`, `infrastructures`.

## 10. Extensions d'un monde — `extensions/*.json`

Même format qu'un profil (`gmworlds-profil/1.0`, `type: monde`), appliquées après le profil résolu avec les règles d'empilement du §7 (`retirer` compris) (D17). Le vérificateur les relit à chaque contrôle : une extension ajoutée après la résolution est prise en compte. Clés facultatives en plus : `regles` (surcharge de `regles.json`), `domaines` (ajout ou retrait d'un domaine, forme de `domaines.json`). Détail : `references/regles.md`, section 7.

## 11. Modes, avancement et propositions (gmworlds 0.6.0)

Ajouts sans changement de version du contrat : tout passe par `autres` ou par des fichiers Markdown.

- **Couche de chaque section** : `domaines.json` → `couches` (`structure`, `dynamique`, `conjoncture`, `evenements`) ; une extension peut ajouter `couches` pour une section nouvelle. Section absente de la table : `structure`.
- **Modes** (`gmw_moteur.py preparer`) : pas d'index → `creation` ; empreinte de carte changée → `actualisation` (génération + 1, archive, chiffres de la carte recalculés dans les fiches, jugement gardé) ; `gmw_moteur.py recalculer` → `recalcul` (corrections appliquées, domaines dépendants à refaire). Carte inchangée et génération terminée : rien n'est écrit.
- **Inertie** hors création : une section Structure déjà écrite ne change pas, l'écart va dans `propositions.md` ; la scène (Dynamique) accepte un glissement de poids de `regles.json` → `inertie.glissementPoidsMax` (5) au plus par groupe, sans groupe ajouté ni retiré.
- **`index.json` → `autres`** :

| Champ | Contenu |
|---|---|
| `aFaire` | `{"<id>": [domaines restants]}` ; vidé au fil des écritures (`gmw_section.py`) : reprise après coupure |
| `total`, `avancement` | nombre de travaux de la génération ; `{faits, total}` |
| `termine` | `true` quand `terminer` a vérifié le dossier sans erreur |
| `indices` | actualisation : `{"<id>": [textes]}` (nouvelle guerre, vassalité, forme…) qui justifient de revoir la Structure |

- **`propositions.md`** : en-tête, puis une entrée par champ :

```markdown
## P1 — Lisa (2) · politique.lois[domaine=presse] · génération 2 · en attente
- **Actuel** : ``{"domaine": "presse", "option": "liberte-de-la-presse", …}``
- **Proposé** : ``{"domaine": "presse", "option": "presse-surveillee", …}``
- **Raison** : guerre contre Huban
```

  Statut : `en attente`, `acceptée`, `refusée`. Valeurs en JSON sur une ligne. Le champ suit la syntaxe de `corrections.json` (`[clé=valeur]` pour un élément de liste). Acceptée → correction (`valeur` = proposé), puis `recalculer`.
- **`README.md`** de `moteur/` : écrit par `terminer` (sens des fichiers, échelles, couches) ; ne pas l'éditer.
- **Archives** : `archives/<n>-<AAAA-MM-JJ>/` contient `etats/`, `index.json`, `faits.json`, `profil.json` de la génération `n` ; jamais supprimées par le moteur.
- **Banque** : recopiée automatiquement de `docs/` à chaque `preparer` (ou à la main par `gmw_migrer_docs.py` ; `banque.origine = docs`, elle fait foi ; un fichier différent déjà dans `banque/` n'est jamais écrasé) ; sinon `banque.origine = moteur` et les matrices viennent de `tableaux/` (générées depuis les fiches, cellule vide = paire sans valeur). `gmw_relations.py` lit `moteur/banque/` (matrice absente : `moteur/tableaux/`), sinon `docs/`.
- **Tableaux** : nombres à **virgule décimale** (`140,28`) pour Excel en français ; chiffre absent = cellule vide ; `puissance_militaire` et `industrie` viennent de `faits.json`, tout le reste des fiches.
