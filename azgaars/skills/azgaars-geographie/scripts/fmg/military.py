"""Lecture des forces militaires, et conversion entre effectifs et points.

Depuis FMG 1.157.0, un régiment est enregistré en **points de population** : `a` (total) et
`u` (par type d'unité), arrondis à 3 décimales. Un point vaut `settings.units.population.scale`
hommes, et cette échelle change d'une carte à l'autre (1 000, 10 000…). Tout ce module parle
en **effectifs réels** et convertit en interne (décision D18).
"""
from __future__ import annotations

import math

from .climate_data import KOPPEN_CODES
from .entities import living, population_scale
from .fmg_rules import EditError, is_safe_html, parse_tags, require_name, require_number_range, require_plain_text, rn

__all__ = [
    "to_troops", "to_points", "unit_types", "unit_powers", "unit_power", "upgrade_legacy_unit", "UNIT_TRAITS",
    "troops_power", "upkeep", "battle_upkeep", "regiment_power", "regiments", "regiment_troops",
    "state_troops", "state_power",
    # édition (E14)
    "REGIMENT_SIZE", "regiment_name", "set_regiment_units", "add_regiment", "rename_regiment", "remove_regiment",
    "set_alert", "set_naval", "set_regiment_icon", "move_regiment", "set_regiment_base", "rotate_regiment",
    "split_regiment", "attach_regiment", "set_regiment_note", "set_regiment_tags", "set_unit_type",
    "rename_unit_type", "remove_unit_type",
]


def to_troops(points: float, scale: float) -> int:
    """Hommes pour un nombre de points, comme FMG l'affiche (`Military.getTroops`, `:614`) :
    `ceil(rn(points × échelle, 3))`, avec l'arrondi de JavaScript."""
    return math.ceil(rn((points or 0) * scale, 3))


def to_points(troops: float, scale: float) -> float:
    """Points pour un effectif, à 3 décimales comme FMG les enregistre."""
    return rn(troops / scale, 3)


def unit_types(m) -> list[dict]:
    """Types d'unités de la carte (`settings.military.units`)."""
    return list(m.get("settings").get("military", {}).get("units", []))


FOOT_SPEED = 4.3  # military-units.ts:6, km/h des troupes à pied
_RANGE_POWER = 680  # military-units.ts:7, mètres de portée qui doublent la puissance
UNIT_TRAITS = ("attack", "defense", "speed", "range", "morale")  # FMG 1.159.0 : remplacent `power`

# military-units.ts:32 (getDefaultMilitaryUnits) : caractéristiques des types par défaut, par type
DEFAULT_TRAITS = {
    "levies": {"attack": 0.5, "defense": 0.5, "speed": 4.3, "range": 0, "morale": 0.5},
    "melee": {"attack": 1, "defense": 1, "speed": 4.3, "range": 0, "morale": 1},
    "ranged": {"attack": 1.1, "defense": 0.42, "speed": 4.3, "range": 160, "morale": 0.8},
    "mounted": {"attack": 1.5, "defense": 1.4, "speed": 12.6, "range": 0, "morale": 1.2},
    "machinery": {"attack": 16, "defense": 3.1, "speed": 1.8, "range": 380, "morale": 0.8},
    "naval": {"attack": 46, "defense": 31.2, "speed": 3.1, "range": 270, "morale": 1},
}


def unit_power(unit: dict) -> float:
    """`getUnitPower` (`military-units.ts:10`, FMG 1.159.0) : la puissance d'un type d'unité, tirée
    de ses caractéristiques. Elle sert à l'entretien et aux forces d'un état. Un type enregistré
    avant la 1.159.0 (champ `power` seul) garde sa puissance."""
    if "attack" not in unit and "power" in unit:
        return float(unit.get("power") or 0)
    try:
        attack, defense, speed, range_, morale = (float(unit.get(key) or 0) for key in UNIT_TRAITS)
        strength = (attack + defense) / 2
        speed_factor = math.sqrt((speed + FOOT_SPEED) / (FOOT_SPEED * 2))
        range_factor = 1 + max(range_, 0) / _RANGE_POWER
        value = strength * speed_factor * range_factor * max(morale, 0)
    except (TypeError, ValueError):
        return 0.0
    return value if math.isfinite(value) else 0.0


