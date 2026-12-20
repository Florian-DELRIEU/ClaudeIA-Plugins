#!/usr/bin/env python3
"""Rapport de force avant une bataille, et batailles déjà livrées, d'après une sauvegarde FMG 1.163.

Usage :
    python fmg_bataille.py "Ma carte.map" --attaquants 6:2 6:1 --defenseurs 21:0
    python fmg_bataille.py "Ma carte.map" --attaquants 6 --defenseurs 21:0 --json
    python fmg_bataille.py "Ma carte.map" --batailles [--state 21]

Un camp est une liste de régiments `état:régiment`, ou `état` seul pour tous ses régiments. Le
premier régiment de chaque camp sert, comme dans FMG, à choisir le genre de bataille ; le lieu est
celui du premier défenseur.

Ce que l'outil calcule comme FMG (comparé à son code) : la puissance de combat de chaque régiment
(troupes × puissance du type × racine de l'entretien de l'état), la part de chaque camp, la taille
des bataillons. Ce qu'il **estime** à partir des règles du wiki : le genre de bataille (le relief,
les rivières et la géométrie fine du champ ne sont pas dans le fichier) et les seuils de décision des
généraux. Le déroulé réel ne se connaît qu'en jouant la bataille dans FMG. Lecture seule.
"""
from __future__ import annotations

import argparse
import json
import math
import sys

from _common import bootstrap

bootstrap()

from fmg import FmgMap, MapError, entities, events, military  # noqa: E402
from fmg.entities import population_scale  # noqa: E402

COVER_TYPES = {"forest", "wetland"}  # wiki, Battle types, Ambush : un biome se reconnaît à ses types (FMG 1.163)
TYPES_FR = {"field": "bataille rangée", "naval": "bataille navale", "air": "bataille aérienne",
            "landing": "débarquement", "siege": "siège", "bombardment": "bombardement", "ambush": "embuscade"}
WEATHER_FR = {"clear": "temps clair", "rain": "pluie", "heavyRain": "forte pluie", "snow": "neige", "fog": "brouillard"}


def parse_side(m, specs: list[str]) -> list[dict]:
    states = m.get("states")
    chosen = []
    for spec in specs:
        state_part, _, regiment_part = spec.partition(":")
        if not state_part.isdigit() or (regiment_part and not regiment_part.isdigit()):
            raise MapError(f"« {spec} » : écris état:régiment (6:2) ou état seul (6).")
        state_id = int(state_part)
        if not 0 < state_id < len(states) or not isinstance(states[state_id], dict) or states[state_id].get("removed"):
            raise MapError(f"L'état n°{state_id} n'existe pas.")
        regiments = states[state_id].get("military") or []
        if regiment_part:
            found = [r for r in regiments if r.get("i") == int(regiment_part)]
            if not found:
                raise MapError(f"Le régiment {state_id}-{regiment_part} n'existe pas.")
            chosen += found
        else:
            chosen += regiments
    if not chosen:
        raise MapError("Un camp n'a aucun régiment.")
    return chosen


def side_report(m, regiments: list[dict]) -> dict:
    scale = population_scale(m)
    states = m.get("states")
    rows, men_by_unit = [], {}
    for r in regiments:
        troops = military.regiment_troops(m, r)
        for unit, men in troops.items():
            men_by_unit[unit] = men_by_unit.get(unit, 0) + men
        state = states[r["state"]]
        rows.append({"id": f"{r['state']}-{r['i']}", "name": r.get("name"), "state": state.get("name"),
                     "naval": bool(r.get("n")), "men": military.to_troops(r.get("a"), scale), "units": troops,
                     "power": round(military.regiment_power(m, r), 3),
                     "upkeep": round(military.upkeep(m, state), 3),
                     "battleUpkeep": round(military.battle_upkeep(m, state), 3)})
    return {"regiments": rows, "men": sum(row["men"] for row in rows), "units": men_by_unit,
            "power": round(sum(row["power"] for row in rows), 3)}


def unit_kinds(m, regiment: dict) -> list[str]:
    """`Military.getUnitTypes` : genres des types dont le régiment a des troupes."""
    by_name = {u["name"]: u.get("type") for u in military.unit_types(m)}
    return [by_name.get(name) for name, count in (regiment.get("u") or {}).items() if count and count > 0]


