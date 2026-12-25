# Format de `chronique.xml` (format 3)

Différences avec le format 2 :
- `<sources>` est dans l'annexe `chronique-sources.xml`, `<etats>` dans `chronique-fiches.xml` (`<annexe><element id><sources|etats/></element></annexe>`, même `id` que l'événement ou le pion). Les scripts les remettent en place à la lecture (`lire_chronique`).
- Chaque `<evenement>` a `nature` (mort, a_terre, blessure, combat, raid, crise, arrivee, depart, capture, relation, conversation, social, quete, recherche, palier, lettre, message, recit, technique), `importance` (3 majeur, 2 notable, 1 décor) et `<resume>` (phrase en français). Ses `<pion>` ont `role` et `sexe`.
- `nature`, `importance`, `resume`, `role`, `sexe` sont recalculés à chaque extraction ; `titre` et `texte` gardent l'original.
- L'`annuaire` a `genre`.

## `evenements.csv`

Séparateur `;`, UTF-8 avec BOM. Colonnes : `tri` (date triable), `date`, `heure`, `nature`, `importance`, `resume`, `texte`, `personnages`, `roles`, `masque`, `titre_origine`, `source`, `type_interne`, `id`, `tick`. Toutes les entrées y sont. `masque` vide = présente dans les fichiers lisibles ; sinon : bruit technique, doublon probable, hors récit, début de conversation, sans personnage de la colonie, redite d'une ligne de combat.

## Structure

```xml
<chroniqueRimWorld format="2" partie="eaef07906444" colonie="Avant poste PO-803">
  <extractions>   <!-- une ligne par passage du script -->
    <extraction numero="1" date="2026-12-21 16:25" sauvegarde="Technopelle 2.rws"
                ticksJeu="1108929" dateJeu="5 Jugust 5500, 5h" versionJeu="1.7.5041 rev1065"
                nouveauxEvenements="782"/>
  </extractions>
  <globales>
    <vaisseau>…</vaisseau>                     <!-- dernier vaisseau gravitationnel -->
    <lieux><lieu classe def nom tuile/></lieux>  <!-- colonies, avant-postes du joueur -->
    <colonyHistory lastEra wealthReached peakWealth peakPopulation/>
    <ideologies><ideologie id nom membre culture principale>
        <description/><memes/><preceptes/></ideologie></ideologies>
    <ideologieRimLore>…</ideologieRimLore>     <!-- même idéologie, en noms français -->
    <factions><faction id nom def relation bienveillance/></factions>
    <series><serie nom="Wealth_Total">valeurs séparées par des espaces</serie></series>
  </globales>
  <pions>          <!-- colons, morts, prisonniers, esclaves, animaux, proches -->
    <pion id court complet race type genre statut faction ageBio anneeNaissance xenotype ideologie lieu>
      <histoire enfance adulte/>
      <traits><trait def degre/></traits>
      <competences><competence def niveau passion/></competences>
      <relations><relation def avec nom lien depuisTick/></relations>
      <sante><etat>…</etat></sante>
      <etats>      <!-- historique des fiches -->
        <etat source="sauvegarde|rimlore" tick date empreinte partiel><donnees>…</donnees></etat>
      </etats>
    </pion>
  </pions>
  <annuaire><pion id court complet race factionNom vu/></annuaire>  <!-- tous les pions vus, pour les noms -->
  <evenements>
    <evenement id source categorie type tick|tickDeduit date dateTexte reconstruit doublonProbableDe narratif logID
               premiereExtraction derniereExtraction>
      <titre/> <texte/> <pions><pion id>nom</pion></pions> <complement source="…">…</complement>
      <info nom="…" source="…">…</info>
      <sources><source>…entrée d'origine…</source></sources>   <!-- si plusieurs sources -->
    </evenement>
  </evenements>
</chroniqueRimWorld>
```

## Sources (`source`)

| Source | Origine | Remarque |
|---|---|---|
| `rimlore` | événements RimLore | lettres, messages, récits, notes ; dates en français dans `dateTexte` |
| `rimlore-combat` | lignes de combat RimLore | phrases complètes ; clé `logID` |
| `colonyhistory` | Colony History (Cruesoe) | recherches, arrivées, décès, relations, paliers, ères |
| `jeu-lettre` / `jeu-message` / `jeu-dialogue` | archive du jeu | datées par le jeu |
| `jeu-recit` | récits du jeu (tales) | blessé, à terre, raid, colonie fondée… |
| `jeu-social` | journal social (playLog) | 150 entrées max dans le jeu ; s'accumulent ici |
| `jeu-combat` | journal de combat (battleLog) | `categorie="mort"` pour `Transition_Died` |
| `jeu-quete` | quêtes | apparition, acceptation |
| `rimstory` | RimStory (Continued) | grandes menaces, date en texte |

