# Interface du mode carte — référence détaillée

Sources : `user-docs/guide/map-edit-mode.md` du dépôt (commit du 3 nov. 2026, plus récent que le site de doc publié), `src/components/keyboardShortcuts.ts`, CHANGELOG jusqu'à nov. 2026, et observation directe du scénario démo (5 nov. 2026). Les libellés sont donnés **en anglais, tels qu'affichés** : l'interface n'est pas traduite.

Le mode carte (MapLibre, seul moteur depuis sept. 2026) a six zones : barre de navigation, sidebar, carte, panneau de détails, barre d'outils de carte, timeline.

## 1. Barre de navigation (haut)

De gauche à droite :
- **Logo ORBAT Mapper** = menu principal (voir § 2).
- **Nom du scénario** : clic → infos du scénario (description en Markdown).
- **Save** : n'apparaît que s'il y a des changements non sauvegardés.
- **Help**, **Share scenario**, **Search** (`Ctrl/Cmd+K` ou `s` : unités, features, lieux et actions — palette de commandes).
- **Rec** : enregistrement des changements dans le temps (voir `temps-et-scenario.md` § 1). Bouton principal = tout couper / rétablir la dernière config ; flèche = **Recording Settings** (choix des modes).
- **Lecture** : Play/Pause (`K` ou `Alt+P`) + menu de lecture (vitesse, boucle, marqueurs).
- **Sélecteur de mode** : *MapLibre view* / *Grid edit mode* / *Chart edit mode* (liste déroulante sur écran étroit). URL : `/scenario/<id>`, `/grid-edit`, `/chart-edit`.
- **Undo / Redo**, **Show keyboard shortcuts** (`?`), **Toggle dark mode**.
- **Settings** (hamburger) : réglages **propres à l'appareil, pas au scénario** — vue carte, fonds de carte (*Map layers*), affichage ORBAT, heure et date.

## 2. Menu principal (logo)

Libellés relevés le 5 nov. 2026 :
- **Home**, **Search**.
- **File** : *Download scenario*, *Download encrypted scenario…*, *Save scenario*, *Load scenario…*, *New scenario…*, *Share scenario online…*, *Share scenario as URL…*, *Recently shared* (seulement après un premier partage), *Export scenario data…*, *Export map as image*, *Import data…*, *Duplicate scenario*, *Show scenario info*.
- **Edit** : undo, redo, *Revert to opened state*, *Revert to saved version*, *Copy scenario to clipboard* et collage d'un scénario depuis le presse-papier.
- **View** : cases *Map toolbar*, *Timeline*, *ORBAT panel*, *Unit breadcrumbs*, *Scale line*, *Pointer location*, *Day/night terminator*, *Unit labels below icons* ; sous-menus d'étiquettes d'unités, unités de mesure, *Coordinate format*, et **Terrain**.
- **Tools** : *Browse symbols* (page `/symbol-browser`).
- **Help** : documentation, raccourcis.

## 3. Sidebar (gauche) — 7 onglets