def upgrade_legacy_unit(unit: dict) -> dict:
    """`upgradeLegacyMilitaryUnit` (`military-units.ts:19`) : un type à puissance unique (`power`)
    prend les caractéristiques du type par défaut de même genre (infanterie sinon), mises à
    l'échelle pour garder sa puissance."""
    if "power" not in unit or "attack" in unit:
        return {key: value for key, value in unit.items() if key != "power"} if "attack" in unit else unit
    model = DEFAULT_TRAITS.get(unit.get("type"), DEFAULT_TRAITS["melee"])
    power = unit.get("power")
    power = float(power) if isinstance(power, (int, float)) and not isinstance(power, bool) else 0.0
    scale = max(power, 0) / unit_power(model)
    upgraded = {key: value for key, value in unit.items() if key != "power"}
    upgraded.update(attack=rn(model["attack"] * scale, 2), defense=rn(model["defense"] * scale, 2),
                    speed=model["speed"], range=model["range"], morale=model["morale"])
    return upgraded


def unit_powers(m) -> dict[str, float]:
    return {unit["name"]: unit_power(unit) for unit in unit_types(m)}


UPKEEP_COST = 20  # military-generator.ts:54, dépense militaire par jour qui entretient une puissance 1
MIN_UPKEEP = 0.05  # military-generator.ts:55


def troops_power(m, regiment: dict) -> float:
    """`getTroopsPower` (`military-generator.ts:744`) : points de troupes × puissance du type, sommés
    sur les types des réglages (un type absent des réglages ne compte pas)."""
    troops = regiment.get("u") or {}
    return sum((troops.get(unit["name"]) or 0) * unit_power(unit) for unit in unit_types(m))


def upkeep(m, state: dict) -> float:
    """`getUpkeep` (`:706`) : part de l'entretien que l'état paie, de 0 à 1 ; 1 sans économie
    calculée, pour l'état 0 ou une anarchie. Depuis FMG 1.162.0, `state.upkeep` (de 0 à 1), réglé
    par l'utilisateur, l'emporte sur le calcul."""
    if state and state.get("upkeep") is not None:
        return state["upkeep"]
    if not state or not state.get("i") or state.get("removed") or state.get("form") == "Anarchy" or not m.get("deals"):
        return 1.0
    need = sum(troops_power(m, r) for r in state.get("military") or []) * UPKEEP_COST
    spent = (((state.get("economy") or {}).get("spent") or {}).get("military")) or 0
    return min(1.0, spent / need) if need else 1.0


def battle_upkeep(m, state: dict) -> float:
    """`getBattleUpkeep` (`:719`, FMG 1.159) : racine carrée de l'entretien, au moins 0,05 : le
    multiplicateur de la force au combat."""
    return max(MIN_UPKEEP, math.sqrt(upkeep(m, state)))


def regiment_power(m, regiment: dict) -> float:
    """`getRegimentPower` (`:729`) : la puissance de combat d'un régiment, comme l'éditeur des
    régiments, la vue d'ensemble militaire et le ruban du simulateur la comptent."""
    states = m.get("states")
    state_id = regiment.get("state")
    state = states[state_id] if isinstance(state_id, int) and 0 <= state_id < len(states) else None
    return troops_power(m, regiment) * battle_upkeep(m, state if isinstance(state, dict) else None)


def regiment_troops(m, regiment: dict) -> dict[str, int]:
    """`{type d'unité: hommes}` d'un régiment."""
    scale = population_scale(m)
    return {unit: to_troops(points, scale) for unit, points in (regiment.get("u") or {}).items()}


