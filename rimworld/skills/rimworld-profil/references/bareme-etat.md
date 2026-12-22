# Barème de l'État

`*` = estimation, sans conversion chiffrée directe. Les noms anglais sont ceux des fichiers des mods.

## Sommaire
1. Jeu de base
2. Traits ajoutés par les mods
3. Prothèses et implants des mods
4. Androïdes
5. Non couvert

## 1. Jeu de base

| Domaine | Malus | Bonus |
|---|---|---|
| Mental | Volatil −15 🚩, Dépressif −12, Nerveux −8, Pessimiste −6 | Volonté de fer +18, Sanguin +12, Inébranlable +9, Optimiste +6 |
| Travail | Très paresseux −14, Paresseux −8 | Très travailleur +14, Travailleur +8 |
| Corps | Bras manquant −20 🔧, Fragilité −18, Mal de dos −10 🔧, Démence −10* 🚩 | 2 bras archotech +20, 1 bras archotech +10, 2 bras bioniques +10, 1 bras bionique +5 |
| Comportement | Pyromane −15* 🚩, Fascination chimique −15*, Intérêt chimique −8*, Douillet −8*, Irritant −6* | Dur à cuire +10* |

- **Névrosé** (travail +20 %, seuil +8 %) : 0. **Très névrosé** (+40 %, +14 %) : +2.
- La démence ne se soigne ni par bionique ni par greffe ; le mal de dos se corrige avec une prothèse bionique.

## 2. Traits ajoutés par les mods

### Vanilla Traits Expanded (VTE)

| Trait | Points | Raison |
|---|---|---|
| Courageux (*brave*) | +20 | seuil de crise −20 % |
| Désensibilisé (*desensitized*) | +15* | insensible aux morts et aux pertes |
| Bosseur (*workaholic*), fêtard (*fun-loving*), peau épaisse (*thick skinned*) | +10* | |
| Simplet (*dunce*) | +10* | humeur +20, mais apprentissage −50 % |
| Traits de métier (*academian, groundbreaker, gastronomist, ecologist, tycoon*) | +5* | leurs +4 en compétences sont déjà dans les niveaux |
| Prodige (*prodigy*) | −20 ; −8 s'il est chercheur | seuil de crise **+20 %** dans le fichier, malgré la description ; recherche +30 % |
| Insomniaque (*insomniac*) | −15* | travail −50 %, vitesse −30 %, mais dort très peu |
| Kleptomane, gros dormeur (*heavy sleeper*), soumis (*submissive*), las du monde (*world weary*) | −15* | |
| Perfectionniste (*perfectionist*) | −14 | travail −35 %, meilleure qualité |
| Anxieux, rebelle, rancunier (*vengeful*), tête en l'air (*absent-minded*), schizoïde, peau fine (*thin skinned*), chirurgien fou (*mad surgeon*) | −10* | |
| Lâche (*coward*), technophobe | −5* | |

### Psychology Resurrected (PSY)

- **Anxiété (maladie)** : légère −1, modérée −2, importante −5, grave −8, extrême −12.
- **Instable**, **photosensible** : −8*.
- Prude, insomniaque, gros dormeur et désensibilisé existent aussi dans VTE, avec des effets différents : vérifier lequel est affiché.

### Vanilla Anomaly Expanded - Insanity (INS)

Ces traits s'obtiennent en jeu, pas à l'arrivée.
- **Distrait** (*distractable*) : −15*
- **Impulsif** (*impulsive*) : −12
- **Sautes d'humeur** (*mood swings*) : −10*
- **Germaphobe**, **sans attache** (*noncommittal*) : −5*

## 3. Prothèses et implants des mods

### EPOE Forked

| Élément | Points |
|---|---|
| Bras en acier, un / deux | −8 / −16 |
| Bras prothétique simple, un / deux | −4 / −8 |
| Bras bionique avancé, un / deux | +7 / +14 |
| 2 jambes bioniques / avancées | +5 / +7 |
| Exosquelette (*exoskeleton suit*) | +15 |
| Exosquelette protecteur | +4* |
| IA auxiliaire de métier, si elle correspond au poste | +5* |
| IA auxiliaire commando / bagarreur | +12 / +8 |
| Noyau d'IA (*AI persona core*) entretenu | +14 |
| Noyau d'IA non entretenu | −39 🚩 |
| Puce IA (*AI chip*) | 0 sur un colon sain ; compense une lésion du cerveau (🔧 pour la démence) |

Un membre remplacé ne cumule pas avec « bras manquant » : compter la prothèse seule.

### Vanilla Genetics Expanded

La valeur dépend de la qualité de l'implant.
- **Tissu musculaire d'ours** : +2 à +12
- **Muscles de muffalo** : 0 à +8
- **Fibres musculaires de loup** : 0 à +6
- **Cœur à chemfuel** : 0 à +8

## 4. Androïdes (Vanilla Races Expanded - Android)

- **Androïde de base** : +15* (ni douleur, ni maladie, ni crise mentale). N'apprend pas : potentiel 0, utiliser `--sans-apprentissage`.
- **Mode haute puissance** : +18. **Mode basse consommation** : −24.
- **Éveillé** : noter comme un humain, +5* pour l'immunité aux maladies.

## 5. Non couvert

Pas lus au 22 déc. 2026 : autres races Vanilla (Hussar, Sanguophage, Saurid...), packs de gènes, pouvoirs psychiques, Moody (pourrait modifier l'humeur). Aucun implant repéré dans les modules GrimWorld parcourus, mais tous n'ont pas été ouverts. Utiliser la conversion de `SKILL.md` et le signaler.
