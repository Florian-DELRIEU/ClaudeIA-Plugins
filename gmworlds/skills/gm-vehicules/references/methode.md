# Méthode : dessiner un véhicule, du cadrage au plan

À lire avant de dessiner un nouveau véhicule, inventé ou relevé sur une image. Clés et opérations : `fiche.md`.

Sommaire : cotes · couches · caisse et tourelle · gabarit · relevé sur image · passer aux autres vues · relecture

## 1. Poser les cotes avant de tracer

Écrire ces nombres d'abord ; tout le reste s'y accroche.

1. **Longueur de caisse** (sans le canon) et **hauteur du toit**.
2. **Roulement** : diamètre des galets ou des roues, premier et dernier axe, nombre. L'axe est à un rayon du sol, plus l'épaisseur de la chenille.
3. **Garde au sol** (400 à 500 mm pour un char) et **ligne de garde-boue**, juste au-dessus de la chenille.
4. **Axe du canon** : hauteur, point de sortie, calibre, longueur de tube.
5. **Tourelle** : centre et largeur de l'anneau, posé sur le toit de caisse.

Régler la silhouette avec ces seules cotes (`--vue silhouette`) avant tout détail. Si elle ne se reconnaît pas, changer les proportions, pas les accessoires.

## 2. Empiler les couches

Ce qui est écrit après recouvre ce qui est écrit avant. L'ordre crée la profondeur :

| Ordre | Couche | Teinte |
|---|---|---|
| 1 | bas de caisse, derrière les roues | `["ton", "caisse", 0.55]` à `0.65` |
| 2 | train de roulement (catalogue) | celle de la pièce |
| 3 | caisse haute | `caisse` |
| 4 | ombre sous le garde-boue (`s`, 0,2), puis garde-boue | `caisse` |
| 5 | canon et mitrailleuses (catalogue) | celle de la pièce |
| 6 | anneau de tourelle, masque du canon | ton `0.7`, puis `0.88` |
| 7 | tourelle, qui couvre l'anneau et le pied du masque | `caisse` |
| 8 | éclairage du toit (`e`, 0,1) | voile |
| 9 | équipements, rivets ou soudures, marquages | selon la pièce |

Sans tourelle (casemate) : canon et masque d'abord, puis la caisse haute par-dessus.

## 3. Dessiner la caisse et la tourelle

- Un `poly` par **plaque visible**, points dans le sens horaire depuis l'arrière bas. 6 à 10 points suffisent.
- Une face qui fuit vers le haut ou le bas change de teinte : `0.85` à `0.9` vers le bas, `1.08` à `1.12` vers le ciel. C'est ce qui donne le volume, pas les traits.
- `l` marque une arête ou un joint de plaque, `+l` un pli secondaire. Une ligne va d'un bord à l'autre ; elle ne s'arrête pas au milieu d'une plaque.
- Arrondi du `poly` : 0 à 20 pour de la tôle soudée ou rivetée, 50 à 90 pour une pièce moulée.
- Angle aigu : couper la pointe en deux points, sinon le contour dépasse.
- Détail visible de loin : sans préfixe. Boulon, poignée, fente fine : préfixe `+`.
- Mettre ce qui peut disparaître dans un `groupe` dès le départ : les variantes ne coûtent alors presque rien.

## 4. Gabarit de départ

Un char complet en douze éléments. Changer les cotes, puis ajouter les détails.

