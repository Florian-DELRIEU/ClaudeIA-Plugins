# Ajouter une pièce à la bibliothèque

## Repère du soldat
Axe du corps x=0, y vers le bas, 1 unité = 1 px. La droite de l'image est la gauche du soldat.

| Repère | y | Demi-largeur |
|---|---|---|
| Bas de coiffe / front | 66-74 | 42 |
| Yeux | 87 | — |
| Menton | 140 | — |
| Base du cou, col | 150-188 | 25 |
| Épaule (bout) | 184 | 104 |
| Aisselle | 235 | 80 |
| Ceinture | 342-364 | 79 |
| Poignet, poing | 398-434, 430-480 | 98 à 140 |
| Bas de vareuse | 500 | 96 |
| Genou | 700 | 12 à 76 |
| Semelle | 970 | 15 à 88 |

## Primitives (`dessin/base.py`)
- `P(chemin, remplissage, épaisseur)` : forme cernée ; `L(chemin, épaisseur, couleur)` : trait ; `O(cx, cy, r, …)` : ellipse.
- Épaisseurs : `T` contour, `D` détail, `F` pli ou couture. S'y tenir, sinon la pièce jure avec les autres.
- `mir(svg)` ajoute le symétrique : ne dessiner que le côté x>0.
- `lis(chemin, couleur, largeur)` : galon liseré ; `poil(…)` : fourrure ou plumes.
- `ctx.c(couleur)` donne le remplissage (motifs compris), `ctx.ton(couleur, 0.6)` une nuance plus sombre pour les plis.
- `o("option", défaut)` lit une option et l'inscrit dans `--liste` ; passer par lui pour chaque réglage.

## Style des armes
« Planche d'arsenal » : silhouette cernée d'un trait net, lignes intérieures fines, aplats mats sans reflet, un ton par matière (`METAL`, `POLY`, `CLAIR`, `NOYER`), arêtes nettes, pontet ouvert, petites pièces distinctes. Des coins trop ronds ou des reflets donnent un air de jouet.

Construire l'arme avec `Pieces(ctx)` (`armes.py`), qui pose d'abord tous les cernes, puis les pièces :
- `a.p(tracé, couleur, lignes…)` : pièce (un second contour dans le tracé la perce) ; `a.tige(tracé, épaisseur, couleur)` : tube, sangle, branche ; `a.l(…)` : trait ; `a.n(…)` : creux ;
- `a.vis((x, y), …)`, `a.pontet(…)`, `a.poignee(…)`, `a.rail(…)`, `a.fentes(…)`, `a.bois(couleur, veines…)` ; finir par `a.svg()`.

Arme blanche : `Lame(ctx, o)` ajoute `a.lame(contour, tranchant, gorge, ombre, arête, garde=, angle=)`. Le contour sert aussi à tailler le fourreau. `a.orne` indique la version ornée : ne changer que les finitions (`a.frise`, `a.rinceau`, `a.lacer`, `a.gemme`), jamais le contour, ce qu'un test vérifie. `a.pendant(x, y, dessin)` : gland qui reste vertical quelle que soit la posture. Une arme à tête lourde s'inscrit dans `BOUCLE` (point du manche tenu par la ceinture).

## Casques
`_coque(ctx, o, contour, évasé, pli, couleur)` (`coiffes.py`) gère camouflage, filet et bord plus clair. De face, un casque se reconnaît à la ligne de son bord : la dessiner avec soin, ajouter l'ombre sur le front et `_jugulaire`. Fourrure et astrakan : `_laine(ctx, points, couleur)`.

## Taille des armes
Un soldat fait 970 unités pour environ 1,78 m : **545 unités par mètre**. Dessiner l'arme, puis régler `ECHELLE` (`armes.py`) pour obtenir sa longueur réelle ; elle s'applique partout, en main, au sol et au fourreau. Si elle a une baïonnette, ajouter sa part à `LAME`.

## Prises de main
Pour les ports à deux mains, renseigner `PRISES` (`armes.py`) : distance depuis la crosse et retrait sous l'axe, pour la poignée puis pour le fût. Une veste dont les manches ne suivent pas `couleur_manches` doit fixer `ctx.bras` (couleur, parement, passepoil, pli), utilisé pour les bras pliés.

## Où brancher
| Pièce | Fichier | Contrat |
|---|---|---|
| Coiffe | `coiffes.py` | fonction `(ctx, o)` → `(svg derrière la tête, svg devant, y du sommet)`, nom ajouté à `COIFFES` |
| Arme | `armes.py` | fonction `(ctx, o)` → `(svg, longueur, catégorie)`, horizontale, crosse à x=0, bouche vers +x ; nom dans `ARMES`, dépassement sous l'axe dans `DESSOUS`. Catégories : longue, assaut, poing, blanche, hast |
| Veste | `corps.py`, `veste()` | nouvelle branche + nom dans `VESTES`. Passer par `ferme(…)`, `poch(…)` et `torse(…)` pour que les éléments puissent la modifier, et l'ajouter à `COMPOSABLES` (`elements.py`) |
| Élément de veste (col, manche, poignet, fermeture, poche, bas) ou bas de pantalon | `elements.py` | nom ajouté à la liste (`COLS`, `MANCHES`…) et branche dans la fonction du même nom. Manche ou poignet : prévoir aussi le bras plié (`avant_bras`, `haut_bras`). Bas : renvoyer `d`, `y` (ourlet), `yc` (bas du devant) |
| Équipement | `corps.py`, `equip()` | liste de `(z, svg)` + nom dans `EQUIP`. z<0 derrière le corps, 0-9 entre manches et buste, 10+ devant (cuirasse 12, bretelles 22, ceinturon 30, cartouchières 32) |
| Insigne | `corps.py`, `insigne()` | idem + nom dans `INSIGNES` |
| Emblème | `gmworlds/commun/dessin/drapeau.py`, `EMBLEMES` | tracé dans un cercle de rayon 1, sans contour ; profite aussi au skill `gm-drapeaux` |

`scripts/dessin/` est une **copie** : ne jamais l'éditer ici. Modifier `gmworlds/commun/dessin/` dans le dépôt, puis lancer `python construire.py`.

**Puis sa fiche d'identité** dans `catalogue/pieces.json` : voir `catalogue.md`. Sans elle, la pièce est introuvable et `--verifier` échoue.

**Une veste sans élément demandé garde son dessin** : après toute retouche de `veste()`, comparer les planches d'`exemples/` avant et après.

Contrôle : `--verifier`, `--apercu <ID>`, puis une planche avec la pièce sur un drap clair et un drap sombre.

## Vraisemblance des armes (remarques de Florian)

- **Crosse en bois** : toujours passer par `_crosse(talon, pointe, nez, creux, haut, bas, coin)` et `_plaque(…)` (`armes.py`). Lignes droites, crosse qui descend, décroché court pour le pouce, poignée qui remonte droit vers la culasse ; `coin` ajoute l'angle net d'une demi-poignée. Pas de courbe en S. Épaisseur à la poignée : 40 à 50 mm réels, soit 20 à 24 unités une fois l'échelle appliquée.
- **Pontet et détente** : `a.pontet(…)` ou, pour un pontet spécial, `a.sous(…)` et `a.detente(x, y, h)`. Ils se dessinent sous le bois et la culasse, et la détente a toujours son creux vers la bouche (à droite).
- **Tambour** : de côté, on voit sa tranche, jamais le disque.
- Liste complète dans `../gm-armurerie/references/fiche.md`.
