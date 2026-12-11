"""Annotations : marqueurs, zones, voyages, règles, étiquettes, légendes, calques, notes.

Aucun de ces tableaux n'est indexé par `i` : on cherche toujours par identifiant, jamais par
position.

Édition (section « Édition », étape E12) : chaque fonction porte les validations et les effets
de la fonction FMG citée (D20) et marque elle-même les blocs modifiés. Un placement n'accepte
qu'une position déjà connue de la carte (D16, `positions.py`).
"""
from __future__ import annotations

import re

from . import positions
from .entities import NotSupported, living
from .fmg_rules import (EditError, icon_kind, is_safe_html, parse_tags, require_color, require_name, require_number_range,
                        require_one_of, rn)

__all__ = [
    "markers", "zones", "journeys", "measurers", "added_labels", "legends", "active_layers",
    "by_id", "notes",
    # édition (E12)
    "CONFIGURED_MARKER_TYPES", "MARKER_PINS", "PERMANENT_LAYERS", "MEASURER_TYPES", "icon_glyph", "icon_reference",
    "add_marker", "rename_marker", "set_marker_type", "set_marker_icon", "set_marker_flags",
    "set_marker_appearance", "move_marker", "remove_marker", "rename_item", "set_item_type", "recolor_item",
    "set_item_hidden", "set_journey_locked", "set_item_note", "set_item_tags", "remove_item", "add_label",
    "add_measurer", "remove_measurer", "set_legend", "remove_legend", "set_active_layers", "show_layers",
]


def markers(m) -> list[dict]:
    return list(m.get("markers"))


def zones(m, kind: str | None = None) -> list[dict]:
    """Zones de la carte ; `kind="Rebels"` pour les seuls rebelles."""
    return [zone for zone in m.get("zones") if kind is None or zone.get("type") == kind]


def journeys(m) -> list[dict]:
    return list(m.get("journeys"))


def measurers(m) -> list[dict]:
    return list(m.get("measurers"))


def added_labels(m) -> list[dict]:
    """Étiquettes ajoutées à la main. Celles des entités sont dans `state.label` et `burg.label`."""
    return list(m.get("added_labels"))


def legends(m) -> list[dict]:
    return list(m.get("legends"))


def active_layers(m) -> list[str]:
    return list(m.get("layers").get("active", []))


def by_id(items, identifier):
    """Élément d'un tableau non indexé dont le champ `i` vaut `identifier`, ou None."""
    for item in items:
        if isinstance(item, dict) and item.get("i") == identifier:
            return item
    return None


def notes(m) -> list[dict]:
    """Toutes les notes de la carte, là où FMG les range : sur les entités elles-mêmes.

    Chaque entrée : `kind` (burg, state, province, culture, religion, regiment, marker, zone,
    journey, market, label, event), `id`, `name`, `note`. Un régiment a pour `id` « état-régiment ».
    """
    result = []

    def collect(kind, items, label=lambda e: e.get("name")):
        for entity in items:
            if isinstance(entity, dict) and entity.get("note"):
                result.append({"kind": kind, "id": entity.get("i"), "name": label(entity), "note": entity["note"]})

    collect("burg", living(m.get("burgs")))
    collect("province", living(m.get("provinces")))
    collect("culture", living(m.get("cultures")))
    collect("religion", living(m.get("religions")))
    for state in living(m.get("states")):
        if state.get("note"):
            result.append({"kind": "state", "id": state["i"], "name": state.get("name"), "note": state["note"]})
        for regiment in state.get("military") or []:
            if regiment.get("note"):
                result.append({"kind": "regiment", "id": f"{state['i']}-{regiment.get('i')}",
                               "name": regiment.get("name"), "note": regiment["note"]})
    collect("marker", m.get("markers"))
    collect("zone", m.get("zones"))
    collect("journey", m.get("journeys"))
    collect("market", m.get("markets"), lambda e: e.get("name") or f"marché {e.get('i')}")
    collect("label", m.get("added_labels"), lambda e: (e.get("label") or {}).get("text"))
    if m.block_count > 56:  # FMG 1.159 : les événements de l'histoire ont aussi une note
        collect("event", m.get("events"))
    return result


