---
name: azgaars-reparer
description: "Diagnostique et répare une sauvegarde .map d'Azgaar's Fantasy Map Generator (FMG) qui ne charge plus, abîmée, compressée, encodée ou d'une ancienne version : diagnostic détaillé, réparations sûres dans un nouveau fichier (fins de ligne, gzip, base64, NaN, numéros décalés, index cellule → ville), marche à suivre dans FMG pour le reste. Ex. « ma carte ne charge plus », « fichier corrompu », « FMG affiche une erreur au chargement », « répare ma carte », « vieille carte de 2023 », « c'est quoi ce format ? ». Pour seulement vérifier l'état de santé, azgaars-lire ; modifications → azgaars-editer, azgaars-annotations, azgaars-militaire, azgaars-economie ; version plus récente que le plugin → azgaars-version ; FMG sans carte → azgaars-guide."
---

# Azgaars — réparer une carte FMG

Ce skill diagnostique une sauvegarde `.map` de FMG et répare **sans risque** ce qui peut l'être, dans un **nouveau fichier**. Pour tout le reste, il explique le problème et la marche à suivre dans FMG, qui répare lui-même beaucoup de défauts au chargement. Si le skill voisin qui conviendrait n'est pas installé, dis comment faire dans FMG.

Les outils sont dans `scripts/` (Python 3.10 ou plus récent, bibliothèque standard seulement). Lance-les depuis le dossier du skill ; `python` au lieu de `python3` sous Windows. Chemins entre guillemets.

## 0. Convention de nommage des cartes de campagne

Carte actuelle `<Nom>.map` = seule base de travail ; sauvegardes `<Nom>-<année>[-<n°mois>].map` rangées dans `sauvegarde/`. Les scripts écrivent un nouveau fichier ; une fois le résultat relu et contrôlé, **propose** de le promouvoir en `<Nom>.map` après avoir rangé l'ancienne carte dans `sauvegarde/` (jamais d'écrasement ni de suppression sans cette sauvegarde). Hors campagne, comportement par défaut ci-dessous. Détails (mois optionnel, cas de doute) : `references/convention-cartes.md`.

## 1. Diagnostic

```bash
python3 scripts/fmg_check.py "CARTE"
```

| Code de sortie | Sens | Suite |
|---|---|---|
| 0 | aucune erreur | la carte est saine : s'il reste un souci dans FMG, demande le message exact (console du navigateur) |
| 1 | erreurs | section 2 ; mais si l'erreur est `BLOCK_COUNT` ou `STRUCTURE` (bloc manquant, JSON coupé), section 3 d'abord : FMG ne pourrait pas l'ouvrir |
| 2 | illisible | section 3 |
| 3 | ancienne version | section 4 |

Les **avertissements** ne bloquent pas : beaucoup de cartes sorties de FMG en portent (ville hors du réseau de routes, par exemple). Une **ERREUR** est un défaut que FMG corrigerait au chargement ou qui casse une référence.

