---
name: azgaars-economie
description: "Explique et modifie (dans un nouveau fichier) l'économie d'une carte .map d'Azgaar's Fantasy Map Generator (FMG 1.163) : dette d'une ville ou d'un État, peut-il payer ou financer la guerre, d'où vient un prix, production d'une région ; taxes, corruption, budget, licence de marché, tarifs, embargos, ajustements de revenu ; biens (ajout, prix, transport, unité, production), gisements, nom et couleur d'un marché. Ex. « monte les taxes à 10 % » ou « embargo sur le fer ». Pour lever ou dissoudre un régiment, laisse la main à azgaars-militaire ; liste de chiffres, azgaars-lire ; villes, États, diplomatie, azgaars-editer."
---

# Azgaars — comprendre et modifier l'économie d'une carte FMG

L'économie de FMG est la **photographie d'une journée type** : production, échanges sur les marchés, taxes, dépenses, trésors. Elle n'est recalculée que sur demande, dans FMG. Ce skill l'**explique** à partir de la carte et du wiki de FMG, et en modifie les **entrées** (taxes, budget, biens…). Il ne recalcule **jamais** l'économie : FMG le fait.

Outils : `scripts/` (Python ≥ 3.10, bibliothèque standard), lancés depuis le dossier du skill ; `python` sous Windows ; chemins entre guillemets.

## 0. Cartes de campagne, trésor, banque du monde

- **Nommage** : carte actuelle `<Nom>.map` = seule base de travail ; sauvegardes `<Nom>-<année>[-<n°mois>].map` rangées dans `sauvegarde/`. Les scripts écrivent un nouveau fichier ; avant de le promouvoir en `<Nom>.map`, range l'ancienne carte dans `sauvegarde/` (jamais d'écrasement sans sauvegarde). Détails : `references/convention-cartes.md`.
- **Trésor** : le trésor de FMG est le solde d'une journée type, pas une réserve : ne juge jamais une situation financière sur lui seul (grille de la section 2 bis). Détails : `references/rappel-tresor.md`.
- **Banque du monde** : si la banque (`moteur/banque/`, sinon `docs/`) existe à côté de la carte, consulte-la sans attendre qu'on le demande (`docs_relations.py`, skill `azgaars-lire`) ; ne l'écris qu'avec l'accord de Florian. Détails : `references/rappel-banque.md`. Ici : prêteurs possibles et fiche des dirigeants quand il faut juger si un État peut payer.

## 1. Règles communes (à suivre à chaque édition)

1. **Diagnostic d'abord** : `python3 scripts/fmg_check.py "CARTE"`. Erreur (code 1) : arrête-toi et propose `azgaars-reparer` s'il est installé. Code 3 : ancienne version, lecture seule.
2. **Carte plus récente** que 1.163.0 : `fmg_edit.py` rend le code 4 avec l'avertissement ; **attends la confirmation explicite** de Florian avant `--allow-newer`.
3. **Éditer uniquement par `scripts/fmg_edit.py`**, jamais en modifiant le texte du fichier.
4. **Nouveau fichier**, relu et contrôlé par la commande.
5. **Rapport d'édition** : ce qui a changé, et l'avertissement suivant chaque fois que la commande le donne (toute édition d'une entrée de l'économie ; pas pour un nom, une icône, une couleur ou une unité de bien, ni pour un nom ou une couleur de marché) :

   ```
   ⚠️ Économie à régénérer : les valeurs dérivées (production, trésoreries, échanges, prospérité) ne reflètent pas encore tes modifications.
   Dans FMG : Tools → Regenerate → Economy, laisse « Production » coché, puis ré-enregistre la carte.
   Régénérer l'Économie ne touche pas aux régiments. Régénérer les États ou le Militaire les recrée tous.
   ```
6. **Contrôle final dans FMG** : après régénération de l'économie, Florian vérifie le résultat.

## 2. Expliquer l'économie

