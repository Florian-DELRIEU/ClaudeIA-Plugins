---
name: "rimworld-history"
description: Extrait et conserve l'histoire d'une colonie RimWorld depuis ses sauvegardes .rws (journaux du jeu, Colony History, RimLore, RimStory) dans un dossier choisi par Florian, en XML cumulatif + fichiers lisibles (Markdown) et filtrables (CSV). Déclencher dès que Florian tape /rimworld-history, demande d'extraire, sauvegarder, archiver, mettre à jour ou relire l'histoire, la chronique ou le lore d'une colonie RimWorld, ou pose une question sur ce qui s'est passé dans sa partie (qui est mort, quand, avec qui, quels raids) ou ce qui a été construit, détruit ou volé entre deux sauvegardes, ou pour montrer l'évolution de la colonie avec les images du mod Progress Renderer.
metadata:
  version: "0.2.0"
---

# /rimworld-history — chronique d'une colonie RimWorld

Version 0.2.0 — testée sur la partie « Avant poste PO-803 » (RimWorld 1.7.5041, 9 sauvegardes).

Journal : 0.2.0 — sorties lisibles (heures, phrases, textes des lettres), chronologie par quadrum, fiches des colons, `evenements.csv`, type commun, importance et rôles, noms français, consultation ciblée, XML format 3 avec annexes. 0.1.7 — images : recadrage correct quand la zone photographiée par Progress Renderer change en cours de partie. 0.1.6 — images du mod Progress Renderer (`scripts/images_rendu.py`). 0.1.5 — dossier de sortie proposé par défaut dans le dossier Rimworld de OneDrive, un dossier par partie. 0.1.4 — registre des interactions sociales (`interactions.csv`), périodes couvertes, règle des simples passants. 0.1.3 — comparaison des cartes entre sauvegardes (autosaves comprises), relevés conservés, lieu des lettres. 0.1.2 — faux événements écartés, éléments cachés ignorés, ordre cause → conséquence, fusion des doublons prouvés, statut des colons en caravane, règles de récit. 0.1.1 — doublons RimLore corrigés (date vide ou 0) ; plusieurs sauvegardes traitées une à une en mémoire. 0.1.0 — première version.

Le skill lit une sauvegarde `.rws` (un gros fichier XML) avec `scripts/rimworld_history.py` et écrit, dans un dossier de sortie, ces fichiers :

