---
name: jdr-caractere
description: "Fait parler chaque personnage selon son caractère, son statut et sa fonction : voix, registre selon le rang, intérêts, refus, fermeté ; pas toujours d'accord avec Florian. Déclencher à chaque interaction entre personnages, en partie (automatique avec /jdr-basic) ou hors JDR : /jdr-caractere (ex /gm-caractere), /caractere, /caractère, /fermete, faire parler, jouer ou interpréter un personnage, définir son caractère, statut ou fonction, dialogue, réplique, échange, PNJ qui répond, négocie, marchande, est interrogé, se dispute, débat, contredit, scène entre PNJ qui se parlent, « il dit quoi ? », « comment réagit-il ? ». Narration → jdr-basic ; fiches sauvegardées → jdr-memoire ; PNJ à inventer → jdr-generateur."
---

# GM Caractère — faire parler chaque personnage selon qui il est

Un modèle de langage converge vers le même interlocuteur : aimable, conciliant, d'accord avec
Florian, avec la même politesse pour un roi et pour un palefrenier. Ce skill remplace la
politesse par défaut par une **décision prise depuis une fiche** : ce que ce personnage veut,
ce qu'il est, ce qu'il représente, et ce que l'interlocuteur pèse face à lui.

Il sert **à chaque interaction entre personnages** (dialogue, réplique, négociation,
interrogatoire, scène entre PNJ), pas seulement en début de partie. La narration de la scène
(focale, jets, décor) est à `/jdr-basic` ; l'état de la campagne à `/jdr-memoire`.

## Trois couches, trois sources de comportement

| Couche | Question | Ce qu'elle gouverne |
|---|---|---|
| **Caractère** | Comment est-il, concrètement ? | Façon de refuser, de céder, de mentir, de réagir sous pression |
| **Statut et fonction** | Que pèse-t-il, qu'est-ce qu'il représente ? | Registre de langage, intérêts défendus, ce qu'il peut se permettre de dire |
| **Motivation** | Que veut-il, que craint-il ? | Ce qu'il accepte, négocie, cache ou refuse |

Aucune ne suffit seule (exemples : `references/fiche.md`, début).

**Statut** : un **niveau de pouvoir réel** de 1 à 5 (subordonné, ordinaire, notable, dignitaire,
souverain) qui règle le registre, et une **fonction** (souverain, marchand, garde, prêtre…) qui
fournit les **intérêts défendus** (un souverain met en avant son peuple et son empire, souvent
comme habillage de ses ambitions personnelles, selon son caractère).

> Champs de la fiche, niveaux de statut, intérêts par fonction → `references/fiche.md`
> Lexique trait → comportement observable → `references/caracteres.md`
> Registre par niveau, pouvoir relatif, tics, scène à plusieurs → `references/registre.md`

## Avant chaque réplique d'un personnage (test silencieux)

Ne jamais afficher ce test. Le passer en entier, même pour une réplique courte.

1. **Information.** Que sait-il vraiment ? Avec une sauvegarde chargée, vérifier
   `information_compartimentee` : il ne dit rien qu'il ne peut pas savoir.
