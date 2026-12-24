# Dynamique du Narrateur

La dynamique est la **mémoire** du Narrateur entre deux tirages. C'est elle qui donne aux
archétypes leur rythme, à la manière des narrateurs de RimWorld : montée de la tension,
répit après une catastrophe, refus de frapper deux fois au même endroit.

Le script calcule tout ; Claude n'effectue aucun de ces calculs de tête. Il conserve
seulement l'`etat_suivant` renvoyé par le script et le passe à la sauvegarde au `/save`
(`narrateur.dynamique`).

## Les cinq mécanismes

### 1. Courbe de tension

Propre à chaque archétype (voir `archetypes.md`). Elle décale le centre de la gravité
d'un tirage à l'autre. Champ : `cycle_position` (Chroniqueur), `derniere_gravite_max`
(Barde), `karma` (Juge).

### 2. Adaptation

Après un coup dur, le monde lève le pied, plus ou moins selon l'archétype.

- Chaque complication ou menace de gravité ≥ 4 tirée ajoute 1.
- `--crise` ajoute 2 : à utiliser quand le groupe vient de **subir** en jeu une perte
  lourde (mort d'un allié, destruction d'une ressource vitale), même si elle ne vient pas
  d'un tirage.
- Diminue de 1 à chaque tirage. Plafond 4.
- Effet : centre de gravité − 0,5 par point, × le respect de l'archétype (Chroniqueur et
  Barde 1 · Juge 0,5 · Impitoyable 0,25 · Aléa 0), × l'atténuation de la difficulté.

### 3. Délai entre événements majeurs

Pas deux événements de gravité ≥ 4 trop rapprochés. Tant que `tirages_depuis_majeur` est
inférieur au délai de l'archétype (Chroniqueur 2 · Barde, Juge, Impitoyable 1 · Aléa 0 ;
−1 à D5), les gravités 4 et 5 sont impossibles.

### 4. Lassitude des domaines

Un domaine tiré lors des trois derniers tirages voit son poids divisé par deux à chaque
occurrence. Au sein d'un même tirage, un domaine déjà tiré pèse × 0,4. Le monde ne frappe
pas toujours au même endroit.

### 5. Rotation des ancrages, mots et seeds

- Un ancrage utilisé dans les trois derniers tirages pèse × 0,4.
- Les 40 derniers mots sont exclus.
- Les 12 derniers seeds sont exclus.

## Champs de `narrateur.dynamique`

| Champ | Défaut | Rôle |
|---|---|---|
| `numero_tirage` | 0 | Compteur |
| `cycle_position` | 0 | Position dans le cycle du Chroniqueur |
| `adaptation` | 0 | 0 à 4 |
| `tirages_depuis_majeur` | 99 | Pour le délai entre majeurs |
| `derniere_gravite_max` | 0 | Pour l'oscillation du Barde |
| `karma` | 0 | Dernier karma passé pour le Juge |
| `historique_domaines` | [] | Domaines par tirage, 9 derniers |
| `historique_ancrages` | [] | Ids d'ancrage par tirage, 9 derniers |
| `historique_mots` | [] | 40 derniers mots |
| `historique_seeds` | [] | 12 derniers seeds |
| `mode_tirage` | `cache` | `cache` ou `visible` (`/tirage(voir)`) |

Une sauvegarde sans `dynamique` se charge normalement : le script applique les valeurs
par défaut.

## Sans sauvegarde

Le script écrit à chaque tirage un fichier `etat-narrateur.json` (chemin indiqué dans sa
sortie). Au tirage suivant de la même session, le lui repasser avec `--etat <fichier>` :
la dynamique se poursuit sans sauvegarde.

`--etat` prime aussi sur la sauvegarde : c'est ce qui permet d'enchaîner plusieurs tirages
dans une session avant le `/save` suivant, sans que la sauvegarde (encore à l'état
précédent) ne remette la dynamique à zéro.

Entre deux sessions, seul `/save` conserve la dynamique : le conteneur est réinitialisé et
`etat-narrateur.json` disparaît.
