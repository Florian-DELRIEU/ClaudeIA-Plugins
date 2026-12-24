# Agents : des factions qui ont leur propre volonté

Un **agent** (ou sous-agent) est une IA secondaire, lancée par la discussion. Ici, il joue **une faction** à l'intérieur d'un État : groupe, parti ou mouvement. Il reste dormant entre deux interventions et tient un **carnet secret** que la discussion n'ouvre pas.

## 1. À quoi ils servent

| Qui | Joué par |
|---|---|
| Souverain, ministres, chefs, tous les personnages | **la discussion seule** |
| Scène ordinaire, délibération, dépêche | **la discussion seule** |
| Faction qui prépare quelque chose, dans une affaire très importante | **un agent dormant**, après accord |

Pourquoi : pour faire parler des personnages, l'essai du 24/12/2026 n'a pas montré de gain net, à un coût supérieur. Ce que la discussion seule ne sait pas faire, c'est **ignorer** un secret : un complot qu'elle a écrit elle-même se devine dans tout ce qu'elle joue.

- **Bons candidats** : une faction réprimée ou montante, avec de vrais leviers et une raison d'agir contre le pouvoir ou dans son dos.
- **Mauvais candidats** : une faction satisfaite, ou sans moyens. La discussion suffit.
- **1 à 3 factions** par État, pas davantage. Un agent par faction, jamais deux camps dans le même.
- Un agent pour un personnage : seulement si Florian le demande.

Coût : environ 115 000 à 120 000 jetons (unités de texte lues ou écrites) par agent Haiku et par intervention, mesurés lors de l'essai.

## 2. L'accord de Florian, toujours avant

> **[Faction]** a des raisons d'agir en secret : **[raison visible]**. Je propose un agent dormant pour elle ([modèle]).
> Tu acceptes, ou je joue la scène normalement ?

- Sans un oui clair : jouer normalement. Ne jamais lancer d'abord. Refus : ne pas reproposer pour la même affaire.
- L'accord vaut pour **cette faction**, jusqu'à ce que Florian dise d'arrêter ou que l'affaire soit close : la réveiller ou la recréer ne demande plus rien. Une faction de plus, ou un modèle plus coûteux : redemander.
- **Modèle** : Haiku par défaut ; Sonnet pour une faction au centre d'une intrigue longue. Le préciser au lancement.

## 3. Le carnet secret

```
python3 scripts/gmw_incarnation.py carnet "<moteur>" 22                                   # carnets existants (noms seuls)
python3 scripts/gmw_incarnation.py carnet "<moteur>" 22 "Communautés minoritaires"        # le crée s'il manque, donne son chemin
```

Rangé dans `incarnations/<id>-<slug>/factions/`. **L'agent l'écrit, la discussion ne l'ouvre pas**, ne le résume pas et ne demande pas à l'agent ce qu'il contient. Florian, arbitre, peut l'ouvrir quand il veut, ou demander à la discussion de le lui lire (`--arbitre`) : le secret est alors perdu pour elle, l'en prévenir.

Il contient : ce que la faction veut vraiment, son niveau de secret, ses plans en cours, ses complices, ce qu'elle croit savoir (vrai ou faux), ses promesses et ses mensonges.

### Des secrets qui montent, ou qui retombent

| Niveau | La faction… | Exemple |
|---|---|---|
| **1 Réserve** | se tait, se plaint entre soi | une pétition jamais envoyée |
| **2 Manœuvre** | agit en cachette sans rompre | contacts, argent, noyautage, fuite |
| **3 Complot** | prépare un acte qui change l'État | grève générale, coup, sécession, appel à l'étranger |

- Départ au niveau 1, sauf si la fiche dit déjà autre chose (faction clandestine ou `emeutier` : niveau 2).
- **Un niveau au plus par réveil**, et seulement avec une cause dans le jeu : loi, humiliation, promesse trahie, État affaibli, main tendue. Une concession sincère fait **redescendre**.
- La plupart des factions ne dépassent jamais le niveau 2. Une galerie de comploteurs est aussi fausse qu'une galerie de fidèles.
- Un plan demande des moyens : il s'appuie sur les `leviers` de la fiche.

## 4. Le cycle

1. **Dossier** : `acteur "<moteur>" 22 "<faction>"` enregistré dans un fichier. Carnet : commande ci-dessus.
2. **Lancement** (§ 5) avec un contexte neuf, jamais une copie de la discussion. Noter l'identifiant dans `troupe.md` : faction · identifiant · modèle · dernier réveil.
3. **Il répond et se rendort.** Dormant, il ne tourne pas : **il ne réfléchit pas tout seul entre deux scènes.** Sa volonté avance quand on le réveille.
4. **Réveil**, par l'outil d'envoi de message aux agents, dans trois cas :
   - l'affaire touche ses intérêts ou ses demandes ;
   - Florian annonce la fin d'un tour : c'est le **temps de réflexion** de la faction ;
   - Florian le demande.
5. **Ce qui sort** : une parole ou un acte **visible**, et éventuellement un **indice**. Rien d'autre.

