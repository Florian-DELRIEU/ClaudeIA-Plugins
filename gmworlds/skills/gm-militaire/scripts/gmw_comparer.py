#!/usr/bin/env python3
"""Compare les fiches d'un dossier moteur/ aux notes d'État d'une carte de référence (critère M1).

Décision D10 : pendant un test, les notes sont lues pour comparaison, jamais importées. Le rapport Markdown ne va
jamais dans un dossier moteur/ ni dans une carte.

Usage :
    python gmw_comparer.py CARTE.map MOTEUR                     bilan à l'écran
    python gmw_comparer.py CARTE.map MOTEUR --rapport R.md      rapport complet (bilan, vue d'ensemble, détail par État)
    python gmw_comparer.py CARTE.map MOTEUR --etat 24           détail d'un seul État à l'écran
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

from gmw import chemins, comparer, io  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("carte")
    parser.add_argument("moteur", help="dossier moteur/ à comparer")
    parser.add_argument("--rapport", help="fichier Markdown du rapport (jamais dans un dossier moteur/)")
    parser.add_argument("--etat", type=int, help="numéro FMG d'un seul État")
    args = parser.parse_args(argv)

    m = chemins.Moteur(args.moteur)
    if not m.etats.is_dir():
        print(f"ERREUR : {m.etats} introuvable (pas de fiches à comparer).")
        return 1
    try:
        carte = io.charger_carte(args.carte)
    except io.ErreurCarte as e:
        print(f"ERREUR : {e}")
        return 1
    resultat = comparer.comparer(m, carte)
    if args.etat is not None:
        resultat["etats"] = [r for r in resultat["etats"] if r["id"] == args.etat]
        if not resultat["etats"]:
            print(f"ERREUR : pas d'État n° {args.etat} dans la carte.")
            return 1
        texte = comparer.rapport(resultat)
        print(texte[texte.index("### "):], end="")
        return 0
    texte = comparer.rapport(resultat)
    if args.rapport:
        sortie = Path(args.rapport).resolve()
        if chemins.NOM_DOSSIER_MOTEUR in sortie.parts:
            print("ERREUR : le rapport ne va jamais dans un dossier moteur/ (décision D10).")
            return 1
        sortie.parent.mkdir(parents=True, exist_ok=True)
        sortie.write_text(texte, encoding="utf-8")
        print(f"{sortie} écrit.")
    debut = texte.index("## Bilan")
    print(texte[debut:texte.index("## Vue d'ensemble")].rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