| Fichier | Rôle |
|---|---|
| `chronique.xml` | Tous les faits, **cumulés** d'une extraction à l'autre : rien n'est jamais supprimé, sauf un élément que le jeu cache au joueur |
| `chronique-sources.xml`, `chronique-fiches.xml` | **Annexes indispensables** du XML : entrées d'origine des faits réunis, historique des fiches |
| `chronique.md` | Index court : colons, périodes, faits majeurs |
| `chronologie/` | Le récit complet, un fichier par quadrum : heures, phrases, textes des lettres |
| `colons/` | Une fiche par colon, ancien colon et prisonnier |
| `evenements.csv` | **Tous** les faits, un par ligne, filtrables dans Excel (colonne `masque` : pourquoi un fait n'est pas dans les fichiers lisibles) |
| `rapport-extraction.txt` | Le contrôle de la dernière extraction : comptes par source, écarts |
| `modifications.md` | Ce qui a changé sur la carte d'une sauvegarde à la suivante (`scripts/comparer_cartes.py`) |
| `interactions.csv` | Toutes les interactions sociales vues dans les sauvegardes, une par ligne, **cumulées** (s'ouvre dans Excel) |
| `releves/` | Un petit relevé par sauvegarde (moins de 10 Ko), gardé même si la sauvegarde est écrasée plus tard |

Le format est détaillé dans `references/format-chronique.md`. L'emplacement de chaque donnée dans la sauvegarde est dans `references/structure-sauvegarde.md` (à lire avant de modifier le script).

## Pourquoi extraire régulièrement

Le jeu jette ses propres journaux : le journal social garde 150 entrées au maximum, l'archive et les récits sont élagués. Chaque extraction ajoute à `chronique.xml` ce que la sauvegarde contient encore. Extraire souvent, ou extraire plusieurs sauvegardes anciennes d'une même partie, conserve plus d'histoire.

## Emplacements sur le PC de Florian (Windows)

- Sauvegardes : `C:\Users\Florian\AppData\LocalLow\Ludeon Studios\RimWorld by Ludeon Studios\Saves`
- RimLore : `...\RimWorld by Ludeon Studios\Rimlore\<colonie>_<id>\chronicle-data.js` (un dossier par colonie)
- Images Progress Renderer : `C:\Users\Florian\Pictures\Rimworld Renderer` (toutes parties mélangées)
- Chroniques : `D:\OneDrive\Logiciels et Jeux\Rimworld`, avec **un sous-dossier par partie** (voir « Dossier de sortie » ci-dessous).

## Interactions sociales : enregistrer d'abord

Le jeu ne garde que 150 interactions **par sauvegarde**. Chaque sauvegarde lue apporte les siennes : plus il y en a, plus le registre est complet.

- **Dès qu'une sauvegarde est ouverte, quelle qu'en soit la raison** (extraction, comparaison, simple question), ses interactions vont dans `interactions.csv`. `rimworld_history.py` et `comparer_cartes.py` le font tout seuls. Si la sauvegarde est lue autrement, lancer `python3 -I .../scripts/interactions.py "SAUVEGARDE.rws" --out ~/rwh-sortie`.
- Repartir toujours du `interactions.csv` et de `releves/couverture-sociale.json` du dossier de Florian, puis les y réécrire.
- Lire les échanges d'un colon : `interactions.py --out ~/rwh-sortie --pion Megumi --avec C3POPO`.
- `--couverture` donne les périodes perdues. Dans une période couverte, dire « n'a parlé à personne » ; dans un trou, « aucune interaction connue ».

## Procédure d'extraction

1. **Accès aux dossiers du PC.** Appeler `get_device_info`. Si `Saves` (et `Rimlore` s'il existe) ne sont pas connectés, les demander avec `device_request_folder_access` en `read_only: true`. Ne jamais écrire dans `Saves`.
2. **Choisir les sauvegardes : toutes celles de la partie, autosaves comprises.** Lister `Saves` avec `device_list_dir`. Le nom ne suffit pas : les autosaves tournent entre les parties. En cas de doute, copier les fichiers récents puis lancer `comparer_cartes.py --lister *.rws`, qui les regroupe par partie. Ne pas recopier une sauvegarde dont la date et la taille n'ont pas changé depuis la dernière extraction. Si la partie voulue n'est pas claire, demander à Florian.
3. **Dossier de sortie.** Proposer par défaut un sous-dossier de `D:\OneDrive\Logiciels et Jeux\Rimworld`, **un par partie**, et attendre l'accord de Florian avant d'y écrire. Si Florian donne un autre dossier, le prendre.
   - Demander l'accès en écriture au dossier `Rimworld` (`device_request_folder_access` sans `read_only`), puis lister ses sous-dossiers.
   - La partie a déjà un dossier : c'est celui dont le `chronique.xml` porte le même identifiant (attribut `partie` de la racine). Le proposer, quel que soit son nom. Pour la partie « Avant poste PO-803 » (`eaef07906444`), c'est `Héritage 3`.
   - Sinon, proposer un nouveau sous-dossier au nom de la colonie ; Florian peut choisir un autre nom.
   - Ne jamais mettre deux parties dans le même dossier, ni écrire les chroniques directement à la racine de `Rimworld`.
4. **Copier les fichiers dans l'espace de travail** avec `device_stage_files` : la ou les `.rws` (une par appel si elles dépassent 200 Mo), le `chronicle-data.js` de RimLore correspondant, et, s'ils existent dans le dossier de sortie, `chronique.xml` **avec** `chronique-sources.xml`, `chronique-fiches.xml` et `traductions.json` (le script refuse de continuer si une annexe manque). Placer ce dernier dans un dossier de travail, par exemple `~/rwh-sortie/chronique.xml`, pour que la fusion le reprenne. Copier de la même façon `interactions.csv`, et le contenu de `releves/` dans `~/rwh-sortie/releves/`. Une sauvegarde peut être réécrite sous le même nom : avant de la recopier, mettre l'ancienne copie de côté.
5. **Lancer l'extraction :**
   ```bash
   python3 -I <dossier du skill>/scripts/rimworld_history.py "SAUVEGARDE.rws" [AUTRE.rws ...] \
       --rimlore "<chemin>/chronicle-data.js" --out ~/rwh-sortie
   ```
   - Plusieurs sauvegardes : le script les trie lui-même par date de jeu.
   - `--rimlore` est optionnel. Sans lui, les événements RimLore sont lus dans la sauvegarde, mais pas ses lignes de combat ni ses fiches de colons.
   - Le script refuse une sauvegarde d'une autre partie que celle du dossier. `--force` ne sert que si Florian confirme qu'il veut mélanger.
   - Dépendances : Python 3 (et Pillow pour les images) ; `lxml` est utilisé s'il est installé (plus rapide), sinon la bibliothèque standard.
6. **Vérifier le rapport** (affiché et écrit dans `rapport-extraction.txt`) :
   - Chaque ligne doit être `[OK]` : tout ce que la source contient a été extrait. Un `[ÉCART]` doit être expliqué à Florian.
   - Signaler les mods d'historique détectés mais non lus par le script.
   - La ligne `VERDICT`, en tête, résume le contrôle.
   - Une relance sur la même sauvegarde doit donner « 0 nouvel événement ».
   - Première extraction sur une chronique d'avant la 0.2.0 : elle est convertie, et l'ancien fichier est gardé sous `chronique.v2.xml`.
7. **Comparer les cartes**, après l'extraction (les causes viennent de `chronique.xml`) :
   ```bash
   python3 -I <dossier du skill>/scripts/comparer_cartes.py *.rws --out ~/rwh-sortie
   ```
   Le script ignore les autres parties, trie par date de jeu et compare chaque sauvegarde à la suivante. Avec une seule sauvegarde et aucun relevé, il garde le relevé pour la prochaine fois.
8. **Écrire le résultat sur le PC** : charger `device_commit_files` avec ToolSearch, puis écrire tous les fichiers produits, `releves/`, `chronologie/` et `colons/` compris, dans le dossier de sortie de Florian.
9. **Compte rendu court** : sauvegarde(s) lue(s), nombre de nouveaux événements, écarts éventuels, dossier d'écriture.

## Répondre à une question sur la colonie

Quand Florian pose une question sur l'histoire d'une partie déjà extraite :
- **Ne pas lire `chronique.xml` en entier.** Vue d'ensemble : `chronique.md`, puis la période voulue dans `chronologie/` ou la fiche dans `colons/`.
- Une question précise (un jour, un colon, un type de fait) : `consulter.py` (ci-dessous).
- Un fait vu par plusieurs sources n'a qu'une entrée ; le détail par source est dans `<sources>`. Ignorer les entrées marquées `doublonProbableDe`.
- Si la question porte sur des faits récents, proposer d'abord une nouvelle extraction.
- Distinguer ce que disent les données de ce que tu en déduis.

## Consulter sans tout lire

```bash
python3 -I .../scripts/consulter.py DOSSIER --jour "9 juilloût 5500" --presents
python3 -I .../scripts/consulter.py DOSSIER --pion Megumi --importance 2
python3 -I .../scripts/consulter.py DOSSIER --nature mort --de "1 septobre 5500" --a "15 septobre 5500"
```

`--presents` ajoute humeur, santé et lieu des personnages de la colonie cités (dernière fiche RimLore connue, datée). `--tout` montre aussi les faits masqués. Pour régénérer les fichiers lisibles sans sauvegarde : `vues.py DOSSIER`.

## Noms français

La sauvegarde contient surtout des noms internes. Pour les traduire, construire une fois `traductions.json` depuis les fichiers de langue : demander en **lecture seule** le dossier `Data` du jeu (et le dossier des mods), copier les archives `French*.tar` et les dossiers `Languages/French*`, puis :

```bash
python3 -I .../scripts/traductions.py DOSSIER_COPIÉ --out DOSSIER_DE_LA_PARTIE
```

Puis relancer `vues.py`. Un nom sans traduction reste le nom interne : le dire, ne pas l'inventer.

## Enquêter sur un événement ou un lieu

Quand Florian demande ce qui s'est passé lors d'un événement (« Zzztt », incendie, raid) ou à un endroit :

```bash
python3 -I .../comparer_cartes.py --out ~/rwh-sortie --evenement "Zzztt"
python3 -I .../comparer_cartes.py --out ~/rwh-sortie --zone 158,204,12
```

- `--evenement` donne le texte, la case, ce qui s'est passé autour, puis les changements de la zone entre la sauvegarde d'avant et celle d'après.
- **Absent de la carte ne veut pas dire détruit.** Un bâtiment `Démonté et rangé` existe encore. Ne dire « détruit » que pour un élément `Disparu`, et seulement comme une déduction : le joueur a pu le démonter pour récupérer les matériaux.
- Une « cause probable » est un rapprochement de lieu et de date. Tout ce qui s'est passé entre les deux sauvegardes se mélange : le dire, et préciser l'écart entre elles.
- Sans sauvegarde avant et après, dire que la comparaison est impossible au lieu de supposer les dégâts.

## Images de la carte (mod Progress Renderer)

Le mod enregistre régulièrement une image de toute la carte (ici, tous les 4 jours à 8 h). Les utiliser pour montrer l'évolution de la colonie, illustrer un récit ou vérifier l'aspect d'un lieu à une date.

1. Demander le dossier des images en **lecture seule** (`read_only: true`).
2. Ne prendre que les images de la **seed** de la partie. La seed est dans la sauvegarde (`world/info/seedString`) et dans le nom du fichier : `rimworld-<seed>-<année>-<quadrum 1-4>-<jour>-<heure>-<tuile>,<couche>[-altN].jpg`. Lister le dossier, puis copier avec `device_stage_files` les seuls fichiers de cette seed.
3. Lancer :
   ```bash
   python3 -I .../scripts/images_rendu.py DOSSIER --sauvegarde "S.rws" --out ~/rwh-images [--zone X,Z,R] [--depuis 5500-2-01] [--jusqua 5500-2-15]
   ```
   `--lister` affiche seulement les images retenues. La frise est recadrée sur la colonie et éclaircie (les prises sont sombres).
4. **Regarder la frise** (`Read`) avant d'en parler, puis l'envoyer avec `SendUserFile`. L'écrire dans le dossier de la partie seulement si Florian le demande.

- `-alt1`, `-alt2` : même date rendue de nouveau après un rechargement ; la plus haute est gardée.
- Deux parties peuvent avoir la même seed : la tuile et les dates doivent concorder avec la sauvegarde. Une date postérieure à la dernière sauvegarde, ou une tuile inconnue, est à signaler.
- Une tuile absente de la sauvegarde (autre carte, orbite) est listée mais n'entre pas dans la frise.
- La date du nom est l'heure locale de la carte ; elle peut différer d'un jour de celle de la chronique.
- Une image montre un instant, pas un événement : ce qui apparaît entre deux images n'a pas de date ni de cause prouvées. Les traits blancs ou les grilles sont des chantiers ou des plans, pas des bâtiments finis.
- Les règles « pas de spoiler » valent aussi pour ce qu'on voit sur une image.

## Raconter l'histoire (journée, personnage, voyage)

**Ce qui entre dans le récit**
- Seulement des événements de la chronique. Une ligne de fiche (relation, trait, opinion, compétence) n'est pas un événement : elle sert de contexte, jamais de scène.
- Ne jamais raconter une entrée `narratif="hors-recit"`, ni nommer un personnage `vu="non"` de l'annuaire. Exception : Florian pose une question directe sur ce personnage. Répondre alors qu'il s'agit d'un lien généré par le jeu, non vécu.
- Une relation `lien="arriere-plan"` (parent jamais rencontré) peut figurer dans une biographie si Florian en demande une, pas dans une chronologie.
- Une entrée `narratif="retour"` se raconte comme un retour, pas comme une arrivée.

**Ordre du récit**
- Suivre les ticks, puis l'ordre du fichier, qui place la cause avant la conséquence.
- Ne pas annoncer un événement avant son moment, sauf si Florian demande un résumé.
- Un personnage n'agit et ne parle que là où il se trouve : un colon en caravane ne participe pas à une scène de la colonie.
- Une entrée sans date ne se place pas dans la chronologie. La citer à part, ou l'omettre.
- Une déduction est annoncée comme telle. Sans indice daté, la laisser de côté.

**Sources d'un même fait**
- Utiliser l'entrée fusionnée, y compris ses `complement` et ses `info`. Si deux sources se contredisent, le dire et nommer les deux.
- Ne pas réunir soi-même deux entrées que le script a laissées séparées.

**Ce qu'il ne faut pas vérifier**
- Ne pas juger la vraisemblance des données (âge d'un parent, généalogie, biologie) et ne pas la commenter. Seule compte la cohérence narrative.

**Simples passants**
- Un personnage annoncé par « … passe dans les environs », sans aucune interaction connue (parole, combat, blessure, mort), n'a fait que passer. Ne pas lui inventer de rôle : au plus un détail de décor.

**Pas de spoiler**
- Si une donnée cachée du jeu est rencontrée en lisant une sauvegarde brute (quête `hidden`, bloc `creepjoiner` d'un colon, état de santé non visible), ne pas la révéler, ni laisser entendre ce qu'elle contient.

## Limites connues (à dire à Florian quand c'est utile)

- **Dates** : calculées depuis les ticks, à ±1 jour près (la longitude de la colonie est ignorée). Une entrée « reconstruite » de Colony History datée 0 a perdu sa date d'origine : elle est classée « date inconnue ».
- **Noms internes** : traits, compétences, histoires de vie et états de santé lus dans la sauvegarde sont des noms internes en anglais (`Tough`, `WorkCampSlave37`). Les fiches RimLore (dans `etats`) donnent les noms français.
- **Journal social sans phrase** : pour les interactions du jeu de base, la sauvegarde ne garde que le type (`Chitchat`, `Slight`) ; la phrase n'existe que si un mod l'écrit (Psychology).
- **Compteurs des colons** (tués, dégâts) : stockés sans libellé dans la sauvegarde, donc lus seulement via les fiches RimLore.
- **Ce qui est déjà perdu** avant la première extraction ne revient pas.
- **Mods non pris en charge** : Colonist History (export XML à lire à part), PawnTaleLog. Les ajouter demande de lire leur format puis de modifier le script.
- **Retours de colons** : « a rejoint la colonie » n'est reconnu comme un retour que si une sauvegarde antérieure montrant le colon a été extraite.
- **Personnages jamais vus** : le tri repose sur le champ `everSeenByPlayer` du jeu. Une relation réelle mais sans aucune trace peut être écartée ; elle reste dans `chronique.xml` avec `narratif="hors-recit"`.
- **Comparaison des cartes** : seuls les bâtiments du joueur sont suivis. Les stocks comptent les objets posés sur la carte, y compris ceux des visiteurs, mais pas ceux portés. Si Florian a rechargé une ancienne partie, deux sauvegardes qui se suivent par la date peuvent venir de deux versions différentes de l'histoire.

## Faire évoluer le skill

Toute modification incrémente la version (frontmatter et en-tête). Avant de toucher au script, lire `references/structure-sauvegarde.md`, tester sur une vraie sauvegarde, et vérifier qu'une relance donne 0 nouvel événement.
