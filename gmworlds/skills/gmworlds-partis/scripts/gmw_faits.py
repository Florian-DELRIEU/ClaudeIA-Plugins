#!/usr/bin/env python3
"""Extrait les faits d'une carte FMG dans moteur/faits.json (lecture seule de la carte).

Usage :
    python gmw_faits.py CARTE.map                  écrit <dossier de la carte>/moteur/faits.json
    python gmw_faits.py CARTE.map --moteur DOSSIER écrit DOSSIER/faits.json
    python gmw_faits.py CARTE.map --etat 24        affiche les faits d'un État, n'écrit rien
    python gmw_faits.py CARTE.map --resume         affiche le tableau de puissance, n'écrit rien

Chiffres : tous lus dans la carte (jamais inventés) ; seuils dans regles.json (references/regles.md).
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

from gmw import chemins, faits, io, schema, tableaux  # noqa: E402


def version_plugin() -> str | None:
    for parent in Path(__file__).resolve().parents:
        p = parent / ".claude-plugin" / "plugin.json"
        if p.is_file():
            donnees = json.loads(p.read_text(encoding="utf-8"))
            return f"{donnees.get('name', 'gmworlds')} {donnees.get('version', '?')}"
    return None


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("carte")
    parser.add_argument("--moteur", help="dossier moteur/ où écrire faits.json (défaut : à côté de la carte)")
    parser.add_argument("--etat", type=int, help="afficher les faits d'un État (numéro FMG), sans écrire")
    parser.add_argument("--resume", action="store_true", help="afficher le tableau de puissance, sans écrire")
    args = parser.parse_args(argv)

    try:
        carte = io.charger_carte(args.carte)
    except io.ErreurCarte as e:
        print(f"ERREUR : {e}")
        return 1
    donnees = faits.calculer(carte, plugin=version_plugin())
    for message in donnees["avertissements"]:
        print(f"Avertissement : {message}")

    if args.etat is not None:
        f = faits.par_id(donnees).get(args.etat)
        if f is None:
            print(f"ERREUR : pas d'État n° {args.etat} dans la carte (États : "
                  f"{', '.join(str(e['id']) for e in donnees['etats'])}).")
            return 1
        print(io.texte_json(f), end="")
        return 0
    if args.resume:
        print("rang | État | indice | catégorie | recettes (rang) | solde (rang) | effectif | statut")
        for f in sorted(donnees["etats"], key=lambda e: e["puissance"]["rang"]):
            fin = f.get("finances", {})
            print(f"{f['puissance']['rang']} | {f['nom']} | {f['puissance']['indice']} | {f['puissance']['categorie']} | "
                  f"{fin.get('recettes', '—')} ({fin.get('rangRecettes', '—')}) | {fin.get('solde', '—')} "
                  f"({fin.get('rangSolde', '—')}) | {f['forces']['effectif']} | {f['statut']}")
        return 0

    resultat = schema.valider(donnees, "faits.json", "faits")
    if not resultat.valide:
        print(resultat.texte())
        return 1
    moteur = chemins.Moteur(args.moteur) if args.moteur else chemins.Moteur.pour_carte(args.carte)
    chemin = io.ecrire_json(moteur.faits, donnees)
    print(f"{chemin} : faits de {len(donnees['etats'])} États écrits (carte {donnees['carte']['versionFMG']}).")
    if moteur.etats.is_dir() and any(moteur.etats.glob("*.json")):
        probleme = tableaux.regenerer(moteur)          # puissance.csv lit aussi faits.json
        if probleme:
            print(f"Avertissement : {probleme}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
