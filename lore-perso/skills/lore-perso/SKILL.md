---
name: "lore-perso"
description: "Registre de lore personnel de Florian, par univers : fiches d'entités et timeline d'événements, plus un dossier concepts/ pour les idées et armes pas encore rattachées à un univers. Inclut le dossier HUNT (JDR Hunt: Showdown : lore + compendium, sources étiquetées). Déclencher dès que Florian tape /lore-perso, mentionne un fait/personnage/groupe \"canon\" à retenir, demande d'enregistrer un événement de partie (tout jeu confondu : Door Kickers 2, Arma 3, HOI4, Orbat Mapper...), fournit une sauvegarde/screenshot/fichier dont extraire des faits, ou veut consulter le lore existant sur un univers, groupe ou personnage. Déclencher aussi pour \"garde cette idée\", \"ajoute ça au lore\", \"c'est canon\", \"retiens ce PNJ\", \"qu'est-ce qu'on sait sur X ?\". NE PAS utiliser pour le lore Warhammer 40K (skill dédié /warhammer40k-lore). Pour un fichier brut (SQF, .map Azgaar, JSON ORBAT), s'articuler avec les skills existants (/sqf, le plugin azgaars, /orbat-json) plutôt que le relire soi-même.\n"
---

# Lore Perso

Registre de lore personnel de Florian, transversal à tous ses jeux et univers créatifs (hors Warhammer 40K, qui a son propre skill `/warhammer40k-lore`).

## Principe

Florian construit des "faits canon" ou "presque-canon" à partir de ses parties (Door Kickers 2, Arma 3, HOI4, Orbat Mapper, campagnes narratives...) et veut pouvoir les réutiliser dans d'autres jeux ou contextes. Ce skill est le registre central où ces faits sont conservés.

## Structure

```
univers/
  <NOM-UNIVERS>/
    fiches.md      → entités : personnages, groupes, lieux, objets
    timeline.md     → événements, par ordre chronologique
concepts/
  README.md        → index de tous les concepts
  <genre>/<id>/    → idée pas encore rattachée à un univers (armes/, uniformes/, factions/, idees/…)
```

- Les univers sont des **dossiers créés à la volée** — pas de liste fixe. Si Florian introduit un nouvel univers, crée le dossier avec les deux fichiers.
- Un univers déjà connu : `BCFB` (contexte militaire moderne — Door Kickers 2, Arma 3, Orbat Mapper).
- Un univers **à fichiers multiples** : `HUNT` (adaptation en JDR de Hunt: Showdown 1896) — voir la section dédiée ci-dessous.

## Concepts : les idées sans univers

`concepts/` garde ce que Florian veut conserver sans l'avoir encore placé dans un univers : une arme dessinée, une tenue, une faction, une créature, une simple idée. Un concept n'est **pas un fait** : il n'entre dans aucune timeline.

- **Un dossier par concept**, `concepts/<genre>/<id>/`, avec un `description.md` et, s'il existe, son fichier de travail. Les genres se créent à la volée.
- **Une ligne par concept** dans `concepts/README.md`.
- **`description.md`** reprend le format des fiches, avec `Univers : aucun` et `Statut :` vide. Séparer ce que Florian a dit ou validé de ce qui a été inventé pour compléter (ligne « Inventé, à valider »).
- **Armes** (`concepts/armes/<id>/arme.json`) : fiche de dessin du skill `gm-armurerie` (plugin gmworlds). Pas d'image dans le dossier : elle se régénère avec `armurerie.py <id>`.
- **Quand un concept rejoint un univers**, à la demande de Florian :
  1. créer sa fiche dans `univers/<NOM>/fiches.md`, avec le nom et l'histoire propres à cet univers, et « Voir aussi : concepts/<genre>/<id> » ;
  2. pour une arme, ajouter un habillage au nom de l'univers dans `arme.json` (nom, nation, couleurs, texte) ;
  3. garder le concept d'origine : il peut servir à un autre univers. Noter dans son `description.md` les univers qui l'utilisent.