def regiments(m, state_id: int | None = None) -> list[dict]:
    """Régiments en clair, effectifs en hommes. Chaque entrée est une copie : la modifier ne
    change pas la carte.

    Clés : `state`, `stateName`, `i`, `name`, `troops` (total), `units` ({type: hommes}),
    `naval`, `cell`, `x`, `y`, `icon`, `note`, `tags`.
    """
    scale = population_scale(m)
    result = []
    for state in living(m.get("states")):
        if state_id is not None and state["i"] != state_id:
            continue
        for regiment in state.get("military") or []:
            units = {unit: to_troops(points, scale) for unit, points in (regiment.get("u") or {}).items()}
            result.append({
                "state": state["i"],
                "stateName": state.get("name"),
                "i": regiment.get("i"),
                "name": regiment.get("name"),
                "troops": to_troops(regiment.get("a"), scale),
                "units": units,
                "naval": bool(regiment.get("n")),
                "cell": regiment.get("cell"),
                "x": regiment.get("x"),
                "y": regiment.get("y"),
                "icon": regiment.get("icon"),
                "note": regiment.get("note", ""),
                "tags": list(regiment.get("tags") or []),
            })
    return result


def state_troops(m, state: dict) -> int:
    """Effectif total d'un état, tous régiments confondus."""
    scale = population_scale(m)
    return sum(to_troops(regiment.get("a"), scale) for regiment in state.get("military") or [])


def state_power(m, state: dict, powers: dict[str, float] | None = None) -> float:
    """Puissance militaire d'un état : hommes × puissance du type d'unité (`unit_power`, tirée de
    ses caractéristiques depuis FMG 1.159.0), sommés. Un type absent des réglages compte pour 1,
    comme dans l'ancienne lib."""
    powers = unit_powers(m) if powers is None else powers
    scale = population_scale(m)
    return sum(
        to_troops(points, scale) * powers.get(unit, 1)
        for regiment in state.get("military") or []
        for unit, points in (regiment.get("u") or {}).items()
    )


# =============================================================================================
# Édition (E14). Chaque fonction cite la fonction FMG qu'elle porte (D20). L'API parle en
# effectifs réels (hommes) ; la conversion en points suit `Military.setUnits` (D18).
# =============================================================================================

REGIMENT_SIZE = 3  # military-generator.ts:58, hauteur d'une boîte de régiment (unités de carte)
_DEFAULT_REGIMENT_ICON = "🛡️"  # Military.add


def _d3_sum(values) -> float:
    """`d3.sum` : somme dans l'ordre, valeurs non numériques ignorées."""
    total = 0
    for value in values:
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value == value:
            total += value
    return total


def _nth(n: int) -> str:
    """`nth` (`language-utils.ts`) : 1st, 2nd, 3rd, 4th, 11th…"""
    suffixes = ["st", "nd", "rd"]
    index = (((n + 90) % 100) - 10) % 10 - 1
    return f"{n}{suffixes[index] if 0 <= index < 3 else 'th'}"


def _ruled_state(m, state_id: int) -> dict:
    states = m.get("states")
    state = states[state_id] if isinstance(state_id, int) and 0 < state_id < len(states) else None
    if not isinstance(state, dict) or state.get("removed"):
        raise EditError(f"L'état n°{state_id} n'existe pas (les terres neutres n'ont pas d'armée).")
    return state


def _regiment(m, state_id: int, regiment_id: int) -> dict:
    """`Military.living` (`:825`)."""
    states = m.get("states")
    state = states[state_id] if isinstance(state_id, int) and 0 <= state_id < len(states) else None
    regiment = None
    if isinstance(state, dict) and not state.get("removed"):
        regiment = next((r for r in state.get("military") or [] if r.get("i") == regiment_id), None)
    if regiment is None:
        raise EditError(f"Le régiment {state_id}-{regiment_id} n'existe pas.")
    return regiment


def regiment_name(m, regiment: dict, regiments: list[dict]) -> str:
    """`Military.getName` (`:539`) : rang parmi les régiments (ou flottes) de l'état, et nom de la
    province ou de la ville de sa cellule."""
    cell = regiment["cell"]
    proper = None
    if not regiment.get("n"):
        province_id, burg_id = m.get("cell_province")[cell], m.get("cell_burg")[cell]
        provinces, burgs_ = m.get("provinces"), m.get("burgs")
        if province_id and isinstance(provinces[province_id], dict):
            proper = provinces[province_id].get("name")
        elif burg_id and isinstance(burgs_[burg_id], dict):
            proper = burgs_[burg_id].get("name")
    rank = len([r for r in regiments if r.get("n") == regiment.get("n") and r.get("i", 0) < regiment["i"]]) + 1
    form = "Fleet" if regiment.get("n") else "Regiment"
    return f"{_nth(rank)}{f' ({proper}) ' if proper else ' '}{form}"


