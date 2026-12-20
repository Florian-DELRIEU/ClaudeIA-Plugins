#!/usr/bin/env python3
"""Extrait une famille de données d'une sauvegarde FMG, en JSON ou en CSV.

Usage :
    python fmg_extract.py "Ma carte.map" states
    python fmg_extract.py "Ma carte.map" burgs --state 3 --format csv --out villes.csv
    python fmg_extract.py "Ma carte.map" regiments --state 3
    python fmg_extract.py "Ma carte.map" block:markets          # un bloc brut de la table

`--out` écrit un NOUVEAU fichier (.json ou .csv) : un fichier existant, ou un nom en .map ou .gz,
est refusé.

Familles : states, burgs, provinces, cultures, religions, regiments, units, markers, zones,
markets, goods, journeys, events (histoire, la Chronique), biomes, name_bases (bases de noms), notes,
positions, snapshot, block:<nom>.

Une carte plus ancienne (à partir de la 1.108) est lue à travers une conversion en mémoire.

Les populations sont en habitants et les effectifs en hommes (la conversion depuis les points
de la carte est faite ici). Lecture seule.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

from _common import bootstrap

bootstrap()

from fmg import FmgMap, MapError, analysis, annotations, economy, entities, events, layout, military, positions  # noqa: E402


def _names(items) -> dict[int, str]:
    return {e["i"]: e.get("name") for e in items if isinstance(e, dict) and "i" in e}


def states(m, state=None):
    computed = economy.is_computed(m)
    rows = []
    for s in entities.states(m):
        if state is not None and s["i"] != state:
            continue
        finance = s.get("economy") or {}
        rows.append({
            "i": s["i"], "name": s.get("name"), "fullName": s.get("fullName"), "form": s.get("form"),
            "formName": s.get("formName"), "type": s.get("type"), "color": s.get("color"),
            "capital": (entities.capital_of(m, s) or {}).get("name"), "capitalId": s.get("capital"),
            "culture": s.get("culture"), "population": entities.state_inhabitants(m, s),
            "cells": s.get("cells"), "area": s.get("area"), "burgs": s.get("burgs"),
            "provinces": len(analysis.state_provinces(m, s)),
            "regiments": len(s.get("military") or []), "troops": military.state_troops(m, s),
            "alert": s.get("alert"), "upkeepSet": s.get("upkeep"), "expansionism": s.get("expansionism"),
            "salesTax": finance.get("salesTax"), "pollTax": finance.get("pollTax"),
            "treasury": finance.get("treasury") if computed else None,
            "collected": finance.get("collected") if computed else None,
            "tags": s.get("tags") or [], "note": s.get("note", ""),
        })
    return rows


def burgs(m, state=None):
    computed = economy.is_computed(m)
    state_names, culture_names = _names(m.get("states")), _names(m.get("cultures"))
    rows = []
    for b in entities.burgs(m):
        if state is not None and (b.get("state") or 0) != state:
            continue
        rows.append({
            "i": b["i"], "name": b.get("name"), "state": b.get("state") or 0,
            "stateName": state_names.get(b.get("state") or 0), "culture": culture_names.get(b.get("culture")),
            "population": entities.burg_inhabitants(m, b), "capital": bool(b.get("capital")),
            "port": bool(b.get("port")), "type": b.get("type"), "group": b.get("group"),
            "citadel": bool(b.get("citadel")), "walls": bool(b.get("walls")), "plaza": bool(b.get("plaza")),
            "temple": bool(b.get("temple")), "shanty": bool(b.get("shanty")),
            "cell": b.get("cell"), "x": b.get("x"), "y": b.get("y"),
            "product": b.get("product") if computed else None,
            "treasury": b.get("treasury") if computed else None,
            "adjustments": b.get("adjustments") or [], "tags": b.get("tags") or [], "note": b.get("note", ""),
        })
    return rows


def provinces(m, state=None):
    state_names, burg_names = _names(m.get("states")), _names(m.get("burgs"))
    return [{"i": p["i"], "name": p.get("name"), "fullName": p.get("fullName"), "formName": p.get("formName"),
             "state": p.get("state"), "stateName": state_names.get(p.get("state")),
             "capital": burg_names.get(p.get("burg")) if p.get("burg") else None, "color": p.get("color"),
             "tags": p.get("tags") or [], "note": p.get("note", "")}
            for p in entities.provinces(m) if state is None or p.get("state") == state]


def cultures(m, state=None):
    return [{"i": c["i"], "name": c.get("name"), "type": c.get("type"), "base": c.get("base"),
             "color": c.get("color"), "expansionism": c.get("expansionism"), "development": c.get("development"),
             "center": c.get("center"), "tags": c.get("tags") or [], "note": c.get("note", "")}
            for c in entities.cultures(m)]


def religions(m, state=None):
    culture_names = _names(m.get("cultures"))
    return [{"i": r["i"], "name": r.get("name"), "type": r.get("type"), "form": r.get("form"),
             "deity": r.get("deity"), "culture": culture_names.get(r.get("culture")), "color": r.get("color"),
             "expansion": r.get("expansion"), "center": r.get("center"),
             "tags": r.get("tags") or [], "note": r.get("note", "")}
            for r in entities.religions(m)]


def regiments(m, state=None):
    return military.regiments(m, state)


def units(m, state=None):
    """Types d'unités, avec leur puissance calculée (`power` : tirée de attack, defense, speed, range
    et morale) et leurs climats de Köppen éventuels (`koppen`, FMG 1.163)."""
    return [{**{k: v for k, v in unit.items()}, "power": round(military.unit_power(unit), 3)}
            for unit in military.unit_types(m)]


def event_list(m, state=None):
    """L'histoire de la carte (Chronique, FMG 1.159) ; la rediffusion d'une bataille jouée n'est pas
    sortie (`played` dit si elle existe)."""
    names = _names(m.get("states"))
    side = lambda ids: [names.get(i, f"état {i}") for i in ids or []]  # noqa: E731
    rows = []
    for e in events.events(m):
        if state is not None and state not in events.states_of(e):
            continue
        row = {"i": e.get("i"), "type": e.get("type"), "name": e.get("name"), "start": e.get("start"),
               "end": e.get("end"), "ongoing": "end" not in e, "parent": e.get("parent")}
        if e.get("type") in ("war", "battle"):
            row.update(attackers=side(e.get("attackers")), defenders=side(e.get("defenders")))
        if e.get("type") == "battle":
            row.update(winner=e.get("winner"), status=e.get("status"), cell=e.get("cell"), x=e.get("x"), y=e.get("y"),
                       played="replay" in e,
                       regiments=[f"{r.get('state')}-{r.get('i')}" for r in e.get("regiments") or []])
        if e.get("type") == "vassalage":
            row.update(suzerain=names.get(e.get("suzerain")), vassal=names.get(e.get("vassal")))
        if e.get("type") in ("alliance", "custom") and e.get("states"):
            row["states"] = side(e.get("states"))
        row.update(tags=e.get("tags") or [], generated=bool(e.get("auto")), note=e.get("note", ""))
        rows.append(row)
    return rows


def markers(m, state=None):
    return [{"i": k.get("i"), "name": k.get("name"), "type": k.get("type"), "icon": k.get("icon"),
             "cell": k.get("cell"), "x": k.get("x"), "y": k.get("y"), "tags": k.get("tags") or [],
             "note": k.get("note", "")} for k in annotations.markers(m)]


def zones(m, state=None):
    return [{"i": z.get("i"), "name": z.get("name"), "type": z.get("type"), "cells": len(z.get("cells") or []),
             "color": z.get("color"), "impassable": bool(z.get("impassable")), "tags": z.get("tags") or [],
             "note": z.get("note", "")}
            for z in annotations.zones(m)]


def markets(m, state=None):
    burg_names, owner = _names(m.get("burgs")), economy.market_state(m)
    good_names = {i: g.get("name") for i, g in economy.goods(m).items()}
    rows = []
    for market in economy.markets(m):
        if state is not None and owner[market["i"]] != state:
            continue
        stocked = {good_names.get(int(g), g): e for g, e in (market.get("goods") or {}).items() if e.get("stock")}
        rows.append({"i": market["i"], "name": market.get("name"), "center": burg_names.get(market.get("centerBurgId")),
                     "centerId": market.get("centerBurgId"), "state": owner[market["i"]],
                     "goodsInStock": len(stocked), "stock": stocked})
    return rows


def goods(m, state=None):
    return [{"i": g["i"], "name": g.get("name"), "value": g.get("value"), "unit": g.get("unit"),
             "carriage": g.get("carriage"), "tags": g.get("tags") or [], "distribution": g.get("distribution"),
             "deposits": g.get("deposits")} for g in economy.goods(m).values()]


def biomes(m, state=None):
    """Biomes de la carte, avec leur nombre de cellules et leurs règles de climat (Köppen, FMG 1.163)."""
    counts: dict[int, int] = {}
    for value in m.get("cell_biome"):
        counts[value] = counts.get(value, 0) + 1
    return [{"i": b.get("i"), "name": b.get("name"), "color": b.get("color"), "cells": counts.get(b.get("i"), 0),
             "habitability": b.get("habitability"), "cost": b.get("cost"), "types": b.get("types") or [],
             "rules": b.get("rules") or [], "removed": bool(b.get("removed")), "note": b.get("note", "")}
            for b in entities.biomes(m)]


def name_bases(m, state=None):
    """Bases de noms : identifiant (celui de `set_culture_base`), et cultures qui s'en servent."""
    used: dict[str, list[str]] = {}
    for c in entities.cultures(m):
        used.setdefault(c.get("base"), []).append(c.get("name"))
    return [{**base, "cultures": used.get(base["id"], [])} for base in entities.name_bases(m)]


