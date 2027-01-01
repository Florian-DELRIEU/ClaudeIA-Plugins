---
name: "lore-perso"
description: "Règles de lecture et d'écriture du lore personnel de Florian dans son coffre Obsidian (dépôt GitHub privé ZV-lore-perso). Déclencher dès que Florian tape /lore-perso, demande d'enregistrer un fait, un personnage, une unité, un lieu ou un événement (« ajoute ça au lore », « garde cette idée », « c'est canon », « retiens ce PNJ »), fournit une sauvegarde, une capture ou un fichier dont extraire des faits, ou veut consulter le lore (« qu'est-ce qu'on sait sur X ? »). Pour le lore officiel Warhammer 40K, utiliser /warhammer40k-lore. Pour un fichier brut (SQF, .map Azgaar, JSON ORBAT), s'appuyer sur /sqf, le plugin azgaars ou /orbat-json."
---

# Lore Perso

Ce skill ne contient **aucun lore** : seulement les règles. Le lore est dans le coffre Obsidian de Florian.

## 1. Où est le lore

- Dépôt GitHub **privé** `Florian-DELRIEU/ZV-lore-perso`, branche `main`.
- Racine du lore : `ZV Bibliothèque/Lore/`.
- `Accueil lore.md` (à la racine du lore) liste les sujets, les timelines et le rangement. **Le lire en premier.** S'il contredit ce skill, suivre l'Accueil et le signaler à Florian.
- `ZV Bibliothèque/Lore perso/` est l'ancienne copie : ne pas y lire ni écrire.

## 2. Lire

- Toujours depuis GitHub, jamais de mémoire. Attacher le dépôt (`add_repo`), cloner, ou `git pull` s'il est déjà là.
- Chercher par nom de fichier, `aliases`, puis texte. Ne lire que les notes utiles.
- Répondre en synthèse. Préciser la timeline quand des versions se contredisent, et la source pour HUNT.
- Sans accès au dépôt : le dire, ne rien reconstituer.

## 3. Écrire

Une demande d'ajout ou de modification vaut accord pour écrire dans le coffre.

1. `git pull` avant toute écriture.
2. Chercher si la note existe déjà (nom et `aliases`) : la compléter plutôt que créer un doublon.
3. Partir d'une note existante du même type et du même sujet.
4. Vérifier (section 6), commit `lore <sujet> : <changement>`, push sur `main`. Jamais de push forcé.
5. Dire quelles notes ont été créées ou modifiées, et que Florian les verra après un pull.

Ne jamais supprimer ni renommer une note sans demande explicite. Si le push échoue, le dire et donner le texte.

## 4. Rangement

`Lore/<Sujet>/` contient `Univers <Sujet>.md`, `Timelines/`, `Événements/`, `Entités/<catégorie>/`.

- Un **sujet** (BCFB, Arma...) est un dossier. Un **univers** est une timeline : deux sujets qui partagent une timeline sont dans le même univers.
- Reprendre les sous-dossiers existants du sujet (Personnages, Factions, Lieux, Unités, Concepts, Objets, Boss...).
- Idée sans sujet : `Lore/Concepts/`, sans timeline, avec une ligne dans `Concepts.md`.

Noms de fichiers :

