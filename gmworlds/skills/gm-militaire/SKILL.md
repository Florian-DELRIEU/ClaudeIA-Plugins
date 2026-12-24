---
name: gm-militaire
description: "Décide l'appareil militaire d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : régime de recrutement (armée de métier, conscription, milice, levées… selon le profil d'époque), doctrine, emploi actuel des forces, et la section forces (effectif, part de la population, rang, régiments, formations navales, part des dépenses) remplie avec les chiffres de la carte. Écrit les sections militaire et forces de moteur/etats/{id}-{slug}.json. Déclencher pour /gm-militaire (ex gmworlds-militaire), « armée de tel État », « recrutement », « doctrine », « que font ses troupes ? », domaine militaire de gmworlds. Lever ou dissoudre un régiment dans la carte → azgaars-militaire ; simuler une bataille → azgaars-bataille ; tirer un événement militaire → jdr:jdr-worlds."
---

# gmworlds — militaire et forces d'un État

Domaine `militaire` (ordre 50) : sections `militaire` (Structure, jugement) et `forces` (Conjoncture, carte + règle). Dépend des faits, de `politique.regime` et `politique.lois`.

Outils : `scripts/` (Python ≥ 3.10), lancés depuis le dossier du skill ; `python` sous Windows. Lire d'abord `references/jugement.md`.

## Faits utiles

`forces` (effectif, part de la population, puissance, régiments, formations navales, alerte, part des dépenses, rang), `typeFMG`, `ports`, `guerres` et `statut`, `agressivite`, `diplomatie` (Suzerain / Vassal), le régime et les lois écrits, `profil.recrutement` et `technologie`.

## Méthode

1. **Forces** : ne rien décider sur les chiffres. `--squelette` les donne ; passer `"forces": {…}` avec seulement **`emploi`** : une phrase sur ce que font les troupes maintenant (front contre tel voisin, garnisons, protection des ports, maintien de l'ordre), tirée des guerres et de la diplomatie de la carte.
2. **Recrutement** (`recrutementId` du profil + libellé `recrutement`) :
   - part de la population ≥ 1,5 % ou guerre longue → conscription ;
   - petit effectif, finances solides → armée de métier ;
   - pays rural, régime aristocratique → levées ou milice ;
   - Suzerain avec protectorats → troupes coloniales en appoint ;
   - Vassal → forces réduites, encadrées par le protecteur.
   Respecter les `conditions` du profil et le régime (une république marchande paie volontiers des professionnels).
3. **Doctrine** : une ou deux phrases. Défensive ou offensive selon l'`agressivite` et le rang ; terre ou mer selon `typeFMG` et la part des formations navales ; niveau technique selon `technologie` (fusils rayés, vapeur, artillerie…). Pas d'unité ni de chiffre inventés.
4. **Détails** : `commandement` (qui commande, comment on devient officier, poids de la noblesse ou du parti), `equipement` (armement et arsenaux selon le profil et l'industrie), `marine` (usage des formations navales de la carte ; « aucune » si 0), `moral` (loyauté et discipline, selon la guerre, la stabilité et le recrutement), `menaces` (liste : adversaires et voisins de la carte que l'armée doit couvrir).

## Sortie (domaine `militaire`)

```json
{
  "militaire": {"recrutement": "…", "recrutementId": "<id du profil>", "doctrine": "…",
                "commandement": "…", "equipement": "…", "marine": "…", "moral": "…", "menaces": ["…"]},
  "forces": {"emploi": "…"}
}
```

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> militaire --squelette
python3 scripts/gmw_section.py "<moteur>" <ETAT> militaire --entree decision.json
```

Contrôles : chiffres = carte (V03, V04), recrutement connu du profil (V11). Erreur = rien n'est écrit.
