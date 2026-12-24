---
name: gm-synthese
description: "Rédige la synthèse d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : rang et catégorie de puissance (tirés de la carte), atouts, fragilités, climat politique (humeur, cause, tendance), statut de guerre ou de paix, et événements en cours seulement s'ils viennent du lore. Écrit les sections synthese et evenements de moteur/etats/{id}-{slug}.json, en dernier, à partir de toutes les autres sections. Déclencher pour /gm-synthese (ex gmworlds-synthese), « bilan de tel État », « atouts et fragilités », « climat politique », « rang de puissance », « résume la fiche », domaine synthèse de gmworlds. Tirer un événement → jdr:jdr-worlds ; écrire la note HTML → azgaars-note ; classer les États par puissance → gmw_faits.py --resume."
---

# gmworlds — synthèse d'un État

Domaine `synthese` (ordre 90, le dernier) : sections `synthese` (Conjoncture, règle + jugement) et `evenements` (Événements, lore). Dépend de toutes les autres sections.

Outils : `scripts/` (Python ≥ 3.10), lancés depuis le dossier du skill ; `python` sous Windows. Lire d'abord `references/jugement.md`.

## Entrées

Toute la fiche déjà écrite, `faits.json` (puissance, statut, guerres, stabilité estimée), l'échelle `climat` du profil (ex. Serein, Calme, Tendu, Agité, Explosif).

## Méthode

1. **Puissance et statut** : ne rien décider. Le script remplit catégorie, rang, sur, indice et `statut` (`en-guerre` ou `en-paix`) depuis la carte.
2. **Nombre** : `gmw_section.py "<moteur>" <ETAT> synthese --reperes` donne `atoutsMin` et `fragilitesMin` selon la taille de l'État (3 pour un petit État, jusqu'à 7 pour un État géant). En dessous : avertissement V17.
3. **Atouts** : une phrase chacun, de la forme « constat : fait de la carte qui l'appuie, conséquence », chacun **repris d'une section ou de `faits.json`** (rang des recettes, effectif, flotte, ports, homogénéité culturelle ou religieuse, alliés, industrie, capitale, atout durable, groupe au pouvoir solide). Couvrir plusieurs domaines (économie, armée, société, diplomatie, politique). Rien d'inventé.
4. **Fragilités** : même forme, chacune liée à un fait ou une section (déficit lourd, c'est-à-dire solde < −10 % des recettes — le solde est un revenu net par période, pas une réserve : jamais « ruiné » sur lui seul —, rang du solde, corruption et montant détourné, part de l'armée dans les dépenses, minorité au statut contesté, stabilité estimée, guerres et adversaires nommés, dépendance à un protecteur, groupe réprimé qui monte, embargos subis). Couvrir plusieurs domaines.
5. **Climat** : `humeur` = un niveau de l'échelle `climat` du profil ; partir de `stabiliteEstimee` (< 0,3 → Tendu ou pire ; > 0,6 → Calme ou Serein), corrigé par la guerre et la scène (opposition lourde et montante → un cran de plus) et par les mouvements (un mouvement `protestataire` ou `emeutier` → un cran de plus).
   **Mouvements dangereux** : tout mouvement `protestataire` ou `emeutier` de `mouvements` doit apparaître (par son nom) dans une fragilité, un enjeu ou la cause du climat (V23) ; de même un groupe `radical` au pouvoir (V25). `cause` : la raison principale en une phrase ; `tendance`.
6. **Enjeux** (`enjeux`, facultatif) : deux à quatre questions ouvertes à court terme (« La paix avec X tiendra-t-elle ? »), tirées des tendances de la fiche ; jamais un événement inventé.
7. **Événements** : seulement depuis le **lore** de Florian (fichiers `evenements/*.md` à côté de la carte). En création sans lore : ne pas écrire la section `evenements`. Jamais d'événement inventé (tirer un événement relève de `jdr:jdr-worlds`).
8. Cohérence : la synthèse ne contredit aucune section ; si une incohérence apparaît, la signaler à Florian plutôt que la masquer.

## Sortie (domaine `synthese`)

```json
{"synthese": {
  "atouts": ["Troisième recette du monde : 452 de recettes, de quoi financer la guerre.", "…"],
  "fragilites": ["Solde presque nul (1,68, 18e) : la moindre perte de recettes crée un déficit.", "…"],
  "enjeux": ["…"],
  "climat": {"humeur": "Tendu", "cause": "…", "tendance": "↓"}
}}
```

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> synthese --squelette
python3 scripts/gmw_section.py "<moteur>" <ETAT> synthese --entree decision.json
```

Contrôles : puissance = carte (V03), statut = carte (V08). Erreur = rien n'est écrit. Une fois la synthèse écrite, contrôler tout le dossier : `python3 scripts/gmw_verifier.py "<moteur>"`.
