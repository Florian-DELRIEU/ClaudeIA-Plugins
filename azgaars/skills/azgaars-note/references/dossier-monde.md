# Le dossier du monde : structure et gabarits Markdown

Texte complet de la section « Le dossier du monde » du SKILL.md de `azgaars-note`. Lire la section utile (outil Read avec `offset` et `limit`).

## Structure

Chaque monde vit dans un dossier chez Florian. Structure de référence, à ajuster s'il l'a déjà organisé autrement :

```
<Monde>/
  monde.md                 tableau de bord : date actuelle, carte de référence, fils en cours
  chronologie.md           index daté de tous les événements, avec liens
  evenements/
    1848-03-printemps-des-peuples.md      événement ponctuel
    guerre-des-deux-empires.md            événement long ou capital, fichier dédié
  <Monde>.map              carte actuelle (voir `references/convention-cartes.md`)
  moteur/banque/           banque du monde (moteur gmworlds) : relations.csv, attitudes.csv, liens-dirigeants.csv, personnages.md, README.md
  docs/                    ancienne banque, même contenu : repli tant que moteur/banque/ n'existe pas (jamais supprimée)
  sauvegarde/
    <Monde>-1848-03.map                   instantané : la carte et toutes ses notes
```

- **`monde.md` ne résume pas le lore** : le lore est dans la carte, un résumé finirait par la contredire. Il donne la date actuelle du monde, la carte de référence, les événements en cours (liens) et les conventions du monde (ère, calendrier).
- **Instantané** : une copie de la carte enregistrée dans `sauvegarde/` sous le nom `<Monde>-<année>-<n°mois>.map` (`references/convention-cartes.md`), au début d'un événement majeur ou à une date clé.
- **Fichiers d'événements** : `AAAA-MM-libelle.md` pour un événement ponctuel, `libelle.md` pour un événement long. Noms en minuscules, avec des tirets, sans accents.

## Gabarit d'événement ponctuel

```markdown
# <Titre>

**Date** : <date du monde> · **Domaine** : <militaire | économie | société | diplomatie | politique | religion | science…> · **Lieux** : <états, villes>
**Acteurs** : <nations, personnages>

<Un ou plusieurs paragraphes : ce qui s'est passé, pourquoi, les conséquences.>

**Suites** : <lien vers un événement long, une note de la carte, ou « aucune ».>
```

## Gabarit d'événement long ou capital

```markdown
# <Titre>

**Période** : <début> – <fin ou « en cours »> · **Domaine** : <…>
**Camps / acteurs** : <…>

## Origines
## Déroulement
### <date> — <phase ou épisode>
## Situation actuelle   (si en cours)
## Conséquences        (si terminé)
## Instantanés de la carte
- <date> : `sauvegarde/<Monde>-<année>-<n°mois>.map` — <ce qu'il montre>
```

## Entrée de chronologie

```markdown
| Date | Événement | Domaine |
|---|---|---|
| 1848-03 | [Printemps des peuples](evenements/1848-03-printemps-des-peuples.md) | société |
```
