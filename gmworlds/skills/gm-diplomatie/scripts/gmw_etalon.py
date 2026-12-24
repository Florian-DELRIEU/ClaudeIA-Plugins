#!/usr/bin/env python3
"""Lit les notes d'État en 4 couches d'une carte de référence (étalon de qualité, tests seulement).

Décision D10 : ces notes ne sont JAMAIS importées dans moteur/. Le script n'écrit rien dans un
dossier moteur/ ni dans une carte ; il affiche un bilan, ou écrit un JSON ailleurs (--sortie).

Usage :
    python gmw_etalon.py CARTE.map                    bilan : notes lues, sections non reconnues
    python gmw_etalon.py CARTE.map --etat 24          étalon d'un État (JSON à l'écran)
    python gmw_etalon.py CARTE.map --sortie etalon.json   tout l'étalon dans un fichier hors de moteur/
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

from gmw import chemins, etalon, io  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("carte")
    parser.add_argument("--etat", type=int, help="numéro FMG d'un État")
    parser.add_argument("--sortie", help="fichier JSON où écrire l'étalon (jamais dans un dossier moteur/)")
    args = parser.parse_args(argv)

    try:
        carte = io.charger_carte(args.carte)
    except io.ErreurCarte as e:
        print(f"ERREUR : {e}")
        return 1
    donnees = etalon.lire_carte(carte)

    if args.etat is not None:
        e = next((x for x in donnees["etats"] if x["id"] == args.etat), None)
        if e is None:
            print(f"ERREUR : pas d'État n° {args.etat} dans la carte.")
            return 1
        print(io.texte_json(e), end="")
        return 0
    if args.sortie:
        sortie = Path(args.sortie).resolve()
        if chemins.NOM_DOSSIER_MOTEUR in sortie.parts:
            print("ERREUR : l'étalon ne va jamais dans un dossier moteur/ (décision D10 : jamais importé).")
            return 1
        io.ecrire_json(sortie, donnees)
        print(f"{sortie} écrit.")

    b = donnees["bilan"]
    print(f"Étalon de {carte.chemin.name} : {b['lues']}/{b['notes']} notes d'État lues "
          f"({b['etats']} États), {b['nonReconnues']} section(s) non reconnue(s).")
    for e in donnees["etats"]:
        for message in e["avertissements"]:
            print(f"Avertissement : {message}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
