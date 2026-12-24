# Interpréter un événement de monde

Ce document complète les règles d'interprétation de `/jdr-oracle` pour les événements qui touchent un monde, une région ou un État. Les huit étapes de l'oracle (cadre intouchable, ancrage, mots porteurs, première idée écartée, test de cohérence, seed, relance unique, consignation) restent valables. Ce qui suit les relit à l'échelle des nations.

## 1. Le cadre, relu pour un État

**Gravité**

| Gravité | Ampleur à l'échelle du monde |
|---|---|
| 1 | Bruit de fond : une rumeur de gazette, un incident sans suite |
| 2 | Affaire locale : une ville ou une province, réglée par un édit, un pot-de-vin ou un délai |
| 3 | Affecte durablement un État : budget, loi, alliance, contrôle d'une province |
| 4 | Majeur : force un État à trancher (guerre, réforme, rupture) et recompose un équilibre régional |
| 5 | Bascule : change l'ordre du monde (chute d'un régime, guerre générale, effondrement d'un marché) |

**Proximité** (relative à l'État ou à la région que Florian suit ; sans focale, à la puissance principale du monde)

| Proximité | Sens |
|---|---|
| `immediate` | Frappe l'État suivi : sa capitale, ses provinces, son trésor, son armée |
| `proche` | Touche un voisin, un allié, un vassal, un partenaire commercial : arrive vite, par ricochet |
| `lointaine` | Se passe ailleurs ; n'arrive que par une nouvelle tardive, un prix, des réfugiés |

**Visibilité**

| Visibilité | Sens |
|---|---|
| `evidente` | Publique : la gazette, la cour, la rue en parlent |
| `indices` | Des signes (prix, mouvements de troupes, absences) : à creuser pour comprendre |
| `cachee` | Se joue en coulisses ; seules les conséquences finiront par se voir |

**Catégories** : *opportunité* (une chance, souvent avec contrepartie), *neutre* (un fait qui n'est ni bon ni mauvais avant qu'on le lise), *révélation* (on apprend ce qui était caché), *complication* (un obstacle ou un coût), *menace* (un danger pour un État, une classe, un équilibre).

Un événement de gravité 1 ou 2 ne devient jamais un tournant parce que l'idée est bonne : on tord la **forme**, pas l'ampleur.

## 2. L'ancrage est un élément de la carte

- Vérifier son **état actuel** : en guerre, allié, annexé, peuplé, enclavé. Un État dissous ou annexé n'est plus un acteur : passer à son successeur, ou à la province qui reste.
- L'ancrage peut être la **cause**, la **victime**, le **relais**, le **témoin** ou le **bénéficiaire**. Le plus riche est rarement la cause.
- **Ancrage `null`** : rumeur de l'autre bout du monde, nouvelle arrivée par les marchands ou la presse, sans effet direct. Elle pourra devenir un ancrage.
- **Ancrage `libre`** (aucun candidat fourni) : choisir l'élément établi le plus inattendu qui reste plausible.
- **Compartimentation** : un État n'agit que sur ce qu'il sait. À proximité `lointaine`, compter des semaines ou des mois avant qu'on réagisse.

## 3. Les mots, à l'échelle d'un État

- Chaque mot porte l'événement, au sens propre ou figuré. Aucun mot décoratif.
- À cette échelle, lire d'abord un mot comme un **enjeu collectif** : un *tribut* est une question de dette d'État avant d'être une pièce d'argent ; un *canal* est un projet qui déplace des marchés avant d'être un chantier.
- Un mot concret devient une **institution, un lieu ou une infrastructure** réels, qui devient l'enjeu : une conférence, une gare, un moulin banal.
- Un mot dynamique est une **décision ou un processus** d'État (sanctionner, enclore, purger), pas un geste d'individu.
- Un mot abstrait est un **courant** (nationalisme, mercantilisme, défiance) : il explique le « pourquoi », rarement le « quoi ».

## 4. La forme de l'événement

Choisir une forme avant d'écrire. Les mots disent le sujet, la forme dit comment il arrive.

| Forme | Ce que c'est | Exemple de mouvement |
|---|---|---|
| Décision | Un pouvoir tranche | Un édit, une loi, un ultimatum, une alliance |
| Crise | La tension monte, une fenêtre pour agir s'ouvre | Disette, grève, succession contestée |
| Incident | Un fait ponctuel déclenche la suite | Un coup de feu à la frontière, un naufrage |
| Tendance | Un mouvement lent, repéré tard | Exode rural, perte d'un marché, glissement religieux |
| Révélation | On apprend ce qui était caché | Un traité secret, des comptes truqués |
| Chaîne | La suite d'un événement encore ouvert | Un `evenement` ancré qui se retourne ou s'aggrave |

Les `pack.md` d'époque listent les formes typiques de leur temps.

## 5. Test de cohérence avec la carte

L'événement retenu doit satisfaire les six critères :

1. Il ne contredit ni la **carte** (taille, population, voisins, guerres et statuts diplomatiques en cours) ni la **chronique** établie.
2. Il respecte l'**échelle de temps** du tour (une saison ne suffit pas à faire tomber un empire).
3. Il n'introduit **aucun personnage nommé inventé** : les acteurs sont des institutions, des classes, des fonctions (« un ministre », « une maison de commerce »).
4. Sa **causalité** est plausible : géographie, économie, démographie, religion.
5. Il respecte le **ton de l'époque** (`pack.md`, sections Ton et Clichés à éviter).
6. Rétrospectivement, Florian pourra se dire « ça se tenait ».

Si aucune des trois lectures ne passe, en chercher d'autres avant d'envisager une relance (un seul mot, une seule fois, raison notée).

## 6. Plusieurs événements dans un tirage

Les événements d'un même tirage peuvent se renforcer (une disette et un conflit sur la même région) ou se répondre à distance (un krach ici, une pénurie là-bas). Ne les lier que si le lien est naturel ; sinon les garder indépendants, ce sont des affaires du même moment.

## 7. Jets de dés et format de sortie

Avant de finaliser un événement dont l'issue est incertaine (a-t-il lieu ? l'État agit-il ? quelle ampleur ?), **demander un jet à Florian** selon `references/jets-de-des.md`, puis interpréter son résultat. Le résultat s'ajoute au cadre intouchable.

