# azgaars-maj — détails de la procédure

Compléments du `SKILL.md`, à lire **par section** quand l'étape correspondante l'exige. Rien ici ne remplace une règle du `SKILL.md`.

## A. Choisir les deux cartes : cas particuliers

- **Pas de dossier `sauvegarde/`**, ou rien dedans : liste les autres `.map` du dossier avec leur
  date de modification, et demande laquelle sert de référence. Ne devine pas.
- **FMG ouvert avec le connecteur** (`fmg_status`) : la carte actuelle peut être celle qui est
  ouverte. Exporte-la (`export_map`, qui n'écrase rien), puis récupère le fichier pour le script.
  Si un point de restauration sert de référence, `checkpoint_diff` donne un premier aperçu, mais
  le script a besoin de deux fichiers `.map`.
- Une ancienne carte (depuis la 1.108) est lue après conversion en mémoire. Seule limite : une carte
  d'avant la 1.159 ne se compare pas à une carte d'après (l'histoire a changé de forme) ; ré-enregistre
  la plus ancienne dans FMG. Une carte plus récente que
  la version du plugin se lit sans confirmation (lecture seule) ; signale-le et propose
  `azgaars-version`.

## B. Lire les constats

Chaque constat porte : `ref` (C-001…), `type`, `kind` et `id` de l'élément, `name`, `section`,
`constat` (avant → après, chiffres réels), `skills`, `noteChanged`, et selon le cas `heirs`
(héritiers d'un état supprimé), `from` (ancienne clé d'une formation transférée), `mention`
(ancien nom cité), `explainedByEvent` (diplomatie).

- **décision** : point de canon. Pose une question fermée, avec la correction qui suivrait chaque
  réponse. Exemple : « Fiupia a disparu, ses provinces sont à Castefia : archiver sa note dans
  celle de l'Empire, la vider, ou la garder telle quelle ? »
- **correction** : remplacement exact (nom, réglage, chiffre cité).
- **réécriture** : passage à reformuler ; montre l'extrait avant et après.
- **à relire** : le script ne juge pas le texte. C'est à toi de lire la note (étape 3).
- **Diplomatie sans événement** (`explainedByEvent` faux) : la cause est inconnue, c'est une décision.
- **Mentions** : un ancien nom dans une note peut être légitime (« l'ancienne Fiupia »). Ne propose
  une correction que si la phrase décrit le présent.

Limites, à dire franchement si elles comptent : le script ne comprend pas une phrase fausse sans
nom ni chiffre (« la plus forte armée du continent ») ; il ne signale pas un ancien nom encore
porté par une autre entité vivante ; il compare deux états de la carte, pas l'histoire entre les deux.

## C. Gabarit du changelog et cas particuliers

Un tableau, une ligne par correction, regroupées par élément, les décisions en tête. Les lignes
« à relire » qui restent (aucune correction proposée) sont listées **sous** le tableau.

```markdown
## Changelog — <actuelle> contre <référence>

| ID | Type | Élément | Section | Constat (avant → après) | Correction proposée | Skill |
|---|---|---|---|---|---|---|
| C-001 | décision | Fiupia (état 21) | toute la note | état supprimé, provinces passées à Castefia | archiver sa note dans celle de l'Empire ? | azgaars-note |
| C-002 | correction | Castefia (état 6) | en-tête | « Confédération » → « Empire tallien » | remplacer le nom complet et la forme | azgaars-note |
| C-003 | réécriture | Castefia (état 6) | armée | 10 → 14 formations ; 29 975 → 52 051 h | aperçu ci-dessous | azgaars-note |

À relire :
- C-009 · 1re Division « Rocia » · bannière : transférée de Fiupia à Castefia

Aperçu C-003 : avant « … » / après « … »
```

- Garde les numéros du script ; une ligne que tu ajoutes prend le numéro suivant le dernier.
- Au-delà d'environ 25 lignes, découpe par nation et fais valider chaque partie à son tour.
- **Fichier d'événement** : un fichier manquant dans `evenements/` est seulement signalé. N'en
  propose un brouillon (une ligne de plus dans le changelog, à valider) que si Florian le demande
  explicitement ; sinon, non.
- **Fichiers hors carte** (`monde.md`, `chronologie.md`, documents du projet) : ne les vérifie que
  si Florian le demande explicitement, et seulement en signalement, sans les corriger.

## D. Appliquer : connecteur ou fichier

| | FMG ouvert (connecteur) — chemin par défaut | FMG fermé (fichier) — repli |
|---|---|---|
| Avant d'écrire | `checkpoint_create` (libellé : « avant azgaars-maj <date> ») | la source n'est jamais écrasée |
| Écrire | outils du connecteur dans l'ordre du lot (`set_note`, `rename`, `set_relation`…) | `fmg_edit.py --ops lot.json --dry-run`, puis `--out` vers un nouveau fichier |
| Contrôler | `checkpoint_diff` contre le point créé, puis `map_check` | `fmg_check.py` sans erreur ; `fmg_diff.py --blocks-only` ne montre que les blocs attendus |
| Revenir en arrière | `checkpoint_restore` (avec confirmation de Florian) | garder l'ancienne carte |

- **Échec au milieu d'un lot** (connecteur) : arrête-toi, propose `checkpoint_restore`, et rends la
  ligne fautive avec l'erreur.
- **Lignes « banque »** validées : elles s'écrivent dans les fichiers de `docs/` selon la section 6
  de `references/banque-docs.md` du skill `azgaars-lire` (format, lien fermé puis nouvelle ligne).
  Si un fichier est ouvert dans Excel, l'écriture échoue : demande de le fermer ou d'écrire sous un
  autre nom.
- **HTML des notes** : règles d'`azgaars-note` (balises autorisées, pas de `th`, échappement).
  Construis le HTML dans un script Python, jamais dans la ligne de commande.
- **Économie touchée** : rappelle de régénérer l'économie dans FMG si des réglages ont changé.
