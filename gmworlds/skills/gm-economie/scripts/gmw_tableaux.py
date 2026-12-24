#!/usr/bin/env python3
"""Régénère les tableaux croisés de moteur/tableaux/ depuis les fiches (CSV pour Excel en français).

Usage :
    python gmw_tableaux.py MOTEUR        écrit tableaux/puissance.csv et tableaux/finances.csv

Séparateur `;`, UTF-8 avec BOM, fins de ligne CRLF, virgule décimale. Ne jamais éditer ces fichiers :
ils sont réécrits à chaque génération. Fichier ouvert dans Excel : le fermer puis relancer.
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

from gmw import chemins, io, tableaux  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("moteur", help="dossier moteur/")
    args = parser.parse_args(argv)
    m = chemins.Moteur(args.moteur)
    if not m.etats.is_dir():
        print(f"ERREUR : {m.etats} introuvable (aucune fiche).")
        return 1
    try:
        for chemin in tableaux.ecrire(m):
            print(f"Écrit : {chemin}")
    except (io.ErreurEcriture, OSError) as e:
        print(f"ERREUR : {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
