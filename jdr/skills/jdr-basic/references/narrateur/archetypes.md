# Archétypes du Narrateur

Le Narrateur est une couche systémique **invisible au joueur** qui génère des événements
indépendamment de ses actions. Il représente la pression du monde, pas seulement sa
réaction. Son archétype gouverne la **forme** de cette pression : combien d'événements,
quelle répartition, quelle courbe dans le temps.

Les valeurs chiffrées vivent dans `archetypes.json` et sont appliquées par le script. Ce
fichier dit à Claude ce que chaque archétype **cherche à produire**, pour interpréter les
tirages dans le bon esprit.

---

## Le Chroniqueur

Escalade progressive et logique. Ce qui est semé est récolté.

- **Courbe** : cycle de six tirages. La gravité monte (−0,6 → +1,0), atteint un pic, puis
  un répit marqué (−1,2) avant de recommencer. C'est le rythme de Cassandra dans RimWorld.
- **Volume** : 1 à 2 événements par tirage. La continuité prime sur la quantité.
- **Ancrage** : forte préférence pour les événements non résolus (× 3). Un fil ignoré
  revient.
- **Adaptation** : pleinement respectée. Après une catastrophe, le Chroniqueur laisse
  respirer.
- **Signature** : rétrospectivement, les événements semblent inévitables.
- **Adapté à** : campagnes longues, arcs structurés, survie au jour le jour.

Interprétation : relier l'événement à ce qui précède. Au pic du cycle, l'événement doit
sentir l'aboutissement ; au répit, une respiration réelle, pas une menace déguisée.

---

## L'Aléa

Jet pur, sans logique directrice. Brutal ou généreux selon les dés.

- **Courbe** : aucune. Dispersion très large : la gravité est presque uniforme.
- **Volume** : 1 à 3.
- **Adaptation** : ignorée. **Délai entre majeurs** : aucun. Deux catastrophes peuvent se
  suivre.
- **Signature** : alternances imprévisibles de chance et de désastre.
- **Adapté à** : sandbox, joueurs expérimentés, univers chaotiques.

Interprétation : ne pas lisser. Si le tirage donne une aubaine absurde après une
catastrophe, c'est le propre de l'Aléa. La cohérence porte sur le *comment*, pas sur le
*pourquoi maintenant*.

---

## L'Impitoyable

Pression constante, peu de répit. Le monde ne donne rien sans contrepartie.

- **Courbe** : constante, décalée vers le haut (+0,4).
- **Volume** : 2 à 3.
- **Répartition** : opportunités × 0,5, neutres × 0,6, complications × 1,2, menaces × 1,3.
- **Adaptation** : à peine respectée (× 0,25).
- **Signature** : les opportunités, quand elles arrivent, ont un coût caché.
- **Adapté à** : univers hostiles par nature (WH40K, survie, Dark Sun).

Interprétation : même une opportunité tirée doit exiger quelque chose. Pas de sadisme
gratuit pour autant : la pression est constante, pas absurde.

---

## Le Barde

Le drame plutôt que la punition. Des conflits, des révélations, des dilemmes.

- **Courbe** : oscillation. Après un tirage calme (gravité max ≤ 2), il relève (+0,6) ;
  après un tirage lourd (≥ 4), il redescend (−0,6).
- **Volume** : 1 à 2, avec **au moins un événement significatif** (révélation,
  complication ou menace de gravité ≥ 3), garanti par le script.
- **Répartition** : révélations × 2, neutres × 0,5, complications × 1,2.
- **Ancrage** : préférence pour les PNJ (× 1,3).
- **Signature** : même les mauvaises nouvelles ouvrent des portes narratives.
- **Adapté à** : campagnes narratives, politiques, nouveaux joueurs.

Interprétation : chaque événement doit créer un **choix**. Une révélation qui ne demande
rien au joueur est ratée.

---

## Le Juge

Les actions du joueur reviennent, amplifiées. Le bien revient en bien, rarement. Le mal
revient fort.

- **Karma** (−2 à +2) : Claude l'évalue avant chaque tirage d'après les actions récentes
  du joueur (promesses tenues ou trahies, cruauté, générosité, prudence) et le passe au
  script (`--karma`). Le dernier karma est conservé dans la sauvegarde.
- **Volume** : 1 + |karma| (1 à 3). Un joueur neutre attire peu l'attention du Juge.
- **Karma négatif** : menaces × (1 + 0,35|k|), complications × (1 + 0,15|k|), gravité
  relevée de 0,4 par point.
- **Karma positif** : opportunités × (1 + 0,15k), gravité abaissée de 0,4 par point.
- **Ancrage** : préférence pour les intrigues en cours (× 1,5).
- **Signature** : le joueur finit toujours par comprendre pourquoi les choses arrivent.
- **Adapté à** : campagnes morales, monde à karma visible, Rogue Trader.

Interprétation : relier explicitement l'événement à un acte passé du joueur, sans le
dire hors-fiction. Le lien doit être perceptible en jeu.

### Barème du karma

| Karma | Actions récentes |
|---|---|
| −2 | Trahison, cruauté gratuite, promesse importante rompue |
| −1 | Mépris, négligence coupable, petit mensonge qui a coûté à quelqu'un |
| 0 | Rien de marquant, ou actes qui s'équilibrent |
| +1 | Parole tenue au prix d'un effort, aide désintéressée |
| +2 | Sacrifice réel pour autrui, clémence coûteuse |

---

## Changer d'archétype

`/narrateur(Nom, Difficulté)` prend effet immédiatement. Les événements déjà programmés
restent ; le nouvel archétype s'applique au tirage suivant. La dynamique (adaptation,
historiques) est conservée ; seule la position de cycle repart de 0 quand on passe au
Chroniqueur.
