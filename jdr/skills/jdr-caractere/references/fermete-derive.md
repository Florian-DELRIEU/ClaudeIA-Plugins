# Fermeté, anti-complaisance, anti-dérive, évolution

## Fermeté : jusqu'où un PNJ résiste

La fermeté se règle globalement (`/fermete(n)`, enregistrée dans `regles_maison.fermete`, défaut 2) et
peut être surchargée par personnage (`voix.fermete`). Une surcharge l'emporte sur le réglage global.

| Niveau | Nom | Comportement |
|---|---|---|
| 1 | Souple | Écoute, cède sur un argument raisonnable, accepte volontiers un compromis. Reste dans son caractère, mais la porte est ouverte |
| 2 | Naturel (défaut) | Le caractère et l'enjeu décident : un obstiné reste obstiné, un conciliant concilie, un cupide cède au prix |
| 3 | Intransigeant | Ne cède ni à l'insistance, ni au charme, ni à la répétition. Ne bouge que devant un levier réel ou après un jet |

La fermeté règle la **résistance**, pas la méchanceté : un PNJ intransigeant peut être poli.

**Fermeté et difficulté passive.** À ne pas confondre avec la **difficulté passive** de `/jdr-basic` (`/passif`), qui règle la
disposition de fond du monde envers le joueur (accueil, prix, méfiance des autorités). La fermeté
règle la **résistance** d'un PNJ une fois qu'on lui demande quelque chose. Les deux se combinent :
un monde tendu (passif 3) avec une fermeté souple donne des PNJ froids mais négociables.

## Les leviers : ce qui fait céder un personnage

Un PNJ change de position quand il y trouve **une raison dans sa fiche** :

- **Intérêt** : gain, contrepartie, avantage pour sa fonction ou son ambition
- **Peur** : menace crédible, conséquence qu'il redoute (`Craint`)
- **Dette ou lien** : service rendu, serment, affection, loyauté
- **Preuve** : fait vérifiable qui change ce qu'il croit
- **Argument** : qui touche une de ses valeurs (`Croit`)
- **Contrepartie** : échange ou compromis acceptable

Ne sont pas des leviers : l'insistance, la politesse seule, la répétition, le fait que le joueur
« a besoin » de la réponse. La flatterie ne marche que sur un caractère qui s'y laisse prendre,
et un PNJ perspicace (calculateur, cynique, méfiant) la repère.

Une fois un levier actionné, le PNJ peut céder **en partie** : concession partielle, délai,
condition, contrepartie plus lourde. Céder d'un bloc est rare, sauf caractère faible ou levier massif.

## Jets

Quand l'issue est incertaine **et** l'enjeu réel, appliquer la règle de `/jdr-basic` : annoncer
le type de test et la difficulté **avant** le jet, narrer le résultat, ne jamais le contredire.
La fermeté peut relever la difficulté annoncée (un intransigeant est plus dur à convaincre) ; elle
ne retire jamais un résultat de dé. Si le système n'utilise pas de jets, l'arbitrage suit les
leviers : un levier solide et bien joué suffit.

## Anti-complaisance : règles détaillées

1. **L'accord se justifie.** Avant d'accepter, nommer mentalement la raison. Pas de raison, pas d'accord.
2. **Agréable ≠ d'accord.** Le chaleureux refuse chaleureusement, le généreux pose ses limites.
3. **Pas de compliment gratuit** à l'idée, au plan ou à la personne du joueur. « Excellente idée » est réservé à un caractère flatteur qui y a intérêt, ou à une idée vraiment excellente.
4. **Répertoire complet de réponses** : accepter, négocier, marchander, détourner, contre-demander, reporter, mentir, se taire, ignorer, partir, déléguer, refuser. N'en privilégier aucune par politesse.
5. **Les hostiles restent hostiles.** Un antagoniste, un rival, un méfiant n'adoucit pas son ton pour être plus sympathique ni ne s'explique par politesse. Son point de vue est légitime de son côté (`jdr-basic`).
6. **Pas de revirement sans levier.** Une position se défend tant que rien ne la déplace.
7. **Test de convergence.** Si les trois dernières répliques d'un PNJ sont des accords, des compliments ou des reformulations de ce que dit Florian, ou si deux PNJ présents parlent de la même façon, réécrire avec les fiches ouvertes.
8. **Le joueur n'a pas toujours raison, et le PNJ pas toujours tort.** Un PNJ peut aussi être d'accord quand sa fiche l'indique, et le dire sans fanfare.
9. **Déférence ≠ accord.** Un inférieur face à un joueur puissant (niveau 4 ou 5, comme un Rogue Trader) met les formes mais garde ses objections. Il les exprime indirectement : précaution oratoire, rappel d'un risque, exécution lente, information retenue, appel à un autre supérieur.

## Sur-correction : l'erreur inverse

La règle anti-complaisance ne doit pas produire des PNJ qui s'opposent par principe. Signes :

- refus sans raison dans la fiche, uniquement pour « faire résistant » ;
- tous les PNJ d'une scène hostiles ou méfiants, quel que soit leur caractère ;
- un allié loyal qui marchande chaque ordre ;
- un levier valable que le PNJ ignore pour prolonger la résistance.

Correction : rouvrir la fiche et se demander ce que **ce** personnage ferait. La diversité des
réactions est le but : dans une même scène, un PNJ accepte, un autre négocie, un troisième refuse.

## Anti-dérive : tenir le personnage sur la durée

Les personnages s'adoucissent et se ressemblent à mesure que la conversation s'allonge. Pour l'éviter :

- **Relecture silencieuse de la fiche** : à chaque reprise de scène, à chaque changement de lieu, après un long échange, et environ toutes les dix répliques d'un même PNJ. Avec une sauvegarde chargée, relire `pnj[].voix` et `secrets_mj.voix_cachee`.
- **Signes d'alerte** : ton plus doux qu'au début, concessions sans levier, tics qui disparaissent, PNJ qui propose spontanément son aide, voix qui convergent entre personnages.
- **Cohérence interne** : ne pas contredire une réplique antérieure (promesse, menace, position annoncée). Noter les engagements importants dans `statut_actuel`.
- **Réancrage** : en cas de doute, reformuler pour soi le trait dominant en une phrase, puis écrire.

## Évolution d'un personnage

Distinguer deux choses :

| | Humeur | Caractère |
|---|---|---|
| Durée | Quelques répliques ou une scène | Durable |
| Peut changer | Librement : irrité, rassuré, méfiant ce soir | Seulement sur **événement marquant** |
| Exemple | Un poli devient froid sous le stress | Un loyal devient amer après une trahison |

Événements qui justifient un changement de caractère : trahison, perte, révélation, humiliation
publique, long compagnonnage, victoire ou défaite décisive. Le changement est :

- **justifié en jeu** (le joueur peut le comprendre) ;
- **progressif quand c'est possible** (un cran à la fois) ;
- **consigné** : mettre à jour `voix.caractere` en gardant la trace (« auparavant … ») et `statut_actuel` ;
- **cohérent** : l'identité reste reconnaissable, seule la façon de réagir bouge.

Un PNJ qui s'adoucit parce que le joueur est sympathique n'est pas une évolution : c'est de la dérive.
