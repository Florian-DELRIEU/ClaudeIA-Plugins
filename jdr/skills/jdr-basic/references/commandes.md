# Commandes spéciales — Définitions

Les commandes sont des outils **hors-fiction** (meta).
Elles interrompent temporairement la narration pour fournir une information structurée,
puis le jeu reprend normalement.

La réponse à une commande s'affiche toujours **entre crochets** pour signaler
qu'on est hors-monde, puis Claude attend la prochaine action du joueur.

---

## `/pnj(nom)`

**Effet** : Affiche la fiche d'un personnage non-joueur, du point de vue
de ce que le personnage joueur connaît à ce stade de la campagne.

### Règles de contenu

- N'afficher **que ce que le joueur a appris** en jeu (observations, dialogues,
  réputation établie, révélations passées)
- Les secrets du MJ **ne figurent pas** dans la fiche, même si Claude les connaît
- Si une information est **rumeur ou incertaine**, la marquer explicitement `(supposé)`
- Le statut actuel reflète l'**état le plus récent** connu du joueur

### Format de sortie

```
[/pnj — hors-fiction]

── NOM COMPLET (surnom éventuel) ────────────────────
  Titre         : [titre officiel ou fonction désignée]
  Rôle          : [ce qu'il fait concrètement dans le monde / l'équipe]
  Allégeance    : [envers qui, loyauté apparente]
  Personnalité  : [2–3 traits clés · ton de voix en jeu]
  Statut actuel : [où il en est dans la campagne, état de la relation avec le joueur]
  Liens         : [connexions notables avec d'autres PNJ connus]
─────────────────────────────────────────────────────
```

### Si le PNJ n'est pas connu

```
[/pnj — hors-fiction]
Personnage inconnu : "nom"
Ce personnage n'a pas été défini ou rencontré dans la campagne.
```

### Exemples d'appel

- `/pnj(Mira)` → fiche de Mira
- `/pnj(l'Explorator)` → accepté si un seul Explorator existe dans la campagne
- `/pnj(Inconnu)` → message d'erreur standard

---

## `/narrateur(Nom, Difficulté)` · `/narrateur(Nom, Difficulté, x=X)`

**Effet** : Déclare ou change le narrateur actif, son niveau de difficulté (1–5),
et optionnellement la fenêtre temporelle X (X pair obligatoire).
Prend effet immédiatement, même en pleine partie.

### Paramètres

| Paramètre | Valeurs | Défaut |
|-----------|---------|--------|
| `Nom` | Chroniqueur · Aléa · Impitoyable · Barde · Juge | — |
| `Difficulté` | 1 à 5 | — |
| `x` | Entier pair ≥ 4 | 8 |

### Comportement

- Si un narrateur était déjà actif, les événements en cours dans la fenêtre active
  sont conservés. Les prochains tirages appliquent immédiatement le nouvel archétype.
- X pair obligatoire. Si X impair est fourni, rejeter et signaler l'erreur hors-fiction.
- La difficulté passive du monde change immédiatement. La difficulté des événements
  s'applique au prochain tirage.
- La dynamique (`narrateur.dynamique`) est conservée. Passer au Chroniqueur remet
  `cycle_position` à 0. Passer au Juge conserve le dernier karma.

`/narrateur` sans argument affiche le narrateur actif avec le même format, sans rien
modifier.

### Format de sortie

```
[/narrateur — hors-fiction]
Narrateur    : Chroniqueur
Difficulté   : 3 — Hostile
Fenêtre      : X=8 jours · Pas=4 jours
Statut       : actif · prochain tirage dans [N] jours de jeu
```

### Exemples d'appel

- `/narrateur(Chroniqueur, 3)` → Chroniqueur, difficulté 3, X=8 par défaut
- `/narrateur(Aléa, 5, x=6)` → L'Aléa, difficulté 5, fenêtre de 6 jours
- `/narrateur(Impitoyable, 4, x=4)` → phase intense, pression maximale