def journeys(m, state=None):
    return [{"i": j.get("i"), "name": j.get("name"), "type": j.get("type"), "note": j.get("note", ""),
             "segments": [{"i": s.get("i"), "name": s.get("name"), "transport": s.get("transport"),
                           "from": s.get("from"), "to": s.get("to"), "distance": s.get("distance"),
                           "duration": s.get("duration"), "points": len(s.get("points") or [])}
                          for s in j.get("segments") or []]} for j in annotations.journeys(m)]


def notes(m, state=None):
    return annotations.notes(m)


def position_list(m, state=None):
    return [p._asdict() for p in positions.catalogue(m)]


def snapshot(m, state=None):
    return analysis.strategic_snapshot(m)


FAMILIES = {
    "states": states, "burgs": burgs, "provinces": provinces, "cultures": cultures, "religions": religions,
    "regiments": regiments, "units": units, "markers": markers, "zones": zones, "markets": markets,
    "goods": goods, "journeys": journeys, "events": event_list, "biomes": biomes, "name_bases": name_bases,
    "notes": notes, "positions": position_list, "snapshot": snapshot,
}


DATA_URI_LIMIT = 120


def shorten_data_uris(value):
    """Une icône personnalisée est une image en data-URI de plusieurs dizaines de Ko : on n'en
    garde que le début, pour ne jamais l'afficher en entier."""
    if isinstance(value, str) and value.startswith("data:") and len(value) > DATA_URI_LIMIT:
        return f"{value[:60]}… ({len(value)} caractères, tronqué)"
    if isinstance(value, dict):
        return {key: shorten_data_uris(item) for key, item in value.items()}
    if isinstance(value, list):
        return [shorten_data_uris(item) for item in value]
    return value


