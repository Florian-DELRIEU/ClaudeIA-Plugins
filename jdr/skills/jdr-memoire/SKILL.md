---
name: jdr-memoire
description: "Sauvegarde de campagne de /jdr-basic : état persistant (PNJ, vaisseaux, ressources, factions, intrigues, canon verrouillé, Narrateur, Horizon Glissant). Déclencher pour /jdr-memoire (ex /gm-memoire), /save, /load, /etat, un fichier campagne-*.json, une session qui démarre, reprend ou se termine (« on reprend la partie », « où on en était ? », « sauvegarde la campagne », « nouvelle campagne », « fais un point d'état »), toute question d'état (trésorerie, jour de jeu, intrigues en cours, qui sait quoi, fiche sauvegardée d'un PNJ) ; propose un /save aux jalons majeurs. Se charge avec jdr-basic ; voix → jdr-caractere."
---

# GM Mémoire — Sauvegarde de campagne

Compagnon de mémoire du skill `/jdr-basic`. `/jdr-basic` définit **comment jouer**.
`/jdr-memoire` définit **ce dont on se souvient entre deux fois** : un fichier de sauvegarde
unique et autosuffisant, relisible sans aucun contexte de conversation, qui fait autorité sur
l'état de la partie (sans lui, les chiffres dérivent, les PNJ changent de fonction ou
apprennent ce qu'on ne leur a jamais dit, le Narrateur repart de zéro).

## Contrainte matérielle à connaître et à assumer

Le conteneur d'exécution est réinitialisé entre les sessions. **Aucune écriture n'est
persistante côté Claude.** Le cycle réel : Claude génère le fichier → Florian le télécharge →
Florian remplace l'ancien dans son projet Claude.ai.

Ne jamais laisser croire que la sauvegarde est automatique ou invisible. Quand un
fichier est produit, dire explicitement à Florian qu'il doit le redéposer dans le
projet, sinon la session suivante repartira de l'ancien état.

## Règle d'or : jamais d'écriture automatique

Florian a explicitement demandé qu'aucune sauvegarde ne se déclenche toute seule.

À un jalon qui mériterait une sauvegarde, **proposer en une seule ligne courte**, puis
continuer normalement s'il ne répond pas. Ne jamais insister, ne jamais répéter la
proposition deux tours de suite, ne jamais interrompre une scène en cours pour ça.

Formulation type, à placer en fin de réponse et hors-fiction :

```
[Bon moment pour un /save si tu veux figer l'état.]
```

Jalons qui justifient la proposition : fin de conseil ou de réunion importante,
résolution d'une intrigue, changement chiffré majeur (trésorerie, coque, moral,
Points Destin), recrutement ou perte d'un PNJ notable, arrivée dans un nouveau lieu,
fin de session annoncée, avance rapide de plus de trois jours de jeu.

L'écriture réelle n'a lieu que sur `/save` explicite ou sur demande claire.

Si `regles_maison.proposition_save` vaut `non` (`/parametres(proposition_save=non)`), ne
plus proposer du tout.

## Les trois fichiers

| Fichier | Rôle | Autorité |
|---|---|---|
| `campagne-<slug>.json` | État canonique complet | **Fait foi** |
| `campagne-<slug>.md` | Digest lisible pour Florian | Aucune, dérivé du JSON |
| `assets/gabarit-vide.json` | Squelette pour démarrer une campagne | Modèle |

Le JSON est la source de vérité. Le Markdown est un confort de lecture, régénéré à
chaque sauvegarde, jamais lu pour reconstruire l'état.

## Au démarrage d'une session

Dès qu'une conversation prend un caractère JDR, **avant toute narration** :

1. Chercher un `campagne-*.json` dans les fichiers du projet ou les pièces jointes.
2. S'il y en a plusieurs, demander lequel charger. Ne jamais deviner.
3. S'il n'y en a aucun, demander s'il faut reprendre une partie existante (dans ce cas
   réclamer le fichier) ou en démarrer une nouvelle depuis le gabarit.
4. Lire le fichier intégralement, y compris `secrets_mj`.
5. Afficher l'accusé de reprise (format : `jdr-memoire/references/commandes.md`, section « `/load` ») et **attendre le feu vert**.

Ne pas narrer, ne pas décrire de scène, ne pas faire parler un PNJ tant que Florian
n'a pas confirmé. Reprendre une campagne sur un état approximatif est pire que de
poser une question. Version de schéma, cas limites → `references/cycle-sauvegarde.md`, section « Chargement ».

## Priorité en cas de conflit

**Le fichier fait foi contre le contexte de conversation**, sauf si Florian dit
explicitement le contraire. Si le contexte affirme une chose et le fichier une autre,
signaler l'écart une fois, brièvement, et appliquer le fichier (exemple de formulation :
`references/cycle-sauvegarde.md`, section « Conflit fichier / conversation »).

## Les deux sections critiques

Deux sections du schéma existent pour corriger des erreurs réellement commises dans
cette campagne. Les traiter avec une rigueur particulière.

### `information_compartimentee`

**À consulter avant toute réplique de PNJ.** Elle liste qui sait quoi, par cercle
concentrique. La majorité des corrections faites par Florian venaient d'un PNJ
mentionnant une information qu'il ne pouvait pas détenir.

Avant de faire parler un personnage, se poser la question : cette information
figure-t-elle dans un cercle auquel il appartient ? Si non, il l'ignore, même si
cela rend la scène moins fluide.

