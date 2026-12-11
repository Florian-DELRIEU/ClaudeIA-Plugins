#!/usr/bin/env python3
"""Vérifie un dossier moteur/ : schémas, chiffres = carte, règles de cohérence (references/regles.md).

Usage :
    python gmw_verifier.py DOSSIER_MOTEUR                 contrôle avec moteur/faits.json
    python gmw_verifier.py DOSSIER_MOTEUR --carte C.map   recalcule les faits depuis la carte (lecture seule)
    python gmw_verifier.py DOSSIER_MOTEUR --json          rapport en JSON

Code de sortie : 0 conforme (avertissements possibles), 1 au moins une erreur.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_ICI = Path(__file__).resolve().parent
for _chemin in (_ICI, _ICI.parent / "lib"):   # skill livré : scripts/gmw ; dépôt : commun/lib/gmw
    if (_chemin / "gmw").is_dir():
        sys.path.insert(0, str(_chemin))
        break

from gmw import chemins, io, verif  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dossier", help="dossier moteur/ à contrôler")
    parser.add_argument("--carte", help="carte .map dont les faits sont recalculés (lecture seule)")
    parser.add_argument("--json", action="store_true", help="rapport en JSON")
    args = parser.parse_args(argv)

    carte = None
    if args.carte:
        try:
            carte = io.charger_carte(args.carte)
        except io.ErreurCarte as e:
            print(f"ERREUR : {e}")
            return 1
    rapport = verif.verifier(args.dossier, carte)
    if args.json:
        print(json.dumps({
            "dossier": rapport.dossier, "fiches": rapport.fiches,
            "erreurs": len(rapport.erreurs), "avertissements": len(rapport.avertissements),
            "constats": [c.__dict__ for c in rapport.constats],
        }, ensure_ascii=False, indent=2))
    else:
        print(rapport.texte())
    return 1 if rapport.erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
