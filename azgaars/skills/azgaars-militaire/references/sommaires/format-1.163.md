# Sommaire de `references/format-1.163.md`

566 lignes · md5 7b060f44 · titres jusqu'au niveau 3 · généré par `construire.py` (ne pas modifier à la main).
Lire une section : outil Read avec `offset` = première ligne et `limit` = nombre de lignes indiqué.

| Lignes | Nb | Section |
|---|---:|---|
| 1–566 | 566 | Format des sauvegardes `.map` — FMG 1.163.0 |
| 7–44 | 38 | · 0. Ce qui change entre la 1.159.0 et la 1.163.0 |
| 27–44 | 18 | · · Anciennes versions : ce que la lib sait lire |
| 45–61 | 17 | · 0 bis. Ce qui avait changé entre la 1.158.0 et la 1.159.0 |
| 62–76 | 15 | · 1. Structure du fichier |
| 69–76 | 8 | · · En-tête (bloc 0) |
| 77–171 | 95 | · 2. Les 57 blocs |
| 143–158 | 16 | · · Catégories |
| 159–167 | 9 | · · Ce que le fichier ne contient pas |
| 168–171 | 4 | · · Deux tailles de tableaux par cellule |
| 172–191 | 20 | · 3. Sous-champs dérivés des blocs mixtes |
| 192–199 | 8 | · 4. Unités |
| 200–376 | 177 | · 5. Schémas des entités |
| 206–231 | 26 | · · Ville (bloc 15, type `Burg`, `burgs-generator.ts:33`) |
| 232–252 | 21 | · · État (bloc 14, type `State`, `states-generator.ts:35`) |
| 253–262 | 10 | · · Régiment (dans `states[i].military[]`, type `Regiment`, `military-generator.ts:14`) |
| 263–281 | 19 | · · Histoire (bloc 56, type `MapEvent`, `src/model/story/events.ts:13`) — FMG 1.159.0 |
| 282–287 | 6 | · · Province (bloc 30), culture (bloc 13), religion (bloc 29) |
| 288–296 | 9 | · · Marqueur (bloc 35, type `Marker`, `markers-generator.ts:82`) |
| 297–300 | 4 | · · Zone (bloc 38, type `Zone`, `zones-generator.ts:29`) |
| 301–315 | 15 | · · Marché (bloc 42) et échange (bloc 43) (`src/types/economy.ts:45, 70`) |
| 316–325 | 10 | · · Voyage (bloc 52, `src/types/journey.ts`) |
| 326–332 | 7 | · · Annotations |
| 333–376 | 44 | · · Réglages (bloc 1) |
| 377–449 | 73 | · 6. Opérations d'écriture et fonctions FMG de référence |
| 450–557 | 108 | · 7. Ce que FMG vérifie, et ce que la lib en reprend |
| 454–483 | 30 | · · 7.1 Réparations de FMG au chargement (`src/services/io/map-repair.ts`) |
| 484–496 | 13 | · · 7.1 bis Réparations de la lib (`lib/fmg/repair.py`, `fmg_repair.py`) |
| 497–528 | 32 | · · 7.2 Règles d'intégrité (`src/model/map-integrity.ts`) |
| 529–553 | 25 | · · 7.3 Contrôles propres à la lib |
| 554–557 | 4 | · · 7.4 Avant et après une édition |
| 558–566 | 9 | · 8. Pièges |
