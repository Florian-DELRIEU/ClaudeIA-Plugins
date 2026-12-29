"""Lecture des cartes plus anciennes que la version supportée, par une conversion **en mémoire**.

`convert` met les blocs d'une carte de la 1.108.0 à la 1.162.1 à la forme actuelle, pour que les
fonctions de lecture de la lib s'y appliquent. Le fichier n'est jamais réécrit : une ancienne
carte reste en lecture seule, et seul FMG la migre vraiment (l'ouvrir, puis la ré-enregistrer).

Portage des conversions **déterministes** de `src/services/migrations/map-update.ts` et
`options-update.ts` (FMG 1.163.0). Ce que FMG tire au hasard, calcule à partir de la géométrie ou
invente pour une ancienne carte n'est pas reproduit : `convert` le dit dans ses remarques, et la
lib le rend absent.
"""
from __future__ import annotations

import copy
import re
import xml.etree.ElementTree as ElementTree

from . import climate_data, layout
from .serialize import dumps_js, loads

__all__ = ["OLDEST_READABLE", "BLOCKS_BY_VERSION", "convert", "LegacyError"]

OLDEST_READABLE = (1, 108, 0)

# Nombre de blocs écrits par chaque version étiquetée de FMG (relevé dans `save.ts`) : un bloc
# ajouté l'a toujours été à la fin, donc un numéro de bloc garde son sens d'une version à l'autre.
BLOCKS_BY_VERSION = {"1.108.12": 39, "1.134.0": 46, "1.152.1": 53, "1.157.0": 56, "1.158.0": 56, "1.159.0": 57,
                     "1.162.1": 57}

_EMPTY_LISTS = (32, 35, 37, 38, 39, 42, 43, 46, 47, 49, 52, 53, 56)  # map-update.ts : LIST_RECORDS
_CELL_DEFAULTS = (26, 27, 40, 44, 54, 55)  # un zéro par cellule

# map-entities.ts : identifiant d'élément d'une ancienne note → entité
_ELEMENTS = (
    (re.compile(r"^burg(?:Label)?(\d+)$"), "burg"), (re.compile(r"^marker(\d+)$"), "marker"),
    (re.compile(r"^state(?:Label)?(\d+)$"), "state"), (re.compile(r"^province(?:Label)?(\d+)$"), "province"),
    (re.compile(r"^river(?:Label)?(\d+)$"), "river"), (re.compile(r"^(?:route(?:Label)?|road)(\d+)$"), "route"),
    (re.compile(r"^(?:feature|lake)_(\d+)$"), "feature"), (re.compile(r"^zone(\d+)$"), "zone"),
    (re.compile(r"^(?:journey(\d+)|segment(\d+)_\d+)$"), "journey"), (re.compile(r"^market(\d+)$"), "market"),
    (re.compile(r"^culture(\d+)$"), "culture"), (re.compile(r"^religion(\d+)$"), "religion"),
    (re.compile(r"^biome(\d+)$"), "biome"),
)
_REGIMENT = re.compile(r"^regiment(\d+)-(\d+)$")
_INDEX = {"burg": 15, "marker": 35, "state": 14, "province": 30, "river": 32, "route": 37, "feature": 12, "zone": 38,
          "journey": 52, "market": 42, "culture": 13, "religion": 29}


class LegacyError(ValueError):
    """Cette ancienne carte n'a pas la structure attendue : elle ne se lit que pour un diagnostic."""


def _rn(value: float, decimals: int) -> float:
    from .fmg_rules import rn

    return rn(value, decimals)


def _objects(items) -> list[dict]:
    return [item for item in items if isinstance(item, dict)] if isinstance(items, list) else []


def _number(text: str) -> float:
    value = float(text)
    return int(value) if value == int(value) else value


def _safe_json(text: str):
    try:
        return loads(text) if text else None
    except ValueError:
        return None


# --- Réglages (bloc 1) --------------------------------------------------------------------------

