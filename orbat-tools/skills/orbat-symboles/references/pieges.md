# Pièges d'affichage et limites du convertisseur

Lu à la demande par `orbat-symboles/SKILL.md` : symbole personnalisé qui s'affiche mal (aplat, déformation, taille, statut, nom court), pack trop lourd, SVG refusé ou icône mal placée. Détails du rendu dans le code du site : `contraintes-orbat-mapper.md`.

## 1. Pièges connus (vérifiés dans le code d'orbat-mapper)

- **Symbole tout en aplat d'une seule couleur** : une couleur de remplissage personnalisée (camp, groupe ou unité) **repeint toute l'image**. Remède : *Fill color* > **Default** sur le camp (⋮ > **Edit**) et le groupe (⋮ > **Edit group**). Sur l'unité, le réglage *Fill color* du sélecteur est **masqué tant qu'un symbole personnalisé est actif** : passer par l'onglet *Browse* (n'importe quel symbole standard), remettre *Default* dans *Select*, puis revenir à *Custom symbol*. « Default » sur l'unité veut dire « hériter du camp ». Pour garder une couleur de camp tout en excluant ces unités, `/orbat-json` peut écrire `symbolOptions.fillColor: ""` sur chacune d'elles.
- **Image déformée** : le site étire toute image en carré. Le script produit des carrés ; un SVG de symbol.army collé tel quel (250 × 150) serait écrasé.
- **Taille** : les symboles personnalisés s'affichent environ 11 % plus petits que les symboles standard (taille fixe du site, non réglable dans l'interface).
- **Statuts** : endommagé et détruit ne se dessinent pas sur une image. Pour les montrer, il faut une variante de plus (à générer à part).
- **Poids** : environ 2 Ko par variante. Un pack de 4 types complets pèse environ 440 Ko, qui s'ajoutent au scénario s'il est importé en entier. Importer seulement les variantes utiles dans les scénarios qui le justifient.
- **Nom court** : sur la carte, aucun nom court ne s'affichait à côté des unités à symbole personnalisé lors du test du 6 nov. 2026, contrairement aux unités standard. Comportement non expliqué dans le code lu.
- Pack modifié puis ré-enregistré depuis le site : voir la règle de fin de procédure dans `orbat-symboles/SKILL.md` (toujours régénérer avec le script).

## 2. Limites du convertisseur

- Il n'accepte que les SVG de symbol.army (« MSS/MilX-Export to SVG »), exportés en identité **Friend** (cadre rectangulaire). Un autre format est refusé avec un message.
- Il classe les éléments de l'icône en **centraux**, réduits pour tenir dans tous les cadres, et **traversants** (ceux qui touchent les bords gauche ou droit du cadre ami), gardés à l'échelle et coupés à la forme de chaque cadre. Un élément central collé au haut ou au bas du cadre est simplement réduit.
- Une icône très chargée ou dessinée hors du cadre peut demander un ajustement : regarder la planche.
