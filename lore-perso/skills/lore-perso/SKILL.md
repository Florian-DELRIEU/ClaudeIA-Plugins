---
name: "lore-perso"
description: "Règles de lecture et d'écriture du lore personnel de Florian dans son coffre Obsidian (dépôt GitHub privé ZV-lore-perso). Déclencher dès que Florian tape /lore-perso, demande d'enregistrer un fait, un personnage, une unité, un lieu ou un événement (« ajoute ça au lore », « garde cette idée », « c'est canon », « retiens ce PNJ »), fournit une sauvegarde, une capture ou un fichier dont extraire des faits, ou veut consulter le lore (« qu'est-ce qu'on sait sur X ? »). Pour le lore officiel Warhammer 40K, utiliser /warhammer40k-lore. Pour un fichier brut (SQF, .map Azgaar, JSON ORBAT), s'appuyer sur /sqf, le plugin azgaars ou /orbat-json."
---

# Lore Perso

Ce skill ne contient **aucun lore** : seulement les règles. Le lore est dans le coffre Obsidian de Florian.

## 1. Où est le lore

- Dépôt GitHub **privé** `Florian-DELRIEU/ZV-lore-perso`, branche `main`.
- Racine du lore : `ZV Bibliothèque/Lore/`.
- `Accueil lore.md` (à la racine du lore) liste les univers, les timelines et le rangement. **Le lire en premier.** S'il contredit ce skill, le signaler à Florian (voir 5 bis).
- `ZV Bibliothèque/Lore perso/` est l'ancienne copie : ne pas y lire ni écrire.

## 2. Lire

- Toujours depuis GitHub, jamais de mémoire. Attacher le dépôt (`add_repo`), cloner, ou `git pull` s'il est déjà là.
- Le coffre compte des centaines de notes : filtrer d'abord par propriété (univers, timelines, nature) et par nom de fichier ou `aliases`, chercher dans le texte, puis lire en entier les notes utiles.
- **Toujours dire de quelle timeline vient chaque information.** Ne jamais mélanger deux timelines sans le signaler ; si la question ne précise pas laquelle et que les versions diffèrent, les présenter séparément ou demander.
- Vérifier la propriété `timelines` de chaque note avant de s'en servir.
- Ne rien inventer : si le coffre ne contient rien, le dire.
- Ne pas présenter un fait comme « canon » si `statut` ne le dit pas : il est « écrit dans la timeline ».
- Si une entrée de `Incohérences à trancher.md` ou des notes de cohérence touche la question, la signaler.
- **Embranchements** : pour une timeline qui a une origine, lire aussi la timeline d'origine, mais seulement jusqu'à `evenement_origine`. La suite de l'origine ne compte pas pour la branche. Si l'événement de départ est « à définir », le dire.
- Distinguer ce qui est écrit dans les notes de ce qui en est déduit, et signaler les passages « Inventé, à valider » ou « [à compléter] ».
- Citer le nom des notes utilisées.
- Répondre en synthèse. Préciser la source pour HUNT.
- Sans accès au dépôt : le dire, ne rien reconstituer.

## 3. Écrire

Une demande d'ajout ou de modification vaut accord pour écrire dans le coffre.

1. `git pull` avant toute écriture.
2. Chercher si la note existe déjà (nom et `aliases`) : la compléter plutôt que créer un doublon.
3. Partir d'une note existante du même type et du même univers.
4. Vérifier (section 6), commit `lore <univers> : <changement>`, push sur `main`. Jamais de push forcé.
5. Dire quelles notes ont été créées ou modifiées, et que Florian les verra après un pull.

Ne jamais supprimer ni renommer une note sans demande explicite. Si le push échoue, le dire et donner le texte.

## 3 bis. Copie du PC et GitHub

- **GitHub fait foi.** La copie du PC (`D:\Documents D\Obsidian Records`) peut être en retard ou contenir des changements non envoyés.
- Quand le PC est connecté et le dossier autorisé (lecture seule), comparer sa version à GitHub (dernier commit dans `.git`, dates des fichiers) et **dire à Florian** s'il n'est pas à jour ou si des versions divergent. Si la comparaison est impossible ou partielle, le dire.
- En cas de conflit, partir de la version GitHub. Ne jamais écraser ni supprimer les changements du PC : les signaler, Florian décide.
- Un envoi (commit) séparé par demande, pour pouvoir revenir en arrière.

