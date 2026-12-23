# Tenir le catalogue

Le but : retrouver une pièce sans lire toute la bibliothèque, et ne jamais confondre deux pièces.

## Les fichiers de `catalogue/`

| Fichier | Contenu |
|---|---|
| `emplacements.json` | liste **fermée** des emplacements (casque, coiffe, visage, veste, col, pantalon, chaussure, equipement, insigne, arme, tenue). `reserves` : ceux du prochain lot. N'en ajouter aucun sans l'accord de Florian |
| `pieces.json` | une fiche d'identité par pièce, une par ligne |
| `tenues.json` | les recettes complètes |
| `synonymes.json` | ce que la recherche comprend : pays, périodes, genres, raccourcis (« wehrmacht » = Allemagne 1935-1945), mots vides |

## Choisir un ID

`emplacement.famille.precision`, trois parties, minuscules sans accent, mots reliés par des tirets.

- **Emplacement** : où la pièce se porte.
- **Famille** : matière ou type (`acier`, `fourrure`, `manteau`, `brodequin`). Reprendre une famille existante (`--index casque`) avant d'en créer une.
- **Précision** : ce qui la distingue des voisines. Le pays et l'année n'y figurent que si la pièce est un modèle propre à une armée (`allemand-1935`). Une forme partagée par plusieurs armées reste neutre (`col.droit.ferme`).
- Un ID publié **ne change plus** : des planches s'en servent. Si une pièce est mal nommée, corriger le nom courant et les mots-clés.
- Couleur, camouflage, galon ou présence d'un plumet : jamais un nouvel ID, ce sont des réglages.

## Fiche d'identité

```json
{"id": "casque.acier.allemand-1935", "nom": "Casque d'acier allemand, modèle 1935", "description": "Plus court et plus rond, bord évasé roulé, couvre-nuque court", "piece": "coiffe:casque_acier", "reglages": {"modele": "1935"}, "pays": ["allemagne", "chine", "finlande"], "periode": [1935, 1945], "genre": "historique", "mots": ["stahlhelm", "m35", "wehrmacht"]}
```

- `nom` : ce que dirait Florian ; unique. `description` : ce qu'on **voit** et ce qui la distingue de sa voisine, 110 caractères au plus.
- `piece` : nom interne (`coiffe:`, `veste:`, `jambes:`, `equipement:`, `insigne:`, `arme:`, `visage:`), ou `option:veste.col=ouvert` pour une valeur de réglage. `reglages` : réglages qui font la variante.
- `pays` : liste vide si la pièce n'appartient à personne. `periode` : dates d'usage courant, `null` si sans époque. Une date incertaine se vérifie par une recherche.
- `genre` : `historique`, `tous` (sert partout), `science-fiction` ou `gothique`.
- `mots` : surnoms, noms étrangers, usages, unités. Penser à ce que Florian taperait.
- `avec` : pour un col ou une chaussure, noms internes des pièces qui l'acceptent.

## Tenue

Mêmes champs, plus `role` et `soldat` : un soldat de fiche écrit avec des ID. ID : `tenue.<pays ou époque>.<rôle>-<année>`. Composer le soldat, le montrer à Florian, puis l'ajouter.

- Ici : tenues historiques ou génériques. Une tenue liée à un univers de Florian va dans `lore-perso`, à côté de son univers ou dans `concepts/uniformes/`.
- Une tenue réelle demande une vérification des détails et de l'année.

## Contrôle

`planche.py --verifier` refuse : ID mal formé ou en double, emplacement hors liste, deux fiches pour la même forme, deux noms identiques, champ manquant, pays inconnu, pièce dessinée sans fiche. Essayer ensuite deux ou trois recherches, comme Florian les écrirait : si la pièce n'arrive pas dans les premières, compléter `mots`.

## Suite prévue (accord de Florian du 23/12/2026)

1. ID, fiches, recherche : **fait** (1.8.0).
2. Découper les 17 vestes en éléments interchangeables : col, manches, poignets, fermeture, poches, longueur et bas ; puis bas de pantalon et guêtres. Les anciennes planches doivent rester identiques au pixel près.
3. Davantage de tenues prêtes par armée et par époque ; armée d'essai : Allemagne 1939-1945.
4. Nouvelles pièces, par petits lots sur un thème.
