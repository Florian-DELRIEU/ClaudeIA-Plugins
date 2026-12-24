---
name: gm-diplomatie
description: "Décide la diplomatie d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : pour chaque État lié, statut FMG (de la carte), relation (Guerre, Hostile, Froide, Correcte, Cordiale, Amicale, Alliée, Suzerain / Vassal), attitude de fond (Belliqueuse à Coopérative, Dominatrice à Émancipatrice) et mesure commerciale (embargo, droits majorés). Reprend la banque moteur/banque/ (relations.csv, attitudes.csv) si elle existe. Écrit la section diplomatie de moteur/etats/{id}-{slug}.json. Déclencher pour /gm-diplomatie (ex gmworlds-diplomatie), « relations de tel État », « attitude envers ses voisins », « qui est allié de qui ? », domaine diplomatie de gmworlds. Changer la diplomatie dans la carte (déclarer une guerre, un traité) → azgaars-editer ; tirer un incident diplomatique → jdr:jdr-worlds."
---

# gmworlds — diplomatie d'un État

Domaine `diplomatie` (ordre 60) : section `diplomatie` (Conjoncture, carte + banque). Dépend des faits et de la banque.

Outils : `scripts/` (Python ≥ 3.10), lancés depuis le dossier du skill ; `python` sous Windows. Lire d'abord `references/jugement.md`.

## Faits utiles

`diplomatie` (statut FMG envers chaque État : Ally, Friendly, Neutral, Suspicion, Enemy, Unknown, Rival, Vassal, Suzerain), `guerres`, `finances.commerce` (embargos, droits), cultures et religions des deux côtés (dans `faits.json`), `puissance` des deux côtés, et les échelles `relation`, `relationTutelle`, `attitude`, `attitudeTutelle` du profil.

## Méthode

1. **Liste** : `--squelette` donne les États liés (statut non neutre ou mesure commerciale), avec `statutFMG` et `mesureCommerciale` tirés de la carte. Garder toute la liste ; on peut y ajouter un État neutre important (voisin puissant, partenaire), jamais en retirer un en guerre.
2. **Banque** (ordre de lecture et repli sur `docs/` : `references/banque.md`) : si `moteur/banque/relations.csv` et `attitudes.csv` existent, **elles font foi** (ligne = vue de l'État, colonne = vers) : recopier leurs niveaux, ne rien changer ; un écart avec la carte va dans `moteur/propositions.md`, pas dans la fiche.
3. **Sans banque** (création) : décider des valeurs initiales.
   - **Relation** (état du lien, suit la carte) : Enemy → Guerre ; Ally → Alliée ; Friendly → Amicale ou Cordiale ; Suspicion → Froide (Hostile si embargo) ; Rival → Hostile ; Suzerain / Vassal → idem (échelle `relationTutelle`).
   - **Attitude** (ce que l'État voudrait faire de l'autre, durable) : peut **diverger** de la relation. La tirer des intérêts : même culture ou religion → plus favorable ; voisin plus puissant → Méfiante ; créancier ou protecteur → Conciliante ou Émancipatrice ; ennemi héréditaire → Hostile ou Belliqueuse. Pour une tutelle : `attitudeTutelle`.
   - Dire dans `meta.note` que ce sont des valeurs initiales du moteur (banque absente).
4. **Mesure commerciale** : celle de la carte (le script la remplit) ; la préciser au besoin (« Embargo de guerre »).
5. **Détails** : `enjeu` de chaque relation (ce qui se joue : frontière, dette, route commerciale, minorité, tribut) en une phrase ; `strategie` : la ligne générale de la politique étrangère, en deux phrases.
6. Cohérence : un allié en guerre contre le même ennemi est au moins Cordial ; un vassal n'est jamais « Belliqueux » envers son suzerain sans raison dite.

## Sortie (domaine `diplomatie`)

```json
{"diplomatie": {"strategie": "…", "relations": [
  {"etat": 3, "relation": "Guerre", "attitude": "Hostile", "enjeu": "…"},
  {"etat": 22, "relation": "Amicale", "attitude": "Cordiale"}
]}}
```

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> diplomatie --squelette
python3 scripts/gmw_section.py "<moteur>" <ETAT> diplomatie --entree decision.json
```

Contrôles : `statutFMG` = carte (V09) ; le script remet nom, statut et mesure de la carte. Erreur = rien n'est écrit.