- Ne jamais rattacher un concept à un univers sans que Florian le demande.

## Univers à fichiers multiples : HUNT

`univers/HUNT/` déroge à la structure à deux fichiers, à la demande de Florian : **un fichier par type de données** (lore par thème + compendium du jeu), pour ajouter ou modifier facilement. Il contient un `README.md` (index des fichiers, légende des sources, mode d'emploi), un `timeline.md` au format standard, des fichiers `lore-*.md` et des fichiers `jeu-*.md`.

Règles propres à HUNT :

- **Lire `univers/HUNT/README.md` en premier** pour toute consultation ou modification, puis seulement les fichiers concernés.
- **Chaque élément porte une étiquette de source**, une des trois :
  - `jeu` : vient de Hunt: Showdown (wiki, guide officiel Crytek) ;
  - `mon lore` : lore de Florian, dit par lui ou proposé puis explicitement validé par lui ;
  - `ajout personnel` : tout le reste (proposition non confirmée, défaut retenu faute de réponse, déduction de jeu, tout ajout ultérieur hors du lore dicté).
  Format : colonne « Source » dans les tableaux, tag `[jeu]` / `[mon lore]` / `[ajout personnel]` en fin de ligne dans les listes, ligne `- Source : ...` dans les fiches. Ne jamais étiqueter à la place de Florian : en cas de doute entre `mon lore` et `ajout personnel`, choisir `ajout personnel` et le lui signaler.
- Ces étiquettes **ne sont pas un statut canon** : le champ « Statut » reste vide et aucun ID de continuité (colonne Timeline) n'est inventé, comme pour tous les univers.
- Les fichiers `jeu-*` reprennent le compendium tel que compilé (valeurs « ≈ » indicatives, « — » non documenté) : ne pas « corriger » une valeur de mémoire, la changer seulement sur instruction de Florian ou après nouvelle vérification de source, en notant l'écart dans `jeu-sources.md`.
- Un élément du jeu modifié par Florian : garder la ligne d'origine en `jeu` et ajouter la version modifiée en dessous avec l'étiquette adaptée.
- Un écart volontaire avec le jeu (par exemple Vision occulte universelle dans le jeu, graduée dans le lore) se note dans `timeline.md`, section « Notes de cohérence ».
- Nouveau thème de lore : créer `lore-<sujet>.md` et l'ajouter à la liste du README. Un événement daté s'ajoute aussi à `timeline.md`.

## Statut canon

**Ne jamais juger, deviner ou attribuer un statut canon.** Le champ "Statut" existe dans les fiches mais reste vide ou tel que Florian l'a explicitement dicté. C'est entièrement à sa main.

## Alimentation du registre

Deux sources possibles :

1. **Dictée directe** : Florian décrit un fait, un personnage, un groupe → tu le mets en forme dans fiches.md et/ou timeline.md.
2. **Extraction** : Florian fournit une sauvegarde, un screenshot, un fichier de jeu, ou une image de tableau récapitulatif → tu en extrais les faits pertinents.
   - Si le fichier source correspond à un format déjà couvert par un autre skill (SQF → `/sqf`, .map Azgaar → plugin **azgaars** : `azgaars-lire` pour la consulter, `azgaars-editer` pour la modifier, JSON ORBAT → `/orbat-json`), consulte ce skill pour la lecture/structure du fichier plutôt que de le parser toi-même à l'aveugle.
   - Une image (screenshot, tableau) se lit directement depuis le contexte visuel.

## Traçabilité des sources

Quand une extraction vient d'un document fourni par Florian (récap, export,
sauvegarde, série de captures), noter en tête du fichier concerné :

- Le **nom du fichier source** et son format.
- La **période ou le périmètre** que la source couvre réellement.
- Les **trous connus** — ce que la source ne couvre pas, quand Florian a
  confirmé que c'était assumé.

Un bloc court en tête de timeline.md suffit :

    Source : <nom-du-fichier> — couvre <période/périmètre>.
    Trous assumés : <ce qui manque, validé par Florian>.

