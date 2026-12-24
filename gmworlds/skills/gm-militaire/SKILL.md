---
name: gm-militaire
description: "Décide l'appareil militaire d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : régime de recrutement (armée de métier, conscription, milice, levées… selon le profil d'époque), doctrine, emploi actuel des forces, et la section forces (effectif, part de la population, rang, régiments, formations navales, part des dépenses) remplie avec les chiffres de la carte. Définit l'identité de l'armée : traits, doctrine, armes, aspect en texte, traditions, unités, variantes coloniales, adaptations de crise. Écrit les sections militaire et forces de moteur/etats/{id}-{slug}.json. Déclencher pour /gm-militaire (ex gmworlds-militaire), « armée de tel État », « recrutement », « doctrine », « que font ses troupes ? », domaine militaire de gmworlds. Lever ou dissoudre un régiment dans la carte → azgaars-militaire ; simuler une bataille → azgaars-bataille ; tirer un événement militaire → jdr:jdr-worlds."
---

# gmworlds — militaire et forces d'un État

Domaine `militaire` (ordre 50) : sections `militaire` (Structure, jugement) et `forces` (Conjoncture, carte + règle). Dépend des faits, de `politique.regime` et `politique.lois`.

Outils : `scripts/` (Python ≥ 3.10), lancés depuis le dossier du skill ; `python` sous Windows. Lire d'abord `references/jugement.md`.

## Faits utiles

`forces` (effectif, part de la population, puissance, régiments, formations navales, alerte, part des dépenses, rang), `typeFMG`, `ports`, `guerres` et `statut`, `agressivite`, `diplomatie` (Suzerain / Vassal), le régime et les lois écrits, `profil.recrutement` et `technologie`.

## Méthode

Partir de quelques traits forts et en faire découler le reste, au lieu de remplir les champs un par un.

**Deux couches à ne jamais mélanger :**
- **Identité** (`militaire`) : ce que l'armée est en général, et qui resterait vrai après la guerre en cours.
- **Situation** (`forces`) : ce qu'elle fait en ce moment (`emploi`) et ce qu'une crise lui impose (`adaptations`).

Guerre en cours, embargo, catastrophe, front à tenir ou querelle politique du moment ne servent pas à écrire un trait, une doctrine, un atout ou une faiblesse. Seule exception dans `militaire` : `menaces`, tenu à part de l'identité.

### 1. Rassembler le contexte
- Faits de la carte, sections amont de la fiche, profil d'époque (ce qui existe techniquement).
- `python3 scripts/gmw_notes.py "<carte>.map" --etat <id>` : voisins et lore (règles de lecture : `references/jugement.md`, §3).
- Lire la section `militaire` des fiches déjà écrites dans `moteur/etats/` pour les voisins et les États de même culture, alliés, ennemis, suzerains ou vassaux.

### 2. Fixer le socle commun, puis les traits
- **`influences`** : ce que l'armée partage avec d'autres, et pourquoi (culture ou religion commune, passé commun, alliance ou instructeurs, rivalité qui pousse à copier, même époque). Liste vide si rien ne le justifie.
- **`traits`** : 2 ou 3 traits signature, chacun avec sa cause durable (fait de la carte ou note) : culture, histoire, régime, économie, géographie. Un trait sans cause est présenté à Florian comme une invention.
- **Géographie et territoire, à examiner à chaque fois** (`biomes`, `typeFMG`, `ports`, `diplomatie`, notes), à retenir seulement si l'effet est réel :
  - montagne ou froid → tenues chaudes, artillerie démontable ; désert ou chaleur → tenues claires et légères ;
  - État dispersé → tenues, armes et habitudes différentes selon les régions ;
  - colonies, protectorats ou vassaux → troupes à part, avec leur encadrement et leur tenue.
  Ces différences durables vont dans `variantes`.
- Des ressemblances sont normales entre armées proches ; elles peuvent porter sur un seul volet (même doctrine, uniformes opposés). Seul le copier-coller sans raison est à rejeter.

### 3. Décliner
| Champ | Contenu |
|---|---|
| `doctrine` | résumé en une ou deux phrases : défensive ou offensive (`agressivite`, rang), terre ou mer (`typeFMG`, formations navales) |
| `doctrineDetail` | `terre`, `mer`, `air` ; omettre un milieu que l'État ou l'époque n'a pas |
| `armement` | familles d'armes : `infanterie`, `mobile`, `artillerie`, `naval`, `aerien`, selon `technologie` et industrie |
| `equipement` | arsenaux et approvisionnement |
| `esthetique` | en texte seulement : `uniformes`, `couleurs`, `coiffes`, `insignes`, `materiel` |
| `recrutementId` + `recrutement` | part de la population ≥ 1,5 % → conscription ; petit effectif et finances solides → armée de métier ; pays rural et régime aristocratique → levées ou milice ; Suzerain avec protectorats → troupes coloniales en appoint ; Vassal → forces réduites et encadrées. Respecter les `conditions` du profil |
| `commandement` | qui commande, comment on devient officier, poids de la noblesse ou du parti |
| `moral` | vie du soldat, loyauté et discipline habituelles, place dans la société |
| `marine` | usage des formations navales de la carte ; « aucune » si 0 |
| `traditions`, `devise` | rites, coutumes, mot d'ordre |
| `unitesEmblematiques` | 1 à 3 unités nommées (`nom`, `description`), dans la langue de la culture dominante ; reprendre d'abord les régiments et les noms de la carte ou des notes |
| `atouts`, `faiblesses` | listes courtes, cohérentes avec les traits |
| `variantes` | `territoire`, `cause`, `description` : troupes régionales, coloniales ou vassales ; omettre si l'armée est homogène |
| `menaces` | adversaires et voisins que l'armée doit couvrir (situation, hors identité) |