```json
{
  "id": "gabarit", "nom": "Char d'essai", "type": "char", "famille": "chenille", "epoque": "1940",
  "longueur": 5560, "largeur": 2700, "hauteur": 2400,
  "couleurs": {"caisse": "#5d6640"},
  "groupes": [],
  "profil": {
    "pieces": [
      ["p", ["poly", [[300, -560], [800, -430], [4300, -430], [4800, -700], [4600, -1100], [350, -1100]], 0], ["ton", "caisse", 0.6]],
      {"id": "train.chenille.grands-galets", "ar": [480, -640, 280], "av": [4680, -690, 250], "galets": [5, 1180, 3980, 340], "moteur": "ar"},
      ["p", ["poly", [[220, -1120], [420, -1560], [3700, -1560], [4830, -1000], [4600, -1120]], 15], "caisse", {"l": "M1500,-1555V-1125"}],
      ["s", ["rect", 220, -1160, 4240, 45], 0.2],
      ["p", ["poly", [[80, -1040], [130, -1130], [4620, -1130], [4980, -930], [4930, -880], [4590, -1070], [160, -1070]], 0], "caisse"],
      {"id": "canon.char.lisse", "x": 3400, "y": -1880, "longueur": 2150, "calibre": 60},
      ["p", ["rect", 1750, -1620, 1400, 80, 10], ["ton", "caisse", 0.7]],
      ["p", ["poly", [[3000, -2060], [3380, -1990], [3440, -1880], [3380, -1770], [3000, -1700]], 30], ["ton", "caisse", 0.88]],
      ["p", ["poly", [[1480, -1960], [1640, -2160], [2900, -2160], [3180, -1980], [3080, -1610], [1780, -1610]], 40], "caisse"],
      ["e", ["poly", [[1660, -2150], [2890, -2150], [3040, -2050], [1590, -2060]], 20], 0.1],
      {"id": "equipement.tourelleau", "x": 2150, "y": -2150, "w": 620, "h": 210},
      {"id": "equipement.phare", "x": 4350, "y": -1300, "r": 70}
    ],
    "annotations": [[2300, -1900, "Tourelle", "haut"], [480, -640, "Barbotin (roue motrice)", "bas"]]
  },
  "armes": [{"nom": "canon de char", "calibre": 60, "nombre": 1, "place": "tourelle", "reperes": [[5000, -2060]]}],
  "specs": [["Masse", "18 t"]],
  "texte": "Gabarit de départ."
}
```

Blindé à roues : remplacer le train par des `roue.…` au même axe et creuser des passages de roue sombres dans la caisse. Canon tracté : roue, essieu, affût et flèche, puis le tube, et la roue proche en dernier.

## 5. Relever un véhicule sur une image

1. **Éclaircir et agrandir** chaque zone : roulement, avant, toit, arme. Un seul coup d'œil à l'image entière ne suffit pas.
2. **Inventorier** ce qui se voit, de l'avant à l'arrière. Classer : vu, deviné, caché.
3. **Trouver l'angle** : une roue est ronde. Si elle paraît en ovale, largeur ÷ hauteur de l'ovale donne le raccourci ; diviser par ce rapport les longueurs lues le long du flanc.
4. **Trouver l'échelle** avec un objet de taille connue : homme 1,75 m, trappe 0,5 à 0,6 m, galet 0,6 à 0,8 m. Comparer deux objets ; s'ils se contredisent, prendre le plus sûr et le dire.
5. **Mesurer au plus près** : la perspective grossit ce qui est proche. Utiliser le galet voisin comme règle, plutôt qu'une seule échelle pour toute l'image.
6. **Compter les éléments répétés** (galets, boulons, tubes) au lieu de les estimer.
7. **Calibre** : diamètre du tube à la bouche, comparé au galet, puis moins l'épaisseur des parois (le tube fait environ 1,4 à 1,6 fois le calibre). C'est une fourchette, pas une valeur.
8. Mettre `"estime": true`. À la livraison : ce qui est **estimé**, ce qui est **supposé** parce que caché, et les questions à Florian.

Garder ce qui fait reconnaître le véhicule : silhouette, forme des plaques, motif du camouflage, marquages. Simplifier le reste.

## 6. Passer aux autres vues

Le profil est la référence ; les autres vues en reprennent les cotes.

- **Dessus** : reporter chaque x du profil, puis choisir les largeurs. **Face** : reporter chaque hauteur, puis reprendre les largeurs du dessus.
- Une plaque inclinée sur le profil devient une **bande** sur le dessus et la face : sa largeur est l'écart entre ses deux arêtes. Une plaque verticale y devient un trait.
- Détail : `vues.md`. Pour la vue technique, le contour de caisse et de tourelle du profil devient la paroi coupée : `coupe.md`.

## 7. Relire l'image

Regarder le PNG entier, puis agrandir l'avant, la tourelle et le roulement.

- La silhouette se reconnaît sans les couleurs.
- Rien ne flotte, rien ne traverse, aucun trait ne sort d'une plaque.
- Le pied du canon est caché par le masque, celui de la tourelle repose sur la caisse.
- Un étranger au sujet saurait dire où est l'avant.
- Chaque annotation touche ce qu'elle nomme.

Corriger dans la fiche, régénérer, regarder encore. Deux ou trois passages sont normaux.