def _check_units(m, regiment: dict, units) -> None:
    if not isinstance(units, dict):
        raise EditError("Les effectifs sont un objet {type d'unité: hommes}, par exemple {\"archers\": 500}.")
    names = [unit.get("name") for unit in unit_types(m)]
    for name, count in units.items():
        if name not in (regiment.get("u") or {}) and name not in names:
            raise EditError(f"Le type d'unité « {name} » n'existe pas ; types : {', '.join(map(str, names))}.")
        if isinstance(count, bool) or not isinstance(count, (int, float)) or count != int(count) or count < 0:
            raise EditError(f"L'effectif de {name} doit être un nombre entier d'hommes, positif ou nul.")


def set_regiment_units(m, state_id: int, regiment_id: int, units: dict) -> None:
    """`Military.setUnits` (`:697`) : effectifs en hommes par type d'unité ; le total suit.

    Un effectif laissé tel qu'affiché garde ses points exacts ; sinon points = hommes / échelle.
    Un type d'unité retiré des réglages mais encore présent dans le régiment est accepté.
    """
    m.mark_dirty("states")
    regiment = _regiment(m, state_id, regiment_id)
    _check_units(m, regiment, units)
    scale = population_scale(m)
    old = regiment.get("u") or {}
    regiment["u"] = {name: old[name] if name in old and to_troops(old[name], scale) == int(count) else int(count) / scale
                     for name, count in units.items()}
    regiment["a"] = _d3_sum(regiment["u"].values())


def add_regiment(m, state_id: int, position, units: dict | None = None, name: str | None = None,
                 note: str | None = None, icon: str | None = None) -> int:
    """`Military.add` (`:664`) sur une position empruntée (D16), puis `setUnits` si `units` est donné.

    Écarts assumés : FMG met le régiment au centre de sa cellule, donnée de géométrie absente du
    fichier ; la lib le met à la position empruntée (FMG accepte un régiment hors du centre :
    `Military.move` ne change pas la cellule). FMG lui écrit une note d'historique tirée au hasard ;
    la lib n'écrit que la note donnée.
    """
    from .annotations import _borrowed, icon_glyph, icon_reference  # import tardif : annotations importe entities

    where = _borrowed(m, position)
    if name is not None:
        name = require_name(name)
    if note and not is_safe_html(note):
        raise EditError("La note doit rester dans le HTML des notes de FMG.")
    reference = icon_reference(icon) if icon is not None else icon_glyph(_DEFAULT_REGIMENT_ICON)
    m.mark_dirty("states")
    state = _ruled_state(m, state_id)
    military = state.setdefault("military", [])
    identifier = max((r.get("i", 0) for r in military), default=-1) + 1 if military else 0
    regiment = {"a": 0, "cell": where.cell, "i": identifier, "n": int(m.get("cell_biome")[where.cell] == 0), "u": {},
                "x": where.x, "y": where.y, "bx": where.x, "by": where.y, "state": state_id, "icon": reference,
                "name": "", "t": 0, "s": 0, "type": "", "tags": []}
    regiment["name"] = regiment_name(m, regiment, military)
    if units:
        _check_units(m, regiment, units)
    military.append(regiment)
    if name:
        regiment["name"] = name
    if note:
        regiment["note"] = note
    if units:
        set_regiment_units(m, state_id, identifier, units)
    return identifier


def rename_regiment(m, state_id: int, regiment_id: int, name: str) -> None:
    """`Military.rename` (`:652`)."""
    value = require_name(name)
    m.mark_dirty("states")
    _regiment(m, state_id, regiment_id)["name"] = value


