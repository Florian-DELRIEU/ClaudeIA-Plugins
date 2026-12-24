#!/usr/bin/env python3
"""Liste les domaines à recalculer après le changement d'un champ (table domaines.json).

Usage :
    python gmw_dependances.py politique.regime
    python gmw_dependances.py "scene.groupes[nom=Armée].poids" --moteur DOSSIER   (avec moteur/extensions/)
    python gmw_dependances.py --liste                                             ordre de calcul complet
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

from gmw import chemins, dependances  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("champ", nargs="?", help="champ changé, ex. politique.regime")
    parser.add_argument("--moteur", help="dossier moteur/ (pour lire les domaines de extensions/)")
    parser.add_argument("--liste", action="store_true", help="afficher l'ordre de calcul")
    args = parser.parse_args(argv)
    domaines = dependances.charger(args.moteur)
    if args.liste or not args.champ:
        for d in domaines:
            print(f"{d['ordre']:>4}  {d['id']:<12} sections : {', '.join(d['sections'])} ; dépend de : {', '.join(d['depend'])}")
        return 0
    refaire = dependances.a_refaire(args.champ, domaines)
    source = dependances.proprietaire(args.champ, domaines)
    print(f"Changement de « {args.champ} »" + (f" (domaine {source['nom']})" if source else "") + " :")
    if not refaire:
        print("  aucun autre domaine à recalculer.")
    for d in refaire:
        print(f"  - {d['nom']} ({d['id']}, skill {d.get('skill', '—')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
