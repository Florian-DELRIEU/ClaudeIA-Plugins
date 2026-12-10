#!/usr/bin/env python3
"""Applique une liste d'éditions à une sauvegarde FMG, avec toutes les règles communes.

Usage :
    python fmg_edit.py "Ma carte.map" --op '{"op": "rename", "args": ["burg", 47, "Port-Haut"]}'
    python fmg_edit.py "Ma carte.map" --ops editions.json --out "Ma carte_edit.map"
    python fmg_edit.py "Ma carte.map" --ops editions.json --dry-run
    python fmg_edit.py --list                      # les opérations disponibles et leurs paramètres

Une édition est un objet `{"op": nom, "args": [...], "kwargs": {...}}`. Une destination de
placement (marqueur, étiquette) s'écrit `{"burg": 47}`, `{"marker": 3}`, `{"cell": 7498}` ou
`{"x": 689.47, "y": 801.31}` : seule une position déjà connue de la carte est acceptée.

Déroulé (règles communes des skills qui écrivent) :
1. diagnostic de la carte source ; une erreur arrête tout ;
2. carte plus récente que la version supportée : rien sans `--allow-newer`, à ne passer qu'après
   la confirmation explicite de l'utilisateur ;
3. éditions dans l'ordre, par l'API de la lib ; la première refusée arrête tout ;
4. diagnostic du résultat en mémoire : ce qui apparaît par rapport à la source arrête tout ;
5. écriture dans un NOUVEAU fichier (`<nom>_edit-<AAAAMMJJ-HHMM>.map` par défaut), relu ensuite ;
6. rapport : éditions faites, blocs modifiés, avertissements (dont « économie à régénérer »).

Code de retour : 0 écrit ; 1 refusé (rien d'écrit) ; 2 fichier illisible ; 3 carte d'une
version plus ancienne (lecture seule) ; 4 carte plus récente, confirmation requise.
"""
from __future__ import annotations

import argparse
import inspect
import json
import sys
from pathlib import Path

from _common import bootstrap

bootstrap()

from fmg import FmgMap, MapError, annotations, economy, entities, events, layout, military, positions  # noqa: E402
from fmg.checks import has_errors, new_diagnostics, run_checks  # noqa: E402
from fmg.fmg_rules import EditError  # noqa: E402

ENTITY_OPS = (
    "rename", "recolor", "set_tags", "set_note", "set_locked", "set_emblem", "set_type", "set_expansionism",
    "set_burg_population", "set_burg_building", "set_burg_culture", "set_burg_group", "set_burg_port",
    "set_burg_link", "set_adjustments", "set_capital", "move_burg", "add_burg", "set_full_name", "set_form",
    "set_state_culture", "set_relation", "set_chronicle_entry", "remove_state", "add_state",
    "set_province_capital", "set_culture_ancestry", "set_culture_base", "set_culture_development",
    "set_religion_deity", "set_religion_form", "set_religion_expansion", "remove",
)
ANNOTATION_OPS = (
    "add_marker", "rename_marker", "set_marker_type", "set_marker_icon", "set_marker_flags",
    "set_marker_appearance", "move_marker", "remove_marker", "rename_item", "set_item_type", "recolor_item",
    "set_item_hidden", "set_journey_locked", "set_item_note", "set_item_tags", "remove_item", "add_label",
    "add_measurer", "remove_measurer", "set_legend", "remove_legend", "set_active_layers", "show_layers",
)
MILITARY_OPS = (
    "add_regiment", "set_regiment_units", "rename_regiment", "remove_regiment", "set_alert", "set_naval",
    "set_regiment_icon", "move_regiment", "set_regiment_base", "rotate_regiment", "split_regiment",
    "attach_regiment", "set_regiment_note", "set_regiment_tags", "set_unit_type", "rename_unit_type",
    "remove_unit_type",
)
ECONOMY_OPS = (
    "set_taxes", "set_corruption", "set_budget", "set_market_fee", "set_tariffs", "rename_good", "set_good_icon",
    "recolor_good", "set_good_price", "set_good_carriage", "set_good_development", "set_good_unit", "set_good_tags",
    "set_good_production", "add_good", "add_deposit", "remove_deposit", "rename_market", "recolor_market",
)
EVENT_OPS = ("add_event", "update_event", "remove_event", "set_event_note")  # histoire, FMG 1.159.0
OPERATIONS = ({name: getattr(entities, name) for name in ENTITY_OPS}
              | {name: getattr(events, name) for name in EVENT_OPS}
              | {name: getattr(economy, name) for name in ECONOMY_OPS}
              | {name: getattr(annotations, name) for name in ANNOTATION_OPS}
              | {name: getattr(military, name) for name in MILITARY_OPS})
