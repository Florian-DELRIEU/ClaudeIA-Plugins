# Profil — Warhammer 40,000

Type : univers · hérite de `socle` · inspiration : Warhammer 40,000 (Games Workshop), canon officiel, au 41e millénaire. Contenu vérifié le 11/12/2026 avec le skill `warhammer40k-lore` (sources en fin de fichier). Aucun lore personnel [ZV] n'y est repris.

## Lecture de la carte
- Un **État FMG** = un monde impérial (ou un système) sous un gouverneur planétaire reconnu. Plusieurs États voisins peuvent être les nations rivales d'un même monde, tant que l'un d'eux tient le gouvernorat.
- Une **ville** = une cité, une ruche ou une station ; la capitale = ruche primaire ou cité-capitale.
- Les **régiments** FMG = Forces de défense planétaire (FDP) ; une partie part à l'Astra Militarum par la dîme militaire.
- La **classe de monde** (`classesMonde`) se déduit des faits : urbanisation et population (monde-ruche), industrie et culte de la Machine (monde-forge), agriculture et faible urbanisation (monde agricole), technologie médiévale (monde féodal), et sinon monde civilisé. Un monde peut cumuler deux classes. Les seuils iront dans `references/regles.md`.

## Ce qui est canon (et sourcé)
- **Dîme impériale** : grades, du plus bas au plus haut, Aptus Non (aucune dîme : rôle unique comme un monde-forge, ou rien à prélever), Solutio Tertius, Solutio Prima, Solutio Extremis, Decuma Particular, Exactis Tertius, Exactis Prima, Exactis Particular, Exactis Extremis, Experima. Deux sortes de dîme : militaire (environ un dixième des FDP, sous le Departmento Munitorum) et Exacta (toutes les autres ressources), perçues par l'Administratum. Un monde civilisé paie entre Solutio Extremis et Exactis Tertius. — Lexicanum, « Imperial Tithe », « Aptus Non », « Civilised World ».
- **FDP** : levées, entraînées, armées et commandées par le gouverneur ; vivier de l'Astra Militarum ; fournir des soldats de mauvaise qualité vaut la mort au gouverneur. — Lexicanum, « Planetary Defence Force » (Codex: Astra Militarum 6e éd., « Raising the Tithe »).
- **Psykers** : les Vaisseaux noirs passent environ tous les cent ans ; le gouverneur doit préparer la levée de psykers ; ils partent vers Terra. Depuis la Grande Faille, certains mondes coupés doivent contenir eux-mêmes leurs psykers. — Lexicanum, « League of Black Ships ».
- **Monde-forge** : contrôlé directement par l'Adeptus Mechanicus, lié par des pactes anciens à fournir l'Imperium ; Skitarii et légions de Titans. — Lexicanum, « Forge World ».
- **Monde-sanctuaire** : gouverné directement par l'Adeptus Ministorum ; attire des foules de pèlerins. — Lexicanum, « Shrine World ».
- **Monde chevalier** : aristocratie de maisons de chevaliers, hiérarchie féodale ; allégeance partagée entre les Hauts Seigneurs de Terra et l'Adeptus Mechanicus (Questor Imperialis et Questor Mechanicus dans le Codex: Imperial Knights). — Lexicanum, « Knight World ».
- **Monde féodal** : technologie médiévale (poudre au mieux), paysannerie sous des aristocraties guerrières, peu utile à l'Imperium, dîme un peu plus forte qu'un monde sauvage. — Lexicanum, « Feudal World ».
- **Ruche** : noblesse des flèches en « mini-empires », bureaucrates et cadres au-dessus, ouvriers des manufactorums en dessous, sous-ruche aux gangs sans loi. — Warhammer 40k Wiki (Fandom), « Hive City ».
- **Maisons nobles** : reconnues par la maison impériale (régnante) du monde par une lettre de noblesse ; un même monde peut en compter une dizaine. — Lexicanum, « Noble House ».
- **Libres-Marchands** : la Patente de commerce, héréditaire, autorise à aller au-delà de l'Imperium et à traiter avec les peuples qu'on y trouve ; autorité égale à celle d'un gouverneur planétaire ou d'un inquisiteur. — Lexicanum, « Rogue Trader ».
- **Adeptus Arbites** : appliquent la Lex Imperialis depuis leur forteresse de district (precinct-fortress). — Lexicanum, « Arbitrator » (Codex Imperialis p. 34-35).
- **Cultes genestealers** : cachés derrière une religion ou un mouvement politique, recrutent parmi les opprimés, attendent des générations, puis se soulèvent à l'heure choisie. — Lexicanum, « Genestealer Cult ».
- **Classes de monde** : la liste officielle compte des dizaines de classes ; un monde peut en avoir plusieurs. — Lexicanum, « Class ».