def _pipe_settings(data: list[str]) -> dict:
    """`readPipeSettings` : avant la 1.152.0, les réglages étaient des champs séparés par « | »."""
    header, fields = data[0].split("|"), data[1].split("|")
    fields += [""] * (27 - len(fields))
    old = _safe_json(fields[19])
    old = old if isinstance(old, dict) else {}
    grid = _safe_json(data[6]) or {}
    points = grid.get("cellsDesired") or len(grid.get("points") or []) or 10000
    settings = {
        "seed": header[3],
        "graph": {"width": _number(header[4]), "height": _number(header[5]), "points": points},
        "geography": {"mapSize": 100, "latitude": 50, "longitude": 50},
        "climate": {"temperature": {"equator": 27, "northPole": -30, "southPole": -15}, "precipitation": 100,
                    "winds": [225, 45, 225, 315, 135, 315]},
        "cultures": {"set": "world"},
        "lore": {"name": fields[20], "description": "", "calendar": {"year": 1000, "era": "Era", "eraShort": "E"}},
        "units": {"distance": {"unit": fields[0] or "km", "scale": _number(fields[1] or "3")},
                  "area": {"unit": fields[2] or "square"},
                  "height": {"unit": fields[3] or "m", "exponent": _number(fields[4] or "2")},
                  "temperature": {"unit": fields[5] or "°C"},
                  "population": {"scale": _number(fields[12] or "1000"),
                                 "urbanization": {"rate": _number(fields[13] or "1"),
                                                  "density": _number(fields[24] or "10")}}},
        "labels": old.get("labels") or {"groups": []},
        "style": {"preset": fields[22] or "default"},
        "military": {"units": old.get("military") or []},
        "transports": old.get("transports") or [],
        "burgs": {"groups": (old.get("burgs") or {}).get("groups") or []},
    }
    geography, climate, calendar = settings["geography"], settings["climate"], settings["lore"]["calendar"]
    for position, target, key in ((14, geography, "mapSize"), (15, geography, "latitude"), (25, geography, "longitude"),
                                  (18, climate, "precipitation")):
        if fields[position]:
            target[key] = _number(fields[position])
    for source, target, key in (("mapSize", geography, "mapSize"), ("latitude", geography, "latitude"),
                                ("longitude", geography, "longitude"), ("prec", climate, "precipitation"),
                                ("winds", climate, "winds"), ("year", calendar, "year"), ("era", calendar, "era"),
                                ("eraShort", calendar, "eraShort"),
                                ("temperatureEquator", climate["temperature"], "equator"),
                                ("temperatureNorthPole", climate["temperature"], "northPole"),
                                ("temperatureSouthPole", climate["temperature"], "southPole")):
        if old.get(source) is not None:
            target[key] = old[source]
    coordinates = _safe_json(data[2])
    if coordinates:
        geography["coordinates"] = coordinates
    return settings


def _to_koppen(biome_ids) -> list[str]:
    """`OptionsUpdate.toKoppen` : numéros de biomes (liste ou texte) → classes de Köppen."""
    if isinstance(biome_ids, list):
        ids = [str(i) for i in biome_ids]
    else:
        ids = str(biome_ids or "").split(",")
    found = {code for i in ids if i.strip().isdigit() for code in climate_data.BIOME_KOPPEN.get(int(i), ())}
    return [code for code in climate_data.KOPPEN_CODES if code in found]


def _koppen_record(by_biome: dict) -> dict:
    by_class: dict[str, float] = {}
    for identifier, value in by_biome.items():
        for code in _to_koppen(identifier):
            by_class[code] = max(by_class.get(code, value), value)
    return by_class


def _compress(codes: list[str]) -> list[str]:
    """`compressKoppen` : un groupe entier par son code."""
    left, names = set(codes), []
    for group in climate_data.KOPPEN_GROUPS:
        classes = [code for code in climate_data.KOPPEN_CODES if code.startswith(group)]
        if all(code in left for code in classes):
            names.append(group)
            left -= set(classes)
    return names + [code for code in climate_data.KOPPEN_CODES if code in left]