Ne pas transformer ça en journal de sessions : un bloc par source, mis à jour
si la même source est complétée plus tard.

## Règle absolue : ne jamais perdre un événement

Si Florian donne une liste d'événements (ex: un tableau), **chaque ligne doit finir dans la timeline**, même incomplète. Ne jamais en sauter un parce que l'information est partielle.

## Granularité des entrées

Une ligne de timeline = **un événement daté**. C'est l'unité de base, quelle
que soit la densité de la source.

- Une **opération d'ensemble** qui s'étale sur plusieurs semaines (campagne,
  invasion, offensive) reçoit sa propre ligne d'ouverture, avec une date de
  début ou une fourchette, puis les faits d'armes qui la composent sont
  chacun leur propre ligne.
- Les **sous-phases très rapprochées** (quelques heures ou quelques jours
  consécutifs sur le même objectif, la même unité et le même lieu) sont
  regroupées en une seule ligne, le détail chronologique allant dans la
  colonne Description. Ne pas éclater une progression continue en une ligne
  par heure.
- Un **événement sans date précise** (« Avril 1943 », « fin octobre ») entre
  quand même, avec la date au niveau de précision donné par la source.
- **Ne jamais fusionner** deux événements que la source distingue par un
  titre ou un intertitre : s'ils sont nommés séparément, ils sont séparés.

En cas de doute, préférer découper : une ligne de trop se fusionne, une ligne
manquante se perd.

## Règle sur les détails manquants

Si un événement ou une entité arrive **sans détail/description** :
1. Pose une question à Florian pour obtenir le contexte manquant.
2. S'il ne répond pas ou ne veut pas préciser tout de suite, écris toi-même une description plausible à partir du contexte disponible (autres événements de l'univers, unité concernée, période historique réelle si pertinent).
3. Dans tous les cas, l'événement est déjà présent dans la timeline dès l'ajout initial — la description arrive en complément, jamais l'inverse. Marque une entrée en attente de détail avec `[à compléter]` dans la colonne Description tant que la question n'a pas été posée/répondue.

## Format des fiches (fiches.md)

```
## <Nom de l'entité>
- Type : Personnage / Groupe / Lieu / Objet
- Univers : <nom du dossier>
- Statut : (vide par défaut, rempli uniquement si Florian le précise)
- Description : ...
- Jeux/supports liés : ...
- Voir aussi : (liens vers d'autres fiches ou vers timeline.md)
```

### Organisation quand fiches.md grossit

Au-delà d'une dizaine de fiches, structurer le fichier :

- Un **sommaire** en tête, avec liens d'ancre vers les sections.
- Des **sections thématiques** en `#` regroupant les fiches par nature
  (factions, unités, personnages, lieux, objets...), adaptées à l'univers.
- Les fiches individuelles restent en `##` à l'intérieur des sections.

### Fiches groupées

Quand plusieurs entités mineures partagent une nature et n'ont chacune qu'une
ou deux informations (généraux cités une seule fois, unités d'appoint, lieux
secondaires), les réunir dans **une fiche collective** plutôt que d'en créer
une par entité :

    ## Commandants japonais
    - Type : Personnages
    - Univers : <nom>
    - Statut : (vide sauf indication de Florian)
    - Description : Nom A (contexte, date) · Nom B (contexte, date) · ...

Dès qu'une de ces entités prend de l'importance (elle revient dans plusieurs
événements, Florian lui donne du contexte), l'extraire en fiche autonome et
la retirer de la fiche groupée.

## Format de la timeline (timeline.md)

Tableau avec les colonnes :

| Date | Catégorie | Jeu/Support | Unité(s)/Entité(s) | Événement | Description | Lien/Détail | Timeline |
|---|---|---|---|---|---|---|---|

