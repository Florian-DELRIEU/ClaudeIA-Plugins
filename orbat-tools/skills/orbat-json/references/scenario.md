# Écrire un scénario temporel (Tâche 10)

Procédure pour transformer une bataille documentée (récit, ordre de bataille,
cartes) en scénario orbat-mapper.app jouable et rejouable : positions de départ,
puis chronologie (déplacements, pertes, captures, renforts, événements).
Établie sur le scénario **Günzburg, 9 octobre 1805** (novembre 2026), dont les
défauts rencontrés ont donné les contrôles de `validate.py`.

Le **format** des champs (`state`, `via`, `diff`, `update`, `events`) est dans
`format.md` § « Scénarios : la dimension temporelle ». Ici : comment les écrire.

---

## 1. Avant d'écrire : la source et les arbitrages

1. **Relever ce que la source date vraiment.** Un récit donne souvent une seule
   heure exacte (« vers 09:00 ») et des repères relatifs (« fin de matinée »,
   « en fin d'après-midi »). Lister chaque fait daté ou datable, avec sa phrase
   source. Les heures estimées sont autorisées, mais **annoncées** comme telles
   (titre « vers 15:30 », description du scénario).
2. **Lire toutes les cartes de la source**, pas seulement la première : une carte
   par phase donne les positions intermédiaires (méthode de lecture en pleine
   résolution : `georef.md` § 1).
3. **Repérer les contradictions** entre texte, tableau d'ordre de bataille et
   légendes de carte (heure, nombre de pièces, échelon), et les **poser à Florian
   avant de construire** : à Günzburg, le texte situait l'assaut décisif « en fin
   d'après-midi », la légende de la carte « au milieu de l'après-midi ».
4. **Pertes** : la source donne d'ordinaire des totaux et quelques faits nommés
   (« 1 000 prisonniers », « 200 Jäger pris »). Règle validée par Florian : les
   faits nommés tels quels, le reste réparti selon les engagements, chaque
   hypothèse écrite dans le titre de l'étape. Les totaux finaux doivent retomber
   **exactement** sur ceux de la source.
5. **Renfort ou unité mentionnée sans détail** (« plus de cavalerie ») : chercher
   dans les références citées par la source avant d'inventer ; à défaut, unité
   sans effectif (marquée `Ø`) et identification signalée comme à confirmer.

## 2. Positions de départ : qui placer sur la carte

- **Placer ce qui est physiquement présent** : les unités feuilles (bataillons,
  escadrons, batteries, détachements) et les **généraux** (division, brigade,
  état-major), dont l'icône marque le poste de commandement.
- **Ne pas placer les regroupements d'organigramme** (régiments, groupements
  d'artillerie) : sans position, ils restent dans l'arbre sans encombrer la carte
  ni chevaucher leurs propres bataillons.
- Positions relevées sur la carte source et converties par `scripts/georef.py`
  (`georef.md`). Effectifs : ceux de la source, répartis à parts égales entre
  sous-unités quand seul le total est connu (le dire en `description`).
- Unité qui n'arrive qu'en cours de journée : **aucune** entrée avant son
  arrivée ; sa première entrée `state` la fait apparaître.

## 3. Écrire la timeline — `scripts/scenario_lib.py`

```python
import scenario_lib as sl
sl.add_state(bn, "1805-10-09T09:15:00+01:00", (48.4626, 10.2687),
             title="Franchit la travée nord", via=[(48.4640, 10.2674)])
sl.add_state(bn, "1805-10-09T12:00:00+01:00",
             title="Pertes sous la mitraille", diff={"personnel": [("INF-VOL", -50)]})
sl.add_state(jager, "1805-10-09T09:20:00+01:00", title="Se rend",
             diff={"personnel": [("INF-VOL", -200)]})
sl.remove_from_map(jager, "1805-10-09T09:25:00+01:00", "Prisonnier")
sl.set_events(orbat, [("1805-10-09T09:00:00+01:00", "Premier assaut"), …])
sl.sort_states(orbat)          # toujours en dernier
```

Conventions :

| Règle | Pourquoi |
|---|---|
| Positions passées en `(lat, lon)`, écrites `[lng, lat]` par la bibliothèque | l'inversion à la main est la source d'erreur la plus fréquente |
| **Une entrée par instant** et par unité : `add_state` fusionne (titres joints, diff cumulés) | deux entrées au même `t` se rejouent dans un ordre indéfini |
| `via` = points de passage réels (ponts, carrefours, routes) | sans `via`, l'unité « traverse » la rivière en ligne droite |
| Perte = `diff` négatif sur un code du catalogue ; capture = la perte, **puis** `remove_from_map` | sans perte, `location: null` se lit « regroupement » (`format.md`) |
| Titre court, au présent, une action ; « vers HH:MM » si l'heure est estimée | c'est ce que lit le joueur en faisant défiler le temps |
| Événements globaux (`set_events`) pour les jalons : un par phase du récit | fil narratif du scénario |
| `sort_states` en fin d'écriture | on écrit par thème (pertes, retraite…), pas dans l'ordre |
| Ne jamais dépasser la fin du jour ou de la source | la chronologie s'arrête où le récit s'arrête |

## 4. Contrôles avant livraison

1. `python3 scripts/validate.py <scénario.json>` → 0 erreur, 0 avertissement.
   Contrôles de timeline : ordre chronologique, doublons d'instant, codes hors
   catalogue, ressource négative.
2. **Totaux** : `aggregate.py --kind all` (départ) et `--final` (fin) confrontés à
   la source ; les pertes cumulées doivent égaler les pertes de la source.
3. **Contrôle visuel** : `python3 scripts/snapshot_map.py <scénario.json> --trajets`
   produit une page Leaflet avec un bouton par jalon. La regarder **instant par
   instant**, zoomée sur les rivières et les ponts : c'est ce contrôle qui a trouvé,
   à Günzburg, sept unités du mauvais côté du Danube que rien d'autre ne signalait.
4. **Relecture ligne à ligne** de la chronologie contre le récit
   (`scripts/timeline.py <scénario.json>`), étape par étape.
5. Rapport de livraison en trois blocs (naming.md § 8.4), avec dans « 🔴 Non
   résolu » les heures estimées, la répartition des pertes et les identifications
   à confirmer.

## 5. Description du scénario

La `description` racine porte : contexte en deux phrases, conditions de victoire
si la source en donne, terrain et points de passage, règles spéciales suggérées
par la source, rapport des forces, **choix faits là où la source se tait ou se
contredit**, méthode et précision du placement, source avec son URL.
