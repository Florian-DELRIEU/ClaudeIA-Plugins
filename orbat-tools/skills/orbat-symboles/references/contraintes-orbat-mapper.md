# Symboles personnalisés dans orbat-mapper — ce que fait le code

Vérifié le 6 nov. 2026 dans le dépôt `orbat-mapper/orbat-mapper` (commit du 3 nov. 2026) et par un test sur le site. Fichiers lus : `src/types/scenarioModels.ts`, `src/modules/maplibreview/MlMapLogic.vue`, `src/scenariostore/settingsManipulations.ts`, `src/scenariostore/unitManipulations.ts`, `src/components/SymbolPickerModal.vue`, `src/modules/scenarioeditor/AddCustomSymbolForm.vue`, `src/components/ImportOrbatMapperStep.vue`, `user-docs/guide/custom-symbols.md`.

## Format dans le fichier de scénario

```json
"settings": { "customSymbols": [
  { "id": "mss-40k--siege-gun--h-16", "name": "Siege Gun — Ennemi — Bataillon",
    "src": "data:image/svg+xml;base64,…", "sidc": "10061000161303000000", "anchor": [0.5, 0.6042] } ] }
```

- `src` : Data URL (recommandé : l'image voyage avec le scénario) ou URL web (doit autoriser l'accès depuis un autre site, et peut disparaître).
- `sidc` : SIDC standard associé. Il sert au tri (*Select*), aux exports et aux conversions, **pas à l'affichage**.
- `anchor` : point de l'image posé sur la position de l'unité, en fraction de la largeur et de la hauteur. Absent = centre. **Le formulaire *Add custom symbol* ne l'expose pas**, mais l'import le conserve (le symbole est recopié champ par champ).
- Une unité qui utilise un symbole personnalisé a pour `sidc` : `custom1:<sidc standard>:<id du symbole>`. L'identifiant ne doit donc pas contenir de « : ».

## Rendu sur la carte (MlMapLogic.vue)

- L'image est dessinée dans un **carré** de `1,7 × taille de base` : une image non carrée est étirée.
- Si une **couleur de remplissage** s'applique (`symbolOptions.fillColor` fusionné camp → groupe → unité, le plus proche l'emportant), toute la partie non transparente de l'image est **repeinte de cette couleur** (opération `source-atop`). Cette teinte est pensée pour des icônes monochromes ; sur un symbole complet, cadre et icône deviennent un aplat. Le panneau de détails et l'ORBAT ne teintent pas.
- Une couleur vide (`""`) est traitée comme « pas de couleur » ; l'interface ne permet pas de la saisir.
- Le facteur d'échelle propre aux symboles personnalisés (`mapCustomIconScale`, 1 par défaut) n'est pas exposé dans l'interface.

## Pourquoi un carré de 192 et l'ancre [0,5 ; 0,6042]

Dans l'espace de dessin de milsymbol (cadre ami = 25..175 × 50..150, centre en 100,100), l'union des encombrements de toutes les variantes (identités F/H/N/U × échelons 00 à 24, milsymbol 3.0.5) tient dans x 13,5..186,5 et y −16..176. Le carré commun retenu va de x 4 à 196 et de y −16 à 176 (côté 192). Le centre du cadre tombe donc à (0,5 ; 0,6042) du carré, pour toutes les variantes. Conséquence : un cadre personnalisé s'affiche à 170/192 ≈ 0,89 de la taille d'un symbole standard.

## Zone sûre de l'icône

L'icône est réduite (facteur `fit` ≤ 1, autour du centre du cadre) pour que sa boîte englobante respecte |dx| ≤ 44, |dy| ≤ 42 et |dx| + |dy| ≤ 66 (unités milsymbol). C'est ce qui la fait tenir dans le losange ennemi (demi-diagonale 72), le carré neutre (demi-côté 55), le trèfle inconnu et le rectangle ami (demi-hauteur 50). Les épaisseurs de trait sont multipliées par 1/`fit` pour rester comparables à celles de milsymbol. Les éléments **traversants** (qui touchent les bords gauche ou droit du cadre ami) gardent l'échelle 1 et sont coupés à la forme de chaque cadre (`clipPath` sur le tracé milsymbol).

## Import

*File* > *Import data…* > fichier ORBAT Mapper > **Symbols** : liste à cocher, avec une indication des symboles déjà présents. Le même dialogue importe *Statuses*, *Equipment*, *Personnel* et *Supply*. Les clés inconnues à la racine du fichier (ici `symbolPack`) n'empêchent pas l'ouverture (testé le 6 nov. 2026).

## Ce que les symboles personnalisés ne font pas

- Pas de changement de cadre si l'unité change de camp : il faut choisir l'autre variante.
- Pas de statut endommagé ou détruit dessiné, pas de modificateurs ni d'amplificateurs graphiques.
- Export MilX : l'unité part avec son SIDC standard associé, pas avec l'image.
