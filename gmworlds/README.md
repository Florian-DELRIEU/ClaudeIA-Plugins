# gmworlds — moteur d'États pour les cartes FMG

Plugin Claude **en cours de construction** (version 0.X, bêta). Il lit une carte `.map` d'Azgaar's Fantasy Map Generator (FMG) **sans jamais la modifier** et décrit chaque État dans un dossier `moteur/` placé à côté de la carte : politique, économie, société, culture, militaire, diplomatie, personnages, synthèse.

- **Photo à un instant t**, avec des tendances (↑ ↓ →), sans simulation par tours.
- Les fichiers de `moteur/` sont le **contrat** avec le plugin Azgaars, qui les lit pour écrire les notes HTML (voir `commun/references/format-moteur.md`).
- Régimes, lois, groupes d'intérêt et secteurs viennent de **profils d'époque ou d'univers** en données, jamais du code.
- À ne pas confondre avec le skill `jdr:jdr-worlds` (tirages d'événements), qui reste séparé : **décrire et décider = gmworlds ; modifier la carte = Azgaars ; tirer des événements = `jdr:jdr-worlds`** (détail : `commun/references/frontieres.md`).
- **Banque du monde** (relations, attitudes, liens, personnages) : tout se lit depuis `moteur/banque/`, avec repli sur l'ancien `docs/` (jamais supprimé ni écrit). Voir `commun/references/banque.md` ; basculer un monde : `gmw_migrer_docs.py`.

## État d'avancement

| Version | Contenu |
|---|---|
| 0.1.0 | Squelette, `construire.py`, bibliothèque de lecture (`fmg/` d'Azgaars 1.10.1, `gmw.chemins`, `gmw.io`) |
| 0.2.0 | Contrat de `moteur/` : `format-moteur.md`, schémas, validateur `gmw/schema.py` |
| 0.3.0 | Profils : socle, 7 époques, `genres/fantasy`, univers `warhammer-40k` ; `gmw_profil.py` (héritage, empilement, extensions du monde) |
| 0.4.0 | Faits de la carte (`gmw_faits.py`), étalon (`gmw_etalon.py`, tests), dépendances, corrections, vérificateur (`gmw_verifier.py`) ; règles dans `references/regles.md` |
| 0.5.0 | 8 skills de domaine (politique, économie, société, culture, militaire, diplomatie, personnages, synthèse), méthode commune `references/jugement.md`, écriture validée `gmw_section.py` |
| 0.6.0 | `gmworlds-moteur` (modes création, actualisation, recalcul ; archives, `index.json`, `propositions.md`, reprise après coupure) et `gmworlds-profils` ; banque (`gmw_relations.py`, `gmw_migrer_docs.py`) ; tableaux CSV (`gmw_tableaux.py`) |
| 0.7.0 | Comparaison à l'étalon (`gmw_comparer.py`, critère M1) ; essai science-fiction sur Aganland avec les profils `espace` et `warhammer-40k` (3 États chacun, 0 erreur) |
| 0.8.0 | Bascule de la banque (tout se lit depuis `moteur/banque/`, repli sur `docs/`), `frontieres.md` (qui fait quoi), test des descriptions de skills (< 1 024 caractères) |
| 0.9.0 | Tous les CSV générés dans `moteur/tableaux/` (finances, puissance, relations, attitudes), régénérés à chaque écriture de fiche, règle V15 ; sens du `solde` (revenu net par période, faible ≠ ruine) |
| 0.10.0 | Banque `docs/` recopiée automatiquement dans `moteur/banque/` à chaque génération (jamais d'écrasement d'un fichier différent) ; sans `docs/`, banque générée |
| 0.11.0 | Fiches plus riches : nombre de groupes d'intérêt selon la taille de l'État et le profil, atouts et fragilités plus nombreux et appuyés sur la carte, qui décide les lois (organes, processus, glossaire), détails dans chaque domaine (fiche 1.1) ; profils plus variés (régimes, organes législatifs, lois, groupes) |
| 0.12.0 | Partis et mouvements : sections `partis` et `mouvements` de la fiche (format 1.2), niveaux d'influence des groupes (dominant, puissant, influent, marginal, infime), somme des poids « environ 100 » (V05, V16 ajustées), approbation en 7 niveaux nommés, `regimes[].partis` et types de `mouvements` dans les 10 profils ; skill, vérificateur V19 à V25 et essai à venir (0.13.0, 0.14.0) |
| 0.13.0 | Partis et mouvements, lot B : skill `gmworlds-partis` (domaine `partis` rattaché à lui, plus à `gmworlds-politique`), vérificateur V19 à V25 (partis, mouvements, approbation), inertie de `partis` et `mouvements`, tableaux `partis.csv` et `mouvements.csv`, `--reperes` étendu ; essai et Azgaars à venir (0.14.0) |
| 0.15.0 | Valeurs calculées écrites dans les fiches (format 1.3) : `niveau` de chaque groupe de la scène, `poids` et `niveau` de chaque parti, écrits par `gmw_section.py` (et remis à jour après une correction) ; vérificateur V26 ; Azgaars n'a plus rien à recalculer (lot 1 à venir) |
| 0.16.0 | Skill autonome `planche-uniformes` : planches d'uniformes militaires (PNG, SVG), avec lecture facultative de `moteur/etats/` |
| 0.17.0 | Skill autonome `drapeaux`, séparé de `planche-uniformes` ; dessin commun aux deux dans `commun/dessin/` |
| 0.18.0 | `planche-uniformes` : lot « science-fiction gothique » (armures, masques, armes laser, tenues par milieu) |
| 0.19.0 | `planche-uniformes` : bras pliés, cinq façons de porter une arme longue |
| 0.20.0 | `planche-uniformes` : six casques étanches gothiques |
| 0.21.0 | `planche-uniformes` : armes redessinées, armes blanches classiques et ornées, postures, uniformes des deux guerres mondiales |
| 0.22.0 | Skill `armurerie` : armes dessinées en détail, simplifiées pour les soldats, conservées dans `lore-perso` |
| 0.23.0 | `planche-uniformes` : catalogue avec ID, recherche par pays et époque, tenues prêtes |
| 0.24.0 | `planche-uniformes` : vestes en éléments interchangeables (col, manches, poignets, fermeture, poches, bas) |
| 0.25.0 | `planche-uniformes` : 30 tenues allemandes 1939-1945 |
| 0.26.0 | `planche-uniformes` : principales armées de 14-18 et 39-45 (192 tenues), casques, cols et armes d'époque |
| 0.27.0 | Skills de dessin renommés `gm-planche-uniformes`, `gm-drapeaux` et `gm-armurerie` |
| 0.28.0 | Skills du moteur renommés de `gmworlds-…` en `gm-…` (`gm-moteur`, `gm-politique`…) |
| 0.32.0 | Skill `gm-vehicules` : schémas de véhicules et d'artillerie, de profil et à l'échelle |
| 0.33.0 | `gm-vehicules` : vue en coupe légendée sur demande |
| 0.34.0 | `gm-vehicules` : vues de face et de dessus |
| 0.36.0 | Skill `gm-incarnation` : une discussion joue un État, une faction ou le coordinateur, avec brouillard de guerre |
| 0.37.0 | `gm-incarnation` : agents Haiku ou Sonnet par personnage (créés à chaque scène, dormants en option), cartes de jeu tirées des fiches |
| 0.38.0 | `gm-incarnation` : agents réservés aux factions à secrets, dormants, avec carnet secret |
| 0.39.0 | `gm-incarnation` : un gardien des secrets par État, interrogé par la discussion, qui joue tout |
| 0.40.0 | `gm-incarnation` : géographie lue dans l'atlas d'`azgaars-geographie` |
| 0.41.0 | Fiches périmées signalées, `--recreer`, « la carte fait loi », homonymes (V27) ; `gm-incarnation` : dossier obligatoire, débats développés, journal unique, calendrier |

Une génération complète se lance avec `gm-moteur` ; chaque domaine se décide avec son skill.

## Organisation

```
gmworlds/
  .claude-plugin/plugin.json
  manifeste.json      quel fichier de commun/ va dans quel skill
  construire.py       recopie commun/ dans les skills ; --verifier contrôle tout
  commun/             SOURCE UNIQUE (ne jamais éditer les copies des skills)
    lib/fmg/          copie d'Azgaars, lecture seule (voir ORIGINE.md)
    lib/gmw/          bibliothèque du moteur
    dessin/           dessin vectoriel des skills gm-armurerie, gm-drapeaux, gm-planche-uniformes et gm-vehicules
    schemas/          contrat des fichiers de moteur/
    references/       contrat, règles, jugement, frontieres.md (qui fait quoi), banque.md (bascule)
    profils/          socle/, epoques/, univers/, genres/ : profil.json + profil.md (données, aucun catalogue dans le code)
    scripts/          outils en ligne de commande (gmw_moteur.py, gmw_section.py, gmw_profil.py, gmw_faits.py, gmw_verifier.py, gmw_dependances.py, gmw_relations.py, gmw_migrer_docs.py, gmw_tableaux.py, gmw_etalon.py, gmw_comparer.py, gmw_notes.py)
  skills/<skill>/     SKILL.md, references/, scripts/ (copies)
  tests/              tests ; la carte de test vient de GMW_CARTE_TEST
```

## Développer

```
python construire.py               # recopie commun/ dans les skills
python construire.py --verifier    # contrôle : copies, versions, CHANGELOG, empreinte de fmg/, pas de carte
GMW_CARTE_TEST=/chemin/carte.map GMW_BANQUE_TEST=/chemin/docs python -m unittest discover -s tests
```

- Bibliothèque standard de Python seulement (3.10+), sauf `skills/gm-armurerie`, `skills/gm-drapeaux`, `skills/gm-planche-uniformes` et `skills/gm-vehicules` (rendu PNG : `rsvg-convert`, `cairosvg` ou Chrome ; Pillow).
- **Dépôt public** : jamais de carte, de note ni de banque `docs/` dans ce dossier. Les tests qui ont besoin d'une carte lisent la variable `GMW_CARTE_TEST` et passent leur tour si elle manque.
- Versions : règle du `CLAUDE.md` du dépôt (`0.X.Y` tant que Florian n'a pas déclaré la première version finie).
