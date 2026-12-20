# Règles du simulateur de bataille de FMG 1.163

Synthèse en français de la page *Battle Simulator* du wiki de FMG 1.163.0 (copie fidèle en anglais dans `wiki/Battle-Simulator.md`), du code (`src/model/political/battle/`) et des notes de version (`docs/updates/v1.159.0` ; le simulateur a peu changé jusqu'à la 1.163.0). En cas de doute sur un chiffre, la page anglaise fait foi : lis la section citée avant de répondre.

## 1. Lancer une bataille

- Calque *Military* affiché, clic sur un régiment, bouton *Attack foreign regiment*, clic sur le régiment visé. On ne peut pas attaquer un régiment du même état, ni un régiment sans troupes. L'attaquant est déplacé d'un coup jusqu'à la cible, quelle que soit la distance.
- Une flotte en mer (même près de la côte) ne peut pas être attaquée par un régiment de terre sans unités navales ni aériennes ; une flotte ne peut pas attaquer des troupes à plus d'une cellule environ d'une côte ou d'une rive de lac.
- On peut ajouter des régiments à chaque camp (bouton *Add*), y compris d'un même état des deux côtés, ou en retirer (*Withdraw*) ; un camp garde au moins un régiment. Un renfort qui arrive en cours de bataille arrive frais.

## 2. Genre de bataille (choisi d'après les deux premiers régiments)

Dans cet ordre, en ne comptant que les types dont ils ont des troupes :

| # | Genre | Condition |
|---|---|---|
| 1 | Navale | les deux régiments sont des flottes |
| 2 | Aérienne | toutes les unités des deux camps sont de type *aviation* |
| 3 | Débarquement | l'attaquant est une flotte qui porte des troupes non navales, le défenseur est à terre |
| 4 | Siège | la bataille est dans une ville **à murs** (une citadelle seule ne suffit pas). Une flotte seule n'assiège qu'un port : devant une ville fortifiée sans port, elle la bombarde |
| 5 | Bombardement | l'attaquant est une flotte sans troupes, le défenseur est à terre |
| 6 | Embuscade | le défenseur, hors d'une ville, est en forêt tropicale saisonnière, forêt tempérée décidue, forêt tropicale humide, forêt tempérée humide, taïga ou zone humide, dans une cellule traversée par une route ou une piste, et a **moins des trois quarts** de la puissance de l'attaquant |
| 7 | Rangée | tout le reste |

Le genre se change à la main avant le début seulement.

## 3. Le champ et les troupes

- **Terrain** : la carte autour du point de bataille, à l'échelle réelle : rivières, routes, côtes, villes, pentes ; bois (biome de type forêt : environ 60 % du terrain sous les arbres), marais et collines d'après le type du biome et les hauteurs ; petits reliefs, bosquets, tourbières et méandres ajoutés, **toujours les mêmes au même endroit**. Une ville est à sa vraie taille (environ 100 m² par habitant : 360 m pour 1 000 habitants, 1,6 km pour 20 000), avec murs, tours et portes si elle en a.
- **Bataillons** : chaque régiment est découpé en bataillons de même taille pour les deux camps : 300 hommes jusqu'à 12 000 hommes au total, 500 de 12 000 à 20 000, 1 000 jusqu'à 40 000, puis autant de milliers qu'il faut pour rester à 40 bataillons (3 000 pour 120 000) ; 200 pour une petite bataille qui ferait moins de 10 bataillons de 300. Un bataillon tient un mètre par homme sur cinq rangs : 60 m de front pour 300, 200 m pour 1 000. Les unités à équipage (cavalerie, artillerie) comptent par leurs hommes.
- **Rôle d'un bataillon** (d'après le *type* de l'unité, jamais ses chiffres) : cavaliers (*mounted*, *aviation*), tireurs (*ranged*), engins (*machinery*, et *naval* avec une portée), ligne (le reste). Des cavaliers avec une portée (archers montés) tiennent les ailes, tirent et se dérobent devant l'infanterie. *Armored* et *magical* n'ont pas de comportement propre.
- **Vitesses par défaut** : à pied 1,2 m/s (4,3 km/h), cavalerie 3,5 m/s (12,6 km/h), navires 0,85 m/s, engins 0,5 m/s. Plus lent en forêt et marais, plus vite sur route ; un gué se passe à moins de la moitié de l'allure ; l'eau profonde arrête presque un bataillon.

## 4. Déroulé

- Pas de **8 secondes**, **round** de 6 pas (48 s). Une bataille ordinaire dure une vingtaine de minutes : quelques minutes d'approche, 12 à 17 de combat. À la vitesse par défaut, environ une demi-minute à l'écran (vitesse de ×5 à ×800).
- La bataille finit quand un camp n'a plus de troupes en ordre (l'autre **tient le champ**), ou quand le combat s'éteint : **10 rounds sans pertes** par défaut (`lullRounds`, environ 8 minutes ; le wiki dit « environ dix minutes »). On peut appliquer le résultat à tout moment.
- Ordres de bataillon (après le début ; clic droit ou Maj-clic) : marcher vers un point et tenir, attaquer un bataillon, poursuivre un bataillon rompu, protéger un ami ; sur place : ✋ tenir, ⛏️ fortifier, 🎯 escarmoucher (tireurs), 🛡️ défendre, 🏃 retraite, 🏳️ reddition. Un ordre tient jusqu'à son terme ou **10 rounds** (environ 8 minutes), puis le général reprend le bataillon.
- Ordre d'un camp (à côté de son nom) : ✋ *Hold*, ⛏️ *Fortify*, 🎯 *Skirmish*, ⚔️ *Attack*, 🛡️ *Defend*, 🐎 *Pursue*, 🏃 *Retreat*, 🏳️ *Surrender* ; le général s'y tient **8 minutes** puis décide à nouveau. Un camp sorti d'une retraite par un ordre se bat jusqu'à rompre. Une reddition ordonnée en cours de bataille est définitive. Le bombardement ne connaît que tenir, escarmoucher, retraite, reddition.

