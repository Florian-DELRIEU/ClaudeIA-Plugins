#!/usr/bin/env python3
"""Copie la banque docs/ d'un monde dans moteur/banque/ (copie seulement, jamais de suppression).

Usage :
    python gmw_migrer_docs.py DOCS MOTEUR [--remplacer]

Fichiers copiés : relations.csv, attitudes.csv, liens-dirigeants.csv, personnages.md, README.md.
Un fichier déjà présent et différent est refusé ; --remplacer le garde d'abord sous <nom>.avant-<date>.
index.json (s'il existe) note banque.origine = docs et la date de copie.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ICI = Path(__file__).resolve().parent
for _chemin in (_ICI, _ICI.parent / "lib"):   # skill livré : scripts/gmw ; dépôt : commun/lib/gmw
    if (_chemin / "gmw").is_dir():
        sys.path.insert(0, str(_chemin))
        break

from gmw import banque, chemins  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("docs", help="dossier docs/ du monde")
    parser.add_argument("moteur", help="dossier moteur/")
    parser.add_argument("--remplacer", action="store_true")
    args = parser.parse_args(argv)
    try:
        copies = banque.migrer_docs(Path(args.docs), chemins.Moteur(args.moteur), args.remplacer)
    except (banque.ErreurBanque, OSError) as e:
        print(f"ERREUR : {e}")
        return 1
    print(f"Copiés dans {Path(args.moteur) / 'banque'} : {', '.join(copies) or 'rien (déjà à jour)'}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