def _update_settings(settings: dict, older) -> None:
    """`OptionsUpdate.updateMap` : chaque changement de forme des réglages, dans l'ordre."""
    from .military import upgrade_legacy_unit

    military = settings.setdefault("military", {"units": []})
    groups = _objects((settings.get("burgs") or {}).get("groups"))
    label_groups = _objects((settings.get("labels") or {}).get("groups"))
    if older((1, 144, 0)):
        for group in label_groups:
            layer = group.get("layerDependency")
            group.update({"layerDependency": climate_data.LEGACY_LAYER_IDS[layer]}
                         if layer in climate_data.LEGACY_LAYER_IDS else {})
    if older((1, 152, 0)):
        for group in groups:
            for key in ("states", "cultures", "religions"):
                if isinstance(group.get(key), str):
                    group[key] = [int(i) for i in group[key].split(",") if i.strip().isdigit()]
        for group in label_groups:
            zoom = group.get("zoom")
            for key in ("min", "max") if isinstance(zoom, dict) else ():
                if isinstance(zoom.get(key), (int, float)) and zoom[key] < 0:
                    zoom[key] = 0
    if older((1, 154, 0)) and isinstance(settings.get("labels"), dict):
        settings["labels"].pop("resizeOnZoom", None)
    if older((1, 155, 0)) and isinstance(settings.get("graph"), dict):
        settings["graph"].setdefault("sampling", "square")
        settings["graph"].setdefault("jitter", 0.9)
    if older((1, 159, 0)):
        military["units"] = [upgrade_legacy_unit(unit) for unit in _objects(military.get("units"))]
    if not older((1, 163, 0)):
        return

    climate = settings.get("climate")
    if isinstance(climate, dict):
        winds = climate.get("winds")
        if isinstance(winds, list) and len(winds) == 6 and all(isinstance(wind, (int, float)) for wind in winds):
            climate["winds"] = [{"latitude": latitude, "direction": wind % 360}
                                for latitude, wind in zip((75, 45, 15, -15, -45, -75), winds)]
        climate.setdefault("monsoons", None)
        climate.setdefault("gyres", None)
        climate.setdefault("anomalies", [])
    calendar = (settings.get("lore") or {}).get("calendar")
    if isinstance(calendar, dict):
        calendar.setdefault("month", 7)  # le 15 juillet : le jour que représentait l'ancien climat
        calendar.setdefault("day", 15)
    for limited in [*_objects(military.get("units")), *groups]:
        koppen = _to_koppen(limited.pop("biomes", None))
        if koppen:
            limited["koppen"] = koppen
    for good in _objects(settings.get("goods")):
        preset = climate_data.DEFAULT_GOOD_RULES.get(good.get("name"))
        output = good.pop("biomeOutput", None)
        if output:
            koppen = (preset or {}).get("koppenOutput") if preset is not None else _koppen_record(output)
            if koppen is not None:
                good["koppenOutput"] = copy.deepcopy(koppen)
        factors = good.get("multipliers")
        if isinstance(factors, dict) and "biome" in factors:
            factors["koppen"] = _koppen_record(factors.pop("biome") or {})
        rule = good.get("distribution")
        if isinstance(rule, str) and re.search(r"\bbiome\(", rule):
            if preset and preset.get("distribution"):
                good["distribution"] = preset["distribution"]
            else:
                good["distribution"] = re.sub(
                    r"\bbiome\(([^)]*)\)",
                    lambda match: "koppen(" + ", ".join(f'"{name}"' for name in _compress(_to_koppen(match[1]))) + ")",
                    rule)


# --- Biomes et bases de noms (blocs 3 et 31) ---------------------------------------------------

def _biomes(record: str) -> list[dict]:
    """`v1_139_0_biomes` et `v1_163_0_biomes` : les biomes du bloc 3, dans leurs deux écritures."""
    defaults = climate_data.DEFAULT_BIOMES
    if record.startswith("["):
        biomes = _objects(loads(record))
        for biome in biomes:
            for key in ("cells", "area", "rural", "urban"):
                biome.pop(key, None)
    else:
        colors, habitability, names = ([*record.split("|"), "", "", ""][k].split(",") for k in range(3))
        biomes = []
        for i in range(max(len(defaults), len(colors), len(habitability), len(names))):
            default = defaults[i] if i < len(defaults) else {}
            pick = lambda values: values[i] if i < len(values) else ""  # noqa: B023, E731
            name = pick(names) or default.get("name") or "Custom"
            biomes.append({
                "i": i, "name": name, "color": pick(colors) or default.get("color", "#999999"),
                "habitability": _number(pick(habitability)) if pick(habitability) else default.get("habitability", 50),
                "development": default.get("development", 0), "iconsDensity": default.get("iconsDensity", 0),
                "icons": copy.deepcopy(default.get("icons", {})), "cost": default.get("cost", 50),
                **({"removed": True} if name == "removed" else {})})
    for biome in biomes:
        icons = biome.get("icons")
        if isinstance(icons, list):  # avant la 1.154.0 : une entrée répétée autant de fois que son poids
            biome["icons"] = {name: {"weight": icons.count(name)} for name in dict.fromkeys(icons)}
        default = defaults[biome["i"]] if isinstance(biome.get("i"), int) and 0 <= biome["i"] < len(defaults) else {}
        for key in ("types", "rules"):
            if key in default:
                biome[key] = copy.deepcopy(default[key])
    return biomes


