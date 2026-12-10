# Le « trésor » de FMG et la situation financière d'un État

Source unique (commun/). Rassemble les rappels répétés dans `azgaars-economie` (§ 2 bis), `azgaars-lire` (§ 4), `azgaars-militaire` (§ 2) et `azgaars-bataille` (§ 1).

- Le « trésor » d'un État dans FMG est le **solde d'une journée type**, pas une réserve. Les réserves et les dettes accumulées viennent du lore, pas de la carte.
- Montants, recettes, prix : dans l'unité monétaire de FMG, sans conversion.
- Dès qu'il faut dire si un État tient financièrement, peut financer une guerre, une armée ou une politique, **ne juge jamais sur le trésor seul**.
- Outil : `python3 scripts/fmg_finances.py "CARTE" État…` (skill `azgaars-economie`) ; grille en huit questions et verdict : `references/sante-financiere.md` du skill `azgaars-economie` (solde et ampleur, réserves et dettes connues, origine du déficit, marges internes, emprunt intérieur, emprunt extérieur, capacité à convaincre, ferveur).
- Les skills qui n'ont pas la grille (lire, militaire, bataille) renvoient vers `azgaars-economie` au lieu de juger eux-mêmes.
- Économie non calculée (`fmg_info.py` : « non calculée ») : trésor et production valent `null`, échanges et stocks sortent vides ; ce sont des valeurs absentes, pas nulles.
- Après une modification d'ajustements ou de taxes, les trésors ne changent qu'après **régénération de l'économie dans FMG** (Tools → Regenerate → Economy) : ne promets pas un trésor précis.
