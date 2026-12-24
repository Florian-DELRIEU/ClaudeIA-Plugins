# Commandes

Toutes les commandes sont **hors-fiction**. Réponse entre crochets, puis retour au
jeu sans rupture. Convention héritée de `jdr-basic/references/commandes.md`.

---

## Commandes propres à `/jdr-memoire`

### `/save`

Génère la sauvegarde complète.

**Procédure** : reporter les tirages du Narrateur faits depuis le dernier `/save`
(`SKILL.md`, « Reporter les tirages »), écrire le JSON intégral, incrémenter `revision`,
valider que le JSON parse, générer le digest Markdown, envoyer les deux fichiers,
rappeler de redéposer le JSON dans le projet.

**Sortie** :

```
[/save — hors-fiction]
Sauvegarde écrite · rév. [N] · J[jour] · [X] PNJ · [Y] intrigues actives
Pense à remplacer l'ancien JSON dans ton projet, sinon la prochaine session
repartira de la rév. [N-1].
```

Puis envoyer les fichiers à Florian, JSON en premier.

Variante `/save(note)` : ajoute une entrée au `journal_sessions` de la session
courante avec la note fournie.

---

### `/load`

Charge une sauvegarde et affiche l'accusé de reprise.

`/load` seul : cherche automatiquement. `/load(slug)` : charge la campagne nommée.

Procédure détaillée → `cycle-sauvegarde.md`, section Chargement.

**Sortie** : l'accusé de reprise (format ci-dessous), suivi de l'attente du feu
vert. Ne pas narrer avant confirmation.

#### Format de l'accusé de reprise

```
[/load — hors-fiction]

── REPRISE : [titre] ────────────────────────────────
  Sauvegarde   : rév. [N] · [date] · [X] sessions jouées
  Situation    : [jour de jeu] · [position] · [moment]
  Personnage   : [nom] · [PV]/[PV max] · [Destin]/[max]
  Trésorerie   : [montant] · échéance : [compte à rebours]
  Vaisseau     : [nom] · coque [x]/[y] · moral [z]/100
  Narrateur    : [archétype] · D[n] · X=[x] · [état horizon] · pack [pack_univers]
  MJ           : focale [auto|n] · prose [valeur] · jets [joueur|mj]
  Intrigues    : [n] actives, dont [les 2 ou 3 prioritaires]
  Dernière scène : [une ligne]
─────────────────────────────────────────────────────

On reprend là ? Ou tu veux corriger quelque chose d'abord.
```

---

### `/etat`

Affiche l'accusé de reprise depuis l'état courant, sans recharger de fichier.

Sert en cours de partie quand Florian veut un point de situation compact. Même format
que `/load`, sans la ligne de sauvegarde et sans l'attente de confirmation : le jeu
reprend immédiatement après.

---

## Commandes de `/jdr-basic` rebranchées

Ces commandes existent dans `/jdr-basic`. Ce skill **change leur source de données**,
jamais leur format de sortie. Les gabarits d'affichage restent ceux de
`jdr-basic/references/commandes.md`.

### `/pnj(nom)`

**Source** : `pnj[]`.

**Interdit absolu** : ne lit jamais `secrets_mj`. La séparation des deux sections
existe précisément pour rendre cette commande sûre. Tout le contenu de `pnj[]` est
affichable ; rien de `secrets_mj` ne l'est.

Correspondance des champs vers le gabarit de `jdr-basic` :

| Ligne du gabarit | Champ source |
|---|---|
| Titre | `titre` |
| Rôle | `role`, ou `role_reel` si Florian le connaît |
| Allégeance | `allegeance` |
| Personnalité | `personnalite` |
| Statut actuel | `statut_actuel` |
| Liens | `liens` |

Ajouter les champs optionnels pertinents en lignes supplémentaires quand ils existent
et apportent quelque chose : `historique_connu_du_joueur`, `conditions_du_contrat`,
`citations_marquantes`, `dilemme_ouvert`.

Marquer `(supposé)` tout ce qui relève de la rumeur ou de l'hypothèse non confirmée.

**PNJ absent du fichier** : message d'erreur standard de `jdr-basic`. Ne pas
improviser une fiche.

---

### `/narrateur`

**Source** : `narrateur`.

`/narrateur(Nom, Difficulté)` et ses variantes modifient `narrateur.archetype`,
`narrateur.difficulte_evenements`, `narrateur.horizon.X`, et le libellé de
difficulté correspondant.

Le champ `difficulte_libelle` est mis à jour en même temps que le niveau, pour que le
fichier reste lisible sans rouvrir la table de `/jdr-basic`.

Les événements déjà programmés dans la fenêtre active sont conservés. Le nouvel
archétype s'applique au prochain tirage.

Après modification, le fichier est périmé. Le noter, sans l'annoncer immédiatement.

---

### `/horizon`

**Source** : `narrateur.horizon` et `narrateur.evenements_programmes`.

`/horizon` seul affiche l'état. Les descriptions d'événements restent **laconiques**,
cinq à huit mots, sans révéler les détails. Les événements de statut `résolu`
n'apparaissent que si le joueur les a déjà rencontrés en jeu.

`/horizon(pause)` passe `etat` à `suspendu`. `/horizon(reprise)` le repasse à `actif`.
`/horizon(retrospectif)` génère un tirage unique couvrant la période suspendue et
consigne les événements produits dans `evenements_programmes`.

`/horizon(x=X)` modifie `X` et recalcule `pas`. Rejeter un `X` impair.

---

### `/tirage`

**Source** : `narrateur.dynamique` (dont `mode_tirage`), passée au script via
`--campagne`. `/tirage(voir)` et `/tirage(cacher)` modifient `mode_tirage` ; le changement
est écrit au prochain `/save`.

---

### `/univers`

**Source** : `meta.pack_univers`. `/univers(id)` le modifie ; écrit au prochain `/save`.

---

### `/passif`

**Source** : `monde_passif`.

Restitution directe des cinq axes plus le niveau et son libellé. Sans arrondi, sans
adoucissement. Si le monde est à 5, le dire.

Cette commande ne révèle ni l'archétype du Narrateur ni les événements programmés.

---

## Commandes et déclenchement

Toute commande de ce tableau déclenche `/jdr-memoire`, y compris celles qui
appartiennent nominalement à `/jdr-basic`, puisque leurs données vivent désormais
dans le fichier de sauvegarde.

| Commande | Skill propriétaire | Source des données |
|---|---|---|
| `/save`, `/load`, `/etat` | jdr-memoire | fichier |
| `/pnj` | jdr-basic | fichier |
| `/narrateur` | jdr-basic | fichier |
| `/horizon` | jdr-basic | fichier |
| `/passif` | jdr-basic | fichier |
| `/tirage` | jdr-basic | fichier (`narrateur.dynamique`) + script |
| `/univers` | jdr-univers | fichier (`meta.pack_univers`) |
| `/focale` | jdr-basic | fichier (`regles_maison.focale`) |
| `/parametres` | jdr-basic | fichier (tous emplacements du registre) + script |

Si l'une de ces commandes est appelée sans fichier chargé, proposer un `/load` plutôt
que de répondre depuis le contexte de conversation.
