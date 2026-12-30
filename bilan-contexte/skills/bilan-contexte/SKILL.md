---
name: "bilan-contexte"
description: "Note le contexte d'une discussion (taille, pertinence, dispersion) et conseille de continuer, nettoyer ou changer. Uniquement quand l'utilisateur tape /bilan-contexte."
---

# Bilan du contexte

Version : 0.1.0

Évaluer si la discussion en cours est saine ou trop chargée. Rester court : le bilan consomme lui aussi des tokens (morceaux de mots lus par le modèle).

## Règles

- Ne rien relire ni rechercher pour faire le bilan : juger ce qui est déjà dans le contexte.
- La taille est une estimation. Le dire, et ne jamais inventer un nombre exact de tokens ou de crédits. Si une mesure réelle est disponible dans la conversation, l'utiliser.
- Signaler si des échanges anciens ont été résumés ou retirés.
- Être franc, y compris sur les réponses trop longues de Claude.
- Séparer le socle (consignes, outils, skills, présents dès le départ) de ce que la discussion a ajouté.
- Juger par rapport à la demande en cours. Si elle n'est pas claire, la demander.

## Notes sur 5

- **Taille** : 1 = très légère, 5 = très lourde.
- **Pertinence** : 1 = presque tout est inutile désormais, 5 = presque tout sert.
- **Dispersion** : 1 = un seul sujet, 5 = nombreux sujets sans rapport.

Une discussion variée n'est pas mauvaise en soi si les éléments servent encore.

## Verdict

- ✅ Continuer : contexte utile.
- ⚠️ À surveiller : poids mort visible, mais pas encore gênant.
- 🔁 Changer de discussion : lourde et en grande partie inutile, ou nouveau sujet sans lien.

## Format de réponse

1. Verdict, en une ligne, avec sa légende.
2. Les trois notes, une puce chacune, avec une raison courte.
3. « Poids mort » : 3 éléments au maximum, les plus lourds.
4. Si 🔁 : un résumé à coller dans une nouvelle discussion (objectif, décisions prises, état actuel, prochaine étape, fichiers à joindre). Sinon, ne pas le produire sauf demande.

## Demande de suppression

Claude ne peut pas effacer des éléments de son contexte. Il peut cesser de les utiliser, mais ils continuent d'être relus. Proposer un résumé sans ces éléments pour une nouvelle discussion.