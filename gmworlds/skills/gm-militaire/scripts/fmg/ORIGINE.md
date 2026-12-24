# Origine de la bibliothèque fmg/

Copie **en lecture seule** de la bibliothèque `fmg/` du plugin Azgaars (décision D12 du plan gmworlds).
Ne jamais modifier ces fichiers ici : `construire.py --verifier` refuse toute différence.

| Élément | Valeur |
|---|---|
| Plugin d'origine | azgaars 1.15.1 (dépôt ClaudeIA-Plugins, `azgaars/skills/*/scripts/fmg/`, les 11 copies sont identiques) |
| Commit du dépôt pour cette copie | celui d'azgaars 1.15.1 (24/12/2026) |
| Version de FMG supportée | 1.163.0 (`SUPPORTED_VERSION`) ; lecture des cartes depuis la 1.108 (`legacy.py`) |
| Commit FMG de référence | 6724489453d619e035779b131d612e0676ac5eb4 (`FMG_COMMIT`) |
| Copiée le | 24/12/2026 |
| Empreinte de l'arbre (hors ce fichier) | sha256:f8072d6c65245be4a3813fc29d55efa76dbe01830d44600a28156fef1df990cd |

L'empreinte se calcule avec `construire.empreinte_dossier()` : chemins relatifs triés et contenus, sans `__pycache__`.

## Mettre à jour

1. Recopier `fmg/` depuis la nouvelle version d'Azgaars (copie identique, octet pour octet).
2. Mettre à jour ce tableau et l'empreinte.
3. Lancer `python construire.py`, puis `python construire.py --verifier` et les tests.
