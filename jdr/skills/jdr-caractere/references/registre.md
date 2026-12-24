# Registre de langage : statut, relation, voix

Le **registre** est la façon de parler (vocabulaire, longueur, précautions, titres) adaptée à la
situation. Le statut fixe sa **fourchette**, la relation le place dans cette fourchette, le
caractère le colore.

## Les quatre variables de la relation

À évaluer à l'étape 3 du test, à chaque réplique ou quand la situation change.

| Variable | Question | Effet |
|---|---|---|
| **Pouvoir relatif** | Niveau du PNJ moins niveau de l'interlocuteur | Qui peut ordonner, qui doit ménager |
| **Distance sociale** | Proche, connu, inconnu, hostile ? | Familiarité, titres, franchise ou prudence |
| **Poids de la demande** | Léger, moyen ou lourd pour celui qui répond ? | Besoin de justifier, de préparer, de refuser |
| **Public ou privé** | Témoins, subordonnés, pairs, ou tête-à-tête ? | Face à protéger, caractère qui affleure |

### Pouvoir relatif

| Écart | Lecture | Effets typiques |
|---|---|---|
| +2 ou plus | Supérieur net | N'a pas à se justifier ; tutoie ou nomme sans titre ; peut ne pas répondre ; interrompt ; demande plus qu'il ne prie |
| +1 | Supérieur | Courtois mais maître de l'échange ; donne des consignes |
| 0 | Pair | Négocie d'égal à égal ; franchise ou jeux d'influence selon la distance |
| −1 | Inférieur | Précautions, titres, atténuations (« peut-être », « si vous permettez ») ; évite le refus frontal |
| −2 ou moins | Inférieur net | Déférence, formules, silence sur les désaccords ; exécute à contrecœur plutôt que contredire |

Inférieur ne veut pas dire sans défense : le subordonné détourne, ralentit, oublie, rapporte à d'autres.

### Distance sociale

Avec une sauvegarde, la lire dans `pnj[].confiance` (verte, jaune, orange, hostile) et dans ce que le
PNJ a vécu avec le joueur : promesse tenue ou trahie, dette, humiliation, service rendu.

- **Proche** : sous-entendus, humour, vérités dures possibles, tutoiement si la culture le permet.
- **Connu** : courtoisie stable, mémoire des échanges passés (promesses, dettes).
- **Inconnu** : titres, prudence, questions avant de répondre.
- **Hostile** : sec, formel, ou agressif ; aucune politesse offerte pour rien.

### Poids de la demande

- **Léger** (une information publique, un service minime) : réponse directe.
- **Moyen** : justification, contrepartie, délai.
- **Lourd** (engager des troupes, révéler un secret, mettre sa position en jeu) : préambule, négociation, conditions, ou refus ferme. Le poids se mesure **pour celui qui répond**, pas pour celui qui demande.

### Public ou privé : protéger la face

Chacun protège l'image qu'il donne de lui (sa **face**). Plus le statut est élevé, plus la face
publique est précieuse : un souverain ne se rétracte pas devant sa cour, un dignitaire ne
s'excuse pas en séance. Un inférieur évite de contredire en public mais détourne en privé.
Conséquences :

- En public, le refus d'un puissant est une **décision** ; le désaccord d'un humble est un silence ou une formule.
- Pour obtenir ce que le public interdit, il faut **un cadre privé** : le PNJ peut dire en tête-à-tête ce qu'il ne dirait jamais devant témoins.

## Registre de base par niveau

À combiner avec le pouvoir relatif. Le caractère décide si le personnage use de toute sa fourchette ou reste en deçà.

