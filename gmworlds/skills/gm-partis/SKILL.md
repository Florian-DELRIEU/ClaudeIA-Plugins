---
name: gm-partis
description: "Décide les partis et les mouvements politiques d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : mode des partis permis par le régime (interdits, parti unique, factions tolérées, restreint, libre), partis qui regroupent des groupes d'intérêt de la scène, élections ; mouvements (républicain, nationaliste de minorité, ouvrier, sectaire…) avec soutien en %, radicalisme (passif, agitateur, protestataire, émeutier), demandes de loi et pressions sur les groupes. Écrit les sections partis et mouvements de moteur/etats/{id}-{slug}.json après la scène. Déclencher pour /gm-partis (ex gmworlds-partis), « partis de tel État », « quels mouvements ? », « qui est dans quel parti ? », « élections », « risque d'émeute », « mouvement séparatiste », domaine partis de gmworlds. Groupes d'intérêt, poids et approbation → gm-politique ; écrire la note HTML → Azgaars ; tirer un événement politique → jdr:jdr-worlds."
---

# gmworlds — partis et mouvements politiques d'un État

Domaine `partis` (ordre 72) : sections `partis` et `mouvements` (couche **dynamique** : elles glissent peu à peu d'une génération à l'autre). À faire **après** la scène (`gm-politique`, passage « scène »), la société, la culture et la diplomatie, **avant** les personnages et la synthèse. Dépend de `scene`, `politique.lois`, `societe`, `culture`, `diplomatie`.

Outils : `scripts/` (Python ≥ 3.10, bibliothèque standard), lancés depuis le dossier du skill ; `python` sous Windows ; chemins entre guillemets. Lire d'abord `references/jugement.md` (méthode commune, entrées, sortie).

