---
name: azgaars-editer
description: "Modifie les entités politiques d'une sauvegarde .map d'Azgaar's Fantasy Map Generator (FMG 1.163), dans un nouveau fichier : renommer ville, état, province, culture, religion ; couleur, forme, type, capitale, population, bâtiments, groupe, blason, tags, notes ; diplomatie, histoire (Chronique) ; supprimer. Ex. « renomme Norkego », « fais de Yeomyard la capitale », « mets ces états en guerre », « supprime cette ville ». Laisse : notes riches, lore du monde → azgaars-note ; marqueurs, zones, voyages, étiquettes, légendes, calques → azgaars-annotations ; régiments → azgaars-militaire ; taxes, budget, ajustements, biens → azgaars-economie ; carte qui ne charge plus → azgaars-reparer ; lecture → azgaars-lire ; FMG sans carte → azgaars-guide."
---

# Azgaars — modifier les entités politiques d'une carte FMG

Ce skill modifie les villes, états, provinces, cultures et religions d'une sauvegarde `.map` de FMG **1.163.0**. Chaque opération reproduit la fonction de FMG correspondante, avec ses validations et ses effets. Il écrit **toujours un nouveau fichier**. Si le skill voisin qui conviendrait n'est pas installé, dis comment faire dans FMG.

Les outils sont dans `scripts/` (Python 3.10 ou plus récent, bibliothèque standard seulement). Lance-les depuis le dossier du skill ; `python` au lieu de `python3` sous Windows. Chemins entre guillemets : les noms de cartes contiennent des espaces.

## 0. Convention de nommage des cartes de campagne

Carte actuelle `<Nom>.map` = seule base de travail ; sauvegardes `<Nom>-<année>[-<n°mois>].map` rangées dans `sauvegarde/`. Les scripts écrivent un nouveau fichier ; une fois le résultat relu et contrôlé, **propose** de le promouvoir en `<Nom>.map` après avoir rangé l'ancienne carte dans `sauvegarde/` (jamais d'écrasement ni de suppression sans cette sauvegarde). Hors campagne, comportement par défaut ci-dessous. Détails (mois optionnel, cas de doute) : `references/convention-cartes.md`.

## 1. Règles communes (à suivre à chaque édition)

1. **Diagnostic d'abord** : `python3 scripts/fmg_check.py "CARTE"`. En cas d'erreur (code 1), arrête-toi et propose `azgaars-reparer` s'il est installé ; code 3 : carte d'une ancienne version, en lecture seule ; pour l'éditer : « ouvre-la dans FMG, ré-enregistre-la, renvoie-la-moi ».
2. **Carte plus récente** que 1.163.0 : `fmg_edit.py` rend le code 4 avec l'avertissement. Montre-le tel quel à Florian et **attends sa confirmation explicite** avant de relancer avec `--allow-newer`.
3. **Éditer uniquement par `scripts/fmg_edit.py`** (ou l'API `fmg` qu'il appelle), jamais en modifiant le texte du fichier.
4. **Nouveau fichier** : par défaut `<nom>_edit-<AAAAMMJJ-HHMM>.map`, dans `/mnt/user-data/outputs/` en chat, à côté de la source ailleurs. La commande relit le fichier écrit et refait le diagnostic.
5. **Rapport d'édition** à Florian : ce qui a changé, les blocs modifiés, et **tous les avertissements tels quels**, dont « Économie à régénérer ». Le fichier ne garde aucune trace : ton rapport est la seule mémoire.
6. **Banque du monde** : si la banque (`moteur/banque/`, sinon `docs/`) existe à côté de la carte, consulte-la sans attendre qu'on le demande (`docs_relations.py`, skill `azgaars-lire`) ; ne l'écris qu'avec l'accord de Florian. Détails : `references/rappel-banque.md`. Ici : avant toute édition de diplomatie ou de la Chronique entre États, lance-le sur les États en jeu ; après l'édition, propose les cellules et les liens à faire évoluer (tableau à valider). Procédure et cas limites : `references/banque-docs.md` du skill `azgaars-lire`.
7. **Contrôle final dans FMG** : demande à Florian d'ouvrir le fichier dans FMG (banc du dépôt de développement : section C de `references/operations.md`).