Explique chaque erreur en clair, à partir de son code et de `references/format-1.163.md`, section 7 (lignes 450–557 : réparations de FMG, règles d'intégrité, contrôles de la lib ; lis seulement la sous-section utile, sommaire `references/sommaires/format-1.163.md`).

## 2. Réparer

D'abord un essai, sans rien écrire, puis la réparation :

```bash
python3 scripts/fmg_repair.py "CARTE" --dry-run
python3 scripts/fmg_repair.py "CARTE"
```

Le fichier réparé s'appelle `<nom>_repare-<AAAAMMJJ-HHMM>.map` (dans `/mnt/user-data/outputs/` en chat). La source n'est jamais modifiée. Codes : 0 réparé ou rien à réparer ; 1 non réparable ici (rien n'est écrit) ; 2 illisible.

**Réparations sûres**, faites seulement si le résultat ne porte plus aucune erreur (détail de chaque ligne : section A de `references/details.md`) :

- gzip ou base64 → réécrit en clair ;
- fichier tout en LF (« 1 blocs au lieu de 56 ») → CRLF remis entre les blocs ; CRLF dans le dessin (bloc 5) → LF ;
- saut de ligne parasite dans un bloc JSON → retiré (s'il était dans un nom ou une note, le rapport le dit : relis ce texte) ;
- `NaN` → `null` dans un bloc JSON, 0 dans un bloc par cellule ; **refusé** dans les réglages (bloc 1) et pour des coordonnées : demande la valeur à Florian ;
- numéro `i` **isolé** décalé → remis à sa position ; une **suite** de numéros décalés n'est pas renumérotée (conseille une sauvegarde antérieure) ;
- index cellule → ville (bloc 17) → reconstruit, sauf si le bloc 17 contredit le champ `cell` d'une ville (ville nommée, à vérifier dans FMG).

**Non réparable ici** : la commande liste les erreurs restantes et donne l'un de ces deux conseils, à transmettre. Si FMG peut ouvrir le fichier :

```
Charge-la dans FMG (sa réparation automatique agit au chargement), puis ré-enregistre-la ; ce que FMG ne répare pas se corrige dans ses éditeurs.
```

Si FMG ne peut pas l'ouvrir (défaut de structure, `NaN` refusé) :

```
FMG ne pourra pas ouvrir ce fichier : récupère une sauvegarde antérieure, ou l'autosauvegarde de FMG, gardée dans le navigateur (Load → browser storage, ou F9).
```

Après le chargement dans FMG, fais ré-enregistrer la carte puis relance le diagnostic sur le nouveau fichier. Ce que FMG répare de lui-même (codes `REPAIR_*`) et ce qu'il ne répare pas (à corriger dans ses éditeurs ou avec `azgaars-editer` s'il est installé et si l'opération y existe) : section B de `references/details.md`.

## 3. Fichier illisible

« Pas d'en-tête », `BLOCK_COUNT`, JSON tronqué : lis la section C de `references/details.md`. En bref : un fichier passé en LF se répare (section 2) ; sinon un bloc manque ou le fichier est coupé : sauvegarde antérieure ou autosauvegarde du navigateur ; sans en-tête, demande d'où vient le fichier.

## 4. Ancienne version ou version plus récente

- **Plus ancienne** que 1.163.0 : elle n'est pas abîmée pour autant. Depuis la 1.108, `azgaars-lire` sait la lire (convertie en mémoire) ; le diagnostic donne alors de simples avertissements. Elle ne se répare ni ne s'édite ici : FMG la met au format quand il l'ouvre. « Ouvre-la dans FMG, puis ré-enregistre-la et renvoie-la-moi. »
- **Plus récente** : silence par défaut sur la mise à jour du plugin : FMG sort une version tous les quelques jours, un simple écart de version n'est pas un problème. Ne mentionne la mise à jour (et ne propose `azgaars-version`) que si l'écart est **notable** : structure non reconnue (autre nombre de blocs, ou code `NEWER_VERSION_UNKNOWN_LAYOUT`), erreur du diagnostic, ou entrée de `azgaars-version/references/wiki/Changelog.md` entre 1.163.0 et la version de la carte qui touche le format de sauvegarde ou une migration de données. Si un champ précis paraît incohérent, consulte ce Changelog avant de conclure. Sinon : aucun avertissement, aucune proposition.

## 5. Pièges

- Ne modifie jamais le fichier à la main pour le « réparer » : une seule erreur de fin de ligne rend toute la carte illisible.
- Une carte qui charge mais « s'affiche mal » n'est souvent pas abîmée : le dessin est recalculé à chaque chargement. Demande ce que Florian voit exactement.

## 6. Hors du périmètre

| Demande | Skill |
|---|---|
| Carte en bonne santé ? erreurs ? « sans rien toucher », « sans écrire de fichier » | `azgaars-lire` (`fmg_check.py`) |
| Carte d'une version plus récente dont l'écart est notable (structure non reconnue, FMG refuse certaines choses) | `azgaars-version` |
| Modifier la carte | `azgaars-editer`, `azgaars-annotations`, `azgaars-militaire`, `azgaars-economie` |
| Comment faire dans FMG, sans carte | `azgaars-guide` |

## 7. Références

- `references/details.md` : A réparations sûres en détail ; B ce que FMG répare ou non ; C fichier illisible.
- `references/format-1.163.md` : structure du fichier (sections 1–2, lignes 62–171) et section 7 (lignes 450–557).
- `references/constats.md` : ce que FMG fait d'une carte incohérente (il la charge sans erreur ; seule sa vérification la signale).
