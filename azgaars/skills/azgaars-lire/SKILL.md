---
name: azgaars-lire
description: "Lit une sauvegarde .map d'Azgaar's Fantasy Map Generator (FMG 1.163) sans la modifier : résumé, santé, listes (états, villes, provinces, cultures, religions, régiments, marqueurs, zones, marchés), extraction, analyse stratégique, comparaison de deux cartes, banque du monde moteur/banque/ ou docs/ (relations, attitudes, fiches et liens des personnages). Déclencher pour la consulter : « résume ma carte », « qui est en guerre ? », « quelles relations entre X et Y ? », et même sans demande explicite avant une scène, négociation ou événement entre États ou dirigeants. Diagnostic seul : pour réparer, azgaars-reparer ; pour écrire une note, azgaars-note ; pas pour une campagne de JDR (jdr-worlds)."
---

# Azgaars — lire une carte FMG

Ce skill **lit** une sauvegarde `.map` d'Azgaar's Fantasy Map Generator (FMG) au format **1.163.0** et en rend le contenu en français. Il n'écrit **jamais** de carte.

Tous les outils sont dans le dossier `scripts/` de ce skill. Ils n'utilisent que la bibliothèque standard de Python (3.10 ou plus récent) : rien à installer.

## 0. Carte de campagne

Carte actuelle `<Nom>.map` = seule base de travail ; sauvegardes `<Nom>-<année>[-<n°mois>].map` rangées dans `sauvegarde/`. Ouvre toujours `<Nom>.map`, jamais une sauvegarde, sauf comparaison (`fmg_diff.py`) ou restauration demandée. Hors campagne (fichier isolé), comportement par défaut. Détails : `references/convention-cartes.md`.

## 1. Avant toute réponse

1. **Trouve le fichier.** Dans le chat, les fichiers joints sont dans `/mnt/user-data/uploads/`. Les noms contiennent souvent des espaces : mets toujours le chemin entre guillemets.
2. **Lance le résumé**, toujours en premier :

   ```bash
   python3 scripts/fmg_info.py "/mnt/user-data/uploads/Ma carte 2026-11-10-12-17.map"
   ```

   (`python` au lieu de `python3` sous Windows.) Lance les commandes depuis le dossier du skill, ou donne le chemin complet de `scripts/`.
3. **Lis la ligne « Version »** et applique la règle :

   | Version de la carte | Ce que tu fais |
   |---|---|
   | 1.163.0 (supportée) | Toutes les commandes de ce skill |
   | Plus ancienne, depuis la 1.108 | Toutes les commandes de lecture répondent : la carte est convertie en mémoire, le fichier n'est pas touché. Cite les limites que `fmg_info.py` affiche (« À savoir ») quand elles touchent la question : une donnée absente n'est pas nulle. Pour **modifier** la carte : « Ouvre-la dans FMG, qui la met au format, puis ré-enregistre-la et renvoie-la-moi. » |
   | Avant la 1.108 | Seuls `fmg_info.py` et `fmg_check.py` répondent. Même conseil : la ré-enregistrer dans FMG |
   | Plus récente | La lecture fonctionne si la carte a 57 blocs. Silence par défaut sur la mise à jour du plugin : FMG sort une version tous les quelques jours, un simple écart de version n'est pas un problème. Ne mentionne la mise à jour (et ne propose `azgaars-version`) que si l'écart est **notable** : structure non reconnue (autre nombre de blocs, ou code `NEWER_VERSION_UNKNOWN_LAYOUT`), erreur du diagnostic, ou entrée de `azgaars-version/references/wiki/Changelog.md` entre 1.163.0 et la version de la carte qui touche le format de sauvegarde ou une migration de données. Si un champ précis paraît incohérent, consulte ce Changelog avant de conclure. Sinon : aucun avertissement, aucune proposition |

4. Si `fmg_info.py` rend « ILLISIBLE » ou si le diagnostic signale une **erreur**, arrête-toi : propose `azgaars-reparer` s'il est installé ; sinon, explique le diagnostic et conseille de charger la carte dans FMG (qui répare ce qu'il peut au chargement), puis de la ré-enregistrer.

Le fichier peut être compressé (gzip) ou encodé en base64 : les outils le lisent tels quels.

## 2. Quelle commande pour quelle demande

| Demande | Commande |
|---|---|
| Vue d'ensemble, « résume ma carte » | `fmg_info.py CARTE` (`--states 20` pour détailler plus d'états) |
| Liste ou détail d'une famille | `fmg_extract.py CARTE FAMILLE` |
| Limiter à un état | `fmg_extract.py CARTE burgs --state 17` |
| Tableau pour un tableur | `fmg_extract.py CARTE burgs --format csv --out villes.csv` |
| Analyse stratégique, rapport de situation | `fmg_extract.py CARTE snapshot` |
| Santé de la carte | `fmg_check.py CARTE` |
| Différences entre deux versions | `fmg_diff.py AVANT APRÈS` (`--blocks-only`, `--max 200`) |
| Bloc brut de la table | `fmg_extract.py CARTE block:NOM` (noms dans `references/format-1.163.md`) |
| Relations entre États, liens entre personnages (banque `moteur/banque/`, sinon `docs/`) | `docs_relations.py --map CARTE noms…` (section 6) |
| Partis et mouvements politiques d'un État (moteur gmworlds, noms seulement) | `moteur_partis.py --map CARTE État…` ou `--tous` (rien sans `moteur/` ni sections `partis`/`mouvements`) |

