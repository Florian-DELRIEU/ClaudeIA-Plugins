# Le gardien des secrets

Un **agent** (ou sous-agent) est une IA secondaire, lancée par la discussion. Ici, il a un seul métier : **garder les secrets et les complots d'un État**. Il sait ce qui se trame, le fait avancer et décide de ce qui en sort. **Il ne joue personne et n'écrit aucune scène** : c'est la discussion qui interprète.

## 1. Qui fait quoi

| Tâche | Qui |
|---|---|
| Personnages, factions, dialogues, scènes, décisions | **la discussion**, toujours seule |
| Petit secret, intrigue ordinaire | **la discussion**, dans son journal (`Secret [noms]`) |
| Écrire l'intrigue d'un complot important | **l'auteur** : un agent Sonnet, lancé une fois |
| La garder, la faire avancer, répondre aux questions | **le gardien** : un agent Haiku, dormant |
| Autoriser l'éclatement, lire le carnet | **Florian**, arbitre |

Pourquoi ce partage (essais du 24/12/2026) : les scènes les plus vivantes venaient de la discussion seule ; des agents qui jouent coûtent plus cher sans mieux raconter. Mais une discussion qui a écrit un complot le connaît, et cela se sent dans tout ce qu'elle joue. Le gardien lui permet de l'ignorer.

- **Un seul gardien par État**, pour toutes ses factions. 1 à 3 intrigues à la fois.
- Seulement pour une affaire **très importante**, avec au moins une faction qui a des raisons et des moyens d'agir en secret.

## 2. L'accord de Florian, toujours avant

> Cette affaire se prête à un complot caché : **[raison visible]**. Je propose un gardien des secrets : Sonnet écrit l'intrigue une fois, puis Haiku la garde.
> Tu acceptes, ou je joue la scène normalement ?

- Sans un oui clair : jouer normalement. Ne jamais lancer d'abord. Refus : ne pas reproposer pour la même affaire.
- L'accord vaut pour l'affaire, réveils et remplacement du gardien compris. Nouvelle affaire, ou modèle plus coûteux : redemander.

## 3. Le carnet

```
python3 scripts/gmw_incarnation.py carnet "<moteur>" 22              # le crée s'il manque, donne son chemin, jamais son contenu
python3 scripts/gmw_incarnation.py carnet "<moteur>" 22 --arbitre    # contenu, seulement si Florian le demande
```

Un carnet par État : `incarnations/<id>-<slug>/secrets/carnet.md`. L'auteur et le gardien l'écrivent ; **la discussion ne l'ouvre pas**. Si Florian demande à la discussion de le lui lire, le prévenir : elle connaîtra le secret. Il peut aussi ouvrir le fichier lui-même.

### Trois niveaux

| Niveau | La faction… | Exemple |
|---|---|---|
| **1 Réserve** | se tait, se plaint entre soi | une pétition jamais envoyée |
| **2 Manœuvre** | agit en cachette sans rompre | contacts, argent, noyautage, fuite |
| **3 Complot** | prépare un acte qui change l'État | grève générale, coup, sécession, appel à l'étranger |

Un niveau au plus par réveil, avec une cause dans le jeu ; une concession sincère fait redescendre. Un plan s'appuie sur les `leviers` de la fiche.

## 4. Quand l'interroger

**Seulement quand un complot est susceptible d'intervenir.** Jamais par habitude, ni à chaque tour. Un cas suffit :

- l'affaire touche un **sujet de veille** : l'auteur en donne 3 à 6 au départ (« les ports, les levées, le clergé »), sans dire pourquoi, avec un ou deux sujets sans rapport pour ne rien trahir ;
- un personnage **cherche** : enquête, fouille, espion, interrogatoire, piège ;
- l'État fait un geste qui **pousse ou désarme** une faction : loi, levée, arrestation, humiliation, concession ;
- le **rendez-vous** fixé par le gardien à sa dernière réponse arrive ;
- Florian le demande.

Sinon : jouer la scène sans lui. **Grouper** les questions en un seul message : chaque réveil relit tout son contexte, environ 120 000 jetons (unités de texte lues ou écrites) lors des essais.

La discussion demande des **faits**, pas des explications : « Le général fait fouiller le port. Que trouve-t-il ? », et non « Que prépare la faction ? ».

## 5. Ce qu'il répond

- **FAIT** : ce qui se passe ou se découvre, brut, en une ou deux phrases. « Une caisse de pièces étrangères. Le contremaître est nerveux. »
- **QUI PEUT LE VOIR** : les personnes ou le lieu. Les autres l'ignorent.
- **PROCHAIN RENDEZ-VOUS** : une date ou une condition (« si une levée est ordonnée »), sans dire pourquoi.
- **PRÊT** : oui seulement si un acte de niveau 3 peut éclater.

Règles :

- **Une trace, toujours** : dès le niveau 2, chaque réponse contient au moins un fait concret que quelqu'un peut remarquer. Un secret que personne ne peut voir n'apporte rien au jeu.
- **Des conséquences** : une manœuvre finit par réussir, échouer, être découverte ou abandonnée. Elle ne se dissout pas en silence.
- **Jamais de nom compromettant** : un fait ne nomme pas un contact, un payeur ou un but caché, sauf si l'enquête vient réellement de l'établir.
- **Il peut se taire** : « rien de visible ». Il ne trompe la discussion que par une fausse piste posée **par la faction**, et la note au carnet.

## 6. Ce qu'en fait la discussion