def remove_regiment(m, state_id: int, regiment_id: int) -> None:
    """`Military.remove` (`military-generator.ts:790`) : le régiment est dissous ; depuis FMG 1.159.0,
    ses batailles l'oublient (`Events.dropRegiments`), pour qu'un numéro réemployé n'en hérite pas."""
    from . import events as _events

    m.mark_dirty("states")
    regiment = _regiment(m, state_id, regiment_id)
    m.get("states")[state_id]["military"].remove(regiment)
    _events.drop_regiments(m, lambda ref: ref.get("state") == state_id and ref.get("i") == regiment_id)


def set_alert(m, state_id: int, alert: float) -> None:
    """`Military.setAlert` (`:720`) : alerte de guerre ; tous les régiments de l'état suivent."""
    if isinstance(alert, bool) or not isinstance(alert, (int, float)) or not math.isfinite(alert) or alert < 0:
        raise EditError("L'alerte doit être un nombre positif ou nul.")
    m.mark_dirty("states")
    state = _ruled_state(m, state_id)
    previous = state.get("alert", 1)
    state["alert"] = rn(alert, 2)
    change = state["alert"] / previous if previous else 0
    for regiment in state.get("military") or []:
        for unit in list(regiment.get("u") or {}):
            regiment["u"][unit] = rn(regiment["u"][unit] * change, 3)
        regiment["a"] = _d3_sum(regiment["u"].values())


def set_naval(m, state_id: int, regiment_id: int, naval: bool) -> None:
    """`Military.setNaval` (`:735`) : flotte ou régiment de terre."""
    m.mark_dirty("states")
    _regiment(m, state_id, regiment_id)["n"] = 1 if naval else 0


def set_regiment_icon(m, state_id: int, regiment_id: int, icon: str) -> None:
    """`Military.setIcon` (`:740`)."""
    from .annotations import icon_reference

    value = icon_reference(icon)
    m.mark_dirty("states")
    _regiment(m, state_id, regiment_id)["icon"] = value


def move_regiment(m, state_id: int, regiment_id: int, position) -> None:
    """`Military.move` (`:745`) vers une position empruntée : x et y au centième ; la cellule et
    la base ne changent pas, comme dans FMG."""
    from .annotations import _borrowed

    where = _borrowed(m, position)
    m.mark_dirty("states")
    _regiment(m, state_id, regiment_id).update(x=rn(where.x, 2), y=rn(where.y, 2))


def set_regiment_base(m, state_id: int, regiment_id: int, position) -> None:
    """`Military.setBase` (`:761`) : la base, où le régiment stationne, vers une position empruntée."""
    from .annotations import _borrowed

    where = _borrowed(m, position)
    m.mark_dirty("states")
    _regiment(m, state_id, regiment_id).update(bx=rn(where.x, 2), by=rn(where.y, 2))


def rotate_regiment(m, state_id: int, regiment_id: int, angle: float) -> None:
    """`Military.rotate` (`:753`) : angle de -180 à 180 degrés."""
    require_number_range(angle, -180, 180, "L'angle")
    m.mark_dirty("states")
    _regiment(m, state_id, regiment_id)["angle"] = rn(angle, 2)


def split_regiment(m, state_id: int, regiment_id: int) -> int:
    """`Military.split` (`:769`) : deux moitiés ; la nouvelle se place juste en dessous.

    Écart assumé : FMG écrit au nouveau régiment une note d'historique tirée au hasard ; la lib
    n'en écrit pas.
    """
    m.mark_dirty("states")
    regiment = _regiment(m, state_id, regiment_id)
    military = m.get("states")[state_id]["military"]
    scale = population_scale(m)
    half = {unit: math.floor(to_troops(count, scale) / 2) / scale for unit, count in (regiment.get("u") or {}).items()}
    total = _d3_sum(half.values())
    if not total:
        raise EditError(f"Le régiment {state_id}-{regiment_id} a trop peu d'hommes pour être scindé.")
    regiment["u"] = {unit: count - half[unit] for unit, count in regiment["u"].items()}
    regiment["a"] = _d3_sum(regiment["u"].values())
    shift = REGIMENT_SIZE * 2
    y = rn(regiment["y"] + shift, 2)  # FMG 1.159.0 : arrondi au centième
    while any(other.get("x") == regiment["x"] and other.get("y") == y for other in military):
        y = rn(y + shift, 2)
    identifier = max(other.get("i", 0) for other in military) + 1
    added = {"a": total, "cell": regiment["cell"], "i": identifier, "n": regiment.get("n"), "u": half,
             "x": regiment["x"], "y": y, "bx": regiment.get("bx"), "by": regiment.get("by"), "state": state_id,
             "icon": regiment.get("icon"), "name": "", "t": 0, "s": 0, "type": regiment.get("type"),
             "tags": list(regiment.get("tags") or [])}
    # un champ absent de l'original est `undefined` en JavaScript, et JSON.stringify omet la clé
    for key in ("n", "bx", "by", "icon", "type"):
        if key not in regiment:
            del added[key]
    added["name"] = regiment_name(m, added, military)
    military.append(added)
    return identifier


