# Mode de secours — sans exécution de code

À utiliser seulement si l'environnement ne permet pas de lancer `tirage.py`. L'annoncer
une fois, hors-fiction :

```
[Pas d'exécution de code disponible : tirage en mode dégradé, aux dés physiques.]
```

Florian lance déjà ses dés en partie : il lance aussi ceux du Narrateur. Claude annonce
ce qu'il faut lancer, attend les résultats, puis interprète comme d'habitude.

## Ce qui se tire aux dés

| Élément | Comment |
|---|---|
| Catégorie | 1d100 sur la table de la difficulté active (`jdr-basic/references/narrateur/procedure.md`) |
| Gravité | 1d100 sur la table de la difficulté active (même fichier) |
| Mots | Pour chaque emplacement : 1d10 pour la page, 1d100 pour le mot (`secours-tables.md`) |
| Joker | 1d10 avant la page : 1–3 concret · 4–6 dynamique · 7–9 abstrait · 10 relancer |

## Ce que Claude choisit lui-même

Le domaine et l'ancrage, faute de tables de poids. Pour limiter le biais :

- **Domaine** : prendre le domaine **le moins sollicité** des trois derniers tirages, pas
  le plus naturel pour la scène.
- **Ancrage** : écarter les deux PNJ ou éléments les plus présents dans les dernières
  scènes, puis choisir parmi les autres.
- La proximité et la visibilité se déduisent des mots.

La dynamique du Narrateur (courbe, adaptation, délai entre majeurs) n'est pas appliquée en
mode dégradé. Le noter dans le journal du tirage.

## Mots d'univers

Les listes de `jdr-univers/mots/` ne sont pas numérotées. En mode dégradé, tirer les trois
mots dans la liste générique, puis remplacer **au plus un** mot (le joker) par le mot de la
liste d'univers qui en est le plus proche par le son ou par le sens. Ce n'est pas du
hasard pur, mais l'éloignement des deux autres mots reste préservé.

## Régénérer les tables

Après toute modification de la liste générique, régénérer les tables dès que l'exécution de
code est de nouveau disponible :

```bash
python3 scripts/tirage.py tables-des --sortie references/secours-tables.md
```
