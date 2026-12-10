# Aperçu du site orbat-mapper.app — concepts, symbologie, stockage, hors-ligne

Sources : `user-docs/guide/` du dépôt (about, terminology, military-symbology, storage, editing-modes, map-layers, offline-use), `GLOSSARY.md`, CHANGELOG (relu le 2026-11-05). Dépôt : https://github.com/orbat-mapper/orbat-mapper (projet amateur sous licence MIT, version d'appli 1.24.0 au 3 nov. 2026 ; **pas** un C2IS ni un outil de planification militaire professionnel). Le détail de l'interface est dans `interface.md`.

## Ce que c'est

Application web **100 % côté client** : rien n'est stocké sur un serveur (sauf si l'on utilise *Share scenario online*), tout est dans le navigateur (IndexedDB). Elle permet de :
- construire des ordres de bataille par glisser-déposer, les voir en organigramme (Chart) ou en tableur (Grid) ;
- placer les unités sur une carte et **animer leur évolution dans le temps** (fonction phare : positions, statuts, symboles, TO&E, hiérarchie, mesures de coordination datés) ;
- dessiner des features (points, lignes, polygones, rectangles, cercles) et des **mesures de coordination** doctrinales ;
- chercher et exporter des symboles (`/symbol-browser`), transformer du texte en ORBAT (`/text-to-orbat`) ;
- importer / exporter de nombreux formats et **préparer des fichiers par équipe** pour du jeu de guerre (export partiel avec snapshots).

Moteur de carte : **MapLibre uniquement** depuis sept. 2026 (OpenLayers supprimé ; les anciennes URL `/legacy`, `/maplibre`, `/globe` redirigent). Globe, relief 3D et ombrage, grilles MGRS / lat-long, terminateur jour/nuit. Interface non optimisée pour mobile (ordinateur recommandé). Interface en anglais uniquement.

## Terminologie

- **Scenario** : le document de travail (`.json`, `type: "ORBAT-mapper"`). Modèle de données inspiré de loin du **MSDL**.
- **Side** : camp (nation, coalition) avec une **standard identity** (ami, neutre, hostile…) qui fixe forme et couleur des symboles ; couleur personnalisée possible (ex. distinguer des nations alliées).
- **Group** : simple rangement dans un side (armée, flotte, front, task force…). Facultatif : des unités peuvent être directement sous un side (depuis sept. 2025).
- **Unit** : élément de base (unité militaire, mais aussi véhicule, infrastructure…). L'unité au sommet d'une hiérarchie = *root unit*.
- **TO&E/S** : équipement, personnel et ravitaillement d'une unité, tirés de catalogues du scénario ; `count` = dotation, `onHand` = disponible.
- **State** : entrée datée qui modifie une unité (position, statut, symbole, TO&E, hiérarchie…). Voir `temps-et-scenario.md`.
- **Layers** : calques de features, de mesures de coordination, d'images / tuiles ; **base layer** = fond de carte (réglage de l'appareil, pas du scénario).
- **Event** : jalon narratif daté, avec localisation optionnelle.

## Symbologie

- **MIL-STD-2525D** ou **APP-6D**, choisi à la création du scénario (`symbologyStandard`), rendu par la bibliothèque **milsymbol**. SIDC numérique de 20 chiffres (30 chiffres en 2525E pris en charge pour les symboles personnalisés).
- Conversion des anciens SIDC alphabétiques (2525C / APP-6C, 15 caractères) via `convert-symbology` — utile pour MilX, peut échouer sur certains symboles.
- APP-6D a un jeu pour l'individu débarqué absent de 2525D.
- **Symboles personnalisés** (*Settings* > *Custom unit symbols*) : image + SIDC de correspondance ; utilisables dans la palette de la barre d'outils (*Add symbol*).
- **Couleurs de remplissage** personnalisées par side/groupe/unité.
- Taille de symbole par unité ; option Labs *Size units by echelon*.

## Stockage et sauvegarde

