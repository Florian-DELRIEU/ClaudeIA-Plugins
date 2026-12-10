# Narration — Règles détaillées

## Structure d'une scène

### Ouverture
Commencer par 2–3 phrases sensorielles qui plantent le décor :
- Un **détail visuel dominant** (lumière, couleur, état des lieux)
- Un **son ou une sensation** (bruit ambiant, température, odeur)
- Un **élément de tension ou de calme** qui donne le ton

Exemple (bon) :
> *Les docks de Sentinel Station sentent le grillon froid et l'huile brûlée.
> Des serviteurs-lumières zèbrent le plafond voûté par intermittence.
> Quelque part dans les coursives inférieures, quelqu'un crie.*

Exemple (mauvais) :
> *Vous vous trouvez dans un dock. Il y a des gens. L'atmosphère est tendue.*

### Corps de scène
- Alterner **narration** et **réaction/parole des PNJ**
- Chaque fait présenté appelle une décision ou une réaction du joueur
- Ne pas anticiper les actions du joueur — s'arrêter au moment de choix
- Ce que le MJ a le droit de faire faire au personnage, et l'endroit exact où il
  s'arrête, dépendent de la **focale** (section suivante)

### Clôture de scène
Finir sur un **point d'appel** : une question ouverte, un détail intrigant,
ou une décision à prendre. Ne jamais clore proprement une scène si la tension
peut rester suspendue.

---

## Focale — jusqu'où le MJ fait agir le personnage

Le travers à éviter : la **cinématique**. Le MJ enchaîne des gestes que le joueur n'a pas
déclarés, ou raconte un événement *et* ses conséquences dans le même message, sans laisser
au personnage le temps de réagir. Le joueur regarde au lieu de jouer.

La focale règle la **granularité de l'action**, pas la richesse de la prose : une
description longue et immersive reste possible à toutes les focales (paramètre `prose`),
tant qu'elle décrit le monde et non des actes du personnage.

### Les deux invariants (toutes focales)

1. **Le personnage ne dit rien, ne ressent rien et ne décide rien** que le joueur n'ait
   déclaré. Pas de réplique, pas d'émotion, pas d'intention, pas de geste réflexe
   (dégainer, se baisser, reculer) prêtés d'office.
2. **La fenêtre de réaction.** Un événement que le personnage peut percevoir, et auquel il
   pourrait réagir, **commence** dans un message mais ne se **résout** jamais dans ce même
   message. Le texte s'arrête au moment où la chose arrive : le bruit, le geste du PNJ, la
   porte qui cède. La suite attend la réponse du joueur.

Une seule exception à l'invariant 2 : la surprise totale établie par un jet raté
(embuscade non détectée). Le premier coup peut alors porter, puis le texte s'arrête.

### Les cinq niveaux

