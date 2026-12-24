---
name: jdr-ficheperso
description: "Construit les statistiques d'un personnage de JDR, quel que soit le jeu : attributs, stats dérivées calculées par moyenne pondérée, affinités positives ou négatives, bonus et malus fixes. Déclencher pour /jdr-ficheperso (ex /gm-ficheperso), « crée une fiche de personnage », « fais la fiche de stats de X », « calcule ses stats », « définis les statistiques du jeu », « comment construire cette stat ? », ajouter ou équilibrer une stat ou une affinité, faire progresser un personnage après une mission, adapter la méthode à un univers ; santé détaillée du personnage (module optionnel : /sante, capacités, blessures localisées, saignement, maladies, substances, humeur…). Caractère et façon de parler → jdr-caractere ; sauvegarde → jdr-memoire ; PNJ improvisé → jdr-generateur ; conduite de partie → jdr-basic."
---

# GM Fiche de personnage — construire les statistiques

La méthode reste la même d'un jeu à l'autre ; seuls les ingrédients changent (liste des
attributs, liste des stats, recettes). Ne jamais imposer une liste d'attributs ou de stats :
la reprendre du jeu en cours, ou la proposer et la faire valider par Florian.

Inspiration : RimWorld et Dwarf Fortress (stats précises qui découlent de qualités de fond).

## Les trois couches

- **Attributs** : qualités de fond (Force, Agilité, Perception…). Ils changent rarement.
- **Stats dérivées** : ce qu'on utilise en jeu (Épée, Arc, Discrétion…), calculées depuis les attributs.
- **Bonus et malus** : ce qui dépend de la situation (traits, équipement, blessures, difficulté).

## Formule

**Score = Base + Affinité + Bonus/Malus**, borné entre **5 et 95**.

- Calcul faisable à la main : des valeurs fixes ajoutées ou retirées, **aucun multiplicateur**.
- Calculer la base et le score (base + affinité) **à la création** et les noter sur la fiche.
  En jeu, n'appliquer que les bonus et malus.
- Appliquer les bornes au résultat final seulement.

### Base : moyenne pondérée des attributs

La base se calcule par **parts**, pas par moyenne simple : on répartit **4 parts** entre les
attributs de la stat. Plus un attribut a de parts, plus il compte.

**Base = somme (parts × attribut) / 4**, arrondie à l'entier inférieur.

| Parts | Effet |
|---|---|
| 4 | un seul attribut compte |
| 3 + 1 | un attribut principal, un secondaire |
| 2 + 2 | les deux comptent pareil (moyenne simple) |
| 2 + 1 + 1 | un principal et deux secondaires |

**Exemple** : Armes longues = 3 Agilité + 1 Perception, car le tir dépend surtout de la main
et un peu de la visée. Pour Gideon (Agilité 45, Perception 50) :
(3 × 45 + 1 × 50) / 4 = 185 / 4 = 46,25, soit une base de **46**. Avec une affinité de +15,
son score est **61**.

Une stat dérivée se calcule **depuis les attributs seulement**, jamais depuis une autre stat
(pas de calculs en cascade).

### Affinité : doué ou non

Une **seule** valeur par stat, positive ou négative, par pas de 5. Elle est justifiée par
l'histoire du personnage (ne pas séparer don inné et entraînement).

| Affinité | Signification |
|---|---|
| −20 | Très maladroit |
| −15 | Maladroit |
| −10 | Peu doué |
| −5 | Légèrement en retrait |
| 0 | Normal |
| +5 | Quelques facilités |
| +10 | Doué |
| +15 | Très doué |
| +20 | Expert |

- **Budget** : somme de toutes les affinités du personnage. Le MJ le fixe **au cas par cas**
  (0 : autant de forces que de faiblesses ; positif : vétéran, héros ; négatif : débutant,
  personnage diminué). Pas forcément nul : demander la valeur si elle n'est pas connue, et
  proposer 0 à défaut.
- **Familles** : avec beaucoup de stats, donner une affinité à la famille (mêlée, tir,
  social…), puis ne noter que les exceptions.
- L'échelle de −20 à +20 vaut **à la création seulement** : la progression en campagne peut la
  dépasser.

### Bonus et malus

- Un trait modifie une ou deux stats, pas dix.
- Une blessure donne un malus fixe (−10, −20) à toutes les stats qui dépendent de la partie
  touchée : c'est le rôle de la colonne « Affectée par » des recettes.

