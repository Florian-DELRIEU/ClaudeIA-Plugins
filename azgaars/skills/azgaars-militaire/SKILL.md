---
name: azgaars-militaire
description: "Modifie les forces armées d'une carte .map d'Azgaar's Fantasy Map Generator (FMG 1.163), toujours dans un nouveau fichier : lever un régiment ou une flotte sur un lieu connu, effectifs en hommes par type d'unité, renommer, icône, déplacer, base, scinder, rattacher, dissoudre, note ; alerte de guerre ; types d'unités (levées, infanterie, archers…). Ex. « ajoute 500 archers à Bingia », « refais l'armée de Rothamia », « types d'unités médiévaux ». Pour payer l'armée (budget, taxes), laisse la main à azgaars-economie ; batailles, azgaars-bataille ; simple lecture des armées, azgaars-lire. Pas pour une campagne de jeu de rôle (jdr-worlds)."
---

# Azgaars — modifier les forces armées d'une carte FMG

Ce skill modifie les régiments et les types d'unités d'une sauvegarde `.map` de FMG **1.163.0**. Chaque opération reproduit la fonction de FMG correspondante (table de `references/format-1.163.md`, section 6). Il écrit **toujours un nouveau fichier**.

Outils : `scripts/` (Python ≥ 3.10, bibliothèque standard), lancés depuis le dossier du skill ; `python` sous Windows ; chemins entre guillemets.

## 0. Cartes de campagne

Carte actuelle `<Nom>.map` = seule base de travail ; sauvegardes `<Nom>-<année>[-<n°mois>].map` rangées dans `sauvegarde/`. Les scripts écrivent un nouveau fichier ; avant de le promouvoir en `<Nom>.map`, range l'ancienne carte dans `sauvegarde/` (jamais d'écrasement sans sauvegarde). Détails : `references/convention-cartes.md`.

## 1. Règles communes (à suivre à chaque édition)

1. **Diagnostic d'abord** : `python3 scripts/fmg_check.py "CARTE"`. Erreur (code 1) : arrête-toi et propose `azgaars-reparer` s'il est installé. Code 3 : ancienne version, en lecture seule ; pour l'éditer : « ouvre-la dans FMG, ré-enregistre-la, renvoie-la-moi ».
2. **Carte plus récente** que 1.163.0 : `fmg_edit.py` rend le code 4 avec l'avertissement ; montre-le et **attends la confirmation explicite** de Florian avant `--allow-newer`.
3. **Éditer uniquement par `scripts/fmg_edit.py`**, jamais en modifiant le texte du fichier.
4. **Nouveau fichier** : `<nom>_edit-<AAAAMMJJ-HHMM>.map` par défaut, dans `/mnt/user-data/outputs/` en chat. La commande relit le fichier écrit et refait le diagnostic.
5. **Rapport d'édition** : régiments touchés, effectifs avant et après **en hommes**, blocs modifiés, avertissements tels quels.
6. **Contrôle final dans FMG** : demande à Florian d'ouvrir le fichier dans FMG.

## 2. Ce qu'il faut savoir avant de toucher une armée

- **Toujours parler en hommes.** La carte range les effectifs en points de population (1 point = `units.population.scale` hommes : 1 000 sur une carte neuve, parfois 10 000 sur une ancienne). Les opérations prennent et rendent des **hommes** ; la conversion est faite pour toi. Ne convertis jamais toi-même.
- **Régénérer les États ou le Militaire dans FMG recrée tous les régiments** : tes régiments faits à la main disparaissent alors. **Régénérer l'Économie ne les touche pas.** Préviens Florian chaque fois que tu crées ou modifies des régiments.
- **Les effectifs d'un régiment dans FMG bougent (pertes, renforts, batailles) ; sa note, elle, décrit les effectifs théoriques de la formation** (`azgaars-note`, « Notes de formation ») : ne la mets pas à jour quand tu modifies les effectifs ou les positions pour une campagne ou un événement. Le nom FMG d'une formation décrite par `azgaars-note` est son nom d'échelon réel (« 1re Brigade « X » ») : ne le remets pas en « Regiment ».
- **Payer l'armée** : le trésor de FMG est le solde d'une journée type, pas une réserve : ne juge jamais une situation financière sur lui seul (grille `references/sante-financiere.md` du skill `azgaars-economie`). Avant de lever des troupes ou de dire si un État peut entretenir son armée ou une guerre, renvoie ce jugement à `azgaars-economie`. Détails : `references/rappel-tresor.md`.
- Un régiment appartient à un état ; il se désigne par le numéro de l'état et son propre numéro `i` (unique dans l'état). Lis-les d'abord :

