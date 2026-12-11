# Changelog — gmworlds

## 0.5.0 — 11/12/2026
- 8 skills de domaine : `gmworlds-politique` (identité, régime, lois, puis scène politique), `-economie`, `-societe`, `-culture`, `-militaire`, `-diplomatie`, `-personnages` (fiches au format jdr:gm-caractere dans `banque/personnages.md`), `-synthese` ; descriptions < 1 024 caractères avec renvois vers Azgaars et jdr.
- Méthode de jugement commune : `references/jugement.md` (entrées, mode création, méthode en cinq temps, lecture des indices de la carte, cohérence, frontières).
- Écriture validée d'une section : `gmw/sections.py` (chiffres de la carte, provenance) et `scripts/gmw_section.py` (`--squelette`, `--entree`, `--essai`) : carte puis corrections, schéma, vérificateur ; erreur = fiche précédente gardée.
- Essai : Mshiris, Ferevilia et Kuilaumia générés en mode création sur Aganland, vérificateur sans erreur.

## 0.4.0 — 11/12/2026
- Faits de la carte : `gmw/faits.py`, `scripts/gmw_faits.py` → `moteur/faits.json` (schéma `faits`) : rangs, indice et catégorie de puissance, parts de cultures et religions, forces, finances, diplomatie, commerce ; contrôle de chaque champ lu.
- Règles en données : `regles.json` (seuils déduits des 23 notes d'Aganland), `gmw/regles.py`, `references/regles.md`.
- Étalon (tests seulement, jamais importé) : `gmw/etalon.py`, `scripts/gmw_etalon.py` ; 23/23 notes d'Aganland lues.
- Dépendances entre domaines : `domaines.json`, `gmw/dependances.py`, `scripts/gmw_dependances.py`.
- Corrections : `gmw/corrections.py` (valeur, verrou, chemins `[clé=valeur]`).
- Vérificateur : `gmw/verif.py`, `scripts/gmw_verifier.py`, règles V01 à V14 ; extensions de monde (`moteur/extensions/`) acceptées sans code.

## 0.3.0 — 11/12/2026
- Profils en données : `socle` (échelles de la banque, catégories de puissance et de climat, lois de base), 7 époques (antiquité → espace), genre `fantasy` empilable, univers `warhammer-40k` (vérifié sur Lexicanum, sources dans `profil.md`).
- `gmw/profils.py` et `scripts/gmw_profil.py` : `--lister`, `--resoudre ID [ID…] [--moteur DOSSIER]`, `--verifier` ; héritage, empilement, `retirer`, extensions du monde (`moteur/extensions/`).
- `format-moteur.md` : règles d'héritage et d'empilement, forme du profil résolu.

## 0.2.0 — 11/12/2026
- Contrat de `moteur/` version 1.0 : `references/format-moteur.md`, schémas `etat`, `index`, `corrections`, `profil`, validateur `gmw/schema.py` (messages en français, refus d'un MAJEUR inconnu, tolérance d'un MINEUR plus récent).

## 0.1.0 — 11/12/2026
- Squelette du plugin : plugin.json, entrée de marketplace, README, manifeste.json, construire.py (`--verifier`).
- Bibliothèque de lecture : copie de `fmg/` d'Azgaars 1.10.1 (identique, empreinte dans ORIGINE.md), modules `gmw.chemins` et `gmw.io` (carte en lecture seule, JSON et CSV du contrat).