# =============================================================================================
# Édition (E12). Chaque fonction cite la fonction FMG qu'elle porte (D20).
# =============================================================================================

# markers-generator.ts, getDefaultConfig : types dont FMG génère lui-même nom et légende, au
# hasard et parfois d'après la géométrie. Un marqueur posé par la lib prend un autre type.
CONFIGURED_MARKER_TYPES = (
    "volcanoes", "hot-springs", "water-sources", "guild-halls", "mines", "bridges", "merchant-houses", "inns",
    "lighthouses", "waterfalls", "battlefields", "dungeons", "lake-monsters", "sea-monsters", "hill-monsters",
    "sacred-mountains", "sacred-forests", "sacred-pineries", "sacred-palm-groves", "brigands", "pirates", "statues",
    "ruins", "libraries", "circuses", "jousts", "fairs", "customs-houses", "canoes", "migration", "dances", "mirage",
    "caves", "portals", "rifts", "disturbed-burials", "necropolises", "encounters", "party",
)
MARKER_PINS = ("bubble", "pin", "square", "squarish", "diamond", "hex", "hexy", "shieldy", "shield", "pentagon",
               "heptagon", "circle", "no")  # data/markers.ts:3
# markers-generator.ts:140 : réglages d'apparence et leurs bornes
_APPEARANCE = {"size": (1, 500), "px": (1, 50), "dx": (0, 100), "dy": (0, 100), "pin": MARKER_PINS,
               "fill": "color", "stroke": "color", "iconFill": "color", "iconStroke": "color"}
# renderers/layers.ts : calques permanents, jamais enregistrés comme actifs
PERMANENT_LAYERS = ("ocean", "landmass", "coastline", "fogging", "debug", "legend")
MEASURER_TYPES = ("Ruler", "Opisometer", "RouteOpisometer", "Planimeter")  # measurers-generator.ts:3


def icon_glyph(text: str) -> str:
    """`Icons.glyph` (`icons.ts:144`) : `XIV` → `glyph-58-49-56`."""
    return "glyph-" + "-".join(f"{ord(char):x}" for char in text) if text else ""


def icon_reference(icon) -> str:
    """`Icons.reference` (`icons.ts:150`) : un identifiant d'icône est gardé, un texte (émoji…)
    devient une référence de glyphe."""
    value = icon.strip() if isinstance(icon, str) else ""
    if not value:
        raise EditError("L'icône ne doit pas être vide.")
    return value if icon_kind(value) else icon_glyph(value)


def _marker(m, marker_id: int) -> dict:
    marker = by_id(m.get("markers"), marker_id)
    if marker is None:
        raise EditError(f"Le marqueur n°{marker_id} n'existe pas.")
    return marker


def _flag(entity: dict, key: str, on: bool) -> None:
    if on:
        entity[key] = True
    else:
        entity.pop(key, None)


def _borrowed(m, position) -> positions.Position:
    """Destination d'un placement (D16) : une position du catalogue, par cellule ou par point."""
    if isinstance(position, positions.Position):
        return positions.resolve(m, cell=position.cell, x=position.x, y=position.y)
    if isinstance(position, int) and not isinstance(position, bool):
        return positions.resolve(m, cell=position)
    if isinstance(position, (tuple, list)) and len(position) == 2:
        return positions.resolve(m, x=position[0], y=position[1])
    raise EditError("La destination est une cellule, un point (x, y) ou une position du catalogue.")


def add_marker(m, position, marker_type: str, note: str, name: str | None = None, icon: str | None = None) -> int:
    """`Markers.place` (`markers-generator.ts:287`) pour un type libre, sur une position empruntée.

    FMG exige une note pour un type qu'il ne configure pas ; sans icône donnée, il met « ❓ ».
    Rend l'identifiant du marqueur.
    """
    kind = require_name(marker_type)
    if kind in CONFIGURED_MARKER_TYPES:
        raise NotSupported(f"Le type « {kind} » est un type de FMG, qui génère lui-même le nom et la légende du "
                           "marqueur. Choisis un autre type (libre), ou pose ce marqueur dans FMG.")
    if not isinstance(note, str) or not note:
        raise EditError("Un marqueur d'un type libre doit avoir une note : c'est sa légende.")
    if not is_safe_html(note):
        raise EditError("La note doit rester dans le HTML des notes de FMG.")
    where = _borrowed(m, position)
    marker = {"x": rn(where.x, 2), "y": rn(where.y, 2), "cell": where.cell, "type": kind}
    if name is not None:
        marker["name"] = require_name(name)
    marker["icon"] = icon_reference(icon) if icon is not None else icon_glyph("❓")
    m.mark_dirty("markers")
    items = m.get("markers")
    marker["i"] = (items[-1]["i"] + 1) if items else 0
    marker["name"] = marker.get("name") or (kind.replace("-", " ")[:1].upper() + kind.replace("-", " ")[1:])
    marker["tags"] = []
    marker["note"] = note
    items.append(marker)
    return marker["i"]