def battle_place(m, defender: dict) -> dict:
    cell = defender.get("cell")
    burg_id = m.get("cell_burg")[cell] if isinstance(cell, int) and 0 <= cell < m.cells else 0
    burgs = m.get("burgs")
    burg = burgs[burg_id] if burg_id and burg_id < len(burgs) and isinstance(burgs[burg_id], dict) else None
    biome_id = m.get("cell_biome")[cell] if isinstance(cell, int) and 0 <= cell < m.cells else 0
    ground = next((b for b in entities.biomes(m) if b.get("i") == biome_id), {})
    biome = ground.get("name", "?")
    routes = m.get("cell_routes") or {}
    return {"cell": cell, "burg": burg.get("name") if burg else None, "walls": bool(burg and burg.get("walls")),
            "port": bool(burg and burg.get("port")), "citadel": bool(burg and burg.get("citadel")),
            "biome": biome, "cover": bool(COVER_TYPES & set(ground.get("types") or [])), "road": str(cell) in routes and bool(routes[str(cell)]),
            "river": bool(m.get("cell_r")[cell]) if isinstance(cell, int) and 0 <= cell < m.cells else False}


def battle_type(m, attacker: dict, defender: dict, place: dict, ratio: float) -> tuple[str, str]:
    """Genre de bataille, dans l'ordre du wiki (Battle Simulator, *Battle process*), d'après les deux
    premiers régiments et les seuls types dont ils ont des troupes."""
    a_kinds, d_kinds = unit_kinds(m, attacker), unit_kinds(m, defender)
    a_naval, d_naval = bool(attacker.get("n")), bool(defender.get("n"))
    if a_naval and d_naval:
        return "naval", "les deux régiments sont des flottes"
    if a_kinds and d_kinds and all(k == "aviation" for k in a_kinds + d_kinds):
        return "air", "toutes les unités sont aériennes"
    if a_naval and not d_naval and any(k != "naval" for k in a_kinds):
        return "landing", "une flotte qui porte des troupes attaque un régiment à terre"
    if place["walls"] and not (a_naval and not place["port"]):
        return "siege", f"le défenseur est dans {place['burg']}, ville fortifiée"
    if a_naval and not d_naval:
        return "bombardment", "une flotte sans troupes attaque un régiment à terre"
    if place["cover"] and not place["burg"] and ratio < 0.75 and place["road"]:
        return "ambush", (f"le défenseur, plus faible (moins des trois quarts de la puissance de l'attaquant), "
                          f"tient un {place['biome']} traversé par une route")
    return "field", "aucune des conditions précédentes"


def battalion_size(men: int) -> int:
    """Taille d'un bataillon (wiki, *Battle screen*), pour les réglages par défaut (40 au plus)."""
    if men <= 12000:
        return 200 if men < 3000 else 300
    if men <= 20000:
        return 500
    if men <= 40000:
        return 1000
    return 1000 * math.ceil(men / 40000)