| Onglet | Rôle |
|---|---|
| **ORBAT** | Arbre sides → groups → unités ; édition de la hiérarchie |
| **Events** | Événements du scénario (fil narratif daté) |
| **Layers** | Calques de features, de mesures de coordination, calques image/tuiles, range rings |
| **Select** | Sélection d'unités par catégorie |
| **Graphics** | Catalogue des mesures de coordination à dessiner |
| **Settings** | Réglages **du scénario** (sauvegardés avec lui) |
| **Tools** | Export de la carte en PNG (formats d'impression, zone personnalisée) |

### ORBAT
- Clic = sélection ; `Shift`+clic = plage ; `Ctrl/Cmd`+clic = ajouter/retirer une unité ; flèches = navigation.
- **Le symbole est la poignée de glisser** (pas le nom). Glisser sur la carte = placer l'unité (enregistrement *Unit position* requis). Glisser dans l'arbre = réordonner / changer de parent. `Ctrl/Cmd`+glisser = copie ; `Ctrl/Cmd+Alt`+glisser = copie **avec l'historique d'état**. Plusieurs unités sélectionnées peuvent être glissées ensemble.
- `Ctrl/Cmd+C` / `Ctrl/Cmd+V` : copier les unités sélectionnées / coller dans l'unité cible.
- Filtre par nom : icône filtre d'un side, champ *Filter* ; interrupteur de filtre de localisation = seulement les unités dans la vue courante.
- Menu contextuel (clic droit ou ⋮) : edit, add subordinate, duplicate, move up/down, *Move up in hierarchy*, hide/show on map (+ variantes *with subordinates*), lock/unlock, delete, *Zoom to*, **Pan to** (nov. 2026), Expand/Collapse.
- Unité masquée = grisée dans l'arbre ; unité verrouillée = non déplaçable ni modifiable.

### Layers
Ordre d'affichage = ordre de la liste (glisser pour réordonner) : calques de features, calques de mesures de coordination, calques carte (image, XYZ, TileJSON), ligne **Range rings**.
- Au survol d'un calque ou d'un élément : **Zoom to** (bouton zoom dans l'en-tête de calque depuis nov. 2026), **Toggle visibility**, **More actions** (*Set as active layer*, edit, move up/down, **Duplicate** — copie dans un calque déverrouillé —, *Copy as GeoJSON*, delete).
- Les nouveaux éléments vont dans le **calque actif**. Un calque de mesures de coordination peut être **verrouillé**.
- Interrupteur **Show time-hidden items** : sans lui, les éléments invisibles à l'heure courante (bornes *visible from/until*) ne sont pas listés.
- Ligne **Range rings** : afficher/masquer tous les cercles, un groupe ou les cercles non groupés (sauvegardé dans le scénario) ; ouvrir un groupe pour voir chaque cercle ; créer/renommer un groupe, changer son style ; glisser la ligne pour changer son niveau d'affichage.
- Les calques KML/KMZ importés sont **temporaires** (badge *Temp*, non sauvegardés).

### Select
Sélection en masse d'unités, **calculée à l'heure courante du scénario**.
- Catégories : *Side*, *Main unit icon*, *Command level*, *Unit status*, *Map visibility*, *Standard identity*, *Symbol status*, *HQ / Task force / Dummy*, *Symbol modifiers* (les catégories qui ne peuvent rien changer sont masquées).
- Interrupteur **Add / Narrow** : *Add* ajoute (re-clic = retire) ; *Narrow* ne garde que les unités déjà sélectionnées dans la catégorie cliquée (ex. sélectionner *Land unit*, passer en *Narrow*, cliquer un side → unités terrestres de ce side).
- En haut : **Invert**, **Clear**, **Show all hidden**. En pied (dès qu'une sélection existe) : **Zoom to**, **Hide**, **Show** + compteur.
- ⚠️ *Unit status* = statut libre de l'unité (liste du scénario, ex. « Degraded ») ; *Symbol status* = statut codé dans le SIDC (présent / prévu / endommagé / détruit…). Ce ne sont pas les mêmes champs.

### Graphics
Catalogue de toutes les mesures de coordination. Détail : `mesures-de-coordination.md`.

### Settings (du scénario)
Catégories d'équipement, de personnel, de ravitaillement ; classes et unités de mesure de ravitaillement ; **groupes de range rings** ; **statuts d'unité** (avec couleur optionnelle) ; réglages de carte et **bounding box** ; couleurs de remplissage de symboles ; symboles personnalisés. Grilles triables, édition inline.

## 4. Carte

- Clic sur le **symbole** (pas l'étiquette) pour sélectionner ; si plusieurs se superposent, le plus proche est pris. `Shift`+clic = ajout ; rectangle tracé = sélection de zone.
- Glisser une unité = la déplacer (enregistrement *Unit position* requis). On peut aussi glisser une unité depuis l'ORBAT ou le fil d'Ariane (*unit breadcrumbs*).
- **Contrôles (coin haut gauche)** : *Globe* (globe ↔ carte plane), zoom, **boussole** (clic = remet le nord ; double-clic = remet aussi l'inclinaison à plat — nov. 2026), bouton **2D** sous la boussole (visible seulement quand la carte est inclinée ; remet à plat en gardant le cap — nov. 2026), **Terrain** (relief 3D + ombrage ; ambre = pas de données d'élévation).
- **Menu contextuel** (clic droit, marqué d'une cible) : coordonnées (clic = copier), *Orbit here*, unités et features à cet endroit, *Add* (unité ou point), *Map base layer*, *Map flavour*, **Terrain**, *Map settings* (format de coordonnées, unités, rotation des unités, échelle, position du pointeur, infobulle, terminateur jour/nuit, étiquettes, option Hellfire), *Playback*, affichage des zones de l'écran. Sur un trajet en édition : *Convert waypoint to via point* / inverse ; sur un waypoint : *Hold here until…* / *Clear hold*.
- **Mode orbite** : *Orbit here* ou touche `o` (centre de l'écran) ; clic = nouveau centre ; `o` ou `Échap` pour arrêter. Option **Hellfire** (*Map settings* > *Hellfire (orbit mode)*) : `Shift`+clic pendant l'orbite tire un missile ; réglage *On impact* : rien, masquer les unités, les retirer de la carte, les supprimer, ou leur donner le statut détruit ; secousse de carte optionnelle ; chaque frappe = une étape d'undo.
- **Zoom to / Pan to** : cadrent dans la partie de carte non couverte par les panneaux, avec marge ; *Zoom to* ne dézoome plus et garde le zoom courant si on est déjà proche (nov. 2026).

## 5. Barre d'outils de carte (bas)

Ordre observé : *Keep tool active to add multiple*, **Select unit**, **Move unit**, **Rotate unit** (glisser sur une unité fixe sa rotation à l'heure courante), *Show settings*, **Measurements** (longueur, surface, longueurs de segment, cercle de portée, grand cercle, mesures multiples, accrochage), **Draw** (ouvre la barre de dessin), **Unit track** (afficher / éditer les trajets), *Select echelon* + **Add unit** + *Select icons* (palette de symboles), **Toggle reference grid** + réglages (MGRS ou lat/long, intervalle, couleur, opacité, épaisseur — préférences de l'appareil, grille masquée à chaque ouverture), **Experimental features** (flacon = **Labs**), undo/redo, heure courante (*Select Time and Date*), jour précédent/suivant, événement précédent/suivant.

**Barre de dessin** (bouton Draw) : jusqu'à 5 mesures de coordination épinglées + **All…** ; palette de style ; formes *Point*, *Line*, *Polygon*, *Rectangle*, *Circle* (mode *Freehand* pour lignes et polygones) ; *Options* : *Keep tool active to add multiple*, *Snap to grid*, *Record feature geometry* ; groupe *Selection* (seulement quand des éléments sont sélectionnés) : *Edit*, *Move*, *Duplicate*, *Delete*. Sur tactile, une barre d'action permet de terminer/annuler le tracé.

**Labs** (flacon, *Experimental features*) — rien n'y est garanti, le signaler comme expérimental :
- **Viewshed** (oct. 2026) : nécessite des données d'élévation. Clic sur la carte pour poser des observateurs déplaçables ; montre le terrain vu, l'angle mort (*dead ground*), ou la hauteur qu'une cible doit atteindre pour être vue. Hauteur d'observateur au-dessus du sol ou de la mer, portée en distance oblique, `Alt` (+`Shift` pour le plus bas) pour accrocher au point haut/bas proche. **Rien n'est sauvegardé dans le scénario.**
- **Size units by echelon** : les unités sans taille propre sont dessinées selon leur échelon (bataillon = taille de référence) ; *Echelon sizes…* pour régler les ratios (préférence de l'appareil).
- **H3 hex grid** : grille hexagonale d'analyse (résolution auto ou fixe, couleur, opacité, affichage diamètre/surface).

## 6. Panneau de détails (droite)

Modes d'affichage : *Overlay*, *Sidebar*, *Pin panel*.

**Unité** — en-tête : symbole (clic = changer), nom, short name (*Add short name* s'il manque), statut, cadenas si verrouillée. Ligne **« Symbol from <heure> »** quand un changement de symbole daté est en vigueur (menu pour l'éditer/supprimer — sinon modifier le symbole de base semble sans effet). Barre d'outils : zoom to / pan to (le bouton retient le dernier choix), show in ORBAT, hide on map, lock, edit, set location, plus (duplicate, move, create subordinate, delete, clear state) ; infobulle expliquant pourquoi un bouton est grisé. Onglets :
- **Details** : nom, short name, description, URL externe, position initiale.
- **Map symbol** : SIDC et options d'apparence.
- **Unit state** : les entrées datées (voir `temps-et-scenario.md`).
- **TO&E/S** : équipement, personnel, ravitaillement.
- **Map display** : plage de zoom de visibilité, **range rings** (*Add*).
- **Properties** : vitesse max et moyenne avec unité.

**Plusieurs unités sélectionnées** (oct. 2026) : statut, symbole, retrait de la carte, amplificateurs texte, vitesses, verrouillage, retrait d'éléments de TO&E pour toutes ; champs divergents = **Mixed** ; unités verrouillées ignorées ; une étape d'undo par changement.

**Mesure de coordination** : onglets *Style*, **Text labels** (ex-Amplifiers), *Details* (avec la description doctrinale), *State*. Voir `mesures-de-coordination.md`.

**Feature** (point, ligne, polygone…) : *Style* (visibilité, marqueur, trait, flèches, remplissage, étiquettes avec **taille**), *Details* (nom, description, médias), *State* (formes datées ; donner le trajet d'une feature à une unité), **Transform** (buffer, convex/concave hull, union, explode, centroid, center, center of mass, smooth, simplify, bounding box ; *New feature* ou *Update existing*, chaînage *+ Add*, aperçu). **Plusieurs features** : l'onglet Style montre un groupe par type (lignes, polygones…) et s'applique à tout le groupe (oct. 2026).

## 7. Raccourcis clavier (mode carte, relevés dans le code le 5 nov. 2026)

| Touche | Action |
|---|---|
| `?` | Aide des raccourcis |
| `Ctrl/Cmd+K` ou `s` | Recherche / palette de commandes |
| `Ctrl/Cmd+Z` ; `Ctrl/Cmd+Shift+Z` ou `Ctrl+Y` | Annuler ; rétablir |
| `Suppr` | Supprimer les unités sélectionnées |
| `c` / `e` / `d` | Créer un subordonné / éditer / dupliquer l'unité |
| `z` / `p` | Zoom to / **Pan to** l'unité |
| `m` | Mode déplacement unité/feature |
| `l` | Localiser l'unité dans l'ORBAT |
| `Ctrl/Cmd`+clic | Ajouter un waypoint aux unités sélectionnées |
| `Alt`+clic | Supprimer un waypoint ou via point |
| clic droit | Convertir waypoint ↔ via point |
| `t` | Régler l'heure du scénario |
| `K` ou `Alt+P` | Lecture / pause |
| `>` / `<` | Accélérer / ralentir la lecture |
| `h` | Panneau *Unit changes* autour de l'heure courante |
| `o` | Orbite autour du centre de la carte |

Grid mode : `Alt+Entrée` subordonné, `Shift+Entrée` dupliquer, `Alt+X` ouvrir/fermer, `Ctrl+E` ouvrir/fermer avec subordonnés, `Entrée` éditer la cellule, `Échap` annuler, `Suppr` vider, `Ctrl+C`/`Ctrl+V` copier/coller la cellule.

## 8. Grid et Chart mode (fonctions limitées, en développement)

- **Grid** : tableur (colonnes redimensionnables, virtualisation pour les gros ORBAT, filtrage, navigation clavier).
- **Chart** : organigramme de l'unité racine choisie dans le panneau ORBAT ; *Chart settings* (format de page, mise en page, étiquettes, symboles, connecteurs, équipement/personnel affichés) ; **Export chart** en PNG (1×, 2×, 3×) ou SVG (dimensions en mm pour les formats A), page entière ou recadrage avec marge, fond blanc/transparent/personnalisé ; un PNG trop gros est bloqué.