def rename_marker(m, marker_id: int, name: str) -> None:
    """`Markers.rename` (`:220`)."""
    value = require_name(name)
    m.mark_dirty("markers")
    _marker(m, marker_id)["name"] = value


def set_marker_type(m, marker_id: int, marker_type: str) -> None:
    """`Markers.setType` (`:232`) : libellé libre."""
    value = require_name(marker_type)
    m.mark_dirty("markers")
    _marker(m, marker_id)["type"] = value


def set_marker_icon(m, marker_id: int, icon: str) -> None:
    """`Markers.setIcon` (`:227`)."""
    value = icon_reference(icon)
    m.mark_dirty("markers")
    _marker(m, marker_id)["icon"] = value


def set_marker_flags(m, marker_id: int, hidden: bool | None = None, pinned: bool | None = None,
                     locked: bool | None = None) -> None:
    """`Markers.setHidden`, `setPinned`, `setLocked` (`:237-264`)."""
    m.mark_dirty("markers")
    marker = _marker(m, marker_id)
    for key, value in (("hidden", hidden), ("pinned", pinned), ("lock", locked)):
        if value is not None:
            _flag(marker, key, value)


def set_marker_appearance(m, marker_id: int, **appearance) -> None:
    """`Markers.setAppearance` (`:265`) : size, px, dx, dy, pin, fill, stroke, iconFill, iconStroke ;
    `None` rend la valeur par défaut."""
    checked = {}
    for key, value in appearance.items():
        if key not in _APPEARANCE:
            raise EditError(f"Réglage d'apparence inconnu : {key} ; connus : {', '.join(_APPEARANCE)}.")
        rule = _APPEARANCE[key]
        if value is None:
            checked[key] = None
        elif rule == "color":
            checked[key] = require_color(value)
        elif rule is MARKER_PINS:
            checked[key] = require_one_of(value, MARKER_PINS, "La forme d'épingle")
        else:
            checked[key] = require_number_range(value, rule[0], rule[1], key)
    m.mark_dirty("markers")
    marker = _marker(m, marker_id)
    for key, value in checked.items():
        if value is None:
            marker.pop(key, None)
        else:
            marker[key] = value


def move_marker(m, marker_id: int, position) -> None:
    """`Markers.move` (`:244`) sur une position empruntée (D16) ; FMG arrondit x et y au dixième."""
    where = _borrowed(m, position)
    m.mark_dirty("markers")
    _marker(m, marker_id).update(x=rn(where.x, 1), y=rn(where.y, 1), cell=where.cell)


def remove_marker(m, marker_id: int) -> None:
    """`Markers.remove` (`:307`)."""
    m.mark_dirty("markers")
    _marker(m, marker_id)
    items = m.get("markers")
    items[:] = [marker for marker in items if marker.get("i") != marker_id]


# --- Zones (zones-generator.ts) et voyages (journeys-generator.ts) : métadonnées seulement -------

_COLLECTIONS = {"marker": "markers", "zone": "zones", "journey": "journeys", "label": "added_labels"}
_NAMES = {"marker": "Le marqueur", "zone": "La zone", "journey": "Le voyage", "label": "L'étiquette"}


def _item(m, kind: str, identifier: int) -> dict:
    found = by_id(m.get(_COLLECTIONS[kind]), identifier)
    if found is None:
        raise EditError(f"{_NAMES[kind]} n°{identifier} n'existe pas.")
    return found