```bash
python3 scripts/fmg_extract.py "CARTE" regiments --state 1
python3 scripts/fmg_extract.py "CARTE" units
```

## 3. Appliquer des éditions

```bash
python3 scripts/fmg_edit.py "CARTE" --op '{"op": "add_regiment", "args": [17, {"burg": 47}, {"archers": 500, "infantry": 1200}], "kwargs": {"name": "Garde de Yeomyard"}}'
```

Plusieurs éditions : une liste JSON dans un fichier, `--ops editions.json`. `--dry-run` vérifie sans écrire ; `--list` donne toutes les opérations. Codes : 0 écrit ; 1 refusé (rien d'écrit) ; 2 illisible ; 3 ancienne version ; 4 confirmation requise.

## 4. Opérations

### Régiments

| Demande | Opération |
|---|---|
| Lever un régiment (ou une flotte) | `add_regiment(état, destination, {type: hommes}, name=…, note=…, icon=…)` — rend son numéro |
| Fixer les effectifs | `set_regiment_units(état, régiment, {"infantry": 800, "archers": 200})` — en hommes ; un type absent de la liste n'est plus dans le régiment ; un effectif laissé tel qu'affiché garde sa valeur exacte |
| Renommer | `rename_regiment(état, régiment, nom)` |
| Icône | `set_regiment_icon(état, régiment, "⚔️")` |
| Flotte ou troupe à terre | `set_naval(état, régiment, true/false)` |
| Déplacer | `move_regiment(état, régiment, destination)` — la cellule et la base ne changent pas, comme dans FMG |
| Base | `set_regiment_base(état, régiment, destination)` |
| Orientation | `rotate_regiment(état, régiment, -180 à 180)` |
| Scinder en deux | `split_regiment(état, régiment)` — rend le numéro du nouveau régiment |
| Rattacher à un autre | `attach_regiment(état, régiment, état_cible, régiment_cible)` — les troupes et la note rejoignent la cible |
| Dissoudre | `remove_regiment(état, régiment)` |
| Note, tags | `set_regiment_note(état, régiment, html)`, `set_regiment_tags(état, régiment, "garde, élite")` |
| Alerte de guerre | `set_alert(état, valeur)` — multiplie **tous** les régiments de l'état par le rapport à l'ancienne alerte |

La **destination** s'écrit `{"burg": 47}`, `{"marker": 3}`, `{"cell": 7498}` ou `{"x": …, "y": …}` d'un point connu de la carte (voir `fmg_extract.py CARTE positions`). Un point quelconque est refusé : la géométrie des cellules n'est pas dans le fichier.

« Répartir l'artillerie de X » : lis la section 4 de `references/militaire-details.md` (méthode de `azgaars-note` ; réserve levée seulement après validation de Florian, `--dry-run` d'abord).

« Refaire l'armée de X » : liste ses régiments, puis enchaîne `set_regiment_units`, `remove_regiment` et `add_regiment` dans un seul fichier d'éditions ; montre d'abord le résultat en `--dry-run`.

### Types d'unités

