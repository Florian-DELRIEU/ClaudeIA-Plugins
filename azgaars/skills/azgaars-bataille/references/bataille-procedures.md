# Bataille : procédures détaillées et questions fréquentes

Complément du SKILL.md d'`azgaars-bataille`. Les règles et l'ordre des étapes restent dans le SKILL.md ; ici, le détail à lire au moment de l'étape.

## 0. Leviers à proposer à Florian

Tous dans l'écran de bataille, avant le début : ajouter des régiments à un camp ; changer le genre de bataille ; imposer une tactique à un camp (l'autre général s'adapte) ou *Dug in* (retranché derrière des ouvrages finis) ; l'heure (clic sur l'horloge : de nuit, la vue tombe à 120 m, les armées se rangent plus près et une ville se prend plus facilement d'assaut) ; la météo ; le moral (± 5 par clic) ; les dés. Pendant la bataille : ordres à des bataillons ou à un camp entier. Rejouer avec un seul changement (mêmes dés) montre ce qu'il a pesé.

## 1. Florian joue la bataille dans FMG (voie A)

Calque *Military* affiché, clic sur un régiment, *Attack foreign regiment*, clic sur l'adversaire ; *Add* pour les autres régiments ; *Start battle* (ou Espace) ; ✅ applique, ❎ annule. Le résultat s'applique à tout moment. Il renvoie ensuite la carte enregistrée (ou elle est relue par le connecteur).

## 2. En direct par le connecteur (voie B, outils `mcp__remote-devices__azgaars__*`, s'ils sont présents)

1. `fmg_status` : la version de FMG ouverte et si l'écriture est permise. Un connecteur qui vise une version plus ancienne refuse d'écrire sur une version de FMG plus récente tant que Florian n'a pas activé son réglage `allow_newer` : dis-le-lui, n'insiste pas.
2. `compare_forces` (lecture seule) : le rapport de force selon FMG lui-même, au lieu choisi.
3. Propose un point de restauration (`checkpoint_create`) avant une grande bataille.
4. `resolve_battle` avec `method: "fmg"` : ouvre le **vrai simulateur** dans la fenêtre ; Florian la joue puis *Apply* ; `battle_status` relit l'issue (en cours, annulée, pertes, récit). C'est la seule méthode qui produit une bataille jouée, avec rediffusion.
5. Les méthodes `narrative` (pertes et issue données) et `puissance` (calcul automatique, avec `preview: true` et une graine `seed` à redonner pour appliquer ce qu'on a vu) **ne jouent pas** la bataille. Avec elles, passe `regiment_notes: false` (les notes de formation ne changent pas) et ne présente pas le résultat comme une simulation. Si le connecteur date d'avant FMG 1.159, ses entrées de chronique visent l'ancienne chronique, qui n'existe plus : passe aussi `chronicle: false` et inscris la bataille dans l'histoire par la voie C sur la carte enregistrée.

## 3. Inscrite à la main (voie C) : gabarit du fichier d'éditions

Pertes par `set_regiment_units` (`azgaars-militaire`) et événement par `add_event` (`azgaars-editer`), dans un seul fichier d'éditions :

```json
[
 {"op": "set_regiment_units", "args": [6, 2, {"ligne": 1800, "cavalerie": 600}]},
 {"op": "add_event", "args": [{"type": "battle", "name": "Bataille de Velca", "start": "532-12-29T15:00", "end": "532-12-29T17:10",
   "parent": 17, "cell": 4948, "x": 1136.64, "y": 673.3, "attackers": [6], "defenders": [21], "winner": "attackers",
   "tags": "bataille", "note": "<p>Récit court…</p>"}]}
]
```

`cell`, `x`, `y` : ceux d'une ville ou d'un régiment (`fmg_extract.py CARTE burgs` ou `regiments`) ; `parent` : la guerre (`fmg_extract.py CARTE events`).

## 4. Questions fréquentes sur le simulateur

- **« Mon armée ne veut pas attaquer »** : à moins des trois quarts de la puissance adverse, l'attaquant attend ; plus de trois fois plus faible, il refuse ; face à un terrain fort, son général pèse la défense jusqu'à 1,4 fois. Imposer une tactique d'attaque ou l'ordre ⚔️ *Attack* le fait venir.
- **« Pourquoi si peu de morts ? »** : un bataillon rompt vers un cinquième de pertes ; l'essentiel d'une armée battue fuit ou se rend. Les prisonniers sont retirés des régiments quand on applique.
- **« Le même combat donne le même résultat »** : oui, seuls les dés sont aléatoires, lancés une fois ; on les change en cliquant dessus.
- **Puissance d'une unité** : calculée depuis attack, defense, speed, range et morale (`references/militaire-details.md` du skill `azgaars-militaire`, section 2).

## 5. Pièges rares

- Les réglages du simulateur sont dans le navigateur, pas dans la carte : deux ordinateurs peuvent jouer la même bataille autrement (taille des bataillons, fortune).
- Une bataille rejouée après un changement de terrain, d'unités ou de version peut finir autrement : le résultat enregistré reste celui appliqué.
- Une carte d'avant la 1.159 a ses anciennes batailles en marqueurs et en lignes de notes, sans rediffusion.
