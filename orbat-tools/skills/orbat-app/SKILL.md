---
name: orbat-app
metadata:
  version: "2.0"
description: "UTILISATION du site orbat-mapper.app : interface (menus, onglets ORBAT/Events/Layers/Select/Graphics/Settings/Tools, barres d'outils, panneaux, raccourcis), temps (Rec, trajets, waypoints, statuts, hiérarchie, TO&E datés, événements, timeline, Unit changes), mesures de coordination, import/export (XLSX…) et partage (snapshots, presets multi-équipes), hors-ligne, Labs, Grid/Chart, Text to ORBAT, démo Northern Storm 1985. Pour /orbat-app, comment faire X, où est tel bouton, animer ou faire évoluer un scénario, préparer un fichier par camp, zoom de visibilité dans le site, « quoi de neuf » (vérifier le CHANGELOG du site). Écrire, lire ou modifier un fichier JSON, choisir un SIDC → orbat-json."
---

# Orbat-app — utiliser orbat-mapper.app

## 1. Lire la bonne référence avant de répondre

Lire le fichier pertinent **avant** de répondre (plusieurs d'un coup si la question en touche plusieurs).

| La question porte sur… | Fichier |
|---|---|
| Où se trouve un bouton, un menu, un onglet ; un raccourci clavier ; le panneau de détails ; les Labs ; Grid / Chart | `references/interface.md` |
| Faire bouger, apparaître, disparaître une unité ; enregistrement (Rec) ; waypoints, via points, maintien ; statuts, symboles, hiérarchie, pertes ou TO&E dans le temps ; événements ; timeline, lecture, Unit changes ; range rings | `references/temps-et-scenario.md` |
| Flèches, limites, lignes de phase, zones, tâches ; onglet Graphics ; style, libellés, lissage ; graphisme qui évolue dans le temps ; identifiant `graphicKind` | `references/mesures-de-coordination.md` |
| Importer, exporter, partager ; fichier par équipe, snapshot, preset, réimport d'un camp ; KML, XLSX, MilX, DATE World ; chiffrement | `references/import-export.md` |
| Ce qu'est le site, terminologie, symbologie, stockage et sauvegarde, hors-ligne (PMTiles, fichier autonome, relief), fonds et calques de carte | `references/apercu-site.md` |
| Montrer un exemple concret ; « que montre la démo » ; modèle de scénario temporel | `references/scenario-demo.md` |
| Outil Text to ORBAT | `references/text-to-orbat.md` |
| Symboles personnalisés : création depuis symbol.army, packs par univers, symbole en aplat ou déformé | skill **`/orbat-symboles`** |
| Nouveautés, date d'apparition d'une fonctionnalité | `references/changelog-recent.md` |
| Où vérifier en ligne (URL exactes) | `references/guide-pages.md` |

## 2. Vérifier les sources vivantes

Le site change plusieurs fois par mois ; les références sont un instantané daté (en tête de `references/changelog-recent.md`). Vérifier en ligne avant de répondre quand la question porte sur une fonctionnalité **récente** ou un **comportement précis** (libellé exact, effet d'un bouton), quand l'instantané a **plus de 30 jours**, ou quand les références ne couvrent pas le point ou le couvrent de façon incertaine.

Ordre (URL exactes dans `references/guide-pages.md`) :
1. **CHANGELOG brut du dépôt du site** orbat-mapper (pas celui de ce plugin) : ce qui a changé et quand.
2. **`user-docs/` du dépôt** (version brute GitHub) : le « comment faire », souvent plus à jour que docs.orbat-mapper.app ; **`GLOSSARY.md`** pour le vocabulaire exact.
3. **Code source** (`src/`) : libellés, raccourcis, options, quand la doc est muette.
4. En dernier recours, ouvrir le site (scénario démo) dans un navigateur pour constater l'interface.

Ne jamais affirmer un comportement d'interface récent sans l'avoir vérifié dans une de ces sources.

## 3. Limite avec orbat-json

Ce skill explique le **site** (boutons, menus, workflows, import/export, mécanismes temporels manipulés dans l'interface). Les noms de champs JSON n'y sont cités **que pour faire le lien** (« c'est ce qui s'écrit `viaStartTime` dans le fichier ») : dès qu'il faut écrire du JSON ou compter dans un fichier, passer à `/orbat-json`. Enchaînement typique : `/orbat-json` génère le scénario (états datés, comme la démo), puis `/orbat-app` explique comment l'ouvrir, l'animer, le vérifier dans *Unit changes* et préparer les fichiers des joueurs.

## 4. Recettes fréquentes (détail dans les références)

- **Animer une campagne** : Rec avec *Unit position* → se placer à une heure (`t`) → déplacer les unités ; affiner avec *Unit track* (waypoints `Ctrl`+clic, via points, *Hold here until…*) ; contrôler avec *Unit changes* (`h`) en vue Lanes.
- **Unité détruite** : *Unit state* > *Remove from map* (supprime ses mouvements suivants), éventuellement statut *Destroyed* et symbole détruit ; embarquement ou transit → *Hide until next move*.
- **Rattachement temporaire** : activer *Unit hierarchy* dans Recording Settings, puis glisser l'unité sous son nouveau chef à l'heure voulue.
- **Front qui bouge** : FLOT ou flèche dans un calque de mesures de coordination, *Record feature geometry* activé, modifier la forme à chaque heure clé ; ou *Paste geometry as state*.
- **Partie à plusieurs camps** : *Export scenario data…* > *ORBAT Mapper* par camp (ses groupes + **Snapshot** des ennemis détectés + ses calques, sauvegardé en **preset**) → retour des joueurs par *Import data…* > *Group* (*Update included units*, *Units with state*, *Append*) avec *Layers in this file*.
- **Masse d'unités** : onglet *Select* (Add / Narrow) puis édition groupée dans le panneau de détails.

## 5. Format de réponse

- Direct et concret : libellé **exact** (en anglais, l'interface n'est pas traduite) du menu, onglet ou bouton, puis la séquence d'actions.
- Signaler ce qui est **expérimental** (Labs, export MilX, Grid et Chart à fonctions limitées) ou réglé **par appareil** plutôt que **par scénario** (fond de carte, grille, Labs, presets d'export).
- Après une vérification en ligne : finir par une note de fraîcheur (« vérifié dans le changelog du 5 nov. 2026 ») et, si plusieurs sources ont été lues, un court paragraphe sur leur **concordance ou divergence** (ex. doc publiée en retard sur `user-docs/` ou sur le changelog).
- Si une référence de ce skill se révèle fausse ou périmée, le dire et proposer une mise à jour du skill via `/correctifs`.
