---
name: azgaars-annotations
description: "Modifie les annotations d'une sauvegarde .map d'Azgaar's Fantasy Map Generator (FMG 1.163), toujours dans un nouveau fichier : marqueurs (poser sur un lieu connu, renommer, icône, apparence, déplacer, supprimer), zones et voyages (nom, type, couleur, masquer, supprimer), étiquettes posées sur la carte, règles de mesure, légendes, calques affichés. Déclencher pour « ajoute un marqueur sur Birton », « renomme le voyage », « ajoute une légende », « affiche le calque des routes ». Pour le texte d'une note, laisse la main à azgaars-note ; villes, états, diplomatie : azgaars-editer ; « comment faire dans l'éditeur » : azgaars-guide."
---

# Azgaars — modifier les annotations d'une carte FMG

Ce skill modifie les annotations d'une sauvegarde `.map` de FMG **1.163.0** : marqueurs, zones, voyages, étiquettes ajoutées, règles de mesure, légendes, calques. Chaque opération reproduit la fonction de FMG correspondante (table de `references/format-1.163.md`, section 6). Il écrit **toujours un nouveau fichier**.

Les outils sont dans `scripts/` (Python 3.10 ou plus récent, bibliothèque standard seulement). Lance-les depuis le dossier du skill ; `python` au lieu de `python3` sous Windows. Chemins entre guillemets.

## 0. Convention de nommage des cartes de campagne

Carte actuelle `<Nom>.map` = seule base de travail ; sauvegardes `<Nom>-<année>[-<n°mois>].map` rangées dans `sauvegarde/`. Les scripts écrivent un nouveau fichier ; avant de le promouvoir en `<Nom>.map`, range l'ancienne carte dans `sauvegarde/` (jamais d'écrasement sans sauvegarde). Hors campagne (fichier isolé), comportement par défaut. Détails : `references/convention-cartes.md`.

## 1. Règles communes (à suivre à chaque édition)

1. **Diagnostic d'abord** : `python3 scripts/fmg_check.py "CARTE"`. Erreur (code 1) : arrête-toi et propose `azgaars-reparer` s'il est installé. Code 3 : ancienne version, en lecture seule ; pour l'éditer : « ouvre-la dans FMG, ré-enregistre-la, renvoie-la-moi ».
2. **Carte plus récente** que 1.163.0 : `fmg_edit.py` rend le code 4 avec l'avertissement ; montre-le et **attends la confirmation explicite** de Florian avant `--allow-newer`.
3. **Éditer uniquement par `scripts/fmg_edit.py`**, jamais en modifiant le texte du fichier.
4. **Nouveau fichier** : `<nom>_edit-<AAAAMMJJ-HHMM>.map` par défaut, dans `/mnt/user-data/outputs/` en chat. La commande relit le fichier écrit et refait le diagnostic.
5. **Rapport d'édition** : ce qui a changé, les blocs modifiés, les avertissements tels quels.
6. **Contrôle final dans FMG** : demande à Florian d'ouvrir le fichier dans FMG.

## 2. Placer quelque chose : seulement sur un lieu connu

La géométrie des cellules n'est pas dans le fichier : la lib ne sait pas quelle cellule contient un point quelconque. Un marqueur ou une étiquette ne se pose donc que sur une **position déjà connue** de la carte, de la plus sûre à la moins sûre : un marqueur existant, une ville, un point de route ou de voyage.

Écris la destination ainsi : `{"burg": 47}` (sur la ville 47), `{"marker": 3}` (sur le marqueur 3), `{"cell": 7498}`, ou `{"x": 689.47, "y": 801.31}` pour un point exact du catalogue. Le catalogue complet :

```bash
python3 scripts/fmg_extract.py "CARTE" positions --out positions.json
```

Toute autre destination est refusée avec ce message, à transmettre tel quel :

```
Je ne peux pas placer cet élément à cet endroit : la géométrie des cellules n'est pas dans le fichier .map.
Je peux le poser sur une position déjà connue de la carte (ville, marqueur, point de route ou de voyage).
Sinon, fais ce placement dans FMG.
```

« Près de Birton » se traduit par « sur Birton » : dis-le à Florian. Pour un endroit précis sans rien de connu, renvoie vers FMG.

## 3. Appliquer des éditions

```bash
python3 scripts/fmg_edit.py "CARTE" --op '{"op": "add_marker", "args": [{"burg": 47}, "ruines-oubliees", "<p>Un fort abandonné.</p>"], "kwargs": {"name": "Ruines anciennes"}}'
```

