# Procédure d'un tirage du Narrateur

Le tirage est **silencieux** : rien de ce qui suit n'apparaît au joueur, sauf en mode
`/tirage(voir)`.

## 1. Lancer le script

```bash
python3 <skills>/jdr-basic/scripts/preparer_tirage.py \
  --campagne /mnt/project/campagne-<slug>.json \
  --jour <jour de jeu actuel>
```

`<skills>` est le dossier parent de ce skill (là où se trouvent aussi `jdr-oracle` et
`jdr-univers`). Le script trouve seul les autres skills, le pack actif et les listes
`mots-*.txt` du projet.

| Option | Quand l'utiliser |
|---|---|
| `--jour N` | **Toujours** : la sauvegarde peut dater du début de session |
| `--etat <fichier>` | Dès le deuxième tirage d'une session : repasse `etat-narrateur.json` du tirage précédent |
| `--karma k` | Juge uniquement, de −2 à +2 (barème dans `archetypes.md`) |
| `--crise` | Le groupe vient de subir une perte lourde en jeu |
| `--accent d…` / `--exclure d…` | Une situation rend un domaine évidemment plus ou moins probable (un voyage dans le vide exclut `terrain`) |
| `--hors-cycle` | `/tirage(maintenant)` : n'avance pas l'Horizon |
| `--retrospectif J` | `/horizon(retrospectif)` après J jours de suspension |
| `--archetype`, `--difficulte`, `--X`, `--univers` | Sans sauvegarde, ou pour tester |
| `--voir` | Sortie lisible (mode `/tirage(voir)`, tests) ; sinon JSON |

`--accent` et `--exclure` servent la vraisemblance, pas la commodité. Ne jamais exclure
un domaine parce que l'événement serait gênant pour le joueur.

## 2. Lire la sortie

| Bloc | Contenu |
|---|---|
| `parametres` | Archétype, difficulté, pack, centre de gravité et ses composantes |
| `tirage.evenements[]` | Pour chaque événement : cadre, ancrage, mots, seed, jour, consignes |
| `etat_suivant` | La dynamique à reporter (`narrateur.dynamique`) |
| `horizon_suivant` | La fenêtre à reporter (`narrateur.horizon`), absent hors cycle |
| `fichier_entree` | Pour relancer un mot : `jdr-oracle/scripts/tirage.py mot --entree <fichier> …` |
| `fichier_etat` | À repasser avec `--etat` au tirage suivant de la session |
| `avertissements` | À lire : pack manquant, liste introuvable, contrainte non satisfaite |

## 3. Interpréter

Appliquer **intégralement** les règles de `/jdr-oracle` (section « Interpréter un
tirage ») : cadre intouchable, ancrage, chaque mot porteur, première idée écartée, test
de cohérence, une seule relance. Lire `pack.md` du pack actif (ton, clichés à éviter) et
`archetypes.md` pour l'esprit de l'archétype.

Les consignes jointes par le script (difficulté 4–5, périphérique, rétrospectif) sont
obligatoires.

## 4. Vérifier le chevauchement

Les événements déjà programmés dans la fenêtre commune restent valables. Un nouvel
événement ne doit pas les contredire ; il peut les aggraver, les éclairer ou les
compliquer.

## 5. Consigner

- Chaque événement : `{id, jour, categorie, gravite, domaine, libelle, detail, statut:
  "à venir", origine: "tirage-<numero>"}` dans `narrateur.evenements_programmes`.
- Le tirage brut et les éventuelles relances : `secrets_mj.journal_tirages`.
- `etat_suivant` → `narrateur.dynamique` ; `horizon_suivant` → `narrateur.horizon`.

Ces écritures ont lieu au prochain `/save`, jamais automatiquement. D'ici là, les garder
en mémoire de conversation.

## 6. Faire vivre l'événement en jeu

L'événement se produit à son jour, ou se manifeste à travers ses signes avant ce jour si
sa visibilité est `indices`. Il n'est jamais annoncé hors-fiction.

### Événements non résolus

Un événement non résolu à la fin de sa fenêtre **ne disparaît pas**, il mute :

| Situation | Mutation |
|---|---|
| Partiellement traité | Réduit en intensité, reste actif |
| Ignoré | Prend de l'ampleur ; le reporter dans `evenements_non_resolus_a_reporter` |
| Aggravé par le joueur | Escalade de catégorie (complication → menace) |
| Résolu | `statut: "résolu"` + `resolution` ; peut produire des conséquences à long terme |

Les événements non résolus deviennent des **ancrages** pour les tirages suivants ; le
Chroniqueur les privilégie fortement.

## Mode de secours, sans exécution de code

Florian lance les dés (voir `jdr-oracle/references/secours.md` pour les mots). Tables
approximatives, sans dynamique, archétype neutre :

#### Catégorie (1d100)

| D | opportunite | neutre | revelation | complication | menace |
|---|---|---|---|---|---|
| 1 | 01–35 | 36–55 | 56–65 | 66–90 | 91–00 |
| 2 | 01–25 | 26–40 | 41–50 | 51–75 | 76–00 |
| 3 | 01–10 | 11–15 | 16–25 | 26–55 | 56–00 |
| 4 | 01–05 | — | 06–10 | 11–35 | 36–00 |
| 5 | 01–03 | — | 04–08 | 09–28 | 29–00 |

#### Gravité (1d100), archétype neutre

| D | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 1 | 01–39 | 40–84 | 85–99 | 00 | — |
| 2 | 01–19 | 20–63 | 64–94 | 95–00 | — |
| 3 | 01–06 | 07–36 | 37–80 | 81–98 | 99–00 |
| 4 | 01 | 02–14 | 15–55 | 56–91 | 92–00 |
| 5 | — | 01–04 | 05–29 | 30–75 | 76–00 |


Nombre d'événements : la valeur basse de l'archétype. Domaine et ancrage : règles de
`jdr-oracle/references/secours.md`.