def _name_bases(record: str) -> tuple[list[str], list[dict]]:
    """`updateNameBases` : `(identifiant de chaque ancien numéro, bases propres à la carte)`."""
    legacy = list(climate_data.NAME_BASE_IDS[:climate_data.LEGACY_BASE_COUNT])
    if not record:
        return legacy, []
    pieces, piece = [], None
    for part in record.split("/"):  # un « / » tapé dans un champ coupe une base : on la recolle
        piece = part if piece is None else f"{piece}/{part}"
        if len(piece.split("|")) >= 6:
            pieces.append(piece.split("|"))
            piece = None
    if piece is not None:
        pieces.append(piece.split("|"))
    ids, own, taken = [], [], list(climate_data.NAME_BASE_IDS)
    for index, fields in enumerate(pieces):
        name, low, high, doubled, _, names = (fields + [""] * 6)[:6]
        if len(names.split(",")) <= 2 and index < len(legacy):
            ids.append(legacy[index])
            continue
        free = [i for i in taken if index >= len(legacy) or i != legacy[index]]
        slug = re.sub(r"^-|-$", "", re.sub(r"[\W_]+", "-", name.lower())) or "base"
        identifier, number = slug, 2
        while identifier in free:
            identifier, number = f"{slug}-{number}", number + 1
        taken.append(identifier)
        bounds = [int(v) if v.strip().isdigit() else default for v, default in ((low, 5), (high, 12))]
        own.append({"id": identifier, "name": name or "Base", "length": bounds,
                    "places": {"names": names.split(",") if names else []}})
        ids.append(identifier)
    return ids, own


# --- Entités ------------------------------------------------------------------------------------

def _icon(value):
    """`legacyIconReference` : un texte (émoji) devient un glyphe ; une image est laissée telle quelle."""
    from .annotations import icon_glyph
    from .fmg_rules import icon_kind

    if not isinstance(value, str) or not value or icon_kind(value) or re.match(r"^(data:|https?:|<|\./|/)", value):
        return value
    return icon_glyph(value)


def _burg_groups_from_svg(entities: dict, settings: dict, svg: str) -> bool:
    """`v1_109_0` : avant la 1.109.0, le groupe d'une ville n'était écrit que dans le dessin."""
    try:
        root = ElementTree.fromstring(svg)
    except ElementTree.ParseError:
        return False
    local = lambda tag: tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""  # noqa: E731
    holder = next((node for node in root.iter() if node.get("id") == "burgIcons"), None)
    if holder is None:
        return False
    burgs, groups = entities[15], []
    for node in holder.iter():
        if node is holder or local(node.tag) != "g":
            continue
        name = node.get("id")
        groups.append({"name": name, "active": True, "order": len(groups) + 1, "isDefault": name == "towns",
                       **({"features": {"capital": True}} if name == "cities" else {}), "preview": "watabou-city"})
        for child in node:
            match = re.match(r"^burg(\d+)$", child.get("id") or "")
            index = int(match[1]) if match else 0
            if local(child.tag) in ("circle", "use") and 0 < index < len(burgs) and isinstance(burgs[index], dict):
                burgs[index]["group"] = name
    if groups and not any(group["isDefault"] for group in groups):
        groups[0]["isDefault"] = True
    settings.setdefault("burgs", {})["groups"] = groups
    return bool(groups)