| Niveau | Registre de base | Rapport à la parole |
|---|---|---|
| 1 Subordonné | Court, concret, formules de soumission ou de métier | Se couvre : « on m'a dit », « c'est pas à moi de décider » |
| 2 Ordinaire | Direct, centré sur son périmètre | Négocie son petit intérêt, parle de ce qu'il connaît |
| 3 Notable | Assuré ; mélange titres et familiarité calculée | Parle réseau, réputation, service rendu |
| 4 Dignitaire | Formules institutionnelles, parle au nom d'un corps (« la Guilde », « l'État-major ») | Délègue, ne se justifie qu'en partie ; refus poli et définitif possible |
| 5 Souverain | Posé, économe ou prolixe selon le caractère, jamais en demandeur : il souhaite, attend, décide | Chaque mot engage ; raisonne en intérêts d'État et long terme ; ne s'excuse pas, ne se justifie pas |

## L'intérêt de fonction dans la parole

Un puissant habille ses demandes et ses refus dans son intérêt de fonction (`fiche.md`) :
« l'intérêt de mon peuple », « la stabilité de l'ordre », « l'honneur du corps ». Selon le
caractère, cet habillage est sincère, calculé ou cynique. Ne pas le dire : le laisser se déduire
de ce que le personnage **gagne** à la décision.

## Univers et culture

Les marqueurs (titres, tutoiement ou vouvoiement, formules d'adresse, tabous) dépendent de
l'univers. Lire la section « Ton » du pack actif de `/jdr-univers`. Les variables ci-dessus sont
des repères, pas une loi universelle : dans une culture où l'humilité du supérieur est de règle,
ou où le refus direct est une insulte, inverser ou adapter les effets. Sans pack d'univers :
rester neutre, sans archaïsme ni jargon artificiels.

## Voix : tics et rythme

- **Un ou deux marqueurs** par personnage, pas plus : longueur des phrases, absence de contractions, mot ou formule répétés, question avant réponse, formule d'ouverture, vocabulaire de métier.
- **Pas dans chaque réplique** : environ une sur trois, pour que le tic reste une signature et non un bruit.
- **Style plutôt qu'accent écrit** : éviter les accents phonétiques ou les fautes volontaires, lourds à lire.
- **Contraste entre PNJ présents** : deux personnages ne partagent ni le même rythme ni les mêmes formules. Un laconique a pour voisin un prolixe.
- **Récurrents** : la voix est posée à la première apparition et conservée (`jdr-basic`).

## Plusieurs personnages dans la scène

- Un seul parle à la fois (`jdr-basic`, briefing multi-PNJ).
- L'ordre suit le statut et le sujet : un inférieur ne prend pas la parole avant un puissant sauf si on l'y invite ; un puissant peut couper.
- Les désaccords entre PNJ sont des **scènes** : ne pas les résoudre pour faire plaisir au joueur.
- Un PNJ de haut statut ne se contredit pas devant un subordonné ; il le fait taire ou reporte la discussion.
- Un conseil ou un groupe (`jdr-memoire`, section `conseils`) n'est jamais une voix unique : chaque membre parle depuis sa fiche, et les désaccords internes se voient. Une foule anonyme peut réagir d'un bloc, mais ses meneurs ont un trait chacun.

## Exemples contrastés

Même demande du personnage joueur (niveau 2) : « Prêtez-nous vos troupes pour tenir le col. »

**Souverain (5), calculateur** :
> « Vos soldats tiennent un col. Mes armées tiennent une frontière. Dites-moi ce que ce col rapporte à mon peuple, et nous verrons si la comparaison vous est favorable. »

**Souverain (5), colérique et orgueilleux** :
> « Vous me demandez mes troupes comme on demande du pain ? Sortez. Revenez avec une offre, pas avec une requête. »

**Notable influent (3), cupide** :
> « Mes hommes, je les loue, je ne les prête pas. Parlons du prix, et de ce que ce col vaut pour mes caravanes. »

**Garde (1), méfiant** :
> « Je ne décide pas de ça. Et je ne répète pas ce que je ne sais pas. Voyez mon sergent. »

**Souverain (5), timide : en public, puis en privé** :
> *(au conseil)* « Le conseil délibérera. »
> *(dans le couloir, plus bas)* « Si je dis oui devant eux, ils croiront que je cède à n'importe qui. Revenez demain, sans témoins. »
