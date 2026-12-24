---
name: jdr-oracle
description: "Tire un cadre pondéré (domaine, catégorie, gravité…), un ancrage dans la campagne et trois ou quatre mots sans rapport, et fixe les règles pour en faire un événement surprenant mais cohérent. Déclencher pour /jdr-oracle (ex /gm-oracle), /oracle, /tirage(mots), chaque tirage du Narrateur de jdr-basic, « tire-moi trois mots », « inspire-moi », « surprends-moi », « donne-moi une idée d'événement », « relance ce mot ». /tirage seul, (maintenant), (voir), (cacher) → jdr-basic ; (monde) → jdr-worlds ; PNJ, lieux, objets à la demande → jdr-generateur."
---

# GM Oracle — le hasard qui force l'invention

## Pourquoi ce skill existe

Un MJ IA invente mal par défaut : il choisit l'événement le plus attendu (le vaisseau
tombe en panne, le lieutenant trahit, les pirates attaquent). Un « tirage de tête » hérite
de ce biais. L'oracle sépare le hasard de l'invention : un script tire les ingrédients ;
Claude ne les choisit pas, il les **interprète**. Trois mots sans lien imposent de chercher
une histoire qui les relie, et cette recherche produit ce qu'on n'aurait pas imaginé seul.

Deux couches, deux fonctions :

| Couche | Tirée avec | Garantit |
|---|---|---|
| **Cadre** : domaine, catégorie, gravité, proximité, visibilité, ancrage | des poids (Narrateur, pack, état de campagne) | la cohérence |
| **Étincelle** : 3 mots (4 si majeur), parfois un seed | aucun poids de vraisemblance | la surprise |

L'oracle est **agnostique** : il ne sait pas ce qu'est un Chroniqueur ni ce qu'est
Rogue Trader. Il multiplie des poids et tire. Le sens vit en amont, dans `jdr-basic` et
`jdr-univers`.

## Lancer un tirage

- **Tirage du Narrateur** (cas normal) : passer par l'adaptateur de `jdr-basic`, qui calcule les poids et appelle l'oracle (options → `jdr-basic/references/narrateur/procedure.md`) :
  `python3 <skills>/jdr-basic/scripts/preparer_tirage.py --campagne /mnt/project/campagne-<slug>.json`
