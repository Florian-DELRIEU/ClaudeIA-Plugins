---
name: gm-economie
description: "Décide l'économie d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : orientation économique, secteurs clés (agriculture, mines, commerce maritime, banque…) avec tendance, atout durable, et la section finances (recettes, solde, rangs, corruption, taxes, dépenses triées) remplie avec les chiffres de la carte. Écrit les sections economie et finances de moteur/etats/{id}-{slug}.json. Déclencher pour /gm-economie (ex gmworlds-economie), « de quoi vit tel État ? », « secteurs clés », « orientation économique », « atout durable », « finances de la fiche », domaine économie de gmworlds. Expliquer ou modifier l'économie FMG de la carte (taxes, budget, embargos, prix des biens) → azgaars-economie ; tirer un événement économique → jdr:jdr-worlds."
---

# gmworlds — économie et finances d'un État

Domaine `economie` (ordre 20) : sections `economie` (Structure, jugement) et `finances` (Conjoncture, carte + règle). Dépend des faits et de `politique.lois`.

Outils : `scripts/` (Python ≥ 3.10), lancés depuis le dossier du skill ; `python` sous Windows. Lire d'abord `references/jugement.md`.

## Faits utiles

`biomes`, `ports`, `typeFMG`, urbanisation, `industrie`, `villes`, `finances` (recettes, rang, solde, corruption, taxe sur les ventes, capitation, droit de marché, dépenses, commerce et embargos), `guerres`, et les lois déjà écrites (fiscalité, commerce, travail, colonies).

## Méthode

1. **Finances** : ne rien décider. `--squelette` donne tous les chiffres ; passer `"finances": {}` (le script les remplit, triés). `dette` seulement si un **lore** de Florian l'établit (`{"texte": …, "source": "lore"}`) : jamais déduite du solde.
   - **Sens du `solde`** : revenu net d'une **période type** (le « trésor » de FMG : recettes − dépenses − corruption), pas une réserve. Négatif = déficit sur la période ; un solde faible ou négatif ne veut **pas** dire que le pays est au bord de la ruine. Le lire rapporté aux recettes (seuils de `references/jugement.md`) et l'écrire ainsi dans les textes : « déficit de 16,51 par période, 12 % des recettes : lourd », jamais « ruiné ». Économie non calculée dans la carte : la section reste sans chiffres (renvoyer à FMG, Tools → Regenerate → Economy).
2. **Secteurs clés** : 3 à 6 secteurs de `profil.secteurs` (davantage pour un grand État), chacun justifié par un fait :
   - biomes forestiers ou tropicaux → agriculture ou cultures de rente, bois ;
   - ports nombreux ou `typeFMG` Naval → commerce maritime ;
   - `industrie` ≥ 0,5 et urbanisation ≥ 15 % → textile ou industrie lourde ;
   - recettes au premier rang et villes nombreuses → banque ;
   - relief, biomes froids ou arides → mines.
   `note` : une ou deux phrases concrètes (où, quoi, pour qui) ; `acteurs` : qui tient le secteur (familles, compagnies, temples, l'État) ; `tendance` selon la conjoncture (guerre et embargos → commerce `↓` ; armement → industrie `↑`).
3. **Orientation** : une phrase qui dit le modèle (agrarienne et exportatrice, marchande et maritime, industrielle protégée…), cohérente avec les lois de commerce et de fiscalité.
4. **Atout durable** : ce qui reste un avantage même en crise (un port en eau profonde, des terres riches, le crédit de ses banquiers…), tiré d'un fait de la carte.
5. **Détails** : `ressources` (liste tirée des biomes, ports et villes), `echanges` (ce qui entre et sort, avec quels partenaires de la diplomatie, et les embargos ou droits majorés subis ou imposés), `infrastructures` (routes, ports, voies, ateliers : état et manques).
6. Pour les fragilités (déficit lourd, c'est-à-dire solde < −10 % des recettes, corruption élevée, armée qui absorbe le budget) : les noter dans `note` d'un secteur ou laisser la synthèse les reprendre ; ne pas inventer de chiffre.

## Sortie (domaine `economie`)

```json
{
  "economie": {
    "orientation": "…",
    "secteurs": [{"id": "agriculture", "nom": "Agriculture", "note": "…", "acteurs": "…", "tendance": "→"}],
    "atoutDurable": "…",
    "ressources": ["…"], "echanges": "…", "infrastructures": "…"
  },
  "finances": {}
}
```

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> economie --squelette
python3 scripts/gmw_section.py "<moteur>" <ETAT> economie --entree decision.json
```

Contrôles : chiffres = carte (V03), chiffre absent reste absent (V04), dépenses triées (V07), secteurs connus du profil (V11). Erreur = rien n'est écrit.
