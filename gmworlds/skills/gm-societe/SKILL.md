---
name: gm-societe
description: "Décide la société d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : synthèse sociale, strates (aristocratie, bourgeoisie, ouvriers, paysans… selon le profil d'époque) avec part et tendance, statut de chaque culture et religion (dominante, tolérée, persécutée…) avec leur part du territoire tirée de la carte. Écrit la section societe de moteur/etats/{id}-{slug}.json. Déclencher pour /gm-societe (ex gmworlds-societe), « structure sociale de tel État », « quelles strates ? », « statut des minorités », « place de la religion », domaine société de gmworlds. Lister les cultures ou religions de la carte → azgaars-lire ; les modifier dans la carte → azgaars-editer ; tirer un événement social → jdr:jdr-worlds."
---

# gmworlds — société d'un État

Domaine `societe` (ordre 30) : section `societe` (Structure, carte + jugement). Dépend des faits, de `politique.regime` et de `politique.lois`.

Outils : `scripts/` (Python ≥ 3.10), lancés depuis le dossier du skill ; `python` sous Windows. Lire d'abord `references/jugement.md`.

## Faits utiles

`population` (urbaine, rurale), `villes`, `cultures` et `religions` (part, classe), `industrie`, `stabiliteEstimee`, la politique écrite (régime, lois de religion, de citoyenneté, de suffrage, de travail, d'éducation) et l'économie si elle est déjà écrite.

## Méthode

1. **Cultures et religions** : `--squelette` donne toutes celles qui ne sont pas des traces (classe `dominante`, `unanime`, `relative`, `minorite`), avec leur part. Pour chacune, décider seulement le **statut** (texte court : « Dominante », « Religion d'État », « Tolérée », « Minorité surveillée », « Persécutée »…), **cohérent avec les lois** (religion d'État exclusive → les autres au mieux tolérées ; égalité culturelle → minorités « Égales en droit »). Ne pas omettre une minorité notable (V10). Le script remet les parts de la carte.
2. **Strates** : 4 à 7 strates (davantage pour un grand État) de `profil.strates`. `part` (fraction, total proche de 1) estimée depuis l'urbanisation : la part rurale fixe le poids des paysans ; urbains répartis entre bourgeoisie, classes moyennes et ouvriers selon l'`industrie` ; aristocratie ou élites de 1 à 5 %. Ces parts sont un **jugement** : dire dans `note` de la strate ce qui la caractérise ici (propriétaires de plantations, armateurs, ouvriers des arsenaux…). `tendance` : qui grossit (guerre → soldats et veuves ; industrie → ouvriers `↑`). `conditions` : vie, droits et charges de la strate (impôts, service, accès aux charges).
3. **Synthèse** : deux ou trois phrases. La forme de la société (rurale, marchande, cloisonnée…) et sa tension principale (minorité, fossé villes-campagnes, conscription, dette).
4. **Détails** : `urbanisation` (capitale, villes, part urbaine de la carte, exode ou repli) ; `tensions` : deux à cinq lignes de fracture, chacune appuyée sur un fait (minorité et sa part, religion tolérée, levées, embargos).

## Sortie (domaine `societe`)

```json
{"societe": {
  "synthese": "…",
  "strates": [{"id": "paysans", "nom": "Paysans", "part": 0.8, "tendance": "→", "note": "…", "conditions": "…"}],
  "urbanisation": "…", "tensions": ["…"],
  "cultures": [{"id": 6, "statut": "Dominante"}],
  "religions": [{"id": 16, "statut": "Religion d'État"}]
}}
```

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> societe --squelette
python3 scripts/gmw_section.py "<moteur>" <ETAT> societe --entree decision.json
```

Contrôles : parts = carte (V10, erreur), minorité notable présente (V10, avertissement), strates connues du profil (V11). Erreur = rien n'est écrit.
