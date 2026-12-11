#!/usr/bin/env python3
"""Choisit, empile et vérifie les profils d'époque et d'univers de gmworlds.

Usage :
    python gmw_profil.py --lister
    python gmw_profil.py --resoudre ere-industrielle genres/fantasy [--moteur DOSSIER | --sortie FICHIER]
    python gmw_profil.py --verifier

--resoudre  empile les profils dans l'ordre donné (avec leurs parents) ; sans --moteur ni --sortie,
            le profil résolu est affiché. Avec --moteur, il est écrit dans DOSSIER/profil.json et
            les extensions du monde (DOSSIER/extensions/*.json) sont appliquées en dernier.
--verifier  contrôle chaque profil livré : schéma, doublons, héritage, et résolution complète.

Bibliothèque standard de Python seulement (3.10+). Code 1 en cas d'erreur.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_ICI = Path(__file__).resolve().parent
for _candidat in (_ICI, _ICI.parent / "lib"):  # skill : scripts/gmw ; dépôt : commun/lib/gmw
    if (_candidat / "gmw").is_dir():
        sys.path.insert(0, str(_candidat))
        break

from gmw import chemins, io, profils  # noqa: E402


def lister(catalogue: profils.Catalogue) -> int:
    for pid, p in sorted(catalogue.profils.items(), key=lambda kv: (kv[1].rel, kv[0])):
        parent = f" (hérite de {p.herite})" if p.herite else ""
        print(f"{p.rel:<32} {p.type:<9} {p.donnees['nom']}{parent}")
    return 0


def verifier(catalogue: profils.Catalogue) -> int:
    erreurs = list(catalogue.erreurs)
    for pid in sorted(catalogue.profils):
        try:
            res = profils.verifier_resolu(profils.resoudre([pid], catalogue))
            erreurs += res.erreurs
        except profils.ErreurProfil as e:
            erreurs.append(f"{pid} : {e}")
    for e in erreurs:
        print(f"ERREUR : {e}")
    if erreurs:
        print(f"Échec : {len(erreurs)} erreur(s).")
        return 1
    print(f"OK : {len(catalogue.profils)} profil(s) valides et résolus.")
    return 0


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    groupe = parser.add_mutually_exclusive_group(required=True)
    groupe.add_argument("--lister", action="store_true", help="liste les profils disponibles")
    groupe.add_argument("--resoudre", nargs="+", metavar="ID", help="profils à empiler, dans l'ordre")
    groupe.add_argument("--verifier", action="store_true", help="contrôle tous les profils livrés")
    cible = parser.add_mutually_exclusive_group()
    cible.add_argument("--moteur", metavar="DOSSIER", help="dossier moteur/ : écrit profil.json, lit extensions/")
    cible.add_argument("--sortie", metavar="FICHIER", help="fichier où écrire le profil résolu")
    args = parser.parse_args(argv)

    catalogue = profils.Catalogue.charger()
    if args.lister:
        return lister(catalogue)
    if args.verifier:
        return verifier(catalogue)

    moteur = chemins.Moteur(args.moteur) if args.moteur else None
    try:
        resolu = profils.resoudre(args.resoudre, catalogue, moteur.extensions if moteur else None)
    except profils.ErreurProfil as e:
        print(f"ERREUR : {e}")
        return 1
    res = profils.verifier_resolu(resolu)
    if not res.valide:
        print(res.texte())
        return 1
    sortie = moteur.profil if moteur else (Path(args.sortie) if args.sortie else None)
    if sortie is None:
        print(io.texte_json(resolu), end="")
    else:
        io.ecrire_json(sortie, resolu)
        print(f"Profil résolu « {resolu['nom']} » ({' → '.join(resolu['pile'])}) écrit dans {sortie}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
