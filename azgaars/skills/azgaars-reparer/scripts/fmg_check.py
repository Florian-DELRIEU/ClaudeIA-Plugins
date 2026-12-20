#!/usr/bin/env python3
"""Diagnostic d'une sauvegarde FMG : structure, références, règles d'intégrité.

À lancer AVANT toute édition, puis sur le fichier édité.

Usage :
    python fmg_check.py "Ma carte.map"
    python fmg_check.py "Ma carte_edit.map" --compare "Ma carte.map"   # ce que l'édition a fait apparaître
    python fmg_check.py "Ma carte.map" --json

Code de retour : 0 = aucune erreur (et, avec --compare, rien de nouveau) ; 1 = erreur ou
régression ; 2 = fichier illisible ; 3 = carte lisible mais d'une version plus ancienne (ou
inconnue) : lecture seule, aucune édition possible.

Les règles qui demandent la géométrie des cellules ne sont pas vérifiables ici : elles le sont
au banc de rechargement (dépôt de développement) ou en ouvrant la carte dans FMG.
"""
from __future__ import annotations

import argparse
import json
import sys

from _common import bootstrap

bootstrap()

from fmg import SUPPORTED_VERSION, FmgMap, MapError  # noqa: E402
from fmg.checks import BENCH_ONLY_RULES, has_errors, new_diagnostics, run_checks  # noqa: E402

LEVELS = {"error": "ERREUR", "warning": "Avertissement", "info": "Info"}


def describe(m: FmgMap) -> str:
    status = {
        "supported": f"version {m.version_text} (supportée)",
        "older": f"version {m.version_text}, plus ancienne que {SUPPORTED_VERSION}",
        "newer": f"version {m.version_text}, plus récente que {SUPPORTED_VERSION}",
        "unknown": "version illisible",
    }[m.version_status]
    writable = "éditable" if m.writable else "LECTURE SEULE"
    return f"{m.block_count} blocs, {status} — {writable}"


def as_json(diagnostics) -> list[dict]:
    return [d._asdict() | {"examples": list(d.examples)} for d in diagnostics]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Diagnostic d'une sauvegarde FMG.")
    parser.add_argument("map", help="fichier .map à contrôler")
    parser.add_argument("--compare", metavar="SOURCE", help="carte d'origine : ne retient que ce qui est nouveau")
    parser.add_argument("--json", action="store_true", help="rapport en JSON")
    args = parser.parse_args(argv)

    try:
        m = FmgMap.load(args.map)
        source = FmgMap.load(args.compare) if args.compare else None
    except MapError as error:
        if args.json:
            print(json.dumps({"ok": False, "unreadable": str(error)}, ensure_ascii=False, indent=2))
        else:
            print(f"ILLISIBLE : {error}")
        return 2

    diagnostics = run_checks(m)
    regressions = new_diagnostics(run_checks(source), diagnostics) if source else None
    ok = not has_errors(diagnostics) and not regressions

    if args.json:
        print(json.dumps({
            "ok": ok,
            "file": str(m.path),
            "version": m.version_text,
            "status": m.version_status,
            "writable": m.writable,
            "read_only_reason": m.read_only_reason,
            "blocks": m.block_count,
            "diagnostics": as_json(diagnostics),
            "regressions": as_json(regressions) if regressions is not None else None,
            "not_checked_offline": list(BENCH_ONLY_RULES),
        }, ensure_ascii=False, indent=2))
        return exit_code(m, ok)

    print(f"{m.path.name} : {describe(m)}")
    if not m.writable and m.read_only_reason and not any(m.read_only_reason in d.message for d in diagnostics):
        print(m.read_only_reason)
    if not diagnostics:
        print("Aucun diagnostic.")
    for d in diagnostics:
        print(f"  {LEVELS[d.level]} {d.render()}  [{d.where}]")
    if regressions is not None:
        if regressions:
            print(f"Par rapport à {source.path.name}, l'édition a fait apparaître ou aggravé :")
            for d in regressions:
                print(f"  {LEVELS[d.level]} {d.render()}")
        else:
            print(f"Par rapport à {source.path.name} : rien de nouveau.")
    errors = sum(1 for d in diagnostics if d.level == "error")
    if errors:
        print(f"RÉSULTAT : {errors} erreur(s). Ne pas éditer cette carte ; voir azgaars-reparer.")
    elif regressions:
        print("RÉSULTAT : l'édition a dégradé la carte. Ne pas livrer ce fichier.")
    elif m.converted:
        print("RÉSULTAT : lecture seule (ancienne carte, contrôlée après conversion en mémoire). Les défauts signalés "
              "sont ceux que FMG répare ou recalcule en l'ouvrant. À savoir :")
        for remark in m.conversion_remarks:
            print(f"  - {remark}")
    elif m.version_status in ("older", "unknown"):
        print("RÉSULTAT : lecture seule. Seuls l'en-tête et le nombre de blocs ont été examinés : "
              "la table des blocs de la version supportée ne s'applique pas à cette carte.")
    else:
        print("RÉSULTAT : aucune erreur. Non vérifiable hors de FMG : positions et voisinages "
              "(ouvre la carte dans FMG pour le contrôle final).")
    return exit_code(m, ok)


def exit_code(m: FmgMap, ok: bool) -> int:
    if not ok:
        return 1
    return 3 if m.version_status in ("older", "unknown") else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