## 4. Rangement

`Lore/<Univers>/` contient `Univers <Univers>.md`, `Timelines/`, `Événements/`, `Entités/<catégorie>/`, `Notes de lore/`.

- L'**univers** est le monde où le fait se passe. La **timeline** est une version de son histoire : un univers peut en avoir plusieurs, qui se contredisent.
- Un fait réel a `univers: "monde réel"`, la timeline `[[Historique]]` (notre réalité) et se range dans `Lore/Monde réel/`. S'il est aussi repris tel quel dans une fiction, ajouter les timelines concernées.
- Les faits réels se traitent **comme les autres entrées de lore** (événements, entités, notes de lore : mêmes propriétés et mêmes règles). Seule différence : c'est du réel, donc vérifié et sourcé, jamais complété par de l'invention.
- Entité réelle reprise dans une fiction : même principe des deux notes, la réelle nommée `Nom (monde réel)` avec l'alias `Nom` si les noms sont identiques.
- **Fiction inspirée d'un fait réel** (modifié ou complété pour un lore) : deux notes. La note réelle ne garde que les faits vérifiés, avec leur `source`. La note de fiction garde son univers et ses timelines, porte la propriété `inspiré_de: ["[[note réelle]]"]` et un lien cliquable dans son texte vers la note réelle.
- Reprendre les sous-dossiers existants (Personnages, Factions, Lieux, Unités...).
- Concept : `Lore/Concepts/`, avec une ligne dans `Concepts.md`.

Tri des notes : daté ou arrivé à un moment donné → **événement** ; personne ou chose nommée → **entité** ; idée sans univers → **concept** ; le reste, qui explique comment le monde fonctionne → **note de lore**.

Noms de fichiers : événement `<date> Titre.md` si la date est connue (suivre l'usage de l'univers), sinon `Titre.md` ; timeline `<Univers ou jeu>-<Nom>.md` ; le reste, le nom de la chose.

### Homonymes

- Deux notes d'univers différents portant le même nom : ajouter l'univers entre parenthèses au nom de fichier, `Nom (Univers)`, et garder le nom court dans `aliases`. Les liens existants doivent continuer à pointer vers la bonne note ; renommer la note existante demande l'accord de Florian.
- Même univers et même timeline : préciser au cas par cas (grade, époque...), en demandant à Florian.
- Pas d'identifiant alphanumérique.

## 5. Propriétés et formats

### Socle commun

Événements, entités, timelines, concepts, notes de lore et pages d'univers ont ces propriétés, laissées vides quand elles n'ont pas lieu d'être :

```yaml
type_note:     # événement | entité | timeline | concept | note de lore | univers
univers:
timelines: []  # liens "[[Timeline]]"
supports: []   # jeux ou supports d'origine
source:        # fichier, partie, dictée ; renvoie si possible à une source de la page d'univers
statut:        # rempli par Florian seul
aliases: []
tags: []       # "lore/<univers>", puis au besoin "nature/<nature>", "style/<style>"
ajoutée:       # "AAAA-MM-JJ", jour de création de la note, jamais modifiée ensuite
```

Pour les notes existantes, `ajoutée` reste vide jusqu'à décision de Florian. Les notes de travail (accueil, incohérences, notes de cohérence) n'ont que `type_note: "note"` et `univers`.

### Valeurs et vocabulaire

Toutes les listes de valeurs et de tags sont **extensibles**. Leur liste est tenue dans le coffre, jamais dans ce skill : `Lore/Vocabulaire.md` (`type_note: "note"`, `univers: "tous"`).

- Une section par propriété à valeurs, plus une section `Tags`. Chaque entrée : la valeur, un mot d'explication, les équivalents à ne pas créer (« political » → `politique`).
- Avant d'écrire une note, lire le vocabulaire et reprendre à l'identique la valeur qui convient (orthographe, accents, casse).
- Nouvelle valeur de propriété : seulement si aucune ne convient, la signaler, et l'ajouter au vocabulaire dans le même commit.
- Si la note n'existe pas, la construire à partir des en-têtes réels du coffre. La recouper de temps en temps avec eux (modifications faites à la main dans Obsidian) et signaler les variantes, sans les corriger sans accord.
- Minuscules par défaut, sauf noms propres. Pas de suffixe `(R)` ou `(Fi)` : c'est le rôle de `univers`.

