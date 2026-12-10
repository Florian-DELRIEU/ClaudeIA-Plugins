---
name: orbat-symboles
metadata:
  version: "0.1"
description: "Crée et maintient des packs de symboles personnalisés pour orbat-mapper.app, un fichier JSON par univers (ex. mss_40k), importables à la carte dans n'importe quel scénario. Convertit un symbole exporté de symbol.army (SVG) en variantes pour chaque camp (ami, ennemi, neutre, inconnu) et chaque échelon, avec cadres et marques d'échelon standard. Déclencher dès que Florian tape /orbat-symboles, fournit un SVG de symbol.army, ou demande d'ajouter, retirer, régénérer ou importer un symbole personnalisé ou un pack de symboles (« ajoute ce symbole au pack 40k », « crée un pack pour mon univers X », « mon symbole personnalisé s'affiche mal »). Ne couvre pas le choix d'un symbole standard (c'est /orbat-json) ni le reste de l'interface du site (/orbat-app)."
---

# orbat-symboles — packs de symboles personnalisés par univers

## Principe

Dans orbat-mapper, un symbole personnalisé est une **image figée** : le site ne dessine ni le cadre du camp, ni la marque d'échelon, ni la couleur d'identité par-dessus. Pour qu'une icône serve à tous les camps et tous les échelons, il faut une image par combinaison.

Ce skill les génère automatiquement à partir **d'un seul SVG** exporté de symbol.army :
- cadres et marques d'échelon dessinés par **milsymbol 3.0.5**, la bibliothèque du site, donc identiques aux symboles standard ;
- icône extraite du SVG et replacée dans chaque cadre ;
- 4 camps × 13 échelons = **52 variantes par type**, avec un SIDC cohérent (identité, échelon, entité standard la plus proche) pour le tri et les exports.

Un **pack** = un fichier de scénario ORBAT Mapper par univers (`mss_40k.json`, `mss_fantasy.json`…). Florian l'ajoute aux scénarios qui en ont besoin par *File* > *Import data…* > *Symbols*. Le pack contient aussi les SVG sources (clé `symbolPack`), ce qui permet de le régénérer ou de le compléter plus tard.

Détails techniques vérifiés dans le code du site (rendu, ancre, teinte, échelle) : `references/contraintes-orbat-mapper.md`. Réglages d'export de symbol.army : `references/symbol-army.md`.

## Prérequis (une fois par session)

```bash
W=<dossier de travail>                      # ex. /home/claude/packs
npm install --prefix $W milsymbol@3.0.5 --silent
export NODE_PATH=$W/node_modules:$NODE_PATH:/opt/npm-tools/node_modules   # Playwright est préinstallé là
S=<dossier du skill>/scripts                # symbol_pack.js, check_pack.py
```

`NODE_PATH` doit **ajouter** les chemins, pas remplacer la valeur existante, sinon Playwright n'est plus trouvé. Garder **milsymbol 3.0.5** : une autre version peut décaler les cadres par rapport à ceux du site.

## Procédure

### 1. Récupérer le pack existant

Les packs vivent chez Florian, pas dans le skill. Pour compléter un pack existant, **demander le fichier** `<univers>.json` (il contient les sources). Sans lui, repartir d'un pack vide ferait perdre les types déjà présents : le dire avant de continuer. Un pack absent est créé au premier `add`.

### 2. Choisir l'entité standard la plus proche, pour chaque symbole

Le SIDC associé sert au tri (onglet *Select*), aux exports et aux échanges avec d'autres outils, pas à l'affichage. Utiliser `skills/orbat-json/scripts/sidc_lookup.py` (`"<terme>"` ou `--code NNNNNN --set 10`). Annoncer le choix à Florian comme une proposition qu'il peut corriger. Exemples : infanterie mécanisée `121102`, blindés `120500`, artillerie de campagne `130300`.

Si un symbole **standard** 2525D/APP-6D suffit (icône et modificateurs), le dire : il gère nativement couleurs, échelons et statuts (endommagé, détruit), ce qu'aucune image ne fait.

### 3. Générer

```bash
node $S/symbol_pack.js add <univers>.json <symbole>.svg --name "Nom affiché" --entity 121102 [--set 10]
     [--identities F,H,N,U] [--echelons all|00,14,15,16] [--slug nom-court] [--direct]
node $S/symbol_pack.js list <univers>.json
node $S/symbol_pack.js remove <univers>.json <slug>
node $S/symbol_pack.js rebuild <univers>.json        # après une mise à jour du script
node $S/symbol_pack.js sheet <univers>.json <planche>.png
python3 $S/check_pack.py <univers>.json
```