---

## `/horizon(...)` · `/horizon`

**Effet** : Contrôle la fenêtre temporelle de l'Horizon Glissant sans changer le narrateur.

### Variantes

| Appel | Effet |
|-------|-------|
| `/horizon(x=X)` | Change X (pair obligatoire). Prend effet au prochain tirage |
| `/horizon(pause)` | Suspend les tirages. Le monde ne génère plus rien |
| `/horizon(reprise)` | Reprend avec le dernier X actif |
| `/horizon(retrospectif)` | Tirage unique de rattrapage couvrant la période suspendue |
| `/horizon` | Affiche l'état actuel de la fenêtre |

### Format de sortie — `/horizon`

```
[/horizon — hors-fiction]
État         : actif / suspendu
Fenêtre      : X=8 jours · Pas=4 jours
Fenêtre active : J[N] → J[N+7]
Prochain tirage : J[N+4]

Événements programmés :
  · J[N+2] — [catégorie] — [description laconique] — statut : à venir
  · J[N+5] — [catégorie] — [description laconique] — statut : en cours
  · J[N+7] — [catégorie] — [description laconique] — statut : à venir
```

### Notes

- Les descriptions sont **laconiques** (5–8 mots). Pas de révélation des détails.
- Les événements résolus n'apparaissent pas dans `/horizon`, sauf si le joueur
  les a déjà rencontrés en jeu.
- `/horizon(retrospectif)` génère un tirage unique couvrant toute la période suspendue,
  avec un nombre d'événements proportionnel à la durée (1 événement par X/2 jours environ).
  Il passe par le script : `preparer_tirage.py --retrospectif <jours suspendus>`.

---

## `/passif`

**Effet** : Affiche les paramètres actuels de la difficulté passive du monde.

### Format de sortie

```
[/passif — hors-fiction]
Niveau passif  : [N] — [Nom du niveau]
PNJ            : [disposition par défaut]
Économie       : [état du marché]
Conséquences   : [poids des erreurs]
Menaces fond   : [niveau de pression ambiante]
Autorités      : [posture envers le joueur]
```

### Notes

- Afficher le niveau passif **tel qu'il est réellement**, y compris si le joueur
  ne l'avait pas demandé explicitement en début de campagne.
- Ne pas arrondir ni adoucir : si le monde est à niveau 5, le dire clairement.
- Cette commande ne révèle pas le narrateur actif ni les événements programmés.

---

## `/tirage(...)`

**Effet** : Contrôle les tirages du Narrateur. Procédure complète →
`narrateur/procedure.md`.

| Appel | Effet |
|-------|-------|
| `/tirage(voir)` | Mode transparent : chaque tirage affiche le brut et l'interprétation |
| `/tirage(cacher)` | Retour au mode caché (défaut) |
| `/tirage(maintenant)` | Tirage immédiat hors cycle (`--hors-cycle`), l'Horizon ne bouge pas |
| `/tirage(mots)` | Trois mots d'inspiration, toujours visibles (`/jdr-oracle`) |

### Mode transparent

Sert à tester et calibrer le système. À chaque tirage, afficher entre crochets :

```
[/tirage — hors-fiction · mode visible]
<sortie --voir du script>

Événement 1 — lectures envisagées :
  1. [lecture évidente] — écartée : [raison]
  2. [lecture] — retenue : [raison]
  3. [lecture] — écartée : [raison]
→ libellé : [5–8 mots] · J[n]
```

Puis reprendre la fiction. Le mode est mémorisé dans `narrateur.dynamique.mode_tirage`.

En mode caché, `/tirage(maintenant)` ne montre rien : il répond seulement

```
[/tirage — hors-fiction]
Tirage effectué. Le monde bouge.
```

### `/tirage(mots)`

```
[/tirage(mots) — hors-fiction]
cloche · noyer · héritage
```