def attach_regiment(m, state_id: int, regiment_id: int, target_state_id: int, target_id: int) -> None:
    """`Military.attach` (`military-generator.ts:937`) : les troupes et la note rejoignent la cible, le
    régiment est dissous ; ses batailles passent à la cible (`Events.moveRegiments`, FMG 1.159.0)."""
    m.mark_dirty("states")
    regiment = _regiment(m, state_id, regiment_id)
    target = _regiment(m, target_state_id, target_id)
    if regiment is target:
        raise EditError("Un régiment ne peut pas se rattacher à lui-même.")
    target_units = target.setdefault("u", {})
    for unit, count in (regiment.get("u") or {}).items():
        if count:
            target_units[unit] = (target_units.get(unit) or 0) + count
    target["a"] = _d3_sum(target_units.values())
    lore = (m.get("settings").get("lore") or {}).get("calendar") or {}
    record = f" Its record: {regiment['note']}" if regiment.get("note") else ""
    merger = f"{regiment.get('name')} merged into the regiment ({lore.get('year')} {lore.get('eraShort')}).{record}"
    target["note"] = f"{target['note']}<br><br>{merger}" if target.get("note") else merger
    m.get("states")[state_id]["military"].remove(regiment)
    from . import events as _events
    _events.move_regiments(m, [({"state": state_id, "i": regiment_id}, {"state": target_state_id, "i": target_id})])


def set_regiment_note(m, state_id: int, regiment_id: int, html: str) -> None:
    """`Notes.write("regiment:<état>-<régiment>", html)` ; vide → retirée."""
    if not isinstance(html, str) or (html and not is_safe_html(html)):
        raise EditError("La note doit être un texte HTML du sous-ensemble des notes de FMG.")
    m.mark_dirty("states")
    regiment = _regiment(m, state_id, regiment_id)
    if html:
        regiment["note"] = html
    else:
        regiment.pop("note", None)


def set_regiment_tags(m, state_id: int, regiment_id: int, tags) -> None:
    """`Tags.set`."""
    m.mark_dirty("states")
    _regiment(m, state_id, regiment_id)["tags"] = parse_tags(tags)


# --- Types d'unités (settings.military.units ; schéma : options-schema.ts:70) --------------------

_UNIT_FIELDS = ("icon", "name", "rural", "urban", "crew", "attack", "defense", "speed", "range", "morale", "type",
                "separate")  # options-schema.ts:74, FMG 1.159.0
_UNIT_LISTS = ("koppen", "states", "cultures", "religions", "goods")  # koppen remplace biomes (FMG 1.163.0)


