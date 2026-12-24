# Vue technique : la coupe

À lire seulement quand Florian demande une vue technique, une coupe ou l'intérieur d'un véhicule. La présentation reste la sortie par défaut.

```bash
python3 scripts/vehicules.py fiche.json --schema technique -o "Char - vue technique.png"
```

Exemple complet : `exemples/char_moyen_1943.json`.

## Clé `coupe`

| Clé | Rôle |
|---|---|
| `pieces` | dessin de la coupe, mêmes éléments et même repère que `profil` |
| `reperes` | `[x, y, "texte", système, "haut" ou "bas"]` ; numérotés seuls, de gauche à droite en haut, puis de droite à gauche en bas |
| `texte` | une phrase : disposition inventée, ce qui n'est pas montré |

Systèmes (une couleur chacun, légende rangée par système) : `equipage`, `armement`, `munitions`, `moteur`, `transmission`, `carburant`, `structure`.

`{"du_profil": ["train.chenille", "canon.char"]}` reprend les pièces du profil dont l'ID commence ainsi : ne pas les recopier.

## Ordre de dessin

1. `du_profil` : chenille ou roues, canon. Puis masque du canon et garde-boue.
2. `coupe.blindage` : **un seul contour** pour la caisse, la tourelle et le tourelleau, pour que l'intérieur communique. `epaisseurs` : une valeur par côté, dans l'ordre des points (avant et masque plus épais, plancher et toit plus minces). Il cache le haut des roues, dont le bas reste visible.
3. Cloison du moteur, plancher.
4. Moteur, ventilateur, boîte, réservoir ; munitions ; culasse, lunette ; sièges ; commandes, radio.
5. `train.barbotin` et `train.poulie` redessinés devant la caisse.

Pièces : `--index interieur`.

## Vraisemblance

- La boîte de vitesses est du côté du barbotin. Moteur à l'arrière et barbotin à l'avant : un `interieur.arbre` traverse la caisse sous la tourelle.
- Rien ne mord sur une paroi, rien ne flotte : siège sur pied ou suspendu (`pied` négatif), radio sur une étagère, obus dans un casier.
- La culasse prolonge exactement le tube ; prévoir derrière elle la place du recul et d'un obus.
- Un siège par homme visible ; assise à 250-450 mm du plancher, 900 mm libres au-dessus. Le tireur a sa lunette et son volant à portée.
- Une sortie d'échappement part du collecteur et traverse la paroi.
- 15 à 25 repères au plus ; chacun touche ce qu'il nomme.
- Dessin d'ambiance pour la fiction : disposition générale seulement, ni cotes internes, ni fonctionnement détaillé.
- Intérieur inconnu (véhicule relevé sur une image) : demander à Florian la place du moteur et l'équipage, ou annoncer que tout est inventé.
