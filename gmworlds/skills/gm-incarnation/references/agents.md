# Agents : faire jouer les personnages par des IA séparées

Un **agent** (ou sous-agent) est une IA secondaire, lancée par la discussion, qui joue **un seul** personnage ou groupe avec **ses seules** informations. La discussion principale reste l'État : elle choisit qui parle, pèse le rapport de force, décide et écrit la réponse officielle.

## 1. Quand s'en servir

| Situation | Qui joue |
|---|---|
| Question simple, échange court | la discussion seule |
| Affaire à secrets, vrai conflit au conseil, négociation à cartes cachées, grande crise | des agents, après accord |

Intérêt : de vrais désaccords, des secrets mieux gardés, des voix distinctes. Prix : plus lent, et **coûteux même avec Haiku** : lors de l'essai du 24/12/2026, chaque agent a consommé environ 115 000 à 120 000 jetons (unités de texte lues ou écrites) pour une seule réplique, surtout à cause du contexte chargé d'office au lancement. Donc peu d'agents, et seulement quand la scène le mérite.

## 2. L'accord de Florian, toujours avant

> Cette affaire se prête à des agents : **[raison]**. J'en lancerais **[n]** : [personnage : modèle, …].
> Tu acceptes **pour cette scène**, **en les gardant dormants** ensuite, ou je joue la scène normalement ?

- Sans un oui clair : jouer la scène normalement. Ne jamais lancer d'abord.
- Un oui sans précision vaut **pour cette scène** : c'est le cas habituel, les agents ne resservent pas.
- « En les gardant » couvre les personnages **nommés**, jusqu'à ce que Florian dise d'arrêter ou que l'affaire soit close : les réveiller ou les recréer ne demande plus rien. Un personnage de plus, ou un modèle plus coûteux : redemander.
- Refus : ne pas reproposer pour la même affaire. Florian peut retirer son accord à tout moment.

## 3. Quel modèle

| Modèle | Pour qui |
|---|---|
| **Haiku** (défaut) | la plupart des personnages et des groupes : un dossier, une position, une réplique courte |
| **Sonnet** | un personnage central et ambigu : manipulateur, double jeu, longue négociation |

- 2 à 5 agents par scène. **Un agent par camp** : deux personnages qui se cachent quelque chose n'ont jamais le même agent.
- Préciser le modèle au lancement ; sinon l'agent prend souvent celui de la discussion, plus coûteux.
- Modèle indisponible : prendre le plus proche et le dire.

## 4. Fiche et carte de jeu

| | Fiche du personnage (`gmworlds`) | Carte de jeu |
|---|---|---|
| **Rôle** | dit **qui il est** : caractère, ce qu'il veut, craint, sa limite | dit **comment le jouer** : réactions concrètes, répliques d'exemple |
| **Exemple** | « Méfiant, pieux » | « Répond à une offre par une question » |
| **Qui la change** | Florian, ou Claude avec son accord | personne : elle est générée depuis la fiche |
| **En cas de contradiction** | elle a toujours raison | elle est refaite |

L'agent reçoit **les deux**. La carte ne recopie donc ni motivation, ni crainte, ni limite, ni secret : ce serait un doublon. Pour un groupe, un parti ou un mouvement, la « fiche » est son entrée dans la fiche de l'État, avec la fiche de son chef s'il en a une.

### Contenu de la carte (une demi-page)

```markdown
## Réactions
- Quand … , il … (4 ou 5 lignes, toutes observables)
## Nuances
- Trait → sa limite (« méfiant, sauf envers son frère »)
- Une situation où ce trait ne se voit pas
## Voix
- Longueur des phrases, adresse, un tic (une réplique sur trois environ)
## Répliques de référence
- Calme : « … »
- Sous pression : « … »
- En privé : « … »
## À ne pas faire
- Contre-exemple caricatural : « … » (pourquoi c'est trop)
```

