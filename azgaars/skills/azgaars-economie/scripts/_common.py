"""Amorce commune des outils en ligne de commande.

Rend la lib `fmg` importable dans les deux dispositions :
- dans le dépôt : `cli/outil.py` et `lib/fmg/` ;
- dans un skill livré : `scripts/outil.py` et `scripts/fmg/`.

Force aussi la sortie en UTF-8 : une console Windows en cp1252 plante sur le premier nom
de carte un peu exotique, et un surrogate isolé plante même l'UTF-8 strict.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def bootstrap() -> None:
    for candidate in (HERE, HERE.parent / "lib"):
        if (candidate / "fmg" / "__init__.py").is_file():
            path = str(candidate)
            if path not in sys.path:
                sys.path.insert(0, path)
            break
    else:
        raise SystemExit("Bibliothèque fmg introuvable à côté de ce script.")
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
        except (AttributeError, ValueError):
            pass


def dev_fmg_dir() -> Path | None:
    """Clone de FMG du dépôt de développement, s'il existe (absent d'un skill livré)."""
    from fmg import FMG_COMMIT

    candidate = HERE.parent / ".cache" / "fmg" / FMG_COMMIT
    return candidate if (candidate / "package.json").is_file() else None
