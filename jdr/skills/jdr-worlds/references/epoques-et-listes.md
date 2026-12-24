# Époques, packs et fiches de mots

À lire pour le détail des époques, comparer `/jdr-worlds` à `/jdr-univers`, comprendre la structure d'un pack d'époque, ajouter des mots à une fiche ou créer une époque.

## Époques disponibles

| Id | Époque | Inspiration | Fenêtre (indicative) | Domaines forts |
|---|---|---|---|---|
| `antiquite` | Antiquité | Imperator: Rome | IVe–Ier s. av. J.-C. | Guerre, Religion, Politique |
| `moyen-age` | Moyen Âge | Crusader Kings | IXe–XVe s. | Politique, Religion, Diplomatie, Guerre |
| `age-moderne` | Âge moderne | Europa Universalis | XIVe–début XIXe s. | Expansion, Diplomatie, Économie |
| `ere-industrielle` | Ère industrielle | Victoria | 1836–1936 | Économie, Société, Politique |
| `guerres-mondiales` | Guerres mondiales | Hearts of Iron | 1914–1948 | Guerre, Économie |
| `contemporain` | Contemporain | Hearts of Iron moderne (ex. Millennium Dawn) | depuis 1990 | Diplomatie, Économie, Société, Savoir |
| `espace` | Espace | Stellaris | futur | Expansion, Savoir, Diplomatie |

## jdr-univers et jdr-worlds

| | `/jdr-univers` | `/jdr-worlds` |
|---|---|---|
| Objet des événements | Personnages, équipage, scène | Monde, région, État |
| Domaines | Vaisseau, Warp, Exploration… | Diplomatie, Guerre, Économie, Politique, Société, Religion, Savoir, Catastrophes, Expansion |
| Ancrage | PNJ, faction, lieu, intrigue | État, province, ville, culture, religion, marché, bien, armée, région |
| Mots | Genre, univers, thème | Une fiche de mots clés par époque |
| Pack choisi selon | L'univers de la campagne | L'époque du monde |
| Séquençage | Le Narrateur de `/jdr-basic` | Un « tour de monde » (saison, année, décennie) que Florian décide |

## Structure d'un pack

Chaque époque est un dossier `epoques/<id>/` :

```
jdr-worlds/
├── socle/            domaines, ancrages compatibles, plafonds, 72 seeds communs, ton générique
└── epoques/<id>/
    ├── pack.json     poids des domaines, pile de mots, réglages conseillés
    ├── pack.md       Ton · Jauges · Ancrage · Formes d'événements · Clichés à éviter · Réglages
    ├── seeds.md      amorces propres à l'époque (ajoutées à celles du socle)
    └── mots.txt      la fiche de mots clés : 36 mots par nature, 4 par domaine
```

**Exception à la règle « un pack se lit seul »** de `/jdr-univers` : les neuf domaines et les 72 seeds communs vivent une fois dans `socle/`, et chaque époque en hérite. Le script fusionne les deux. Corriger un seed commun se fait en un seul endroit.

## Format d'une fiche d'époque

Une fiche d'époque est un fichier du même format que les listes de `/jdr-oracle` : type `monde`, trois natures (`[concret]`, `[dynamique]`, `[abstrait]`), 36 mots chacune, rangés par domaine (4 par domaine) sous des lignes `# Domaine` que le script ignore et qui servent à lire la fiche.

La pile par défaut d'une époque : `generique` ×2 + sa fiche ×4, plus une liste de thème selon le domaine tiré (`themes/cour` pour la politique, `themes/ville` pour la société, `themes/nature` pour les catastrophes et l'expansion).

**Listes de la campagne** : un fichier `mots-<nom>.txt` déposé dans le projet est chargé automatiquement. Pour une liste de monde, y mettre `#! type: monde` (ou `theme`) et, au besoin, `#! domaines: guerre, diplomatie`.

## Ajouter des mots

Quand Florian demande d'ajouter des mots :

- **À une liste de la campagne** : produire le fichier `mots-<nom>.txt` complet, à redéposer dans le projet.
- **À une fiche d'époque du plugin** : modifier `epoques/<id>/mots.txt`, vérifier les doublons, livrer le plugin repackagé.

```bash
python3 <skills>/jdr-oracle/scripts/tirage.py verifier <skills>/jdr-worlds/epoques/*/mots.txt
```

Règles pour un bon mot de monde :

- Une **institution, un flux, un enjeu** (« blocus », « régence », « zone grise ») plutôt qu'un objet de décor
- Polysémique : lisible à l'échelle d'un État comme d'une ville
- Un mot ou une expression courte, jamais une phrase
- Aucun nom propre de la carte : ce serait un ancrage déguisé
- Équilibré : 4 mots par domaine et par nature, pour qu'aucun domaine ne soit sous-représenté

## Créer une époque

1. Copier un dossier d'`epoques/`, renommer avec l'`id` (kebab-case, sans accent).
2. `pack.json` : `id`, `nom`, `inspiration`, `fenetre`, `ordre`, poids des neuf domaines (les domaines forts de l'époque > 1, les faibles < 1), réglages conseillés. Un domaine propre à l'époque se déclare en entier (`libelle`, `poids`, `ancrages`).
3. `mots.txt` : 36 mots par nature, 4 par domaine, ni doublons dans l'époque ni noms propres.
4. `seeds.md` : 4 à 8 seeds, ID d'une à trois lettres propres à l'époque (jamais ceux du socle : DI, GU, EC, PO, SO, RE, SA, CA, EX).
5. `pack.md` : sections Ton, Jauges, Ancrage, Formes d'événements, Clichés à éviter, Réglages conseillés. La plus utile est « Clichés à éviter ».
6. Tester : `preparer_monde.py --epoque <id> --voir`, sur une dizaine de tirages, relire avec Florian.
7. Ajouter l'époque au tableau « Époques disponibles » ci-dessus et à la liste des époques du `SKILL.md`.
