#!/usr/bin/env python3
"""Répare sans risque une sauvegarde FMG abîmée, dans un nouveau fichier.

Usage :
    python fmg_repair.py "Ma carte.map"
    python fmg_repair.py "Ma carte.map" --out "Ma carte réparée.map"
    python fmg_repair.py "Ma carte.map" --dry-run
    python fmg_repair.py "Ma carte.map" --json

Réparations faites : fichier gzip ou base64 réécrit en clair ; fins de ligne (fichier tout en LF,
CRLF dans le dessin, CRLF parasite dans un bloc JSON) ; NaN ; champ `i` isolé d'une entité ; bloc 17
reconstruit à partir des villes quand rien ne le contredit. Tout le reste est déclaré non réparable
ici, avec le conseil de passer par FMG, ou, si FMG ne peut pas ouvrir le fichier, de récupérer une
sauvegarde.

Un fichier n'est écrit que si le résultat ne porte plus aucune erreur ; il ne remplace jamais
un fichier existant.

Code de retour : 0 réparé (ou rien à réparer) ; 1 non réparable ici ; 2 fichier illisible.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from _common import bootstrap

bootstrap()

from fmg import MapError  # noqa: E402
from fmg.repair import repair, repair_file  # noqa: E402


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Répare sans risque une sauvegarde FMG.")
    parser.add_argument("map")
    parser.add_argument("--out", help="fichier à écrire (doit ne pas exister)")
    parser.add_argument("--dry-run", action="store_true", help="dire ce qui serait réparé, sans rien écrire")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        raw = Path(args.map).read_bytes()
    except OSError as error:
        print(f"ILLISIBLE : {error}")
        return 2
    try:
        if args.dry_run:
            result, written = repair(raw), None
        else:
            result, written = repair_file(args.map, args.out)
    except MapError as error:
        print(f"REFUS : {error}")
        return 1

    unreadable = bool(result.remaining) and result.remaining[0].startswith("Fichier illisible")
    code = 2 if unreadable else (1 if result.remaining else 0)
    if args.json:
        print(json.dumps({"repairs": result.repairs, "remaining": result.remaining, "nothing_to_do": result.nothing_to_do,
                          "written": str(written) if written else None, "advice": result.advice},
                         ensure_ascii=False, indent=1))
        return code
    if result.nothing_to_do:
        print("Rien à réparer : la carte ne porte aucune erreur.")
        return 0
    for line in result.repairs:
        print(f"  ✓ {line}")
    if result.remaining:
        print("NON RÉPARABLE ICI :")
        for line in result.remaining:
            print(f"  ✗ {line}")
        print(result.advice)
        print("Aucun fichier n'est écrit.")
        return code
    if args.dry_run:
        print("ESSAI : ces réparations suffiraient. Rien n'est écrit.")
    else:
        print(f"ÉCRIT : {written}")
        print("Contrôle final : ouvre ce fichier dans FMG et vérifie-le.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
