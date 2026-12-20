---
name: azgaars-version
description: "Met à jour le plugin Azgaars quand Azgaar's Fantasy Map Generator (FMG) sort une nouvelle version : changements du format des sauvegardes et de l'éditeur depuis la 1.163.0, table des blocs, paliers de migration, tests, banc, bibliothèque, docs, wiki, rapport ; carte plus récente en lecture seule. Pour « Azgaar est passé en 1.160 », « mets à jour le plugin », « est-il encore bon ? », « ma carte est en 1.160 et le plugin dit 1.159 », « le format a-t-il changé ? ». Notes d'un monde à remettre à jour : azgaars-maj ; usage de FMG : azgaars-guide ; lire, modifier ou réparer une carte : azgaars-lire, azgaars-editer, azgaars-reparer."
---

# Azgaars — mettre le plugin à jour pour une nouvelle version de FMG

FMG sort une version à peu près chaque semaine. Le plugin vise **une** version (1.163.0) : une carte plus récente n'est éditée qu'après confirmation, et le sens d'un champ a pu changer. Ce skill établit **ce qui a changé** et déroule la mise à jour.

Les commandes exactes sont dans `references/procedures-version.md` (sections A, B, C, lignes citées plus bas) : lis seulement la section de la procédure suivie, avec Read (`offset`, `limit`).

## 1. Où faire quoi

- **Dans le chat** (sans dépôt) : tu peux lire une carte plus récente (`scripts/fmg_info.py`) et dire si sa structure est reconnue (57 blocs, contrôles), mais pas mettre le plugin à jour par la procédure complète. Explique ce qui est en jeu et demande à Florian d'ouvrir une session **Claude Code** dans le dépôt de développement `Claude-IA-Azgaar-Plugin`, avec ce skill — ou, s'il demande la mise à jour ici, suis la procédure depuis la copie installée (section 2).
- **Attention** : le dépôt de développement peut être en retard sur le plugin installé (en novembre 2026 : branche `azgaars/1.X` à la v1.0.0, alors que le plugin livré était en 1.5.0, avec `azgaars-note`). Compare d'abord la version de `.claude-plugin/plugin.json` du dépôt et celle du plugin installé ; s'il est en retard, ne reconstruis pas le plugin depuis le dépôt (tu perdrais les versions livrées entre-temps) : pars de la copie installée et dis-le à Florian.
- **Dans Claude Code, avec le dépôt `ClaudeIA-Plugins`** (la marketplace, dossier `azgaars/`) : c'est la version livrée, à jour. Travaille là selon la section 2 ; pour le banc, prends `tools/reload_check.mjs` et les cartes de test du dépôt de développement sans le modifier. Suivi en décembre 2026 pour la 1.163.0.
- **Dans Claude Code, dans le dépôt de développement**, s'il est à jour : déroule la procédure complète (section 3). Elle demande Python, git, Node (banc) et le réseau pour cloner FMG.

## 2. Mise à jour depuis la copie installée (chat, ou dépôt en retard)

Faite ainsi pour la 1.159.0 et la 1.163.0 (constats dans `references/constats.md`). Étapes, dans l'ordre ; détail et commandes : section A (lignes 5–19) de `references/procedures-version.md`.

1. Copier le plugin installé ; modifier **une** copie maîtresse de `scripts/fmg/` et des scripts communs, puis la recopier partout (contrôle `md5sum`).
2. Cloner l'ancienne et la nouvelle version de FMG ; `fmg_layout_check.py`, `fmg_since.py`, `diff -rq` des clones.
3. Lire les notes de version et le `diff` des fichiers de modèle portant une opération de la lib.
4. Obtenir une carte réelle de la nouvelle version (ou `export_map`, qui n'écrit qu'un nouveau fichier) ; relire tous les blocs JSON à l'octet.
5. Banc différentiel : mêmes éditions par FMG et par la lib, comparées à l'octet (navigateur piloté, ou vitest dans le clone).
6. Mettre à jour lib, contrôles, `references/format-<version>.md`, `constats.md`, wiki, `SKILL.md`, `README.md`, `plugin.json` ; descriptions de skills ≤ 1 024 caractères.
7. Livrer l'archive `.plugin` (carte avec bouton) et signaler ce qui n'a pas pu être confronté à FMG.