Catégories d'événement de départ : fondation, réorganisation, fait d'armes, campagne, politique, diplomatie, économie, société, contexte. La catégorie reste courte : une précision va en tag (`précision/coup-d-état`), pas dans la catégorie.

### Tags

- En français, en minuscules, **sans espace ni apostrophe** (Obsidian les refuse) : tirets à la place.
- Pas de plafond par note : ajouter tous ceux qui aident à la retrouver, et enrichir les notes au fil du temps.
- Vérifier d'abord qu'un tag existant ne couvre pas déjà l'idée.
- Nouveau tag : l'annoncer à Florian avec sa justification et attendre son accord. Il peut ne concerner qu'une note au départ.

### Événement

Socle, plus :

```yaml
titre:
date:          # texte entre guillemets, chiffres seulement
date_fin:      # seulement pour une période, sinon absente
ordre:         # entier : départage
categorie:     # fondation, fait d'armes, campagne, contexte... (voir vocabulaire)
entites: []
ere:           # toujours remplie : celle de la timeline, sauf exception
```

- `date` : du plus grand au plus précis, séparé par des tirets, aussi précise que la source le permet : `"1830-01-01"`, `"1830-01"`, `"1830"`. Aucun « vers » ni commentaire : la nuance va dans le corps.
- Toujours entre guillemets, avec des zéros pour garder la même largeur (`"0950"`, `"01"`), sinon le tri est faux.
- Calendrier propre à un univers : même principe. Warhammer 40K : le millénaire va dans `ere` (`"M41"`), puis année (3 chiffres) et fraction d'année (3 chiffres), `"999-123"`. La date impériale écrite à l'envers (`0.123.999.M41`) reste dans le corps.
- Date inconnue : `date` vide.
- Tri des tableaux : `ere`, puis `date`, puis `ordre`.
- `ordre` : départage deux événements de même date ou place ceux sans date, par dizaines (10, 20, 30) pour pouvoir intercaler.

Corps : `# <Titre>`, une ligne `> **<date telle que la source la donne>** · <categorie>`, la ligne `**Timeline** : [[...]]`, le récit avec liens, puis `**Unités et entités** : ...`.

### Entité

Socle, plus :

```yaml
nature:        # personnage, faction, unité, groupe d'unités, lieu, objet, créature, concept, profil, contrat...
factions: []   # unités seulement
titre:         # facultatif, si le nom du fichier ne suffit pas
```

Corps : `# <Nom>`, la ligne `**Timeline** : [[...]]`, la description, `**Voir aussi** : ...`.

- Une nouvelle faction demande une nouvelle vue dans `Unités par faction.base`.
- Entités mineures : fiche collective, puis fiche autonome quand elles prennent de l'importance.

### Timeline (à la demande de Florian)

Socle, plus :

```yaml
origine:           # "orpheline" | "[[Timeline d'origine]]" | "à définir"
evenement_origine: # événement d'où part l'embranchement
ere:               # "ap. J.-C.", "M41", ère d'une carte FMG...
```

Deux timelines peuvent partir de la même origine à des événements différents. Pas de période couverte. Une timeline n'est jamais figée.

Corps : présentation, puis `## Chronologie` avec `![[ZV Bibliothèque/Lore/Événements liés.base]]` et `## Entités` avec `![[ZV Bibliothèque/Lore/Entités liées.base]]`. L'ajouter à `Accueil lore.md`.

### Concept

Socle (`univers` et `timelines` vides), plus :

```yaml
nature:   # arme, tenue, faction, créature, idée...
epoque:   # texte libre et vague : "XIXe siècle", "années 1930"
```

Le style (steampunk, solarpunk, gothique) va en tag `style/...`.

### Note de lore

Socle, plus :

```yaml
theme:    # religion, doctrine militaire, économie...
```

Explique comment fonctionne le monde. **Aucune propriété de date** : si c'est daté, c'est un événement. Les récits en font partie.

### Page d'univers (nouvel univers à la demande de Florian)

Socle, sans lore propre : une courte présentation et une **réserve de sources**.

