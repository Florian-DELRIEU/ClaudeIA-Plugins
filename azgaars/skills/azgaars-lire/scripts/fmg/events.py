"""L'histoire de la carte (bloc 56, `pack.events`), apparue avec FMG 1.159.0 : la **Chronique**.

Elle remplace l'ancienne chronique des relations (`states[0].diplomacy`) et les `campaigns` des
états. Chaque entrée est un événement daté : guerre, bataille, alliance, vassalité ou événement
libre. Une guerre, une alliance ou une vassalité **en cours** suit la diplomacie : elle commence
quand deux états prennent la relation (`Enemy`, `Ally`, `Vassal`/`Suzerain`) et finit quand ils la
quittent (`Events.followRelations`). Une entrée générée porte `auto: true` tant que l'utilisateur
ne l'a pas modifiée.

Portage de `src/model/story/events.ts` et `src/model/story/dates.ts` (FMG 1.159.0). Chaque
fonction cite celle qu'elle porte (D20).
"""
from __future__ import annotations

import copy
import re

from .fmg_rules import EditError, is_safe_html, parse_tags, require_name, trim_vowels

__all__ = [
    "EVENT_TYPES", "RELATION_KINDS", "events", "get_event", "list_events", "states_of", "present", "parts",
    "parse_date", "require_date", "compare_dates", "describe",
    # édition
    "add_event", "update_event", "remove_event", "set_event_note", "follow_relations", "log_act",
    "drop_regiments", "move_regiments", "forget_acts",
]

EVENT_TYPES = ("custom", "war", "battle", "alliance", "vassalage")  # events.ts:11
RELATION_TYPES = ("war", "alliance", "vassalage")
# events.ts:132 : le genre d'événement qu'une relation diplomatique fait vivre
RELATION_KINDS = {"Enemy": "war", "Ally": "alliance", "Vassal": "vassalage", "Suzerain": "vassalage"}

# events.ts:103 : ce qu'un utilisateur peut changer
PATCH_FIELDS = ("type", "name", "start", "end", "parent", "note", "tags", "attackers", "defenders", "states",
                "suzerain", "vassal", "winner", "cell", "x", "y")
PLAYED_BATTLE_FIELDS = ("attackers", "defenders", "winner", "cell", "x", "y")
SIDES = ("attackers", "defenders")


# --- Dates (dates.ts) ---------------------------------------------------------------------------

_PATTERN = re.compile(r"^(-?\d+)(?:-(\d{2})(?:-(\d{2})(?:T(\d{2}):(\d{2}))?)?)?$")
_MONTH_DAYS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)  # le calendrier commun, sans jour bissextile
_DAYS_BEFORE = tuple(sum(_MONTH_DAYS[:month]) for month in range(12))
_SAFE = 2 ** 53 - 1


def parse_date(text) -> dict | None:
    """`Dates.parse` (`dates.ts:36`) : « 120 », « 120-03 », « 120-03-14 » ou « 120-03-14T10:00 »."""
    match = _PATTERN.match(text) if isinstance(text, str) else None
    if not match:
        return None
    year, month, day, hour, minute = (None if part is None else int(part) for part in match.groups())
    parts = {"year": year}
    if month is not None:
        parts["month"] = month
    if day is not None:
        parts["day"] = day
    if hour is not None:
        parts.update(hour=hour, minute=minute)
    return parts if _valid(parts) else None


def _valid(parts: dict) -> bool:
    """`Dates.isValid`."""
    year, month, day, hour, minute = (parts.get(k) for k in ("year", "month", "day", "hour", "minute"))
    if not isinstance(year, int) or abs(year) > _SAFE:
        return False
    if month is None:
        return day is None and hour is None
    if not 1 <= month <= 12:
        return False
    if day is None:
        return hour is None
    if not 1 <= day <= _MONTH_DAYS[month - 1]:
        return False
    if hour is None:
        return minute is None
    return 0 <= hour < 24 and minute is not None and 0 <= minute < 60


def require_date(text) -> dict:
    """`Dates.require` : les parties d'une date, ou une erreur lisible."""
    parts = parse_date(text)
    if parts is None:
        raise EditError(f"« {text} » n'est pas une date : écris une année comme 120, ou 120-03-14, ou "
                        "120-03-14T10:00 (année négative avant l'ère).")
    return parts