- **Date** : telle que donnée par Florian (année, mois, date de session...).
- **Catégorie** : libre, ex. "Fondation", "Fait d'armes", "Diplomatie"... à adapter à l'univers.
- **Lien/Détail** : chemin de fichier, URL, identifiant, ou toute référence externe **réellement réutilisable** donnée par Florian. Reste **vide** en l'absence d'une telle référence : une mention générique du type « capture d'écran » ou « voir document » ne compte pas comme référence et ne doit pas être écrite ici.
- **Timeline** : un ou plusieurs ID de continuité narrative séparés par virgule (ex. `BCFB-Historique`, `BCFB-Historique, RCPA-Historique`). Voir la règle de cohérence ci-dessous.

## Cohérence entre timelines (colonne Timeline)

Un univers peut contenir plusieurs continuités parallèles pour un même sujet
(ex. une reconstruction historique réaliste, une campagne de jeu, une
uchronie). La colonne **Timeline** distingue ces continuités par un ou
plusieurs ID :

- **Aucun ID** ("—" ou vide) : l'événement n'appartient encore à aucune
  continuité tranchée. Il peut librement contredire n'importe quelle autre
  entrée, y compris celles qui portent sur le même sujet — c'est le cas par
  défaut pour un fait fraîchement noté avant que Florian ne précise où il
  s'inscrit.
- **Un ou plusieurs ID partagés** : deux entrées qui partagent au moins un ID
  doivent rester cohérentes entre elles (dates, effectifs, noms, filiation,
  matériel...). Si une contradiction apparaît entre deux entrées partageant
  un ID, la signaler à Florian plutôt que de la laisser passer.
- **Aucun ID en commun** : deux entrées peuvent se contredire librement, même
  sur le même sujet — ce sont des versions parallèles, chacune cohérente en
  interne dans sa propre continuité.

Ne jamais assigner ou inventer un ID sans que Florian l'ait validé — comme
pour le statut canon, c'est entièrement à sa main.

### Incohérences internes à une source

Distinct du cas ci-dessus : ici c'est le document fourni qui se contredit
lui-même (date impossible, lieu erroné, unité attribuée à deux endroits,
ordre non chronologique).

Règle : **transcrire la source telle quelle** dans les tableaux — ne jamais
corriger d'autorité — et consigner le problème dans une section
`## Notes de cohérence` en fin de timeline.md, numérotée, avec pour chaque
point ce que dit la source et pourquoi c'est douteux.

Deux exceptions où la correction est permise sans demander :
- **Remettre les entrées dans l'ordre chronologique** quand le document les
  présente dans le désordre — l'ordre du tableau n'est pas une information de
  la source.
- **Corriger une coquille évidente** (faute de frappe sur un nom propre déjà
  attesté ailleurs dans le même document).

Tout le reste attend l'arbitrage de Florian.

## Consultation

Quand Florian demande ce qu'on sait sur une entité, un univers ou une période : lire fiches.md et timeline.md de l'univers concerné (pour `HUNT` : le README.md puis les fichiers pertinents), croiser les deux, et répondre de façon synthétique (pas besoin de recopier les tableaux bruts sauf si demandé). Pour `HUNT`, indiquer la source (`jeu`, `mon lore`, `ajout personnel`) des éléments cités quand elle compte pour la réponse.

## Mise à jour

Ce registre vit dans le plugin `lore-perso` du dépôt GitHub `Florian-DELRIEU/ClaudeIA-Plugins`. Une modification faite seulement dans la conversation est perdue : après tout ajout demandé par Florian,

1. attacher le dépôt en écriture si besoin, écrire dans `lore-perso/skills/lore-perso/` ;
2. augmenter la version dans `plugin.json` et `marketplace.json` (nouveau contenu : X ; correction : Y), suivre le `CLAUDE.md` du dépôt, puis commit et push ;
3. dire ce qui a été ajouté.

**Le dépôt est public** (accepté par Florian le 23/12/2026) : ne jamais y écrire d'information personnelle, et le prévenir avant d'y mettre un contenu qu'il a signalé comme privé. Sans accès au dépôt, donner à Florian le texte à ajouter et le lui dire clairement.
