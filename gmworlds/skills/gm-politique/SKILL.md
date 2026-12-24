---
name: gm-politique
description: "Décide la politique d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : identité, régime, souverain, gouvernement de fait, pouvoir législatif, lois (religion, suffrage, presse, commerce…), puis la scène politique (groupes d'intérêt : orientation, poids sur 100, tendance, au pouvoir ou dans l'opposition). Écrit les sections identite, politique et scene de moteur/etats/{id}-{slug}.json. Déclencher pour /gm-politique (ex gmworlds-politique), « quel régime pour tel État ? », « choisis les lois de Mshiris », « scène politique », « groupes d'intérêt », « qui gouverne vraiment ? », « génère la politique de la fiche », domaine politique ou scène de gmworlds. Écrire la note HTML ou renommer l'État dans la carte → Azgaars ; tirer un événement politique → jdr:jdr-worlds ; faire parler un ministre → jdr:jdr-caractere."
---

# gmworlds — politique et scène politique d'un État

Deux passages dans l'ordre de calcul : **politique** (ordre 10 : sections `identite`, `politique`) au début, **scène** (ordre 70 : section `scene`) après société, économie, militaire et diplomatie.

Outils : `scripts/` (Python ≥ 3.10, bibliothèque standard), lancés depuis le dossier du skill ; `python` sous Windows ; chemins entre guillemets. Lire d'abord `references/jugement.md` (méthode commune, entrées, sortie).

## 1. Politique (identité, régime, lois)

**Faits utiles** : `forme`, `formeFMG`, `typeFMG`, `nomComplet`, urbanisation, `industrie`, cultures et religions (classes), `diplomatie` (Suzerain / Vassal), `guerres`, `stabiliteEstimee`, `finances` (taxes, corruption).