Avant de créer ou modifier un type, ou pour expliquer la puissance, lis les sections 1 à 3 de `references/militaire-details.md` (champs, formule de la puissance et repères, quand les réglages s'appliquent).

| Demande | Opération |
|---|---|
| Ajouter ou remplacer un type | `set_unit_type({"name": …, "icon": …, "rural": …, "urban": …, "crew": …, "attack": …, "defense": …, "speed": …, "range": …, "morale": …, "type": …, "separate": 0})` — remplace le type du même nom ; un type à l'ancienne avec `power` seul est converti comme FMG |
| Renommer un type | `rename_unit_type("infantry", "ligne")` — comme FMG 1.159 : les régiments suivent le nouveau nom et gardent leurs troupes |
| Retirer un type | `remove_unit_type("elephants")` — refusé s'il reste des troupes de ce type, ou pour le dernier type |

- Champ inconnu ou invalide refusé (FMG remplacerait en silence tous les types) ; puissance calculée depuis attack, defense, speed, range et morale (`units`, champ `power`) ; ces opérations ne relèvent pas les troupes : nouveaux réglages valables pour les régiments créés ensuite ou après *Update* / *Regenerate* dans FMG.

**Remplacer un jeu de types** (« types d'unités médiévaux ») : dans un seul fichier d'éditions, (1) ajoute les nouveaux types avec `set_unit_type` ; (2) reporte les troupes de chaque régiment vers les nouveaux types avec `set_regiment_units` ; (3) retire les anciens types avec `remove_unit_type`, qui n'est accepté qu'une fois leurs troupes à 0. Montre d'abord le résultat en `--dry-run`.

## 5. Ce qui diffère de FMG, et ce qui reste dans FMG

- Régiment posé sur le lieu connu choisi, sans note d'historique inventée : section 5 de `references/militaire-details.md`.
- **Restent dans FMG** : placer un régiment à un point quelconque, livrer une bataille, régénérer l'armée.
- Dissoudre (`remove_regiment`) ou rattacher (`attach_regiment`) un régiment met à jour, comme FMG 1.159, ses liens avec les batailles de l'histoire : un régiment dissous en est retiré, un régiment rattaché les transmet à sa cible.

## 6. Pièges

- Lever un régiment en mer (destination sur une cellule marine) en fait une flotte.
- L'alerte multiplie tous les régiments de l'état : pour changer un seul régiment, utilise `set_regiment_units`.
- Une icône personnalisée (`custom-…`) est une image de la carte : ne l'affiche jamais en entier.
- Textes hors notes (noms, libellés) : `<`, `>`, `"` et entités HTML (`&lt;`…) refusés, car FMG les insère tels quels dans le HTML de ses éditeurs ; propose une autre graphie (l'apostrophe et `&` seul passent).

**Après une modification** : les notes qui citent ce qui a changé peuvent devenir fausses. Propose `azgaars-maj` pour les repérer et faire valider les corrections.

## 7. Hors du périmètre

| Demande | Skill |
|---|---|
| Payer l'armée ou la guerre, budget militaire, taxes (demande mixte : tu fais l'édition, puis tu lui passes le jugement budgétaire) | `azgaars-economie` |
| Bataille : préparer, jouer, appliquer, lire, rejouer | `azgaars-bataille` |
| Simple lecture des armées, « combien d'hommes peut-il entretenir » | `azgaars-lire` |
| États, villes, diplomatie / marqueurs | `azgaars-editer` / `azgaars-annotations` |
| Carte qui ne charge plus / chemin dans l'interface de FMG | `azgaars-reparer` / `azgaars-guide` |
| Campagne de jeu de rôle, monde par tours | `jdr-worlds` |

Skill absent : dis comment le faire dans FMG.

## 8. Références

`references/militaire-details.md` (types d'unités, artillerie, écarts avec FMG) ; `references/format-1.163.md` : section 6 (opérations et fonctions FMG, l. 377–449), schéma des régiments (l. 253–262) et des types d'unités (sommaire : `references/sommaires/format-1.163.md`) ; wiki anglais, par section : `references/wiki/Military-Forces.md` pour expliquer comment FMG lève ses armées (part rurale et urbaine, équipement par les biens, alerte) et l'éditeur des régiments (`references/sommaires/Military-Forces.md`), `references/wiki/Battle-Simulator.md` si Florian veut faire combattre des régiments (`references/sommaires/Battle-Simulator.md`).