def _check_unit_type(m, unit) -> dict:
    """Le schéma `militaryUnit` de FMG : un type d'unité invalide serait remplacé en silence par
    les types par défaut au chargement (`parseSections`). Un type donné avec l'ancien champ `power`
    seul est converti comme FMG le fait au chargement (`upgradeLegacyMilitaryUnit`)."""
    from .annotations import icon_reference

    if not isinstance(unit, dict):
        raise EditError("Un type d'unité est un objet {name, icon, rural, urban, crew, attack, defense, speed, "
                        "range, morale, type, separate…}.")
    if "power" in unit and "attack" not in unit:
        unit = upgrade_legacy_unit(unit)
    elif "power" in unit:
        raise EditError("Depuis FMG 1.159.0, un type d'unité n'a plus de champ power : sa puissance se calcule "
                        "à partir de attack, defense, speed, range et morale.")
    if "biomes" in unit:
        raise EditError("Depuis FMG 1.163.0, un type d'unité se limite à des climats de Köppen (koppen, une liste de "
                        "codes comme [\"Cfb\", \"Dfb\"]), plus à des biomes.")
    unknown = set(unit) - set(_UNIT_FIELDS) - set(_UNIT_LISTS)
    if unknown:
        raise EditError(f"Champs inconnus pour un type d'unité : {', '.join(sorted(unknown))}.")
    missing = [field for field in _UNIT_FIELDS if field not in unit]
    if missing:
        raise EditError(f"Champs manquants pour un type d'unité : {', '.join(missing)}.")
    checked = dict(unit)
    checked["name"] = require_name(unit["name"])
    checked["icon"] = icon_reference(unit["icon"])
    if not isinstance(unit["type"], str):
        raise EditError("Le champ type d'un type d'unité est un texte (melee, ranged, mounted…).")
    require_plain_text(unit["type"], "Le champ type d'un type d'unité")
    for field in ("rural", "urban") + UNIT_TRAITS:
        value = unit[field]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise EditError(f"{field} doit être un nombre positif ou nul.")
    crew = unit["crew"]
    if isinstance(crew, bool) or not isinstance(crew, (int, float)) or not math.isfinite(crew) or crew <= 0:
        raise EditError("crew doit être un nombre strictement positif.")
    if isinstance(unit["separate"], bool) or not isinstance(unit["separate"], int):
        raise EditError("separate doit être un nombre entier (0 ou 1).")
    for field in _UNIT_LISTS:
        if field == "koppen" and field in unit:
            values = unit[field]
            if not isinstance(values, list) or any(value not in KOPPEN_CODES for value in values):
                raise EditError(f"koppen est une liste de classes de Köppen : {', '.join(KOPPEN_CODES)}.")
        elif field in unit:
            values = unit[field]
            if not isinstance(values, list) or any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in values):
                raise EditError(f"{field} est une liste de numéros (entiers positifs).")
    # FMG garde volontairement le numéro d'un bien supprimé (good-editor.ts, getNextId) : pas de
    # contrôle d'existence. Le schéma zod rend les clés dans SON ordre : on l'impose ici, sinon
    # FMG ré-enregistrerait le type autrement (point fixe perdu).
    return {key: checked[key] for key in _UNIT_FIELDS + _UNIT_LISTS if key in checked}


def _emblem(m, regiment: dict, units: list[dict]) -> str:
    """`Military.getEmblem` (military-generator.ts:976, FMG 1.159) pour un jeu de types donné : 🔰
    sans troupes, 👑 pour le régiment royal d'une monarchie basé dans sa capitale, sinon l'icône du
    type qui pèse le plus (troupes × puissance ; le premier des types à égalité), ⚔️ s'il n'y en a
    aucun."""
    from .annotations import icon_glyph

    troops = regiment.get("u") or {}
    if not regiment.get("n") and not troops:
        return icon_glyph("🔰")
    if not regiment.get("n"):
        states, burgs, cell_burg = m.get("states"), m.get("burgs"), m.get("cell_burg")
        state_id, cell = regiment.get("state"), regiment.get("cell")
        state = states[state_id] if isinstance(state_id, int) and 0 <= state_id < len(states) else None
        if (isinstance(state, dict) and state.get("form") == "Monarchy" and isinstance(cell, int)
                and 0 <= cell < len(cell_burg) and cell_burg[cell]):
            burg = burgs[cell_burg[cell]] if cell_burg[cell] < len(burgs) else None
            if isinstance(burg, dict) and burg.get("capital"):
                return icon_glyph("👑")
    best, best_value = None, None
    for unit in units:  # d3.greatest : la première valeur strictement plus grande l'emporte
        count = troops.get(unit.get("name"))
        if not count:
            continue
        value = count * unit_power(unit)
        if value != value:  # NaN : ignorée par d3.greatest
            continue
        if best is None or value > best_value:
            best, best_value = unit, value
    return best.get("icon") if best is not None else icon_glyph("⚔️")


