---
name: azgaars-maj
description: "Après une modification d'une carte Azgaar's Fantasy Map Generator (FMG), compare deux sauvegardes .map, repère les notes devenues fausses ou périmées (armée, territoire, économie, société, diplomatie, noms et mentions) et soumet un changelog numéroté, validé ligne par ligne par Florian avant toute écriture. Pour /azgaars-maj, « quelles notes ne sont plus à jour ? », « qu'est-ce qui ne colle plus ? », « mets les notes en cohérence », « vérifie les notes après ce tour », même après une mise à jour de FMG. Plugin à mettre à jour : azgaars-version ; comparaison brute sans notes : azgaars-lire ; lore nouveau : azgaars-note."
---

# Azgaars — mettre les notes à jour après une modification de la carte

Ce skill **repère, propose, puis applique ce qui a été validé**. Il ne décide jamais du canon et
n'écrit rien avant la validation de Florian. Les corrections sont préparées en suivant les règles
des skills spécialisés (`azgaars-note`, `azgaars-editer`, `azgaars-militaire`, `azgaars-economie`,
`azgaars-annotations`), que ce skill est le seul à charger : eux n'en chargent pas d'autres.

Les détails se lisent seulement à l'étape qui en a besoin, dans `references/details-maj.md`
(sections A à D, lignes citées plus bas ; outil Read avec `offset` et `limit`).

## 0. Choisir les deux cartes

Convention de nommage des campagnes (voir `azgaars-note`, section 0) : la carte actuelle est
`<Nom>.map` ; les sauvegardes s'appellent `<Nom>-<année>-<n°mois>.map` et sont rangées dans
`sauvegarde/`.

- **Référence par défaut** : la sauvegarde la plus récente de `sauvegarde/` (année puis mois les plus
  grands dans le nom). Florian peut en désigner une autre. Ne devine jamais la référence.
- Pas de `sauvegarde/`, FMG ouvert avec le connecteur, nombre de blocs ou version différents :
  lis la section A (lignes 5–18) de `references/details-maj.md`.

- **Une seule carte**, sans rien à comparer (« mes notes sont-elles justes ? ») : `fmg_coherence.py CARTE`. Il
  repère les notes d'État dont l'effectif ne correspond plus aux régiments, même si elles étaient déjà fausses dans
  la référence. Lance-le aussi après une comparaison : elle ne voit que ce qui a changé. Les temps 2 et 3 restent les mêmes.

## 1. Outils

Dans `scripts/` (Python 3.10 ou plus récent, bibliothèque standard ; `python` sous Windows ;
chemins entre guillemets).

| But | Commande |
|---|---|
| Constats (lecture seule) | `fmg_coherence.py REFERENCE ACTUELLE` (`--json`, `--seuil 0.05`, `--out constats.json`) |
| Notes déjà fausses, une seule carte (lecture seule) | `fmg_coherence.py CARTE` (mêmes options) |
| Lire les notes actuelles | `fmg_extract.py CARTE notes --out notes.json` ; une famille : `fmg_extract.py CARTE states` (champ `note`) |
| Détail brut d'un écart | `fmg_diff.py REFERENCE ACTUELLE --max 200` |
| Appliquer un lot (fichier) | `fmg_edit.py CARTE --ops lot.json --dry-run`, puis `--out NOUVELLE.map` |
| Contrôler | `fmg_check.py CARTE` ; `fmg_diff.py AVANT APRÈS --blocks-only` |

La table changement → section → skill, et le sens des quatre types de constat (décision,
correction, réécriture, à relire), sont dans `references/correspondances.md`.

## 2. Déroulé (trois temps)

**Temps 1 — Détection, sans rien écrire**

1. Choisis la paire (section 0) et lance `fmg_coherence.py --json`.
2. Lis chaque constat (champs, types, mentions, diplomatie sans événement, limites du script :
   section B, lignes 19–39 de `references/details-maj.md`). Pour toute ligne marquée `noteChanged`
   (note déjà modifiée depuis la référence), lis la note actuelle : si elle reflète déjà le
   changement, écarte la ligne et dis-le en une phrase sous le changelog.
3. Pour les lignes « à relire », lis la section concernée de la note. Garde la ligne seulement si
   le texte est faux ou incomplet, et transforme-la alors en correction ou réécriture.

3 ter. **Moteur gmworlds** : si un dossier `moteur/` existe à côté de la carte, propose d'abord à Florian d'actualiser le moteur (plugin gmworlds, il relit la nouvelle carte et met ses fiches à jour) avant de corriger les notes d'État ; les notes se reconstruisent ensuite depuis les fiches (`notes_depuis_moteur.py`, skill `azgaars-note`). Sans `moteur/`, déroulé habituel.