def _measurers(record: str) -> list[dict]:
    """`v1_138_0` : les règles de mesure, écrites en texte dans le bloc 33."""
    result = []
    for text in record.split("; "):
        kind, _, points = text.partition(": ")
        if kind in ("Ruler", "Opisometer", "RouteOpisometer", "Planimeter") and points:
            result.append({"type": kind, "points": [[_number(v) for v in pair.split(",")] for pair in points.split(" ")]})
    return result


def _find(entities: dict, settings: dict, kind: str, identifier: int):
    items = settings.get("biomes") if kind == "biome" else entities[_INDEX[kind]]
    items = items or []
    if 0 <= identifier < len(items) and isinstance(items[identifier], dict) and items[identifier].get("i") == identifier:
        return items[identifier]
    return next((e for e in _objects(items) if e.get("i") == identifier), None)


def _entity_names(kind: str, entity: dict) -> set:
    """Les noms sous lesquels une note pouvait titrer son entité (`MapEntities.getName`, `shortName`)."""
    name = entity.get("name")
    if kind in ("state", "province"):
        return {entity.get("fullName") or name, name}
    if kind == "river":
        return {f"{name} {entity.get('type')}"}
    if kind == "feature":
        return {name or f"{entity.get('subtype') or entity.get('type')} {entity.get('i')}"}
    return {name}


def _attach_notes(entities: dict, settings: dict, record: str) -> int:
    """`v1_152_0` : range chaque note du bloc 4 sur l'entité qu'elle décrit ; rend le nombre de
    notes qui ne désignent plus rien."""
    parsed = _safe_json(record)
    notes = [n for n in _objects(parsed) if isinstance(n.get("id"), str) and isinstance(n.get("legend"), str)]
    notes.sort(key=lambda note: "Label" in note["id"])
    noted: list[int] = []
    orphans = 0
    for note in notes:
        identifier, title, text = note["id"], note.get("name"), note["legend"]
        entity = kind = None
        regiment = _REGIMENT.match(identifier)
        if regiment:
            kind, state = "regiment", _find(entities, settings, "state", int(regiment[1]))
            entity = next((r for r in _objects((state or {}).get("military")) if r.get("i") == int(regiment[2])), None)
        else:
            for pattern, name in _ELEMENTS:
                match = pattern.match(identifier)
                if match:
                    kind, number = name, int(next(g for g in match.groups() if g is not None))
                    entity = _find(entities, settings, kind, number)
                    if kind == "marker":  # deux marqueurs au même numéro : chacun sa note
                        same = [e for e in _objects(entities[35]) if e.get("i") == number]
                        entity = next((e for e in same if id(e) not in noted), same[0] if same else None)
                    break
        if entity is None:
            orphans += bool(text)
            continue
        if kind == "marker":
            noted.append(id(entity))
            if title and title != identifier:
                entity["name"] = title
        elif text and title and title != identifier and title not in _entity_names(kind, entity):
            text = f"<h3>{title}</h3>{text}"  # un autre titre que le nom de l'entité est gardé
        if text:
            entity["note"] = (entity.get("note") or "") + text
    for marker in _objects(entities[35]):
        if not marker.get("name"):
            kind = str(marker.get("type") or "").replace("-", " ")
            marker["name"] = kind[:1].upper() + kind[1:] if kind else "Marker"
    return orphans