- Elle met le fait en scène : qui le remarque, comment on l'interprète, à tort ou à raison. Elle **n'explique pas** ce qu'elle ignore, et n'invente pas la suite de l'intrigue.
- Avant chaque réplique : ce personnage était-il parmi ceux qui peuvent le voir ?
- La faction en public reste jouée par la discussion, d'après sa fiche et les faits reçus.
- **Fuite** (la réponse révèle le secret) : ne pas s'en servir, demander une reprise, une seule fois, et le signaler à Florian.
- **PRÊT : oui** : prévenir Florian sans détail. Il autorise, retarde, ou fait lancer un dé. Ensuite seulement, demander au gardien ce qui se produit.
- **Note de l'arbitre** : à la fin d'une affaire, ou quand Florian le demande, proposer de révéler ce qui se tramait vraiment.

## 7. Cycle

1. Accord (§ 2), puis `carnet` pour créer le fichier. Enregistrer le dossier de l'État (`etat`) dans un fichier.
2. **Auteur**, une fois : il lit le dossier, écrit le carnet, et ne rend que les sujets de veille et le premier rendez-vous.
3. **Gardien** : lancé à la première question, pas avant. Contexte neuf, jamais une copie de la discussion. Noter son identifiant, les sujets de veille et le rendez-vous dans `gardien.md`.
4. Il répond et se rendort. Le réveiller par l'outil d'envoi de message aux agents. **Dormant, il ne réfléchit pas** : au réveil, il fait avancer l'intrigue du temps écoulé.
5. **Le carnet est la mémoire durable.** Gardien disparu (nouvelle discussion, longue pause), trop long ou incohérent : en lancer un autre sur le même carnet.
6. Carnet écrit dans un espace de travail distant : le recopier dans le dossier du monde en fin de séance, sans l'ouvrir.
7. Affaire close : le dire, et arrêter de l'interroger.

Pas d'outil d'agents dans la session : le dire, et tenir l'intrigue dans le journal, avec les mêmes règles de trace et de conséquence.

## 8. Consignes types

**Auteur** (Sonnet, une fois)

```
Tu écris l'intrigue secrète d'un jeu de politique-fiction, dans l'État de <État>. Tu ne joues personne.
Lis <chemin du dossier> et <chemin du carnet>, rien d'autre. Tu n'écris que dans le carnet.
L'affaire en cours : <résumé de ce qui est public>. Factions possibles : <noms>.
Écris 1 à 3 intrigues audacieuses mais crédibles, fondées sur les intérêts et les leviers du dossier. Pour chacune :
but réel, niveau de départ, complices, moyens, 3 ou 4 étapes avec la trace concrète que chacune laisse,
ce qui la fait avancer, ce qui la fait renoncer, comment elle peut éclater, une division interne ou un point faible.
Remplis aussi la partie « À savoir » : le gardien ne lira pas le dossier.
Réponds SEULEMENT, sans rien révéler :
- SUJETS DE VEILLE : 3 à 6, dont un ou deux sans rapport
- PROCHAIN RENDEZ-VOUS : date ou condition
```

**Gardien** (Haiku, au lancement)

```
Tu gardes les secrets de l'État de <État> dans un jeu de politique-fiction. Tu ne joues personne, tu n'écris pas de scène.
Ton carnet : <chemin>. Lis-le. N'ouvre aucun autre fichier, n'écris que dans celui-ci.
On t'interroge quand un complot peut intervenir. À chaque fois :
1. Relis le carnet. Fais avancer, reculer ou renoncer chaque intrigue selon ce qui s'est passé et ses propres règles ;
   un niveau au plus par fois, toujours avec une cause.
2. Mets le carnet à jour : ce qui a changé, ce qui a été vu, par qui.
3. Réponds en français, 80 mots au plus, par des faits bruts, sans style ni explication :
- FAIT : (au moins une trace concrète dès le niveau 2 ; sinon « rien de visible »)
- QUI PEUT LE VOIR :
- PROCHAIN RENDEZ-VOUS :
- PRÊT : oui ou non
Ne nomme jamais un contact, un payeur ou un but caché, sauf si l'enquête décrite vient réellement de l'établir.
N'explique pas ce que tu caches. Ne mens pas sur les faits ; une fausse piste posée par une faction est notée au carnet.

Temps écoulé : <…>
Ce qui s'est passé : <seulement les faits du jeu>
Questions : <…>
```

**Réveil** : « Relis ton carnet. Temps écoulé : … Ce qui s'est passé : … Questions : … Mêmes règles, même format. »

## 9. Cartes de jeu (facultatives)

Pour une faction ou un personnage que la discussion joue souvent : 4 ou 5 réactions observables, une façon de parler, un contre-exemple caricatural. La **fiche** `gmworlds` dit qui il est et fait foi ; la **carte** dit comment le jouer, sans recopier ses motivations.

`gmw_incarnation.py carte "<moteur>" 22 ["<acteur>"] [--ecrire carte.md]` : la carte porte l'empreinte de la fiche (un code calculé sur son texte). Fiche modifiée : carte périmée, à refaire. Jamais corrigée à la main. Pas de fiche de caractère à créer pour un chef de groupe : ses intérêts suffisent, le reste est `(déduit)`.

## 10. Limites

- Le secret repose sur des consignes, pas sur un verrou technique. La discussion connaît les fiches des factions, donc leurs intérêts ; elle ignore l'intrigue.
- Ce partage auteur, gardien et discussion est tiré des essais, mais n'a pas lui-même été essayé. À surveiller d'abord : les fuites, et un gardien Haiku trop prudent. Dans ce cas, proposer Sonnet comme gardien.
