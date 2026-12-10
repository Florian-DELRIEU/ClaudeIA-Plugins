# Sommaire de `references/format-1.159.md`

509 lignes · md5 7780b9e2 · titres jusqu'au niveau 3 · généré par `construire.py` (ne pas modifier à la main).
Lire une section : outil Read avec `offset` = première ligne et `limit` = nombre de lignes indiqué.

| Lignes | Nb | Section |
|---|---:|---|
| 1–509 | 509 | Format des sauvegardes `.map` — FMG 1.159.0 |
| 7–23 | 17 | · 0. Ce qui change entre la 1.158.0 et la 1.159.0 |
| 24–38 | 15 | · 1. Structure du fichier |
| 31–38 | 8 | · · En-tête (bloc 0) |
| 39–133 | 95 | · 2. Les 57 blocs |
| 105–120 | 16 | · · Catégories |
| 121–129 | 9 | · · Ce que le fichier ne contient pas |
| 130–133 | 4 | · · Deux tailles de tableaux par cellule |
| 134–153 | 20 | · 3. Sous-champs dérivés des blocs mixtes |
| 154–161 | 8 | · 4. Unités |
| 162–321 | 160 | · 5. Schémas des entités |
| 168–193 | 26 | · · Ville (bloc 15, type `Burg`, `burgs-generator.ts:33`) |
| 194–214 | 21 | · · État (bloc 14, type `State`, `states-generator.ts:35`) |
| 215–224 | 10 | · · Régiment (dans `states[i].military[]`, type `Regiment`, `military-generator.ts:14`) |
| 225–243 | 19 | · · Histoire (bloc 56, type `MapEvent`, `src/model/story/events.ts:13`) — FMG 1.159.0 |
| 244–249 | 6 | · · Province (bloc 30), culture (bloc 13), religion (bloc 29) |
| 250–258 | 9 | · · Marqueur (bloc 35, type `Marker`, `markers-generator.ts:82`) |
| 259–262 | 4 | · · Zone (bloc 38, type `Zone`, `zones-generator.ts:29`) |
| 263–277 | 15 | · · Marché (bloc 42) et échange (bloc 43) (`src/types/economy.ts:45, 70`) |
| 278–287 | 10 | · · Voyage (bloc 52, `src/types/journey.ts`) |
| 288–294 | 7 | · · Annotations |
| 295–321 | 27 | · · Réglages (bloc 1) |
| 322–394 | 73 | · 6. Opérations d'écriture et fonctions FMG de référence |
| 395–500 | 106 | · 7. Ce que FMG vérifie, et ce que la lib en reprend |
| 399–427 | 29 | · · 7.1 Réparations de FMG au chargement (`src/services/io/map-repair.ts`) |
| 428–440 | 13 | · · 7.1 bis Réparations de la lib (`lib/fmg/repair.py`, `fmg_repair.py`) |
| 441–472 | 32 | · · 7.2 Règles d'intégrité (`src/model/map-integrity.ts`) |
| 473–496 | 24 | · · 7.3 Contrôles propres à la lib |
| 497–500 | 4 | · · 7.4 Avant et après une édition |
| 501–509 | 9 | · 8. Pièges |
