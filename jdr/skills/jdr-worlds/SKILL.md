---
name: jdr-worlds
description: "Packs d'époque à l'échelle d'un monde, d'une région ou d'un État (géopolitique, économie, société), ancrés sur la carte, avec des mots clés par époque inspirés des jeux Paradox, de l'Antiquité à l'espace. Déclencher pour /jdr-worlds (ex /gm-worlds), /monde, /tirage(monde), /jets(on), /jets(off), « que se passe-t-il dans le monde ? », « tire un événement géopolitique », « événement pour tel État », « mots clés pour l'époque victorienne », « crée une époque ». /tirage seul et (mots) → jdr-basic et jdr-oracle ; PNJ, vaisseau, scène → jdr-univers."
---

# GM Worlds — la couleur de chaque époque, à l'échelle des nations

Un pack ne contient que des **données** : les domaines où un événement peut tomber, les éléments de la carte auxquels il s'accroche, les mots et les amorces qui le colorent, les jauges qui comptent, le ton à tenir. Il ne dit jamais comment jouer : le tirage vient de `/jdr-oracle`, l'interprétation suit les mêmes règles.

`/jdr-worlds` joue pour un **monde** le rôle que `/jdr-univers` joue pour une campagne. Les événements touchent des États, des régions, des marchés, des cultures, jamais des personnages nommés ni un vaisseau.

## Époques disponibles

`antiquite` · `moyen-age` · `age-moderne` · `ere-industrielle` · `guerres-mondiales` · `contemporain` · `espace`. Inspiration (jeux Paradox), fenêtre et domaines forts de chacune : `references/epoques-et-listes.md`, section « Époques disponibles » (ou `preparer_monde.py --liste`).

Chaque époque est un dossier `epoques/<id>/` (`pack.json`, `pack.md`, `seeds.md`, `mots.txt`) qui hérite des neuf domaines et des 72 seeds communs de `socle/`. Structure et format : `references/epoques-et-listes.md`.

## Choisir l'époque active

Dans cet ordre :

1. **Demande de Florian** : `/monde(id)`, ou « on est à l'époque X ».
2. **Déduction évidente** à partir du monde ou de la carte (un monde de chemins de fer, de suffrage et de nationalismes → `ere-industrielle`), annoncée en une ligne hors-fiction.
3. **Sinon, une question courte** : quelle époque ? Il n'y a pas d'époque par défaut silencieuse.

Ne jamais changer d'époque en cours de partie sans demande de Florian.

```
[Époque : ere-industrielle.]
```

Pour un monde hybride, empiler des listes au lieu de changer d'époque : un royaume médiéval-fantastique = `moyen-age` + `--ajouter genres/fantasy` ; une époque de transition = `--ajouter @autre-epoque:2` (la fiche d'une autre époque, avec son poids).

## Lancer un tirage

Une seule commande. Le script lit le pack, calcule les poids, appelle `/jdr-oracle` et annote le résultat :

```bash
python3 <skills>/jdr-worlds/scripts/preparer_monde.py --epoque ere-industrielle \
  --ancre etat:Rothamia etat:Norkego ville:Bingia culture:Yeomyard --voir
```

`<skills>` est le dossier des skills du plugin. Si `jdr-oracle` n'est pas trouvé, définir `JDR_SKILLS=<dossier des skills>`.

Options courantes : `--epoque <id>`, `--ancre <type:Libellé…>`, `--etat etat-monde.json`, `--voir`. Les autres (nombre d'événements, difficulté, chaos, accent ou exclusion de domaines, fichier d'ancrages, pile de mots, `--liste`, `--info`) : lis `references/options-preparer-monde.md`.

Le script écrit `etat-monde.json` et `derniere-entree-oracle.json` dans le dossier courant. Repasser `--etat etat-monde.json` aux tirages suivants de la même session. Pour relancer un seul mot :

```bash
python3 <skills>/jdr-oracle/scripts/tirage.py mot --nature concret --entree derniere-entree-oracle.json --domaine economie
```

## Préparer les ancrages

L'ancrage rattache l'événement à ce qui existe déjà sur la carte. Types : `etat`, `province`, `ville`, `culture`, `religion`, `marche`, `bien`, `armee`, `region`, `evenement` (détail dans `socle/pack.md`).

- **Avec une carte Azgaar** : lire la carte avec `/azgaars-lire`, puis choisir **10 à 25 ancrages** qui comptent pour le tour : les États en jeu, leurs villes et provinces notables, les cultures et religions en tension, les marchés et biens en mouvement. Ne pas verser toute la carte : un tirage trop dilué retombe sur le hasard pur.
- **Un événement encore ouvert** de la chronique (`evenement:Libellé`) permet une suite ou un retournement.
- **Sans carte** : aucun ancrage, l'événement est « à ancrer librement ». Choisir alors l'élément établi le plus inattendu qui reste plausible, **pas** le plus puissant par réflexe.

Ce skill ne lit ni ne modifie aucune carte.

## Interpréter un tirage