def rename_item(m, kind: str, identifier: int, name: str) -> None:
    """`Zones.rename` (`:68`), `Journeys.rename` (`:114`), `Markers.rename`, `AddedLabels.rename`."""
    value = require_name(name)
    m.mark_dirty(_COLLECTIONS[kind])
    item = _item(m, kind, identifier)
    if kind == "label":
        item["label"]["text"] = value
    else:
        item["name"] = value


def set_item_type(m, kind: str, identifier: int, item_type: str) -> None:
    """`Zones.setType` (`:78`), `Journeys.setType` (`:119`) : libellé libre."""
    if kind not in ("zone", "journey", "marker"):
        raise EditError("Seuls les zones, voyages et marqueurs ont un type.")
    value = require_name(item_type)
    m.mark_dirty(_COLLECTIONS[kind])
    _item(m, kind, identifier)["type"] = value


def recolor_item(m, kind: str, identifier: int, color: str) -> None:
    """`Zones.recolor` (`:73`), `Journeys.recolor` (`:124`)."""
    if kind not in ("zone", "journey"):
        raise EditError("Seuls les zones et les voyages ont une couleur propre.")
    value = require_color(color)
    m.mark_dirty(_COLLECTIONS[kind])
    _item(m, kind, identifier)["color"] = value


def set_item_hidden(m, kind: str, identifier: int, hidden: bool) -> None:
    """`Zones.setHidden` (`:83`, champ `hidden`), `Journeys.setHidden` (`:129`, champ `visible`)."""
    m.mark_dirty(_COLLECTIONS[kind])
    item = _item(m, kind, identifier)
    if kind == "journey":
        if hidden:
            item["visible"] = False
        else:
            item.pop("visible", None)
    elif kind in ("zone", "marker"):
        _flag(item, "hidden", hidden)
    else:
        raise EditError("Une étiquette ne se masque pas.")


def set_journey_locked(m, journey_id: int, locked: bool) -> None:
    """`Journeys.setLocked` (`:136`)."""
    m.mark_dirty("journeys")
    _flag(_item(m, "journey", journey_id), "lock", locked)


def set_item_note(m, kind: str, identifier: int, html: str) -> None:
    """`Notes.write` (`notes.ts:28`) pour un marqueur, une zone, un voyage ou une étiquette ajoutée."""
    if not isinstance(html, str):
        raise EditError("La note doit être un texte HTML.")
    if html and not is_safe_html(html):
        raise EditError("La note doit rester dans le HTML des notes de FMG.")
    m.mark_dirty(_COLLECTIONS[kind])
    item = _item(m, kind, identifier)
    if html:
        item["note"] = html
    else:
        item.pop("note", None)


def set_item_tags(m, kind: str, identifier: int, tags) -> None:
    """`Tags.set` (`tags.ts:64`)."""
    m.mark_dirty(_COLLECTIONS[kind])
    _item(m, kind, identifier)["tags"] = parse_tags(tags)


def remove_item(m, kind: str, identifier: int) -> None:
    """`Zones.remove` (`:129`), `Journeys.remove` (`:108`), `Markers.remove`, `AddedLabels.remove`."""
    m.mark_dirty(_COLLECTIONS[kind])
    _item(m, kind, identifier)
    items = m.get(_COLLECTIONS[kind])
    items[:] = [item for item in items if item.get("i") != identifier]


# --- Étiquettes ajoutées (annotations/added-labels.ts) ----------------------------------------

def add_label(m, position, text: str, group: str | None = None) -> int:
    """`AddedLabels.place` (`added-labels.ts:33`) sur une position empruntée (D16).

    Le groupe est un groupe d'étiquettes de type « added » ; par défaut, celui qui s'appelle
    « added » s'il existe, sinon le groupe de repli de FMG, nommé « added ».
    """
    where = _borrowed(m, position)
    groups = [g.get("name") for g in (m.get("settings").get("labels") or {}).get("groups") or []
              if g.get("type") == "added"]
    name = "added" if group is None else require_one_of(group, groups, "Le groupe")
    label = {"text": require_name(text), "group": name}
    m.mark_dirty("added_labels")
    items = m.get("added_labels")
    identifier = max((item.get("i", 0) for item in items), default=0) + 1
    items.append({"x": where.x, "y": where.y, "label": label, "i": identifier})
    return identifier