## Règles

- **Identifiants stables** : une relance sur la même sauvegarde ne crée rien. Une entrée disparue de la sauvegarde reste dans la chronique.
- **Fusion** : un fait prouvé identique entre sources n'a qu'une entrée. Preuves : même `logID` ; même récit (type, tick, personnages) ; même titre et même tick avec personnages et textes compatibles ; quête et sa lettre au même tick ; arrivée du même personnage à une heure près. L'entrée porte les attributs de la source prioritaire ; `complement` et `info` indiquent leur source ; `<sources>` garde les entrées d'origine, relues à l'extraction suivante.
- **`doublonProbableDe`** : même titre, mais preuve insuffisante (date absente ou textes trop différents). Rien n'est fusionné ; masqué de `chronique.md`.
- **`narratif`** (événements) : `hors-recit` = relation, décès ou arrivée d'un personnage jamais vu et sans témoin, absent de `chronique.md` ; `retour` = retour d'un colon déjà membre. Recalculé à chaque extraction.
- **`vu`** (annuaire) : `oui` ou `non` selon le jeu ; un personnage vu une fois le reste. Absent pour les entrées d'avant la 0.1.2.
- **`lien="arriere-plan"`** (relations d'un pion) : l'autre personnage n'a jamais été vu.
- **Ordre** : tick, puis cause avant conséquence (annonce, tir, impact, blessure, à terre, mort, suites, messages).
- **`info nom="position"`** (lettres) : case visée et carte, `(x, y, z), Map_<n>` ; `x` et `z` sont les coordonnées au sol.
- **Ticks** : toujours en ticks de partie (le compteur `TicksGame`). Les ticks absolus du jeu sont convertis en retirant `gameStartAbsTick`.
- **Dates** : `jour Quadrum année, heure` ; 60 000 ticks par jour, 15 jours par quadrum, 4 quadrums (Aprimay = avrimai, Jugust = juilloût, Septober, Decembary), année 5500 + ticks absolus / 3 600 000.
- **États des pions** : un état `sauvegarde` n'est ajouté que si la fiche a changé (empreinte). Les instantanés RimLore sont tous gardés.
- **Sauvegarde plus ancienne que la dernière extraction** : ses événements sont ajoutés, mais elle n'écrase pas les fiches des pions ni les données globales.

## Relevés de carte (`releves/releve_<ticks>.json.gz`)

Un fichier JSON compressé par sauvegarde, écrit par `comparer_cartes.py` :

- `partie`, `colonie`, `ticks`, `startAbs`, `date`, `fichier`
- `cartes` : numéro de carte → nom du lieu
- `batiments` : id → `def`, `carte`, `pos` [x, z], `pv`, `mat` (matériau), `pose` (tick de construction)
- `ranges` : bâtiments démontés et rangés, id → `def`, `pv`, `mat`
- `stocks` : carte → nombre d'objets posés par type
- `colons` : id → `nom`, `equipement` (id d'objet → type)

Un objet garde son id quand il est déplacé, rangé, remis en place ou donné : c'est ce qui permet de le suivre.

## Interactions sociales (`interactions.csv`)

Écrit par `interactions.py`. Séparateur `;`, UTF-8 avec BOM, trié par tick. Une ligne par interaction (s'y ajoutent `tri`, `role_de`, `role_a`) :

`date` · `type` (en français) · `de`, `faction_de` · `a`, `faction_a` · `texte` (seulement si un mod l'écrit) · `type_interne` · `id_de`, `id_a` · `log` · `tick` · `partie` · `vu_dans` (première sauvegarde où elle a été vue)

- `faction` vaut `colonie` pour les membres. C'est la faction au moment de la sauvegarde.
- Une interaction est unique par `log` + `tick` + `id_de`. Une ligne n'est jamais supprimée.
- Une conversation donne deux lignes : `début de conversation`, puis `conversation` avec le texte.
- `releves/couverture-sociale.json` : périodes connues [début, fin] en ticks. Un journal plein (150) ne prouve rien avant sa plus vieille entrée.
