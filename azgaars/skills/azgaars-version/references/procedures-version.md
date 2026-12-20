# azgaars-version — procédures détaillées

Compléments du `SKILL.md` : commandes exactes de chaque étape. À lire **par section** (outil Read avec `offset` et `limit`), au moment de dérouler l'étape. Rien ici ne remplace une règle du `SKILL.md`.

## A. Mise à jour depuis la copie installée (chat, ou dépôt en retard)

Faite ainsi pour la 1.159.0 et la 1.163.0 (constats dans `references/constats.md`) :

1. Copie le plugin installé dans un dossier de travail ; la bibliothèque `scripts/fmg/` et les scripts communs sont identiques dans tous les skills : modifie **une** copie maîtresse, puis recopie-la partout (vérifie par empreinte `md5sum`).
2. Clone l'ancienne et la nouvelle version de FMG par leur étiquette (`git ls-remote --tags` ; `git fetch --depth 1 origin <commit>`), puis `python3 scripts/fmg_layout_check.py --fmg CLONE` et `python3 scripts/fmg_since.py --fmg CLONE --from ANCIENNE`, et `diff -rq` des deux clones pour la liste des fichiers changés.
3. Lis les notes de version (`docs/updates/v<version>/` du clone) et le `diff` de chaque fichier de modèle qui porte une opération de la lib (section 6 de `references/format-*.md`).
4. Demande une carte réelle de la nouvelle version (ou exporte celle ouverte dans FMG par le connecteur, `export_map`, qui n'écrit qu'un nouveau fichier) ; relis tous les blocs JSON à l'octet.
5. **Banc différentiel**, au choix :
   - **navigateur piloté** (fait pour la 1.163.0, le plus sûr) : `npm ci --ignore-scripts` dans le clone, serveur `node node_modules/vite/bin/vite.js --port 5199`, puis une copie de `tools/reload_check.mjs` (dépôt de développement) qui pointe ce clone. Pour chaque édition : la carte source chargée dans FMG, `FMG.Burgs.rename(…)` (objets de `window.FMG`), `FMG.Services.Save.prepareMapData()`, et le fichier comparé à celui de la lib ; puis le fichier de la lib rechargé (point fixe, `FMG.MapIntegrity.check()`). **Un seul navigateur à la fois** : trois en parallèle se sont bloqués sans erreur. Une carte prend 2 à 3 secondes ;
   - **vitest** (remplace le banc de rechargement quand il n'est pas disponible) : un test vitest dans le clone qui charge `pack` et `options` depuis la carte (`vi.stubGlobal`), joue les éditions avec le code de FMG et écrit le résultat en JSON ; joue les mêmes éditions avec la lib et compare à l'octet.
6. **Anciennes cartes** : la version jusque-là visée devient une version à convertir : complète `legacy.py`, puis compare sa lecture d'une carte de chaque version à la carte migrée par FMG. Une vieille version se fait tourner en local pour produire une carte (`git worktree` sur son commit ; avant la 1.130 environ, `python -m http.server` suffit). Les versions sans étiquette se retrouvent par `git log -S"1.134.0" -- src/services/versioning.ts versioning.js`.
7. Mets à jour `layout.py`, `__init__.py` (version, commit), `climate_data.py` (tables extraites de l'application), les opérations, `checks.py`, `references/format-<version>.md`, `constats.md`, le wiki (`docs/wiki/` du clone, sans les images), les `SKILL.md` (versions, nouvelles opérations), le `README.md` et `plugin.json` ; descriptions de skills ≤ 1 024 caractères.
8. Livre l'archive `.plugin` (carte avec bouton) et signale ce qui n'a pas pu être confronté à FMG.

## B. Procédure complète dans le dépôt de développement

Les commandes ci-dessous se lancent à la racine du dépôt de développement (`cli/`, `tools/`, `tests/`) ; dans un skill livré, les outils de lecture sont dans `scripts/`.

1. **Cloner la nouvelle version**, à côté de la version épinglée (qui n'est pas touchée) :

   ```bash
   python tools/fetch_fmg.py --candidate master
   ```

   La commande affiche la version, le commit et le dossier `.cache/fmg/candidate-<commit>`. Si Florian vise une version précise, remplace `master` par son étiquette (`v1.159.0`).

2. **Table des blocs** : compare la table de la lib au code de la nouvelle version :

   ```bash
   python cli/fmg_layout_check.py --fmg ".cache/fmg/candidate-<commit>"
   ```

   Résultat attendu : 57/57 pour l'ordre et 20/20 pour les types. Sinon, l'outil nomme chaque bloc ajouté, retiré, déplacé ou de type changé.

3. **Ce qui a changé** :

   ```bash
   python cli/fmg_since.py --fmg ".cache/fmg/candidate-<commit>"
   ```

   Il liste les **paliers de migration** (`src/services/migrations/`, `isOlderThan`) plus récents que 1.163.0 — ce que FMG convertit à l'ouverture d'une carte ancienne, donc ce qui a changé dans le format — et les **entrées du Changelog**. Lis chaque palier dans le code : c'est la source qui fait foi.

4. **Demander à Florian une carte enregistrée avec la nouvelle version**, idéalement une copie d'une carte de test (Solevoli…) ouverte puis ré-enregistrée. Ajoute-la aux cartes de test :

   ```bash
   python tools/add_fixture.py "Solevoli 2026-12-01-10-00.map" --role "Carte ré-enregistrée en 1.159.0"
   ```

5. **Décider** à partir des étapes 2 à 4, et le dire à Florian avant de toucher au code :
   - **rien ne change dans le format** (57/57, aucun palier, la carte se relit à l'octet) : il suffit de changer la version et le commit épinglés ;
   - **un champ change de sens ou de forme** : adapter `lib/fmg` (lecture, contrôles, éditions concernées) et la documentation ;
   - **un bloc est ajouté, retiré ou déplacé** : adapter `lib/fmg/layout.py`, puis tout ce qui suit.

6. **Épingler la nouvelle version** : `FMG_COMMIT` et `FMG_VERSION` dans `tools/fetch_fmg.py`, `SUPPORTED_VERSION` et `FMG_COMMIT` dans `lib/fmg/__init__.py`. Puis :

   ```bash
   python tools/fetch_fmg.py
   ```

   ```bash
   npm ci --ignore-scripts --prefix "$(python tools/fetch_fmg.py --path)"
   ```

7. **Fonctions de référence (D20)** : pour chaque opération d'édition de la table de `docs/format-1.163.md` (section 6), compare la fonction FMG citée entre l'ancien et le nouveau clone (`git diff --no-index`). Toute différence de validation ou d'effet doit être portée, ou l'opération retirée.

8. **Tous les tests, puis le banc** :

   ```bash
   .venv/Scripts/python -m pytest -q
   ```

   ```bash
   FMG_BENCH=1 .venv/Scripts/python -m pytest tests/test_bench.py tests/test_bench_editing.py tests/test_repair.py -q
   ```

   Le banc refait chaque édition par FMG lui-même et compare les fichiers à l'octet : c'est lui qui dit si les portages tiennent encore. `tests/test_repair.py` y vérifie que chaque carte réparée tient le critère D19.

9. **Mettre à jour** : `docs/format-<version>.md` (renommé), les règles de `lib/fmg/checks.py` si `map-integrity.ts` ou `map-repair.ts` ont changé, `docs/constats.md`, la copie du wiki :

   ```bash
   python tools/vendor_wiki.py
   ```

   puis les listes extraites du code (`python tools/extract_heraldry.py`, `python tools/noms_interdits.py`) et la version de `.claude-plugin/plugin.json`.

   Le nom `format-<version>.md` est cité ailleurs : à renommer partout, sinon la construction échoue.

   - `tools/build_plugin.py` (table `SKILLS`, champ `docs` de chaque skill) ;
   - les `SKILL.md` qui citent `references/format-<version>.md` (cherche `format-1.` dans `skills/`) ;
   - `lib/fmg/layout.py`, `lib/fmg/entities.py` et les tests qui le citent (même recherche dans `lib/` et `tests/`).

   Mets aussi à jour la version dans les descriptions qui la citent (« FMG 1.163 », frontmatter des `SKILL.md`), dans `docs/wiki-map.json` (`version` et `source`), et le dossier du wiki (`vendor/fmg-wiki/<version>`, créé par `vendor_wiki.py`).

10. **Reconstruire et contrôler** :

    ```bash
    python tools/build_plugin.py
    ```

    ```bash
    python tools/check_sync.py
    ```

    ```bash
    python tools/package.py
    ```

11. **Rapport à Florian** : version et commit, résultat de chaque étape, ce qui a changé, ce qui a été adapté, ce qui reste en lecture seule, et l'archive produite. Ne rien fusionner, étiqueter ni publier sans son accord.

## C. Cas annoncé : la disparition du bloc 5

FMG annonce le retrait du bloc 5 (le dessin SVG, qu'aucune version actuelle ne relit : `save.ts`, ligne 96). Ce jour-là :
- `fmg_layout_check.py` dit « bloc 5 retiré » et le nombre de blocs passe à 56 ;
- dans `lib/fmg/layout.py`, retirer le bloc 5 et décaler les numéros suivants ; `BLOCK_COUNT` passe à 56 ;
- toutes les références à un numéro de bloc (`raw_block(15)`, bloc 17, blocs 25 à 27, 43, 55, 56, et les numéros de `legacy.py`, qui restent ceux des anciennes versions) changent de numéro : chercher les nombres dans `lib/`, `cli/`, `tests/` et la doc ;
- une carte à 57 blocs devient une **ancienne** carte : `legacy.py` retire le bloc 5 et renumérote ; lecture seule, « ré-enregistre-la dans FMG » pour l'éditer ;
- le palier de migration correspondant apparaît dans `fmg_since.py`.
