---
name: jdr-obscure-maps
description: "Crée des cartes tactiques de bataille de JDR dans le style Obscure Battles (Jeffery Berry) : relief ombré, bois, champs, villages, cours d'eau, cartouche à échelles, palettes gris, hiver, olive, vert, ocre. Part d'une carte Azgaar (FMG, même un .map) : rivière, ville et distances réelles ; export orbat-mapper. Déclencher pour /jdr-obscure-maps (ex /obscure-maps), une carte de bataille, une carte tactique, une carte du champ de bataille, « une carte comme Obscure Battles », « à la Leuthen / Castiglione », une carte plus détaillée qu'un export FMG. Lire ou éditer un .map → plugin azgaars ; écrire un ORBAT → orbat-json."
---

# Obscure Maps — cartes tactiques de bataille

Produire une carte de champ de bataille originale (10 × 13 km par défaut) dans les conventions des cartes Obscure Battles, à partir d'un monde FMG. Tout est dessiné par programme : seuls le tracé de la rivière, la ville principale et les distances viennent de la carte FMG ; relief, bois, villages et champs sont procéduraux.

**Droits.** Les cartes Obscure Battles sont protégées (Jeffery P. Berry Trust). Reprendre leurs **conventions** visuelles, jamais leur contenu : ne pas reproduire, décalquer ou recadrer une de ces cartes, même si Florian en fournit une. Toute carte livrée doit être originale.

## Fichiers du skill

| Fichier | Rôle |
|---|---|
| `scripts/carte_tactique.py CONFIG.json MPP PREFIXE [THEME]` | Rendu : terrain, calque de noms, carte complète, méta |
| `scripts/poster.py PREFIXE SORTIE.jpg CONFIG.json` | Ajoute le cartouche (titre, échelles, légende du terrain) |
| `scripts/vers_orbat.py PREFIXE SORTIE.json "Nom" [LARGEUR_PX]` | Scénario orbat-mapper.app, la carte en deux calques image |
| `scripts/calage_fmg.py MARKERS.geojson` | Calage lon/lat → pixels FMG (valeur `calage_lonlat`) |
| `references/config.md` | Format de la config, façon de la remplir depuis FMG (calage, échelle, villes hors carte), fichiers produits. À lire avant d'écrire une config |
| `references/guide-style.md` | Conventions relevées sur 24 cartes de référence, les 5 palettes et le choix du thème (§ 3). À lire avant toute retouche du style |
| `examples/velca.json` | Config complète (Velca, Hirvinikmo, Aganland 1848) |
| `assets/fonts/` | Polices libres OFL (Zilla Slab, IM Fell English) utilisées par les scripts |

Dépendances : Python 3.10+, numpy, scipy, Pillow. Les installer s'il en manque (`pip install --break-system-packages numpy scipy pillow`).

## Procédure

1. **Données FMG.** Exports GeoJSON des rivières et des marqueurs (FMG : Export > GeoJSON). Villes : `fmg_extract.py CARTE burgs --format csv` du plugin azgaars (positions x, y en pixels FMG). S'il manque un export, demander à Florian de le faire et dire lequel.
2. **Choisir le secteur.** Si Florian ne le donne pas, proposer une ville sur la rivière du conflit, entre les deux camps ; l'annoncer et demander confirmation (AskUserQuestion) avant le rendu final. Taille par défaut 10 × 13 km, l'échelle de Leuthen, où bataillons et villages restent lisibles.
3. **Écrire la config** d'après `references/config.md`, en partant de `examples/velca.json`. Noms de villages, collines et bois dans la langue de la culture FMG du lieu ; si Florian n'en fournit pas, les inventer dans cette langue et les signaler comme provisoires.
4. **Aperçu** à 8 m/px (`MPP=8`, ≈ 15 s), le regarder, corriger la config : graine, noms, crête, thème.
5. **Rendu final** à 2 m/px (≈ 30 s, 5000 × 6500 px pour 10 × 13 km), puis `poster.py`.
6. **Vérifier** à pleine résolution : la ville principale, un village, une lisière, le fleuve. Défauts connus : forêt sur des maisons, étiquettes qui se chevauchent ou sortent du cadre, étang dans un bois, clairière ronde. Corriger puis refaire le rendu.
7. **Livrer** l'affiche avec SendUserFile. Si Florian joue dans orbat-mapper, ajouter `vers_orbat.py` : fichier sous 3,5 Mo, sinon `LARGEUR_PX` à 2000. Écrire aussi les fichiers dans le dossier de campagne s'il est connecté.

**Thème** : `ocre` (été, plaine cultivée ; défaut pour une campagne cultivée), `olive` (bocage, grands bois sombres), `vert` (printemps, prairies, Moyen Âge), `gris` (sobre, sans champs, troupes lisibles), `hiver` (neige). Batailles de référence : `references/guide-style.md`, § 3.

## Rendu attendu en réponse

Une ou deux phrases sur la carte livrée, puis ce qui est réel (rivière, ville, distances) et ce qui est généré (relief, bois, villages, noms provisoires). Terminer par la question utile suivante : valider le secteur, les noms ou le thème. Les troupes ne sont pas dessinées par ce skill : elles se placent dans orbat-mapper par-dessus la carte (`orbat-tools:orbat-json` pour écrire l'ORBAT).