D'abord, vérifie qu'elle a été calculée : `fmg_info.py` dit « Économie : calculée » ou « non calculée ». Si elle ne l'est pas, trésors, production et échanges sont **absents, pas nuls** : dis-le et renvoie vers la régénération dans FMG.

```bash
python3 scripts/fmg_extract.py "CARTE" states --state 17
python3 scripts/fmg_extract.py "CARTE" burgs --state 17 --format csv --out villes.csv
python3 scripts/fmg_extract.py "CARTE" markets --state 17
```

Autres familles : `goods` (biens : valeur, transport, distribution), `snapshot` (finances de chaque état : recettes, dépenses, trésor). Champs bruts des finances d'un état (`block:states`) : section 6 de `references/economie-operations.md`.

Pour **expliquer un mécanisme** (« pourquoi en dette », « d'où vient ce prix »), lis seulement la section utile de `references/wiki/Economy.md` (Read avec offset et limit ; lignes dans `references/sommaires/Economy.md`) : « Money and taxes » (l. 85–141 : recettes, dépenses, corruption, dette, dont « Treasuries » 98–103 et « State spending » 120–141) ; « Reading a burg's Economy Overview » (142–164 : produit, trésor d'une ville, capitation) ; « Markets » (50–57) et « Trade and carriage » (72–84 : prix, stocks, transport) ; « Prosperity » (165–179), « Development » (68–71).

Distingue toujours ce que dit la carte (chiffres) de ce que tu en déduis (explication), et cite la section du wiki.

## 2 bis. Juger la situation financière d'un État

Dès qu'il faut dire si un État tient financièrement, peut financer une guerre, une armée ou une politique, **ne juge jamais sur le trésor seul** ; réserves et dettes accumulées viennent du lore.

1. `python3 scripts/fmg_finances.py "CARTE" État…` : solde et son poids dans les recettes, budget voté, part et surcoût de l'armée, corruption, taxes contre la médiane, embargos, villes excédentaires. `--avant CARTE_DE_RÉFÉRENCE` mesure le surcoût de guerre contre l'avant-guerre ; `--tous` classe tous les États.
2. Si la banque (`moteur/banque/`, sinon `docs/`) existe : `docs_relations.py` (skill `azgaars-lire`) pour les prêteurs possibles, et la fiche des dirigeants.
3. Passe la grille en huit questions de `references/sante-financiere.md` (à lire la première fois), du solde à la ferveur : réserves, origine du déficit, marges, emprunt intérieur et extérieur, capacité à convaincre.
4. Conclus par un verdict (saine, tendue, fragile, critique), un horizon en mots et les leviers réalistes, en séparant fait, lore et estimation.

## 3. Appliquer des éditions

```bash
python3 scripts/fmg_edit.py "CARTE" --op '{"op": "set_taxes", "args": [17, 0.1, 0.05]}'
```

Plusieurs éditions : `--ops editions.json`. `--dry-run` vérifie sans écrire ; `--list` donne toutes les opérations.

## 4. Opérations

Détails (tarifs depuis FMG 1.158, production, `clustering`, `depositYield`, distribution, besoins) : lis la section voulue de `references/economie-operations.md` quand la demande les touche.

### Finances d'un état (pas les terres neutres)

| Demande | Opération |
|---|---|
| Taxes | `set_taxes(état, taxe_ventes, capitation)` — taxe sur les ventes de 0 à 1 (0,1 = 10 %), capitation ≥ 0 par habitant |
| Corruption | `set_corruption(état, 0 à 100)` — part détournée de chaque dépense |
| Budget | `set_budget(état, {"court": 20, "administration": 15, "infrastructure": 10, "military": 50})` — en % des taxes ; plus de 100 au total endette le trésor |
| Licence de marché | `set_market_fee(état, montant)` — par jour et par marché centré dans l'état |
| Tarifs, embargos | `set_tariffs(état, [règles])` — taux de 0 à 10 ou `"embargo"` ; remplace toutes les règles ; état ou bien inconnu retiré en silence ; compte l'état de la *ville* qui importe (section 1 des détails) |
| Ajustements | `set_adjustments("state", état, [{"name": "Tribut", "value": -40}])` (aussi `"burg"`) — montants par jour hors taxes, négatifs pour une dette |

### Biens

| Demande | Opération |
|---|---|
| Ajouter un bien | `add_good({name, icon, color, value, carriage, unit, tags, demandCoverage})` — rend son numéro (exemple : section 2 des détails) |
| Renommer, icône, couleur | `rename_good(bien, nom)`, `set_good_icon(bien, "💎")`, `recolor_good(bien, "#a1b2c3")` |
| Valeur, transport | `set_good_price(bien, valeur)`, `set_good_carriage(bien, prix)` |
| Développement minimal | `set_good_development(bien, 0 à 100)` — 0 retire la condition |
| Unité, tags | `set_good_unit(bien, "baril")`, `set_good_tags(bien, ["luxe"])` |
| Règles de production | `set_good_production(bien, {deposits, depositYield, koppenOutput, multipliers, demandCoverage, recipes, clustering})` — une clé à `null` est retirée (section 3 des détails) |
| Poser un gisement | `add_deposit(bien, cellule)` — cellule libre seulement |
| Retirer un gisement | `remove_deposit(cellule)` |

La **distribution** d'un bien (champ `distribution` d'`add_good`) est une expression que FMG **exécute** : seules ses fonctions sont acceptées (section 4 des détails ; wiki `references/wiki/Economy.md`, « Deposits and distributions »). **Depuis FMG 1.163, un bien suit les climats de Köppen, plus les biomes** : `koppen("Cfb", "D")` au lieu de `biome(…)`, `koppenOutput` au lieu de `biomeOutput`. Si Florian parle d'un biome, traduis avec la table de la section 4 des détails et dis-le.

### Marchés

| Demande | Opération |
|---|---|
| Nom | `rename_market(marché, nom)` — vide : reprend le nom de la ville centre |
| Couleur | `recolor_market(marché, "#a1b2c3")` ou une hachure `url(#hatch3)` |

## 5. Ce qui reste dans FMG

- Recalculer production, prix, trésors, échanges : l'algorithme de FMG change à chaque version (Tools → Regenerate → Economy).
- Supprimer un bien : FMG retire aussi ses échanges, sa production et ses stocks.
- Placer des gisements au hasard selon la distribution : éditeur des biens (« régénérer le placement »).
- Redessiner les régions des marchés (géométrie).

## 6. Pièges

- Ajustements et taxes ne changent les trésors **qu'après** régénération de l'économie dans FMG : ne promets pas un trésor précis.
- Textes hors notes (noms, libellés) : `<`, `>`, `"` et entités HTML (`&lt;`…) refusés, car FMG les insère tels quels dans le HTML de ses éditeurs ; propose une autre graphie (l'apostrophe et `&` seul passent).
- Gisement invisible sur le calque, numéro d'un nouveau bien : sections 5 et 2 des détails.

**Après une modification** : les notes qui citent ce qui a changé peuvent devenir fausses. Propose `azgaars-maj` pour les repérer et faire valider les corrections.

## 7. Hors du périmètre

| Demande | Skill |
|---|---|
| Lever, dissoudre, composer un régiment (puis revenir ici pour le budget) | `azgaars-militaire` |
| Simple liste de chiffres, « juste lire » | `azgaars-lire` |
| Villes, États, diplomatie | `azgaars-editer` |
| Carte qui ne charge plus | `azgaars-reparer` |
| Usage de FMG sans carte | `azgaars-guide` |

Skill absent : dis comment le faire dans FMG.

## 8. Références

`references/sante-financiere.md` (grille, § 2 bis) ; `references/economie-operations.md` (détails, § 4) ; `references/format-1.163.md` : section 6 (opérations), schémas des biens, marchés et échanges (bloc 43 : `[ville, marché, bien, type, unités, prix, taxe, tarif, transport]`), lignes dans `references/sommaires/format-1.163.md` ; wiki : `references/wiki/Economy.md` (par section, § 2), `references/wiki/Development.md` (développement des cellules et des cultures).
