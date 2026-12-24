---
name: jdr-generateur
description: "Improvise un PNJ, un lieu, un objet, une rumeur, une rencontre ou une petite table (météo, complication, nom rapide), pour tout univers (fantasy, SF, contemporain, horreur), vocabulaire neutre par défaut. Déclencher pour /jdr-generateur (ex /gm-generateur), /generateur et tout élément imprévu : « génère-moi un PNJ », « j'ai besoin d'un lieu », « trouve-moi un objet », « donne-moi une rumeur », « improvise une rencontre », « un nom rapide pour… ». Événements du Narrateur → jdr-oracle ; voix d'un PNJ existant → jdr-caractere ; cohérence avec la campagne → jdr-memoire."
---

# GM Générateur

Contenu improvisé à la demande : PNJ, lieux, objets, rumeurs et accroches, petites tables (rencontres, météo, complications, noms rapides). Complète `jdr-basic` quand une scène appelle un élément non prévu, sans le remplacer.

- Un PNJ généré qui prend la parole : `jdr-caractere` le complète en fiche (caractère, statut, motivation) et règle sa façon de parler.
- Les **événements** du Narrateur ne viennent pas d'ici : `jdr-oracle` tire un cadre pondéré et trois mots à interpréter.

## Principe général

1. **Identifier la catégorie.** Ambiguë (« génère-moi un truc ») : demander en une phrase courte laquelle (PNJ / lieu / objet / rumeur / autre) plutôt que deviner.
2. **Lire le fichier de référence** de la catégorie avant de générer : jamais d'entrée qui ignore les tables.
3. **Pondération par palier**, pas de tirage uniforme : commun (≈ 60 %, plausible, sans relief), inhabituel (≈ 30 %, détail mémorable sans être disruptif), rare (≈ 10 %, élément marquant, accroche possible pour la suite). Tirer un vrai d10 par script quand le code est disponible (1-6 commun, 7-9 inhabituel, 10 rare), plutôt que simuler le ratio de tête.
4. **Croiser les tables** si le contexte s'y prête : un tenancier de taverne pioche aussi dans `lieux.md` (l'endroit) et `rumeurs.md` (ce qu'il sait).
5. **Vocabulaire neutre par défaut** : aucune table n'est écrite pour un univers ; adapter au ton de la partie. Pas de jargon 40k, SF ou fantasy sauf si Florian précise l'univers ou si une partie tourne avec un pack actif (`jdr-univers`, section « Ton » de `pack.md`). Les extensions par univers vivent dans `jdr-univers` (packs, listes de mots) ; une intégration plus poussée avec ces packs et la banque de mots de `jdr-oracle` est prévue plus tard.
6. **Cohérence si `jdr-memoire` est actif** : avant de livrer un PNJ ou un lieu « nouveau », vérifier qu'il ne contredit rien d'établi (nom déjà pris, lieu décrit autrement). Sans `jdr-memoire` chargé, générer librement.
7. **Sortie courte, jouable** : quelques lignes, lisibles à voix haute sans reformuler ; pas de long paragraphe sauf demande.

## Catégories (`references/`)

| Fichier | Contenu |
|---|---|
| `pnj.md` | Traits, motivations, secrets, métiers, attitude initiale ; exemple d'usage en fin de fichier |
| `lieux.md` | Types de lieux, détails sensoriels, éléments perturbateurs |
| `objets.md` | Types d'objets, rareté, particularités narratives |
| `rumeurs.md` | Rumeurs, accroches de quête, fiabilité de la source |
| `extras.md` | Rencontres, météo et ambiance, complications soudaines, noms rapides, réactions de PNJ, prix rapide |
