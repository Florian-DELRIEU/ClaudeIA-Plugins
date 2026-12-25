# Règles du moteur gmworlds — calculs, dépendances, corrections, vérificateur

Ce document fait foi avec `regles.json` (seuils) et `domaines.json` (ordre et dépendances). Les seuils sont des **conventions du plugin**, pas des faits de FMG. Ils se changent par des données, jamais dans le code (D17) : une clé `regles` de même forme dans un profil, une extension ou un fichier de `moteur/extensions/` remplace seulement les clés données.

## 1. Faits calculés (`gmw_faits.py` → `moteur/faits.json`)

Tout vient de la carte, lue en lecture seule. Un chiffre absent reste absent (jamais zéro).

| Fait | Calcul |
|---|---|
| Population | ruraux × échelle + urbains × échelle × taux d'urbanisation (FMG) |
| Recettes, solde | `economy.collected`, `economy.treasury` (le « trésor » de FMG est un **solde** : revenu net d'une période type, recettes − dépenses − corruption, pas une réserve ; négatif = déficit, faible ≠ ruine) |
| Rangs (recettes, solde, forces, puissance) | 1 = la plus forte valeur ; ex æquo = même rang ; un État sans valeur n'est pas classé |
| Corruption | `corruptionPct` = taux voté (`budget.corruption`) ; `detourne` = montant perdu (`economy.pocketed`) |
| Dépenses | postes FMG renommés : `military` → `armee`, `court` → `cour`, `administration`, `infrastructure` → `infrastructures` ; triées par montant décroissant ; `part` = montant / total des dépenses |
| Forces | `effectif` = hommes de tous les régiments ; `regiments` = toutes les formations FMG (terrestres et navales, comme `analysis.nbRegiments`) ; `formationsNavales` = celles marquées navales ; `rang` = rang de la puissance militaire (hommes × puissance du type) ; `partDepenses` = part de l'armée dans les dépenses |
| Statut | `en-guerre` si au moins une relation `Enemy` (dans un sens ou l'autre), sinon `en-paix` |
| Commerce | taux effectif de droits de douane sur tous les biens envers chaque État (`embargo` ou fraction) ; mesures sur des biens précis à part |
| Stabilité, agressivité | estimations d'Azgaars (`analysis.py`) : la stabilité de FMG n'est pas dans le fichier ; marquées comme estimations |

Chaque champ lu est contrôlé (présence, type) ; un écart donne **un** avertissement par champ et par génération, et le chiffre reste absent. Carte plus récente que la bibliothèque : un avertissement par génération.

## 2. Indice et catégorie de puissance

- **Indice** = moyenne de la population, de la puissance militaire, des recettes et de l'industrie, chacune rapportée à la première du monde (la première vaut 100). Formule des notes d'Aganland. Arrondi à 1 décimale (`indiceExact` garde 4 décimales).
- **Industrie** : indice d'Azgaars de 0 à 1 (60 % valeur des stocks des marchés, 40 % population urbaine).
- **Catégories** (seuils déduits des 23 notes d'Aganland, 11/12/2026 : écarts observés 40,7 / 36,0, 34,7 / 24,7, 16,8 / 14,6) :

| Catégorie | Indice |
|---|---|
| Grande puissance | ≥ 40 |
| Puissance majeure | ≥ 30 |
| Puissance régionale | ≥ 15 |
| Puissance mineure | < 15 |

Test : les 23 États d'Aganland reçoivent la même catégorie que dans leur note.

## 3. Parts de cultures et de religions

Part = cellules du territoire de l'État. Classe (fait, pas statut : le statut écrit est un jugement) :

| Classe | Condition |
|---|---|
| `unanime` | la première, part ≥ 99,5 % |
| `dominante` | la première, part ≥ 50 % |
| `relative` | la première, part < 50 % |
| `minorite` | les suivantes, part ≥ 2 % (minorité notable : à citer dans la fiche) |
| `trace` | les suivantes, part < 2 % |

## 4. Ordre de calcul et dépendances (`domaines.json`, `gmw_dependances.py`)

| Ordre | Domaine | Sections écrites | Dépend de |
|---|---|---|---|
| 10 | politique | identite, politique | faits |
| 20 | économie | economie, finances | faits, politique.lois |
| 30 | société | societe | faits, politique.regime, politique.lois |
| 40 | culture | culture | faits, economie.orientation, economie.secteurs |
| 50 | militaire | militaire, forces | faits, politique.regime, politique.lois |
| 60 | diplomatie | diplomatie | faits, banque |
| 70 | scène politique | scene | politique, société, économie, militaire, diplomatie |
| 72 | partis et mouvements | partis, mouvements | scene, politique.lois, société, culture, diplomatie |
| 80 | personnages | personnages | banque, politique.regime, politique.souverain, politique.gouvernement, scene, partis, mouvements |
| 90 | synthèse | synthese, evenements | tout le reste |

- Un domaine est à refaire si l'une de ses dépendances est le champ changé, un parent ou un enfant de ce champ ; puis, de proche en proche, tout domaine qui dépend d'une section refaite. Les sélecteurs `[clé=valeur]` sont ignorés.
- Exemple : `politique.regime` → société, militaire, scène politique, partis et mouvements, personnages, synthèse (pas l'économie, la culture ni la diplomatie).
- Ajouter un domaine : une entrée ici, ou une clé `domaines` (même forme) dans un fichier de `moteur/extensions/` ; `"retirer": true` enlève un domaine.

## 5. Corrections (`moteur/corrections.json`, `gmw.corrections`)

- Appliquées **après chaque décision du moteur** : `valeur` impose la valeur ; `verrou: true` garde la valeur de la fiche précédente (sans fiche précédente : avertissement, décision du moteur gardée).
- Chemin : points ; `[clé=valeur]` choisit un élément de liste (comparaison sans casse) ; un élément absent est créé.
- La section touchée reçoit `correction` dans `meta.source`.
- Les champs réellement changés sont rendus pour recalculer les domaines dépendants (section 4).

## 6. Vérificateur (`gmw_verifier.py DOSSIER [--carte CARTE]`)

Code de sortie 1 s'il y a au moins une erreur. Les faits viennent de la carte si elle est donnée (recalculés), sinon de `faits.json`.

| Code | Règle | Niveau |
|---|---|---|
| V01 | Chaque fichier du contrat (index, profil, corrections, fiches, extensions au format profil) passe son schéma | erreur |
| V02 | Le nom d'une fiche commence par le numéro de l'État ; l'État existe dans la carte | erreur |
| V03 | Les chiffres d'une fiche égalent ceux de la carte (population, villes, capitale, finances, dépenses par poste, forces, indice, rang et catégorie de puissance), à l'arrondi d'affichage près | erreur |
| V04 | Un chiffre que la carte ne donne pas reste absent (ex. économie non calculée) | erreur |
| V05 | Les poids de la scène politique totalisent environ 100 : tolérance de 0,5, plus 1 point par groupe infime, au plus 5 (§11) ; le `niveau` écrit d'un groupe correspond à son poids | erreur |
| V06 | Au moins un groupe de la scène est au pouvoir (position `pouvoir`) | erreur |
| V07 | Les dépenses sont triées par montant décroissant | avertissement |
| V08 | `synthese.statut` = `en-guerre` si et seulement si la carte a une guerre | erreur |
| V09 | `diplomatie.relations[].statutFMG` = statut de la carte | erreur |
| V10 | Parts de cultures et religions = carte (erreur) ; minorité notable absente de la fiche (avertissement) | erreur / avertissement |
| V11 | Régime, domaine et option de loi, groupe, strate, secteur, recrutement (par leur `id`) connus du profil résolu ou des extensions | avertissement (hors liste accepté) |
| V12 | Chaque correction à valeur imposée est bien dans la fiche | erreur |
| V13 | `index.json` présent (sinon avertissement) ; chaque fiche listée existe | erreur |
| V14 | L'empreinte de la carte est celle de la génération (`index.json`, `faits.json`) | avertissement (fiches à actualiser) |
| V15 | Chaque CSV généré (`tableaux/*.csv`, et l'ancien emplacement `banque/` d'origine moteur) est identique à ce que donnent les fiches et `faits.json` (`gmw_tableaux.py` le régénère) | erreur |
| V16 | Nombre de groupes de la scène (hors groupes infimes) dans la fourchette de la taille de l'État (§10), avec au moins un groupe idéologique | avertissement |
| V17 | Au moins `atoutsMin` atouts et `fragilitesMin` fragilités selon la taille (§10) | avertissement |
| V18 | La fiche politique dit qui décide les lois : un `role` dans `legislatif` ou `organes`, ou un `processusLegislatif` | avertissement |
| V19 | Partis : un groupe n'est que dans un seul parti ; tous les groupes d'un parti existent dans `scene` ; deux partis n'ont pas le même id ; le `niveau` écrit d'un parti correspond à la somme des poids de ses groupes | erreur |
| V20 | Partis : `modePartis` figure dans les `modes` du régime du profil ; `interdits` → aucun parti (sauf clandestins, position `reprimee`) ; `unique` → un seul parti ; le nombre de partis (hors clandestins) ne dépasse pas `max` du régime | erreur |
| V21 | Partis : un parti et tous ses groupes sont du même côté, au pouvoir (`scene.positionsPouvoir`) ou hors du pouvoir (comme dans Victoria 3, un parti entre ou sort du gouvernement d'un bloc) | erreur |
| V22 | Mouvements : `type` = id d'un type du profil (si le profil en a) et `categorie` = celle du type ; soutien au moins égal au seuil de maintien de la catégorie ; chaque `demandes[]` est une loi du profil (domaine et option) ; chaque `pressions[].groupe` existe dans la scène | erreur |
| V23 | Un mouvement `protestataire` ou `emeutier` n'est pas mentionné dans la synthèse (nom, id ou chef) ; un mouvement dont toutes les demandes sont déjà la loi en vigueur | avertissement |
| V24 | Radicalisme élevé (`protestataire`, `emeutier`) sans écart entre les lois en vigueur et les demandes du mouvement (ni loi refusée par son type) | avertissement |
| V25 | Approbation : un groupe `radical` au pouvoir absent de la synthèse ; un groupe `loyal` alors que le mouvement qui le porte (`groupeAssocie` de son type) conteste une loi en vigueur (les revendications d'un groupe sont du texte libre : on compare les demandes structurées du mouvement) | avertissement |
| V26 | Valeurs calculées écrites dans la fiche : `niveau` de chaque groupe de la scène, `poids` et `niveau` de chaque parti, justes d'après les poids (le script `gmw_section.py` les écrit ; un lecteur ne recalcule rien) | erreur en format 1.3 ou plus, avertissement pour une fiche plus ancienne |
| V27 | Un personnage ou un chef (groupe, parti, mouvement) porte le même nom dans plusieurs États : en changer un, sauf si c'est la même personne | avertissement |
| V16 (ajout) | Nombre de mouvements de la fiche dans la fourchette `mouvementsMin` à `mouvementsMax` de la taille de l'État | avertissement |
| V11 (ajout) | `legislatif.id` et `organes[].id` connus de `profil.legislatifs`, si le profil en a | avertissement |

Tolérances d'arrondi (`regles.json` → `tolerances`) : fractions ± 0,0051 ; indice ± 0,051 ; montants ± max(0,051 ; 0,5 %) ; entiers exacts.

## 7. Extensions d'un monde (D17)

Un fichier `moteur/extensions/*.json` au format profil (`gmworlds-profil/1.0`, `type: monde`) ajoute des régimes, lois, options, groupes, strates, secteurs, modes de recrutement, et au besoin une clé `regles` ou `domaines`. Il est chargé après le profil résolu ; `retirer` enlève un id. Le vérificateur l'accepte sans aucun changement de code. Exemple :

```json
{
  "format": "gmworlds-profil/1.0", "id": "lanternes", "type": "monde", "nom": "Lanternes d'Aganland",
  "regimes": [{"id": "republique-des-lanternes", "nom": "République des lanternes"}],
  "lois": [{"domaine": "eclairage", "libelle": "Éclairage public",
            "options": [{"id": "lanternes-obligatoires", "nom": "Lanternes obligatoires"}]}]
}
```

## 8. Étalon (`gmw_etalon.py`, tests seulement)

Lit les notes d'État en 4 couches d'une carte de référence (structure de `notes_etat.py` d'Azgaars) sous une forme comparable aux fiches. **L'étalon n'est jamais importé** dans `moteur/` (D10) : le script refuse d'écrire dans un dossier `moteur/`, et les fiches évaluées s'écrivent sans lire les notes (`jugement.md`, §3). Une section, une ligne d'en-tête ou un tableau non reconnu est signalé, jamais deviné.

## 9. Inertie (gmworlds 0.6.0)

`regles.json` → `inertie.glissementPoidsMax` (5) : hors création, un groupe de la scène ne gagne ni ne perd plus de 5 points de poids par génération, et aucun groupe n'est ajouté ni retiré ; au-delà, la décision va dans `propositions.md` (`gmw.moteur.garder_structure`). Les sections de la couche Structure (table `couches` de `domaines.json`) ne changent qu'avec l'accord de Florian.

**Partis et mouvements (0.13.0)**, couche dynamique, même mécanisme (`gmw.moteur.garder_structure`) : hors création, la section est gardée et le changement va dans `propositions.md` (champ `partis.partis` ou `mouvements.mouvements`) si un parti est ajouté ou retiré, si `modePartis` change, si un mouvement est ajouté ou retiré, si un `soutien` bouge de plus de `inertie.glissementSoutienMax` points (5), ou si le `radicalisme` change de plus de `inertie.glissementRadicalismeMax` palier (1). Les groupes d'un parti, la plateforme, les pressions et les tendances bougent librement. En actualisation, `partis` fait partie des domaines à revoir avec `scene`.


## 10. Richesse des fiches (gmworlds 0.11.0)

`regles.json` → `richesse` : repères selon la population totale de l'État (le dernier palier atteint), lus par `gmw_section.py MOTEUR ETAT DOMAINE --reperes` et contrôlés par V16 et V17.

| Palier | Population | Groupes d'intérêt | Atouts min. | Fragilités min. |
|---|---|---|---|---|
| petit État | < 300 000 | 5 à 7 | 3 | 3 |
| État moyen | 300 000 à 1 M | 6 à 9 | 4 | 4 |
| grand État | 1 M à 2,5 M | 8 à 11 | 5 | 5 |
| très grand État | 2,5 M à 5 M | 10 à 14 | 6 | 6 |
| État géant | ≥ 5 M | 12 à 16 | 7 | 7 |

Le profil décale la fourchette des groupes par `regles.richesse.ajustementGroupes` : ère industrielle, guerres mondiales et Warhammer 40K +1, contemporain +2, Antiquité et Moyen Âge −1 (sociétés moins fragmentées en groupes organisés). Une extension du monde peut changer paliers et ajustement de la même façon. Ce sont des repères : un écart est un avertissement, jamais une erreur. V18 vérifie que la fiche dit qui décide les lois.

## 11. Niveaux d'influence, somme des poids, partis et mouvements (gmworlds 0.12.0)

`regles.json` › `scene`, `partis`, `mouvements`, `richesse`. Seuils du plugin, pas de Victoria 3 (qui ne connaît que Puissant, Influent et Marginalisé) ; un profil ou une extension peut les remplacer par une clé `regles`.

| Niveau | Poids (% du total) | Sens |
|---|---|---|
| Dominant | 40 et plus (plus de 50 : majoritaire) | décide seul ou presque |
| Puissant | 20 à 39 | pèse dans toute décision |
| Influent | 5 à 19 | se fait écouter, peut bloquer |
| Marginal | 1 à 4 | représenté, rarement décisif |
| Infime | moins de 1 | négligeable aujourd'hui, peut devenir un facteur de changement |

- Les poids sont entiers, sauf ceux d'un groupe infime (0,5). Le niveau est le dernier dont `poidsMin` est atteint ; `niveau` écrit dans la fiche et poids doivent concorder (V05) ; sans `niveau`, il se déduit du poids.
- **Somme** : elle vise 100. Tolérance = `tolerance` (0,5) + `toleranceParInfime` (1) par groupe infime, au plus `toleranceMax` (5). Hors de la plage : erreur V05 ; dans la plage mais différente de 100 : rien à signaler.
- Un parti a le niveau que donne la somme des poids de ses groupes, avec les mêmes seuils ; son poids n'est jamais saisi.
- Les groupes infimes ne comptent pas dans le nombre de groupes attendu selon la taille de l'État (V16, `comptesDansLeNombreDeGroupes`).
- **Approbation** (`scene.approbations`) : sept noms, du plus hostile au plus loyal, jamais de chiffre dans la fiche : radical, hostile, mécontent, neutre, satisfait, favorable, loyal.
- **Mouvements** : seuils de création et de maintien du soutien (% de la population) par catégorie : idéologique 5 / 2,5, culturel et culturel majoritaire 20 / 10, religieux 10 / 5 (ordres de grandeur de Victoria 3), pan-national 10 / 5 (valeur du plugin) ; radicalisme en 4 niveaux ; nombre de mouvements attendu selon la taille (`richesse.paliers[].mouvementsMin` et `mouvementsMax`, décalés par `ajustementMouvements`). Contrôles : V16 (nombre), V19 à V25 (gmworlds 0.13.0, §6). Tableaux `partis.csv` et `mouvements.csv` : un parti ou un mouvement par ligne ; le poids d'un parti est la somme des poids de ses groupes ; fichiers écrits seulement si une fiche a la section (V15 les contrôle alors).
