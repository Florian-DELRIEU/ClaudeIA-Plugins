# Lecture détaillée : analyse, comparaison, diagnostic, limites, pièges

Texte complet des sections du SKILL.md de `azgaars-lire` qui ne servent pas à chaque lecture. Lire seulement la section utile (outil Read avec `offset` et `limit`).

## 1. Analyse stratégique (`snapshot`)

`snapshot` rend, pour chaque état vivant : population, puissance militaire, effectif, nombre de régiments, indice d'industrie, alerte, agressivité, stabilité, trésor et finances, biomes, cultures et religions dominantes, relief approché, ports. Il rend aussi la matrice diplomatique et les guerres en cours.

- La diplomatie de la carte (le **statut diplomatique**) et les guerres viennent directement de la carte : ce sont des **faits**. Les relations et les attitudes entre États ne sont pas dans la carte : voir la section « Banque du monde » du SKILL.md. Pour l'histoire d'une guerre (date de début, coalitions, batailles livrées et leurs vainqueurs), lis `fmg_extract.py CARTE events --state N`. Les guerres d'une carte neuve et les guerres passées sont un **échantillon généré** par FMG, marqué `generated` : présente-les comme l'histoire de la carte, pas comme le travail de Florian.
- Puissance, industrie, agressivité et stabilité sont des **indices calculés** par le plugin à partir de la carte, pas des valeurs de FMG. Présente-les comme des estimations, avec leur base (« d'après la taille de l'armée et le nombre de guerres… »).
- Le relief est **approché** : la géométrie des cellules n'est pas dans le fichier.

## 2. Comparer deux cartes (`fmg_diff.py`)

Si Florian compare deux cartes pour savoir quelles notes ne sont plus à jour, c'est `azgaars-maj` (constats par note, changelog à valider).

- Donne d'abord la liste des blocs différents, puis le détail utile.
- Les blocs **0** (en-tête : la date change à chaque sauvegarde) et **5** (SVG, que FMG ne relit pas) changent presque toujours : signale-les comme du bruit.
- Lis la **catégorie** affichée de chaque bloc : un bloc « dérivé » qui change veut dire que FMG a recalculé quelque chose (régénération de l'économie, des marchés…), pas que Florian l'a modifié à la main.
- Une ancienne carte (depuis la 1.108) est convertie en mémoire avant la comparaison, et l'outil le dit : une différence peut alors venir du changement de version (biomes, climats, histoire), pas d'une modification de Florian. Pour une comparaison nette, compare deux cartes de la même version.

## 3. Diagnostic (`fmg_check.py`)

- **ERREUR** : la carte risque de mal se charger, ou FMG la modifierait au chargement. Propose `azgaars-reparer` s'il est installé.
- Code de sortie : 0 aucune erreur, 1 erreur, 2 fichier illisible, 3 carte d'une version plus ancienne (lecture seule ; ses défauts sont alors de simples avertissements).
- **Avertissement** : une incohérence que FMG tolère. Beaucoup de cartes sorties de FMG en portent déjà : ce n'est pas alarmant en soi.
- Certaines règles de FMG demandent la géométrie des cellules (positions, voisinages) : l'outil les annonce comme non vérifiables ici. Le contrôle final se fait en ouvrant la carte dans FMG.

## 4. Ce que le fichier ne permet pas de savoir

Dis-le franchement plutôt que de deviner :
- **Quelle cellule contient un point** `(x, y)`, quels sont ses voisins, sa hauteur exacte : FMG reconstruit la géométrie au chargement, elle n'est pas sauvegardée.
- **Ce que montre le dessin** (bloc SVG) : il n'est jamais relu par FMG et peut être périmé.
- **L'historique** des modifications : le fichier n'en garde aucune trace. Seule la comparaison de deux sauvegardes le montre.

## 5. Unités : détails

- **Population** : en habitants. La carte stocke des points ; habitants = points × `units.population.scale` (1 000 sur une carte neuve, parfois 10 000 sur une ancienne) × taux d'urbanisation pour les villes. `fmg_info.py` affiche l'échelle.
- **Effectifs militaires** : en hommes. Les régiments sont stockés en points de population depuis FMG 1.157.
- **Population d'un état** : elle vient des statistiques que FMG range dans l'état (`rural`, `urban`). Après une modification faite dans FMG sans nouveau calcul, elle peut différer légèrement de la somme des cellules et des villes.
- **Coordonnées** : `x` et `y` en pixels de la carte (origine en haut à gauche, `y` vers le bas). « Au nord » veut dire `y` plus petit.

## 6. Pièges

- Une entité supprimée reste dans son tableau avec `removed: true` : les outils l'écartent. L'élément 0 des tableaux (état « Neutres », ville vide…) est réservé et sa forme varie selon la carte : ne compte jamais dessus.
- Les numéros `i` ne sont pas des rangs : ne les renumérote pas dans la réponse.
- Les notes sont du HTML : rends-en le texte, sans balises.
- Les noms peuvent contenir des caractères rares ; les outils forcent une sortie UTF-8, ne change pas l'encodage de la console.