def _roster_change(m, change) -> None:
    """`MilitaryModule.recompose` (military-generator.ts, FMG 1.159) : avant un changement des types
    ou des troupes, les régiments restés sur leur emblème par défaut sont repérés ; après, ils
    prennent le nouvel emblème par défaut. Les autres gardent leur icône."""
    import copy

    previous = copy.deepcopy(unit_types(m))
    holders = [regiment for state in m.get("states") if isinstance(state, dict)
               for regiment in state.get("military") or []]
    followers = [regiment for regiment in holders if regiment.get("icon") == _emblem(m, regiment, previous)]
    change()
    current = unit_types(m)
    for regiment in followers:
        emblem = _emblem(m, regiment, current)
        if regiment["icon"] != emblem:
            regiment["icon"] = emblem
            m.mark_dirty("states")


def set_unit_type(m, unit: dict) -> None:
    """Ajoute un type d'unité, ou remplace celui qui porte ce nom (`settings.military.units`).
    Les régiments restés sur l'emblème par défaut suivent la nouvelle icône (FMG 1.159)."""
    checked = _check_unit_type(m, unit)
    m.mark_dirty("settings")
    units = m.get("settings").setdefault("military", {}).setdefault("units", [])

    def apply() -> None:
        for position, existing in enumerate(units):
            if existing.get("name") == checked["name"]:
                units[position] = checked
                return
        units.append(checked)

    _roster_change(m, apply)


def rename_unit_type(m, old_name: str, new_name: str) -> None:
    """Renomme un type d'unité. Comme `MilitaryModule.setRoster` (FMG 1.159.0) : les régiments
    suivent le nouveau nom et gardent leurs troupes, leur ordre d'unités et leur icône (celle par
    défaut suit le type)."""
    units = m.get("settings").get("military", {}).get("units", [])
    unit = next((u for u in units if u.get("name") == old_name), None)
    if unit is None:
        raise EditError(f"Aucun type d'unité ne s'appelle « {old_name} ».")
    new_name = require_name(new_name)
    if new_name == old_name:
        return
    if any(u.get("name") == new_name for u in units):
        raise EditError(f"Un type d'unité s'appelle déjà « {new_name} » (les noms sont uniques).")
    m.mark_dirty("settings")

    def apply() -> None:
        unit["name"] = new_name
        for state in m.get("states"):
            if not isinstance(state, dict):
                continue
            for regiment in state.get("military") or []:
                troops = regiment.get("u")
                if isinstance(troops, dict) and old_name in troops:
                    regiment["u"] = {(new_name if name == old_name else name): points
                                     for name, points in troops.items()}
                    m.mark_dirty("states")

    _roster_change(m, apply)


def remove_unit_type(m, name: str) -> None:
    """Retire un type d'unité. Refusé s'il reste des troupes de ce type, ou si c'était le dernier
    (FMG remettrait alors les types par défaut)."""
    units = m.get("settings").get("military", {}).get("units", [])
    if not any(unit.get("name") == name for unit in units):
        raise EditError(f"Aucun type d'unité ne s'appelle « {name} ».")
    if len(units) == 1:
        raise EditError("C'est le dernier type d'unité : FMG remettrait les types par défaut au chargement.")
    used = [f"{s['i']}-{r.get('i')}" for s in living(m.get("states")) for r in s.get("military") or []
            if (r.get("u") or {}).get(name)]
    if used:
        raise EditError(f"Des régiments ont encore des {name} ({', '.join(used[:5])}) : change d'abord leurs effectifs.")
    m.mark_dirty("settings")

    def apply() -> None:
        units[:] = [unit for unit in units if unit.get("name") != name]
        # les régiments ne gardent pas une clé à 0 d'un type qui n'existe plus (le simulateur de
        # bataille de FMG cherche le type de chaque clé)
        for state in living(m.get("states")):
            for regiment in state.get("military") or []:
                if name in (regiment.get("u") or {}):
                    del regiment["u"][name]
                    m.mark_dirty("states")

    _roster_change(m, apply)
