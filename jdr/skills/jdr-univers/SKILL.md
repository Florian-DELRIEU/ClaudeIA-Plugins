---
name: jdr-univers
description: "Packs d'univers à l'échelle du personnage (générique, Rogue Trader, Survie apocalyptique…) : domaines d'événements, seeds, mots par genre, univers et thème, jauges, ton, clichés à éviter. Déclencher pour /jdr-univers (ex /gm-univers), /univers, au démarrage, à la reprise et à chaque tirage du Narrateur (pack actif), et pour créer, modifier ou compléter un pack ou une liste : « crée un pack pour Cyberpunk », « ajoute des mots à la liste vaisseau », « quel univers est actif ? ». Conduite de partie → jdr-basic ; monde ou État → jdr-worlds ; aucune forme de /tirage."
---

# GM Univers — la couleur de chaque monde

Un pack ne contient **que des données**. Il dit dans quels domaines un événement peut
tomber, avec quels mots et quelles amorces, quelles jauges comptent, quel ton tenir. Il ne
dit jamais comment jouer : le Narrateur et ses règles sont universels, dans `/jdr-basic`.

Pour les événements d'un **monde, d'une région ou d'un État** (géopolitique, économie, société) et non d'une campagne, voir `/jdr-worlds`, qui joue ce même rôle à l'échelle des nations.

C'est ce qui permet d'ajouter un univers sans toucher au Narrateur, et d'améliorer le
Narrateur sans réécrire les univers.

## Packs disponibles

| Pack | Pour | Réglages conseillés |
|---|---|---|
| `generique` | Tout univers sans pack dédié | Chroniqueur · D2 · X=8 |
| `rogue-trader` | Rogue Trader (FFG, WH40K) | Juge · D3 · X=8 |
| `survie-apocalyptique` | Survie après une épidémie d'infectés | Chroniqueur · D3 · X=4 |

## Choisir le pack actif

Au démarrage ou à la reprise d'une partie, dans cet ordre :

1. `meta.pack_univers` de la sauvegarde, s'il existe.
2. Sinon, déduire de `meta.univers` / `meta.systeme` si la correspondance est évidente
   (Rogue Trader → `rogue-trader`), et l'annoncer en une ligne hors-fiction.
3. Sinon, `generique`, annoncé de la même façon.

Ne jamais changer de pack en cours de partie sans demande de Florian.

```
[Pack d'univers : rogue-trader.]
```

## Contenu d'un pack

Chaque pack est un dossier `jdr-univers/<id>/` : `pack.json` (données machine), `pack.md`
(Ton · Jauges · Ancrage · Clichés à éviter · Réglages), `seeds.md` (amorces par domaine).
Structure, contrat et modèle `_gabarit/` : lis `references/packs-et-listes.md`, section « Contenu d'un pack ».

**Lire `pack.md` avant d'interpréter un tirage** : la section « Ton » et la section
« Clichés à éviter » font partie du test de cohérence de `/jdr-oracle`.

## Listes de mots

Bibliothèque `jdr-univers/mots/` : `mots/genres/` (13), `mots/epoques/` (5), `mots/univers/` (3),
`mots/themes/` (5) ; la liste générique vit dans `jdr-oracle/assets/mots/generique.txt`. Un genre
et une époque s'empilent (médiéval-fantastique = `genres/fantasy` + `epoques/medieval`).
Chaque pack déclare sa pile pondérée (`mots.listes`), chaque domaine peut en ajouter
(`domaines.<id>.listes`). Détail des listes et des piles : lis `references/packs-et-listes.md`, section « Bibliothèque de listes de mots ».

**Plafonds** : au plus un mot de liste `univers`, un de `genre`, un d'`epoque`, un de
`theme` par événement, et au moins un mot `generique`. Ne pas relever ces plafonds pour « faire plus
couleur locale » : trois mots d'univers produisent le cliché que le système veut éviter.

Listes de la campagne (`mots-<nom>.txt` dans le projet, chargées automatiquement), ajout
de mots (campagne ou plugin), vérification des doublons, règles d'un bon mot : lis
`references/packs-et-listes.md`, section « Listes de la campagne ».

## Commandes

| Commande | Effet |
|---|---|
| `/univers` | Affiche le pack actif, ses domaines et sa pile de listes |
| `/univers(id)` | Change le pack actif (écrit dans `meta.pack_univers` au prochain `/save`) |
| `/univers(liste)` | Liste les packs et les listes de mots disponibles |

Format de la sortie de `/univers` : `references/packs-et-listes.md`, section « Sortie de `/univers` ».

`/univers` ne révèle ni les poids exacts des domaines ni les seeds : ce sont des données de
MJ.

## Créer un pack

Procédure en 7 étapes (`_gabarit/`, 5 à 8 domaines, 6 à 12 seeds par domaine, pile de
listes, `pack.md`, test sur une dizaine de tirages, tableau des packs) : lis
`references/packs-et-listes.md`, section « Créer un pack ».