Les règles de `/jdr-oracle` s'appliquent à chaque événement, dans l'ordre : cadre intouchable, rattachement à l'ancrage, chaque mot porteur, première idée écartée (trois lectures), test de cohérence, relance d'un seul mot avec une raison, consignation. **Quand l'issue est incertaine, un jet de Florian est demandé avant de finaliser l'événement** (voir « Dés, hasard et jets demandés à Florian »).

L'échelle du monde y ajoute ses propres règles : gravité, proximité et visibilité relues pour un État, formes d'événements, test de cohérence avec la carte, format de sortie avec des suggestions pour la carte. Tout est dans `references/interpretation-monde.md` : **le lire avant la première interprétation de la session**, ainsi que le `pack.md` de l'époque active (sections Ton, Formes d'événements, Clichés à éviter).

## Secret et transparence

Même règle que `/jdr-oracle` : par défaut, **rien du tirage n'est montré** (ni les mots, ni le cadre). Florian reçoit les événements, pas les ingrédients. `/tirage(voir)` affiche le tirage brut puis les trois lectures envisagées ; `/tirage(cacher)` revient au secret.

## Dés, hasard et jets demandés à Florian

Le skill **ne lance aucun dé lui-même** et ne remplace pas un moteur de simulation à d100. Les mots sont tirés par le script ; **le sort d'un événement ou d'une décision est tranché par un jet physique de Florian, que Claude lui demande**.

Avant le premier jet de la session, lis `references/jets-de-des.md` (quand demander, dé, probabilité, format d'annonce, issues graduées, consignation). L'essentiel :

- Un jet tranche une vraie incertitude : l'événement **a-t-il lieu**, tel **État agit-il**, **issue d'une action en cours** (siège, négociation, expédition, réforme), **intensité**. Pas de jet quand le résultat est évident ; 3 à 5 jets par tour au plus.
- Claude annonce le jet (dé, question, seuil, sens de la réussite, raison en une ligne ; **1d100** par défaut), s'arrête et attend. Florian répond avec le chiffre ; Claude l'accepte tel quel et interprète.
- **Jets actifs par défaut** ; `/jets(off)` ou « pas de jets » : Claude ne demande plus aucun dé et tranche lui-même, jusqu'à `/jets(on)`.

**Mode de secours** (sans exécution de code) : tables numérotées de la liste générique dans `jdr-oracle/references/secours.md` (1d10 puis 1d100 par emplacement), domaine et catégorie choisis par Claude en annonçant le mode dégradé. Avec du code, mais sans le script : `tirage.py tables-des --liste <fiche>` produit les tables numérotées d'une fiche d'époque.

## Listes de mots

Une fiche d'époque a le format des listes de `/jdr-oracle` (type `monde`, trois natures, 36 mots chacune, 4 par domaine).

**Plafond** : au plus **2 mots** de la fiche d'époque par événement (`monde` dans `socle/pack.json`), plus au moins un mot générique. Les autres plafonds (`univers`, `genre`, `epoque`, `theme`) restent à 1. C'est l'écart entre les mots d'époque (le monde) et les mots génériques (la surprise) qui fait l'événement : relever ce plafond fait retomber dans le cliché géopolitique (traité, guerre, tribut).

Pour la pile par défaut, les listes `mots-<nom>.txt` de la campagne, l'ajout de mots (campagne ou plugin), la vérification des doublons et les règles d'un bon mot de monde, lis `references/epoques-et-listes.md`, sections « Format d'une fiche d'époque » et « Ajouter des mots ».

## Créer une époque

Procédure en 7 étapes (dossier, `pack.json`, `mots.txt`, `seeds.md`, `pack.md`, test sur une dizaine de tirages, tableau des époques) : lis `references/epoques-et-listes.md`, section « Créer une époque ».

## Commandes

| Commande | Effet |
|---|---|
| `/monde` | Affiche l'époque active, ses domaines et sa pile de mots (`preparer_monde.py --info`) |
| `/monde(id)` | Change d'époque |
| `/monde(liste)` | Liste les époques (`preparer_monde.py --liste`) |
| `/tirage(monde)` | Tire les événements d'un tour de monde (`preparer_monde.py --epoque <active> …`) |
| `/jets(off)` · `/jets(on)` | Interdit · autorise les jets de dés demandés à Florian (actifs par défaut) |

`/monde` ne révèle ni les poids exacts des catégories ni les seeds : ce sont des données de MJ.

## Références

- `references/jets-de-des.md` : quand et comment demander un jet à Florian (dé, probabilité estimée, format d'annonce, issues graduées)
- `references/interpretation-monde.md` : gravité, proximité, visibilité à l'échelle d'un État ; formes d'événements ; test de cohérence avec la carte ; format de sortie
- `references/epoques-et-listes.md` : comparaison avec `/jdr-univers`, structure d'un pack, fiches de mots, ajout de mots, création d'une époque
- `references/options-preparer-monde.md` : toutes les options de `preparer_monde.py`
- `socle/pack.md` : ton, jauges, types d'ancrage et clichés communs à toutes les époques ; `epoques/<id>/pack.md` : ceux de l'époque
- `scripts/preparer_monde.py` : préparation du tirage (appelle `jdr-oracle/scripts/tirage.py`)