def _precision(parts: dict) -> int:
    return 4 if "hour" in parts else 3 if "day" in parts else 2 if "month" in parts else 1


def _key(parts: dict, depth: int = 4) -> list[int]:
    return [parts["year"], parts.get("month", 1), parts.get("day", 1),
            parts.get("hour", 0) * 60 + parts.get("minute", 0)][:depth]


def _cmp(a: list[int], b: list[int]) -> int:
    for x, y in zip(a, b):
        if x != y:
            return x - y
    return 0


def compare_dates(a: str, b: str) -> int:
    """`Dates.compare` : négatif quand a vient d'abord ; une partie absente compte comme la première."""
    return _cmp(_key(require_date(a)), _key(require_date(b)))


def _compare_loosely(a: str, b: str) -> int:
    """`Dates.compareLoosely` : aussi précis que la moins précise des deux."""
    pa, pb = require_date(a), require_date(b)
    depth = min(_precision(pa), _precision(pb))
    return _cmp(_key(pa, depth), _key(pb, depth))


def _write(parts: dict) -> str:
    """`Dates.write`."""
    text = str(int(parts["year"]))
    if "month" not in parts:
        return text
    text += f"-{parts['month']:02d}"
    if "day" not in parts:
        return text
    text += f"-{parts['day']:02d}"
    if "hour" not in parts:
        return text
    return f"{text}T{parts['hour']:02d}:{parts.get('minute', 0):02d}"


def _day_number(parts: dict) -> int:
    return parts["year"] * 365 + _DAYS_BEFORE[parts.get("month", 1) - 1] + parts.get("day", 1)


def _minutes_between(start: str, end: str) -> int | None:
    """`Dates.minutesBetween`."""
    a, b = require_date(start), require_date(end)
    if _precision(a) < 4 or _precision(b) < 4:
        return None
    return (_day_number(b) - _day_number(a)) * 1440 + _key(b)[3] - _key(a)[3]


