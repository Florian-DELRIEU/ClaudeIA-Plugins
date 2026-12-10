# azgaars-reparer : détail des réparations et des cas illisibles

Texte complet repris de la version précédente du SKILL.md (rien n'est retiré). Le SKILL.md garde la version courte ; lis ici la section utile.

## A. Réparations sûres : table détaillée

**Réparations sûres** (faites seulement si le résultat ne porte plus aucune erreur) :

| Défaut | Réparation |
|---|---|
| Fichier compressé (gzip) ou encodé (base64) | réécrit en clair |
| Fichier tout en LF (éditeur, transfert, git) : « 1 blocs au lieu de 56 » | CRLF remis entre les blocs, LF gardé dans le dessin |
| Fins de ligne CRLF dans le dessin (bloc 5) | ramenées à LF, comme FMG |
| Saut de ligne parasite qui coupe un bloc JSON | retiré (s'il était dans un nom ou une note, le rapport le dit : relis ce texte) |
| `NaN` dans un bloc JSON | remplacé par `null`, ce que FMG écrirait ; **refusé** dans les réglages (bloc 1) et pour des coordonnées, car la valeur est perdue : demande-la à Florian |
| `NaN` dans un bloc par cellule | remplacé par 0 (à vérifier dans FMG pour la population) |
| Numéro `i` **isolé** d'un état, d'une ville, d'une province, d'une culture ou d'une religion qui n'est pas sa position | remis à sa position. Une **suite** de numéros décalés (une entité retirée du milieu du tableau) n'est pas renumérotée : les références de la carte suivent peut-être les anciens numéros ; conseille une sauvegarde antérieure |
| Index cellule → ville (bloc 17) : ville absente, ou ville inconnue | reconstruit à partir des villes. Si le bloc 17 place une ville ailleurs que son champ `cell`, rien n'est fait : hors de FMG, rien ne dit lequel est juste ; la ville est nommée, à vérifier dans FMG |

## B. Ce que FMG répare ou non au chargement

Ce que FMG répare de lui-même au chargement (codes `REPAIR_*` du diagnostic) : rivières et routes trop courtes, liaisons de routes mortes, villes sans état, sans cellule ou au port invalide, provinces d'un état supprimé, capitales en double ou manquantes, marqueurs au même numéro. (Un transport de voyage inconnu est seulement signalé.) Après le chargement dans FMG, fais ré-enregistrer la carte puis relance le diagnostic sur le nouveau fichier.

Ce que FMG ne répare pas (règles d'intégrité : centre d'un état hors de sa capitale, cellules d'un état supprimé, gisement d'un bien inconnu…) : indique l'éditeur de FMG où le corriger (éditeur des états, des villes, des biens…), ou propose `azgaars-editer` s'il est installé et si l'opération y existe.

## C. Fichier illisible

- « pas d'en-tête » : ce n'est pas une sauvegarde FMG, ou elle est très abîmée. Demande d'où vient le fichier (export, autre logiciel, autosauvegarde du navigateur).
- Nombre de blocs inattendu (`BLOCK_COUNT`) : si le diagnostic dit « aucune fin de ligne CRLF », c'est un fichier passé en LF, que `fmg_repair.py` remet en état (section 2). Sinon, un bloc manque ou le fichier est coupé (téléchargement interrompu). Conseille de récupérer une sauvegarde antérieure. Si la sauvegarde automatique de FMG était active (Options → Configure → Advanced → Autosave interval), la dernière version est dans le stockage du navigateur : Load → browser storage (source : wiki de FMG, page « Knowledge Base »).
- JSON tronqué dans un bloc : idem, la fin du fichier manque.