def to_csv(rows) -> str:
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("cette famille n'est pas tabulaire : utilise --format json")
    columns: list[str] = []
    for row in rows:
        columns += [key for key in row if key not in columns]
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(columns)
    for row in rows:
        writer.writerow([json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else ("" if v is None else v)
                         for v in (row.get(column) for column in columns)])
    return buffer.getvalue()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Extrait des données d'une sauvegarde FMG.")
    parser.add_argument("map")
    parser.add_argument("what", help="famille (states, burgs, regiments…) ou block:<nom>")
    parser.add_argument("--state", type=int, help="ne garder que cet état (numéro)")
    parser.add_argument("--format", choices=("json", "csv"), default="json")
    parser.add_argument("--out", type=Path, help="fichier de sortie (sinon la sortie standard)")
    args = parser.parse_args(argv)

    try:
        m = FmgMap.load(args.map)
        if args.what.startswith("block:"):
            data = m.get(args.what[6:])
            if layout.block(args.what[6:]).kind == layout.SVG:
                raise MapError("Le bloc SVG est un vestige que FMG ne relit pas : rien à en extraire.")
        elif args.what in FAMILIES:
            data = FAMILIES[args.what](m, args.state)
        else:
            print(f"Famille inconnue : {args.what}. Choix : {', '.join(FAMILIES)}, block:<nom>.", file=sys.stderr)
            return 1
        data = shorten_data_uris(data)
        text = to_csv(data) if args.format == "csv" else json.dumps(data, ensure_ascii=False, indent=1)
    except (MapError, KeyError, ValueError) as error:
        print(f"ERREUR : {error}", file=sys.stderr)
        return 2
    if args.out:
        if args.out.name.lower().endswith((".map", ".gz")):
            print(f"REFUS : {args.out} a l'extension d'une carte ; une extraction s'écrit en .json ou .csv.",
                  file=sys.stderr)
            return 2
        try:
            # jamais d'écrasement (D11) : "xb" refuse un fichier existant, la carte source comprise
            with open(args.out, "xb") as stream:
                # UTF-8 strict impossible si une note porte une moitié de caractère : on l'écrit échappée
                stream.write(text.encode("utf-8", errors="backslashreplace"))
        except FileExistsError:
            print(f"REFUS : {args.out} existe déjà ; je n'écrase jamais un fichier. Choisis un autre nom.",
                  file=sys.stderr)
            return 2
        except OSError as error:
            print(f"ERREUR : impossible d'écrire {args.out} : {error}", file=sys.stderr)
            return 2
        count = len(data) if isinstance(data, list) else 1
        print(f"{args.what} : {count} élément(s) écrits dans {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