def _add_minutes(date: str, minutes: int) -> str:
    """`Dates.addMinutes`."""
    parts = require_date(date)
    if "hour" not in parts:
        raise EditError(f"« {date} » ne donne pas d'heure à laquelle ajouter des minutes.")
    total = (_day_number(parts) - 1) * 1440 + parts["hour"] * 60 + parts.get("minute", 0) + round(minutes)
    days = total // 1440
    year = days // 365
    rest = total - days * 1440
    index = days - year * 365
    month = max(i for i, before in enumerate(_DAYS_BEFORE) if before <= index)
    return _write({"year": year, "month": month + 1, "day": index - _DAYS_BEFORE[month] + 1,
                   "hour": rest // 60, "minute": rest % 60})


def _js_round(value: float) -> int:
    import math
    return math.floor(value + 0.5)


def present(m) -> str:
    """`Events.present` : l'année courante de la carte (`Dates.ofYear`)."""
    calendar = ((m.get("settings").get("lore") or {}).get("calendar") or {})
    return str(_js_round(calendar.get("year", 0) or 0))


# --- Lecture ------------------------------------------------------------------------------------

def events(m) -> list[dict]:
    """La liste des événements, dans l'ordre du fichier (par date)."""
    value = m.get("events")
    return value if isinstance(value, list) else []


def get_event(m, event_id: int) -> dict:
    for event in events(m):
        if event.get("i") == event_id:
            return event
    raise EditError(f"L'événement n°{event_id} n'existe pas.")


def states_of(event: dict) -> list[int]:
    """`Events.statesOf`."""
    kind = event.get("type")
    if kind in ("war", "battle"):
        return list(event.get("attackers") or []) + list(event.get("defenders") or [])
    if kind == "alliance":
        return [s for s in event.get("states") or [] if s]
    if kind == "vassalage":
        return [s for s in (event.get("suzerain"), event.get("vassal")) if s]
    return list(event.get("states") or [])


def _opposes(event: dict, a: int, b: int) -> bool:
    if event.get("type") not in ("war", "battle"):
        return False
    attackers, defenders = event.get("attackers") or [], event.get("defenders") or []
    return (a in attackers and b in defenders) or (b in attackers and a in defenders)


def list_events(m, type: str | None = None, state: int | None = None, against: int | None = None,
                parent: int | None = None, ongoing: bool | None = None) -> list[dict]:
    """`Events.list` : toutes les conditions données doivent tenir."""
    source = events(m) if parent is None else parts(m, parent, deep=False)
    return [e for e in source
            if (type is None or e.get("type") == type)
            and (ongoing is None or ongoing == ("end" not in e))
            and (state is None or state in states_of(e))
            and (against is None or (state is not None and _opposes(e, state, against)))]


def parts(m, event_id: int, deep: bool = True) -> list[dict]:
    """`Events.parts` : les parties d'un événement (les batailles d'une guerre), par date."""
    direct = [e for e in events(m) if e.get("parent") == event_id]
    direct.sort(key=lambda e: (_sort_key(e.get("start")), e.get("i", 0)))
    if not deep:
        return direct
    result = []
    for part in direct:
        result.append(part)
        result.extend(parts(m, part["i"]))
    return result


def _sort_key(date: str) -> tuple:
    parts_ = parse_date(date)
    return tuple(_key(parts_)) if parts_ else (0,)


def _state_name(m, state_id: int) -> str:
    """`Events.stateName` : un état par son nom actuel, un état disparu par son numéro."""
    states = m.get("states")
    state = states[state_id] if isinstance(state_id, int) and 0 <= state_id < len(states) else None
    name = state.get("name") if isinstance(state, dict) else None
    return name or f"former state {state_id}"


def describe(m, event: dict) -> str:
    """Une ligne lisible : genre, nom, dates, camps (en français, pour les réponses à Florian)."""
    kinds = {"war": "guerre", "battle": "bataille", "alliance": "alliance", "vassalage": "vassalité",
             "custom": "événement"}
    names = lambda ids: ", ".join(_state_name(m, i) for i in ids)  # noqa: E731
    dates = event.get("start", "?") + (f" – {event['end']}" if "end" in event else " – en cours")
    kind = event.get("type")
    if kind in ("war", "battle"):
        sides = f"{names(event.get('attackers') or [])} contre {names(event.get('defenders') or []) or 'un ennemi disparu'}"
    elif kind == "alliance":
        sides = names(event.get("states") or [])
    elif kind == "vassalage":
        sides = f"{_state_name(m, event.get('vassal'))} sous {_state_name(m, event.get('suzerain'))}"
    else:
        sides = names(event.get("states") or [])
    result = ""
    if kind == "battle":
        result = {"attackers": " — victoire des attaquants", "defenders": " — victoire des défenseurs"}.get(
            event.get("winner"), " — sans vainqueur")
    return f"n°{event.get('i')} {kinds.get(kind, kind)} « {event.get('name')} » ({dates}) : {sides}{result}"


# --- Écriture : outils internes -----------------------------------------------------------------

def _touch(m) -> list[dict]:
    m.mark_dirty("events")
    value = m.get("events")
    if not isinstance(value, list):
        raise EditError("Le bloc des événements est illisible : ouvre la carte dans FMG et ré-enregistre-la.")
    return value


def _is_id(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _are_ids(values) -> bool:
    return isinstance(values, list) and all(_is_id(v) for v in values)


def _last_id(m) -> int:
    return max((e["i"] for e in events(m) if _is_id(e.get("i"))), default=-1)


def _validate(m, event: dict) -> None:
    """`Events.validate` (`events.ts:731`)."""
    name = event.get("name")
    if not name or not isinstance(name, str):
        raise EditError("Un événement a besoin d'un nom.")
    if event.get("type") not in EVENT_TYPES:
        raise EditError(f"Un événement est de l'un de ces genres : {', '.join(EVENT_TYPES)}.")
    require_date(event.get("start"))
    if "end" in event:
        require_date(event["end"])
        if _compare_loosely(event["end"], event["start"]) < 0:
            raise EditError("Un événement ne peut pas finir avant d'avoir commencé.")
    if "parent" in event and not any(e.get("i") == event["parent"] for e in events(m)):
        raise EditError(f"L'événement n°{event['parent']} n'existe pas.")
    kind = event["type"]
    if kind in ("war", "battle"):
        if not (_are_ids(event.get("attackers")) and _are_ids(event.get("defenders"))):
            raise EditError("Une guerre ou une bataille a besoin de ses attaquants et de ses défenseurs : des listes "
                            "de numéros d'états.")
        if kind == "battle":
            import math
            cell, x, y = event.get("cell"), event.get("x"), event.get("y")
            numbers = all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in (x, y))
            if not (isinstance(cell, int) and not isinstance(cell, bool) and numbers):
                raise EditError("Une bataille a besoin d'un lieu : sa cellule (cell), x et y.")
    elif kind == "alliance":
        if not (_are_ids(event.get("states")) and len(event["states"]) == 2):
            raise EditError("Une alliance a besoin de ses deux états (states).")
    elif kind == "vassalage":
        if not (_is_id(event.get("suzerain")) and _is_id(event.get("vassal"))):
            raise EditError("Une vassalité a besoin de son suzerain et de son vassal.")
    elif kind == "custom":
        if "states" in event and not _are_ids(event["states"]):
            raise EditError("Les états d'un événement sont une liste de numéros d'états.")


def _insert(m, event: dict) -> None:
    """`Events.insert` : placé par sa date, après les autres de même date."""
    lst = _touch(m)
    low, high = 0, len(lst)
    while low < high:
        middle = (low + high) >> 1
        if compare_dates(lst[middle]["start"], event["start"]) <= 0:
            low = middle + 1
        else:
            high = middle
    lst.insert(low, event)


def _holds_user_work(m, event: dict) -> bool:
    """`Events.holdsUserWork` : l'utilisateur a fait ou modifié l'événement, ou l'une de ses parties."""
    return not event.get("auto") or any(not part.get("auto") for part in parts(m, event["i"]))


def _remove_ids(m, ids: set[int]) -> None:
    lst = _touch(m)
    lst[:] = [e for e in lst if e.get("i") not in ids]


def _remove_unless(m, chosen: list[dict]) -> None:
    """`Events.removeUnless` : retire, avec leurs parties, ceux où l'utilisateur n'a rien fait."""
    present_ids = {e.get("i") for e in events(m)}
    gone = [e for e in chosen if e.get("i") in present_ids and not _holds_user_work(m, e)]
    if gone:
        _remove_ids(m, {i for e in gone for i in [e["i"], *(p["i"] for p in parts(m, e["i"]))]})


# --- Écriture : API -----------------------------------------------------------------------------

_ORDER = ("type", "name", "start", "end", "parent", "attackers", "defenders", "states", "suzerain", "vassal",
          "cell", "x", "y", "winner", "status", "note", "tags")


def add_event(m, event: dict) -> int:
    """`Events.add` (`events.ts:228`) : ajoute un événement et rend son numéro.

    Champs : `type` (custom, war, battle, alliance, vassalage), `name`, `start` (« 120 »,
    « 120-03-14 », « 120-03-14T10:00 »), `end`, `parent` (l'événement dont il fait partie, comme la
    guerre d'une bataille), `note` (HTML des notes), `tags`, et selon le genre : `attackers` et
    `defenders` (guerre, bataille), `states` (alliance : deux états ; événement libre : facultatif),
    `suzerain` et `vassal` (vassalité), `cell`, `x`, `y` et `winner` (bataille écrite à la main).

    Une guerre, une alliance ou une vassalité ajoutée à la main est **finie** (`end` obligatoire) :
    celle qui est en cours suit la diplomatie (`set_relation`). Une bataille écrite à la main n'a pas
    de rediffusion : pour une bataille jouée, utilise le simulateur de FMG.
    """
    if not isinstance(event, dict):
        raise EditError("Un événement est un objet {type, name, start…}.")
    unknown = set(event) - set(_ORDER)
    if unknown:
        raise EditError(f"Champs inconnus pour un événement : {', '.join(sorted(unknown))}.")
    added = {key: copy.deepcopy(event[key]) for key in _ORDER if key in event and event[key] is not None}
    if "name" in added:
        added["name"] = require_name(added["name"])
    if added.get("type") == "battle":
        winner = added.get("winner")
        if winner not in (None, "attackers", "defenders"):
            raise EditError("Le vainqueur d'une bataille est attackers, defenders ou rien.")
        added["winner"] = winner
        added.setdefault("status", _battle_status(winner))
    if "note" in added:
        _check_note(added["note"])
        if not added["note"]:
            del added["note"]
    added["i"] = _last_id(m) + 1
    _validate(m, added)
    if added["type"] in RELATION_TYPES and not added.get("auto") and "end" not in added:
        raise EditError("Une guerre, une alliance ou une vassalité ajoutée à la main est finie : donne-lui une fin "
                        "(end). Celle qui est en cours suit la relation des deux états (set_relation).")
    if "tags" in added:
        added["tags"] = parse_tags(added["tags"])
    _insert(m, added)
    return added["i"]


def _battle_status(winner) -> list[str]:
    """`BattleRules.getStatus(0, 0, winner)` (`battle-rules.ts:313`) : les mots du résultat, d'après le
    seul vainqueur."""
    if not winner:
        return ["standoff", "standoff"]
    relative = 0.61 if winner == "attackers" else 0.39 if winner == "defenders" else 0.5
    if relative > 0.6:
        return ["attackers victory", "defenders defeat"]
    if relative > 0.4:
        return ["stalemate", "stalemate"]
    return ["attackers defeat", "defenders victory"]


def _check_note(html) -> None:
    if not isinstance(html, str) or (html and not is_safe_html(html)):
        raise EditError("La note doit être un texte HTML du sous-ensemble des notes de FMG.")


def _retype(m, event: dict, kind: str) -> dict:
    """`Events.retype` (`events.ts:690`)."""
    if event.get("type") == "battle" and "replay" in event:
        raise EditError("Une bataille jouée reste une bataille : sa rediffusion en est une.")
    if event.get("type") in RELATION_TYPES and "end" not in event:
        raise EditError("Une guerre, une alliance ou une vassalité en cours suit la relation de ses états et garde "
                        "son genre.")
    if kind in RELATION_TYPES and "end" not in event:
        raise EditError("Une guerre, une alliance ou une vassalité posée à la main est finie : donne d'abord une fin "
                        "à l'événement.")
    # new Set([type, ...tags]), puis delete(ancien genre) et delete("custom")
    tags = [t for t in dict.fromkeys([kind, *(event.get("tags") or [])]) if t not in (event.get("type"), "custom")]
    base = {"i": event["i"], "name": event["name"], "start": event["start"]}
    for key in ("end", "parent"):
        if key in event:
            base[key] = event[key]
    if event.get("note"):
        base["note"] = event["note"]
    if tags:
        base["tags"] = tags
    states = states_of(event)
    first = states[0] if states else 0
    second = states[1] if len(states) > 1 else 0
    rest = states[2:]
    sides = {"attackers": [s for s in [first] if s], "defenders": [s for s in [second, *rest] if s]}
    if kind == "war":
        return {**base, "type": kind, **sides}
    if kind == "alliance":
        return {**base, "type": kind, "states": [first, second]}
    if kind == "vassalage":
        return {**base, "type": kind, "suzerain": first, "vassal": second}
    if kind == "custom":
        return {**base, "type": kind, **({"states": states} if any(states) else {})}
    return {**base, "type": kind, **sides, "winner": None, "status": _battle_status(None)}


def update_event(m, event_id: int, patch: dict) -> None:
    """`Events.update` (`events.ts:244`) : change un événement, qui devient celui de l'utilisateur
    (`auto` retiré). Une valeur `None` efface un champ facultatif.

    Une guerre, une alliance ou une vassalité **en cours** ne finit que par la diplomatie
    (`set_relation`), et ses chefs ne changent pas ; une bataille jouée garde ses camps, son
    résultat et son lieu.
    """
    if not isinstance(patch, dict):
        raise EditError("Les changements sont un objet {champ: valeur}.")
    event = get_event(m, event_id)
    unknown = [field for field in patch if field not in PATCH_FIELDS]
    if unknown:
        raise EditError(f"Ces champs d'un événement ne se changent pas : {', '.join(unknown)}.")
    if event.get("type") == "battle" and "replay" in event and any(patch.get(f) is not None for f in PLAYED_BATTLE_FIELDS):
        raise EditError("Une bataille jouée garde ce qui a été combattu : ses camps, son résultat et son lieu.")
    parent = patch.get("parent")
    if parent is not None and (parent == event["i"] or parent in {p["i"] for p in parts(m, event["i"])}):
        raise EditError("Un événement ne peut pas faire partie de lui-même ni de l'une de ses parties.")
    if "note" in patch and patch["note"] is not None:
        _check_note(patch["note"])

    # patched (events.ts:648)
    retyped = patch.get("type") is not None and patch["type"] != event.get("type")
    if retyped and patch["type"] not in EVENT_TYPES:
        raise EditError(f"Un événement est de l'un de ces genres : {', '.join(EVENT_TYPES)}.")
    nxt = _retype(m, event, patch["type"]) if retyped else copy.deepcopy(event)
    for field, value in patch.items():
        if value is None:
            nxt.pop(field, None)
        else:
            nxt[field] = copy.deepcopy(value)
    if patch.get("name") is not None:
        nxt["name"] = require_name(patch["name"])
    if nxt.get("type") == "battle" and "winner" in patch:
        if nxt.get("winner") not in (None, "attackers", "defenders"):
            raise EditError("Le vainqueur d'une bataille est attackers, defenders ou rien.")
        nxt["status"] = _battle_status(nxt.get("winner"))
    if patch.get("tags") is not None:
        nxt["tags"] = parse_tags(patch["tags"])
    if patch.get("note") == "":
        nxt.pop("note", None)
    if patch.get("start") is not None and "end" not in patch and "end" in event:
        nxt["end"] = _move_end(event["start"], event["end"], nxt["start"])
    nxt.pop("auto", None)
    if nxt.get("type") == "custom":
        nxt.pop("act", None)

    _guard_relation(event, nxt)
    _validate(m, nxt)
    lst = _touch(m)
    position = next(i for i, e in enumerate(lst) if e is event)
    if nxt["start"] != event["start"]:
        del lst[position]
        _insert(m, nxt)
    else:
        lst[position] = nxt


def _move_end(start: str, end: str, moved: str) -> str:
    """`Events.moveEnd`."""
    if end == start:
        return moved
    minutes = _minutes_between(start, end)
    if minutes is None or minutes >= 1440:
        return end
    return moved if _minutes_between(moved, moved) is None else _add_minutes(moved, minutes)


def _guard_relation(event: dict, nxt: dict) -> None:
    """`Events.guardRelation` (`events.ts:614`)."""
    if event.get("type") not in RELATION_TYPES:
        return
    if "end" in event:
        if "end" not in nxt:
            raise EditError("Une guerre, une alliance ou une vassalité finie ne peut pas redevenir en cours : change "
                            "plutôt la relation des deux états.")
        return
    if "end" in nxt:
        raise EditError("Une guerre, une alliance ou une vassalité en cours finit par la relation de ses états "
                        "(set_relation), pas par une date de fin.")
    if event["type"] == "war" and nxt.get("type") == "war" and (
            (nxt.get("attackers") or [None])[0] != (event.get("attackers") or [None])[0]
            or (nxt.get("defenders") or [None])[0] != (event.get("defenders") or [None])[0]):
        raise EditError("Les chefs d'une guerre en cours suivent leur relation et ne changent pas.")
    if event["type"] == "alliance" and nxt.get("type") == "alliance" and nxt.get("states") != event.get("states"):
        raise EditError("Une alliance en cours suit la relation de ses états.")
    if event["type"] == "vassalage" and nxt.get("type") == "vassalage" and (
            nxt.get("suzerain") != event.get("suzerain") or nxt.get("vassal") != event.get("vassal")):
        raise EditError("Une vassalité en cours suit la relation de ses états.")


def remove_event(m, event_id: int) -> list[int]:
    """`Events.remove` (`events.ts:254`) : retire un événement avec ses parties ; rend les numéros
    retirés. Une guerre, une alliance ou une vassalité en cours reviendrait au prochain changement de
    relation : pour la finir, change la relation (`set_relation`)."""
    event = get_event(m, event_id)
    if event.get("type") in RELATION_TYPES and "end" not in event:
        raise EditError("Cet événement est en cours et suit la diplomatie : FMG le recréerait. Pour le finir, "
                        "change la relation des deux états (set_relation).")
    ids = {event["i"], *(p["i"] for p in parts(m, event["i"]))}
    _remove_ids(m, ids)
    return sorted(ids)


def set_event_note(m, event_id: int, html: str) -> None:
    """`Notes.write("event:<n>", html)` → `Events.update(n, {note})` (`notes.ts:25`) : l'événement
    devient celui de l'utilisateur ; une note vide est retirée."""
    update_event(m, event_id, {"note": html if html else ""})


# --- Ce que FMG écrit de lui-même ---------------------------------------------------------------

def _relation(m, a: int, b: int) -> str | None:
    """`Events.relation` : la relation de a envers b, rien si l'un a disparu."""
    states = m.get("states")
    sa = states[a] if 0 <= a < len(states) else None
    sb = states[b] if 0 <= b < len(states) else None
    if not isinstance(sa, dict) or not isinstance(sb, dict) or sa.get("removed") or sb.get("removed"):
        return None
    diplomacy = sa.get("diplomacy") or []
    return diplomacy[b] if b < len(diplomacy) else None


def _names(event: dict, a: int, b: int) -> bool:
    if event["type"] == "war":
        return _opposes(event, a, b)
    if event["type"] == "alliance":
        return a in event["states"] and b in event["states"]
    return (event["suzerain"] == a and event["vassal"] == b) or (event["suzerain"] == b and event["vassal"] == a)


def _leads(war: dict, a: int, b: int) -> bool:
    if war.get("type") != "war":
        return False
    attacker = (war.get("attackers") or [None])[0]
    defender = (war.get("defenders") or [None])[0]
    return (attacker == a and defender == b) or (attacker == b and defender == a)


def _pair_name(m, a: int, b: int, kind: str) -> str:
    """`Events.pairName` : « Angria-Tirian War »."""
    return f"{_state_name(m, a)}-{trim_vowels(_state_name(m, b))}ian {kind}"


def _relation_event(m, kind: str, first: int, second: int, start: str) -> dict:
    """`Events.relationEvent` : l'ordre des clés est celui de FMG (base, puis genre)."""
    base = {"start": start, "tags": [kind], "auto": True}
    if kind == "war":
        return {**base, "type": "war", "name": _pair_name(m, first, second, "War"), "attackers": [first],
                "defenders": [second]}
    if kind == "alliance":
        return {**base, "type": "alliance", "name": _pair_name(m, first, second, "Alliance"),
                "states": [first, second]}
    name = f"{_state_name(m, second)} under {_state_name(m, first)}"
    return {**base, "type": "vassalage", "name": name, "suzerain": first, "vassal": second}


def _add_generated(m, event: dict) -> dict:
    """`Events.add` pour un événement généré (`auto`), clés dans l'ordre de FMG, `i` à la fin."""
    added = dict(event)
    added["i"] = _last_id(m) + 1
    _validate(m, added)
    if "tags" in added:
        added["tags"] = parse_tags(added["tags"])
    _insert(m, added)
    return added


def _end_relations(m, ending: list[dict], ongoing: list[dict]) -> None:
    """`Events.endRelations` : finies aujourd'hui ; une générée commencée aujourd'hui est retirée."""
    today = present(m)
    begun_today = []
    for event in ending:
        if event["start"] != today or _holds_user_work(m, event):
            event["end"] = today
        else:
            begun_today.append(event)
    _remove_unless(m, begun_today)
    for event in ending:
        if event in ongoing:
            ongoing.remove(event)


def _follow_pair(m, a: int, b: int, ongoing: list[dict]) -> None:
    """`Events.followPair` (`events.ts:520`)."""
    relation = _relation(m, a, b)
    kind = RELATION_KINDS.get(relation) if relation else None
    first, second = (b, a) if relation == "Vassal" else (a, b)

    def matches(event: dict) -> bool:
        return event["type"] == kind and (event["type"] != "vassalage" or
                                          (event["suzerain"] == first and event["vassal"] == second))

    named = [event for event in ongoing if _names(event, a, b)]
    if not kind and not named:
        return
    _end_relations(m, [e for e in named if not matches(e) and (e["type"] != "war" or _leads(e, a, b))], ongoing)
    if not kind or any(matches(e) for e in named):
        return
    today = present(m)
    reopened = None
    for event in reversed(events(m)):
        if (event.get("type") in RELATION_TYPES and matches(event) and event.get("end") == today
                and (_leads(event, a, b) if event["type"] == "war" else _names(event, a, b))):
            reopened = event
            break
    if reopened is not None:
        m.mark_dirty("events")
        del reopened["end"]
        ongoing.append(reopened)
    else:
        ongoing.append(_add_generated(m, _relation_event(m, kind, first, second, today)))


def follow_relations(m, pairs) -> None:
    """`Events.followRelations` (`events.ts:413`) : met les guerres, alliances et vassalités en cours
    des paires au diapason de leur relation actuelle. Appelée par `set_relation`."""
    m.mark_dirty("events")
    seen = set()
    ongoing = [e for e in events(m) if e.get("type") in RELATION_TYPES and "end" not in e]
    for a, b in pairs:
        key = (min(a, b), max(a, b))
        if a == b or key in seen:
            continue
        seen.add(key)
        _follow_pair(m, a, b, ongoing)


def _current_act(m, act: str) -> dict | None:
    """`Events.currentAct`."""
    today = present(m)
    for event in reversed(events(m)):
        if (event.get("type") == "custom" and event.get("act") == act and event.get("start") == today
                and event.get("end") == today):
            return event
    return None


def log_act(m, act: str, name: str, states: list[int], tag: str) -> int:
    """`Events.logAct` (`events.ts:432`) : un acte généré (déplacement de capitale, cession…) ; le
    refaire aujourd'hui pour le même sujet met à jour l'événement."""
    m.mark_dirty("events")
    previous = _current_act(m, act)
    if previous is not None:
        previous["name"] = name
        previous["states"] = list(states)
        return previous["i"]
    today = present(m)
    return _add_generated(m, {"type": "custom", "name": name, "start": today, "end": today,
                              "states": list(states), "tags": [tag], "act": act, "auto": True})["i"]


def forget_acts(m, state_id: int | None = None) -> None:
    """`Events.forgetActs` : détache les événements de leurs actes générés."""
    for event in list_events(m, type="custom"):
        if "act" in event and (state_id is None or state_id in (event.get("states") or [])):
            m.mark_dirty("events")
            del event["act"]


def drop_regiments(m, gone) -> None:
    """`Events.dropRegiments` (`events.ts:323`) : délie des batailles les régiments dissous, pour
    qu'un numéro réemployé n'en hérite pas. `gone(ref)` reçoit `{"state", "i"}`."""
    for battle in list_events(m, type="battle"):
        refs = battle.get("regiments")
        if not refs:
            continue
        kept = [ref for ref in refs if not gone(ref)]
        if len(kept) == len(refs):
            continue
        m.mark_dirty("events")
        if kept:
            battle["regiments"] = kept
        else:
            del battle["regiments"]


def move_regiments(m, moves) -> None:
    """`Events.moveRegiments` (`events.ts:313`) : les batailles suivent les nouveaux numéros des
    régiments (rattachement). `moves` : [(ancien {state, i}, nouveau {state, i})]."""
    targets = {f"{a['state']}-{a['i']}": b for a, b in moves}
    for battle in list_events(m, type="battle"):
        refs = battle.get("regiments")
        if not refs or not any(f"{r['state']}-{r['i']}" in targets for r in refs):
            continue
        m.mark_dirty("events")
        moved = [targets.get(f"{r['state']}-{r['i']}", r) for r in refs]
        unique = {}
        for ref in moved:
            unique[f"{ref['state']}-{ref['i']}"] = ref  # Map : la dernière valeur, à la place de la première clé
        battle["regiments"] = list(unique.values())