## 0. Repères avant de décider

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> partis --reperes
```

Rend : nombre de mouvements attendu (`mouvementsMin` à `mouvementsMax`, selon la taille), les réglages de partis du **régime** (`modes` admis, `defaut`, `max`, `elections` en années ou null), les `formes` et le `regroupement` du profil, les groupes de la scène (id, poids, niveau, position, approbation) et les types de mouvement du profil avec leurs seuils de création et de maintien.

**Jamais de chiffre à l'affichage** : les niveaux (dominant, puissant, influent, marginal, infime) et les noms d'approbation sont ce que Florian lit ; les poids et soutiens servent au calcul.

## 1. Partis

1. **Mode** (`modePartis`) : choisir **dans la liste `modes` du régime** (V20). Partir de `defaut`, puis moduler par jugement : sans suffrage, jamais plus que des factions ; guerre ou état d'urgence → plus restrictif ; culture politique ancienne → plus ouvert.
   - `interdits` : aucun parti. Des partis clandestins (position `reprimee`) sont permis.
   - `unique` : exactement un parti, qui regroupe les groupes au pouvoir (et le plus souvent tous).
   - `factions-tolerees` : des factions de cour ou d'ordre, sans élections ouvertes.
   - `restreint` : quelques partis autorisés, sous conditions (cens, loyauté au souverain).
   - `libre` : partis ouverts, jusqu'à `max`.
2. **Élections** (`electionsAns`) : la périodicité `elections` du régime (entier en années), ou `null` s'il n'y en a pas. Ni campagne ni calendrier.
3. **Partis** : un parti **regroupe des groupes d'intérêt de la scène** (`groupes` = ids de `scene.groupes`). Règles dures :
   - un groupe est dans **un seul** parti, jamais deux (V19) ; un groupe sans parti reste valide (indépendant), sauf en parti unique ;
   - tous les groupes d'un parti sont **du même côté** : tous au pouvoir ou tous hors du pouvoir (V21), et la `position` du parti dit ce côté. Un parti entre ou sort du gouvernement d'un bloc ;
   - le nombre de partis ne dépasse pas `max` du régime (V20).
   - Regrouper par affinité d'orientation (conservateurs + propriétaires + clergé ; intelligentsia + bourgeoisie libérale), pas au hasard.
4. **Forme** : un mot de `profil.partis.formes` (parti, faction de cour, ordre, ligue, clan…), adapté à l'époque. `nom` local, `plateforme` (ce que le parti défend, une phrase concrète), `chef` (nom tiré de la culture ; si un groupe du parti a déjà un `chef`, partir de lui), `libellePosition` en mots du monde.
5. **Poids et niveau** : un parti n'a **pas de poids saisi**. Son `poids` (somme des poids de ses groupes) et son `niveau` (mêmes seuils que les groupes) sont **écrits par le script** dans la fiche depuis 0.15.0 (format 1.3) : ne pas les saisir. V19 et V26 les vérifient. Un parti de trois groupes marginaux peut être influent.

## 2. Mouvements

Un mouvement est un **soutien populaire** à une idée, hors du total de poids de la scène. Il pousse sur des groupes d'intérêt.

1. **Quels mouvements** : prendre dans `typesDeMouvement` du `--reperes` les types dont les `conditions` sont remplies (urbanisation, minorité ≥ seuil, loi en vigueur), selon la carte : minorité culturelle notable → mouvement de minorité ; protectorat ou statut Vassal → séparatiste ou national ; religion tolérée → religieux ; forte industrie → ouvrier. Nombre dans la fourchette `mouvementsMin` à `mouvementsMax` (avertissement V16 sinon). Aucun mouvement n'est obligatoire sous un régime très répressif, mais un mouvement qui ne peut pas s'exprimer reste clandestin (position `reprimee`).
2. **`type` = l'id du type du profil** (V22), pas un libellé libre. `categorie` = celle du type. `nom` local (« Cercles républicains de la côte »).
3. **`demandes`** : de **vraies lois du profil** (`domaine` + `option` de `profil.lois`, ex. `suffrage` + `universel`, `presse` + `liberte-de-la-presse`) ; reprendre `veut` du type en l'adaptant. Pas de pseudo-domaine (« régime = république » n'existe pas comme loi) : demander un changement de régime se dit par les lois qui le définissent, ou en texte dans `orientation`. V22 refuse une demande qui n'est pas une loi du profil.
4. **Soutien** (% de la population) : au moins le seuil de **maintien** de la catégorie (sinon le mouvement se serait dissous, V22) ; un mouvement tout neuf démarre au seuil de **création** ou au-dessus. Le tirer de la carte : minorité de 14 % → soutien d'un mouvement de minorité plausible entre 5 et 14 %, jamais au-dessus de sa part.
5. **Radicalisme** (`passif`, `agitateur`, `protestataire`, `emeutier`) : il monte avec l'**écart** entre les lois en vigueur et les demandes, avec le poids des groupes radicaux, hostiles ou mécontents de la scène (lire leur `approbation`), et avec la répression. Pas d'écart, pas de radicalisme élevé (V24). `protestataire` et `emeutier` doivent apparaître dans la **synthèse** (V23) : le dire à `gm-synthese`, qui lira la section.
6. **Pressions** : `{groupe, effet, intensite 1 à 3, pourquoi}`. Le mouvement agit sur un groupe de la scène (id existant, V22) : `renforce`, `affaiblit`, `radicalise`, `divise` ou `ralliement` (le groupe rejoint le mouvement). Le `groupeAssocie` du type est la cible naturelle.
7. `porteurs`, `chef`, `leviers` (grèves, presse, rue, sociétés secrètes, chaires), `orientation` (ce que le mouvement veut ici et maintenant, liée aux faits), `tendance` (↑ ↓ →), `position` et `libellePosition`.

## Sortie (domaine `partis`)

```json
{
  "partis": {
    "modePartis": "restreint", "electionsAns": 5,
    "partis": [
      {"id": "union-conservatrice", "nom": "Union conservatrice", "forme": "parti",
       "groupes": ["proprietaires-terriens", "clerge"], "plateforme": "…", "chef": "…",
       "position": "pouvoir", "libellePosition": "Majorité du cabinet", "niveau": "puissant"}
    ]
  },
  "mouvements": {
    "mouvements": [
      {"id": "republicain", "nom": "Cercles républicains", "type": "republicain", "categorie": "ideologique",
       "porteurs": "…", "chef": "…", "leviers": "…", "orientation": "…",
       "demandes": [{"domaine": "suffrage", "option": "universel"}],
       "soutien": 12, "radicalisme": "agitateur", "tendance": "↑",
       "position": "toleree", "libellePosition": "Toléré",
       "pressions": [{"groupe": "intellectuels", "effet": "renforce", "intensite": 2, "pourquoi": "…"}]}
    ]
  }
}
```

Mode `interdits` sans parti clandestin : `"partis": []`. Aucun mouvement : `"mouvements": []`. Les deux sections s'écrivent ensemble.

## Écrire

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> partis --entree decision.json
```

Contrôles du script : schéma, V19 (groupe dans un seul parti, groupes existants, niveau = somme des poids), V20 (mode admis par le régime, interdits, unique, max), V21 (même côté), V22 (type, catégorie, demandes, soutien, pressions), V23 et V24 (avertissements : mouvement dangereux oublié de la synthèse, demandes déjà la loi, radicalisme sans écart), V16 (nombre de mouvements). Erreur = rien n'est écrit. Les CSV `tableaux/partis.csv` et `tableaux/mouvements.csv` sont régénérés par le script.

Hors création, l'**inertie** s'applique : pas de parti ni de mouvement ajouté ou retiré, pas de changement du mode des partis, soutien de ±5 points au plus et radicalisme d'un palier au plus par génération (`regles.json` › inertie) ; au-delà, le changement va dans `propositions.md`.

Un changement de loi de suffrage ou de régime refait les partis puis les mouvements (`gmw_dependances.py`) ; un changement de la scène refait seulement `partis`.