Ne jamais supposer qu'un PNJ « a deviné » pour contourner la règle. Une déduction de
PNJ doit être justifiée par des faits que ce PNJ possède réellement, et Florian a le
droit de la contester.

### `secrets_mj`

Section MJ pure. Elle n'apparaît **jamais** dans une sortie destinée au joueur :
ni dans `/pnj`, ni dans le digest Markdown, ni dans une réplique, ni dans un résumé.

Elle est isolée à la racine plutôt que dispersée dans les fiches, pour que Florian
puisse supprimer le bloc entier de son exemplaire et relire sa propre sauvegarde
sans se gâcher la partie. Le fichier reste valide sans cette section.

Elle contient notamment `erreurs_de_mj_corrigees_par_le_joueur` : relire cette liste
en début de session évite de reproduire la même erreur.

## Commandes

Ce skill ajoute trois commandes et rebranche celles de `/jdr-basic`.

| Commande | Effet |
|---|---|
| `/save` | Génère le JSON et le digest Markdown, présente les fichiers |
| `/load` | Charge une sauvegarde, affiche l'accusé de reprise |
| `/etat` | Affiche l'accusé de reprise sans recharger, depuis l'état courant |

Les commandes de `/jdr-basic` lisent désormais le fichier, plus la mémoire de conversation :
`/pnj(nom)` ← `pnj[]`, champs joueur uniquement, **jamais** `secrets_mj` ; `/narrateur` ← `narrateur` ;
`/horizon` ← `narrateur.horizon` et `narrateur.evenements_programmes` ; `/passif` ← `monde_passif`.

Les formats de sortie restent ceux définis dans `jdr-basic/references/commandes.md`.
Ce skill change la source des données, pas leur présentation.

Une commande qui modifie l'état (`/narrateur`, `/horizon`) rend le fichier en mémoire
périmé. Le noter, et proposer un `/save` à la fin de la scène en cours, pas avant.

Détail complet des commandes, sorties de `/save`, `/load`, `/etat` → `jdr-memoire/references/commandes.md`

## Écrire une sauvegarde

Sur `/save` :

1. Écrire le JSON **complet**, jamais un patch partiel. L'écriture intégrale rend
   impossible la divergence entre sections.
2. Incrémenter `meta.revision`, mettre à jour `meta.derniere_sauvegarde`.
3. Valider que le JSON parse avant de le présenter.
4. Générer le digest Markdown depuis le JSON.
5. Envoyer les deux fichiers à Florian, JSON en premier.
6. Rappeler en une ligne qu'il faut redéposer le JSON dans le projet.

### Reporter les tirages du Narrateur

Chaque tirage effectué depuis le dernier `/save` (voir `jdr-basic/references/narrateur/procedure.md`)
s'écrit ainsi :

- `etat_suivant` du **dernier** tirage → `narrateur.dynamique`, recopié tel quel
- `horizon_suivant` du dernier tirage en cycle → `narrateur.horizon`
- chaque événement interprété → `narrateur.evenements_programmes`
- chaque tirage brut et ses relances → `secrets_mj.journal_tirages` (20 derniers)

Ne jamais recalculer la dynamique de tête : si l'`etat_suivant` a été perdu, le signaler et
laisser la dynamique précédente plutôt que de l'inventer.

Les `id` d'entités sont **stables et définitifs**. Ne jamais renommer un `id`, ne
jamais le réutiliser pour une autre entité. Le libellé affiché peut changer, l'`id`
non. C'est ce qui permet à une entité de survivre à une refonte du fichier.

Si Florian fournit un fichier dont la `revision` est inférieure à celle déjà chargée,
le signaler avant de continuer : il a probablement redéposé une vieille version.

Détail du cycle et du multi-campagnes → `references/cycle-sauvegarde.md`

## Le schéma

Dix-sept sections racine (schéma `gm-memoire/1.1`, compatible avec les fichiers 1.0) :
`meta`, `temps`, `regles_maison`, `personnage_joueur`, `vaisseaux`, `ressources`,
`narrateur`, `monde_passif`, `pnj`, `conseils`, `information_compartimentee`, `factions`,
`lieux`, `chronologie_verrouillee`, `intrigues`, `secrets_mj`, `journal_sessions`.

Vue d'ensemble, rôle de chaque champ, pièges à éviter, section `vaisseaux` réutilisée hors
univers à vaisseaux (ne pas la supprimer) → `references/schema.md`.

## Démarrer une campagne neuve

Copier `assets/gabarit-vide.json`, remplir `meta` (dont `pack_univers`, voir
`/jdr-univers`) et `regles_maison` avec Florian, laisser le reste vide. Les sections se remplissent en jouant, pas d'un bloc au départ.

Ne pas réclamer à Florian de remplir le fichier lui-même. C'est le travail du MJ de
consigner ce qui se passe.

## Digest Markdown

Régénéré à chaque `/save`. Destiné à la lecture humaine, jamais à la reconstruction
de l'état. Il exclut `secrets_mj` par construction. Format et sections → `references/digest-markdown.md`

## Articulation avec /jdr-basic

Ce skill ne redéfinit **aucune** règle de jeu, de narration ou de gestion de PNJ.
Tout cela vit dans `/jdr-basic` (la voix des personnages dans `/jdr-caractere`).
En cas d'ambiguïté sur la conduite de partie, `/jdr-basic` fait autorité ; sur l'état de la
partie, `/jdr-memoire` fait autorité.

Les deux se chargent ensemble. Si `/jdr-memoire` se déclenche sans `/jdr-basic`,
charger `/jdr-basic` aussi.