def advice(kind: str, a_power: float, d_power: float, place: dict) -> list[str]:
    """Seuils des généraux (wiki, *Generals* et *Odds*), sans le terrain fin ni la fortune."""
    lines = []
    ratio = a_power / d_power if d_power else math.inf
    if ratio < 1 / 3:
        lines.append("L'attaquant a moins du tiers de la puissance du défenseur : son général refusera sans doute "
                     "la bataille (retraite stratégique).")
    elif d_power and d_power / max(a_power, 1e-9) > 3:
        lines.append("Le défenseur a moins du tiers de la puissance de l'attaquant : son général refusera sans doute "
                     "la bataille (retraite stratégique).")
    if kind in ("field", "naval", "air"):
        if ratio < 0.75:
            lines.append("Attaquant à moins des trois quarts du défenseur : il prendra une tactique défensive et "
                         "attendra ; s'il ne vient personne, il quitte le champ au bout d'environ 6 minutes.")
        if d_power and d_power > 1.25 * a_power and not place["river"]:
            lines.append("Défenseur à plus d'un quart au-dessus de l'attaquant, sans rivière à tenir : il sortira "
                         "à sa rencontre.")
        if place["river"]:
            lines.append("Une rivière passe au lieu de la bataille : un défenseur qui l'a devant lui prend la défense "
                         "d'un passage (gué ou pont) et y reste jusqu'à la fuite de l'ennemi.")
    if kind == "siege":
        lines.append(f"Siège : assaut des murs à 4 fois la puissance de la garnison (2,5 avec une brèche, 1,8 avec "
                     f"deux, 1,4 avec trois) ; ici {ratio:.2f} fois. En dessous, bombardement avec des engins, "
                     "blocus sinon ; investissement complet (la garnison affamée) à 3 fois et 6 bataillons.")
    if kind == "ambush":
        lines.append("Embuscade : à environ trois quarts de la force de la colonne, les embusqués la brisent "
                     "presque toujours ; à la moitié, une fois sur trois.")
    if kind == "field" and not place["walls"] and place["burg"]:
        lines.append(f"La bataille se livre pour {place['burg']} : le défenseur tient la ville.")
    lines.append("Issue habituelle : le vaincu perd environ un tiers de ses troupes, beaucoup en prisonniers, "
                 "le vainqueur environ un dixième. La fortune (dés, ×0,5 à ×1,5 par défaut) peut tout changer.")
    return lines


def forecast(m, attackers: list[dict], defenders: list[dict]) -> dict:
    a, d = side_report(m, attackers), side_report(m, defenders)
    place = battle_place(m, defenders[0])
    total = a["power"] + d["power"]
    ratio = a["power"] / d["power"] if d["power"] else math.inf
    kind, why = battle_type(m, attackers[0], defenders[0], place, d["power"] / a["power"] if a["power"] else 0)
    men = a["men"] + d["men"]
    size = battalion_size(men)
    return {"attackers": a, "defenders": d, "place": place,
            "share": {"attackers": round(a["power"] / total, 3) if total else 0.5,
                      "defenders": round(d["power"] / total, 3) if total else 0.5},
            "ratio": round(ratio, 3) if math.isfinite(ratio) else None,
            "type": kind, "typeReason": why, "battalionSize": size,
            "battalions": {"attackers": math.ceil(a["men"] / size), "defenders": math.ceil(d["men"] / size)},
            "advice": advice(kind, a["power"], d["power"], place)}


def render_forecast(f: dict) -> str:
    def number(x):
        return f"{x:,}".replace(",", " ")
    out = []
    for key, label in (("attackers", "Attaquants"), ("defenders", "Défenseurs")):
        side = f[key]
        out.append(f"{label} : {number(side['men'])} hommes, puissance {side['power']:.1f} "
                   f"({f['share'][key]:.0%} du total)")
        for r in side["regiments"]:
            units = ", ".join(f"{number(v)} {k}" for k, v in r["units"].items() if v)
            out.append(f"  {r['id']} {r['name']} ({r['state']}) — {number(r['men'])} h : {units} ; puissance "
                       f"{r['power']:.1f} (entretien {r['upkeep']:.0%}, force au combat ×{r['battleUpkeep']:.2f})")
    p = f["place"]
    where = p["burg"] or f"cellule {p['cell']}"
    extras = [x for x, ok in (("murs", p["walls"]), ("port", p["port"]), ("citadelle", p["citadel"]),
                              ("route", p["road"]), ("rivière", p["river"])) if ok]
    out.append(f"Lieu : {where} — {p['biome']}" + (f" ({', '.join(extras)})" if extras else ""))
    out.append(f"Genre probable : {TYPES_FR[f['type']]} — {f['typeReason']}")
    out.append(f"Rapport de puissance attaquants / défenseurs : {f['ratio']}")
    out.append(f"Bataillons de {f['battalionSize']} hommes : environ {f['battalions']['attackers']} contre "
               f"{f['battalions']['defenders']}")
    out += [f"- {line}" for line in f["advice"]]
    return "\n".join(out)


