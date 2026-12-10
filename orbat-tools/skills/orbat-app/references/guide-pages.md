# Sources à consulter — où vérifier quoi

Utiliser cette carte pour cibler un `WebFetch` plutôt que deviner une URL.

## Ordre de fiabilité (du plus frais au plus stable)

1. **CHANGELOG brut** — nouveautés, renommages, correctifs : https://raw.githubusercontent.com/orbat-mapper/orbat-mapper/main/CHANGELOG.md
2. **Doc utilisateur dans le dépôt** (`user-docs/`) — mise à jour en même temps que le code, souvent **plus récente que le site de doc publié**. Version brute : `https://raw.githubusercontent.com/orbat-mapper/orbat-mapper/main/user-docs/guide/<page>.md`. Les pages les plus utiles :
   - `map-edit-mode.md` — toute l'interface du mode carte (sidebar, carte, barres d'outils, détails, Recording, Timeline, Unit changes)
   - `import-data.md`, `export-data.md`, `sharing-scenarios.md` — import/export, snapshots, presets, partage
   - `offline-use.md` — hors-ligne, PMTiles, relief, serveurs DEM, fichier autonome
   - `map-layers.md`, `custom-symbols.md`, `military-symbology.md`, `terminology.md`, `text-to-orbat.md`, `chart-edit-mode.md`, `editing-modes.md`, `storage.md`
3. **`GLOSSARY.md`** du dépôt (version brute à la racine) — définitions précises du vocabulaire interne (calque actif, mesure de coordination, update vs diff, snapshot group, event location…).
4. **Code source** (`src/`, Vue/TypeScript) quand la doc ne dit rien :
   - raccourcis clavier : `src/components/keyboardShortcuts.ts`
   - menu principal : `src/modules/scenarioeditor/MainMenu.vue`
   - format du scénario : `src/types/scenarioModels.ts`, `scenarioLayerItems.ts`
   - Labs : `src/modules/maplibreview/MaplibreLabsPopover.vue`
   - formats d'import/export : `src/types/importExport.ts`, `src/components/ImportLoadStep.vue`, `ExportScenarioModal.vue`
   - décisions de conception : `docs/adr/` (ex. 0006 mesures de coordination, 0008 symboles ponctuels, 0009 taille par échelon, 0011 localisation des événements)
   - catalogue des mesures de coordination : paquet npm `@orbat-mapper/control-measures`
5. **Site de doc publié** — https://docs.orbat-mapper.app/guide/<page> (mêmes pages que `user-docs/`, parfois en retard).
6. **Issues et discussions GitHub** — bugs connus, fonctionnalités en cours, choix des développeurs : https://github.com/orbat-mapper/orbat-mapper/issues , /discussions

## Pages publiées (docs.orbat-mapper.app)

- Introduction : `/guide/about-orbat-mapper`, `/guide/getting-started`, `/guide/terminology`, `/guide/military-symbology`
- Éditeur : `/guide/storage`, `/guide/editing-modes`, `/guide/map-edit-mode`, `/guide/map-layers`, `/guide/custom-symbols`, `/guide/offline-use`
- Import/export : `/guide/import-data`, `/guide/export-data`, `/guide/sharing-scenarios`, `/guide/text-to-orbat`
- Tutoriel : `/tutorial/introduction`, `/tutorial/getting-started`, `/tutorial/research`
- Autres : `/resources/tools` (outils recommandés, alternatives pro), `/resources/military-history`, `/support`

## Appli et dépôts

- Appli : https://orbat-mapper.app — pages `/text-to-orbat`, `/symbol-browser`, `/import`, `/newscenario`, `/scenario/<id>` (+ `/grid-edit`, `/chart-edit`)
- Démos : `/scenario/demo-northernstorm85`, `/scenario/demo-falkland82`, `/scenario/demo-narvik40`
- Releases (zip `dist` et fichier HTML autonome) : https://github.com/orbat-mapper/orbat-mapper/releases
- Organisation GitHub (msdllib, msdl-editor, convert-symbology, control-measures…) : https://github.com/orbat-mapper