Plusieurs éditions : une liste JSON dans un fichier, `--ops editions.json`. `--dry-run` vérifie sans écrire ; `--list` donne toutes les opérations. Codes : 0 écrit ; 1 refusé (rien d'écrit) ; 2 illisible ; 3 ancienne version ; 4 confirmation requise.

## 4. Opérations

### Marqueurs

| Demande | Opération |
|---|---|
| Poser | `add_marker(destination, type, note, name=…, icon=…)` — rend le numéro du marqueur |
| Renommer | `rename_marker(id, nom)` |
| Type | `set_marker_type(id, type)` (libellé libre) |
| Icône | `set_marker_icon(id, "⚔️")` — un émoji, ou un identifiant d'icône déjà vu dans la carte |
| Masquer, épingler, verrouiller | `set_marker_flags(id, hidden=true, pinned=true, locked=true)` |
| Apparence | `set_marker_appearance(id, size=…, px=…, dx=…, dy=…, pin=…, fill=…, stroke=…, iconFill=…, iconStroke=…)` ; `null` rend la valeur par défaut. Plages et noms d'épingles : section 1 (lignes 5–8) de `references/annotations-details.md` |
| Déplacer | `move_marker(id, destination)` |
| Note, tags | `set_item_note("marker", id, html)`, `set_item_tags("marker", id, "a, b")` |
| Supprimer | `remove_marker(id)` |

**Type d'un nouveau marqueur** : prends un type **libre**, en minuscules avec des tirets (`ruines-oubliees`, `camp-de-chasse`) ; la note est obligatoire, c'est la légende du marqueur. Les 39 types de FMG (`ruins`, `volcanoes`, `mines`, `battlefields`…) sont refusés : FMG en génère lui-même le nom et la légende, au hasard. Sans nom, le marqueur prend le type en guise de nom (« Camp de chasse ») ; sans icône, « ❓ ».

### Zones et voyages

`kind` vaut `"zone"` ou `"journey"`.

| Demande | Opération |
|---|---|
| Renommer | `rename_item(kind, id, nom)` |
| Type | `set_item_type(kind, id, "Invasion")` — libellé libre |
| Couleur | `recolor_item(kind, id, "#a1b2c3")` |
| Masquer | `set_item_hidden(kind, id, true/false)` |
| Verrou d'un voyage | `set_journey_locked(id, true/false)` |
| Note, tags | `set_item_note(kind, id, html)`, `set_item_tags(kind, id, tags)` |
| Supprimer | `remove_item(kind, id)` |

Les **cellules** d'une zone, les **segments** et le **tracé** d'un voyage ne se modifient pas ici (géométrie) : renvoie vers FMG. Créer une zone ou un voyage aussi. Donne le chemin dans l'interface : pour un voyage, `references/wiki/Journeys.md` ; pour le reste, `azgaars-guide` s'il est installé, qui cite le wiki de FMG.

### Étiquettes, règles, légendes, calques

| Demande | Opération |
|---|---|
| Étiquette sur la carte | `add_label(destination, texte, group=…)` — groupe d'étiquettes de type « added », « added » par défaut ; renommer : `rename_item("label", id, texte)` ; supprimer : `remove_item("label", id)` |
| Règle de mesure | `add_measurer([[x, y], [x, y], …], "Ruler")` — types : Ruler, Opisometer, RouteOpisometer, Planimeter ; `remove_measurer(position)` |
| Légende | `set_legend("Titre", [[1, "#ff0000", "Rebelles"], [2, "#00ff00", "Loyalistes"]])` — crée la boîte ou remplace ses lignes ; `remove_legend("Titre")` |
| Calques affichés | `set_active_layers(["states", "routes", …])` remplace la liste ; `show_layers(["routes"], true/false)` ajoute ou retire |

Noms des calques : ceux de `block:layers` (`order`) ; liste et calques permanents (jamais enregistrés) : section 2 (lignes 9–12) de `references/annotations-details.md`.

Pour lire l'existant : `fmg_extract.py CARTE markers`, `zones`, `journeys`, `notes`, ou `block:added_labels`, `block:legends`, `block:measurers`, `block:layers`.

## 5. Pièges

- Numéro `i` ≠ rang dans la liste ; marqueur déplacé arrondi au dixième.
- Note simple ici (pas de script ni d'attribut d'événement) ; pour rédiger ou mettre en page une note, passe à `azgaars-note`.
- Ancienne carte remise au format : préfère un marqueur existant à une ville comme destination.
- Noms et libellés hors notes : `<`, `>`, `"` et entités HTML refusés ; propose une autre graphie.

Texte complet et raisons : section 3 (lignes 13–19) de `references/annotations-details.md`.

**Après une modification** : les notes qui citent ce qui a changé peuvent devenir fausses. Propose `azgaars-maj` pour les repérer et faire valider les corrections.

## 6. Hors du périmètre de ce skill

| Demande | Skill |
|---|---|
| Rédiger le texte d'une note, notes riches et lore du monde | `azgaars-note` |
| Villes, états, provinces, cultures, religions, leurs tags ; diplomatie (leurs notes : `azgaars-note`) | `azgaars-editer` |
| Régiments | `azgaars-militaire` |
| Économie | `azgaars-economie` |
| Carte qui ne charge plus | `azgaars-reparer` |
| Lecture seule | `azgaars-lire` |
| Comment faire X dans l'éditeur de FMG (à la souris), usage de FMG sans carte | `azgaars-guide` |

Si le skill visé n'est pas installé, dis comment le faire dans FMG.

## 7. Références

- `references/format-1.163.md` : section 6, opérations et fonctions FMG ; schémas des marqueurs, zones, voyages, légendes.
- `references/constats.md` : fiabilité des positions empruntées.
- `references/annotations-details.md` : apparence des marqueurs, calques, pièges en détail.
- `references/wiki/Markers.md` et `references/wiki/Journeys.md` (wiki de FMG, en anglais) : à lire pour expliquer à Florian ce que font les marqueurs et les voyages dans FMG, ou ce qu'il peut y faire lui-même (placer un marqueur d'un type de FMG, tracer un voyage).
