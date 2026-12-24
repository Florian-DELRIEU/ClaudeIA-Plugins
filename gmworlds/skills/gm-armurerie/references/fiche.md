# Fiche d'arme

Sommaire : repère · clés · pièces · méthode · vraisemblance · contrôle

## Repère

- **Millimètres réels.** x = 0 à l'arrière (plaque de crosse, dos de la glissière, pommeau), x croît vers la bouche ou la pointe.
- **y = 0 sur l'axe du canon** ou de la lame, y croît vers le bas.
- L'arme pointe à droite : on voit son **côté droit** (levier, fenêtre d'éjection, platine visibles).
- Tracés SVG en commandes absolues `M L H V C S Q Z` : les minuscules échappent au contrôle des dimensions.

## Clés

| Clé | Rôle |
|---|---|
| `id`, `nom`, `type`, `epoque` | identité ; `id` = nom du dossier, sans accent ni espace |
| `port` | `longue`, `assaut`, `poing`, `blanche`, `outil`, `hast` : décide des positions possibles |
| `longueur` | sans la baïonnette, en mm ; `baionnette` = ce qu'elle ajoute |
| `prises` | `[x poignée, y poignée, x fût, y fût]` : centre de chaque main. Obligatoire pour `longue` et `assaut` |
| `lame` | armes blanches : `{"trace": contour, "garde": x où finit la garde}`, sert à tailler le fourreau |
| `couleurs` | noms → `#hex`. La fiche n'utilise que ses couleurs, celles de base (`laiton`, `argent`, `noir`…) et `metal`, `poly`, `clair`, `noyer`, `sombre` |
| `groupes` | groupes montrés sur la planche (`["baionnette"]`) ; sur un soldat, ils sont absents sauf demande |
| `hauteur` | `[y haut, y bas]` cadrés ; calculé si absent |
| `annotations` | `[x, y, "texte", "haut" ou "bas"]` ; 4 à 6 par côté, terme technique expliqué entre parenthèses |
| `loupe`, `loupe_titre` | `[x, y, rayon]` du détail agrandi |
| `specs`, `texte` | caractéristiques `[["Type", "…"]]` et 1 ou 2 phrases |
| `porteur` | `{"porte": …}` : mannequin gris ; avec `"uniforme": "exemples/x.json", "soldat": n`, un soldat d'une planche |
| `habillages` | `{"Univers": {"nom", "nation", "epoque", "texte", "couleurs", "porteur"}}` ; ne change ni les pièces, ni la longueur, ni le port |

## Pièces

Dessinées dans l'ordre, du fond vers l'avant. **Préfixe `+` : visible seulement en grand.**

| Opération | Forme | Usage |
|---|---|---|
| `p` | `["p", tracé, couleur, {options}]` | pièce pleine, avec contour et biseau automatique. Un second contour la perce |
| `t` | `["t", tracé, diamètre, couleur]` | tube, câble, pontet, anneau |
| `l` | `["l", tracé, épaisseur, couleur]` | trait ; épaisseur 0 = fil |
| `n` | `["n", tracé, couleur]` | creux, fente, aplat posé sur une pièce |
| `h` | `["h", tracé, couleur, cœur]` | partie lumineuse |
| `v` | `["v", [[x, y], …], rayon, couleur]` | vis |
| `bois` | `["bois", tracé, couleur du bois]` | veines |
| `marque` | `["marque", x, y, "texte", hauteur, couleur]` | gravure |
| groupe | `{"groupe": "baionnette", "ops": […]}` | élément facultatif |

Options : `"l"` lignes toujours visibles, `"+l"` lignes de détail, `"r": [n, dx, dy]` répétition (fentes, ailettes, bobines).

## Méthode

1. Poser les cotes : longueur, détente, culasse, bouche.
2. Dessiner canon, culasse, crosse, garde-main, chargeur en `p` : la silhouette doit déjà suffire.
3. Ajouter pontet, détente, organes de visée.
4. Finir en `+` : vis secondaires, veines, gravures, stries.
5. Une pièce qui fait moins de 6 mm n'a rien à faire sur un soldat : la passer en `+`.

## Vraisemblance

À passer sur chaque arme ; les cinq premières lignes viennent de corrections de Florian.

- **Sens des pièces vues de côté** : un tambour montre sa **tranche** (son axe suit le canon, comme les cartouches), un chargeur plat posé sur le dessus aussi. Seul un barillet de revolver se voit dans sa longueur, avec ses cannelures.
- **Forme d'une crosse en bois : des lignes droites**, pas de courbes en S ni de poignée en goutte (forme refusée par Florian). De l'arrière vers l'avant :
  - la crosse **descend** : la plaque de couche est nettement sous l'axe du canon (dessus à environ 50 mm, pointe à 170-185 mm) ;
  - le dessus est droit et monte à peine, puis fait un **décroché court** (10 à 15 mm) : c'est la place du pouce ;
  - de là, la poignée **remonte tout droit** vers l'arrière de la culasse ;
  - le dessous est droit de la pointe à la poignée. Soit il file jusqu'au pontet (crosse droite : mousquet, levier, barillet), soit il forme un petit **angle net** puis remonte en creux vers le pontet (demi-poignée : fusils et pistolets-mitrailleurs).
- **Poignée** : 40 à 50 mm d'épaisseur, mesurée en travers du bois, soit environ le tiers de la hauteur de la plaque de couche. La culasse s'arrête avant le décroché.
- **Sens de la détente** : son creux regarde la bouche du canon et sa pointe revient vers l'avant, en forme de « ( » puisque l'arme pointe à droite. Le doigt se pose devant et tire vers la crosse. `["t", "M91,20C82,33 82,44 90,54", 5, "clair"]`.
- **Ordre des pièces** : pontet, détente, levier et anneaux de bretelle se placent **en tête de `pieces`** (après la baïonnette), et leurs extrémités remontent d'une dizaine de millimètres sous l'arme. Le bois et la culasse les recouvrent ensuite : sinon, ils ont l'air collés par-dessus. Un levier de sous-garde longe le dessous de la poignée sans mordre sur le bois.
- Aucune vis sous un levier d'armement, aucun anneau dans le pontet.
- Du creux du pouce à la détente : 70 à 100 mm. De la plaque de couche à la détente : 320 à 390 mm.
- Le pontet laisse passer un doigt ganté : 60 à 80 mm de long.
- Une poignée pistolet fait 45 à 55 mm de profondeur et 90 à 110 mm de haut.
- Le chargeur est devant la détente (derrière la poignée pour une arme compacte), et entre dans la culasse.
- Hausse et guidon sont à la même hauteur au-dessus du canon.
- Rien ne flotte : chaque anneau, câble ou lunette touche une pièce.

Il s'agit de dessin extérieur pour des univers de fiction : ni cotes internes, ni mécanisme, ni procédé de fabrication.

## Contrôle

`--verifier` signale les clés inconnues, les opérations mal formées, une longueur qui ne correspond pas au dessin et l'absence de détails `+`. Il ne voit pas la vraisemblance : regarder l'image.
