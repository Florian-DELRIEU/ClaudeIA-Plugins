# Notes d'état (nations) : le modèle en 4 couches

Règles validées avec Florian le 7 décembre 2026. Exemple complet : `python3 scripts/notes_etat.py --demo` (Mshiris).
Les briques HTML sont dans `scripts/notes_etat.py`.

## Pourquoi

Une note d'état ne doit pas peindre le pays d'après sa seule situation du moment. Une guerre change tout de suite le budget, mais ne transforme pas un grand-duché marchand en autocratie militaire. **La politique change lentement en réponse à la situation ; l'économie change brutalement, presque tout de suite.** La note sépare donc ce qui dure de ce qui bouge.

## Les 4 couches

| Couche | Rythme | Contenu | Sections de la note |
|---|---|---|---|
| Structure | Décennies | Ce qu'est le pays hors de la situation du moment : régime, lois de fond, société, vocation économique | En-tête (sauf le statut), Vue d'ensemble, Gouvernement et lois, Population et société, Économie |
| Dynamique politique | Années | Rapport de force entre les groupes, et son sens d'évolution | Scène politique |
| Conjoncture | Mois | Situation présente, chiffrée | Finances, Forces armées, Diplomatie, Atouts et fragilités, Climat |
| Événements | Immédiat | Ce qui se passe maintenant | Statut de l'en-tête, encart Événements en cours |

- Les titres des couches **n'apparaissent pas** dans la note : seuls les bandeaux de section (h3) s'affichent, en texte simple, sans émoji. L'ordre des sections suit les couches comme dans l'exemple.
- Pas de date en tête de la Conjoncture : la seule date est la légende de l'en-tête (« Situation en <année> · chiffres lus sur la carte du <date> »).

## Règle d'inertie (la plus importante)

Quand un événement survient ou que la carte change :

1. **Événements** et **Conjoncture** : mis à jour tout de suite (chiffres, relations, climat, encart).
2. **Dynamique politique** : on ne bouscule pas les poids. Le mouvement se lit d'abord dans la colonne **Tendance**. Les poids glissent de quelques points par mise à jour, plus si la situation dure ou si le choc est massif. Une guerre récente ne fait pas d'un groupe Armée une force dominante : il faut qu'elle dure.
3. **Structure** : ne change que si la situation s'est **installée** (seuil qualitatif : crise devenue permanente, régime renversé, loi refondue, vocation économique réellement transformée), et **seulement avec l'accord explicite de Florian**. Propose le changement, n'écris pas.

## Chiffres vivants

Les chiffres qui bougent (recettes, trésor, part militaire, effectifs, rangs) s'écrivent **une seule fois, dans la Conjoncture**. La Structure les évite (« économie d'exportation à crédit », pas « 63 % des dépenses à l'armée »). Un même chiffre ne doit jamais apparaître deux fois avec deux valeurs. Ils viennent de la carte (`fmg_extract.py`, `fmg_info.py`, ou le connecteur), jamais inventés.

## Échelle de tendance

| Symbole | Sens |
|---|---|
| ↑++ / ↓++ | montée / baisse extrêmement rapide |
| ↑+ / ↓+ | montée / baisse rapide |
| ↑ / ↓ | montée / baisse |
| ↑− / ↓− | montée / baisse lente |
| → | stable |

## Section par section

