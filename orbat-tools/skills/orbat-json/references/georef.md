# Géoréférencer une carte historique

Placer des unités relevées sur une carte de bataille (souvent stylisée, pas à
l'échelle partout) sur le fond OSM d'orbat-mapper.app. Outil :
`scripts/georef.py`. Méthode établie sur le scénario Günzburg 1805 (novembre
2026), où un premier calage a mis sept unités du mauvais côté du Danube.

---

## 1. Lire la carte source en pleine résolution

Une image réduite ne permet pas de relever les positions au bataillon près.

- **Obtenir l'original.** Sur Blogger (`blogger.googleusercontent.com`), le
  segment de taille de l'URL (`/s1600/`, `/w1200-h630/`…) se remplace par
  **`/s0/`** pour l'image d'origine : la carte de Günzburg passait de 1 600 à
  3 000 × 3 676 px.
- **Les hébergeurs d'images sont souvent bloqués depuis le terminal** (`curl` refusé
  par le proxy). Ouvrir l'image dans le navigateur (built-in browser), puis
  l'afficher à l'échelle voulue par script :
  ```js
  const img = document.querySelector('img');
  Object.assign(img.style, {width: '3000px', height: 'auto', maxWidth: 'none',
                            maxHeight: 'none', position: 'absolute', left: '0', top: '0'});
  window.scrollTo(x, y);   // puis capture d'écran
  ```
  À 50 % (1 500 px de large), les étiquettes de bataillon se lisent.
- **Convertir une position de capture en pixel de l'image** :
  `pixel = défilement + position_capture × (innerWidth / largeur_capture)`, puis
  diviser par l'échelle d'affichage (0,5 si l'image est affichée à 1 500 px pour
  3 000). Noter le défilement exact (`[scrollX, scrollY]`) à chaque capture : une
  capture prise avant la fin du rendu montre l'ancienne vue.
- Relever chaque unité par **le centre de son trait ou de son drapeau**, jamais par
  son étiquette, et noter de quelle carte vient chaque position.

## 2. Choisir les points d'appui

| À faire | À éviter |
|---|---|
| **Les points de passage** : culées de ponts, gués, carrefours (pont relevé des deux côtés) | Seulement des centres de villes |
| Des points répartis autour de la zone de combat, hors d'un seul axe | Trois villes alignées le long du fleuve |
| Coordonnées réelles lues sur OSM (Nominatim, ou la carte zoomée) | Coordonnées de mémoire |
| Un point d'appui près de chaque zone où une unité colle à un obstacle | Compter sur la régularité d'une carte stylisée |

Pourquoi les ponts : une carte stylisée déforme localement, et le cours actuel d'une
rivière a souvent été rectifié depuis l'époque. Un pont relevé sur la carte et sur
OSM force le calage à respecter la rivière là où les unités la touchent ; les
centres de villes, eux, laissent dériver la berge de 100 à 300 m.

Pourquoi pas une transformation affine sur trois villes : alignées le long d'une
vallée, elles ne contraignent pas l'axe perpendiculaire. À Günzburg, cet essai a
donné des positions décalées de plus de 100 km. `georef.py` utilise une
**similitude** (échelle, rotation, translation : 4 paramètres, stable même avec des
points alignés) et signale tout de même une mauvaise répartition des points.

## 3. Caler et contrôler

```
python3 scripts/georef.py points.json                      # rapport
python3 scripts/georef.py points.json --convertir pix.json --sortie ll.json
```

`points.json` : `{"points": [{"nom": "Pont est, culée sud", "px": [2088, 1998], "ll": [48.464826, 10.284619]}, …]}`.

Le rapport donne :

- **échelle et rotation** de la carte ;
- **répartition des points** (0 = alignés, 1 = bien répartis) — alerte sous 0,15 ;
- **résidus de la similitude seule** : ce que la carte a de déformé (100 à 300 m à
  Günzburg). Ils sont ensuite **corrigés localement** : chaque point d'appui tombe
  exactement sur sa position réelle, les unités voisines suivent sa correction
  (pondération inverse au carré de la distance) ;
- **validation croisée** : chaque point retiré puis prédit par les autres. Le pire
  écart est l'incertitude à annoncer entre deux points d'appui.

Plusieurs cartes de la même bataille (une par phase, échelles différentes) : un
calage par carte, avec les mêmes points réels. Une unité immobile entre deux cartes
sert de point d'appui supplémentaire pour la seconde.

## 4. Vérifier la rive, unité par unité

Le calage ne garantit rien au bord de l'eau. Après conversion :

1. `scripts/snapshot_map.py` : page Leaflet des unités à chaque instant.
2. Zoomer (16-17) sur chaque rivière et chaque pont ; une unité proche de l'eau
   doit être sur la rive que donne la carte source, une unité « sur l'île » entre
   les deux bras.
3. Une unité du mauvais côté se **recale à la main** sur la rive moderne la plus
   proche (coordonnée lue sur la carte OSM), et le recalage est noté en commentaire
   du script de construction et dans le rapport de livraison (bloc « ⚠️ Corrigé »).