def _economy(entities: dict, settings: dict) -> None:
    """`migrateEconomyRun` et les finances de la 1.157.0 : échanges sommés par ville, marché et bien ;
    taxes et trésor rangés dans `state.economy`."""
    goods = {good.get("i") for good in _objects(settings.get("goods"))}
    markets = {market.get("i") for market in _objects(entities[42])}
    burgs = entities[15]
    alive = {b["i"] for b in _objects(burgs) if b.get("i") and not b.get("removed")}
    legacy = [deal for deal in entities[43] if isinstance(deal, dict)]
    last_sale = max((k for k, deal in enumerate(legacy) if deal.get("sellerType") == "burg"), default=-1)
    summed: dict[tuple, list] = {}
    for position, deal in enumerate(legacy):
        if deal.get("sellerType") == deal.get("buyerType"):
            continue
        selling = deal.get("sellerType") == "burg"
        burg, market = (deal["seller"], deal["buyer"]) if selling else (deal["buyer"], deal["seller"])
        if burg not in alive or market not in markets or deal.get("good") not in goods:
            continue
        kind = 0 if selling else 1 if position < last_sale else 2
        line = summed.setdefault((burg, market, deal["good"], kind), [burg, market, deal["good"], kind, 0, 0, 0, 0, 0])
        units = line[4] + deal["units"]
        line[5] = (line[4] * line[5] + deal["units"] * deal["price"]) / units if units else 0
        line[4] = units
        line[6] += deal.get("tax") or 0
        line[7] += deal.get("tariff") or 0
    if legacy:
        entities[43] = [[*line[:4], _rn(line[4], 2), _rn(line[5], 4), _rn(line[6], 2), _rn(line[7], 2), line[8]]
                        for line in summed.values()]
    for burg in _objects(burgs):
        burg.pop("market", None)
        if not burg.get("i") or "production" not in burg:
            continue
        made: dict[int, float] = {}
        for item in _objects(burg.get("production")):
            if item.get("goodId") in goods:
                made[item["goodId"]] = made.get(item["goodId"], 0) + item["units"]
        burg["production"] = [[good, _rn(made[good], 2)] for good in sorted(made) if made[good]]
    for state in _objects(entities[14]):
        old = {key: state.pop(key) for key in ("salesTax", "pollTax", "marketFee", "treasury", "tariffs") if key in state}
        if "economy" not in state and old:
            treasury = old.get("treasury") or 0
            state["economy"] = {"salesTax": old.get("salesTax") or 0, "pollTax": old.get("pollTax") or 0,
                                "adjustments": [], "collected": treasury, "treasury": treasury,
                                "tariffs": old.get("tariffs") or []}


def _goods(entities: dict, settings: dict, cells: list[str]) -> None:
    """Icônes (1.154.0) et gisements par nombre (1.157.0)."""
    counts: dict[str, int] = {}
    for value in cells:
        counts[value] = counts.get(value, 0) + 1
    for good in _objects(settings.get("goods")):
        if isinstance(good.get("icon"), str):
            good["icon"] = re.sub(r"^good-", "goods-", re.sub(r"^good-custom-", "custom-goods-", good["icon"]))
        good.setdefault("tags", [])
        chance = good.pop("chance", None)
        count = counts.get(str(good.get("i")), 0)
        if chance and good.get("distribution") and count:
            good["deposits"] = [max(1, int(count * 0.75 + 0.5)), max(1, int(count * 1.25 + 0.5))]


def _history(entities: dict, settings: dict) -> list[dict]:
    """`migrateHistory` (1.159.0), sans hasard : toutes les guerres connues, là où FMG n'en garde
    qu'un échantillon des passées, et aucune des dates qu'il invente."""
    states = entities[14]
    by_id = {state.get("i"): state for state in _objects(states)}
    calendar = (settings.get("lore") or {}).get("calendar") or {}
    year = calendar.get("year") or 0
    wars: dict[tuple, dict] = {}
    for state in _objects(states):
        for campaign in _objects(state.pop("campaigns", None)):
            key = tuple(campaign.get(k) for k in ("name", "start", "end", "attacker", "defender"))
            wars.setdefault(key, {**campaign, "named": []})["named"].append(state.get("i"))

    def alive(i) -> bool:
        return bool(i) and i in by_id and not by_id[i].get("removed")

    def relation(a, b):
        diplomacy = by_id[a].get("diplomacy") if alive(a) and alive(b) else None
        return diplomacy[b] if isinstance(diplomacy, list) and b < len(diplomacy) else None

    events = []
    for war in wars.values():
        attacker, defender, start, end = (war.get(k) for k in ("attacker", "defender", "start", "end"))
        known = attacker is not None
        attackers, defenders = ([attacker] if attacker else []), ([defender] if defender else [])
        if end is None and known and relation(attacker, defender) != "Enemy":
            end = year
        elif end is None and known and defender:
            for i in by_id:
                if not alive(i) or i in (attacker, defender):
                    continue
                against = relation(i, attacker) == "Enemy", relation(i, defender) == "Enemy"
                if against == (True, False):
                    defenders.append(i)
                elif against == (False, True):
                    attackers.append(i)
        event = {"type": "war", "name": war.get("name") or "War", "start": str(int(start or 0))}
        if end is not None:
            event["end"] = str(int(max(end, start or 0)))
        if known:
            event.update(attackers=attackers, defenders=defenders)
        else:  # avant la 1.109 : la carte dit quels états y ont pris part, pas de quel côté
            event.update(type="custom", states=sorted(set(war["named"])))
        events.append({**event, "tags": ["war"], "auto": True})
    events.sort(key=lambda event: int(event["start"]))

    from .fmg_rules import escape_html

    first = states[0] if states and isinstance(states[0], dict) else {}
    chronicle = [entry for entry in first.pop("diplomacy", None) or [] if isinstance(entry, list) and entry]
    if chronicle:
        text = lambda value: escape_html(value).replace("&quot;", '"').replace("&#39;", "'")  # noqa: E731
        note = "".join(f"<p><b>{text(title)}</b>{''.join(f'<br>{text(line)}' for line in lines)}</p>"
                       for title, *lines in chronicle)
        events.append({"type": "custom", "name": "Relations history", "start": str(int(year)), "end": str(int(year)),
                       "tags": ["relations"], "note": note})
    for identifier, event in enumerate(events):
        event["i"] = identifier
    return events