POSITION_KEYS = {"burg", "marker", "cell", "x"}


def position_of(m: FmgMap, spec: dict) -> positions.Position:
    """`{"burg": 47}`, `{"marker": 3}`, `{"cell": 7498}` ou `{"x": …, "y": …}` → position du catalogue."""
    if "burg" in spec:
        burg = entities.get(m, "burg", spec["burg"])
        return positions.resolve(m, cell=burg["cell"], x=burg["x"], y=burg["y"])
    if "marker" in spec:
        marker = annotations.by_id(m.get("markers"), spec["marker"])
        if marker is None:
            raise EditError(f"Le marqueur n°{spec['marker']} n'existe pas.")
        return positions.resolve(m, cell=marker["cell"], x=marker["x"], y=marker["y"])
    if "cell" in spec:
        return positions.resolve(m, cell=spec["cell"])
    return positions.resolve(m, x=spec["x"], y=spec.get("y"))


def is_position(value) -> bool:
    return isinstance(value, dict) and bool(set(value) & POSITION_KEYS)


def checked_position(m: FmgMap, spec: dict) -> positions.Position:
    allowed = ({"x", "y"},) + tuple({key} for key in ("burg", "marker", "cell"))
    if set(spec) not in allowed:
        raise EditError(f"Destination {json.dumps(spec)} : écris {{\"burg\": n}}, {{\"marker\": n}}, "
                        "{\"cell\": n} ou {\"x\": …, \"y\": …}, sans mélanger.")
    return position_of(m, spec)


def bind(m: FmgMap, function, args: list, kwargs: dict) -> inspect.BoundArguments:
    """Relie les arguments JSON à la signature de l'opération ; seul un paramètre nommé
    `position` est une destination (un blason placé, qui a des clés `x` et `y`, n'en est pas une :
    revue C0.4 m4)."""
    if not isinstance(args, list) or not isinstance(kwargs, dict):
        raise EditError("Une édition s'écrit {\"op\": …, \"args\": [...], \"kwargs\": {...}}.")
    signature = inspect.signature(function)
    bound = signature.bind(m, *args, **kwargs)
    for name, value in bound.arguments.items():
        check_type(name, signature.parameters[name].annotation, value)
    if "position" in bound.arguments and is_position(bound.arguments["position"]):
        bound.arguments["position"] = checked_position(m, bound.arguments["position"])
    return bound


def check_type(name: str, annotation, value) -> None:
    """Types stricts à l'entrée JSON (revue C0.4 m5) : un booléen est `true` ou `false`, jamais le
    texte « false » (vrai en JavaScript) ; un numéro est un entier, jamais `true`."""
    if annotation in ("bool", "bool | None") and not (isinstance(value, bool) or (value is None and "None" in annotation)):
        raise EditError(f"{name} doit valoir true ou false (sans guillemets), pas {json.dumps(value, ensure_ascii=False)}.")
    if annotation in ("int", "int | None") and value is not None and (isinstance(value, bool) or not isinstance(value, int)):
        raise EditError(f"{name} doit être un nombre entier, pas {json.dumps(value, ensure_ascii=False)}.")
    if annotation in ("float", "int | float") and (isinstance(value, bool) or not isinstance(value, (int, float))):
        raise EditError(f"{name} doit être un nombre, pas {json.dumps(value, ensure_ascii=False)}.")


def parse_operations(args) -> list[dict]:
    ops: list[dict] = []
    if args.ops:
        loaded = json.loads(Path(args.ops).read_text(encoding="utf-8"))
        ops += loaded if isinstance(loaded, list) else [loaded]
    for text in args.op or []:
        ops.append(json.loads(text))
    for number, op in enumerate(ops, 1):
        if not isinstance(op, dict) or op.get("op") not in OPERATIONS:
            raise SystemExit(f"Édition n°{number} : opération inconnue {op.get('op') if isinstance(op, dict) else op!r}. "
                             "Liste : python fmg_edit.py --list")
    return ops


def list_operations() -> str:
    lines = []
    for name, function in OPERATIONS.items():
        signature = str(inspect.signature(function)).replace("(m, ", "(").replace("(m)", "()")
        summary = (function.__doc__ or "").strip().splitlines()[0]
        lines.append(f"{name}{signature}\n    {summary}")
    return "\n".join(lines)


