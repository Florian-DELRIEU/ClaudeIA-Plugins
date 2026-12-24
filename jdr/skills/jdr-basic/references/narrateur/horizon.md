# Horizon Glissant — quand le Narrateur tire

L'Horizon décide **quand** on tire. L'archétype et la difficulté décident **comment**.

## Principe

```
Fenêtre = X jours (X pair obligatoire)
Pas     = X/2 jours

Tirage 1 : J1 ──────────── J(X)
Tirage 2 :         J(X/2+1) ──────────── J(3X/2)
Tirage 3 :                   J(X+1) ──────────── J(2X)

À partir de J(X/2 + 1), chaque jour appartient à exactement deux fenêtres actives.
→ La cadence des tirages est régulière.
```

La régularité porte sur la **cadence**. L'intensité, elle, suit la courbe de l'archétype :
le Chroniqueur monte puis laisse respirer, le Barde oscille, l'Impitoyable reste haut.
Les deux se combinent : un rythme régulier de tirages, une pression qui varie.

Chaque tirage place ses événements à des jours tirés au hasard dans sa fenêtre
(`J` à `J+X−1`).

## Valeurs de X

| X | Pas | Nom | Usage typique |
|---|---|---|---|
| 4 | 2 j | Intense | Combat prolongé, traque, survie au jour le jour, crise aiguë |
| 6 | 3 j | Actif | Mission en cours, zone dangereuse |
| **8** | **4 j** | **Normal** | **Rythme de campagne standard, défaut** |
| 12 | 6 j | Étendu | Base opérationnelle, convalescence, hivernage |
| 16 | 8 j | Long | Voyage interstellaire, arc étiré |

X peut varier librement au fil de la campagne (`/horizon(x=X)`).

## États

| État | Description | Déclencheur typique |
|---|---|---|
| **Actif** | Tirages normaux à chaque pas | Fonctionnement standard |
| **Suspendu** | Aucun tirage | Voyage sans enjeu, avance rapide narrative pure |
| **Reprise** | Repart avec le dernier X | Fin d'une courte suspension |
| **Rétrospectif** | Tirage unique couvrant la période suspendue | Arrivée après une longue suspension |

La suspension est une information narrative en soi : le monde s'est arrêté. Le
rétrospectif produit environ un événement par pas de suspension, placés dans le passé :
le joueur en découvre les suites.

## Quand lancer le tirage

Vérifier à chaque avancée du temps de jeu :

- `temps.jour_courant ≥ narrateur.horizon.prochain_tirage` → tirage normal
- Avance rapide qui franchit plusieurs pas → un tirage par pas franchi, dans l'ordre, en
  reportant l'état suivant de l'un sur l'autre (`--jour` à chaque fois)
- `/tirage(maintenant)` → tirage hors cycle, l'Horizon ne bouge pas

Procédure complète → `procedure.md`.
