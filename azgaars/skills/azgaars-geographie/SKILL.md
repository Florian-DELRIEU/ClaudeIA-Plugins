---
name: azgaars-geographie
description: "Donne la géographie d'un monde Azgaar's Fantasy Map Generator (FMG 1.163) sans modifier la carte .map : où se trouve chaque État, qui a une frontière avec qui, directions, distances, trajets par terre (pays traversés) et par mer (ports), durées pour une armée, un courrier ou un navire. Écrit un atlas (une fiche courte par État) que les autres skills et discussions lisent à peu de frais. Déclencher pour /azgaars-geographie, « fais l'atlas de ma carte », « X et Y sont-ils voisins ? », « combien de temps de X à Y ? », « par où passer ? », « où est cet État ? », et avant une invasion, un blocus, une route commerciale ou un dialogue qui dépend des lieux. Chiffres d'un État : azgaars-lire ; déplacer un régiment : azgaars-militaire ; tracer un voyage dans FMG : azgaars-guide."
---

# Azgaars — géographie du monde

Un script calcule l'atlas ; aucune position ne se devine. Le même script sert à **toutes les cartes** : il lit ce que FMG range dans chaque fichier. La carte n'est jamais modifiée.

Lancer depuis le dossier du skill, Python ≥ 3.10 (`python` sous Windows), chemins entre guillemets.

## 1. Commandes

```
python3 scripts/fmg_atlas.py "<carte>.map" atlas                          # écrit atlas/ à côté de la carte
python3 scripts/fmg_atlas.py "<carte>.map" verifier                       # l'atlas correspond-il encore à la carte ?
python3 scripts/fmg_atlas.py "<atlas.json ou carte>" etat Monilmaria      # fiche d'un État (nom ou numéro)
python3 scripts/fmg_atlas.py "<atlas.json ou carte>" trajet "Ala" "Tseia" # deux villes ou deux États
```

| Demande | Commande |
|---|---|
| Partie, dialogues, plusieurs États | `atlas` une fois, puis lire **la fiche du ou des États concernés** |
| Une question précise de distance ou de passage | `trajet` : quelques lignes seulement |
| Carte seule, une seule question | `etat` ou `trajet` directement sur la carte |

**Économie** : ne jamais lire `atlas.json` ni toutes les fiches. Une fiche fait environ 1 500 à 2 000 jetons (estimation) ; elle se lit une fois par discussion.

## 2. L'atlas

```
<Monde>/atlas/
  atlas.json              données, pour le script
  <id>-<slug>.md          une fiche par État : position, mers, voisins, autres États, provinces
```

- **Refaire** après un changement de frontières, de villes, de provinces ou de routes : `verifier` le dit. Une note ou un régiment modifié ne le périme pas. En campagne, vérifier après chaque tour qui touche au territoire.
- `gmworlds:gm-incarnation` joint la fiche de l'État à ses dossiers quand `atlas/` existe.
- Sans accès en écriture au dossier du monde : écrire avec `--out`, puis livrer le dossier.
- Fiches d'États disparus ou renommés : le script les signale et ne les supprime pas.

### Allures

Par défaut, celles des transports de FMG : armée 24 km par jour, courrier 120, navire à voile 240. Les adapter au monde avec `--allure` ; elles sont gardées dans l'atlas : `--allure armee=20 --allure navire=600` (600 : navire à vapeur). Demander à Florian avant de les changer pour son monde.

## 3. Lire une fiche

- **À vol d'oiseau** : entre capitales. **Direction** : d'un centre de pays à l'autre.
- **Par terre** : par les routes et chemins de la carte, **via** les États traversés dans l'ordre. Traverser un État demande son accord ou une guerre.
- **Hors route, estimé** : trajet qui coupe par les terres, en partie ou en entier, là où la carte ne dessine pas de route ou impose un détour. Donné seulement s'il fait gagner au moins un dixième du temps ; on y avance **deux fois moins vite** (convention du plugin), et les durées en tiennent compte. Jamais à travers la mer ni un lac. Toujours dire « estimé ».
- **Par mer** : entre les deux ports de mer les plus proches, quels que soient les pays. Les mers gelées sont évitées.
- **Villes les plus proches** : point de contact probable d'une frontière.
- **Qui touche qui** : seulement sur la même grande terre.

## 4. Raisonner avec

1. **Vérifier avant d'affirmer** une frontière, une invasion, un blocus, une route de commerce ou une rencontre.
2. **Pas de frontière commune, pas d'invasion directe** : il faut un droit de passage, une flotte ou un allié sur place.
3. **Sans port de mer**, pas de flotte ni de commerce maritime sans un voisin.
4. **Les nouvelles voyagent** au mieux à l'allure d'un courrier ou d'un navire, sauf télégraphe admis par Florian.
5. Une région proche craint une guerre voisine ; une région lointaine s'en soucie surtout par le commerce ou l'alliance.
6. Une fiche contredit le lore ou une note : le signaler à Florian, qui tranche.

## 5. Limites

- Durées approximatives : ni saison, ni relief, ni ravitaillement, ni chemin de fer.
- Carte traitée comme plane : pas de tour du monde par l'autre bord.
- Hors route : précision d'une case de la grille (quelques dizaines de kilomètres) ; rivières, montagnes et marais ne sont pas comptés, et les États traversés sont déduits du point de route le plus proche. Un atlas d'avant la 1.19.0 n'a pas ces trajets : le refaire.
- Une ville sans chemin sur la carte est rattachée en ligne droite au réseau ; les petits détroits sont supposés navigables.
- La longueur d'une frontière et la hauteur d'un col ne sont pas dans le fichier : ne pas les inventer.
