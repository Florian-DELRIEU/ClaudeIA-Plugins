# Dimension temporelle — comment un scénario évolue dans le temps

C'est la fonction phare du site et la plus riche. Sources : `user-docs/guide/map-edit-mode.md` (Recording, Unit tracks, Timeline), `GLOSSARY.md`, types `src/types/scenarioModels.ts` et `scenarioLayerItems.ts` du dépôt, CHANGELOG oct.-nov. 2026. Les noms de champs JSON sont donnés pour faire le lien avec `/orbat-json` (qui reste seul compétent pour écrire ou modifier un fichier).

## Principe

Une unité a des attributs de base (position initiale, symbole, statut, TO&E) et une liste d'**entrées d'état datées** (`state[]`, onglet *Unit state*). L'appli calcule l'état « projeté » à l'heure courante en appliquant dans l'ordre toutes les entrées antérieures. Une entrée peut ne porter qu'un titre (simple jalon narratif). Les calques, features et mesures de coordination ont le même mécanisme (`state[]` avec un `patch`).

## 1. Enregistrement (bouton Rec)

Trois modes indépendants, réglés dans **Recording Settings** (flèche à droite de Rec) :

| Mode | Défaut | Effet |
|---|---|---|
| **Unit position** | activé | Déplacer une unité crée une entrée à l'heure courante. Désactivé, on **ne peut plus** glisser d'unité sur la carte. |
| **Unit hierarchy** | désactivé | Glisser une unité vers un autre parent (ou réordonner) crée une entrée datée au lieu de modifier la hiérarchie de base. |
| **Feature geometry** | désactivé | Dessiner ou modifier une feature crée une forme datée au lieu de remplacer la forme de base. Aussi dans *Options* de la barre de dessin. |

Clic sur Rec = tout couper ; re-clic = rétablit la dernière configuration. Indicateur rouge + icônes des modes actifs.

**Piège fréquent** : « j'ai déplacé une unité et elle revient à sa place quand je change d'heure » → le déplacement a été enregistré à l'heure courante ; aux heures antérieures l'unité est à son ancienne position. Pour corriger la position **initiale**, passer par *Details* > position initiale, ou se placer avant la première entrée.

## 2. Trajets d'unités (outil Unit track)

*Unit track* > *Show unit track* (trajet des unités sélectionnées) puis *Edit track* :
- `Ctrl/Cmd`+clic = ajouter un **waypoint** (l'heure d'arrivée est calculée depuis la vitesse moyenne de l'unité, à défaut sa vitesse max, à défaut **30 km/h** — d'où l'intérêt de renseigner *Properties*).
- Glisser = déplacer un waypoint ou un **via point** ; glisser la poignée de milieu de segment = insérer un via point ; `Alt`+clic = supprimer (sauf la position initiale) ; clic droit = convertir waypoint ↔ via point. Un simple clic sélectionne le waypoint (`Shift` = ajout) et fait défiler la liste d'états jusqu'à lui (oct. 2026).
- **Hold here until…** (clic droit sur un waypoint, oct. 2026) : l'unité attend sur place jusqu'à l'heure donnée, puis roule plus vite sur l'étape suivante pour arriver **à la même heure qu'avant** (l'attente doit finir avant). Dans *Unit state*, l'heure apparaît comme **Departs** sur le waypoint suivant (cliquable ; aussi *Set departure time…* / *Clear departure time* / *Clear hold*). JSON : `viaStartTime` sur l'entrée d'arrivée (heure de départ ; en millisecondes epoch dans la démo).
- **Via points** = sommets intermédiaires sans heure (`via: [[lon,lat],…]`) ; le mouvement est interpolé le long de la polyligne.
- **Pas d'interpolation** (`interpolate: false`) : l'unité « saute » à la position à l'heure dite au lieu de s'y déplacer progressivement (arrivée par pont aérien, débarquement). Utilisé dans la démo pour la 1st Cavalry Division.
- Une feature linéaire peut être **assignée comme trajet** à une unité (onglet *State* de la feature, ou import GeoJSON/GPX avec association piste↔unité) ; sans horodatage, l'unité la parcourt à sa vitesse moyenne.

## 3. Faire disparaître / réapparaître une unité

| Action (*Unit state* > menu) | Effet | Quand l'utiliser |
|---|---|---|
| **Remove from map** | Retire l'unité de la carte à l'heure courante **et supprime ses déplacements prévus ensuite** (depuis oct. 2026) | Unité détruite, capturée, dissoute |
| **Hide until next move** (ex-*Clear location*) | Retire l'unité à l'heure courante **mais garde ses déplacements suivants** : elle réapparaît au prochain | Embarquement, transit hors carte, unité temporairement invisible |
| **Hide on map** (en-tête du panneau, ORBAT, Select) | Masquage **intemporel**, sauvegardé, exclu des range rings, trajets et exports GeoJSON/KML ; les subordonnés ne sont pas masqués (sauf variante *with subordinates*) | Désencombrer la carte, cacher un camp |