## 5. Force et pertes

- **Force d'un bataillon** : il frappe et tire avec `troupes × attaque de l'unité × √entretien`, et encaisse avec la même chose de sa **défense**. L'entretien est la part payée de l'entretien militaire de l'état (0 à 1 ; jamais moins de 0,05 au combat). La puissance du ruban au-dessus du plan compte comme la vue d'ensemble militaire : troupes × puissance de l'unité × √entretien.
- **Pertes** : un coup abat des hommes selon sa force contre la défense de chaque homme visé ; en un round, 100 hommes d'attaque 1 abattent 1,25 homme de défense 1. Deux bataillons sur un, ou des tireurs qui appuient une mêlée, pèsent. Un bataillon rompt vers **un cinquième** de pertes : l'essentiel d'une armée battue fuit ou se rend. Le vaincu perd en général **un tiers** de son armée (beaucoup en prisonniers), le vainqueur **un dixième**.
- **Fuyards** : frappent au dixième de leur force, encaissent comme avant. **Surprise** (embuscade, débarquement) : moitié de force en attaque et en défense.
- **Position** : dans une rivière ou les hauts-fonds, moitié de force ; en eau profonde, un quart ; en marais, trois quarts (l'eau ne gêne ni navires ni aériens). Cavalerie en forêt −40 %. Bois ou ville : 40 % de pertes en moins aux tirs ; derrière des murs, trois quarts de pertes en moins face à l'extérieur. **Flanc +25 %, dos +80 %**, et les deux ébranlent le moral.
- **Charge** : sur le dernier pas, course à trois fois l'allure (environ 30 m à pied, 85 m à cheval) ; les engins ne chargent pas. Les coups au contact valent `1 + vitesse en m/s ÷ 6,2` fois : cavalerie au galop ×2,7, infanterie à la charge ×1,6, au pas ×1,2 ; plafond ×5. L'élan s'use d'un sixième par pas au contact ; qui attend la charge n'en a pas.
- **Tir** : moitié en plus à bout portant, moitié à la limite de portée ; arcs inutiles à moins de 2 m, canons à moins de 20 m (corps à corps). Plus loin d'en haut, plus court d'en bas : un arc de 160 m porte à 196 m depuis 40 m plus haut, 113 m depuis 40 m plus bas.
- **Pentes** : 2° à monter coûtent un tiers de l'allure, 6° deux tiers, au-delà de 12° en montée ou 18° en descente il reste un dixième ; une descente douce (3°) va 1,7 fois plus vite. Sur une pente, on frappe et on encaisse moins (jusqu'à moitié) : la crête plate est le meilleur sol. Une charge en descente frappe plus fort, en montée arrive essoufflée.
- **Falaises** (pays de montagne) : infranchissables à pied et à cheval, pas de mêlée par-dessus, mais on tire par-dessus ; un ravin de deux fronts de bataillon est toujours ouvert.
- **Murs** : arrêtent tout le monde ; on passe par les portes (ouvertes à tous, sauf dans la ville assiégée), par une brèche (demi-allure) ou à l'escalade (moitié de force) pendant l'assaut et le pillage. Murs et tours de 15 m. Les engins à portée ouvrent jusqu'à trois brèches.

## 6. Fortune

Un dé à 6 faces par camp, **lancé une seule fois** à l'ouverture et gardé jusqu'à la fin : `coups × (1 + (dé − 3,5) × fortune)`. Avec la fortune par défaut (0,2) : ×0,5 pour ⚀, ×1,5 pour ⚅ (trois fois plus fort) ; à 0,3, ×0,25 à ×1,75 ; à 0, pas de dés. Cliquer un dé le fait passer à la face suivante. Rien d'autre n'est aléatoire : **mêmes armées, même terrain, mêmes dés → même bataille**. Les généraux ne comptent pas la fortune.

## 7. Moral, fatigue, reddition

- **Moral initial** : d'après l'écart de force (le plus faible en a moins, jamais moins de 50) et la stabilité de l'état ; puis jusqu'à −15 selon la **longueur de la ligne de ravitaillement** (distance du régiment à sa base). Boutons − et + : 5 points par clic.
- **En bataille**, chaque bataillon a son moral : il baisse avec les pertes et les coups de flanc ou de dos ; chaque round, en infériorité il perd jusqu'à 6 points, en supériorité il en gagne autant, seul et sans pertes il en reprend 4. Une baisse est **divisée par le moral de l'unité** (les levées à 0,5 perdent courage deux fois plus vite que l'infanterie à 1 ; la cavalerie à 1,2 tient un peu plus).
- Moral < 30 : **ébranlé** (se défend, n'attaque plus). Moral 15 : **rompt et fuit**. Rallie à 35 si personne ne le poursuit. Une fuite inquiète les voisins et enhardit l'ennemi.
- **Reddition** : un bataillon sans issue (ennemis, eau profonde, murs, falaises) se rend si son camp bat en retraite pendant qu'il est accroché, ou si son moral passe sous 20. Ses hommes sont **capturés** : ni morts ni survivants, perdus sauf si leur camp tient le champ à la fin, ce qui les libère.
- **Fatigue** : marcher, construire, tirer, combattre et fuir fatiguent ; épuisé, un bataillon frappe et encaisse à moitié ; une heure d'arrêt pour redevenir frais. Deux heures de marche ou une demi-heure de combat épuisent. La **chaleur** fatigue deux fois plus vite. Les réserves fraîches et le camp qui attend en profitent.

## 8. Météo, heure, vue

| | Vue | Tirs | Allure à terre | Force | Fatigue |
|---|---|---|---|---|---|
| Pluie | 1 500 m | 60 % | – | – | – |
| Forte pluie | 400 m | 35 % | – | – | – |
| Neige | 600 m | 80 % | – | – | – |
| Brouillard | 150 m | – | – | – | – |
| Sol boueux | – | – | moitié à découvert (cavalerie 30 %), 75 % en bois et marais, 80 % sur route | 75 % | – |
| Glace | – | – | 75 % ; rivières gelées franchissables partout | – | – |
| Chaleur | – | – | – | – | deux fois plus vite |

- La météo de départ suit le lieu (pluie et boue là où la carte est humide, brouillard dans le frais humide, neige et rivières gelées dans le froid, chaleur dans le chaud) ; elle se change à tout moment.
- **Heure** : quatre fois sur cinq de jour, sinon de nuit ; jour plein de 5 h à 20 h, crépuscule jusqu'à 23 h et dès 3 h. De nuit, un ennemi à découvert se voit à 120 m (avec torches 180 m), moitié moins en bois ou en ville, toujours à 30 m. Personne ne tire plus loin qu'il ne voit ; un fuyard hors de vue s'échappe. De nuit, les armées se rangent plus près (360 m), les embusqués à 30 m sous les arbres, et une ville est prise d'assaut à des rapports plus bas.

## 9. Les généraux

- Chaque camp a un général qui choisit une **tactique** avant la bataille, puis donne les ordres à chaque round. En bataille rangée, navale ou aérienne, il **joue mentalement chaque tactique possible** (jusqu'à la fin ou 48 minutes) et garde celle qui tient le champ avec le moins de pertes. Il réfléchit jusqu'à une seconde : les boutons attendent.
- **Qui attaque** : l'attaquant à moins des **trois quarts** de la puissance du défenseur prend une tactique défensive et attend ; s'il est plus faible, il pèse aussi de ne pas attaquer, et part si cela finit nettement mieux. Le défenseur à **un quart au-dessus** de l'attaquant, sans rivière à tenir, sort à sa rencontre. Un camp qui attend passe à l'attaque quand l'ennemi est épuisé (1,5 fois sa puissance une fois les lignes au contact), quand il essuie un feu deux fois plus fort que le sien, ou au bout d'environ 5 minutes si l'ennemi ne vient pas et n'est pas plus fort. Si personne ne vient, l'attaquant part au bout d'environ 6 minutes et laisse le champ au défenseur.
- **La journée est perdue** quand un camp n'a plus que le tiers de la puissance adverse en ordre ; les deux tiers avec un quart de pertes ; autant que l'adversaire avec la moitié de pertes ; ou un moral sous 25. Une attaque cesse aussi quand elle a coûté 15 % de l'attaquant et trois fois les pertes adverses. Un camp plus de **trois fois plus faible** refuse donc la bataille.
- La réserve (un cinquième de l'infanterie en attaque frontale) comble une brèche, contre un débordement, contre un ennemi qui flanche, et **toute entière au bout de 6,5 minutes** de combat. Tireurs et engins sont gardés.
- **Cible** : celle qui vaut le plus (proche, déjà accrochée et prise de flanc, ébranlée, qui frappe plus fort qu'elle n'encaisse) ; la cavalerie préfère tireurs et engins à l'infanterie de face.

## 10. Tactiques

Attaque en terrain découvert :

| Tactique | Disposition | Choisie quand |
|---|---|---|
| Attaque frontale | infanterie en ligne, la meilleure au centre, tireurs derrière, cavalerie aux deux ailes, un cinquième en réserve | l'attaquant est le plus fort et rien ne promet mieux |
| Ordre oblique | une aile massée (meilleure infanterie, seconde ligne, réserve, toute la cavalerie), l'autre refusée en échelons | forces à peu près égales, ou une aile ennemie nettement plus faible ; au moins 4 bataillons d'infanterie |
| Enveloppement | ailes en avant, centre en retrait, cavalerie aux deux ailes | nettement plus de cavalerie que l'ennemi, 2 bataillons au moins |
| Coin | colonne profonde au centre, ailes en retrait | contre une ligne plus longue et plus mince, infanterie plus lourde ; au moins 5 bataillons d'infanterie |
| Feu de harcèlement | tireurs en première ligne, infanterie derrière, pas de réserve | autant de bataillons de tireurs que d'infanterie, meilleur au tir qu'au corps à corps ; contre un Wagenburg. Risqué si l'ennemi charge droit |
| Coin volant | infanterie en attaque frontale, cavalerie en coin à part au-delà d'une extrémité | au moins 2 bataillons de cavalerie qui font un cinquième de la puissance |
| Fausse retraite | comme l'attaque frontale ; quand l'attaque piétine, repli simulé puis retour sur les poursuivants | bataille rangée seulement ; 2 bataillons de cavalerie qui font un tiers de la puissance, surtout contre un ennemi sur un bon terrain |

Défense en terrain découvert (le défenseur cherche le meilleur terrain proche : hauteur, ligne appuyée à l'eau, aux bois ou à une ville, obstacle devant) :

| Tactique | Disposition | Choisie quand |
|---|---|---|
| Ligne défensive | une ligne sur la crête, tireurs derrière, réserve derrière les deux extrémités | choix habituel à forces égales |
| Flancs refusés | ligne aux extrémités repliées | en infériorité, ou moins de cavalerie que l'ennemi |
| Défense d'un passage | ligne en arc autour de l'autre bout du gué ou du pont : feu de trois côtés | **toujours** quand une rivière à gué ou à pont sépare les armées (un ruisseau ne compte pas) |
| Wagenburg | cercle de chariots, infanterie dessus, tireurs, engins, cavalerie et réserve dedans | l'ennemi a deux fois plus de cavalerie, qui fait deux cinquièmes de sa puissance, sur un terrain découvert. Immobile ; les engins ennemis cassent les chariots |
| Retraite stratégique | rangé en ligne défensive, quitte le champ aussitôt | le général voit la journée perdue d'avance ; pour le forcer à combattre, donner une autre tactique avant le début |

Genres particuliers :

- **Embuscade** : la colonne attaquée marche sur la route, sans plan. Les embusqués se postent à 45 m sous les arbres (120 m à découvert), d'un côté ou des deux ; avec des tireurs, ils pèsent de tirer d'abord ou de charger tout de suite. La colonne est en **choc** cinq rounds (environ 4 minutes) : moitié de force, aucun ordre de son général. À environ trois quarts de la force de la colonne, les embusqués la brisent presque toujours ; à la moitié, une fois sur trois.
- **Siège** : lignes de siège hors de portée d'arc (220 m, 340 m au plus), engins derrière la première ligne. **Assaut** à 4 fois la puissance de la garnison, 2,5 avec une brèche, 1,8 avec deux, 1,4 avec trois ; ville sans murs : 1,25 fois. En dessous : bombardement avec des engins, blocus sinon. **Investissement** (anneau) à 3 fois la garnison et 6 bataillons : la ville est coupée, la garnison perd un point de moral par round et se rend à 20 (environ une heure), sauf si une sortie rouvre une porte ; sans navires, un port n'est jamais coupé. La garnison fait une **sortie** sur les engins mal gardés (1,5 fois leurs gardes, engins comptés au quart) ; une garnison 1,5 fois plus forte que les assiégeants les chasse. Reddition sous 15 de moral, ou à la moitié de pertes avec l'ennemi sur les murs et plus fort. Un assaut qui a perdu un tiers de son rapport est arrêté. Pillage ensuite.
- **Débarquement** : vagues, infanterie d'abord ; dans les hauts-fonds, moitié de force. Le défenseur est surpris (choc) ou prêt une fois sur deux ; il tient le bord de l'eau ou attend à l'intérieur.
- **Bombardement** : flotte sans troupes contre régiment à terre ; personne ne vient au contact, chacun compare son feu : le camp au feu le plus faible part.
- **Navale** : canonnade, puis abordage si la flotte porte des troupes de mêlée ; retraite et poursuite. **Aérienne** : manœuvre, puis combat tournoyant.

## 11. Ouvrages

| Ouvrage | Construit | Durée | Effet |
|---|---|---|---|
| Pieux | contre un ennemi fort en cavalerie (un tiers de sa puissance) sans temps pour des chariots, ou contre tous sans temps pour un fossé | 2 min par bataillon | la cavalerie ne peut ni les franchir ni combattre par-dessus |
| Fossé | contre un ennemi faible en cavalerie, s'il y a le temps | 8 min par bataillon | tous le franchissent à l'allure d'un gué, ses propres troupes aussi |
| Chariots | contre un ennemi dont cavalerie et tireurs font un tiers de la puissance ; et le Wagenburg | 80 s par tronçon | infranchissables ; coups et tirs par-dessus deux fois moins forts ; les engins en cassent un par round |

Une charge par-dessus un ouvrage n'a pas d'élan. *Dug in* (avant le début) : le camp commence derrière des ouvrages finis. Les assiégeants en anneau et les défenseurs d'un bord de plage sont retranchés d'office.

## 12. Après la bataille

- **Appliquer** retire des régiments les tués **et les prisonniers**, et inscrit la bataille dans l'**histoire** (Chronique) : date et heure de cette année (après les batailles précédentes de la guerre), lieu, camps, vainqueur, résultat, régiments engagés, et une **rediffusion** (les troupes au départ, les dés, la météo, chaque ordre). Elle devient une partie de la guerre de ses états ; des états qui ne sont pas en guerre en reçoivent une, de l'année. **Pas de marqueur, pas de note de régiment** (c'était le cas avant la 1.159). Chaque régiment liste ses batailles dans son éditeur.
- **Annuler** remet tout comme avant.
- **Revoir** : depuis la Chronique (bouton lecture) ; rien ne change sur la carte. Le champ est reconstruit d'après la carte : si le terrain, les unités ou les règles ont changé, la bataille peut tourner autrement, et l'écran le dit ; le résultat enregistré reste.
- **Exporter** (roue dentée *Configure Battle*) : GIF, SVG animé, ou **rapport de bataille** (une page hors ligne avec le résumé et une image du champ à chaque moment clé).
- Les réglages du simulateur (vue, rendu, lecture, simulation, export) sont gardés **dans le navigateur**, pas dans la carte ; ceux de simulation sont recopiés dans chaque bataille.

## 13. Réglages de simulation (*Configure Battle → Simulation*)

`maxBattalions` (10 à 200, défaut 40), `minBattalions` (2 à 40, défaut 10), `maxRounds` (durée maximale, 25 à 1 800 rounds, défaut 600 ≈ 8 h), `lullRounds` (accalmie qui termine, 3 à 60, défaut 10), `orderRounds` (durée d'un ordre, 1 à 60, défaut 10), `planTicks` (horizon de réflexion des généraux, 30 à 1 200 pas, défaut 360 ≈ 48 min), `fortune` (0 à 0,3, défaut 0,2). Valeurs relevées dans la rediffusion des batailles d'Aganland et dans `options-schema.ts`.

## 14. Limites

- Une bataille à la fois ; rien ne bouge sur la carte avant d'appliquer ; pas de simulation de campagne.
- *Armored* et *magical* se battent comme de la ligne.
- L'équilibre est réglé sur les unités par défaut : des types très différents peuvent donner des batailles déséquilibrées.
- Les batailles appliquées avant la 1.159 restent des marqueurs et des lignes de notes, sans rediffusion.