# --- Règles de mesure (annotations/measurers-generator.ts) -------------------------------------

def add_measurer(m, points, measurer_type: str = "Ruler") -> int:
    """`Measurers.create` : une règle passant par des points de la carte ; rend sa position."""
    require_one_of(measurer_type, MEASURER_TYPES, "Le type de règle")
    width, height = (m.get("settings").get("graph") or {}).get("width"), (m.get("settings").get("graph") or {}).get("height")
    if not isinstance(points, list) or len(points) < 2:
        raise EditError("Une règle passe par au moins deux points (x, y).")
    cleaned = []
    for point in points:
        if (not isinstance(point, (list, tuple)) or len(point) != 2
                or any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in point)):
            raise EditError("Chaque point d'une règle est un couple (x, y) de nombres.")
        if not (0 <= point[0] <= width and 0 <= point[1] <= height):
            raise EditError(f"Le point {tuple(point)} est hors de la carte ({width} × {height}).")
        cleaned.append([point[0], point[1]])
    m.mark_dirty("measurers")
    items = m.get("measurers")
    items.append({"type": measurer_type, "points": cleaned})
    return len(items) - 1


def remove_measurer(m, index: int) -> None:
    """`Measurers.remove` : retire la règle à cette position (comptée à partir de 0)."""
    items = m.get("measurers")
    if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(items):
        raise EditError(f"La règle n°{index} n'existe pas : il y en a {len(items)}, comptées à partir de 0.")
    m.mark_dirty("measurers")
    del items[index]


# --- Légendes (annotations/legends.ts) ----------------------------------------------------------

def set_legend(m, name: str, items) -> None:
    """`Legends.set` : crée la boîte de ce titre, ou remplace ses lignes `[id, couleur, libellé]`."""
    title = require_name(name)
    if not isinstance(items, list) or not items:
        raise EditError("Une légende a au moins une ligne [identifiant, couleur, libellé].")
    rows = []
    for row in items:
        if not isinstance(row, (list, tuple)) or len(row) != 3:
            raise EditError("Chaque ligne de légende est [identifiant, couleur, libellé].")
        key, color, label = row
        if isinstance(key, bool) or not isinstance(key, (int, str)):
            raise EditError("L'identifiant d'une ligne de légende est un nombre ou un texte.")
        rows.append([key, require_color(color), require_name(label)])
    m.mark_dirty("legends")
    legends_ = m.get("legends")
    existing = next((legend for legend in legends_ if legend.get("name") == title), None)
    if existing is not None:
        existing["items"] = rows
    else:
        legends_.append({"name": title, "items": rows})


def remove_legend(m, name: str) -> None:
    """`Legends.remove`."""
    legends_ = m.get("legends")
    if not any(legend.get("name") == name for legend in legends_):
        raise EditError(f"Aucune légende ne s'appelle « {name} ».")
    m.mark_dirty("legends")
    legends_[:] = [legend for legend in legends_ if legend.get("name") != name]


# --- Calques (renderers/layers.ts) ---------------------------------------------------------------

def set_active_layers(m, names) -> None:
    """Calques affichés, comme `Layers.state` les enregistre (`layers.ts:222`) : dans l'ordre des
    calques, sans les calques permanents (toujours affichés)."""
    state = m.get("layers")
    order = state.get("order") or []
    wanted = list(names) if isinstance(names, (list, tuple, set)) else None
    if wanted is None:
        raise EditError("Les calques sont une liste de noms.")
    unknown = [name for name in wanted if name not in order]
    if unknown:
        raise EditError(f"Calque(s) inconnu(s) : {', '.join(map(str, unknown))}. Connus : {', '.join(order)}.")
    m.mark_dirty("layers")
    state["active"] = [layer for layer in order if layer in wanted and layer not in PERMANENT_LAYERS]


def show_layers(m, names, visible: bool = True) -> None:
    """Affiche (ou masque) des calques sans toucher aux autres."""
    current = set(active_layers(m))
    current = current | set(names) if visible else current - set(names)
    set_active_layers(m, sorted(current))
