---
name: gmworlds-politique
description: "Décide la politique d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : identité, régime, souverain, gouvernement de fait, pouvoir législatif, lois (religion, suffrage, presse, commerce…), puis la scène politique (groupes d'intérêt : orientation, poids sur 100, tendance, au pouvoir ou dans l'opposition). Écrit les sections identite, politique et scene de moteur/etats/<id>-<slug>.json. Déclencher pour « quel régime pour tel État ? », « choisis les lois de Mshiris », « scène politique », « groupes d'intérêt », « qui gouverne vraiment ? », « génère la politique de la fiche », domaine politique ou scène de gmworlds. Écrire la note HTML ou renommer l'État dans la carte → Azgaars ; tirer un événement politique → jdr:gm-worlds ; faire parler un ministre → jdr:gm-caractere."
---

# gmworlds — politique et scène politique d'un État

Deux passages dans l'ordre de calcul : **politique** (ordre 10 : sections `identite`, `politique`) au début, **scène** (ordre 70 : section `scene`) après société, économie, militaire et diplomatie.

Outils : `scripts/` (Python ≥ 3.10, bibliothèque standard), lancés depuis le dossier du skill ; `python` sous Windows ; chemins entre guillemets. Lire d'abord `references/jugement.md` (méthode commune, entrées, sortie).

## 1. Politique (identité, régime, lois)

**Faits utiles** : `forme`, `formeFMG`, `typeFMG`, `nomComplet`, urbanisation, `industrie`, cultures et religions (classes), `diplomatie` (Suzerain / Vassal), `guerres`, `stabiliteEstimee`, `finances` (taxes, corruption).

1. **Identité** : `--squelette` donne tout (nom, forme, capitale, population, villes, culture et religion dominantes). N'y ajouter que ce que la carte ne dit pas et qui ne la contredit pas (rien, en général).
2. **Régime** : partir de la `forme` FMG (Grand-Duché → monarchie ; Sérénissime République → république d'oligarques ; Protectorat ou statut Vassal → `protectorat`) puis choisir dans `profil.regimes` celui dont les `conditions` sont remplies. Le libellé `regime` peut préciser (« Grand-duché constitutionnel ») ; `regimeId` reste l'id du profil.
3. **Souverain et gouvernement de fait** : titre selon la forme et le `vocabulaire` ; nom tiré de la culture dominante. `gouvernement` dit qui gouverne **réellement** (le souverain, un chef de cabinet, un conseil de patriciens, une junte, le résident du protecteur).
4. **Législatif** : un organe parmi `legislatifs` du régime choisi (`id`), avec son nom local (`organe`) et sa `designation` (élu au suffrage censitaire, nommé…).
5. **Lois** : une entrée par domaine de `profil.lois` (`domaine`, `option` = id de l'option, `regime` = libellé lisible, `consequence` = effet concret sur ce pays en une phrase). Partir des `loisTypiques` du régime, puis ajuster aux faits :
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
    "legislatif": {"organe": "…", "id": "<id>", "designation": "…"},
    "lois": [{"domaine": "suffrage", "option": "censitaire", "regime": "Suffrage censitaire", "consequence": "…"}]
  }
}
```

## 2. Scène politique (groupes d'intérêt)

À faire **après** société, économie, militaire et diplomatie : la scène reflète ces sections.

1. **Candidats** : `profil.groupes` dont les `conditions` sont remplies (urbanisation, secteurs). Garder 4 à 7 groupes : les milieux réellement présents (strates de la société, secteurs clés, armée si elle pèse, clergé si religion d'État) et 1 à 3 groupes idéologiques (minorité → nationalistes ; Vassal ou dette → partisans d'un protectorat ; villes et presse → libéraux).
2. **Poids** (entiers, **total 100**) : suivre la réalité de la carte et des sections amont (pays rural → propriétaires terriens lourds ; armée ≥ 50 % des dépenses → armée ≥ 15 ; régime autoritaire → opposition faible). Aucun groupe à 0.
3. **Position** : `pouvoir`, `opposition`, `toleree` ou `reprimee` ; **au moins un groupe au pouvoir**, cohérent avec `gouvernement` et le législatif. `libellePosition` : texte local (« Au pouvoir », « Opposition légale », « Clandestin »).
4. **Orientation** : ce que le groupe veut ici et maintenant, en une phrase concrète liée aux faits (guerre, dette, minorité, commerce). **Tendance** : qui monte et qui baisse à cet instant (guerre → armée `↑` ; déficit lourd (solde < −10 % des recettes) → créanciers `↑`).
5. `nom` peut être local (« Cour du grand-duc ») ; `id` = id du profil ; `porteurs` : qui l'incarne (familles, corporations, officiers).

**Sortie** (domaine `scene`) :

```json
{"scene": {"groupes": [
  {"id": "armee", "nom": "…", "type": "milieu", "porteurs": "…", "orientation": "…",
   "poids": 20, "tendance": "↑", "position": "pouvoir", "libellePosition": "Au pouvoir"}
]}}
```

## 3. Écrire

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> politique --squelette
python3 scripts/gmw_section.py "<moteur>" <ETAT> politique --entree decision.json
python3 scripts/gmw_section.py "<moteur>" <ETAT> scene --entree scene.json
```

Contrôles du script : schéma, poids = 100 (V05), un groupe au pouvoir (V06), ids connus du profil (V11, avertissement). Erreur = rien n'est écrit.