3 bis. **Banque du monde** : si la banque (`moteur/banque/`, sinon `docs/`) existe à côté de la carte, consulte-la sans attendre qu'on le demande (`docs_relations.py`, skill `azgaars-lire`) ; ne l'écris qu'avec l'accord de Florian. Détails : `references/rappel-banque.md`. Ici : lance `docs_relations.py` (dossier `scripts/` du skill `azgaars-lire`) sur chaque paire d'États dont la diplomatie a changé. Un statut qui ne colle plus à la relation du CSV, une note qui contredit la banque, ou un lien que l'événement rend faux donnent une ligne de changelog de type « banque » (fichier, cellule ou ligne, avant → après). Procédure : `references/banque-docs.md` du skill `azgaars-lire`.

**Temps 2 — Changelog**

4. Pour chaque ligne gardée, charge le skill responsable avec l'outil Skill et suis ses règles pour
   rédiger la correction, **sans écrire dans la carte**. Ordre fixe : `azgaars-editer` (noms,
   structure), `azgaars-militaire`, `azgaars-economie`, `azgaars-annotations`, puis `azgaars-note`
   en dernier, parce que le texte dépend des noms. Charge chaque skill une seule fois.
5. Présente le changelog (section 3) et attends la réponse de Florian.

**Temps 3 — Application, seulement après validation**

6. Assemble les lignes validées ou modifiées, mot pour mot, en **un seul lot**, sans nouvelle analyse.
7. Applique (section 4), contrôle, puis relance `fmg_coherence.py` entre la référence et le
   résultat : les lignes appliquées ne doivent plus apparaître. S'il en apparaît de nouvelles (effet
   en chaîne entre nations), propose un changelog court, **une seule fois** ; ensuite, liste ce qui
   reste et arrête-toi.
8. Rends le changelog final, avec l'état de chaque ligne (appliquée, refusée, reportée).

## 3. Le changelog

Un tableau numéroté, une ligne par correction, regroupées par élément, les décisions en tête ; les
« à relire » sans correction sont listées sous le tableau. Gabarit, numérotation, découpage au-delà
de 25 lignes, fichiers d'événement et fichiers hors carte (seulement sur demande explicite) :
section C (lignes 40–66) de `references/details-maj.md`, à lire avant de rédiger.

**Lire la réponse de Florian** (réponse libre) :
- « tout ok » : tout est appliqué, sauf les décisions restées sans réponse.
- « ok sauf C-004 » : tout sauf les lignes citées.
- « C-003 : garde la phrase sur la garde impériale » : corrige la ligne et remontre son aperçu avant d'écrire.
- « C-001 : oui, archive » : la décision devient une correction.
- Sans réponse explicite, rien n'est appliqué.

## 4. Appliquer

- **FMG ouvert (connecteur), chemin par défaut** : `checkpoint_create` avant d'écrire ; contrôle par
  `checkpoint_diff` puis `map_check` ; retour en arrière par `checkpoint_restore`, avec confirmation
  de Florian. Échec au milieu d'un lot : arrête-toi, propose `checkpoint_restore`, rends la ligne
  fautive avec l'erreur.
- **FMG fermé (fichier), repli** : la source n'est jamais écrasée ; `--dry-run`, puis `--out` vers un
  nouveau fichier ; `fmg_check.py` sans erreur et `fmg_diff.py --blocks-only` limité aux blocs attendus.
- Tableau détaillé, lignes « banque » dans `moteur/banque/` (sinon `docs/`), HTML des notes, économie à régénérer : section D
  (lignes 68–85) de `references/details-maj.md`, à lire avant d'écrire.
- **Notes de formation** : elles donnent les effectifs théoriques. Ne les corrige jamais pour des
  pertes ou une réorganisation temporaire, seulement pour un changement permanent que Florian confirme.
- **Fichier** : propose ensuite de rendre la nouvelle carte actuelle (ranger l'ancienne `<Nom>.map`
  dans `sauvegarde/`, puis renommer), sans le faire d'office.
- **Trace** : aucune par défaut. Demande au cas par cas s'il faut garder le changelog final dans le
  dossier du monde ; une absence de réponse vaut non.

## 5. Hors du périmètre de ce skill

| Demande | Skill |
|---|---|
| Mettre le plugin à jour pour une nouvelle version de FMG | `azgaars-version` |
| Comparer deux cartes sans parler des notes, lire, résumer | `azgaars-lire` |
| Écrire du lore nouveau, un fichier d'événement, la chronologie | `azgaars-note` |
| Faire avancer le monde par tours | `jdr-worlds` |
| Carte qui ne charge plus | `azgaars-reparer` |