Familles de `fmg_extract.py` :

| Famille | Contenu | `--state` |
|---|---|---|
| `states` | Nom, forme, capitale, population, villes, provinces, régiments, effectifs, taxes, trésor | oui |
| `burgs` | Villes : état, culture, habitants, port, bâtiments, position, production | oui |
| `provinces` | Nom, état, capitale | oui |
| `cultures`, `religions` | Type, base de noms (identifiant) ou divinité, centre | non |
| `biomes`, `name_bases` | Biomes (cellules, types, règles de climat) ; bases de noms et cultures qui s'en servent | non |
| `regiments` | Régiments avec effectifs **en hommes** par type d'unité | oui |
| `units` | Types d'unités définis dans les réglages, avec leurs caractéristiques de combat (attack, defense, speed, range, morale) et leur puissance calculée (`power`) | non |
| `events` | Histoire de la carte (Chronique, FMG 1.159) : guerres, batailles, alliances, vassalités, événements libres, avec dates, camps, vainqueur, notes ; `played` dit si une bataille a une rediffusion (jamais sortie : trop lourde) | oui |
| `markers`, `zones`, `journeys` | Annotations, avec leurs notes | non |
| `markets`, `goods` | Marchés (ville centre, stocks) et biens | `markets` : oui |
| `notes` | Toutes les notes portées par les entités, événements compris | non |
| `positions` | Positions `(x, y, cellule)` connues de la carte | non |
| `snapshot` | Analyse stratégique complète | non |

Un état, une ville ou une province s'identifie par son numéro `i`. Pour retrouver un numéro à partir d'un nom, extrais la famille et cherche le nom dans le résultat.

## 3. Grandes sorties

Une carte compte souvent plus de 1 000 villes et 10 000 échanges. **Ne colle jamais une extraction entière dans la réponse.**
- Écris-la dans un fichier de travail avec `--out`, puis lis-la ou filtre-la avec un petit script Python.
- Dans la réponse, donne un tableau des lignes utiles (10 à 20) et propose le fichier complet : dans le chat, écris-le dans `/mnt/user-data/outputs/`.
- N'affiche jamais en entier une icône personnalisée (data-URI de `settings.customIcons`) : `fmg_extract.py` tronque toute data-URI de plus de 120 caractères ; ne la reconstitue pas. Le bloc SVG n'est jamais extrait.

## 4. Unités et lecture des chiffres

Les outils convertissent déjà les points de la carte : **ne reconvertis pas**. Population en **habitants**, effectifs en **hommes**, coordonnées `x`, `y` en pixels (origine en haut à gauche : « au nord » = `y` plus petit). Échelle de population, population d'un état, détails : section « 5. Unités : détails » (lignes 36–42) de `references/lecture-details.md`.

- **Trésor, recettes, prix** : dans l'unité monétaire de FMG, sans conversion. Le trésor de FMG est le solde d'une journée type, pas une réserve : ne juge jamais une situation financière sur lui seul (grille de `azgaars-economie`, `references/sante-financiere.md`). Détails : `references/rappel-tresor.md`.
- **Économie non calculée** : `fmg_info.py` le dit. Trésor et production valent alors `null` ; échanges et stocks des marchés sortent vides. Ce sont des valeurs absentes, pas nulles. Dis-le à Florian : dans FMG, Tools → Regenerate → Economy, puis ré-enregistrer.

## 5. Analyse, comparaison, diagnostic : l'essentiel

Avant de commenter une sortie, lis la section utile de `references/lecture-details.md` (outil Read, `offset`/`limit`) :

| Sortie | À retenir | Section (lignes) |
|---|---|---|
| `snapshot` | Statut diplomatique et guerres = **faits** de la carte ; guerres `generated` = histoire générée par FMG, pas le travail de Florian ; puissance, industrie, agressivité, stabilité = **indices calculés** par le plugin, à présenter comme estimations avec leur base ; relief approché. Histoire d'une guerre : `events --state N` | 1 (5–12) |
| `fmg_diff.py` | Notes plus à jour → `azgaars-maj`. Blocs 0 et 5 = bruit ; bloc « dérivé » = recalcul de FMG ; une ancienne carte est comparée après conversion | 2 (13–21) |
| `fmg_check.py` | ERREUR → proposer `azgaars-reparer` ; avertissement = toléré par FMG, pas alarmant ; codes 0/1/2/3 ; règles géométriques non vérifiables ici | 3 (22–28) |
| Question hors fichier | Cellule d'un point, voisins, hauteur, dessin SVG, historique des modifications : **dis-le franchement** plutôt que de deviner | 4 (29–35) |
| Pièges | `removed: true` écarté, élément 0 réservé ; numéros `i` ≠ rangs ; notes HTML rendues en texte ; sortie UTF-8 | 6 (43–48) |