### En-tête (Structure, sauf Statut)
Régime, souverain, gouvernement, capitale, population et nombre de villes, culture et religion dominantes, rang de puissance (badge + rang + indice), statut (badge rouge « En guerre » seulement en cas d'alerte). « Gouvernement » dit qui gouverne **de fait** ; chaque acteur cité doit se retrouver dans la scène politique.

### Vue d'ensemble (Structure)
Une description, même sommaire, du pays **dans sa globalité**, pas de sa situation immédiate. Elle rend explicite ce qui fait fonctionner le pays (ex. « l'économie est tournée vers le commerce »). Pas de guerre en cours sauf si elle est devenue structurelle. Pas de paragraphe d'introduction qui la répète.

### Gouvernement et lois (Structure)
Tableau `Domaine | Régime en vigueur | Conséquence concrète`. Une phrase courte au-dessus suffit.
- Ne garder que les lois qui disent quelque chose du pays. Ne pas renommer les domaines.
- **Droit du travail** ou ligne sectorielle : seulement si la loi protège ou restreint un secteur. Sinon, le secteur va dans Économie.
- **Recrutement militaire** : le régime permanent (armée de métier, conscription, milice…). Une levée en cours va dans Forces armées.
- **Religion** : seulement si elle est une composante des lois, et dire son niveau (laïcité, religion d'État exclusive ou tolérante, application stricte ou souple).
- **Pouvoir législatif** : qui fait les lois et comment ses membres sont choisis (nommés, héréditaires, élus).

### Scène politique (Dynamique politique)
Inspirée des groupes d'intérêt de Victoria 3. Un groupe **présent n'est pas forcément au gouvernement** : la colonne Position le dit.
- Colonnes : `Groupe | Orientation | Poids politique | Tendance | Position`. Poids en % (total 100), triés du plus fort au plus faible, avec une barre.
- Un groupe se définit par un **milieu socio-économique** (planteurs, négociants, clergé, armée) **ou par une idée** (protectorat, indépendance). Un groupe idéologique porte, sous son nom, la mention **Idéologique** surlignée en jaune (`ideologique()`). Son orientation peut nommer ceux qui le portent (« Banquiers et créanciers : … »).
- L'orientation dit **ce que le groupe veut concrètement**, avec assez de détail pour comprendre ses choix (une ligne à une ligne et demie).
- Positions : au pouvoir ou allié du gouvernement (vert), opposition légale (orange), opposition réprimée (rouge), tolérée sans pouvoir (gris). La légende sous le tableau rappelle pastilles et tendance (`legende_scene()`).

### Population et société (Structure)
Phrase de synthèse, puis les tableaux Culture et Religion (`Nom | Part du territoire | Statut`), séparés par un petit espace. Garder cette forme de tableau.

### Économie (Structure)
Trois lignes en gras : **Orientation**, **Secteurs clés**, **Atout durable**. Pas de graphique de production.

### Finances (Conjoncture)
Une phrase qui résume la situation, puis un tableau d'indicateurs (recettes et rang, trésor et rang, corruption, impôts, dette et créanciers), puis le tableau des **dépenses triées par importance** avec la part en barre.

### Forces armées (Conjoncture)
Effectif total et sa part de la population, rang mondial, régiments, formations navales, part des dépenses ; une phrase sur l'emploi actuel. Distinguer le régime permanent (dans les lois) de la levée en cours (ici).

### Diplomatie (Conjoncture)
Tableau `Relation | États | Mesure commerciale`, avec une pastille de couleur par relation.

### Atouts et fragilités (Conjoncture)
Tableau à deux colonnes `Atouts | Fragilités`. Garder cette forme.

### Climat (Conjoncture)
Une phrase : l'humeur du pays et sa cause.

### Événements en cours (Événements)
Encart en fin de note, liens relatifs vers les fichiers du dossier du monde (`evenements/…md`). La note cite, le fichier raconte.

## Ce qui ne va jamais dans une note d'état

- Les mécaniques du skill : couches, règle d'inertie, sources, méthode de calcul, règles de rédaction.
- Les marques de travail (« à valider », « à vérifier »), les questions ouvertes : elles vont dans la conversation.
- Un chiffre que la carte ne donne pas.

## Ancienne note (avant ce modèle)

La première fois qu'on touche à une note d'état écrite avec l'ancien plan, on la **reprend entièrement** selon ce modèle (exception à la règle « enrichis » de la méthode d'édition). On garde son contenu juste, on le range par couche, on retire ce qui n'était que conjoncturel des sections de Structure. Montre l'aperçu à Florian avant d'écrire.

## Mise à jour après une modification de la carte (`azgaars-maj`)

- Conjoncture et Événements : à rafraîchir directement.
- Dynamique politique : proposer de nouvelles tendances, et un glissement de poids si la situation dure.
- Structure : jamais en automatique ; seulement une proposition, que Florian accepte ou non.

## Depuis le moteur (gmworlds, Azgaars 1.11)

Si le moteur gmworlds a écrit un dossier `moteur/` à côté de la carte, la note d'État se construit depuis sa fiche `moteur/etats/<id>-<slug>.json` avec `scripts/notes_depuis_moteur.py` (mêmes briques que `notes_etat.py`, même plan en 4 couches).

- **Condition** (contrat gmworlds) : `moteur/index.json` existe, son format est `gmworlds-index/1.x` et son empreinte égale celle de la carte ouverte. `--verifier` le dit (code 0 utilisable, 3 pas de moteur, 4 inutilisable).
- **Pas de `moteur/`** : méthode habituelle de ce document, sans rien signaler.
- **Inutilisable** : dis pourquoi, propose d'actualiser le moteur (plugin gmworlds) ; ne remplace aucune note sans l'accord de Florian.
- **Contenu** : le moteur décide (régime, lois, scène, chiffres). Azgaars ne change pas la fiche ; une correction de Florian passe par le moteur (`corrections.json`).
- **Apports du moteur** affichés en plus du modèle : strates sociales (Population et société), sections Culture et Personnages, doctrine (Forces armées), attitude entre parenthèses (Diplomatie).
- **Partis et mouvements** (fiche 1.2, Azgaars 1.14) : sous la scène politique, un tableau d'approbation des groupes (niveau d'influence, approbation, pourquoi), puis les encadrés « Partis » (mode, élections, partis et leurs groupes) et « Mouvements politiques » (radicalisme, tendance, demandes en lois, pressions sur les groupes). Noms seulement : ni poids, ni soutien en %. Sections absentes (fiche 1.1) : rien n'est affiché, la note est inchangée.
- **Entrées inconnues d'Azgaars** (loi d'un domaine ajouté par une extension, section nouvelle, champ `autres`) : affichées quand même, de façon générique (libellé + valeur), jamais ignorées. Le libellé d'un domaine de loi vient de `moteur/profil.json` puis `moteur/extensions/*.json`.
- **Note déjà écrite** : jamais remplacée sans l'accord de Florian ; montre l'aperçu et signale ce que la fiche contredit.