- **Mots seuls** (`/tirage(mots)`, improvisation) : `python3 <ce skill>/scripts/tirage.py mots --texte --projet`. `--n-tirages 3` donne trois triplets ; `--listes a.txt b.txt` remplace la liste générique (listes d'univers : chemins de `jdr-univers/mots/…`).
- **Relancer un seul mot** : `python3 <ce skill>/scripts/tirage.py mot --nature concret --entree <entree.json> --domaine <domaine>` (`--nature` : `concret`, `dynamique`, `abstrait` ou `joker`).
- Sans exécution de code → mode de secours, `references/secours.md`.

## Interpréter un tirage

C'est la partie qui compte. Appliquer ces règles à **chaque** événement, dans l'ordre.

### 1. Lire le cadre : il est intouchable

Le domaine, la catégorie, la gravité, la proximité et la visibilité ne se discutent pas.
Une complication de gravité 2 ne devient pas une menace mortelle parce que l'idée est
meilleure. On peut tordre la **forme**, jamais la catégorie ni l'ampleur.

| Gravité | Ampleur |
|---|---|
| 1 | Anecdotique, texture du monde |
| 2 | Gêne ou aubaine mineure, se règle en une scène |
| 3 | Affecte une ressource ou une relation de façon durable |
| 4 | Majeur : force une décision, modifie le cours d'un arc |
| 5 | Bascule : peut changer la campagne |

**Proximité** : `immediate` (touche le groupe directement, maintenant ou presque) ·
`proche` (touche un allié, un lieu ou une ressource du groupe) · `lointaine` (se produit
ailleurs ; arrive au groupe par ricochet, nouvelle ou rumeur).

**Visibilité** : `evidente` (le joueur le voit ou l'apprend sans effort) · `indices` (il en
perçoit des signes, à lui de creuser) · `cachee` (il se produit hors champ ; seules ses
conséquences finiront par se voir).

### 2. Rattacher à l'ancrage

- **Ancrage tiré** (PNJ, faction, lieu, intrigue, possession, événement en cours) :
  l'événement passe par lui. Ce n'est pas forcément sa cause : il peut en être la
  victime, le messager, le témoin, le bénéficiaire.
- **Ancrage `null`, périphérique** : aucune confrontation directe. L'événement existe en
  marge, sous forme de rumeur, de nouvelle lointaine ou de bruit de fond. Il pourra devenir
  un ancrage plus tard.
- **Ancrage `libre`** (pas de sauvegarde chargée) : choisir l'élément établi le plus
  inattendu qui reste plausible, **pas** le PNJ principal par réflexe.

Vérifier la compartimentation : un PNJ ancrage ne réagit qu'à ce qu'il sait
(`information_compartimentee` dans la sauvegarde).

### 3. Faire porter l'événement par chaque mot

- Chaque mot doit **porter** l'événement, au sens propre ou au sens figuré. Aucun mot
  décoratif, aucun mot ignoré, aucun mot relégué dans un détail d'ambiance.
- Le sens figuré est permis et souvent meilleur : *noyer* peut être une noyade, mais
  aussi une dette qui étouffe, un bruit qui en couvre un autre, un pont inondé.
- L'emplacement indique la nature attendue, pas un rôle imposé : le mot *concret* n'est
  pas forcément l'objet central.
- Événement majeur : quatre mots, tous obligatoires.

### 4. Écarter la première idée

La première lecture qui vient est presque toujours la plus attendue. Chercher **trois
lectures** différentes de la combinaison, éliminer la plus évidente, garder la plus
surprenante **qui passe le test de cohérence**. Ne pas choisir la plus bizarre par
principe : surprenante ne veut pas dire absurde.

### 5. Passer le test de cohérence

L'événement retenu doit satisfaire les cinq critères :

1. Il ne contredit ni le canon (`chronologie_verrouillee`) ni ce qui a été établi en jeu.
2. Aucun PNJ n'y utilise une information qu'il ne possède pas.
3. Le lien avec l'ancrage est plausible sans explication tirée par les cheveux.
4. Il respecte le ton du pack d'univers (`pack.md`, section « Ton » et « Clichés à éviter »).
5. Rétrospectivement, le joueur pourra se dire « ça se tenait ».

Si aucune des trois lectures ne passe, en chercher d'autres avant d'envisager une relance.

### 6. Le seed, quand il y en a un

Le seed est une **trame suggérée** tirée de la table du pack. L'utiliser s'il s'accorde
avec les mots ; l'ignorer s'il force une lecture banale. Les mots, eux, restent
obligatoires dans tous les cas.

### 7. Relancer : une fois, un mot, avec une raison

Une seule relance par événement, d'un seul mot, et seulement si la combinaison est
**réellement impossible** dans ce contexte. Ne jamais relancer parce qu'un mot est
difficile : c'est précisément le mot difficile qui produit l'invention. Noter la raison
de la relance dans le journal du tirage.

### 8. Consigner

Pour chaque événement :

```
jour         : J[n]            (fourni par l'adaptateur)
libelle      : 5 à 8 mots, laconique, sans révéler le fond
detail       : 3 à 6 lignes pour le MJ — ce qui se passe, comment ça arrive au joueur,
               ce qui se passe s'il l'ignore
ingredients  : cadre + ancrage + mots + seed (copie du tirage brut)
```

Avec `/jdr-memoire` chargé : `libelle`, `detail`, `domaine`, `gravite`, `categorie` vont
dans `narrateur.evenements_programmes`, le tirage brut dans `secrets_mj.journal_tirages`.
Sans sauvegarde, garder ces éléments en mémoire de conversation et le signaler une fois.

## Secret et transparence

En mode normal, **rien du tirage n'est montré au joueur** : ni les mots, ni le cadre, ni
l'existence même du tirage. L'événement se découvre en jeu, à son jour.

En mode `/tirage(voir)` (tests, calibrage), afficher entre crochets le tirage brut
(sortie `--texte`), puis pour chaque événement les trois lectures envisagées, celle
retenue et pourquoi. Retour au secret avec `/tirage(cacher)`.

`/tirage(mots)` est toujours visible : Florian demande des mots, il les reçoit.

## Listes de mots

Listes : générique (`assets/mots/generique.txt`), genres, univers et thèmes
(`jdr-univers/mots/`), fiches d'époque (`jdr-worlds/epoques/<id>/mots.txt`), listes
`mots-*.txt` de la campagne (chargées automatiquement). Emplacements, format d'une liste
du projet et vérification : lis `references/listes-de-mots.md`.

Plafonds par événement : un seul mot de liste `univers`, un seul de `genre`, un seul
d'`epoque`, un seul de `theme`, et au moins un mot `generique`. C'est l'éloignement des mots génériques qui crée
la surprise ; trois mots d'univers donnent un cliché.

## Références

- `scripts/tirage.py` : le tirage (sous-commandes `tirer`, `mots`, `mot`, `tables-des`, `verifier`)
- `references/exemples.md` : trois tirages interprétés pas à pas, avec la lecture écartée
- `references/listes-de-mots.md` : emplacements des listes, format d'une liste du projet, vérification
- `references/secours.md` : mode sans exécution de code, tirer aux dés physiques ; `references/secours-tables.md` : tables numérotées de la liste générique (générées)
- `jdr-basic/scripts/preparer_tirage.py` : produit le fichier d'entrée de `tirer` (`derniere-entree-oracle.json`) et annote la sortie ; options et champs → `jdr-basic/references/narrateur/procedure.md`
