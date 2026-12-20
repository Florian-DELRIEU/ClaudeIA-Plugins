#!/usr/bin/env python3
"""Résumé d'une sauvegarde FMG : version, tailles, comptages, états, état de l'économie.

Usage :
    python fmg_info.py "Ma carte.map"
    python fmg_info.py "Ma carte.map" --json
    python fmg_info.py "Ma carte.map" --states 20     # nombre d'états détaillés (10 par défaut)

Lecture seule. Code de retour : 0, ou 2 si le fichier est illisible.
"""
from __future__ import annotations

import argparse
import json
import sys

from _common import bootstrap

bootstrap()

from fmg import SUPPORTED_VERSION, FmgMap, MapError, annotations, economy, entities, layout, military  # noqa: E402
from fmg.checks import has_errors, run_checks  # noqa: E402


def number(value) -> str:
    """Entier avec espaces fines entre les milliers : 1 029."""
    return f"{value:,}".replace(",", " ")


def collect(m: FmgMap, top: int) -> dict:
    info = {
        "file": str(m.path) if m.path else None,
        "version": m.version_text,
        "status": m.version_status,
        "supported": SUPPORTED_VERSION,
        "blocks": m.block_count,
        "writable": m.writable,
        "read_only_reason": m.read_only_reason,
    }
    if m.converted:
        info["conversion_remarks"] = m.conversion_remarks
    if not m.readable:
        return info
    diagnostics = run_checks(m)
    info["errors"] = [d.render() for d in diagnostics if d.level == "error"]
    info["warnings"] = [d.render() for d in diagnostics if d.level == "warning"]
    if has_errors(diagnostics):
        return info  # une carte abîmée ne se résume pas : voir fmg_check

    states = entities.states(m)
    burgs = entities.burgs(m)
    regiments = military.regiments(m)
    zones = annotations.zones(m)
    cal = entities.calendar(m)
    scale = entities.population_scale(m)
    all_states = m.get("states")
    neutral = all_states[0] if all_states and isinstance(all_states[0], dict) else {}
    info.update({
        "name": entities.map_name(m),
        "seed": m.header.get("seed"),
        "size": [int(m.header["width"]), int(m.header["height"])],
        "saved": m.header.get("date"),
        "year": cal.get("year"),
        "era": cal.get("era"),
        "cells": m.cells,
        "grid_cells": m.grid_cells,
        "population_scale": scale,
        "urbanization_rate": entities.urbanization_rate(m),
        "counts": {
            "states": len(states),
            "burgs": len(burgs),
            "provinces": len(entities.provinces(m)),
            "cultures": len(entities.cultures(m)),
            "religions": len(entities.religions(m)),
            "regiments": len(regiments),
            "troops": sum(r["troops"] for r in regiments),
            "zones": len(zones),
            "rebels": len([z for z in zones if z.get("type") == "Rebels"]),
            "markets": len(m.get("markets")),
            "deals": len(m.get("deals")),
            "markers": len(m.get("markers")),
            "journeys": len(m.get("journeys")),
            "measurers": len(m.get("measurers")),
            "added_labels": len(m.get("added_labels")),
            "legends": len(m.get("legends")),
            "goods": len(economy.goods(m)),
            "notes": len(annotations.notes(m)),
            "events": len(m.get("events")),
            "wars": len([e for e in m.get("events") if e.get("type") == "war" and "end" not in e]),
            "battles": len([e for e in m.get("events") if e.get("type") == "battle"]),
        },
        "population": sum(entities.state_inhabitants(m, s) for s in states) + entities.state_inhabitants(m, neutral),
        "economy_computed": economy.is_computed(m),
        "active_layers": annotations.active_layers(m),
    })
    ranked = sorted(states, key=lambda s: -entities.state_inhabitants(m, s))[:top]
    info["states"] = [{
        "i": s["i"],
        "name": s.get("name"),
        "form": s.get("formName") or s.get("form"),
        "capital": (entities.capital_of(m, s) or {}).get("name"),
        "population": entities.state_inhabitants(m, s),
        "burgs": s.get("burgs"),
        "regiments": len(s.get("military") or []),
        "troops": military.state_troops(m, s),
        "treasury": (s.get("economy") or {}).get("treasury") if info["economy_computed"] else None,
    } for s in ranked]
    return info


