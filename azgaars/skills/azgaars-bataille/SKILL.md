---
name: azgaars-bataille
description: "Batailles d'Azgaar's Fantasy Map Generator (FMG 1.163) : simulateur (terrain, bataillons, généraux, tactiques, sièges, débarquements, embuscades, météo, jour et nuit, ordres, fortune, rediffusion) et batailles de la Chronique. Rapport de force, genre de bataille probable, conseils, lire ou raconter une bataille livrée, jouée en direct par le connecteur ou inscrite à la main. Ex. « fais combattre X contre Y », « qui gagnerait ? », « quelle tactique ? », « prépare la bataille de Velca », « comment marche le simulateur ? ». Pour composer ou lever des troupes (effectifs, types d'unités), laisse la main à azgaars-militaire ; payer la guerre, azgaars-economie ; récit long, azgaars-note."
---

# Azgaars — batailles et simulateur de FMG 1.163

FMG 1.159.0 (novembre 2026) a remplacé l'ancien simulateur (un tableau, deux dés, des phases) par des **batailles animées sur le terrain de la carte** : les régiments sont découpés en bataillons qui marchent, tirent, chargent et fuient, chaque camp est mené par un général qui choisit une tactique, et une bataille appliquée entre dans l'**histoire de la carte** (la Chronique) avec une rediffusion.

Ce skill **prépare, conseille, lit et raconte**. La bataille elle-même se joue **dans FMG** : rien hors de FMG ne reproduit le simulateur, et un résultat inventé ne doit jamais être présenté comme simulé.

Outils : `scripts/` (Python ≥ 3.10, bibliothèque standard), lancés depuis le dossier du skill ; `python` sous Windows ; chemins entre guillemets. Règles en français : `references/regles.md` (sommaire : `references/sommaires/regles.md`) ; procédures détaillées et questions fréquentes : `references/bataille-procedures.md`.

## 0. Campagne de Florian

Si la carte est celle d'une campagne (dossier avec `<Nom>.map`), suis la convention de nommage : seule `<Nom>.map` sert de base, une carte modifiée s'écrit sous un nouveau nom, et tu **proposes** seulement de ranger l'ancienne dans `sauvegarde/` sous `<Nom>-<année>-<n°mois>.map`. Avant une grande bataille, propose un instantané ou un point de restauration. **Les notes de formation donnent les effectifs théoriques : une bataille ne les modifie jamais** ; le récit va dans le dossier du monde et dans l'histoire de la carte. Rien n'est appliqué sans la validation de Florian ; quand il l'a demandé, les changements se font directement dans l'application FMG.

## 1. Avant la bataille : rapport de force

**Banque du monde** : si la banque (`moteur/banque/`, sinon `docs/`) existe à côté de la carte, consulte-la sans attendre qu'on le demande (`docs_relations.py`, skill `azgaars-lire`) ; ne l'écris qu'avec l'accord de Florian. Détails : `references/rappel-banque.md`. Ici : lance-le d'abord sur les belligérants et leurs voisins ; statut, relation et attitude disent qui peut intervenir, rester neutre ou lâcher son allié ; les liens entre dirigeants disent qui décide. N'engage pas un État dans la bataille si son statut ne le permet pas sans le dire comme un changement.

**Payer la guerre** : le trésor de FMG est le solde d'une journée type, pas une réserve : ne juge jamais une situation financière sur lui seul (grille `references/sante-financiere.md` du skill `azgaars-economie`, à qui tu laisses ce jugement). Détails : `references/rappel-tresor.md`.

```bash
python3 scripts/fmg_bataille.py "CARTE" --attaquants 6:2 6:1 --defenseurs 21:0
```

Un camp : liste `état:régiment`, ou `état` seul pour tous ses régiments ; `--json` pour la sortie brute.
- **Calculé comme FMG** (comparé à son code) : hommes par type, **puissance de combat** par régiment (troupes × puissance du type × √entretien de l'état), part de chaque camp (le ruban au-dessus du plan), **entretien** de chaque état (part payée de l'entretien militaire : à 8 %, force ×0,28 ; un état qui ne paie pas son armée se bat mal), taille et nombre des **bataillons**.
- **Estimé** d'après les règles du wiki (relief, gués et géométrie fine absents du fichier) : **genre** probable et sa raison, **seuils des généraux** (attaquant à moins des trois quarts : il attend ; plus de trois fois plus faible : refus ; siège : 4 fois la garnison ; rivière au lieu de la bataille : défense de passage…). Présente ces estimations comme telles.

Pour expliquer **pourquoi** un général fera ceci ou cela, lis seulement la section concernée de `references/regles.md` et cite-la : genres § 2 (l. 11–26), force § 5 (41–52), généraux § 9 (80–87), tactiques et sièges § 10 (88–119).

**Leviers** : propose toujours à Florian ceux de l'écran de bataille (régiments ajoutés, genre, tactique imposée ou *Dug in*, heure, météo, moral, dés, ordres en cours de bataille, rejouer avec un seul changement) ; détail de chacun : section 0 de `references/bataille-procedures.md`.

## 2. Livrer la bataille

Trois voies ; le pas à pas de chacune est dans `references/bataille-procedures.md` (sections 1 à 3).