def main(argv: list[str]) -> int:  # noqa: C901 - un déroulé linéaire, étape par étape
    parser = argparse.ArgumentParser(description="Applique des éditions à une sauvegarde FMG.")
    parser.add_argument("map", nargs="?")
    parser.add_argument("--op", action="append", help="une édition en JSON (répétable)")
    parser.add_argument("--ops", help="fichier JSON : une liste d'éditions")
    parser.add_argument("--out", help="fichier à écrire (doit ne pas exister)")
    parser.add_argument("--dry-run", action="store_true", help="tout vérifier sans rien écrire")
    parser.add_argument("--allow-newer", action="store_true",
                        help="carte plus récente : SEULEMENT après la confirmation explicite de l'utilisateur")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--list", action="store_true", help="liste les opérations")
    args = parser.parse_args(argv)
    if args.list:
        print(list_operations())
        return 0
    if not args.map:
        parser.error("donne le fichier .map")
    ops = parse_operations(args)
    if not ops:
        parser.error("aucune édition : --op ou --ops")

    report: dict = {"source": args.map, "operations": [], "written": None}

    def finish(code: int, message: str) -> int:
        report["code"], report["message"] = code, message
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=1))
        else:
            for line in report["operations"]:
                print(f"  ✓ {line}")
            print(message)
        return code

    try:
        source = FmgMap.load(args.map)
        m = FmgMap.load(args.map, allow_newer=args.allow_newer)
    except MapError as error:
        return finish(2, f"ILLISIBLE : {error}")

    before = run_checks(source)
    if source.version_status in ("older", "unknown"):
        return finish(3, f"LECTURE SEULE : {source.read_only_reason}")
    if has_errors(before):
        errors = "; ".join(d.render() for d in before if d.level == "error")
        return finish(1, f"REFUS : la carte source a des erreurs ({errors}). Rien n'est édité ; voir azgaars-reparer.")
    if not m.writable:
        code = 4 if source.version_status == "newer" else 1
        return finish(code, f"CONFIRMATION REQUISE : {m.read_only_reason}" if code == 4 else f"REFUS : {m.read_only_reason}")

    for number, op in enumerate(ops, 1):
        shown = [json.dumps(a, ensure_ascii=False) for a in op.get("args", [])]
        shown += [f"{k}={json.dumps(v, ensure_ascii=False)}" for k, v in op.get("kwargs", {}).items()]
        call = f"{op['op']}({', '.join(shown)})"
        try:
            bound = bind(m, OPERATIONS[op["op"]], op.get("args", []), op.get("kwargs", {}))
            result = OPERATIONS[op["op"]](*bound.args, **bound.kwargs)
        except (EditError, MapError, positions.PlacementError, entities.NotFound) as error:
            return finish(1, f"REFUS à l'édition n°{number} ({call}) : {error}\nRien n'est écrit.")
        except (TypeError, KeyError, ValueError, IndexError, AttributeError) as error:
            detail = f"{type(error).__name__} : {error}"
            return finish(1, f"REFUS à l'édition n°{number} ({call}) : arguments invalides ({detail}). "
                             "Vérifie avec --list.\nRien n'est écrit.")
        report["operations"].append(call + (f" → {result}" if result is not None else ""))

    try:
        data = m.to_bytes()
    except MapError as error:
        return finish(1, f"REFUS à l'écriture : {error}\nRien n'est écrit.")
    edited = FmgMap(data)
    regressions = new_diagnostics(before, run_checks(edited))
    if regressions:
        listing = "; ".join(d.render() for d in regressions)
        return finish(1, f"REFUS : l'édition ferait apparaître : {listing}\nRien n'est écrit.")
    changed = [i for i in range(layout.BLOCK_COUNT) if i != 0 and edited.raw_block(i) != source.raw_block(i)]
    report["changed_blocks"] = {str(i): layout.BLOCKS[i].name for i in changed}

    if args.dry_run:
        return finish(0, f"ESSAI : tout passe ; blocs qui changeraient : {', '.join(map(str, changed)) or 'aucun'}. "
                         "Rien n'est écrit.")
    out = Path(args.out) if args.out else m.default_output_path()
    try:
        warnings = m.save(out)
        written = FmgMap.load(out)
    except MapError as error:
        return finish(1, f"REFUS à l'écriture : {error}")
    if out.read_bytes() != data or new_diagnostics(before, run_checks(written)):
        return finish(1, f"ALERTE : le fichier écrit ({out}) ne se relit pas comme prévu ; ne l'utilise pas.")
    report["written"], report["warnings"] = str(out), warnings
    lines = [f"ÉCRIT : {out}", f"Blocs modifiés : {', '.join(f'{i} ({layout.BLOCKS[i].name})' for i in changed) or 'aucun'}"]
    lines += warnings
    lines.append("Contrôle final : ouvre ce fichier dans FMG et vérifie le résultat (positions et voisinages ne "
                 "sont vérifiables que là).")
    return finish(0, "\n".join(lines))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
