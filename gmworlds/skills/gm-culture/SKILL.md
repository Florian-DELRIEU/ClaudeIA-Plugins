---
name: gm-culture
description: "Décide la vie culturelle d'un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : arts, sciences et savoirs, traditions, rayonnement (niveau et tendance), cohérents avec l'époque, l'économie et la culture dominante. Écrit la section culture de moteur/etats/{id}-{slug}.json. Déclencher pour /gm-culture (ex gmworlds-culture), « vie culturelle de tel État », « arts et sciences », « traditions », « rayonnement culturel », « prestige », domaine culture de gmworlds. Ne pas confondre avec les cultures FMG (peuples) de la carte : leur liste → azgaars-lire, leur statut dans l'État → gm-societe ; tirer un événement culturel → jdr:jdr-worlds."
---

# gmworlds — culture d'un État (arts, sciences, traditions, rayonnement)

Domaine `culture` (ordre 40) : section `culture` (Structure, jugement). Dépend des faits, de `economie.orientation` et `economie.secteurs`.

« Culture » ici = vie culturelle (arts, savoirs, traditions). Les **cultures FMG** (peuples) et leur statut sont traités par `gm-societe`.

Outils : `scripts/` (Python ≥ 3.10), lancés depuis le dossier du skill ; `python` sous Windows. Lire d'abord `references/jugement.md`.

## Faits utiles

Culture et religion dominantes (nom FMG, part), urbanisation, `villes`, `industrie`, `ports`, `finances.recettes` et rang, `puissance`, `technologie` du profil, l'économie écrite (orientation, secteurs), la religion d'État et la loi d'éducation et de presse si elles existent.

## Méthode

1. **Arts** : deux ou trois phrases. Ce que l'argent et la société permettent (riche cité marchande → mécénat, architecture ; pays rural → arts populaires, musique, sculpture rituelle ; religion d'État → art sacré). Rattacher à la culture dominante (son nom FMG suggère une couleur, sans copier un peuple réel trait pour trait).
2. **Sciences** : selon `technologie.niveau` du profil, l'urbanisation et l'éducation. Un domaine fort lié aux secteurs (navigation pour un État naval, agronomie pour un pays agricole, ingénierie militaire en guerre). Un pays pauvre et rural n'a pas d'académie de premier rang.
3. **Traditions** : une pratique durable qui marque la vie publique (fêtes, cultes, codes d'honneur, rites de cour), liée à la religion ou à la forme du régime.
4. **Rayonnement** : `niveau` sur une échelle courte (Faible, Régional, Notable, Fort, Dominant) d'après la puissance, les recettes et les villes ; `tendance` (guerre et censure → `↓` ; prospérité → `↑`) ; `note` : vers qui il rayonne (voisins de même culture, alliés, diaspora).
5. **Détails** : `langues` (langue du pouvoir, langues des minorités de la carte), `valeurs` (ce que la société honore et ce qu'elle tait), `education` (qui enseigne, à qui, cohérent avec la loi d'éducation).
6. Éviter les clichés listés dans `profil.md` ; rester cohérent avec la société (un peuple persécuté n'est pas célébré par la cour).

## Sortie (domaine `culture`)

```json
{"culture": {
  "arts": "…", "sciences": "…", "traditions": "…",
  "rayonnement": {"niveau": "Régional", "tendance": "→", "note": "…"},
  "langues": "…", "valeurs": "…", "education": "…"
}}
```

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> culture --entree decision.json
```

Contrôles : schéma (V01). Section de pur jugement : aucun chiffre.