1. **Identité** : `--squelette` donne tout (nom, forme, capitale, population, villes, culture et religion dominantes). N'y ajouter que ce que la carte ne dit pas et qui ne la contredit pas (rien, en général).
2. **Régime** : partir de la `forme` FMG (Grand-Duché → monarchie ; Sérénissime République → république d'oligarques ; Protectorat ou statut Vassal → `protectorat`) puis choisir dans `profil.regimes` celui dont les `conditions` sont remplies. Le libellé `regime` peut préciser (« Grand-duché constitutionnel ») ; `regimeId` reste l'id du profil.
3. **Souverain et gouvernement de fait** : titre selon la forme et le `vocabulaire` ; nom tiré de la culture dominante. `gouvernement` dit qui gouverne **réellement** (le souverain, un chef de cabinet, un conseil de patriciens, une junte, le résident du protecteur).
4. **Qui décide les lois** (le lecteur doit le comprendre sans connaître l'époque) :
   - `legislatif` : l'organe principal parmi `legislatifs` du régime (`id`), son nom local (`organe`), sa `designation` et son `role` dans les lois (propose, vote, ratifie, enregistre…). La définition générique est dans `profil.legislatifs` (`nature`, `composition`, `designation`, `role`) : l'adapter au pays.
   - `organes` : **tous** les organes qui pèsent sur les lois, y compris le souverain, un cabinet, une seconde chambre, une cour qui enregistre, le représentant d'un protecteur. Pour chacun : `nom` local, `nature` (ce que c'est, en mots simples), `composition` (qui y siège), `designation` (comment on y entre), `role` (ce qu'il fait des lois). Deux à cinq organes.
   - `processusLegislatif` : deux ou trois phrases, du projet à la promulgation, en disant **qui a le dernier mot** et qui peut bloquer.
   - `glossaire` : chaque terme peu connu de la fiche (« résident général », « cens », « diète »…), avec une définition d'une phrase ; partir de `profil.glossaire`.
5. **Lois** : une entrée par domaine de `profil.lois` (`domaine`, `option` = id de l'option, `regime` = libellé lisible, `consequence` = effet concret sur ce pays en une phrase). Partir des `loisTypiques` du régime, puis ajuster aux faits ; `consequence` peut tenir en deux phrases (effet concret, puis qui y gagne ou y perd) :
   - religion : religion unanime → religion d'État ; religion `relative` ou minorités ≥ 10 % → tolérance ou pluralisme ;
   - statut des cultures : minorité ≥ 10 % → choix explicite (tolérance, exclusion…), c'est une source de tension ;
   - fiscalité : refléter `taxeVentes` et `capitation` (capitation élevée → impôt par tête) ;
   - commerce : embargos et droits majorés de la carte → protectionnisme ou mercantilisme ; aucun → libre-échange possible ;
   - colonies : Suzerain d'un protectorat → `protectorats` ;
   - guerre en cours → presse plutôt surveillée.

**Sortie** (domaine `politique`) :

```json
{
  "identite": {},
  "politique": {
    "regime": "…", "regimeId": "<id du profil>", "souverain": "…", "gouvernement": "…",
    "legislatif": {"organe": "…", "id": "<id>", "designation": "…", "role": "…"},
    "organes": [{"id": "<id>", "nom": "…", "nature": "…", "composition": "…", "designation": "…", "role": "…"}],
    "processusLegislatif": "…",
    "glossaire": [{"terme": "…", "definition": "…"}],
    "lois": [{"domaine": "suffrage", "option": "censitaire", "regime": "Suffrage censitaire", "consequence": "…"}]
  }
}
```

## 2. Scène politique (groupes d'intérêt)

À faire **après** société, économie, militaire et diplomatie : la scène reflète ces sections.

1. **Nombre de groupes** : il dépend de la taille de l'État et du profil, jamais d'une liste fixe. Le lire avec `gmw_section.py "<moteur>" <ETAT> scene --reperes` (`groupesMin` à `groupesMax`, paliers de `regles.json` › `richesse`, ajustés par le profil). Un État peuplé a une scène plus fragmentée : plusieurs factions d'un même milieu sont permises (même `id`, `nom` différent, ex. « Armateurs » et « Banquiers » pour `bourgeoisie`). Hors repères : avertissement V16.
2. **Candidats** : `profil.groupes` dont les `conditions` sont remplies (urbanisation, secteurs, ports, minorités). Prendre les milieux réellement présents (strates de la société, secteurs clés, armée si elle pèse, clergé si religion d'État, minorités ≥ 5 %, régions) et au moins un groupe idéologique (minorité → nationalistes ; Vassal ou dette → partisans d'un protectorat ; villes et presse → libéraux ; guerre → parti de la paix ou revanchards).
3. **Poids** (entiers, **total 100**, décimal permis pour un groupe infime) : suivre la réalité de la carte et des sections amont (pays rural → propriétaires terriens lourds ; armée ≥ 50 % des dépenses → armée ≥ 15 ; régime autoritaire → opposition faible). Aucun groupe à 0.
4. **Position** : `pouvoir`, `opposition`, `toleree` ou `reprimee` ; **au moins un groupe au pouvoir**, cohérent avec `gouvernement` et le législatif. `libellePosition` : texte local (« Au pouvoir », « Opposition légale », « Clandestin »).
5. **Orientation** : ce que le groupe veut ici et maintenant, en une phrase concrète liée aux faits (guerre, dette, minorité, commerce). **Tendance** : qui monte et qui baisse à cet instant (guerre → armée `↑` ; déficit lourd (solde < −10 % des recettes) → créanciers `↑`).
6. **Niveau et approbation (fiche 1.2)** : `niveau` = niveau d'influence du poids (dominant ≥ 40, puissant 20-39, influent 5-19, marginal 1-4, infime < 1 ; lisible dans `--reperes`), cohérent avec `poids` (V05) ; depuis 0.15.0 le script `gmw_section.py` l'écrit lui-même d'après le poids (inutile de le saisir) et V26 le contrôle ; un groupe **infime** peut avoir un poids décimal (0,5) et sa tendance ↑ dit ce qui le ferait monter (crise, loi, défaite). Le total vise 100 : tolérance de 0,5 plus 1 point par groupe infime, au plus 5. `approbation` : un des sept noms **radical, hostile, mécontent, neutre, satisfait, favorable, loyal** (sans chiffre), choisi en comparant les lois en vigueur aux `revendications` du groupe, en tenant compte de sa position (un groupe au pouvoir tend vers neutre ou satisfait, sauf défaite ou dette) et de sa tendance ; `raison` : une phrase (la loi ou le fait). Le poids des groupes radicaux, hostiles ou mécontents nourrit le radicalisme des mouvements (`gm-partis`). V25 : un groupe radical au pouvoir doit figurer dans la synthèse.
7. Les **partis** (regroupement de groupes) et les **mouvements** ne s'écrivent pas ici : ils viennent après, avec `gm-partis`.
8. `nom` peut être local (« Cour du grand-duc ») ; `id` = id du profil ; `porteurs` : qui l'incarne (familles, corporations, officiers) ; `chef` : sa figure de proue (nom tiré de la culture) ; `leviers` : ses moyens d'action (sièges, crédit, armes, chaires, rue) ; `revendications` : deux ou trois demandes concrètes.

**Sortie** (domaine `scene`) :

```json
{"scene": {"groupes": [
  {"id": "armee", "nom": "…", "type": "milieu", "porteurs": "…", "orientation": "…",
   "chef": "…", "leviers": "…", "revendications": ["…", "…"],
   "poids": 20, "tendance": "↑", "position": "pouvoir", "libellePosition": "Au pouvoir"}
]}}
```

## 3. Écrire

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> politique --squelette
python3 scripts/gmw_section.py "<moteur>" <ETAT> politique --entree decision.json
python3 scripts/gmw_section.py "<moteur>" <ETAT> scene --entree scene.json
```

Contrôles du script : schéma, poids = 100 à la tolérance près et niveau cohérent (V05), un groupe au pouvoir (V06), ids connus du profil (V11, avertissement), nombre de groupes selon la taille (V16), qui décide les lois (V18). Erreur = rien n'est écrit.
