# Schéma du fichier de sauvegarde

Version `gm-memoire/1.1` (identifiant de format, gardé tel quel : le skill s'appelle `jdr-memoire` depuis la 0.14.0,
mais les sauvegardes existantes portent ce nom).

**Compatibilité** : un fichier `gm-memoire/1.0` se charge sans conversion. Les champs
ajoutés en 1.1 (`meta.pack_univers`, `narrateur.dynamique`, champs étendus des
événements, `secrets_mj.journal_tirages`, `ancrable`) prennent leur valeur par défaut
quand ils sont absents, et sont écrits au premier `/save` suivant.

## Sommaire

1. [Principes généraux](#principes-généraux)
2. [`meta`](#meta)
3. [`temps`](#temps)
4. [`regles_maison`](#regles_maison)
5. [`personnage_joueur`](#personnage_joueur)
6. [`vaisseaux`](#vaisseaux)
7. [`ressources`](#ressources)
8. [`narrateur`](#narrateur)
9. [`monde_passif`](#monde_passif)
10. [`pnj`](#pnj)
11. [`conseils`](#conseils)
12. [`information_compartimentee`](#information_compartimentee)
13. [`factions`](#factions)
14. [`lieux`](#lieux)
15. [`chronologie_verrouillee`](#chronologie_verrouillee)
16. [`intrigues`](#intrigues)
17. [`secrets_mj`](#secrets_mj)
18. [`journal_sessions`](#journal_sessions)
19. [Adapter le schéma à un autre univers](#adapter-le-schéma-à-un-autre-univers)

## Vue d'ensemble

| Section | Contenu |
|---|---|
| `meta` | Identité de la sauvegarde, révision, slug, pack d'univers |
| `temps` | Jour de jeu, position, comptes à rebours |
| `regles_maison` | Conventions de table, format des jets, style |
| `personnage_joueur` | Fiche complète du PJ |
| `vaisseaux` | Véhicules majeurs et leur état détaillé |
| `ressources` | Trésorerie, dettes, cargo, revenus attendus |
| `narrateur` | Archétype, difficulté, Horizon, dynamique, événements programmés |
| `monde_passif` | Niveau de difficulté passive et ses cinq axes |
| `pnj` | Fiches, séparées de `secrets_mj` |
| `conseils` | Instances de décision et leur composition exacte |
| `information_compartimentee` | Qui sait quoi |
| `factions` | Dispositions et pénétrations |
| `lieux` | Visités, traversés, à venir |
| `chronologie_verrouillee` | Canon immuable |
| `intrigues` | Fils ouverts, statuts, verrous |
| `secrets_mj` | Réservé MJ, jamais affiché, dont le journal des tirages |
| `journal_sessions` | Résumés et tournants |

---

## Principes généraux

**Les `id` sont stables et définitifs.** Format `snake_case`, ASCII, sans accent.
Un `id` attribué ne change jamais et n'est jamais réutilisé pour une autre entité.
Le libellé affiché (`nom`, `titre`) peut évoluer librement.

**Aucune section n'est obligatoire au sens strict**, mais une sauvegarde sans
`meta`, `temps` et `narrateur` ne permet pas une reprise fiable.

**Les champs préfixés d'un underscore** (`_note`, `_avertissement`) sont des consignes
adressées au MJ, jamais du contenu de jeu.

**Écrire en prose complète dans les champs texte**, pas en télégraphique. Le fichier
doit être compréhensible par un MJ qui n'a aucun souvenir de la partie.

**Ne pas inventer pour combler.** Un fait non établi en jeu s'écrit
`"NON DÉFINIE"` ou `"non établi"`, jamais une invention plausible. Un blanc assumé
se remplit en jouant ; une invention silencieuse devient du faux canon.

---

## `meta`

Identité et traçabilité de la sauvegarde.

| Champ | Type | Rôle |
|---|---|---|
| `schema` | string | `"gm-memoire/1.1"`. Permet de détecter un fichier d'une autre version |
| `slug` | string | Identifiant court de la campagne, sert au nom de fichier |
| `titre` | string | Titre lisible |
| `univers` | string | Ex. `"Warhammer 40,000"` |
| `pack_univers` | string | Id du pack `/jdr-univers` actif. Ex. `"rogue-trader"`. Défaut : `"generique"` |
| `systeme` | string | Ex. `"Rogue Trader (Fantasy Flight Games)"` |
| `langue` | string | Langue de jeu |
| `joueur` | string | Nom du joueur |
| `cree_le` | date | Première session |
| `derniere_sauvegarde` | date | Mise à jour à chaque `/save` |
| `revision` | entier | **Monotone croissant.** Incrémenté à chaque `/save` |
| `sessions_jouees` | entier | Compteur |
| `table_associee` | string | Le skill de conduite de partie, normalement `"jdr-basic"` (`"gm-basic"` dans les sauvegardes d'avant la 0.14.0 : même skill) |
| `note_reprise` | string | Consigne affichée au MJ au chargement |

`revision` est le garde-fou anti-régression. Si le fichier fourni a une révision
inférieure à celle déjà connue en contexte, prévenir Florian avant de continuer.

---

## `temps`

Où on en est dans le temps de la fiction.

| Champ | Rôle |
|---|---|
| `unite` | Ce que compte `jour_courant`. Ex. `"jour de voyage depuis Sentinel Station"` |
| `jour_courant` | Entier. Sert de référence à l'Horizon Glissant |
| `moment_courant` | `"matin"`, `"soirée"`, etc. |
| `date_in_fiction` | Date ou repère narratif |
| `position` | Où se trouvent physiquement les personnages |
| `prochaine_echeance_narrative` | Le prochain rendez-vous prévu de l'intrigue |
| `compte_a_rebours[]` | Échéances avec pression temporelle |

Chaque compte à rebours porte `id`, `libelle`, `jour_limite`,
`jours_restants_estimes`, `modificateur` (ce qui a fait bouger la date), `statut`.

`jour_courant` doit rester cohérent avec `narrateur.horizon`. Les deux avancent
ensemble ; une désynchronisation casse le calcul du prochain tirage.

---

## `regles_maison`

Les conventions de table. C'est ce qui évite de reprendre de mauvaises habitudes
après une coupure.

Champs libres, mais couvrir au minimum : qui lance les dés, le format de demande de
jet, la politique de bonus de roleplay, le traitement des points de destin ou
équivalent, les règles physiques ou techniques maison, les interdits de style, et la
liste des commandes actives.

Champs normalisés, lus par `/parametres` (registre `jdr-basic/references/parametres.json`) :

| Champ | Valeurs | Défaut | Rôle |
|---|---|---|---|
| `focale` | `auto`, 1 à 5 | `auto` | Granularité de la narration (`jdr-basic/references/narration.md`) |
| `prose` | `sobre`, `standard`, `immersive` | `standard` | Densité des descriptions du monde |
| `jets` | `joueur`, `mj` | `joueur` | Qui lance les dés de compétence |
| `proposition_save` | `oui`, `non` | `oui` | Le MJ propose ou non un `/save` aux jalons |
| `fermete` | 1 à 3 | 2 | Jusqu'où les PNJ résistent (`/jdr-caractere`) |
| `sante` | objet `{"M1": "simple", "M3": "detaille"}` (modules M1 à M11, mode `simple` ou `detaille`) | `{}` (aucun module) | Modules optionnels de santé (`jdr-ficheperso/references/sante.md`, commande `/sante`) |

Un champ absent prend sa valeur par défaut.

Une entrée de style doit être **actionnable**. Écrire
`"Ne pas utiliser de tirets cadratins en incise"` plutôt que `"bien écrire"`.

---

## `personnage_joueur`

Fiche complète. Structure au singulier par défaut ; pour une table à plusieurs
joueurs, transformer en tableau `personnages_joueurs[]` avec la même structure.

Blocs attendus : identité et concept, `caracteristiques`, ressources vitales
(`blessures`, points de destin avec `historique_depenses`), compteurs de corruption
ou équivalent, `competences`, `talents`, `equipement`, description physique et
maniérismes, et deux blocs souvent oubliés :

- `equipement_dissimule` : ce que le personnage possède mais que les autres ignorent,
  avec le lieu de dissimulation et le statut d'utilisation. Se perd très vite du
  contexte alors qu'il déclenche des scènes entières.
- `ameliorations_en_suspens` : offres reçues et non tranchées, avec coût, effet et
  conditions de validité.

`historique_depenses` sur les points de destin sert à justifier le solde. Sans lui,
le compteur devient contestable.

Bloc facultatif `etat` : état de santé détaillé du personnage, rempli seulement pour les
modules actifs de `regles_maison.sante` (capacités, blessures, douleur, perte de sang,
maladies, substances, toxicité, prothèses, humeur, besoins, passions, suppression). Format
dans `jdr-ficheperso/references/sante.md`. Absent = aucun suivi. Champ ajouté sans changer le
schéma `gm-memoire/1.1` : un champ absent prend sa valeur par défaut.

---

## `vaisseaux`

Tableau. Nom générique volontaire : dans un univers sans vaisseau, y ranger les
possessions majeures équivalentes (donjon, forteresse, caravane, navire, véhicule).

Blocs attendus par entrée : `id`, `nom`, `classe`, `statut`, `profil`,
`statistiques` (avec systématiquement `{max, actuelle}` pour tout ce qui se dégrade),
`armement`, composants, `etat_systemes`, `troupes_embarquees`, `vehicules`,
`amenagements_recents`, quartiers notables.

`etat_systemes` mérite un `historique` par système : savoir qu'un générateur est
passé de 94 % à 99 % et pourquoi vaut mieux que le seul chiffre actuel.

`amenagements_recents` doit consigner les **règles d'accès** avec leurs exclusions
explicites. Qui a la clé de quoi est une information qui se perd et qui produit des
incohérences visibles.

---

## `ressources`

| Champ | Rôle |
|---|---|
| `tresorerie_*` | Montant courant, unité dans le nom du champ |
| `historique_tresorerie[]` | `{jour, montant, note}`. Justifie le solde |
| `dettes[]` | Montant, créanciers, statut, marge de négociation connue |
| `revenus_attendus[]` | Montant, condition, statut. **Ne jamais compter comme acquis** |
| `cargo` | État des soutes et stocks |
| `budgets_attendus[]` | Travaux commandés à un PNJ et non livrés |
| `depenses_recurrentes[]` | Bénéficiaire, montant, périodicité, couverture |

`historique_tresorerie` est ce qui rend le solde incontestable. Sans lui, un écart
de calcul devient une discussion. Ajouter une ligne à chaque mouvement notable.

`budgets_attendus` est un piège classique : un PNJ à qui on a commandé un travail
doit le livrer, sinon le joueur constate que le monde ne tient pas ses promesses.

---

## `narrateur`

État de la couche systémique définie dans `jdr-basic/references/narrateur/`.

| Champ | Rôle |
|---|---|
| `_note` | Rappel que la section n'est pas révélée spontanément |
| `archetype` | Chroniqueur · Aléa · Impitoyable · Barde · Juge |
| `justification_choix` | Pourquoi cet archétype pour cette campagne |
| `difficulte_evenements` | 1 à 5 |
| `difficulte_libelle` | Le libellé et la répartition, pour éviter de rouvrir la table |
| `horizon` | `{X, pas, etat, fenetre_active{debut,fin}, dernier_tirage, prochain_tirage}` |
| `evenements_programmes[]` | `{id, jour, categorie, gravite, domaine, libelle, detail, statut, resolution, origine}` |
| `evenements_non_resolus_a_reporter[]` | Ce qui doit muter à la prochaine fenêtre |
| `dynamique` | Mémoire du Narrateur entre deux tirages (voir ci-dessous) |
| `mots` | Réglages des listes de mots propres à la campagne (voir ci-dessous) |

`X` est pair obligatoire, `pas` vaut `X/2`. `etat` vaut `actif`, `suspendu` ou
`rétrospectif`.

Un événement résolu **reste** dans `evenements_programmes` avec son `statut` et sa
`resolution` : c'est la trace de ce qui s'est réellement passé. Ne pas le supprimer.

`evenements_non_resolus_a_reporter` implémente la règle de mutation de `/jdr-basic` :
un événement ignoré prend de l'ampleur, un événement partiellement traité s'atténue
sans disparaître.

Champs d'un événement programmé :

| Champ | Rôle |
|---|---|
| `libelle` | 5 à 8 mots, laconique. C'est ce qu'affiche `/horizon` |
| `detail` | 3 à 6 lignes pour le MJ : ce qui se passe, comment ça arrive au joueur, ce qui se passe s'il l'ignore |
| `domaine`, `gravite`, `categorie` | Copiés du tirage. La gravité est l'ampleur (1 à 5), jamais à revoir après coup |
| `origine` | `"tirage-<numero>"`, ou `"manuel"` pour un événement posé hors tirage |
| `statut` | `à venir`, `en cours`, `résolu`, `ignoré` |

### `narrateur.dynamique`

Écrite **telle quelle** depuis le bloc `etat_suivant` du dernier tirage
(`jdr-basic/scripts/preparer_tirage.py`). Ne jamais recalculer ces valeurs de tête.

| Champ | Défaut | Rôle |
|---|---|---|
| `numero_tirage` | 0 | Compteur de tirages |
| `cycle_position` | 0 | Position dans le cycle du Chroniqueur |
| `adaptation` | 0 | 0 à 4, répit après une crise |
| `tirages_depuis_majeur` | 99 | Délai entre deux événements de gravité ≥ 4 |
| `derniere_gravite_max` | 0 | Oscillation du Barde |
| `karma` | 0 | Dernier karma passé au Juge |
| `historique_domaines` | `[]` | Domaines tirés, par tirage |
| `historique_ancrages` | `[]` | Ids d'ancrage, par tirage |
| `historique_mots` | `[]` | 40 derniers mots |
| `historique_seeds` | `[]` | 12 derniers seeds |
| `mode_tirage` | `"cache"` | `"cache"` ou `"visible"` (`/tirage(voir)`) |

Détail des mécanismes → `jdr-basic/references/narrateur/dynamique.md`.

### `narrateur.mots`

Réglages de la pile de listes de mots pour cette campagne, appliqués par-dessus celle du
pack. Tous les champs sont facultatifs ; une section absente ou vide = la pile du pack.

| Champ | Rôle |
|---|---|
| `ajouter[]` | `{ref, poids}` : liste ajoutée, ou poids modifié si elle est déjà dans le pack |
| `retirer[]` | Refs retirées de la pile, y compris des listes liées aux domaines |
| `plafonds` | `{univers, genre, theme}` : remplace les plafonds du pack, clé par clé |
| `seeds_probabilite` | 0 à 1, remplace celle du pack |
| `listes_projet` | `false` pour ignorer les `mots-*.txt` du projet |

Modifié par `/parametres(listes+=…)`, `/parametres(listes-=…)` et consorts.

---

## `monde_passif`

Les cinq axes de la difficulté passive, plus le niveau et son libellé :
`dispositions_pnj`, `economie`, `consequences`, `menaces_de_fond`, `autorites`.

Écrire les valeurs **en clair** plutôt que de renvoyer à la table de `/jdr-basic`.
Un niveau `3` sans son détail se réinterprète différemment à chaque session.

---

## `pnj`

Tableau. Un objet par personnage significatif.

Champs de base : `id`, `nom`, `titre`, `role`, `allegeance`, `personnalite`,
`apparence`, `statut_actuel`, `liens`, `confiance`, `premiere_rencontre`.

Champs optionnels utiles : `ancrable` (`false` pour qu'un PNJ ne soit jamais tiré comme
ancrage d'événement du Narrateur, par exemple un PNJ hors jeu mais vivant), `role_reel`
quand il diffère du rôle affiché,
`historique_connu_du_joueur`, `citations_marquantes`, `conditions_du_contrat`,
`revelations_fournies`, `surveillance`, `dilemme_ouvert`, `note_joueur`, et `voix`
(objet : `caractere`, `statut {niveau, fonction}`, `defend`, `registre`, `tics`, `fermete`,
écrit par `/jdr-caractere`, visible du joueur).

**Tout le contenu de cette section est affichable au joueur.** Ce qui ne doit pas
l'être va dans `secrets_mj`, pas ici. Cette séparation est ce qui permet à `/pnj()`
de lire la section entière sans risque de fuite.

`statut_actuel` doit être réécrit à chaque évolution notable, pas complété par
accumulation. C'est un état, pas un journal.

`confiance` est un champ libre mais gagne à rester cohérent au sein d'une campagne
(ici : `verte`, `jaune`, `orange`, `hostile`, avec des nuances comme
`"verte, dégradée"`).

Les PNJ morts ou sortis restent dans le tableau avec un `statut_actuel` qui le dit.
Les supprimer fait perdre l'historique et casse les `liens` des autres fiches.

---

## `conseils`

Instances de décision récurrentes et leur composition **exacte**.

Par instance : `membres[]`, `historique_composition`, `lieu`, `fonction`,
et surtout `exclusions` : qui n'en fait explicitement pas partie et pourquoi.

Les exclusions comptent autant que les inclusions. Faire intervenir en réunion
quelqu'un qui n'y siège pas, ou oublier quelqu'un qui y siège, est une erreur
immédiatement visible pour le joueur.

Généraliser à toute instance récurrente : conseil, équipage, cellule, guilde, cour.

---

## `information_compartimentee`

**Section la plus importante du fichier pour la cohérence.**

Structure en cercles concentriques, du plus restreint au plus large :

```
connu_de_<personnage_joueur>_seul[]
connu_du_<cercle_restreint>_uniquement[]
connu_du_<cercle_large>[]
connu_de_<tous>[]
ne_doit_JAMAIS_etre_su_par{}
```

Les noms de cercles s'adaptent à la campagne. `ne_doit_JAMAIS_etre_su_par` est un
objet dont les clés sont des `id` de PNJ ou de factions, et les valeurs la raison.

**Procédure d'usage, à appliquer avant chaque réplique de PNJ :** identifier le cercle
le plus large auquel ce personnage appartient, et ne lui laisser mobiliser que les
informations de ce cercle et des cercles plus larges.

Y consigner aussi les **versions officielles mensongères** diffusées par le joueur,
avec la mention explicite qu'elles sont fausses. Le MJ doit pouvoir faire répéter le
mensonge par l'équipage sans le prendre lui-même pour la vérité.

---

## `factions`

Par faction : `id`, `nom`, `disposition`, `etat`, et selon les cas `ancrable`, `levier`
(ce que le joueur peut activer), `penetration_a_bord` ou équivalent (leurs agents
chez nous), `note`, `indice_non_explique`.

`disposition` est la relation courante envers le joueur. `etat` est la prose qui
explique pourquoi.

Une faction dont l'identité n'est pas établie s'inscrit quand même, avec un `id`
descriptif et une `disposition` du type `"hostile, non identifiée"`. C'est ce qui
permet de suivre une menace avant de savoir la nommer.

---

## `lieux`

Par lieu : `id`, `nom`, `type`, `statut` (`visité`, `traversé`, `quitté`,
`destination`, `non visité`), `description`, et selon les cas `ancrable`, `sous_lieux[]`,
`relation`, `zone_dangereuse`.

Inclure les lieux **non visités mais centraux dans l'intrigue**. Un lieu où se
trouve un otage ou un créancier est un lieu du monde même si personne n'y a mis
les pieds.

---

## `chronologie_verrouillee`

Le canon immuable. Tableau de `{quand, fait}`, dans l'ordre chronologique.

Ce qui figure ici **ne peut plus être contredit**, y compris par le MJ, y compris
si le contexte de conversation dit autre chose. Ne verrouiller que ce qui a été
réellement établi en jeu et accepté par le joueur.

`quand` peut être relatif (`"il y a environ 100 ans"`) ou absolu (`"J7"`).

---

## `intrigues`

Par fil narratif : `id`, `titre`, `priorite`, `statut`, `resume`, et selon les cas
`prochaine_etape`, `enjeu`, `verrous_a_lever[]`, `atouts[]`, `pistes_disponibles[]`,
`parametres_valides_par_le_joueur[]`.

`statut` type : `en cours`, `en planification`, `ouverte`, `gelée volontairement`,
`non définie`, `promesse narrative non tenue`, `résolue`.

`parametres_valides_par_le_joueur` est précieux : il fige les décisions tactiques
prises par le joueur pour qu'un plan ne dérive pas entre deux sessions.

`promesse narrative non tenue` sert à suivre ce qu'un PNJ a promis de raconter ou de
faire et qui n'est jamais arrivé. Ces dettes narratives se perdent systématiquement
du contexte et frustrent le joueur.

Une intrigue résolue passe en `statut: résolue` avec sa résolution en `resume`.
Ne pas la supprimer.

---

## `secrets_mj`

**Jamais affiché au joueur, sous aucune forme.**

| Champ | Rôle |
|---|---|
| `_avertissement` | Consigne de non-divulgation, en tête de section |
| `verites_etablies_non_revelees[]` | Ce qui est vrai mais que le joueur ignore |
| `erreurs_de_mj_corrigees_par_le_joueur[]` | Historique des corrections, à relire au chargement |
| `levier_narratif_disponible[]` | Munitions narratives préparées et non tirées |
| `journal_tirages[]` | Tirages bruts du Narrateur, 20 derniers : `{tirage, jour, graine, brut, relances}` |
| `voix_cachee{}` | Par `id` de PNJ : `veut`, `craint`, `croit`, `limite`, `agenda`, `caractere_reel` (écrit par `/jdr-caractere`) |

`journal_tirages` garde la trace exacte de ce que l'oracle a tiré (cadre, ancrage, mots,
seed) et des éventuelles relances avec leur raison. Il sert à vérifier qu'un événement
respecte son cadre, et à rejouer un tirage grâce à sa `graine`. Ne garder que les vingt
derniers ; `brut` peut être réduit aux événements (sans les avertissements).

Cette section admet explicitement l'**indécision** du MJ. Écrire
`"la nature de X n'est pas encore fixée, contraintes déjà posées : ..."` est plus
utile qu'une invention prématurée : cela laisse la liberté tout en garantissant la
cohérence avec ce qui a déjà été dit en jeu.

`erreurs_de_mj_corrigees_par_le_joueur` est le mécanisme d'apprentissage du fichier.
Le relire au chargement évite de refaire la même faute une session plus tard.

Isolée à la racine plutôt que dispersée dans les fiches PNJ pour une raison précise :
le joueur peut supprimer le bloc entier et relire sa propre sauvegarde sans se
gâcher la partie. Le fichier reste valide sans elle.

---

## `journal_sessions`

Par session : `session`, `periode_in_fiction`, `resume`, `tournants[]`.

`resume` en prose dense, une dizaine de lignes maximum. `tournants` retient les
moments qui ont réellement infléchi la campagne : un jet critique, une décision
morale, un renoncement.

C'est la section la moins nécessaire à la mécanique et la plus utile à Florian.

---

## Adapter le schéma à un autre univers

Le schéma est pensé pour être générique. Adaptations attendues :

| Section | Adaptation hors science-fiction |
|---|---|
| `vaisseaux` | Possessions majeures : donjon, manoir, caravane, navire, monture notable |
| `ressources` | Unité monétaire locale, stocks, ravitaillement |
| `conseils` | Toute instance récurrente : cour, guilde, cellule, conseil de village |
| `information_compartimentee` | Renommer les cercles selon la structure sociale de la campagne |
| `narrateur` | Inchangé, la couche est universelle |
| `meta.pack_univers` | Choisir ou créer le pack `/jdr-univers` correspondant |

Ne pas supprimer une section parce qu'elle semble vide au départ. Une section vide
signale au MJ qu'il y a quelque chose à remplir ; une section absente se fait oublier.