- Le format de date de l'univers, s'il diffère du format standard : le lire avant d'écrire une date.
- Sites web, fichiers, dossiers du PC (`` `D:\chemin\du\dossier` ``), avec ce que chaque source couvre ou non.
- Dans le coffre : des liens ou de petits fichiers seulement, pas de gros PDF.
- Un chemin du PC ne se lit que PC allumé et connecté, après accord d'accès au dossier, en lecture seule sauf demande. S'il est inaccessible, le dire.

### Affichage des dates

- `date` et `date_fin` sont stockées en année-mois-jour et typées `text` (`.obsidian/types.json`).
- Dans les tableaux (`.base` et blocs intégrés), les afficher en JJ/MM/AAAA ou MM/AAAA par une colonne calculée (`formulas`), et trier sur `ere`, `date`, `ordre`, jamais sur la colonne calculée. Reprendre les formules d'un tableau existant.

## 5 bis. Transition (tant que le coffre n'est pas converti)

Les notes existantes et les tableaux du coffre utilisent encore `sujet`, `support`, `date_texte`, `date_tri`, `date_precision`, `section`, `type_source` et `periode`.

- **Lecture** : accepter les deux formats (`sujet` = dossier, `date_texte` = `date`).
- **Nouvelles notes** : format ci-dessus, plus `sujet` (nom du dossier) et, si la date est connue, `date_tri` (AAAA-MM-JJ), pour qu'elles apparaissent dans les tableaux.
- **Notes existantes** : ne pas convertir leurs en-têtes sans demande de Florian.
- Pendant cette période, ce skill prime sur `Accueil lore.md` pour les propriétés.

Supprimer cette section une fois le coffre converti.

## 6. Garde-fous

- **Statut canon et timelines** : à la main de Florian. Ne jamais les juger, deviner ou inventer.
- **Timeline obligatoire** sur événements et entités : si elle n'est pas évidente, demander. `Hors timeline` si c'est voulu.
- **Aucun événement perdu** : chaque ligne d'une liste fournie donne un événement, même incomplet.
- Une note = un événement daté. Les sous-phases très rapprochées (même objectif, unité et lieu) vont dans la même note. Ne jamais fusionner deux événements que la source nomme séparément. Dans le doute, découper.
- **Détail manquant** : enregistrer l'événement avec `[à compléter]` et poser la question. Un texte inventé faute de réponse est signalé « Inventé, à valider ».
- **Compléter** : un ajout qui ne contredit rien s'écrit à la suite dans la note existante, sans réécrire l'ancien texte.
- **Contradiction** avec une note de la même timeline : la signaler et demander à Florian de choisir. S'il ne tranche pas, garder les deux versions dans la même note, clairement séparées et avec leur source, et ajouter une ligne dans `Incohérences à trancher.md`. Ne jamais écraser en silence. Entre timelines différentes, ce n'est pas une contradiction.
- **Source incohérente** : la transcrire telle quelle et noter le problème dans les notes de cohérence de l'univers. Seules les coquilles évidentes sont corrigées.
- **Source fournie** : noter sur la page de l'univers le fichier, la période couverte et les trous assumés.
- **HUNT** : chaque élément porte sa source, `jeu`, `mon lore` (dit ou validé par Florian) ou `ajout personnel` (tout le reste, et en cas de doute). Ne pas corriger de mémoire une valeur du compendium.
- **Concepts** : jamais rattachés à un univers sans demande de Florian ; le concept d'origine est conservé.

Avant le commit : en-tête YAML lisible, liens vers des notes existantes, timeline présente, `git diff` limité à ce qui était demandé.

## 7. Fichiers d'armes (provisoire)

`concepts/` dans ce plugin ne reste que parce que `gm-armurerie` (plugin gmworlds) y lit ses dessins. Une arme créée ou modifiée est enregistrée dans le coffre (`Lore/Concepts/Armes/`, dessin dans `Fichiers de dessin/`) et son `arme.json` recopié dans `concepts/armes/<id>/` de ce plugin.

## 8. Modifier ce skill

Il vit dans `lore-perso/skills/lore-perso/` du dépôt **public** `Florian-DELRIEU/ClaudeIA-Plugins`. Suivre le `CLAUDE.md` de ce dépôt (version, commit, push). Ne jamais y écrire de lore ni d'information personnelle.
