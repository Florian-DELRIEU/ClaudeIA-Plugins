# Scénario démo « Northern Storm 1985 » — visite guidée des fonctionnalités

Ouverture : https://orbat-mapper.app/scenario/demo-northernstorm85 (aussi sur la page d'accueil, avec *The Falklands War 1982* — `demo-falkland82` — et *Battles of Narvik 1940* — `demo-narvik40`). Ajouté en **octobre 2026**, généré par IA pour **tester et montrer les fonctionnalités** (le scénario le dit lui-même : ordres de bataille illustratifs, non vérifiés historiquement). Fichier source : `public/scenarios/northern-storm-85.json` du dépôt, format `version: "3.7.0"`. Les démos ne sont **pas** disponibles dans la version autonome (fichier HTML unique).

Utilité pour Florian : c'est **l'exemple de référence** à citer ou ouvrir pour montrer comment se présente une fonctionnalité, et le modèle à imiter quand `/orbat-json` produit un scénario temporel. Analyse réalisée le 5 nov. 2026 sur le fichier (144 unités, 684 entrées d'état, 23 événements, 3 calques).

## Contenu

Guerre fictive OTAN–Pacte de Varsovie inspirée de *Red Storm Rising* (Tom Clancy), du 6 au 21 juin 1985 (fuseau `Europe/Berlin`, symbologie **APP-6D**). Quatre milieux : terre, air, mer, sous-marin.
- **NATO** (identité 3, ami) — groupes *Northern Army Group*, *Central Army Group*, *US Reinforcements*, *Air Forces*, *Iceland*, *Atlantic* (flottes, convois, sous-marins).
- **Warsaw Pact** (identité 6, hostile) — *Western Front* (GSFG : 3ᵉ armée de choc, 2ᵉ armée blindée de la Garde, 20ᵉ et 8ᵉ armées de la Garde, 1ʳᵉ armée blindée, 16ᵉ armée aérienne), *Northern Fleet*, *Iceland Operation*.
Trame : alerte le 6, H-heure le 9 à 03 h 30, Islande prise le 9, raids de Backfire sur la flotte, percée jusqu'à la Leine à Alfeld, contre-attaque de la 1st Cavalry Division, débarquement de Marines en Islande le 18, cessez-le-feu le 21.

## Où voir chaque fonctionnalité

| Fonctionnalité | Exemple dans la démo | Où regarder | Champ JSON |
|---|---|---|---|
| **Événements avec localisation** | 23 événements (« H-hour: the Red Army attacks », « Iceland seized »…) ; 19 cadrent des unités, 4 une zone | Onglet *Events*, marqueurs ambre de la timeline, *Next Event* | `events[].where` (`units` ou `geometry`) |
| **Déplacements avec via points** | Division du Jutland vers Lübeck, convois Norfolk → Rotterdam, sous-marins dans les fjords | *Unit track* > *Show unit track* | `state[].via` |
| **Maintien puis départ (Hold here until…)** | 24 entrées, ex. HQ NORTHAG part de Rheindahlen à 18 h et arrive à 22 h le 8 | *Unit state* : « Departs » | `viaStartTime` (ms epoch) |
| **Saut sans interpolation** | 1st Cavalry Division arrivant par air le 10 à 14 h ; Marines débarqués le 18 | Lecture : l'unité apparaît sans glisser | `interpolate: false` |
| **Retrait de la carte** | Navires coulés, unités capturées en Islande (22 entrées) | *Unit state* : « Remove from map » | `location: null` |
| **Statuts d'unité colorés** | *Combat effective* (vert), *Degraded* (ambre), *Combat ineffective* (rouge), *Destroyed* (gris), *Reconstituting* (indigo) | *Settings* > *Unit statuses* ; *Select* > *Unit status* | `settings.statuses`, `state[].status` |
| **Changement de symbole daté** | USS Nimitz endommagé le 9 à 11 h 52, Foch détruit à 16 h, sous-marins coulés (17 entrées) | En-tête « Symbol from <heure> » ; *Select* > *Symbol status* | `state[].sidc` (7ᵉ chiffre 3 = endommagé, 4 = détruit) |
| **Changement de hiérarchie daté** | 18 rattachements : III Corps sous NORTHAG le 10, 7. Panzerdivision sous III Corps le 12, 57 FIS sous RAF 11 Group le 9, survivants du MRAP-B fusionnés dans le MRAP-A | ORBAT qui change avec l'heure ; *Unit changes* | `state[].hierarchy {targetId, placement: "on"}` |
| **Pertes (attrition)** | 121 entrées *diff*, ex. 6. PzGrenDiv −26 Leopard 1A4 le 9 | TO&E/S à différentes heures | `state[].diff` (`onHand` négatif) |
| **Recomplètement** | 1. Panzerdivision remise à 240 Leopard 2A4 le 19 ; Backfire réarmés à 40 Kh-22 | TO&E/S | `state[].update` |
| **Ravitaillement avec classes et unités** | Carburant (Class III, m³), munitions (Class V, t), missiles et torpilles (pcs) | *Settings* > supply ; TO&E/S | `supplyCategories`, `settings.supplyClasses`, `settings.supplyUoMs` |
| **Amplificateurs texte datés** | « Attack », « Delay », « Covering force », « GDP »… ; *Higher formation* « 1CD », « 47 » | Symbole sur la carte, panneau *Map symbol* | `textAmplifiers.additionalInformation` / `higherFormation` |
| **Renforcement / réduction** | « 2nd Tank Battalion (-) », groupe Kirov réduit le 14 | Symbole (+/−) | `reinforcedStatus: "Reduced"` |
| **Range rings groupés** | 6 groupes : *Carrier air*, *Fleet air defence*, *Anti-ship missiles*, *Air cover*, *Maritime patrol*, *Early warning* (masqués au départ) | *Layers* > *Range rings* | `rangeRings[]`, `settings.rangeRingGroups` |
| **Vitesse moyenne** | USS Nimitz 28 nœuds | *Properties* | `properties.averageSpeed` |
| **Mesures de coordination** | Calques *Maritime control measures* (barrière SOSUS GIUK, bastion de la mer de Barents, zones de patrouille de sous-marins, DZ Keflavik) et *Land control measures* (FLOT NORTHAG/CENTAG, limite NORTHAG/CENTAG, flèches d'attaque principales et secondaires, OBJ KEFLAVIK) | *Layers*, *Graphics* | `layerStack[]` `kind: "tacticalGraphic"` |
| **Mesure qui change de forme** | FLOT NORTHAG : 5 tracés successifs du 10 au 19 juin ; flèches d'attaque qui s'allongent | Lecture de la timeline | `state[].patch.controlPoints` |
| **Mesure bornée dans le temps** | Flèches visibles seulement pendant leur offensive ; DZ Keflavik le 9 de 03 h à 12 h | *Layers* + *Show time-hidden items* | `visibleFromT` / `visibleUntilT` |
| **Mesure masquée** | « Soviet submarine operating area » (masquée par défaut) | *Layers* (élément grisé) | `isHidden: true` |
| **Feature géométrique stylée** | Frontière interallemande, ligne rouge en tirets | *Layers* > *Inner German border* | `kind: "geometry"`, `style` |
| **Multi-milieux** | Unités terrestres, escadres aériennes, groupes aéronavals, navires, sous-marins, hélicoptères | Symboles, *Select* > *Main unit icon* | SIDC (symbol sets 10, 01, 30, 35) |
| **Bounding box du scénario** | Atlantique Nord → Barents | *Settings* > map | `settings.boundingBox` |

## Exercices utiles sur la démo

- Ouvrir *Unit changes* (`h`) en vue **Lanes** autour du 14 juin pour voir la contre-attaque d'Alfeld ; glisser un changement pour tester le déplacement dans le temps (à faire sur une copie : *File* > *Duplicate scenario*).
- *Select* > *Unit status* > *Combat ineffective* puis *Narrow* > *Warsaw Pact* → toutes les unités soviétiques hors de combat à l'heure courante.
- Activer *Layers* > *Range rings* > *Anti-ship missiles* et lire le 9 juin vers 11 h : portée des Granit et Kh-22 face au groupe Nimitz.
- *File* > *Export scenario data…* > *ORBAT Mapper* : tester un export pour le camp OTAN avec un **snapshot** du *Western Front*.

⚠️ Toute modification de la démo est locale. *Save scenario* l'enregistre dans le navigateur **sous un nouvel ID** (l'ID `demo-…` n'est jamais réutilisé), donc comme un scénario ordinaire. Rouvrir l'URL de démo recharge le fichier d'origine, en proposant éventuellement de récupérer un brouillon non sauvegardé.