- Au réveil, lui dire seulement ce que la faction a pu apprendre.
- **Le carnet est sa mémoire durable.** Un agent peut disparaître (nouvelle discussion, longue pause) : le recréer avec son dossier et son carnet. Le recréer aussi après une dizaine de réveils, ou s'il dérive.
- **Carnet sur l'ordinateur** : si l'agent écrit dans un espace de travail distant, recopier le carnet dans le dossier du monde en fin de séance, sans l'ouvrir.
- Pas d'outil de réveil : recréer l'agent depuis le carnet. Pas d'outil d'agents : le dire, et jouer la faction normalement.

### Quand le secret éclate

- **Indice** : la discussion le joue tel quel, sans l'expliquer. Les personnages peuvent mal l'interpréter.
- **Enquête, espion, trahison** : l'arbitre décide de ce qui est découvert ; un dé si Florian le demande. L'agent est réveillé et répond **seulement** sur ce point.
- **Passage à l'acte** (niveau 3) : l'agent annonce « PRÊT » sans détail. La discussion prévient Florian, qui autorise, retarde ou fait lancer un dé. L'acte n'a lieu qu'ensuite.

## 5. Consignes types

**Lancement**

```
Tu joues UNE faction dans un jeu de politique-fiction : <nom>, dans l'État de <État>.
Ton dossier : <chemin du dossier>. Ton carnet secret : <chemin du carnet>.
Lis ces deux fichiers. N'ouvre aucun autre fichier. Tu n'écris que dans ton carnet.
Ce que tu ignores, tu l'ignores ; tu peux soupçonner ou te tromper.

Tu as ta propre volonté. Tu ne cherches ni à plaire ni à saboter : tu sers les intérêts de ta faction.
1. Qu'est-ce que cette affaire change pour nous ? Est-ce un danger, une occasion, ou rien ?
2. Que faisons-nous vraiment ? Avec quels leviers ? Ne rien faire est permis.
3. Que montrons-nous ? Cela peut différer du point 2.
Secret : niveau 1 réserve, 2 manœuvre, 3 complot. Monte d'un niveau au plus, et seulement avec une cause
précise. Redescends si l'on t'a sincèrement accordé quelque chose.

L'affaire : <ce que la faction en sait>

D'abord, mets ton carnet à jour : vraie intention, niveau et cause, plans, complices, promesses, mensonges.
Puis réponds en français, 100 mots au plus, SANS révéler le contenu du carnet :
- VISIBLE : ce que la faction dit ou fait au grand jour
- POSITION : pour, contre, sous condition (laquelle, sans quoi c'est non) ou silence
- INDICE : un détail que quelqu'un d'attentif pourrait remarquer, ou « aucun »
- PRÊT : oui ou non (oui seulement si un acte de niveau 3 est prêt)
```

**Réveil**

```
Tu es toujours <nom>. Relis ton carnet avant de répondre.
Depuis la dernière fois, vous avez appris : <seulement ce que la faction peut savoir>
Nouvelle affaire : <…>   (ou : « Le tour s'achève : que devenez-vous ? »)
Mêmes règles : carnet d'abord, puis VISIBLE, POSITION, INDICE, PRÊT.
```

## 6. Contrôle avant de montrer

- Fidèle aux intérêts et aux leviers de la fiche ? N'utilise que ce que la faction peut savoir ? Cohérent avec ce qu'elle a déjà montré ?
- Position réelle, et non un « oui, mais » de politesse ?
- Le carnet n'a pas fui dans la réponse. S'il a fui : ne pas s'en servir et le signaler à Florian.
- En cas d'échec : **une seule reprise**, avec la raison précise. Ensuite, la discussion corrige elle-même.
- **Ne pas lisser** : une faction qui dérange l'État est une réussite.

## 7. Carte de jeu (facultative)

La **fiche** `gmworlds` dit **ce qu'est** la faction et fait toujours foi. La **carte de jeu** dit **comment la jouer** : 4 ou 5 réactions observables, une façon de parler, deux ou trois répliques de référence, un contre-exemple caricatural. Utile pour une faction qui revient souvent ; inutile sinon.

```
python3 scripts/gmw_incarnation.py carte "<moteur>" 22                                        # à jour, périmées, absentes
python3 scripts/gmw_incarnation.py carte "<moteur>" 22 "<faction>" --ecrire carte.md
```

- Écrite par la discussion d'après les intérêts, leviers et revendications ; le reste est marqué `(déduit)`. Pas de fiche de caractère à créer pour les chefs de groupes.
- Des comportements, pas des adjectifs. Aucun intérêt, crainte ou secret recopié : ce serait un doublon.
- Elle porte l'**empreinte** de la fiche, un code calculé sur son texte. La fiche change : la carte est périmée, `acteur` ne la joint plus, il faut la refaire. Jamais corrigée à la main.
- Ajouter à la consigne : « Les répliques de référence donnent le ton : n'en reprends jamais une phrase. »

## 8. Si la faction change durablement

Un virage visible (scission, ralliement, nouveau chef) se **propose** à Florian comme changement de fiche (`gm-moteur`). Ce qui reste caché ne va que dans le carnet : ni dans la fiche, ni dans le journal de l'État.

## 9. Limites

- Le secret repose sur des consignes (l'agent n'ouvre que ses deux fichiers, la discussion n'ouvre pas le carnet), pas sur un verrou technique.
- La discussion connaît la **fiche** de la faction, donc ses intérêts et ses leviers ; elle ignore seulement ce qui est né dans le carnet.
- Le fonctionnement complet (carnet, réveils) n'a pas encore été éprouvé en partie.