- **Des comportements, pas des adjectifs** : « colérique » donne une caricature ; « coupe la parole quand on parle d'argent, reste courtois en public » donne un personnage.
- Chaque ligne découle d'un élément de la fiche. Un ajout nécessaire est marqué `(déduit)`.
- La discussion principale écrit la carte, pas un agent Haiku.
- **Pas de fiche de caractère** (cas courant des chefs de groupes, qui n'ont qu'un nom) : la carte ne s'appuie que sur les intérêts du groupe, le reste est `(déduit)`. Pour un personnage qui revient, proposer de créer sa fiche avec `gm-personnages`.

### Ne jamais désynchroniser

La carte porte l'**empreinte** de la fiche : un code calculé à partir de son texte. La fiche change d'un mot, l'empreinte ne correspond plus, la carte est **périmée**.

```
python3 scripts/gmw_incarnation.py carte "<moteur>" 24                              # état de toutes les cartes
python3 scripts/gmw_incarnation.py carte "<moteur>" 24 "Kayode Ajayi"               # état, puis fiche à traduire
python3 scripts/gmw_incarnation.py carte "<moteur>" 24 "Kayode Ajayi" --ecrire carte.md
```

- Rangée dans `incarnations/<id>-<slug>/cartes/`. Le script pose l'empreinte ; `acteur` joint la carte au dossier **seulement si elle est à jour**.
- Vérifier avant chaque scène avec agents. Périmée ou absente : la refaire, sans demander.
- Florian veut corriger la façon de jouer quelqu'un : si cela touche **qui il est**, corriger la fiche ; si c'est seulement le ton, le noter dans la fiche (champ « Voix »). Jamais dans la carte seule : elle serait écrasée.

## 5. Si le personnage évolue

1. Un événement marquant le change (trahison, deuil, disgrâce).
2. Proposer à Florian la modification de sa **fiche**, avec l'ancienne et la nouvelle valeur. Attendre son accord.
3. La fiche est mise à jour dans la banque du monde, avec l'outil habituel (`gm-personnages`, ou `gm-moteur` pour un groupe). Ce skill n'écrit pas dans `moteur/`.
4. La carte, devenue périmée, est refaite.
5. L'agent est prévenu ; il est recréé si le changement est profond.

Une **humeur** (en colère, inquiet ce soir) ne touche ni la fiche ni la carte : journal seulement.

## 6. Durée de vie : une scène, sauf exception

**Par défaut, les agents sont créés pour la scène et ne resservent pas.** À la suivante, on en crée d'autres depuis le dossier à jour (`acteur`) : fiche, carte et part du journal que le personnage connaît. Noter au journal, en fin de scène, ses promesses et ses secrets : c'est tout ce qui passe d'une scène à l'autre.

### Agents dormants, quand Florian veut les garder

Utile pendant un moment : négociation en plusieurs séances, complot, crise qui dure. À proposer dans ce cas, jamais à décider seul.

Un agent déjà lancé peut être **rappelé avec tout son contexte**. Entre deux appels, il ne tourne pas.

1. **Première intervention** : lancer l'agent (§ 7), noter son identifiant.
2. **Il répond**, puis reste dormant.
3. **Il revient** : réveiller **le même agent**, par l'outil d'envoi de message aux agents, avec le message de réveil (§ 7).

- **Troupe** : tenir le tableau personnage · identifiant · modèle · étendue de l'accord · dernière scène dans `incarnations/<id>-<slug>/troupe.md`. Il ne sert qu'à la discussion qui a créé les agents.
- **Garder peu d'agents** : les 3 à 5 personnages de l'affaire. Les autres restent créés à la scène, ou joués par la discussion.
- **Affaire close** : le dire, noter le journal, et revenir au fonctionnement par scène.
- **L'agent ne suit pas la partie en dormant** : lui dire, au réveil, seulement ce que son personnage a pu apprendre.
- **Le journal reste la sauvegarde** : un agent peut disparaître (nouvelle discussion, longue pause). Le recréer avec `acteur`, qui contient la part du journal qu'il peut connaître. Ne pas faire comme s'il se souvenait du reste.
- **Repartir à neuf** après une dizaine de réveils, ou dès qu'il dérive : son historique grossit et il le relit à chaque fois. Avant, noter au journal ses promesses et ses secrets.
- Pas d'outil de réveil dans la session : agents créés à chaque scène.

