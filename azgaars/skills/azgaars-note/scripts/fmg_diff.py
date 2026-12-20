#!/usr/bin/env python3
"""Compare deux sauvegardes FMG : quels blocs diffèrent, puis le détail champ par champ.

Usage :
    python fmg_diff.py "Avant.map" "Après.map"
    python fmg_diff.py "Avant.map" "Après.map" --blocks-only
    python fmg_diff.py "Avant.map" "Après.map" --max 200 --json

Le bloc 0 (en-tête, date du jour) et le bloc 5 (SVG, jamais relu par FMG) changent à presque
chaque sauvegarde : ils sont signalés à part. Lecture seule.
"""
from __future__ import annotations

import argparse
import json
import sys

from _common import bootstrap

bootstrap()

from fmg import FmgMap, MapError, layout  # noqa: E402

NOISE = {0: "en-tête : la date change à chaque sauvegarde", 5: "SVG : vestige que FMG ne relit pas"}


def short(value, limit: int = 70) -> str:
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def keyed(items) -> dict | None:
    """Tableau d'entités non indexé par position → dictionnaire par `i`, si les `i` sont uniques."""
    if not items or not all(isinstance(item, dict) and "i" in item for item in items):
        return None
    result = {item["i"]: item for item in items}
    return result if len(result) == len(items) else None


def walk(a, b, path: str, out: list[str]) -> None:
    if type(a) is not type(b) and not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
        out.append(f"{path} : {short(a)} → {short(b)}")
    elif isinstance(a, dict):
        for key in list(a) + [k for k in b if k not in a]:
            if key not in b:
                out.append(f"{path}.{key} : supprimé (était {short(a[key])})")
            elif key not in a:
                out.append(f"{path}.{key} : ajouté = {short(b[key])}")
            else:
                walk(a[key], b[key], f"{path}.{key}", out)
    elif isinstance(a, list):
        ka, kb = keyed(a), keyed(b)
        if ka is not None and kb is not None and (len(a) != len(b) or [x["i"] for x in a] != [x["i"] for x in b]):
            for identifier in list(ka) + [k for k in kb if k not in ka]:
                if identifier not in kb:
                    out.append(f"{path}[i={identifier}] : supprimé ({short(ka[identifier].get('name', ka[identifier]), 40)})")
                elif identifier not in ka:
                    out.append(f"{path}[i={identifier}] : ajouté = {short(kb[identifier])}")
                else:
                    walk(ka[identifier], kb[identifier], f"{path}[i={identifier}]", out)
            return
        if len(a) != len(b):
            out.append(f"{path} : {len(a)} éléments → {len(b)}")
        for position, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{position}]", out)
        for position in range(len(a), len(b)):
            out.append(f"{path}[{position}] : ajouté = {short(b[position])}")
    elif a != b:
        out.append(f"{path} : {short(a)} → {short(b)}")


def block_detail(block: layout.Block, a: FmgMap, b: FmgMap) -> list[str]:
    if block.kind == layout.JSON:
        out: list[str] = []
        walk(a.get(block.index), b.get(block.index), block.name, out)
        return out
    if block.kind == layout.CSV:
        va, vb = a.get(block.index), b.get(block.index)
        if len(va) != len(vb):
            return [f"{block.name} : {len(va)} cellules → {len(vb)}"]
        return [f"{block.name}[cellule {cell}] : {x} → {y}" for cell, (x, y) in enumerate(zip(va, vb)) if x != y]
    ra, rb = a.raw(block.index), b.raw(block.index)
    if block.kind == layout.SVG:
        return [f"{block.name} : {len(ra)} octets → {len(rb)}"]
    if block.name == "header":
        fields = ("version", "licence", "date", "graine", "largeur", "hauteur", "identifiant")
        return [f"header.{name} : {x} → {y}" for name, x, y in
                zip(fields, ra.decode("utf-8", "replace").split("|"), rb.decode("utf-8", "replace").split("|")) if x != y]
    return [f"{block.name} : {short(ra.decode('utf-8', 'replace'))} → {short(rb.decode('utf-8', 'replace'))}"]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Compare deux sauvegardes FMG.")
    parser.add_argument("before")
    parser.add_argument("after")
    parser.add_argument("--blocks-only", action="store_true", help="seulement la liste des blocs différents")
    parser.add_argument("--max", type=int, default=40, help="lignes de détail par bloc (40 par défaut)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    try:
        a, b = FmgMap.load(args.before), FmgMap.load(args.after)
        if not a.readable or not b.readable:
            message = (f"Comparaison impossible bloc à bloc : {a.block_count} blocs ({a.version_text}) "
                       f"contre {b.block_count} ({b.version_text}). "
                       f"{(b if a.readable else a).read_only_reason or ''}".rstrip())
            print(json.dumps({"comparable": False, "message": message}, ensure_ascii=False) if args.json else message)
            return 1
        different = [i for i in range(layout.BLOCK_COUNT) if a.raw(i) != b.raw(i)]
        details = {} if args.blocks_only else {i: block_detail(layout.BLOCKS[i], a, b) for i in different}
    except MapError as error:
        print(f"ILLISIBLE : {error}")
        return 2

    converted = [m.version_text for m in (a, b) if m.converted]
    if converted and not args.json:
        print(f"Carte(s) {', '.join(converted)} convertie(s) en mémoire à la forme actuelle avant la comparaison : "
              "une différence peut venir du changement de version.")
    if args.json:
        print(json.dumps({
            "comparable": True,
            "converted": converted,
            "blocks": different,
            "names": {str(i): layout.BLOCKS[i].name for i in different},
            "details": {str(i): {"count": len(lines), "lines": lines[: args.max]} for i, lines in details.items()},
        }, ensure_ascii=False, indent=1))
        return 0

    if not different:
        print("Les deux cartes sont identiques, bloc pour bloc.")
        return 0
    print(f"Blocs différents : {', '.join(map(str, different))}")
    for index in different:
        block = layout.BLOCKS[index]
        note = f" — {NOISE[index]}" if index in NOISE else ""
        print(f"\nBloc {index} ({block.name}, {layout.CATEGORY_LABELS[block.category]}){note}")
        if args.blocks_only:
            continue
        lines = details[index]
        for line in lines[: args.max]:
            print(f"  {line}")
        if len(lines) > args.max:
            print(f"  … et {len(lines) - args.max} autres différences (--max pour en voir plus)")
        if not lines:
            print("  mêmes données, écrites autrement (ordre des clés)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
