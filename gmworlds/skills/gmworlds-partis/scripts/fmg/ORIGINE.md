# Origine de la bibliothèque fmg/

Copie **en lecture seule** de la bibliothèque `fmg/` du plugin Azgaars (décision D12 du plan gmworlds).
Ne jamais modifier ces fichiers ici : `construire.py --verifier` refuse toute différence.

| Élément | Valeur |
|---|---|
| Plugin d'origine | azgaars 1.15.0 (dépôt ClaudeIA-Plugins, `azgaars/skills/*/scripts/fmg/`, les 11 copies sont identiques) |
| Commit du dépôt pour cette copie | celui d'azgaars 1.15.0 (20/12/2026) |
| Version de FMG supportée | 1.163.0 (`SUPPORTED_VERSION`) ; lecture des cartes depuis la 1.108 (`legacy.py`) |
| Commit FMG de référence | 6724489453d619e035779b131d612e0676ac5eb4 (`FMG_COMMIT`) |
| Copiée le | 20/12/2026 |
| Empreinte de l'arbre (hors ce fichier) | sha256:e62d07d62224f3ccf339040b4d070a02b96a9471840886398c5876d818904cba |

L'empreinte se calcule avec `construire.empreinte_dossier()` : chemins relatifs triés et contenus, sans `__pycache__`.

## Mettre à jour

1. Recopier `fmg/` depuis la nouvelle version d'Azgaars (copie identique, octet pour octet).
2. Mettre à jour ce tableau et l'empreinte.
3. Lancer `python construire.py`, puis `python construire.py --verifier` et les tests.
