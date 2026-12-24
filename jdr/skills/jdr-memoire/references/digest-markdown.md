# Digest Markdown

Compagnon lisible du JSON. Régénéré à chaque `/save`, **depuis le JSON**, jamais
depuis la mémoire de conversation.

Nom du fichier : `campagne-<slug>.md`, même slug que le JSON.

## Ce qu'il est et ce qu'il n'est pas

C'est un **confort de lecture pour Florian**. Il lui permet de relire l'état de sa
campagne sans ouvrir un fichier JSON de neuf cents lignes.

Ce n'est **pas** une source de vérité. Ne jamais le lire pour reconstruire un état.
Si seul le Markdown est disponible, le dire et réclamer le JSON.

**Il exclut `secrets_mj` par construction.** C'est ce qui le rend lisible sans risque
de se gâcher la partie. Ne jamais y faire figurer une information réservée au MJ,
même reformulée, même allusive.

Il exclut aussi les détails de `narrateur` : les événements programmés non joués et la
`dynamique` n'y apparaissent pas, ni le `journal_tirages` (dans `secrets_mj`). Seuls
figurent l'archétype, la difficulté, la fenêtre et le pack d'univers, accessibles au
joueur via `/narrateur` et `/univers`.

## Structure

Reprendre cet ordre, qui va du plus immédiatement utile au plus contextuel.

```markdown
# [Titre de la campagne]

> [Système] · [Univers] · rév. [N] · sauvegardé le [date] · [X] sessions

## Où on en est

[Trois à cinq lignes de prose : jour de jeu, position, situation immédiate,
ce qui est en train de se jouer. Doit suffire à reprendre le fil.]

**Prochaine échéance** : [libellé] · [quand]

## [Nom du personnage joueur]

[Une ligne de concept.]

| | |
|---|---|
| Blessures | [x] / [max] |
| [Ressource narrative] | [x] / [max] |
| [Compteurs] | [valeurs] |

**Caractéristiques** — [liste inline, séparée par des points médians]

**Talents** — [liste inline]

[Notes utiles : équipement dissimulé, améliorations en suspens.]

## [Nom du vaisseau ou possession majeure]

[Une ligne de description.]

| | |
|---|---|
| Coque | [x] / [max] |
| Moral | [x] / 100 |
| [Systèmes clés] | [état] |

[Aménagements et règles d'accès notables.]

## Ressources

**Trésorerie** : [montant]
**Dettes** : [montant] · [créancier] · échéance [quand]
**Revenus attendus** : [montant] · [condition] · non acquis

[Budgets commandés et non livrés, dépenses récurrentes.]

## Qui est qui

### Cercle rapproché
- **[Nom]**, [titre] — [une ligne : rôle, tempérament, état actuel]

### Officiers et proches
- **[Nom]**, [titre] — [une ligne]

### Sous surveillance
- **[Nom]**, [titre] — [une ligne, raison de la surveillance]

### Externes
- **[Nom]**, [titre] — [une ligne]

## Qui sait quoi

[Restitution de `information_compartimentee`, en listes par cercle.
Section importante à conserver telle quelle : c'est celle que Florian
consulte pour vérifier une incohérence.]

## Factions

| Faction | Disposition | État |
|---|---|---|
| [nom] | [disposition] | [une ligne] |

## Lieux

| Lieu | Statut | Note |
|---|---|---|
| [nom] | [statut] | [une ligne] |

## Intrigues en cours

### [Titre] — [priorité] · [statut]
[Résumé en deux ou trois lignes. Prochaine étape, verrous, atouts.]

## Intrigues résolues ou gelées

- **[Titre]** — [statut] · [une ligne]

## Canon verrouillé

- **[quand]** — [fait]

## Règles de table

[Restitution condensée de `regles_maison`. Utile à Florian pour vérifier
que le MJ applique bien ses conventions.]

## Narrateur

Archétype [nom] · difficulté [n] ([libellé]) · fenêtre X=[x], pas [x/2] · [état] · pack [pack_univers]

Monde passif : niveau [n] ([libellé])
[Les cinq axes en liste.]

## Journal

### Session [n] — [période]
[Résumé.]

**Tournants**
- [tournant]
```

## Règles de rédaction

**Prose complète dans les sections narratives**, tableaux uniquement pour les chiffres
et les listes homogènes. Un digest illisible ne sert à rien.

**Une ligne par PNJ dans « Qui est qui ».** La fiche complète vit dans le JSON et
s'obtient par `/pnj()`. Ici, il faut pouvoir balayer trente noms en une minute.

**Regrouper les PNJ par cercle**, pas par ordre alphabétique ni d'apparition. Florian
cherche « qui est dans mon conseil » avant de chercher un nom précis.

**Conserver « Qui sait quoi » intégralement.** C'est la section qu'il consulte pour
arbitrer une incohérence, elle ne se condense pas.

**Ne pas dupliquer le JSON.** Si une information n'apporte rien à la lecture humaine
(identifiants techniques, historiques de trésorerie ligne à ligne, statuts internes
d'événements), l'omettre.

## Longueur

Proportionnelle à la campagne. Pour un JSON de neuf cents lignes, viser deux cent
cinquante à trois cent cinquante lignes de Markdown. Au-delà, le digest cesse d'être
un digest.

Si la campagne devient trop grosse pour tenir dans cette limite, sacrifier en priorité
le journal des sessions anciennes et les intrigues résolues, jamais « Où on en est »,
« Qui sait quoi » ou les intrigues actives.