**Modèles précis** (`modeles` : `nom`, `famille`, `description`) : seulement si Florian le demande. Sinon, rester aux familles d'armes. Une réécriture remplace toute la section : reprendre les champs déjà présents qui restent valables.

### 4. Forces
Ne rien décider sur les chiffres : `--squelette` les donne. Passer `"forces": {…}` avec **`emploi`** (ce que font les troupes maintenant, d'après les guerres et la diplomatie) et, s'il y a lieu, les champs de l'étape 5.

### 5. Adaptations à une situation exceptionnelle
Une armée ne change pas parce qu'elle subit un choc, mais parce qu'elle **ne peut plus faire comme avant**. À examiner d'office, avec trois questions :

1. **Un pilier est-il touché ?** Hommes, armes, chevaux et transport, argent ou territoire.
2. **Est-il irremplaçable ?** Ni stocks, ni achats à l'étranger, ni autres usines pour compenser.
3. **Le choc est-il long ou massif ?** Long : environ un an ou plus. Massif : une armée ou une région clé perdue d'un coup.

L'année est un repère, pas un couperet : moins suffit si le dégât est clairement durable (usines détruites, territoire perdu) ; plus peut ne rien changer si l'armée compense.

| Résultat | Quand | Où l'écrire |
|---|---|---|
| **Adaptation** | trois oui | `forces.adaptations` : `cause`, `effet`, `portee` (toute l'armée ou une région), `fin` (ce qui la ferait disparaître), `depuis` si connu. Deux au plus |
| **À surveiller** | pilier touché, mais doute sur la durée ou le remplacement | `forces.aSurveiller` : une phrase ; rien ne change dans l'armée |
| **Rien** | aucun pilier touché, ou choc compensé ou passager | ne rien écrire : c'est le cas normal |

- La carte chiffre rarement les dégâts : s'appuyer sur les notes, ne pas inventer une durée. Dans le doute, « à surveiller ».
- Repères réels : URSS 1941 (pertes brutales : corps d'infanterie supprimés, petites brigades) ; Allemagne 1944 (manque d'hommes : divisions réduites, plus d'armes automatiques) ; Sudistes 1861-1865 (blocus, peu d'industrie : armes dépassées ou prises à l'ennemi, tenues disparates) ; France 1870 (pénurie : armes achetées à l'étranger).
- **Actualisation** : revérifier chaque cause. Disparue → retirer l'adaptation (liste vide). Sans la clé, le script garde l'ancienne et le signale.
- **Héritage** : une adaptation qui survit à sa cause peut devenir un trait ou une tradition. Le proposer à Florian ; ne jamais le faire sans son accord.

### 6. Contrôler et livrer
- Rien d'impossible pour l'époque ; aucune contradiction avec les notes ou la fiche ; aucun effectif ni chiffre inventé.
- Chaque ressemblance avec une autre armée s'explique dans `influences`.
- Écrire la fiche, puis donner à Florian un résumé court (traits, doctrine, armement, allure), pas la fiche entière.

## Sortie (domaine `militaire`)

```json
{
  "militaire": {"traits": ["…"], "influences": ["…"], "doctrine": "…", "doctrineDetail": {"terre": "…"},
                "armement": {"infanterie": "…"}, "equipement": "…", "esthetique": {"uniformes": "…"},
                "recrutement": "…", "recrutementId": "<id du profil>", "commandement": "…", "moral": "…", "marine": "…",
                "traditions": "…", "devise": "…", "unitesEmblematiques": [{"nom": "…", "description": "…"}],
                "variantes": [{"territoire": "…", "cause": "…", "description": "…"}],
                "atouts": ["…"], "faiblesses": ["…"], "menaces": ["…"]},
  "forces": {"emploi": "…", "adaptations": [], "aSurveiller": []}
}
```

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> militaire --squelette
python3 scripts/gmw_section.py "<moteur>" <ETAT> militaire --entree decision.json
```

Contrôles : chiffres = carte (V03, V04), recrutement connu du profil (V11). Erreur = rien n'est écrit.