Pour chaque événement :

```
moment      : date ou saison du monde, si Florian en suit une
libelle     : 5 à 8 mots, laconique, sans révéler le fond
detail      : 3 à 6 lignes — ce qui se passe, qui est touché, ce qui arrive si personne n'agit
ingredients : cadre + ancrage + mots + seed (copie du tirage brut)
jets        : question, dé, seuil, résultat de Florian (si un jet a été demandé)
sur la carte: suggestions NON appliquées, une ligne chacune
```

La ligne « sur la carte » liste ce que Florian pourrait modifier. Rien n'est écrit dans la carte par ce skill :

| Effet | Skill qui s'en charge, à la demande |
|---|---|
| Statut diplomatique, guerre, capitale, population, tags | `/azgaars-editer` |
| Levée, dissolution ou mouvement d'armée, alerte de guerre | `/azgaars-militaire` |
| Taxes, prix, biens, embargo, trésor | `/azgaars-economie` |
| Note d'un État, d'une ville, d'une culture ; chronique | `/azgaars-note` |
| Marqueur, zone, légende sur la carte | `/azgaars-annotations` |

Avec `/jdr-memoire`, ou sans lui, garder le libellé, le détail et les ingrédients dans la chronique du monde de la session ; signaler une fois que sans sauvegarde ils ne survivent pas à la conversation.

## 8. Rythme

Un tirage correspond à un **tour de monde**, dont Florian fixe la durée (une saison, une année, une décennie). Compter 1 à 3 événements par tour : davantage dilue chaque sujet. Passer à `--difficulte 3` et `--chaos 1,3` pour une période de crise, à `--difficulte 1` pour un monde calme.