## 6. Banque du monde (`moteur/banque/`, sinon `docs/`) : relations, attitudes, personnages

La diplomatie de la carte n'est que le **statut diplomatique**. Relations, attitudes, fiches et liens des personnages vivent dans la **banque du monde**, à côté de la carte actuelle : `moteur/banque/` (écrite par le moteur gmworlds), sinon l'ancien dossier `docs/` (repli, mêmes noms de fichiers). `docs_relations.py --map` prend `moteur/banque/` d'abord ; `docs/` n'est jamais supprimé.

**Consultation automatique.** Dès que ce dossier existe et que la demande touche des relations entre États, un événement entre États, un personnage qui parle ou décide, une note qui cite des États ou des personnages, ou une guerre : consulte la banque **avant de répondre, sans attendre qu'on le demande**. Procédure complète, cas limites et règles d'écriture : `references/banque-docs.md` (à lire la première fois dans la conversation).

En bref :

| Niveau | Source | Lecture |
|---|---|---|
| **Statut diplomatique** | la carte actuelle | une valeur par paire ; FMG impose la même des deux côtés (sauf Vassal ↔ Suzerain) |
| **Relation** | `banque/relations.csv` | matrice **asymétrique** : ligne = vue de, colonne = vers |
| **Attitude** | `banque/attitudes.csv` | même lecture ; disposition durable |
| **Liens entre personnes** | `banque/liens-dirigeants.csv` | une ligne par lien ; `jusqu'à` vide = en vigueur |
| **Fiches** | `banque/personnages.md` | la fiche fait foi pour le caractère |

1. Lance `docs_relations.py --map CARTE noms…` (nations ou personnages) : il rend les trois niveaux dans les deux sens et les liens en vigueur.
2. Réponse à une question de relations : pour chaque sens, niveau de relation, attitude, statut. Pas d'échelle ni d'explication non demandée. Ne déduis jamais un niveau d'un autre, ne suppose aucune symétrie.
3. Fichier absent, cellule vide, nom inconnu, contradiction : dis-le, ne comble pas.
4. La banque se lit, elle ne s'écrit pas sans l'accord de Florian : propose les changements et attends.

## 7. Hors du périmètre de ce skill

| Demande | Renvoi |
|---|---|
| Renommer, changer une capitale, modifier un état, une ville, la diplomatie | `azgaars-editer` |
| Marqueurs, zones, voyages, légendes, calques | `azgaars-annotations` |
| Rédiger ou mettre en page des notes, tenir le lore et les événements du monde | `azgaars-note` |
| Régiments, types d'unités | `azgaars-militaire` |
| Taxes, biens, budget ; « pourquoi cette ville est en dette ? », formation des prix | `azgaars-economie` (tu peux donner les chiffres, pas expliquer le modèle) |
| Carte qui ne charge plus dans FMG, réparation demandée | `azgaars-reparer` (tu peux faire le diagnostic) |
| « Comment faire X dans Azgaar ? » | `azgaars-guide` |
| Après une modification : quelles notes ne sont plus à jour, les corriger | `azgaars-maj` (tu peux montrer la comparaison brute) |
| Mettre le plugin à jour pour une nouvelle version de FMG (à la demande de Florian, ou si l'écart est notable) | `azgaars-version` |
| Faire parler un personnage | `jdr-caractere` |
| Voisins, distances, trajets, position d'un État, atlas | `azgaars-geographie` |
| Campagne de JDR, faire avancer le monde par tours | `jdr-worlds` |

Si le skill visé n'est pas installé, réponds ici à tout ce qui est lecture, dis que l'édition n'est pas encore disponible dans le plugin, et indique comment la faire dans FMG.

## 8. Références

- `references/format-1.163.md` : les 57 blocs, leurs catégories, le schéma de chaque entité, les règles d'intégrité. Pour une question sur un champ précis ou pour `block:NOM`, cherche la section dans `references/sommaires/format-1.163.md` et lis seulement ces lignes (Read, `offset`/`limit`).
- `references/banque-docs.md` : banque du monde (`moteur/banque/`, sinon `docs/`) : quand la consulter sans demande, comment, cas limites, règles d'écriture.
- `references/constats.md` : faits vérifiés sur FMG (comportement au chargement, cartes qui enfreignent déjà les règles de FMG, fiabilité des positions).
- `references/lecture-details.md` : texte complet sur `snapshot`, `fmg_diff.py`, `fmg_check.py`, limites du fichier, unités, pièges.

## 9. Forme de la réponse

- En français, chiffres avec espaces entre les milliers (« 6 786 134 habitants »).
- Cite la commande qui a donné chaque chiffre important, pour que Florian puisse la relancer.
- Termine par ce qui n'a pas pu être lu ou vérifié, s'il y en a.