- `--name` : nom affiché dans le sélecteur ; il garde la langue choisie par Florian (pour 40K, les noms anglais de ses fichiers).
- Un `add` avec un slug déjà présent **remplace** ce type.
- `--direct` ajoute aussi le symbole d'origine, mis au carré (ami, sans échelon).
- Pour alléger un gros pack, limiter les camps (`F,H`) ou les échelons utiles.

### 4. Contrôler (obligatoire avant livraison)

1. `check_pack.py` : 0 erreur.
2. **Regarder la planche** (`sheet`, puis lire le PNG). Elle reproduit le rendu de la carte (carré de 1,7 × la taille de base, croix rouge = point de position). Vérifier que l'icône est lisible et entière dans le losange ennemi, que la ligne qui traverse le cadre est bien coupée à sa forme, et que les marques d'échelon sont complètes.
3. Le script affiche `fit` par type : la réduction appliquée à l'icône pour tenir dans tous les cadres. En dessous de 0,6, l'icône devient petite : proposer à Florian de la simplifier ou de la resserrer sur symbol.army.

### 5. Livrer

Envoyer le `<univers>.json` (le fichier à importer et à conserver) et la planche PNG. Rappeler la procédure d'import :

1. Dans le scénario : *File* > *Import data…* > *Local file* > le pack > **Symbols**, cocher tout ou une partie, puis importer.
2. Sur une unité : clic sur son symbole dans le panneau de détails > onglet **Custom symbol** > la variante voulue > **Select symbol**.

Le pack peut aussi s'ouvrir directement comme un scénario (*Load scenario…*) : le camp « Aperçu » montre un ami et un ennemi par type.

## Pièges connus (vérifiés dans le code d'orbat-mapper)

- **Symbole tout en aplat d'une seule couleur** : une couleur de remplissage personnalisée (camp, groupe ou unité) **repeint toute l'image**. Remède : *Fill color* > **Default** sur le camp (⋮ > **Edit**) et le groupe (⋮ > **Edit group**). Sur l'unité, le réglage *Fill color* du sélecteur est **masqué tant qu'un symbole personnalisé est actif** : passer par l'onglet *Browse* (n'importe quel symbole standard), remettre *Default* dans *Select*, puis revenir à *Custom symbol*. « Default » sur l'unité veut dire « hériter du camp ». Pour garder une couleur de camp tout en excluant ces unités, `/orbat-json` peut écrire `symbolOptions.fillColor: ""` sur chacune d'elles.
- **Image déformée** : le site étire toute image en carré. Le script produit des carrés ; un SVG de symbol.army collé tel quel (250 × 150) serait écrasé.
- **Taille** : les symboles personnalisés s'affichent environ 11 % plus petits que les symboles standard (taille fixe du site, non réglable dans l'interface).
- **Statuts** : endommagé et détruit ne se dessinent pas sur une image. Pour les montrer, il faut une variante de plus (à générer à part).
- **Poids** : environ 2 Ko par variante. Un pack de 4 types complets pèse environ 440 Ko, qui s'ajoutent au scénario s'il est importé en entier. Importer seulement les variantes utiles dans les scénarios qui le justifient.
- **Nom court** : sur la carte, aucun nom court ne s'affichait à côté des unités à symbole personnalisé lors du test du 6 nov. 2026, contrairement aux unités standard. Comportement non expliqué dans le code lu.
- Ne pas modifier le pack dans orbat-mapper puis le ré-enregistrer depuis le site : la clé `symbolPack` (sources) risque de ne pas survivre. Toujours le régénérer avec le script.

## Limites du convertisseur

- Il n'accepte que les SVG de symbol.army (« MSS/MilX-Export to SVG »), exportés en identité **Friend** (cadre rectangulaire). Un autre format est refusé avec un message.
- Il classe les éléments de l'icône en **centraux**, réduits pour tenir dans tous les cadres, et **traversants** (ceux qui touchent les bords gauche ou droit du cadre ami), gardés à l'échelle et coupés à la forme de chaque cadre. Un élément central collé au haut ou au bas du cadre est simplement réduit.
- Une icône très chargée ou dessinée hors du cadre peut demander un ajustement : regarder la planche.
