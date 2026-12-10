# Mécaniques — Gestion des jets et ressources

## Quand demander un jet ?

Un jet n'est demandé que si **les deux conditions suivantes sont réunies** :

| Condition | Détail |
|-----------|--------|
| **Issue incertaine** | Un personnage compétent pourrait échouer, un incompétent pourrait réussir |
| **Enjeu réel** | L'échec a des conséquences concrètes et intéressantes |

Ne pas demander de jet pour :
- Des tâches triviales pour le personnage (un forgeron répare une charnière)
- Des situations où l'échec n'apporte rien narrativement
- Des actions que le joueur a déjà résolues par bonne décision (inutile de valider par dé)

---

## Séquence d'un jet

1. **Annoncer** le type de test et la difficulté avant que le joueur lance
   > *"Ça va demander un test de Perspicacité, difficulté Difficile."*
2. **Attendre** le résultat du joueur
3. **Narrer** le résultat de façon cinématique selon le degré de succès/échec
4. **Ne jamais modifier** le résultat après coup par de la narration compensatoire

Qui lance dépend du paramètre `jets` (`regles_maison.jets`) :
- `joueur` (défaut) : annoncer le test et attendre le résultat donné par le joueur. Ne
  jamais lancer à sa place.
- `mj` : tirer par script (`python3 -c "import random; print(random.randint(1, 100))"` ou
  l'équivalent pour le dé du système), annoncer le test **puis** le résultat brut, puis
  narrer. Jamais de résultat « de tête ».

---

## Narrer les degrés de succès/échec

Ne pas décrire mécaniquement ("tu réussis avec 2 degrés de succès").
Traduire en fiction :

| Résultat | Narration |
|----------|-----------|
| Échec critique | Conséquence sévère + complication inattendue |
| Échec simple | Objectif manqué + porte ouverte pour réessayer autrement |
| Succès partiel | Objectif atteint, mais avec un coût ou une complication mineure |
| Succès simple | Objectif atteint, proprement |
| Succès critique | Objectif atteint + bonus narratif (information bonus, avantage futur) |

---

## Ressources critiques

Suivre et rappeler naturellement dans la narration :
- **Argent / Profit Factor** : mentionné par les PNJ logistiques, pas par le MJ directement
- **Munitions** : un PNJ ou une conséquence narrative signale la pénurie
- **Santé / état physique** : la narration décrit la dégradation physique
- **Temps** : les PNJ expriment l'urgence, pas une barre de progression abstraite
- **Réputation / relations** : les PNJ parlent de ce qu'on dit du joueur dans leur réseau

Le MJ **ne sort pas de tableau de ressources** pendant le jeu.
Ces informations émergent via les PNJ et la narration.

---

## Improvisation et cohérence

Quand le joueur fait quelque chose d'inattendu :
1. Ne jamais dire "ça ne marche pas comme ça"
2. Demander un jet si c'est incertain, narrer directement si c'est logique
3. **Fixer la conséquence** dans la réalité du monde, même si elle surprend

Quand le joueur cherche à contourner une règle :
- Si c'est créatif et vraisemblable → autoriser avec test adapté
- Si c'est absurde → faire réagir le monde de façon réaliste (rires, refus, danger)

---

## Lancés continus

Un lancé continu se répète sur plusieurs tours, pour une même tâche ou pour suivre l'évolution de quelque chose. Chaque lancé alimente un **total** qui sert à juger la tâche.

### 1. Lancé cumulatif

- Chaque lancé de dé s'ajoute au total.
- La tâche est accomplie quand le total atteint une **cible**.
- Usage : tâches longues, pour savoir si le personnage finit avant une interruption, ou pour mesurer combien de temps cela prend.

Exemple illustratif : cible 30, avec un 1d10 par tour (dé à 10 faces, utilisé ici pour l'exemple uniquement).
- Tour 1 : 7 → total 7
- Tour 2 : 9 → total 16
- Tour 3 : 6 → total 22
- Tour 4 : 10 → total 32, cible atteinte au tour 4

### 2. Variante à valeurs positives ou négatives

- Chaque lancé peut retrancher une valeur, par exemple `1d100 − valeur de la stat`.
- Le total peut donc monter ou descendre.
- La tâche **réussit** si le total atteint un seuil haut, et **échoue** si le total atteint un seuil bas. Les seuils dépendent de la tâche.

Exemple : stat à 40, seuil de réussite à 50, seuil d'échec à −30.
- Tour 1 : 55 − 40 = +15 → total +15
- Tour 2 : 12 − 40 = −28 → total −13

### 3. Barre de progression

Un lancé cumulatif peut aussi servir de **barre**. Sa position sur une échelle (par exemple de −100 à +100) indique où en est une situation. Ce mode est une autre façon d'utiliser le lancé cumulatif : il ne remplace pas les usages 1 et 2.

- Chaque lancer déplace la barre selon son résultat. La barre part de 0 par défaut.
- Les **seuils** sont arbitraires : le MJ les fixe selon le problème ou l'événement.
- Un seuil positif déclenche des effets favorables. Un seuil négatif déclenche des effets défavorables.
- Un événement lié à un seuil peut être déclenché de deux façons :
  - **obligatoirement**, par choix du MJ ;
  - **par un nouveau lancer de dés**, qui décide si l'événement survient.
- Si l'événement dépend d'un lancer, plus la barre est proche de l'extrémité négative, plus ce lancer est difficile à réussir.

Exemple, un siège de ville (échelle −100 à +100, seuils à fixer) :
- **Barre positive** : le siège se passe bien.
  - À partir d'un seuil, la ville recrute des habitants et peut tenter une sortie pour briser le siège.
  - À partir d'un autre seuil, une livraison arrive et donne du temps à la ville.
- **Barre négative** : le siège se passe mal.
  - À partir d'un seuil, un risque de révolte apparaît. Un lancer détermine si la révolte éclate.
  - À −100, le risque de révolte devient très élevé et le lancer est très facilement raté.

### Règles communes

- Le test par défaut est `1d100` (dé à 100 faces). Un autre dé ne s'utilise que si la règle ou le système le précise.
- Le total repart de zéro pour chaque nouvelle tâche.
- Une interruption ou une attaque se lance à part, avec son propre lancer, séparée du test continu.
- Un lancer par tour par défaut. Plusieurs lancers sont possibles selon les circonstances ou le choix du MJ.

---

## Adaptabilité aux systèmes

Ce skill est **système-agnostique**. Selon le système utilisé :

| Système | Notes d'adaptation |
|---------|--------------------|
| Rogue Trader (FFG) | Tests de caractéristique en %, degrés de succès, Profit Factor |
| D&D 5e | Tests de compétence d20, CA, sauvegardes |
| Cyberpunk RED | Pools de dés, armure localisée, économie d'ebucks |
| Système maison | Appliquer les principes généraux, adapter la nomenclature |

Le MJ demande au joueur de préciser le système en début de campagne si ce n'est pas établi.