## 2. Trouver les numéros

Toutes les opérations prennent des numéros (`i`). Trouve-les avec `azgaars-lire` ou directement :

```bash
python3 scripts/fmg_extract.py "CARTE" burgs --state 17 --format csv --out villes.csv
python3 scripts/fmg_extract.py "CARTE" states
```

Familles utiles : `states`, `burgs`, `provinces`, `cultures`, `religions`. Si un nom désigne plusieurs entités, demande laquelle.

## 3. Appliquer des éditions

Une édition est un objet JSON `{"op": …, "args": [...], "kwargs": {...}}`. Plusieurs éditions vont dans une liste (fichier), appliquées dans l'ordre ; **la première refusée arrête tout et rien n'est écrit**.

```bash
python3 scripts/fmg_edit.py "CARTE" --op '{"op": "rename", "args": ["burg", 47, "Port-Haut"]}'
python3 scripts/fmg_edit.py "CARTE" --ops editions.json
```

- `--dry-run` : tout vérifier sans rien écrire (utile pour montrer à Florian ce qui changerait).
- `--out "fichier.map"` : nom du fichier écrit (il ne doit pas exister).
- `--list` : toutes les opérations et leurs paramètres.
- Codes : 0 écrit ; 1 refusé (rien d'écrit) ; 2 illisible ; 3 ancienne version ; 4 confirmation requise.

## 4. Opérations

`kind` vaut `"burg"`, `"state"`, `"province"`, `"culture"` ou `"religion"`. Table courte. **Avant une capitale, une diplomatie, un événement d'histoire, une forme, un blason, une note ou des ajustements, lis la ligne détaillée** dans la section A de `references/operations.md` (effets, valeurs permises, exemple JSON).

| Demande | Opération (contrainte clé) |
|---|---|
| Renommer | `rename(kind, id, nom)` — étiquette, nom complet ou code abrégé suivent |
| Couleur | `recolor(kind, id, "#a1b2c3")` — HEX seulement ; pas pour une ville |
| Nom complet | `set_full_name(kind, id, "…")` — état ou province |
| Forme | `set_form("state", id, "Kingdom")` (nom libre : 4ᵉ argument = gouvernement) ; `set_form("province", id, "Duchy")` |
| Type | `set_type(kind, id, type)` — ville, état, culture : Generic, Hunting, Highland, River, Lake, Naval, Nomadic ; religion : Folk, Organized, Cult, Heresy |
| Expansionnisme | `set_expansionism(kind, id, 0 à 99)` — état, culture, religion |
| Culture d'un état | `set_state_culture(id, culture)` |
| Capitale | `set_capital(ville)` — de **son** état ; groupes recalculés ; acte inscrit dans l'histoire |
| Population d'une ville | `set_burg_population(id, habitants)` — en **habitants** |
| Bâtiments | `set_burg_building(id, "citadel" \| "plaza" \| "shanty" \| "temple" \| "walls", true/false)` |
| Ville : culture, groupe, port, lien | `set_burg_culture(id, c)`, `set_burg_group(id, "city")`, `set_burg_port(id, false)` (retrait seulement), `set_burg_link(id, url)` (`""` le retire) |
| Blason | `set_emblem(kind, id, {...})` — objet `coa` ; ville, état, province |
| Tags (mots-clés) | `set_tags(kind, id, "port, capitale")` — pas une étiquette posée sur la carte (`azgaars-annotations`) |
| Note | `set_note(kind, id, "<p>…</p>")` — HTML simple, pas de script, `""` la retire ; mise en page riche ou lore : `azgaars-note` |
| Verrou | `set_locked(kind, id, true/false)` |
| Ajustements de revenu | `set_adjustments("burg" ou "state", id, [...])` — à laisser à `azgaars-economie` s'il est installé ; **l'économie devient à régénérer** |
| Diplomatie | `set_relation(état, autre, relation)` — relation inverse posée ; **l'histoire suit** (guerre, alliance, vassalité) |
| Histoire | `add_event({...})` → numéro (sans `end` : en cours ; une guerre ajoutée ainsi ne change pas la diplomatie) ; `update_event(n, {...})` ; `set_event_note(n, html)` ; `remove_event(n)` (refusé tant que la diplomatie soutient l'événement) ; lire : `fmg_extract.py CARTE events` |
| Capitale de province | `set_province_capital(province, ville)` — ville dans la province |
| Culture | `set_culture_ancestry(id, texte)`, `set_culture_base(id, base)`, `set_culture_development(id, 1 à 100)` |
| Religion | `set_religion_deity(id, nom)` (`""` la retire), `set_religion_form(id, "Monotheism")`, `set_religion_expansion(id, "global" \| "state" \| "culture")` |
| Supprimer | `remove(kind, id)` — ville, province, culture, religion |

## 5. Refus et limites

La lib refuse comme FMG, avec un message en français (liste : section B de `references/operations.md`), et refuse en plus la suppression d'une ville verrouillée ainsi que `<`, `>`, `"` ou une entité HTML hors d'une note : propose alors une autre graphie à Florian.

Créer ou déplacer une ville, en faire un port, créer un état, une province, une culture ou une religion, supprimer un état, changer les frontières : **impossible ici** (géométrie des cellules absente du fichier). Dis-le à Florian, donne-lui le chemin dans FMG (table de la section B de `references/operations.md` ; détail : `azgaars-guide` s'il est installé), puis demande-lui de renvoyer la carte.

## 6. Pièges

- La **capitale** suit la règle de FMG : la ville doit déjà être dans l'état. Pour une capitale ailleurs, il faut d'abord déplacer la ville, dans FMG.
- Population : toujours en **habitants**, jamais en points.
- Renommer un état peut reconstruire son nom complet à partir de la forme : préviens Florian (section C de `references/operations.md`).
- Une suppression est définitive dans le nouveau fichier : liste à Florian ce qui part (ville, échanges, rattachement à la province) avant de l'appliquer, ou fais d'abord un `--dry-run`.
- Les valeurs dérivées (statistiques, économie) ne sont jamais recalculées : seuls les avertissements du rapport de `fmg_edit.py` le signalent.
- **Statut diplomatique seulement** : `set_relation` ne change que le statut de la carte. Il ne touche ni `relations.csv` ni `attitudes.csv` ni `liens-dirigeants.csv` de la banque (`moteur/banque/`, sinon `docs/`) (voir `azgaars-lire`, section 5 bis). Après une guerre, une alliance ou une tutelle, propose les changements de la banque (règle 6) ; ne les écris pas sans son accord.
- Ancienne chronique (`set_chronicle_entry` refusé) et année des événements : section C de `references/operations.md`.

**Après une modification** : les notes qui citent ce qui a changé peuvent devenir fausses. Propose `azgaars-maj` pour les repérer et faire valider les corrections.

## 7. Hors du périmètre

| Demande | Skill |
|---|---|
| Rédiger ou mettre en page une note, lore du monde | `azgaars-note` |
| Marqueur, zone, voyage, étiquette posée, légende, calque | `azgaars-annotations` |
| Régiments | `azgaars-militaire` |
| Taxes, capitation, corruption, budget, licence de marché, biens | `azgaars-economie` |
| Carte qui ne charge plus | `azgaars-reparer` |
| Lire, montrer, comparer sans rien toucher | `azgaars-lire` |
| Comment faire dans FMG, sans carte | `azgaars-guide` |

## 8. Références

- `references/operations.md` : A opérations en détail et exemple ; B refus et opérations à faire dans FMG ; C pièges rares.
- `references/format-1.163.md`, lu par section (sommaire `references/sommaires/format-1.163.md`) : section 6 (lignes 377–449), fonction FMG de chaque opération ; « Histoire » (lignes 263–281), champs des événements. `references/constats.md` : faits vérifiés sur FMG.