- **A. Florian la joue dans FMG** (*Attack foreign regiment*, *Start battle*, ✅ applique), puis renvoie la carte enregistrée.
- **B. En direct par le connecteur** (outils `mcp__remote-devices__azgaars__*`, s'ils sont présents) : `fmg_status` d'abord ; un connecteur plus ancien refuse d'écrire sur une version de FMG plus récente sans son réglage `allow_newer` : dis-le à Florian, n'insiste pas. Propose un point de restauration avant une grande bataille. Seul `resolve_battle` avec `method: "fmg"` produit une bataille **jouée**, avec rediffusion. `narrative` et `puissance` ne jouent pas : `regiment_notes: false`, résultat jamais présenté comme une simulation ; connecteur d'avant FMG 1.159 : `chronicle: false` aussi, puis voie C.
- **C. Inscrite à la main dans un nouveau fichier** (récit décidé avec Florian) : pertes par `set_regiment_units` (`azgaars-militaire`) et événement `add_event` de type `battle` (`azgaars-editer`) dans un seul fichier d'éditions (gabarit : section 3 des procédures). Une telle bataille **n'a pas de rediffusion** ; elle apparaît dans la Chronique comme écrite à la main. Essai à blanc `--dry-run`, puis `--out` vers un nouveau fichier.

## 3. Après la bataille : lire et raconter

```bash
python3 scripts/fmg_bataille.py "CARTE" --batailles            # toutes ; --state N pour un état
python3 scripts/fmg_extract.py "CARTE" events --state 21       # l'histoire complète d'un état
```

Rediffusion d'une bataille jouée : genre, météo (boue, glace, chaleur), heure de début, durée, fortune réglée, régiments engagés et leurs troupes **au départ**, renforts arrivés, nombre d'ordres à la main. Événement : vainqueur, deux mots du résultat (« attackers decisive victory », « defenders disastrous defeat »…), guerre parente. Les pertes exactes ne sont pas stockées à part : compare les troupes engagées aux troupes actuelles **seulement** si rien d'autre n'a touché ces régiments depuis, et dis-le.

Récit : appuie-toi sur ces faits, sur le terrain (ville, rivière, biome : `fmg_bataille.py` les donne pour un lieu) et sur les règles (une victoire « décisive » veut dire un vaincu en fuite ou capturé en grande partie, environ un tiers de pertes ; le vainqueur perd environ un dixième). Distingue ce que dit la carte de ce que tu imagines. Le récit long va dans le dossier du monde (`azgaars-note`, fichier d'événement et chronologie) ; dans la carte, une note courte sur l'événement (`set_event_note`) avec un lien vers ce fichier. Pour une illustration, la rediffusion s'exporte depuis FMG (*Configure Battle → Export* : GIF, SVG animé, rapport de bataille) ; une carte tactique dessinée relève de `jdr-obscure-maps`.

## 4. Questions sur le simulateur

Lis d'abord la section utile de `references/regles.md`, puis celle du wiki anglais si un chiffre ou un cas précis manque (`references/wiki/Battle-Simulator.md`, lignes dans `references/sommaires/Battle-Simulator.md`). Réponds en français, avec les noms d'écran de FMG en anglais (*Configure Battle*, *Dug in*, *Attack foreign regiment*), et cite la section (« wiki FMG, Battle Simulator, *Generals* »). Si le wiki ne répond pas, dis-le. Réponses toutes prêtes (armée qui n'attaque pas, peu de morts, même résultat, puissance d'une unité) : section 4 des procédures.

## 5. Pièges

- L'entretien pèse en **racine carrée** : un état qui paie 8 % de son armée se bat à ×0,28 ; régénérer l'économie dans FMG (Tools → Regenerate → Economy) peut changer le rapport de force.
- Le genre se décide sur les **deux premiers** régiments ; une flotte vide contre une armée à terre donne un bombardement, pas un combat.
- Dissoudre un régiment (`remove_regiment`) l'efface des batailles qu'il a livrées ; le rattacher (`attach_regiment`) les transmet à sa cible.
- Réglages du simulateur dans le navigateur, bataille rejouée qui finit autrement, carte d'avant la 1.159 : section 5 des procédures.

**Après une modification** : les notes qui citent ce qui a changé peuvent devenir fausses. Propose `azgaars-maj` pour les repérer et faire valider les corrections.

## 6. Hors du périmètre

| Demande | Skill |
|---|---|
| Effectifs, types d'unités, composer, lever ou déplacer un régiment | `azgaars-militaire` |
| Peut-il payer la guerre, situation financière | `azgaars-economie` |
| Guerre, paix, alliances, événements de l'histoire hors bataille | `azgaars-editer` |
| Récit long, fichiers du monde, notes de formation | `azgaars-note` |
| Carte de bataille illustrée | `jdr-obscure-maps` |
| Usage général de FMG | `azgaars-guide` |
| Faire avancer le monde par tours | `jdr-worlds` |

## 7. Références

`references/regles.md` (toutes les règles en français, avec leurs chiffres ; par section) ; `references/bataille-procedures.md` (leviers, voies A, B, C, questions fréquentes, pièges rares) ; wiki FMG 1.163.0 (anglais, licence MIT) : `references/wiki/Battle-Simulator.md`, `references/wiki/Chronicle.md` ; `references/format-1.163.md` : section 5 « Histoire » (événement de bataille, l. 225–243) et section 6 (opérations, l. 322–394).