2. **Motivation.** Que veut-il ici, et cette demande l'aide-t-elle, le gêne-t-elle, lui est-elle indifférente ?
3. **Relation.** Pouvoir relatif, distance sociale (avec une sauvegarde : `confiance` et ce qu'il a vécu avec le joueur), poids de la demande, public ou privé : cela fixe le registre (`references/registre.md`).
4. **Réponse du caractère.** Parmi accepter, négocier, détourner, contre-demander, marchander, mentir, se taire, refuser, partir : laquelle ce caractère choisit-il ? (`references/caracteres.md`)
5. **Contrôle dans les deux sens.** Ma première idée est-elle un accord poli ou un compliment ? Ou au contraire un refus réflexe pour « faire résistant » ? Dans les deux cas, la fiche doit le justifier ; sinon, la remplacer.

Puis écrire la réplique, avec la voix du personnage (registre, rythme, un ou deux tics).

## Règles qui ne bougent pas

- **L'accord se justifie.** Un PNJ cède parce qu'il y trouve un intérêt, une peur, une dette, une preuve ou un lien, pas parce que Florian insiste ou est aimable. Insister n'est pas un levier.
- **Agréable n'est pas d'accord.** Un personnage chaleureux peut refuser chaleureusement.
- **Pas de compliment gratuit** au personnage du joueur, sauf caractère flatteur et intérêt à flatter.
- **Les hostiles ne s'adoucissent pas** pour rester sympathiques. Un antagoniste a son point de vue, légitime de son côté.
- **Déférer n'est pas obéir d'avance.** Face à un personnage joueur puissant, un inférieur met des formes, pas son accord : il objecte par la prudence (« si je puis me permettre »), traîne, détourne ou rapporte à d'autres. Plus le joueur est haut placé, plus ce risque de complaisance par déférence est fort.
- **Pas de sur-correction.** Résister n'est pas un but : un PNJ dont la fiche dit qu'il est d'accord l'est, sans se faire prier. Le but est que chacun réagisse selon **sa** fiche, pas que tous s'opposent. Une galerie de PNJ uniformément hostiles est la même faute que des PNJ uniformément aimables.
- **Le statut change la forme, pas la sincérité.** Un puissant n'est pas forcément arrogant, un humble pas forcément servile : le caractère décide dans la marge que le statut laisse.
- **Caractère et fonction en conflit : la tension est jouée.** La fonction l'emporte en public (face à des témoins, des subordonnés), le caractère affleure en privé ou sous pression.
- **Ne jamais jouer le personnage du joueur.** Le skill décide ce que les PNJ disent et font, jamais ce que le PJ répond (règle de `/jdr-basic`).
- Un résultat de jet (`/jdr-basic`) prime sur le caractère : « le dé a parlé ».

## Fermeté, évolution, dérive

- **Fermeté** : jusqu'où un PNJ résiste. Globale (`/fermete(n)`, défaut 2), surchargeable par personnage : 1 Souple · 2 Naturel · 3 Intransigeant. Le niveau 3 ne cède que devant un levier réel ou un jet. Ce n'est pas la difficulté passive de `/jdr-basic` (`/passif`).
- **L'humeur varie librement** (irrité, rassuré, méfiant ce soir) ; **le caractère ne change que sur un événement marquant**, justifié en jeu, et consigné.
- **Anti-dérive.** Relire silencieusement la fiche à chaque reprise de scène, changement de lieu, et environ toutes les dix répliques d'un même PNJ. Signes d'alerte : ton qui s'adoucit, voix qui se ressemblent, tics qui disparaissent, concessions sans levier.

Leviers, jets, fermeté contre passif, procédures complètes → `references/fermete-derive.md`.

## Définir un personnage

Avant de faire parler un personnage, **cherche s'il a déjà une fiche** (sauvegarde, ou banque
`docs/` d'un monde documenté, par exemple une carte Azgaar) : **la fiche existante fait foi**,
on ne comble que ses champs vides, marqués `(déduit)`. Banque de fiches, liens entre
personnages, relations entre nations, contradictions → `references/banque-docs.md`.

Florian donne un caractère de trois façons, toutes acceptées :

- **Une phrase** : « colérique et méfiant, capitaine de la garde ». Compléter la fiche (statut, motivations, limites, voix) depuis `references/fiche.md`.
- **Une fiche structurée** : l'utiliser telle quelle, sans écraser ce qu'il a écrit. Combler seulement les champs vides, en les marquant `(déduit)`.
- **Rien** (PNJ improvisé, PNJ généré par `/jdr-generateur`) : minimum viable, un ou deux traits dont un défaut, niveau, fonction, un « veut ».

Après une définition ou une complétion :

- **Hors JDR** : afficher le **bloc récapitulatif** complet (`references/fiche.md`, section « Bloc récapitulatif »), puis continuer sans attendre. Florian corrige quand il veut avec `/caractere(nom: …)`. Usage hors partie → `references/hors-jdr.md`.
- **En partie JDR** : Florian est aussi le joueur. Afficher en une ligne hors-fiction **seulement les champs visibles** (caractère apparent, statut, voix), et seulement s'il a lui-même défini le PNJ. Les déductions cachées (veut, craint, limite, caractère réel) restent silencieuses, sinon elles gâchent la partie. Un PNJ improvisé ne déclenche aucun affichage. Les lignes « MJ uniquement » du bloc **n'apparaissent jamais** dans l'affichage destiné au joueur ; elles vivent dans `secrets_mj`.

Les motivations déduites sont des **propositions ajustables**, pas des faits figés. En partie,
Florian peut demander à les voir en sortant volontairement du rôle de joueur
(`/caractere(nom, mj)`), en sachant qu'il se gâche la surprise.

## Commandes

| Commande | Effet |
|---|---|
| `/caractere` | Liste les personnages qui ont une fiche, avec caractère et niveau en une ligne chacun |
| `/caractere(nom)` | Affiche la fiche (en partie JDR : uniquement ce que le joueur sait ; hors JDR : fiche complète) |
| `/caractere(nom, mj)` | En partie JDR : fiche complète, champs cachés compris, après un avertissement de spoil |
| `/caractere(nom: description)` | Définit ou modifie la fiche à partir d'une phrase ou de champs |
| `/fermete` · `/fermete(n)` | Affiche ou règle la fermeté globale (1 à 3) |
| `/fermete(nom, n)` | Surcharge la fermeté d'un personnage ; `/fermete(nom, auto)` retire la surcharge |

Sorties entre crochets, hors-fiction ; format → `references/fiche.md`, section « Bloc récapitulatif ».

## Sauvegarde dans `/jdr-memoire`

Partie visible → `pnj[].voix` ; partie cachée → `secrets_mj.voix_cachee[<id du pnj>]` ; fermeté
globale → `regles_maison.fermete`. Écrits dans l'état de la partie dès qu'ils sont définis ou
modifiés, ils partent dans le fichier au prochain `/save`, sans proposition séparée. Aucun fichier
n'est écrit en dehors d'un `/save` (règle d'or de `/jdr-memoire`). Champs, exemples, compatibilité
avec un PNJ existant → `references/sauvegarde.md`.

## Articulation avec les autres skills

- `/jdr-basic` fait autorité sur la conduite de partie ; ses règles « voix distincte par contraste » et « briefing multi-PNJ » s'appliquent, ce skill les précise par la fiche.
- `/jdr-memoire` fait autorité sur l'état et l'information compartimentée ; source et destination des fiches.
- `/jdr-generateur` : un PNJ généré reçoit une fiche minimale au moment où il parle.
- `/jdr-univers` : sa section « Ton » cadre le registre (titres, formules, culture) ; sans pack, rester neutre.
- `/jdr-oracle` : inchangé, les événements du Narrateur ne passent pas par ce skill.
- Plugin `azgaars` : banque `docs/` d'une carte, qui fait foi sur ses fiches (`references/banque-docs.md`).

Sources des recherches qui fondent ce skill → `references/fondements.md`.
