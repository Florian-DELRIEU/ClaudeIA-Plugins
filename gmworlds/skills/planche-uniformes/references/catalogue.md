# Tenir le catalogue

Le but : retrouver une pièce sans lire toute la bibliothèque, et ne jamais confondre deux pièces.

## Les fichiers de `catalogue/`

| Fichier | Contenu |
|---|---|
| `emplacements.json` | liste **fermée** des emplacements (casque, coiffe, visage, veste, col, manche, poignet, fermeture, poche, bas, pantalon, chaussure, equipement, insigne, arme, tenue). N'en ajouter aucun sans l'accord de Florian |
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
- `avec` : pour un élément (col, manche, poche, chaussure…), noms internes des pièces qui l'acceptent. `--verifier` contrôle ces noms.

## Tenue

Mêmes champs, plus `role` et `soldat` : un soldat de fiche écrit avec des ID. ID : `tenue.<pays ou époque>.<rôle>-<année>`. Composer le soldat, le montrer à Florian, puis l'ajouter.

- Ici : tenues historiques ou génériques. Une tenue liée à un univers de Florian va dans `lore-perso`, à côté de son univers ou dans `concepts/uniformes/`.
- Une tenue réelle demande une vérification des détails et de l'année.

## Contrôle

`planche.py --verifier` refuse : ID mal formé ou en double, emplacement hors liste, deux fiches pour la même forme, deux noms identiques, champ manquant, pays inconnu, pièce dessinée sans fiche. Essayer ensuite deux ou trois recherches, comme Florian les écrirait : si la pièce n'arrive pas dans les premières, compléter `mots`.

## Suite prévue (accord de Florian du 23/12/2026)

1. ID, fiches, recherche : **fait** (1.8.0).
2. Vestes découpées en éléments interchangeables, bas de pantalon : **fait** (1.9.0). Les anciennes planches sont restées identiques.
3. Davantage de tenues prêtes par armée et par époque. Armée d'essai, Allemagne 1939-1945 : **fait** (1.10.0). Les autres armées suivent le même modèle, une à la fois, après l'accord de Florian :
   - une vingtaine de tenues : fantassin par année, hiver, désert ou jungle, appui, tireur, génie, transmissions, santé, officier, général, chars, montagne, aviation, marine, milice ;
   - vérifier coupes, couleurs et dates sur au moins deux sources avant d'écrire ;
   - composer avec les pièces existantes ; noter ici les formes manquantes au lieu de les dessiner au passage.
4. Nouvelles pièces, par petits lots sur un thème. Manques relevés avec l'armée allemande, et pièce utilisée en attendant :

   | Forme manquante | Remplacée par | Tenues concernées |
   |---|---|---|
   | Veste croisée asymétrique des chars, à grands revers | blouson à boutonnage caché | `tankiste-1940`, `tankiste-1943`, `canon-assaut-1943` |
   | Bonnet rond de marin à rubans | calot | `marin-1940` |
   | Casque de vol en cuir, gilet de sauvetage | calot, harnais seul | `pilote-1940`, `equipage-bombardier-1940` |
   | Capuche rabattue, anorak | col de fourrure, vareuse | `fantassin-hiver-1943`, `montagne-1942` |
   | Lance-roquettes jetable, pistolet-mitrailleur et mitrailleuse d'époque | fusil, armes génériques | `volkssturm-1945` et armes automatiques |