- *Save scenario* = enregistrement explicite dans le navigateur ; l'autosave n'écrit que des **brouillons de récupération** (*recovery drafts*, proposés à la réouverture) ; seuls les changements non sauvegardés déclenchent une alerte à la fermeture. *Revert to opened state* / *Revert to saved version*.
- ⚠️ Le stockage du navigateur peut être purgé : **télécharger** régulièrement (*Download scenario*, ou *Download encrypted scenario…*).
- Ouvrir : *Load scenario…*, glisser-déposer un `.json`, coller depuis le presse-papier (page d'accueil ou éditeur), lien partagé, ou `?loadScenarioURL=<url>`.
- Navigateur de scénarios stockés sur la page d'accueil (recherche, tri, suppression multiple).

## Usage hors-ligne (doc : `offline-use`)

Par défaut le site lit en ligne les fonds de carte, l'élévation (**Mapterhorn**) et la recherche de lieux (**Photon**). Trois niveaux (le numéro indique l'infrastructure supprimée, pas « à quel point » on est hors-ligne) :

1. **Self-hosted** : appli (`orbat-mapper-<version>.zip` / dossier `dist`) servie par son propre serveur web + son propre serveur de tuiles (`config/maplibreConfig.json`, ou Layers / Settings > *Add map server…*, qui accepte une adresse `{z}/{x}/{y}` ou un document TileJSON).
2. **Local map file** : appli servie, fond de carte = **archive PMTiles** sur le disque (clic droit > *Map base layer* > *Open PMTiles archive…*, Settings > *Map layers*, ou glisser-déposer). Archives vectorielles sans style : style généré, **flavour** au choix (*light*, *dark*, *white*, *black*, *grayscale*). Chrome / Edge / Brave rouvrent l'archive à la session suivante (pas en glisser-déposer, ni sous Firefox / Safari).
3. **Standalone file** : toute l'appli dans **un fichier HTML** (`orbat-mapper-standalone-<version>.html`, ~8 Mo, joint à chaque release GitHub, ouvert en `file://`). Fonctionnent : édition, stockage (propre à l'emplacement du fichier), chargement / sauvegarde, import / export, archives PMTiles, relief depuis une archive d'élévation. Absents : **scénarios de démo**, **recherche de lieux**, lecture de `maplibreConfig.json`, mémorisation de l'archive (à rouvrir après chaque rechargement), mise à jour réseau ; l'adresse contient un `#` ; Mapterhorn n'est lu qu'après choix explicite (*Use Mapterhorn online*).

**Relief 3D et ombrage** (non expérimental depuis oct. 2026) : bouton *Terrain* des contrôles de carte (incline la carte ; ambre = pas de données) ; sous-menu **Terrain** (clic droit, ou *View*) : exagération, ombrage, direction de la lumière, source d'élévation. Sources hors-ligne : **archive PMTiles d'élévation** (PNG ou WebP ; *Open elevation archive…*, ou glisser-déposer puis *Use for terrain*), **serveur DEM** (*Add map server*, encodage d'élévation à choisir), ou source déclarée dans `maplibreConfig.json` (remplace Mapterhorn ; une archive ouverte par l'utilisateur reste prioritaire). Le **Viewshed** (Labs) a besoin de ces données. Les exports d'image géoréférencés sont rendus sans relief.

**Seule limite sans solution** : la recherche de lieux (géocodage). Les **mapbundles** (archive ZIP tuiles + style + polices) sont prévus mais pas encore pris en charge.

## Calques de fond (doc : `map-layers`)

- **Base layers** (appareil) : un seul actif ; opacité ; archives et serveurs ci-dessus.
- **Map layers** (scénario) : *Add image layer* (image géoréférencée, rotation et échelle ajustables), *Add XYZ tile layer*, *Add TileJSON layer* — bouton en bas de l'onglet Layers.
- **KML / KMZ** : calques temporaires en mémoire (badge *Temp*), non sauvegardés ; option *Extract KML styles*.
