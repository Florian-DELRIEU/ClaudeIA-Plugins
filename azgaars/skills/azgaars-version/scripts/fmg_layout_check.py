#!/usr/bin/env python3
"""Compare la table des blocs de la lib au code source de FMG.

Deux contrôles :
1. l'ordre des blocs, lu dans le tableau `mapData` de `src/services/io/save.ts` ;
2. le type des tableaux par cellule, lu dans `src/services/io/load.ts`.

Usage :
    python fmg_layout_check.py                    # clone de FMG du dépôt de développement
    python fmg_layout_check.py --fmg <dossier>    # un autre clone de FMG (nouvelle version)
    python fmg_layout_check.py --save save.ts [--load load.ts]
    python fmg_layout_check.py --json

Code de retour : 0 si tout correspond, 1 sinon, 2 si les fichiers sont introuvables.
C'est le premier outil à lancer quand FMG change de version.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

from _common import bootstrap, dev_fmg_dir

bootstrap()

from fmg import SUPPORTED_VERSION, layout  # noqa: E402

TYPED_ARRAYS = {"Uint8": "u8", "Uint16": "u16", "Int8": "i8", "Int16": "i16", "Float32": "f32"}


def extract_map_data(save_ts: str) -> list[str]:
    """Expressions du tableau `mapData`, dans l'ordre, sans commentaires ni virgules."""
    match = re.search(r"const mapData = \[\n(.*?)\n\s*\]\.join\(\"\\r\\n\"\)", save_ts, re.S)
    if not match:
        raise ValueError("tableau mapData introuvable dans save.ts : le format du fichier a changé")
    entries = []
    for line in match.group(1).splitlines():
        code = line.split("//")[0].strip().rstrip(",").strip()
        if code:
            entries.append(code)
    return entries


def extract_dtypes(load_ts: str) -> dict[int, str]:
    """Type de tableau par index de bloc, d'après les `XxxArray.from(data[N]` de load.ts."""
    found = {}
    for kind, index in re.findall(r"(Uint8|Uint16|Int8|Int16|Float32)Array\.from\(data\[(\d+)\]", load_ts):
        found[int(index)] = TYPED_ARRAYS[kind]
    return found


def compare_order(actual: list[str]) -> list[str]:
    """Écarts d'ordre entre la table et save.ts, en phrases ; vide si tout correspond."""
    expected = [block.expr for block in layout.BLOCKS]
    problems = []
    matcher = difflib.SequenceMatcher(a=expected, b=actual, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        if tag in ("delete", "replace"):
            for i in range(i1, i2):
                block = layout.BLOCKS[i]
                if tag == "delete":
                    problems.append(f"bloc {i} retiré ({block.name}, « {block.expr} »)")
        if tag in ("insert", "replace"):
            for j in range(j1, j2):
                if tag == "insert":
                    problems.append(f"bloc ajouté en position {j} : « {actual[j]} »")
        if tag == "replace":
            for offset in range(max(i2 - i1, j2 - j1)):
                i, j = i1 + offset, j1 + offset
                old = f"bloc {i} ({layout.BLOCKS[i].name}, « {expected[i]} »)" if i < i2 else None
                new = f"« {actual[j]} » en position {j}" if j < j2 else None
                if old and new:
                    problems.append(f"{old} remplacé par {new}")
                elif old:
                    problems.append(f"{old} retiré")
                else:
                    problems.append(f"bloc ajouté : {new}")
    if len(actual) != layout.BLOCK_COUNT:
        problems.append(f"save.ts écrit {len(actual)} blocs, la table en attend {layout.BLOCK_COUNT}")
    return problems


def compare_dtypes(actual: dict[int, str]) -> list[str]:
    problems = []
    expected = {block.index: block.dtype for block in layout.cell_blocks()}
    for index in sorted(set(expected) | set(actual)):
        want, got = expected.get(index), actual.get(index)
        if want == got:
            continue
        name = layout.BLOCKS[index].name if index < layout.BLOCK_COUNT else "?"
        if got is None:
            problems.append(f"bloc {index} ({name}) : la table dit {want}, load.ts ne le relit plus en tableau typé")
        elif want is None:
            problems.append(f"bloc {index} ({name}) : load.ts le relit en {got}, la table ne le dit pas par cellule")
        else:
            problems.append(f"bloc {index} ({name}) : la table dit {want}, load.ts dit {got}")
    return problems


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Compare la table des blocs au code source de FMG.")
    parser.add_argument("--fmg", type=Path, help="dossier d'un clone de FMG")
    parser.add_argument("--save", type=Path, help="chemin de save.ts")
    parser.add_argument("--load", type=Path, help="chemin de load.ts")
    parser.add_argument("--json", action="store_true", help="rapport en JSON")
    args = parser.parse_args(argv)

    fmg_dir = args.fmg or (None if args.save else dev_fmg_dir())
    save_path = args.save or (fmg_dir / "src/services/io/save.ts" if fmg_dir else None)
    load_path = args.load or (fmg_dir / "src/services/io/load.ts" if fmg_dir else None)
    if not save_path or not save_path.is_file():
        print("ERREUR : save.ts introuvable. Donne --fmg <clone de FMG> ou --save <save.ts>.", file=sys.stderr)
        return 2

    try:
        order = compare_order(extract_map_data(save_path.read_text(encoding="utf-8")))
    except ValueError as error:
        print(f"ERREUR : {error}", file=sys.stderr)
        return 1
    dtypes = None
    if load_path and load_path.is_file():
        dtypes = compare_dtypes(extract_dtypes(load_path.read_text(encoding="utf-8")))

    ok = not order and not dtypes
    if args.json:
        print(json.dumps({"ok": ok, "supported": SUPPORTED_VERSION, "order": order, "dtypes": dtypes},
                         ensure_ascii=False, indent=2))
        return 0 if ok else 1

    matched = layout.BLOCK_COUNT - sum(1 for line in order if line.startswith("bloc ") and "ajouté" not in line)
    print(f"Table de la lib : FMG {SUPPORTED_VERSION}, {layout.BLOCK_COUNT} blocs")
    print(f"Ordre des blocs (save.ts) : {f'{layout.BLOCK_COUNT}/{layout.BLOCK_COUNT} conformes' if not order else f'{max(matched, 0)}/{layout.BLOCK_COUNT} conformes'}")
    for line in order:
        print(f"  - {line}")
    if dtypes is None:
        print("Types des tableaux par cellule : non vérifiés (load.ts non fourni)")
    else:
        count = len(layout.cell_blocks())
        print(f"Types des tableaux par cellule (load.ts) : "
              f"{f'{count}/{count} conformes' if not dtypes else f'{len(dtypes)} écart(s)'}")
        for line in dtypes:
            print(f"  - {line}")
    print("RÉSULTAT : " + ("la table correspond à cette version de FMG." if ok
                           else "la table ne correspond PAS : mettre la lib à jour avant toute écriture."))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