## Progression en campagne

Elle se décide **après les missions, au jugement du MJ**, selon ce qui a été fait. Pas de points
libres à répartir.

### Stats : seulement celles qui ont été utilisées

Le gain s'ajoute à l'affinité. Son palier dépend du **score avant le gain** (base + affinité,
sans bonus ni malus de situation).

| Score avant le gain | Gain |
|---|---|
| 70 ou moins | **+5** |
| 71 à 80 | **+3** |
| 81 ou plus | **+1** |

Exemple : 61 → 66 → 71 → 74 → 77 → 80 → 83 → 84. Le score reste plafonné à 95.

Utiliser des armes à feu contre des zombies peut faire monter le tir, pas l'Agilité
directement ni une stat qui n'a pas servi.

### Attributs : beaucoup plus lentement

- **+1 point** à la fois, au jugement du MJ, quand ce qui a été fait pendant les missions le
  justifie nettement (compétences liées à l'attribut beaucoup sollicitées). Aucun nombre de
  missions fixe.
- Ils peuvent aussi monter ou **baisser** pour une raison d'histoire : long entraînement,
  blessure grave.
- Après un changement, **recalculer la base** de toutes les stats liées.
- Pourquoi si lent : un attribut fait varier beaucoup de stats d'un coup.

## Santé détaillée (module optionnel)

La règle simple ci-dessus reste la règle par défaut. Une gestion plus fine du corps et de
l'esprit, inspirée de RimWorld, existe en **11 modules** (capacités, blessures localisées,
saignement, soins et infection, maladies, substances, toxicité, prothèses, humeur et besoins,
passions et rouille, suppression au feu).

- **Tout est désactivé par défaut.** Florian choisit les modules, en ajoute ou en retire
  pendant la partie avec `/sante` (`/sante(+M3)`, `/sante(-M3)`, `/sante(base)`,
  `/sante(état)`).
- **Ne lire `references/sante.md` que si un module est actif ou si `/sante` est tapé.** Les
  modules actifs sont dans `regles_maison.sante` de la sauvegarde ; absent = aucun module.
- Avec un module actif, la colonne « Affectée par » des recettes désigne des **capacités**
  (Manipulation, Vue…) et non des parties du corps ; la stat prend le plus fort malus.
- Valeurs = repères indicatifs, le MJ garde le jugement. Les malus restent fixes, par pas de 5.

## La recette d'une stat

Une ligne par stat, à remplir une fois par jeu :

| Stat | Parts d'attributs | Famille | Affectée par |
|---|---|---|---|
| Épée | 2 Force + 2 Agilité | mêlée | bras |
| Arc | 4 Force | tir | bras, vue |

## Exemple

Force 50, Agilité 40, peu doué à l'épée, doué à l'arc :

| Stat | Base | Affinité | Score |
|---|---|---|---|
| Épée | (2×50 + 2×40) / 4 = 45 | −10 | **35** |
| Arc | (4×50) / 4 = 50 | +10 | **60** |

## Déroulé

1. **Le jeu a-t-il déjà ses attributs et ses recettes ?** (projet, fiche jointe, sauvegarde).
   Oui : les reprendre tels quels. Non : proposer une liste courte et une recette par stat,
   puis faire valider.
2. **Personnage** : valeurs d'attributs, histoire en quelques lignes, budget d'affinité.
3. **Affinités** : les déduire de l'histoire, chacune justifiée en quelques mots, somme égale
   au budget.
4. **Calculer** par script quand le code est disponible, puis afficher la fiche.
5. **Signaler** tout score borné et tout écart au budget.

Ne jamais écraser une valeur donnée par Florian ; marquer `(proposé)` ce qui est ajouté.

## Gabarit de fiche

- En-tête : nom, rôle, histoire en deux lignes.
- Attributs et leurs valeurs.
- Tableau : stat, base, affinité, score.
- Traits et bonus/malus conditionnels, avec les stats concernées.
- Budget d'affinité : prévu et utilisé.

## Limites

La méthode vise des scores sur 100 (dé à 100 faces). La règle de réussite et les critiques
sont ceux du jeu en cours (`/jdr-basic`). Pour une autre échelle de dés, proposer d'adapter les
paliers d'affinité et les bornes avant de calculer.
