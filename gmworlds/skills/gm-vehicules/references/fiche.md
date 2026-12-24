# Fiche de véhicule

Sommaire : repère · clés · pièces · méthode · variantes et couleurs · vraisemblance

## Repère

- **Millimètres réels.** x = 0 à l'arrière, x croît vers l'avant : le véhicule regarde à droite.
- **y = 0 au sol, les hauteurs sont négatives** : un toit à 2,4 m est à `y = -2400`.
- Tracés SVG en majuscules seulement : `M L H V C S Q Z`.
- Formes abrégées à la place d'un tracé : `["rect", x, y, largeur, hauteur, rayon]` (x, y = coin haut gauche), `["cercle", x, y, r]`, `["poly", [[x, y], …], rayon des angles]`, `["anneau", x, y, r, r intérieur]`.

## Clés

| Clé | Rôle |
|---|---|
| `id`, `nom`, `type`, `epoque`, `nation`, `mots` | identité ; `mots` = mots-clés de recherche |
| `famille` | `chenille`, `roues` ou `artillerie` |
| `longueur`, `largeur`, `hauteur` | hors tout, canon compris, sans antenne ; comparées au dessin |
| `couleurs` | noms → couleur, `camo.…` ou `{"camo": […], "style": "…", "taille": 1}`. `caisse` colore tout ce qui est peint |
| `groupes` | groupes visibles par défaut |
| `profil` | `pieces`, `annotations`, `loupe` `[x, y, rayon]`, `loupe_titre` |
| `coupe` | vue en coupe facultative, voir `coupe.md` |
| `estime` | `true` : mesures lues sur une image, affichées avec « ≈ » |
| `face`, `dessus` | réservés aux futures vues, même structure que `profil` |
| `armes` | bande « Armement », une carte par arme : `{"nom", "calibre" (mm), "nombre", "place", "munition", "reperes": [[x, y]], "groupe"}`. Ne pas répéter l'armement dans `specs` |
| `specs`, `texte` | caractéristiques `[["Masse", "31 t"]]` et 1 ou 2 phrases |
| `variantes` | `{"Nom": {"nom", "type", "groupes", "hauteur", "specs", "texte", "couleurs"}}` ; les `specs` données complètent les autres |
| `habillages` | `{"Nom": {"nation", "couleurs", "texte"}}` : jamais la forme |

`annotations` : `[x, y, "texte", "haut" ou "bas", "groupe facultatif"]`. 4 à 6 par côté, terme technique expliqué entre parenthèses.

## Pièces

Dessinées dans l'ordre, du fond vers l'avant. Trois sortes d'éléments dans `pieces` :

```json
{"id": "equipement.phare", "x": 5210, "y": -1300, "r": 75}
{"groupe": "jupes", "ops": [ … ]}
["p", ["rect", 2030, -1770, 1560, 90, 10], "caisse"]
```

Toute pièce du catalogue accepte `x`, `y`, `angle` (vers le haut), `miroir`, `echelle`. Un train de chenille se règle avec `ar`, `av`, `galets`, `rouleaux` et `guides` ; la chenille se calcule seule.

| Opération | Forme | Usage |
|---|---|---|
| `p` | `["p", tracé, couleur, {"l": lignes, "+l": lignes fines}]` | plaque pleine, contour et biseau automatiques |
| `n` | `["n", tracé, couleur]` | creux, fente, aplat posé |
| `t` | `["t", tracé, diamètre, couleur]` | tube, câble, barre |
| `l` | `["l", tracé, épaisseur, couleur]` | trait ; 0 = fil |
| `v` | `["v", [[x, y], …], rayon, couleur]` | boulons |
| `s`, `e` | `["s", tracé, force]` | voile d'ombre ou d'éclairage, de 0 à 1 |
| `marque` | `["marque", x, y, "texte", hauteur, couleur]` | inscription |
| `embleme` | `["embleme", x, y, rayon, "etoile", couleur]` | emblème de `gm-drapeaux` |

**Préfixe `+` : visible seulement en grand.** Couleurs : `#hex`, nom de `couleurs`, tons de base (`metal`, `sombre`, `chenille`, `caoutchouc`, `verre`, `rouille`, `bronze`, `fer`, `bois`, `toile`, `marquage`) ou `["ton", "caisse", 0.7]` pour une nuance de la peinture (< 1 plus sombre).

## Méthode

1. Poser les cotes : longueur, hauteur, sol, axe des roues, axe du canon.
2. Bas de caisse sombre, puis train de roulement, puis caisse haute et garde-boue qui recouvrent le haut de la chenille.
3. Canon **avant** la tourelle : le masque doit recouvrir sa base.
4. Finir par les équipements, les rivets ou soudures, puis les marquages.
5. Regarder la silhouette : elle doit suffire à reconnaître le véhicule.

## Vraisemblance

- **Toute arme annoncée est dessinée**, et toute arme dessinée a sa carte. Un repère numéroté se pose juste à côté de l'arme, sans la cacher.
- Calibres usuels des mitrailleuses : 7,5 à 7,92 mm (cartouche de fusil), 12,7 mm (lourde) ; le tube dessiné suit `calibre`.
- **Rien ne flotte** : phare, crochet, rétroviseur, pare-chocs et antenne touchent une plaque ou ont leur support.
- Un numéro n'est ni sur une main courante, ni sur un coffre, ni sur un axe de roue.
- Rivets avant 1940 ; soudures et pièces moulées ensuite ; plaques boulonnées et composites après 1980.
- Barbotin (roue dentée motrice) du côté de la transmission ; en face, la poulie de tension, lisse.
- Diamètre d'une roue : 0,9 à 1,2 m pour un camion ou un 8×8, 1,3 à 1,5 m pour un canon hippomobile.
- Le toit d'un char est à 2,2-2,8 m ; un homme (1,78 m) arrive vers le haut de sa caisse.
- Tube : longueur = calibre × 20 à 30 avant 1940, × 40 à 70 ensuite. Le masque laisse au tube la place de monter.
- Un siège est à portée des commandes ; une trappe ne s'ouvre pas dans un viseur ou une mitrailleuse.
- Sur un canon à recul, le tube coulisse au-dessus d'un berceau ; avant 1890, tout l'affût recule.

Il s'agit de dessin extérieur pour des univers de fiction : ni mécanisme interne, ni procédé de fabrication.