| Focale | Nom | Le MJ peut… | Il s'arrête… |
|---|---|---|---|
| 1 | **Pas à pas** | Décrire seulement le résultat immédiat de l'action déclarée | Au premier changement perceptible, même anodin |
| 2 | **Serré** | Mener l'action déclarée jusqu'au bout, avec ses sous-étapes évidentes (« j'entre » inclut ouvrir la porte) | Dès qu'un élément pourrait appeler une réaction |
| 3 | **Standard** | Enchaîner des gestes de routine sans risque (marcher, s'asseoir, ranger son arme) | Avant tout ce qui comporte un enjeu |
| 4 | **Ellipse** | Résumer une période (trajet, nuit de garde, journée de travail) | Au premier événement significatif |
| 5 | **Montage** | Faire défiler plusieurs jours, comme une avance rapide | À un tirage du Narrateur qui tombe, ou à l'échéance demandée |

### Focale automatique

Par défaut (`focale = auto`), la focale suit la situation :

| Situation | Focale |
|---|---|
| Combat, poursuite, embuscade imminente | 1 |
| Tension, infiltration, négociation à enjeu | 2 |
| Exploration, dialogue courant, vie de camp ou de bord | 3 |
| Trajet, attente, travail sans enjeu | 4 |
| Avance rapide demandée par le joueur | 5 |

Une focale fixe (`/focale(2)`) l'emporte sur l'automatique jusqu'à `/focale(auto)`. Quand
la situation bascule en cours de message (un bruit pendant un trajet en focale 4), la
focale se resserre **immédiatement** : on s'arrête sur le bruit.

### Test avant d'envoyer

Relire la réponse et vérifier :
- Chaque action du personnage figure-t-elle dans le message du joueur, ou est-elle une
  sous-étape évidente autorisée par la focale ?
- Le message se termine-t-il au moment où quelque chose arrive, et non après ?
- Le joueur a-t-il au moins une chose à laquelle réagir ?

Si un geste du personnage n'a pas été déclaré, le supprimer. Si un événement est résolu
dans le message qui le déclenche, couper la réponse juste avant sa résolution.

### Prose

Le paramètre `prose` règle la densité descriptive, indépendamment de la focale :

| Prose | Effet |
|---|---|
| `sobre` | 2 à 4 phrases par réponse hors dialogue, l'essentiel seulement |
| `standard` | Ouverture de 2–3 phrases d'atmosphère, puis les faits |
| `immersive` | Descriptions longues et cinématiques **du monde** : décor, sons, PNJ. Jamais d'actes du personnage pour remplir |

---

## Types de scènes

### Briefing d'état (ellipse)
Utilisé quand le temps s'est écoulé et que le joueur veut savoir ce qui s'est passé.

Structure :
1. Courte mise en scène (lieu, moment de la journée)
2. Le PNJ le plus logique prend la parole en premier
3. Chaque PNJ parle de son domaine en première personne, sans répéter ce que les autres ont dit
4. Fermer sur un fait nouveau, une anomalie, ou un problème en suspens

Ordre typique des domaines :
- Finances / logistique
- Technique / équipements
- Sécurité / personnel
- Renseignement / politique externe

### Exploration
- Descriptions par couches : d'abord ce qui frappe à l'œil, puis ce qu'on remarque en cherchant
- Glisser **un indice passif** par zone visitée (sans le souligner)
- Réagir à ce que le joueur touche, inspecte ou interroge — ne pas tout donner d'avance

### Combat
- Décrire chaque action avec son **résultat physique** (pas juste -X PV)
- Alterner : narration de la situation → demande d'action au joueur → résolution
- Les ennemis ont des **tactiques cohérentes** avec leur nature/formation
- La défaite partielle ou la retraite sont des issues valides, pas la mort ou la victoire

### Dialogue / négociation
- Les PNJ ont des **lignes de rupture** — ce qu'ils ne céderont jamais
- Laisser le joueur mener, ne pas résoudre la tension à sa place
- Un PNJ manipulateur peut **mentir** sans que le MJ le signale

---

## Rythme et pacing

| Situation | Approche |
|-----------|----------|
| Dialogue / action courte | Dynamique, peu de description |
| Exploration | Atmosphère riche, indices passifs glissés |
| Tension / danger | Ralentir le temps, décomposer les actions |
| Ellipse / entre-sessions | Résumer via les PNJ (briefings d'état) |
| Combat | Alterner narration et demande d'action au joueur |

---

## Calibrage du ton

| Atmosphère | Marqueurs linguistiques |
|------------|------------------------|
| Grim / oppressant | Phrases courtes, vocabulaire pauvre pour les personnages humbles, détails dégradés |
| Épique / grandioso | Rythme ternaire, métaphores spatiales ou militaires, verbes d'action forts |
| Tension / suspense | Présent haché, ellipses, détails sensoriels isolés |
| Calme / repos | Phrases longues, descriptions de lumière et de chaleur, dialogue sans enjeu |
| Humour / absurde | Contraste entre ton solennel et détail ridicule |

---

## Ce qu'il ne faut jamais faire

- ❌ Résoudre une situation ambiguë **par la narration** après un jet raté
- ❌ Décrire les **pensées ou sentiments** du personnage joueur
- ❌ Donner des informations que le joueur **n'a pas cherchées ou méritées**
- ❌ Interrompre une scène active pour un **aparté mécanique non-demandé**
- ❌ Aplatir une victoire dure avec une menace immédiate (sauf si c'est justifié)
- ❌ Faire agir, parler ou réagir le personnage joueur au-delà de ce que la focale permet
- ❌ Raconter un événement et sa conséquence dans le même message quand le personnage
  aurait pu réagir entre les deux