def render(info: dict) -> str:
    status = {"supported": "supportée", "older": f"plus ancienne que {info['supported']}",
              "newer": f"plus récente que {info['supported']}", "unknown": "illisible"}[info["status"]]
    lines = [f"Version {info['version']} ({status}), {info['blocks']} blocs — "
             + ("éditable" if info["writable"] else "LECTURE SEULE")]
    if not info["writable"] and info.get("read_only_reason"):
        lines.append(info["read_only_reason"])
    if "counts" not in info:
        for error in info.get("errors", []):
            lines.append(f"ERREUR {error}")
        if info.get("errors"):
            lines.append("Carte abîmée : pas de résumé. Lance fmg_check.py pour le détail.")
        return "\n".join(lines)

    c = info["counts"]
    lines.insert(0, f"{info['name'] or '(carte sans nom)'} — {info['size'][0]}×{info['size'][1]}, graine {info['seed']}, "
                    f"enregistrée le {info['saved']}")
    lines += [
        f"Année {info['year']} ({info['era']})" if info.get("year") is not None else "Année non renseignée",
        f"États : {number(c['states'])} · Villes : {number(c['burgs'])} · Provinces : {number(c['provinces'])} · "
        f"Cultures : {number(c['cultures'])} · Religions : {number(c['religions'])}",
        f"Régiments : {number(c['regiments'])} ({number(c['troops'])} hommes) · Zones : {number(c['zones'])} "
        f"(dont rebelles : {c['rebels']}) · Marchés : {number(c['markets'])} · Marqueurs : {number(c['markers'])}",
        f"Voyages : {c['journeys']} · Règles : {c['measurers']} · Étiquettes ajoutées : {c['added_labels']} · "
        f"Légendes : {c['legends']} · Biens : {c['goods']} · Notes : {number(c['notes'])}",
        f"Histoire : {number(c['events'])} événements, dont {c['wars']} guerre(s) en cours et {c['battles']} bataille(s)",
        f"Population : {number(info['population'])} habitants (1 point = {number(round(info['population_scale']))} habitants)",
        f"Cellules : {number(info['cells'])} (grille : {number(info['grid_cells'])})",
    ]
    if info["economy_computed"]:
        lines.append(f"Économie : calculée ({number(c['deals'])} échanges)")
    else:
        lines.append("Économie : NON CALCULÉE — les valeurs économiques sont absentes, pas nulles "
                     "(dans FMG : Tools → Regenerate → Economy)")
    lines.append("")
    lines.append(f"Les {len(info['states'])} états les plus peuplés :")
    for s in info["states"]:
        treasury = f", trésor {s['treasury']}" if s["treasury"] is not None else ""
        lines.append(f"  {s['i']:>3}  {s['name']} ({s['form']}) — capitale {s['capital']}, {number(s['population'])} hab., "
                     f"{s['burgs']} villes, {s['regiments']} régiments ({number(s['troops'])} hommes){treasury}")
    lines.append("")
    if info.get("conversion_remarks"):
        lines.append("Ancienne carte, lue à travers une conversion en mémoire. À savoir :")
        lines += [f"  - {remark}" for remark in info["conversion_remarks"]]
    for warning in info.get("warnings", []):
        lines.append(f"Avertissement {warning}")
    lines.append("Diagnostic : aucune erreur." if not info.get("errors") else "Diagnostic : ERREURS, voir fmg_check.py.")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Résumé d'une sauvegarde FMG.")
    parser.add_argument("map")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--states", type=int, default=10, help="nombre d'états détaillés")
    args = parser.parse_args(argv)
    try:
        info = collect(FmgMap.load(args.map), args.states)
    except MapError as error:
        print(f"ILLISIBLE : {error}")
        return 2
    print(json.dumps(info, ensure_ascii=False, indent=2) if args.json else render(info))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