# --- Conversion ---------------------------------------------------------------------------------

def _koppen_under_landmass(layers: dict) -> None:
    """1.163.1 : le calque Köppen passe sous les biomes s'il était resté sous les terres."""
    order = layers.get("order") or []
    if all(name in order for name in ("biomes", "koppen", "landmass")) and \
            order.index("koppen") < order.index("landmass"):
        order.remove("koppen")
        order.insert(order.index("biomes"), "koppen")


def convert(blocks: list[bytes], version: tuple[int, ...]) -> tuple[list[bytes], list[str]]:
    """Les 57 blocs de la forme actuelle, et ce qui manque ou n'a pas été converti, en phrases.

    Lève `LegacyError` si la carte est trop ancienne ou n'a pas la structure attendue.
    """
    if version < OLDEST_READABLE:
        raise LegacyError("elle est antérieure à la 1.108, la plus ancienne que je sache lire")
    if not 39 <= len(blocks) <= layout.BLOCK_COUNT:
        raise LegacyError(f"elle a {len(blocks)} blocs, hors de ce que FMG a écrit depuis la 1.108 (39 à 57)")

    def older(than: tuple[int, int, int]) -> bool:
        return version < than

    remarks: list[str] = []
    try:
        data = [raw.decode("utf-8") for raw in blocks] + [""] * (layout.BLOCK_COUNT - len(blocks))
        settings = loads(data[1]) if data[1].lstrip().startswith("{") else _pipe_settings(data)
        if data[41]:  # avant la 1.157.0, les biens avaient leur bloc
            settings["goods"] = loads(data[41])
        settings.setdefault("goods", [])

        data[29] = data[29] or '[{"i":0,"name":"No religion"}]'
        data[30] = data[30] or "[0]"
        data[36] = data[36] or "{}"
        for index in _EMPTY_LISTS:
            data[index] = data[index] or "[]"
        missing_cells = [index for index in _CELL_DEFAULTS if not data[index]]
        for index in missing_cells:
            data[index] = ",".join("0" * (data[16].count(",") + 1))
        data[50] = data[50] or '{"order":[],"active":[]}'
        for index in (48, 51):
            data[index] = data[index] or "{}"
        entities = {block.index: loads(data[block.index]) for block in layout.json_blocks() if block.index != 1}

        if "biomes" not in settings:
            settings["biomes"] = _biomes(data[3])
        if "nameBases" not in settings:
            ids, settings["nameBases"] = _name_bases(data[31])
            for culture in _objects(entities[13]):
                if isinstance(culture.get("base"), int):
                    base = culture["base"]
                    culture["base"] = ids[base] if 0 <= base < len(ids) else climate_data.NAME_BASE_IDS[0]
        _update_settings(settings, older)
        if older((1, 163, 1)):
            _koppen_under_landmass(entities[50])
        if older((1, 163, 2)):
            for feature in _objects(entities[12]):
                if isinstance(feature.get("coastline"), dict):
                    feature["coastline"].setdefault("curve", "default")
            if isinstance(settings.get("coastline"), dict):
                settings["coastline"].setdefault("curve", "default")
        if older((1, 164, 0)):
            entities[50]["order"] = ["controls" if layer == "debug" else layer
                                     for layer in entities[50].get("order") or []]

        if older((1, 109, 0)) and not _burg_groups_from_svg(entities, settings, data[5]):
            remarks.append("les groupes de villes, écrits dans le dessin, n'ont pas pu être relus")
        if older((1, 113, 0)):
            for zone in _objects(entities[38]):
                zone["cells"] = list(dict.fromkeys(zone.get("cells") or []))
        if data[33]:
            entities[46] = _measurers(data[33])
        if older((1, 146, 0)):
            for feature in _objects(entities[12]):
                feature["subtype"] = feature.get("group")
        if older((1, 152, 0)):
            orphans = _attach_notes(entities, settings, data[4])
            if orphans:
                remarks.append(f"{orphans} note(s) décrivent un élément qui n'existe plus ou une étiquette libre")
        regiments = [(state, r) for state in _objects(entities[14]) for r in _objects(state.get("military"))]
        if older((1, 154, 0)):
            for item in [*_objects(entities[35]), *(r for _, r in regiments), *_objects(settings["military"]["units"])]:
                if "icon" in item:
                    item["icon"] = _icon(item["icon"])
            seen: dict[int, set] = {}
            for state, regiment in regiments:
                regiment["state"] = state.get("i")
                used = seen.setdefault(id(state), set())
                if regiment.get("i") in used:
                    regiment["i"] = max(r.get("i", 0) for r in state["military"]) + 1
                used.add(regiment.get("i"))
        if older((1, 155, 0)):
            for index in (12, 13, 14, 15, 29, 30, 32, 35, 37, 38):
                for entity in _objects(entities[index]):
                    entity.setdefault("tags", [])
            for _, regiment in regiments:
                regiment.setdefault("tags", [])
        if older((1, 157, 0)):
            for biome, default in zip(settings["biomes"], climate_data.DEFAULT_BIOMES):
                biome.setdefault("development", default["development"])
            scale = settings["units"]["population"]["scale"]
            for _, regiment in regiments:
                regiment["a"] = (regiment.get("a") or 0) / scale
                regiment["u"] = {unit: men / scale for unit, men in (regiment.get("u") or {}).items()}
            _goods(entities, settings, data[40].split(","))
            _economy(entities, settings)
        if older((1, 159, 0)):
            entities[56] = _history(entities, settings)
    except (ValueError, KeyError, TypeError, IndexError, AttributeError) as error:
        raise LegacyError(f"sa structure n'est pas celle attendue ({type(error).__name__} : {error})") from None

    for limit, text in (
            ((1, 159, 0), "l'histoire ne contient que les guerres et la chronique écrites dans la carte ; FMG y ajoute des "
                          "dates tirées au hasard pour les conflits et vassalités sans date"),
            ((1, 157, 0), "le développement, la prospérité, le budget des états, la commission des marchés et le prix du "
                          "transport n'existaient pas : FMG les calcule à l'ouverture"),
            ((1, 156, 0), "les légendes, écrites dans le dessin, ne sont pas converties"),
            ((1, 144, 0), "l'état des calques, écrit dans le dessin, n'est pas converti"),
            ((1, 140, 0), "les étiquettes libres, écrites dans le dessin, ne sont pas converties"),
            ((1, 124, 0), "il n'y avait pas d'économie (biens, marchés, échanges) : FMG l'invente à l'ouverture"),
            ((1, 111, 0), "la glace, écrite dans le dessin, n'est pas convertie")):
        if older(limit):
            remarks.append(text)

    converted = [text.encode("utf-8", "surrogatepass") for text in data]
    converted[1] = dumps_js(settings).encode("utf-8")
    for index, value in entities.items():
        converted[index] = dumps_js(value).encode("utf-8")
    for block in layout.BLOCKS:
        if block.kind == layout.EMPTY:
            converted[block.index] = b""  # un tableau vide s'écrit « rien » dans un bloc (Array.join)
    return converted, remarks