## Conventions du profil (choix du plugin, pas du canon)
- Les formes locales de gouvernement sous un gouverneur (monarchie, conseil de maisons, oligarchie de guildes…) et les seuils de classification sont des **conventions** du moteur pour décrire une carte FMG. Le canon laisse une grande liberté locale tant que la dîme est payée.
- Les lois `credo` et `technologie` résument des situations attestées (Credo impérial, monopole technique du Mechanicus, technologie hérétique) sous forme d'options ; leurs libellés sont du plugin.
- Les régimes « hors Imperium » (rebelle, culte genestealer au pouvoir, monde déchu, monde xenos) existent dans le canon ; leur découpage en options est du plugin.

## Ton
Grimdark : une bureaucratie écrasante, une foi qui console et qui tue, la peur de l'hérésie, du mutant et du xenos. L'Imperium tient par l'inertie, la dîme et la terreur ; le gouverneur est puissant chez lui et jetable pour Terra.

## Conseils de jugement
- Toujours fixer le grade de la dîme : c'est ce que Terra voit d'un monde.
- Le gouverneur a deux publics : ses maisons et guildes en bas, l'Administratum, les Arbites et l'Inquisition en haut.
- Les groupes idéologiques (séparatistes, cultes) sont souvent **cachés** : position `reprimee`, poids faible mais tendance à la hausse.
- Un monde isolé (frontière, Grande Faille) dérive : dîme en retard, psykers gardés sur place, cultes qui montent.

## Clichés à éviter
- Space Marines partout : ils sont rares et ne gouvernent presque jamais un monde ordinaire.
- Tous les impériaux fanatiques ou tous cyniques : la plupart obéissent par habitude.
- L'Inquisition qui débarque à chaque page.
- Le Chaos derrière toute crise : la plupart des crises viennent de la dîme, des maisons et de la misère.
- L'Imperium monolithique : Mechanicus, Ministorum, Administratum et nobles se disputent sans cesse.

## Sources consultées
- Lexicanum : [Imperial Tithe](https://wh40k.lexicanum.com/wiki/Tithes) · [Aptus Non](https://wh40k.lexicanum.com/wiki/Adeptus_Non) · [Civilised World](https://wh40k.lexicanum.com/wiki/Civilised_world) · [Feudal World](https://wh40k.lexicanum.com/wiki/Feudal_World) · [Class](https://wh40k.lexicanum.com/wiki/Class) · [Forge World](https://wh40k.lexicanum.com/wiki/Forge_World_(planet_class)) · [Shrine World](https://wh40k.lexicanum.com/wiki/Shrine_world) · [Knight World](https://wh40k.lexicanum.com/wiki/Knight_world) · [Planetary Defence Force](https://wh40k.lexicanum.com/wiki/SDF) · [League of Black Ships](https://wh40k.lexicanum.com/wiki/League_of_Black_Ships) · [Noble House](https://wh40k.lexicanum.com/wiki/Noble) · [Rogue Trader](https://wh40k.lexicanum.com/wiki/Rogue_Traders) · [Arbitrator](https://wh40k.lexicanum.com/wiki/Arbitrators) · [Genestealer Cult](https://wh40k.lexicanum.com/wiki/Genestealer_Cult)
- Warhammer 40k Wiki (Fandom) : [Hive City](https://warhammer40k.fandom.com/wiki/Hive_City)
- Ouvrages cités par ces pages : Warhammer 40,000 Rulebook 3e éd. p. 114-115 et 6e éd. p. 148 (dîme), Codex: Astra Militarum 6e éd. (« Raising the Tithe »), Codex Imperialis p. 34-35, Codex: Imperial Knights (8e éd.), Necromunda: Underhive.

## Contenu (gmworlds 0.11.0)
10 régimes, 12 organes législatifs décrits (`legislatifs` : nature, composition, désignation, rôle dans les lois), 6 domaines de lois propres à l'époque (plus ceux du socle), 16 groupes d'intérêt, un `glossaire` ; nombre de groupes d'une scène ajusté de +1 (`regles.richesse`).

## Partis et mouvements (gmworlds 0.12.0)
Partis interdits ou ordres religieux et factions de l'Imperium ; 8 types de mouvements (zélotes, purificateurs, ruches, sécession, culte genestealer, cultes de la ruine, Mécanicus, libres marchands). Chaque régime dit ses modes de partis possibles (`regimes[].partis`) ; les mouvements citent les lois qu'ils veulent et refusent.