JSON : les deux premières écrivent une entrée avec `location: null` ; le masquage intemporel est `isHidden: true` sur l'unité (aussi possible sur un side, un groupe, une feature, un calque).

## 4. Autres changements datés d'une unité

- **Statut** (`status`) : valeur de la liste *Unit statuses* du scénario (couleur possible). Statut *None* = effacé (bug de perte corrigé en oct. 2026).
- **Changement de symbole** (`sidc` dans l'entrée) : le symbole change à partir de cette heure. Typiquement pour passer en *endommagé* / *détruit* (7ᵉ chiffre du SIDC : 3 = damaged, 4 = destroyed). L'en-tête affiche alors « Symbol from <heure> ».
- **Rotation**, **amplificateurs texte** (ex. *Additional information* = « Attack », « Delay »), **renforcement** (`reinforcedStatus` : Reinforced / Reduced).
- **Changement de hiérarchie** (`hierarchy: {targetId, placement}`) : rattachement temporaire (une division passe sous un autre corps à telle heure). Créé en glissant dans l'ORBAT avec *Unit hierarchy* activé. L'ORBAT affiché suit l'heure courante (« time-varying ORBAT », mars 2026).
- **TO&E dans le temps** (onglet TO&E/S) :
  - **diff** = delta sur la quantité disponible (`onHand`) : pertes (−26 chars) ou réapprovisionnement (+400 t). C'est l'outil pour l'attrition.
  - **update** = remplace la valeur (`onHand: 240`) : réorganisation, recomplètement à un niveau donné.
  - `count` = dotation théorique, `onHand` = disponible. Retirer un élément de TO&E ne supprime plus les entrées *Remove from map* / *None* / titres (correctif oct. 2026).

## 5. Événements du scénario (onglet Events)

- Fil narratif daté (titre, description Markdown). Marqueurs ambre sur la timeline ; boutons *Previous/Next Event* ; clic droit sur la timeline > ajouter un événement à cette heure.
- **Location** (oct. 2026) : choisir des unités, features ou mesures de coordination, ou capturer la vue courante ; sélectionner l'événement **cadre la carte** dessus, en suivant les unités à leur position à l'heure de l'événement. JSON : `where: {type: "units", units: [...]}` ou `{type: "geometry", geometry: …}`.
- L'heure de l'événement s'édite dans le formulaire ; toutes les modifications du formulaire = une seule étape d'undo.

## 6. Éléments de carte bornés dans le temps

- Calques et éléments (features, mesures de coordination) ont *visible from* / *visible until* (`visibleFromT` inclusif, `visibleUntilT` exclusif) : un élément daté à l'heure d'un événement s'affiche quand l'événement est sélectionné (correctif oct. 2026).
- **Forme qui évolue** : une mesure de coordination ou une feature peut avoir des formes datées (`state[].patch.controlPoints` / géométrie). Exemple démo : la FLOT NORTHAG change de tracé cinq fois. Création : *Record feature geometry* activé puis éditer à l'heure voulue ; ou **Paste geometry as state** (coller du GeoJSON, ex. retouché dans QGIS) ; ou **Use geometry from feature** (prendre la forme d'une autre feature du même type, en supprimant éventuellement celle-ci). Pas pour cercles, rectangles ni éléments verrouillés.
- Layers > **Show time-hidden items** pour voir dans la liste les éléments invisibles à l'heure courante.

## 7. Timeline (bas de l'écran)

- Clic = aller à une heure ; glisser = défiler ; molette = zoom ; histogramme ambre = densité de changements ; clic droit : zoom, ajouter un événement, masquer la timeline.
- **Lecture** : Play/Pause (`K`) ; **vitesse en temps de scénario par seconde réelle** (défaut **15 h/s**), `>` / `<` ; *Loop playback* ; *Add marker* / *Clear markers* pour borner une plage de lecture.
- **Unit changes** (bouton *Changes* ou `h`, ou clic sur une barre de l'histogramme) :
  - vue **List** : changements dans l'ordre, ligne de l'heure courante, liens précédent/suivant ;
  - vue **Lanes** : une ligne par unité ou élément ; **glisser un changement pour le déplacer dans le temps** (magnétisme sur les changements voisins, les événements et l'heure courante ; `Alt` = grille de 5 min ; sélection par rectangle) ; affichage des trajets ;
  - filtres par type de changement, nom, *Only in map view* ; fenêtre de ±1 h à ±7 jours ; panneau flottant ou ancré.

## 8. Range rings et vitesses

- Range rings (*Map display* > *Add*) : rayon + unité (km, nmi…), groupe optionnel ; les cercles d'un même groupe fusionnent en une forme. Ils suivent la plage de zoom de visibilité de leur unité. Gestion dans Layers et dans Settings (*Range ring groups*, ex-*Sensor groups*).
- *Properties* : vitesse moyenne et max (utilisées pour calculer les heures d'arrivée des waypoints).
