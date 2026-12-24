# Packs d'univers et listes de mots

À lire pour comprendre le contenu d'un pack, choisir ou empiler des listes de mots, ajouter des mots, formater la sortie de `/univers` ou créer un pack. Les plafonds de mots par événement et le choix du pack actif sont dans le `SKILL.md`.

## Contenu d'un pack

```
jdr-univers/<id>/
├── pack.json   données machine : domaines (poids, ancrages compatibles, listes liées),
│               pile de listes de mots, plafonds, probabilité des seeds, réglages conseillés
├── pack.md     données pour Claude : Ton · Jauges · Ancrage · Clichés à éviter · Réglages
└── seeds.md    amorces par domaine, format lu par le script
```

Contrat complet et formats → le modèle commenté `_gabarit/` (`pack.json`, `pack.md`, `seeds.md`) et deux packs complets : `rogue-trader/` et `survie-apocalyptique/`.

## Bibliothèque de listes de mots

```
jdr-univers/mots/
├── genres/   fantasy (médiévale) · sci-fi · space-opera · cyberpunk · steampunk ·
│             horreur · horreur-cosmique · post-apo · western · polar · espionnage ·
│             militaire · piraterie
├── epoques/  antiquite · medieval · victorien · annees-folles · seconde-guerre-mondiale
├── univers/  warhammer-40k · rogue-trader · hunt-showdown
└── themes/   vaisseau · ville · nature · cour · foyer
```

**Genre ou époque ?** Un genre est un ton et des conventions (steampunk, polar, horreur
cosmique) ; une époque est un contexte historique sans surnaturel (médiéval, victorien).
Les deux s'empilent : médiéval-fantastique = `genres/fantasy` + `epoques/medieval` ;
steampunk victorien = `genres/steampunk` + `epoques/victorien` ; L'Appel de Cthulhu =
`genres/horreur-cosmique` + `epoques/annees-folles`. Une époque se partage ainsi entre
tous les genres qui s'y déroulent.

La liste générique (200 mots par nature) vit dans `jdr-oracle/assets/mots/generique.txt`.

Chaque pack déclare sa **pile** de listes avec un poids (`mots.listes`), et chaque domaine
peut ajouter des listes quand il est tiré (`domaines.<id>.listes`). Une liste est partagée :
`univers/warhammer-40k` servirait aussi à un futur pack Dark Heresy.

## Listes de la campagne

Florian peut déposer des fichiers `mots-<nom>.txt` dans le projet Claude de sa campagne.
L'adaptateur de `/jdr-basic` les charge automatiquement à chaque tirage, sans repackager le
plugin. Format → `jdr-oracle/references/listes-de-mots.md`.

Quand Florian demande d'ajouter des mots :

- **À une liste de la campagne** : produire le fichier `mots-<nom>.txt` complet, à redéposer
  dans le projet.
- **À une liste du plugin** : modifier le fichier dans `jdr-univers/mots/`, vérifier les
  doublons, puis livrer le plugin repackagé.

Vérification des doublons sur toute la bibliothèque :

```bash
python3 <skills>/jdr-oracle/scripts/tirage.py verifier \
  <skills>/jdr-oracle/assets/mots/generique.txt <skills>/jdr-univers/mots/*/*.txt
```

Règles pour un bon mot :

- Évocateur et polysémique (*noyer*, *seuil*, *cloche*) plutôt que technique
- Un mot ou une expression courte, jamais une phrase
- Pas de nom propre de PNJ ou de lieu de la campagne : ce serait un ancrage déguisé
- Dans une liste `univers`, le vocabulaire typique ; dans une liste `theme`, des mots
  transposables d'un univers à l'autre

## Sortie de `/univers`

```
[/univers — hors-fiction]
Pack actif : Rogue Trader (rogue-trader)
Domaines   : Vaisseau & Équipage · Commerce & Politique · Exploration ·
             Menaces extérieures · Imperium · Warp & Occulte
Mots       : générique ×4 · sci-fi ×1 · warhammer-40k ×1 · rogue-trader ×1,2
             + listes de la campagne : [noms, ou aucune]
```

## Créer un pack

1. Copier `_gabarit/`, renommer le dossier avec l'`id` (kebab-case, sans accent).
2. Définir **5 à 8 domaines** : ce dont le monde peut menacer, priver ou gratifier les
   personnages dans cet univers. Pour chacun, les types d'ancrage compatibles (`pnj`,
   `faction`, `lieu`, `intrigue`, `possession`, `evenement`).
3. Écrire **6 à 12 seeds par domaine**, courts, sans nom propre inventé, avec une
   catégorie par défaut. Varier les catégories dans chaque domaine.
4. Composer la pile de listes : `generique` toujours en tête et majoritaire (poids 3 à 4),
   puis un genre, une époque si l'univers est historique, puis la ou les listes d'univers. Créer une liste d'univers de 20 mots par
   nature si elle n'existe pas.
5. Rédiger `pack.md`, sections obligatoires. La plus utile est « Clichés à éviter » :
   y lister ce que Claude produirait par réflexe dans cet univers.
6. Tester : `preparer_tirage.py --univers <id> --voir` sur une dizaine de tirages, relire
   avec Florian.
7. Ajouter le pack au tableau « Packs disponibles » du `SKILL.md`.