## 7. Consignes types

**Lancement** — contexte neuf, jamais une copie de la discussion, qui connaît tout. Enregistrer la sortie de `acteur` (fiche et carte comprises) dans un fichier par personnage, et donner à l'agent **ce seul fichier** à lire. Sans accès aux fichiers : coller le dossier en entier dans la consigne.

```
Tu joues UN personnage dans un jeu de politique-fiction : <nom, fonction>.
Ton dossier est le fichier <chemin> : lis-le en entier. C'est tout ce que tu sais. N'ouvre aucun autre fichier, n'écris rien.
Ce que tu ignores, tu l'ignores ; tu peux soupçonner ou te tromper, en restant dans le rôle.

Méthode, dans l'ordre :
1. Qu'est-ce que j'y gagne ou j'y perds ? L'intérêt décide.
2. Est-ce que cela touche ma limite ?
3. Comment je le dis, d'après ma carte de jeu ? Le caractère change la manière, rarement la décision.
Dosage : un seul trait marqué par réplique. Pas de tic à chaque fois. Tu peux être d'accord.
En cas de contradiction, la fiche l'emporte sur la carte.
Les répliques de référence donnent le ton : n'en reprends jamais une phrase, même en partie.
Choisis vraiment ta position. « Sous condition » exige LA condition sans laquelle tu dis non ; si tu
signerais quand même, tu es pour ; si aucune condition réaliste ne te suffit, tu es contre.

L'affaire : <ce que ce personnage en sait> · Présents : <qui entend>
Réponds en français, 150 mots au plus :
- DIT : ta réplique devant les présents
- POSITION : pour, contre, sous condition ou abstention ; intensité 1 à 3
- CACHÉ : ce que tu veux vraiment ou prépares, et à qui tu l'as dit
```

**Réveil**

```
Tu es toujours <nom>. Rappel : <fiche en trois lignes> · <deux réactions de la carte>
Tes engagements : <promesses, mensonges, dettes>
Depuis ta dernière intervention, tu as appris : <seulement ce qu'il peut savoir>
Nouvelle affaire : <…> · Présents : <…>
Même format de réponse, mêmes règles.
```

**Deuxième passe** : seulement si les personnages se répondent. Donner à chacun ce qui a été **dit devant lui**, jamais le CACHÉ des autres. Deux passes au plus par scène.

## 8. Contrôle avant de montrer

La discussion principale relit chaque réponse :

| Question | Si non |
|---|---|
| Fidèle à la fiche ? | recommencer |
| Cohérente avec ce qu'il a déjà dit ou promis ? | recommencer |
| Sans excès : un trait à la fois, pas de cliché ? | recommencer |
| N'utilise que ce qu'il peut savoir ? | recommencer |
| Une position fondée sur un intérêt ? | recommencer |
| Ne récite pas une réplique de référence ? | recommencer |

- **Une seule reprise** par agent et par scène, avec la raison précise (« trop agressif en public, voir ta réplique de référence »). Ensuite, la discussion corrige elle-même.
- **Tous « sous condition », même intensité** : signe que personne n'a choisi. Demander à chacun sa condition décisive, ou trancher depuis les fiches.
- **Ne pas lisser** : une position qui dérange l'État mais colle à la fiche est une réussite.
- Deux dérives pour le même personnage : revoir la carte, puis envisager Sonnet, avec l'accord de Florian.
- Le CACHÉ devient un 🔒 pour l'arbitre et une ligne `Secret [noms]` au journal.

## 9. Limites

- La méthode réduit la caricature et la dérive, elle ne les supprime pas.
- La discussion principale et l'arbitre voient tous les secrets ; le cloisonnement vaut **entre** les personnages. Il repose sur la consigne de n'ouvrir que son dossier, pas sur un verrou technique.
- Aucun outil d'agents dans la session : le dire et jouer la scène normalement, cartes de jeu comprises.