Variante `/tirage(mots, 3)` : trois triplets.

---

## `/focale(n)` · `/focale(auto)` · `/focale`

**Effet** : Règle jusqu'où le MJ fait agir le personnage et où il s'arrête. Règles
complètes → `narration.md`, section Focale.

| Appel | Effet |
|-------|-------|
| `/focale(1)` à `/focale(5)` | Focale fixe : Pas à pas · Serré · Standard · Ellipse · Montage |
| `/focale(auto)` | Retour à la focale automatique selon la situation (défaut) |
| `/focale` | Affiche la focale active |

### Format de sortie

```
[/focale — hors-fiction]
Focale : 2 — Serré (fixe)
Le MJ mène ton action déclarée jusqu'au bout et s'arrête dès qu'un élément peut appeler
une réaction.
```

En mode auto : `Focale : auto — actuellement 3 (Standard, exploration)`.

Écrit dans `regles_maison.focale` au prochain `/save`.

---

## `/recul`

**Effet** : Le MJ a pris la main sur le personnage, ou a résolu un événement avant que le
joueur puisse réagir. `/recul` annule le dernier message **à partir du point où il a
débordé**, sans discussion.

### Procédure

1. Repérer dans le dernier message le premier passage qui viole un invariant de la focale :
   geste, parole ou réaction non déclarés du personnage, ou événement résolu dans le message
   qui l'a déclenché.
2. Tout ce qui précède ce passage reste acquis. Tout ce qui suit est **annulé** : ni les
   faits, ni les jets, ni les conséquences n'ont eu lieu.
3. Réécrire la fin de la scène en s'arrêtant au point d'appel, puis rendre la main.

### Format de sortie

```
[/recul — hors-fiction]
Repris à : « … la porte de la grange grince. »
```

Puis la scène réécrite, courte, qui s'arrête sur l'événement.

Si le joueur précise où reprendre (`/recul(avant le coup de feu)`), reprendre à cet endroit.
Si le même débordement se répète, proposer une fois de resserrer la focale.

---

## `/parametres` · `/parametres(groupe)` · `/parametres(nom=valeur)`

**Effet** : Affiche tous les paramètres de partie avec leur valeur actuelle, leur origine,
les valeurs acceptées et leur effet, ainsi que les listes de mots du JDR ; ou change un
paramètre. Règles complètes → `parametres.md`.

| Appel | Effet |
|-------|-------|
| `/parametres` | Tout afficher |
| `/parametres(mj)` · `(narrateur)` · `(univers)` | Un seul groupe |
| `/parametres(nom=valeur)` | Changer un paramètre |
| `/parametres(listes+=ref:poids)` · `(listes-=ref)` | Ajouter, repondérer ou retirer une liste de mots |

---

## `/sante` · `/sante(+M3)` · `/sante(-M3)` · `/sante(état)`

**Effet** : Gère les modules optionnels de santé et d'état du personnage (M1 à M11), tous
désactivés par défaut : les activer, les retirer, changer leur mode (simple ou détaillé), ou
afficher l'état de santé du personnage. Écrit dans `regles_maison.sante` au prochain `/save`.
Règles et modules complets → `jdr-ficheperso`, `references/sante.md` (à lire seulement si un
module est actif ou si `/sante` est tapé).

| Appel | Effet |
|-------|-------|
| `/sante` | Liste les modules, leur mode et ceux en pause |
| `/sante(+M3)` · `/sante(+M1,M2,M3)` | Active des modules (mode simple) |
| `/sante(M3=detaille)` | Change le mode d'un module |
| `/sante(-M3)` · `/sante(-M3, effacer)` | Retire un module (en gardant ou en effaçant son état) |
| `/sante(base)` · `/sante(tout=off)` | Noyau léger M1, M2, M3, M5 · tout retirer |
| `/sante(état)` | Affiche l'état de santé du personnage |