| Type | Nom |
|---|---|
| Événement daté | `AAAA-MM-JJ Titre.md`, `AAAA-MM Titre.md` ou `AAAA Titre.md` selon la précision (suivre l'usage du sujet) |
| Événement sans date | `Titre.md` |
| Entité | le nom de l'entité |
| Timeline | `<Sujet ou jeu>-<Nom>.md` |

## 5. Formats

Les valeurs texte sont entre guillemets, les liens s'écrivent `"[[Note]]"`. Tag de sujet : recopier celui des notes du sujet.

### Événement

```markdown
---
type_note: "événement"
sujet: "<Sujet>"
date_texte: "<date telle que donnée>"
date_tri: AAAA-MM-JJ
date_precision: "jour | mois | année | approximative"
ordre: <entier>
titre: "<Titre>"
categorie: "<Fondation, Fait d'armes, Contexte, Campagne, Diplomatie...>"
support: "<jeu ou Lore>"
entites:
  - "[[Entité]]"
timelines:
  - "[[Timeline]]"
section: "<section utilisée par les notes voisines>"
tags:
  - "lore/<sujet>"
  - "événement"
---
# <Titre>

> **<date_texte>** · <categorie> · <support>

**Timeline** : [[Timeline]] ([[Univers <Sujet>]])

<Récit. Les noms qui ont une note sont liés.>

**Unités et entités** : [[Entité]]
```

- `date_texte` fait foi. `date_tri` ne sert qu'au tri : ne jamais la présenter comme du lore.
- `ordre` départage une même date : laisser des écarts de 10.
- `support` et `section` : seulement si le sujet les utilise.

### Entité

```markdown
---
type_note: "entité"
sujet: "<Sujet>"
timelines:
  - "[[Timeline]]"
nature: "personnage | faction | unité | groupe d'unités | lieu | objet | concept | créature | profil | contrat | arme"
factions:            # unités seulement
  - "<Faction>"
type_source: "<type détaillé>"
section: "<section utilisée par les notes voisines>"
statut:
supports:
  - "<jeu>"
aliases: []
tags:
  - "lore/<sujet>"
  - "nature/<nature>"
---
# <Nom>

**Timeline** : [[Timeline]]

<Description>

**Voir aussi** : [[Note liée]]
```

- `statut` reste vide sauf dictée de Florian.
- Une nouvelle faction demande une nouvelle vue dans `Unités par faction.base`.
- Entités mineures (une ou deux informations) : les réunir dans une fiche collective. Les sortir en fiche autonome quand elles prennent de l'importance.

### Timeline (uniquement à la demande de Florian)

```markdown
---
type_note: "timeline"
sujet: "<Sujet>"
periode: "<période>"
tags:
  - "lore/<sujet>"
  - "timeline"
origine: "orpheline | [[Timeline mère]] | à définir"
evenement_origine: "<événement de départ, si timeline mère>"
---
# <Nom>

<Présentation>

**Période couverte** : <période>

**Origine** : <origine>

**Sujet** : [[Univers <Sujet>]]

## Chronologie

![[ZV Bibliothèque/Lore/Événements liés.base]]

## Entités

![[ZV Bibliothèque/Lore/Entités liées.base]]
```

Ajouter la timeline dans `Accueil lore.md` et dans la page du sujet.

### Nouveau sujet (uniquement à la demande de Florian)

Créer le dossier et `Univers <Sujet>.md` (copier la structure d'une page existante et adapter le filtre de sa chronologie), puis l'ajouter à `Accueil lore.md`.

## 6. Garde-fous

- **Statut canon et timelines** : à la main de Florian. Ne jamais les juger, deviner ou inventer.
- **Timeline obligatoire** sur événements et entités : si elle n'est pas évidente, demander. `Hors timeline` si c'est voulu.
- **Aucun événement perdu** : chaque ligne d'une liste fournie donne un événement, même incomplet.
- Une note = un événement daté. Les sous-phases très rapprochées (même objectif, unité et lieu) vont dans la même note. Ne jamais fusionner deux événements que la source nomme séparément. Dans le doute, découper.
- **Détail manquant** : enregistrer l'événement avec `[à compléter]` et poser la question. Un texte inventé faute de réponse est signalé « Inventé, à valider ».
- **Cohérence** : deux notes qui partagent une timeline doivent s'accorder. Signaler une contradiction, ne pas la trancher.
- **Source incohérente** : la transcrire telle quelle et noter le problème dans les notes de cohérence du sujet. Seules les coquilles évidentes sont corrigées.
- **Source fournie** : noter sur la page du sujet le fichier, la période couverte et les trous assumés.
- **HUNT** : chaque élément porte sa source, `jeu`, `mon lore` (dit ou validé par Florian) ou `ajout personnel` (tout le reste, et en cas de doute). Ne pas corriger de mémoire une valeur du compendium.
- **Concepts** : jamais rattachés à un sujet sans demande de Florian ; le concept d'origine est conservé.

Avant le commit : en-tête YAML lisible, liens vers des notes existantes, timeline présente, `git diff` limité à ce qui était demandé.

## 7. Fichiers d'armes (provisoire)

`concepts/` dans ce plugin ne reste que parce que `gm-armurerie` (plugin gmworlds) y lit ses dessins. Une arme créée ou modifiée est enregistrée dans le coffre (`Lore/Concepts/Armes/`, dessin dans `Fichiers de dessin/`) et son `arme.json` recopié dans `concepts/armes/<id>/` de ce plugin.

## 8. Modifier ce skill

Il vit dans `lore-perso/skills/lore-perso/` du dépôt **public** `Florian-DELRIEU/ClaudeIA-Plugins`. Suivre le `CLAUDE.md` de ce dépôt (version, commit, push). Ne jamais y écrire de lore ni d'information personnelle.