## 3. Procédure complète (dépôt de développement)

Étapes, dans l'ordre ; commandes exactes : section B (lignes 20–114) de `references/procedures-version.md`.

1. **Cloner la nouvelle version** à côté de la version épinglée (`tools/fetch_fmg.py --candidate`).
2. **Table des blocs** (`fmg_layout_check.py`) : attendu 57/57 pour l'ordre et 20/20 pour les types.
3. **Ce qui a changé** (`fmg_since.py`) : paliers de migration et Changelog ; lis chaque palier dans le code, c'est la source qui fait foi.
4. **Demander à Florian une carte enregistrée avec la nouvelle version**, et l'ajouter aux cartes de test.
5. **Décider** à partir des étapes 2 à 4, et le dire à Florian **avant de toucher au code** : rien ne change (changer version et commit épinglés) ; un champ change de sens ou de forme (adapter `lib/fmg` et la doc) ; un bloc est ajouté, retiré ou déplacé (adapter `lib/fmg/layout.py`, puis tout ce qui suit).
6. **Épingler la nouvelle version**, recharger le clone et ses dépendances.
7. **Fonctions de référence (D20)** : toute différence de validation ou d'effet d'une fonction FMG citée doit être portée, ou l'opération retirée.
8. **Tous les tests, puis le banc** (qui refait chaque édition par FMG et compare à l'octet).
9. **Mettre à jour** format, contrôles, constats, wiki, listes extraites, version ; renommer `format-<version>.md` **partout** où il est cité, sinon la construction échoue.
10. **Reconstruire et contrôler** (`build_plugin.py`, `check_sync.py`, `package.py`).
11. **Rapport à Florian** : version et commit, résultat de chaque étape, ce qui a changé, ce qui a été adapté, ce qui reste en lecture seule, et l'archive produite. Ne rien fusionner, étiqueter ni publier sans son accord.

Cas annoncé du **retrait du bloc 5** (le dessin SVG ; 57 → 56 blocs, renumérotation, cartes à 57 blocs en lecture seule) : section C (lignes 115–122) de `references/procedures-version.md`, à lire dès que `fmg_layout_check.py` signale « bloc 5 retiré ».

## 4. Pièges

- **Anciennes cartes** : la version qui cesse d'être visée devient une version à convertir. Ajoute ses changements à `scripts/fmg/legacy.py` (une condition `older((1, X, 0))` par palier) et compare la lecture à la carte migrée par FMG.
- Ne jamais déclarer la nouvelle version supportée sans une carte réelle de cette version qui se relit à l'octet.
- Un champ peut changer de sens sans changer de forme (les régiments sont passés en points de population en 1.157.0) : seuls les paliers de migration le disent.
- Les réglages passent par un schéma : un champ nouveau ou renommé y est validé, et une valeur invalide est remplacée en silence par la valeur par défaut.

## 5. Références

- `references/format-1.163.md` : la table des blocs, les fonctions de référence des éditions (section 6), les règles d'intégrité (section 7). Lis seulement la section utile, repérée dans `references/sommaires/format-1.163.md` (lignes de chaque section).
- `references/constats.md` : faits vérifiés, dont la référence des cartes au banc.
- `references/wiki/Changelog.md` : historique des versions de FMG.

## 6. Hors du périmètre de ce skill

| Demande | Skill |
|---|---|
| Remettre à jour les notes d'un monde (y compris des notes qui citent une version de FMG) | `azgaars-maj` |
| Comment faire X dans FMG, nouveautés d'une version côté usage | `azgaars-guide` |
| Lire, comparer, diagnostiquer une carte | `azgaars-lire` |
| Modifier une carte | `azgaars-editer`, `azgaars-annotations`, `azgaars-militaire`, `azgaars-economie` |
| Carte qui ne charge plus, ou plus ancienne que 1.163.0 | `azgaars-reparer` |
