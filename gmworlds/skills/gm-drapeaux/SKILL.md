---
name: gm-drapeaux
description: "Dessine des drapeaux fictifs en PNG et SVG : drapeau national seul (sans cadre), variantes (pavillon civil, de guerre, étendard royal), armoiries simples, et planches légendées pour une nation ou pour tous les États d'un monde. Fonds, formes, proportions et emblèmes combinables, dessinés par script. Déclencher dès que Florian tape /gm-drapeaux (ou /drapeaux, /drapeau), ou demande de créer, dessiner, modifier ou décliner un drapeau, un pavillon, un étendard ou un blason : « fais le drapeau de cette nation », « un drapeau pour chaque État », « une version navale », « remplace l'étoile par une ancre », « ce drapeau est-il lisible ? ». La fiche produite se réutilise dans gm-planche-uniformes. Soldats, uniformes ou planche complète d'une armée → gm-planche-uniformes ; prompt pour un générateur d'images → /prompt-image."
---

# Drapeaux

**Version 1.0.2** (24 déc. 2026) : skill renommé `gm-drapeaux` (avant : `drapeaux`). 1.0.1 : emblèmes ailes, oeil, sablier, cloche.

Un drapeau se décrit dans une **fiche JSON** par nation ; `scripts/drapeaux.py` le dessine. La fiche est la référence de la nation : la garder et la réutiliser, pour que le drapeau reste identique partout.

```bash
python3 scripts/drapeaux.py nation.json -o "Nation.png"                  # drapeau seul, fond transparent (PNG + SVG)
python3 scripts/drapeaux.py nation.json --variante "Pavillon de guerre"  # une variante seule
python3 scripts/drapeaux.py nation.json --tous dossier/                  # chaque drapeau dans son fichier
python3 scripts/drapeaux.py nation.json --planche "Planche.png"          # tous, légendés, sur une page
python3 scripts/drapeaux.py --liste                                      # options, emblèmes et couleurs exacts
python3 scripts/drapeaux.py --catalogue catalogue.png                    # aperçu dessiné
```

`--largeur` règle la taille (1800 px par défaut). Rendu PNG : `rsvg-convert`, sinon `cairosvg` (`pip install cairosvg --break-system-packages`), sinon Chrome.

## Déroulé

1. **Réunir le sens** : histoire, régime, géographie, religion, couleurs déjà fixées. Reprendre les faits du lore tels quels ; inventer le reste et le dire en une ligne. Si la nation est un État d'une carte avec un dossier `moteur/`, lire `moteur/etats/{id}-{slug}.json` (`identite`, `politique.regime`, `culture`, `synthese`) sans jamais y écrire.
2. **Lancer `--liste`**, partir d'un exemple : `exemples/nation_et_variantes.json` ou `exemples/collection.json`.
3. **Écrire la fiche**, générer, traiter les lignes `⚠`.
4. **Regarder le PNG**, y compris réduit à la taille d'un timbre : si l'emblème devient une tache, le simplifier ou l'agrandir.
5. **Livrer** le PNG du drapeau seul par défaut ; la planche si Florian demande des variantes ou plusieurs nations. Donner le sens des couleurs et de l'emblème en une ou deux lignes.

Quand la demande est ouverte (« fais-moi un drapeau pour X »), proposer deux ou trois pistes réellement différentes (fond et emblème, pas seulement les couleurs) sur une planche de collection, puis affiner celle que Florian choisit.

## Fiche

```json
{
  "nom": "Royaume de Valmorène",
  "texte": "Sens des couleurs et de l'emblème (affiché sur la planche).",
  "palette": {"nuit": "#26375e", "aurore": "#d9822b"},
  "drapeau": {
    "ratio": "2:3", "forme": "rectangle",
    "type": "bandes_verticales", "couleurs": ["nuit", "creme", "aurore"], "proportions": [1, 2, 1],
    "emblemes": [{"type": "montagne", "couleur": "nuit", "taille": 0.2, "x": 0.5, "y": 0.5}]
  },
  "variantes": {
    "Pavillon de guerre": {"forme": "queue", "emblemes": [{"type": "ancre", "couleur": "nuit", "taille": 0.3}], "legende": "Marine royale"}
  }
}
```

- **Variante** : seulement ce qui change ; `null` retire une clé du drapeau principal (par exemple `proportions` si le fond change).
- **Collection** : `"drapeaux": [{"nom": "…", "drapeau": {…}, "legende": "…"}]`, avec ou sans drapeau principal.
- **`ratio`** : hauteur:longueur, 2:3 par défaut ; 1:2 allongé, 1:1 carré.
- **`forme`** : rectangle, queue (deux pointes), pennon (triangle), flamme (effilée à deux pointes), dentele.
- **`type`** (fond) : uni, bandes, bandes_verticales, croix, croix_nordique, sautoir, ecartele, diagonale, rayons, gironne, damier. Une troisième couleur borde la croix, le sautoir ou la diagonale.
- **Compléments** : `guindant` (bande côté hampe), `triangle`, `canton` (petit fond avec ses `emblemes`), `bordure`, `epaisseur`, `nombre`.
- **Emblème** : `taille` est une fraction de la hauteur (0,3 = rayon de 30 %). Les suivants se dessinent par-dessus.
  - répété : `"disposition": "cercle"` (ou arc, ligne, colonne), `nombre`, `rayon`, `oriente` ;
  - armoiries : `{"type": "ecu", "champ": {fond}, "charge": {emblème}, "bord": "or"}` ;
  - hors liste : `"chemin": "M…Z"`, tracé SVG dans un cercle de rayon 1 centré sur 0,0.
- **Couleurs** : `#rrggbb`, nom de la palette, ou nom de `--liste`.

## Ce qui fait un bon drapeau

- **Assez simple pour être dessiné de mémoire** : deux ou trois couleurs, un seul emblème fort.
- **Contraste** : alterner clair et sombre. Règle héraldique utile : pas de métal (or, blanc) sur métal, ni de couleur sur couleur. Le script signale seulement les fonds voisins trop proches ; juger l'emblème à l'œil.
- **Chaque élément a une raison** tirée du lore ; sinon l'enlever.
- **Air de famille ou rupture, mais choisis** : d'anciennes colonies ou un même peuple partagent un motif ; des rivaux s'opposent. Dans une collection, deux États sans lien ne doivent pas se confondre de loin.
- **Époque** : croix, écartelés et armoiries avant 1789 ; bandes tricolores ensuite ; engrenage, épi ou étoile pour les régimes ouvriers ; formes nettes pour la science-fiction.

Vérifier que le résultat n'est pas le drapeau d'un pays réel ; le signaler à Florian si c'est proche. Pas de symboles haineux réels.

## Avec les uniformes

Dans la fiche d'une planche d'uniformes : `"drapeau": "nation.json"`, ou `"nation.json#Pavillon de guerre"`. Le skill `gm-planche-uniformes` reprend alors le drapeau, l'étendard porté et la palette.

## Limites

Pas de lion, de griffon ni de personnage détaillé : aplats simples uniquement. Tissu à plat, sans plis ni ombres. Pour ajouter un emblème réutilisable, modifier `gmworlds/commun/dessin/drapeau.py` dans le dépôt (jamais la copie `scripts/dessin/`), puis lancer `python construire.py`.
