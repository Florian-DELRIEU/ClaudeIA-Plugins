# Vue générale : profil, face et dessus

À lire quand Florian demande la vue générale, la face ou le dessus. Les neuf exemples les contiennent : partir du plus proche.

```bash
python3 scripts/vehicules.py fiche.json --schema generale -o "Char - vue generale.png"
```

La planche aligne le profil, la face et le dessus à la même échelle, avec les cotes et un homme. `--variante` et `--habillage` s'appliquent aux trois vues.

## Repères

| Vue | x | y |
|---|---|---|
| `face` (vu de l'avant) | largeur, 0 au milieu | hauteurs négatives, 0 au sol, **comme le profil** |
| `dessus` (avant à droite) | longueur, **mêmes x que le profil** | largeur, 0 au milieu |

**Côtés** : le profil montre le flanc droit du véhicule. Ce flanc est **en bas** (y positif) sur le dessus et **à gauche** (x négatif) sur la face. Une trappe du côté gauche du véhicule est donc en haut sur le dessus et à droite sur la face.

## Écriture

- `"face": {"pieces": […]}`, `"dessus": {"pieces": […]}` ; mêmes éléments que `profil`, plus `{"symetrie": [ … ]}` qui dessine aussi l'autre côté.
- Reprendre les **mêmes groupes** que le profil (jupes, bâche, tourelle…), sinon une variante serait fausse sous un angle.
- Pièces dédiées : `--apercu vue.` (chenille, pneu, roue à rayons, bouche, phare, tourelleau, trappe, antenne). Les canons, mitrailleuses, grilles, câbles et outils du catalogue servent aussi vus de dessus.
- Plaques inclinées vues de dessus : le bas de la plaque en teinte plus sombre `["ton", "caisse", 0.88]`, le toit par-dessus en teinte normale, et une ligne fine à chaque arête.

## Ordre de dessin

- **Face**, du plus loin au plus près : chargement et arrière, chenilles ou roues, caisse, tourelle, masque, bouche du canon.
- **Dessus**, de bas en haut : roulement, garde-boue, caisse, toit, tourelle, canon, trappes.

## Vraisemblance

- `--verifier` compare largeur, hauteur et longueur des vues avec la fiche (rétroviseurs compris : les garder dans le gabarit).
- Un même objet est au même x (dessus) ou à la même hauteur (face) que sur le profil.
- La bouche du canon est à la hauteur du bout du tube, pas de son pied, si le canon est pointé vers le haut.
- La voie (écart entre les roues) fait 1,5 m environ pour un canon hippomobile, 1,8 à 2,1 m pour un camion, 2 à 2,8 m entre les milieux de chenilles d'un char.