def battles(m, state: int | None = None) -> list[dict]:
    names = {s["i"]: s.get("name") for s in m.get("states") if isinstance(s, dict) and "i" in s}
    rows = []
    for e in events.list_events(m, type="battle", state=state):
        replay = e.get("replay") or {}
        engaged = {"attackers": [], "defenders": []}
        for side in engaged:
            for reg in replay.get(side) or []:
                engaged[side].append({"id": f"{reg['state']}-{reg['i']}", "name": reg.get("name"),
                                      "men": sum(reg.get("troops", {}).values()), "troops": reg.get("troops")})
        for change in replay.get("interventions") or []:
            if change.get("kind") == "add":
                reg = change["regiment"]
                engaged[change["side"]].append({"id": f"{reg['state']}-{reg['i']}", "name": reg.get("name"),
                                                "men": sum(reg.get("troops", {}).values()),
                                                "troops": reg.get("troops"), "joined": change.get("tick", 0)})
        war = None
        if "parent" in e:
            parent = next((x for x in events.events(m) if x.get("i") == e["parent"]), None)
            war = parent.get("name") if parent else None
        rows.append({"i": e["i"], "name": e.get("name"), "start": e.get("start"), "end": e.get("end"), "war": war,
                     "attackers": [names.get(s, s) for s in e.get("attackers") or []],
                     "defenders": [names.get(s, s) for s in e.get("defenders") or []],
                     "winner": e.get("winner"), "status": e.get("status"), "played": bool(replay),
                     "type": replay.get("type"), "weather": replay.get("weather"), "hour": replay.get("hour"),
                     "mud": replay.get("mud"), "ice": replay.get("ice"), "heat": replay.get("heat"),
                     "minutes": round((replay.get("tick") or 0) * 8 / 60) if replay else None,
                     "fortune": (replay.get("settings") or {}).get("fortune"),
                     "orders": sum(1 for c in replay.get("interventions") or [] if c.get("kind") in ("order", "task")),
                     "engaged": engaged, "note": e.get("note", "")})
    return rows


def render_battles(rows: list[dict]) -> str:
    if not rows:
        return "Aucune bataille dans l'histoire de la carte."
    out = []
    for b in rows:
        out.append(f"n°{b['i']} {b['name']} — {b['start']}" + (f" → {b['end']}" if b.get("end") else "")
                   + (f" ({b['war']})" if b["war"] else ""))
        out.append(f"  {', '.join(b['attackers'])} contre {', '.join(b['defenders'])} : "
                   f"{' / '.join(b['status'] or [])}" + (f" ; vainqueur : {b['winner']}" if b["winner"] else ""))
        if b["played"]:
            weather = WEATHER_FR.get(b["weather"], b["weather"])
            ground = [x for x, ok in (("boue", b["mud"]), ("glace", b["ice"]), ("chaleur", b["heat"])) if ok]
            out.append(f"  {TYPES_FR.get(b['type'], b['type'])}, {weather}" + (f", {', '.join(ground)}" if ground else "")
                       + f", début {b['hour']} h, environ {b['minutes']} min ; {b['orders']} ordres donnés à la main")
            for side, label in (("attackers", "attaquants"), ("defenders", "défenseurs")):
                regs = "; ".join(f"{r['id']} {r['name']} ({r['men']} h" + (", renfort" if r.get("joined") else "") + ")"
                                 for r in b["engaged"][side])
                out.append(f"  Engagés ({label}) : {regs}")
        else:
            out.append("  Écrite à la main : pas de rediffusion.")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Rapport de force et batailles livrées (FMG 1.163).")
    parser.add_argument("map")
    parser.add_argument("--attaquants", nargs="+", default=[])
    parser.add_argument("--defenseurs", nargs="+", default=[])
    parser.add_argument("--batailles", action="store_true", help="liste les batailles de l'histoire")
    parser.add_argument("--state", type=int, help="avec --batailles : celles d'un état")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        m = FmgMap.load(args.map)
        if args.batailles:
            data = battles(m, args.state)
            text = render_battles(data)
        else:
            if not args.attaquants or not args.defenseurs:
                parser.error("donne --attaquants et --defenseurs, ou --batailles")
            data = forecast(m, parse_side(m, args.attaquants), parse_side(m, args.defenseurs))
            text = render_forecast(data)
    except (MapError, KeyError) as error:
        print(f"ERREUR : {error}", file=sys.stderr)
        return 2
    print(json.dumps(data, ensure_ascii=False, indent=1) if args.json else text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
