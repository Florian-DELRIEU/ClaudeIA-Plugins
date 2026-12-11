# Origine de la bibliothèque fmg/

Copie **en lecture seule** de la bibliothèque `fmg/` du plugin Azgaars (décision D12 du plan gmworlds).
Ne jamais modifier ces fichiers ici : `construire.py --verifier` refuse toute différence.

| Élément | Valeur |
|---|---|
| Plugin d'origine | azgaars 1.10.1 (dépôt ClaudeIA-Plugins, `azgaars/skills/*/scripts/fmg/`, les 11 copies sont identiques) |
| Commit du dépôt pour cette copie | a6a97df (10/12/2026) |
| Version de FMG supportée | 1.159.0 (`SUPPORTED_VERSION`) |
| Commit FMG de référence | 27f484f36a7570ca3698c0758f9a751acc0db92d (`FMG_COMMIT`) |
| Copiée le | 11/12/2026 |
| Empreinte de l'arbre (hors ce fichier) | sha256:496a46094394b96190a0c6fd6974aebb9b5d0175c4a25e24651b8efe1491502d |

L'empreinte se calcule avec `construire.empreinte_dossier()` : chemins relatifs triés et contenus, sans `__pycache__`.

## Mettre à jour

1. Recopier `fmg/` depuis la nouvelle version d'Azgaars (copie identique, octet pour octet).
2. Mettre à jour ce tableau et l'empreinte.
3. Lancer `python construire.py`, puis `python construire.py --verifier` et les tests.
