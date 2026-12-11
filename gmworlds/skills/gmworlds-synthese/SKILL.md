---
name: gmworlds-synthese
description: "Rédige la synthèse d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : rang et catégorie de puissance (tirés de la carte), atouts, fragilités, climat politique (humeur, cause, tendance), statut de guerre ou de paix, et événements en cours seulement s'ils viennent du lore. Écrit les sections synthese et evenements de moteur/etats/<id>-<slug>.json, en dernier, à partir de toutes les autres sections. Déclencher pour « bilan de tel État », « atouts et fragilités », « climat politique », « rang de puissance », « résume la fiche », domaine synthèse de gmworlds. Tirer un événement → jdr:gm-worlds ; écrire la note HTML → azgaars-note ; classer les États par puissance → gmw_faits.py --resume."
---

# gmworlds — synthèse d'un État

Domaine `synthese` (ordre 90, le dernier) : sections `synthese` (Conjoncture, règle + jugement) et `evenements` (Événements, lore). Dépend de toutes les autres sections.

Outils : `scripts/` (Python ≥ 3.10), lancés depuis le dossier du skill ; `python` sous Windows. Lire d'abord `references/jugement.md`.

## Entrées

Toute la fiche déjà écrite, `faits.json` (puissance, statut, guerres, stabilité estimée), l'échelle `climat` du profil (ex. Serein, Calme, Tendu, Agité, Explosif).

## Méthode

1. **Puissance et statut** : ne rien décider. Le script remplit catégorie, rang, sur, indice et `statut` (`en-guerre` ou `en-paix`) depuis la carte.
2. **Atouts** : 2 à 4 phrases courtes, chacune **reprise d'une section** (atout durable de l'économie, flotte, homogénéité, alliances, recettes au premier rang…). Rien de nouveau.
3. **Fragilités** : 2 à 4 phrases courtes, chacune liée à un fait ou une section (déficit lourd, c'est-à-dire solde < −10 % des recettes — le solde est un revenu net par période, pas une réserve : jamais « ruiné » sur lui seul —, corruption, minorité au statut contesté, armée qui absorbe le budget, guerre sur plusieurs fronts, dépendance à un protecteur).
4. **Climat** : `humeur` = un niveau de l'échelle `climat` du profil ; partir de `stabiliteEstimee` (< 0,3 → Tendu ou pire ; > 0,6 → Calme ou Serein), corrigé par la guerre et la scène (opposition lourde et montante → un cran de plus). `cause` : la raison principale en une phrase ; `tendance`.
5. **Événements** : seulement depuis le **lore** de Florian (fichiers `evenements/*.md` à côté de la carte). En création sans lore : ne pas écrire la section `evenements`. Jamais d'événement inventé (tirer un événement relève de `jdr:gm-worlds`).
6. Cohérence : la synthèse ne contredit aucune section ; si une incohérence apparaît, la signaler à Florian plutôt que la masquer.

## Sortie (domaine `synthese`)

```json
{"synthese": {
  "atouts": ["…"], "fragilites": ["…"],
  "climat": {"humeur": "Tendu", "cause": "…", "tendance": "↓"}
}}
```

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> synthese --squelette
python3 scripts/gmw_section.py "<moteur>" <ETAT> synthese --entree decision.json
```

Contrôles : puissance = carte (V03), statut = carte (V08). Erreur = rien n'est écrit. Une fois la synthèse écrite, contrôler tout le dossier : `python3 scripts/gmw_verifier.py "<moteur>"`.
