# Annotations : paramètres détaillés et pièges

Texte complet des parties du SKILL.md de `azgaars-annotations` qui ne servent pas à chaque édition. Lire la section utile (outil Read avec `offset` et `limit`).

## 1. Apparence d'un marqueur

`set_marker_appearance(id, size=1-500, px=1-50, dx=0-100, dy=0-100, pin=…, fill="#…", stroke="#…", iconFill="#…", iconStroke="#…")` ; `null` rend la valeur par défaut. Épingles : bubble, pin, square, squarish, diamond, hex, hexy, shieldy, shield, pentagon, heptagon, circle, no.

## 2. Calques

Noms des calques : ceux de `block:layers` (`order`), par exemple `states`, `borders`, `routes`, `rivers`, `labels`, `markers`, `military`, `zones`, `journeys`, `rulers`, `goods`, `markets`. Les calques permanents (ocean, landmass, coastline, fogging, debug, legend) sont toujours affichés et ne s'enregistrent pas.

## 3. Pièges

- Les marqueurs, zones et voyages se désignent par leur numéro `i`, qui n'est pas leur rang dans la liste.
- Un marqueur déplacé prend la position arrondie au dixième, comme dans FMG.
- Les notes sont du HTML simple (p, strong, em, a, ul, li, img…) : pas de script, ni d'attribut d'événement. Pour rédiger ou mettre en page une note (titres, tableaux, couleurs, images), passe à `azgaars-note`.
- Sur une ancienne carte remise au format par FMG, une position empruntée à une ville peut être légèrement décalée (voir `references/constats.md`) : préfère un marqueur existant comme destination.
- Noms, libellés et autres textes (hors notes) : `<`, `>`, `"` et les entités HTML (`&lt;`…) sont refusés, car FMG les insère tels quels dans le HTML de ses éditeurs ; propose une autre graphie (l'apostrophe et `&` seul passent).
