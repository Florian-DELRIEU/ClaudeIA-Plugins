"""Entités politiques : états, provinces, villes, cultures, religions.

Lecture : toutes les fonctions de lecture prennent une carte `FmgMap` et ne modifient rien. Les
dictionnaires rendus sont ceux de la carte : ne pas les modifier directement.

Édition (section « Édition », étape E11) : chaque fonction porte les validations et les effets
de la fonction FMG citée dans sa documentation (D20, table de `docs/format-1.163.md`). Elles
marquent elles-mêmes les blocs modifiés ; il reste à appeler `m.save(nouveau_chemin)`.
"""
from __future__ import annotations

import bisect
import copy
import math
import re

from . import climate_data, heraldry_data, layout
from .fmg_rules import (ADJECTIVE_FORMS, BUILDINGS, CULTURE_TYPES, RELIGION_EXPANSIONS, RELIGION_TYPES, STATE_FORMS,
                        EditError, abbreviate, escape_html, get_adjective, is_safe_html, js_truthy, parse_tags,
                        icon_kind, replace_whole_word, require_adjustments, require_color, require_name, require_plain_text,
                        require_number_range, require_one_of, rn, state_form_of)

__all__ = [
    "living", "states", "burgs", "provinces", "cultures", "religions", "get", "find",
    "population_scale", "urbanization_rate", "burg_inhabitants", "state_inhabitants",
    "map_name", "calendar", "biomes", "water_biomes", "name_bases", "burgs_by_state", "capital_of", "relation",
    "NotFound",
    # édition (E11)
    "EditError", "NotSupported", "rename", "recolor", "set_tags", "set_note", "set_locked", "set_emblem", "set_type",
    "set_expansionism", "set_burg_population", "set_burg_building", "set_burg_culture", "set_burg_group",
    "set_burg_port", "set_burg_link", "set_adjustments", "set_capital", "move_burg", "add_burg", "define_group",
    "state_full_name", "set_full_name", "set_form", "set_state_culture", "set_relation", "inverse_relation",
    "set_chronicle_entry", "remove_state", "add_state", "set_province_capital", "set_culture_ancestry",
    "set_culture_base", "set_culture_development", "set_religion_deity", "set_religion_form",
    "set_religion_expansion", "remove", "RELATIONS",
]

_KINDS = {"state": "states", "burg": "burgs", "province": "provinces", "culture": "cultures", "religion": "religions"}
_LABELS = {"state": "état", "burg": "ville", "province": "province", "culture": "culture", "religion": "religion"}


class NotFound(LookupError):
    """Aucune entité, ou plusieurs, pour ce nom ou cet identifiant."""


def living(items) -> list[dict]:
    """Entités vivantes d'un tableau indexé. L'élément 0 est réservé (sa forme varie d'une carte
    à l'autre) et une entité supprimée reste dans le tableau avec `removed`."""
    return [e for e in items if isinstance(e, dict) and e.get("i") and not e.get("removed")]


def states(m) -> list[dict]:
    """États vivants, sans les terres neutres (état 0)."""
    return living(m.get("states"))


def burgs(m) -> list[dict]:
    return living(m.get("burgs"))


def provinces(m) -> list[dict]:
    return living(m.get("provinces"))


def cultures(m) -> list[dict]:
    return living(m.get("cultures"))


def religions(m) -> list[dict]:
    return living(m.get("religions"))


def get(m, kind: str, identifier: int) -> dict:
    """Entité vivante par identifiant. `kind` : state, burg, province, culture ou religion."""
    items = m.get(_KINDS[kind])
    if isinstance(identifier, int) and 0 < identifier < len(items):
        entity = items[identifier]
        if isinstance(entity, dict) and entity.get("i") == identifier and not entity.get("removed"):
            return entity
    raise NotFound(f"Aucune {_LABELS[kind]} vivante numéro {identifier}.")


def find(m, kind: str, name: str) -> dict:
    """Entité vivante par nom : égalité sans tenir compte de la casse, sinon nom contenant le texte.
    Lève `NotFound` s'il n'y en a aucune ou s'il y en a plusieurs (le message les liste)."""
    wanted = name.strip().casefold()
    candidates = living(m.get(_KINDS[kind]))

    def names(entity) -> list[str]:
        return [str(entity.get(key, "")).casefold() for key in ("name", "fullName") if entity.get(key)]

    exact = [e for e in candidates if wanted in names(e)]
    matches = exact or [e for e in candidates if any(wanted in n for n in names(e))]
    if len(matches) == 1:
        return matches[0]
    label = _LABELS[kind]
    if not matches:
        raise NotFound(f"Aucune {label} nommée « {name} ».")
    listing = ", ".join(f"{e.get('name')} (n°{e['i']})" for e in matches[:8])
    raise NotFound(f"Plusieurs {label}s correspondent à « {name} » : {listing}. Précise le numéro.")


# --- Unités -----------------------------------------------------------------------------------

def population_scale(m) -> float:
    """Habitants par point de population (`settings.units.population.scale`). Varie selon la carte."""
    return m.get("settings")["units"]["population"]["scale"]


def urbanization_rate(m) -> float:
    return m.get("settings")["units"]["population"]["urbanization"]["rate"]


def burg_inhabitants(m, burg: dict) -> int:
    """Habitants d'une ville : points × échelle × taux d'urbanisation."""
    return round((burg.get("population") or 0) * population_scale(m) * urbanization_rate(m))


def state_inhabitants(m, state: dict) -> int:
    """Habitants d'un état : ruraux (points × échelle) et urbains (points × échelle × taux).
    S'appuie sur les statistiques `rural` et `urban` enregistrées par FMG."""
    scale = population_scale(m)
    return round((state.get("rural") or 0) * scale + (state.get("urban") or 0) * scale * urbanization_rate(m))


def map_name(m) -> str:
    return m.get("settings").get("lore", {}).get("name") or ""


def biomes(m) -> list[dict]:
    """Biomes de la carte (`settings.biomes` depuis FMG 1.163.0, le bloc 3 avant)."""
    value = m.get("settings").get("biomes")
    return [b for b in value if isinstance(b, dict)] if isinstance(value, list) else []


def water_biomes(m) -> set[int]:
    """Numéros des biomes d'eau (`types` contient « water ») ; le 0 (« Marine ») à défaut."""
    return {b["i"] for b in biomes(m) if "water" in (b.get("types") or []) and "i" in b} or {0}


def name_bases(m) -> list[dict]:
    """Bases de noms utilisables, `[{"id", "name", "custom"}]` : celles fournies avec FMG, puis
    celles de la carte (`settings.nameBases`, ajoutées ou modifiées par l'utilisateur)."""
    own = {b["id"]: b for b in m.get("settings").get("nameBases") or [] if isinstance(b, dict) and b.get("id")}
    shipped = [{"id": i, "name": own.get(i, {}).get("name", i), "custom": i in own} for i in climate_data.NAME_BASE_IDS]
    return shipped + [{"id": i, "name": b.get("name"), "custom": True} for i, b in own.items()
                      if i not in climate_data.NAME_BASE_IDS]


def calendar(m) -> dict:
    """`{"year", "month", "day", "era", "eraShort"}` de la carte (mois et jour : FMG 1.163.0)."""
    return dict(m.get("settings").get("lore", {}).get("calendar") or {})


# --- Relations entre entités -------------------------------------------------------------------

def burgs_by_state(m) -> dict[int, list[dict]]:
    """`{état: [villes vivantes, les plus peuplées d'abord]}` ; la clé 0 regroupe les terres neutres."""
    result: dict[int, list[dict]] = {}
    for burg in burgs(m):
        result.setdefault(burg.get("state") or 0, []).append(burg)
    for items in result.values():
        items.sort(key=lambda burg: -(burg.get("population") or 0))
    return result


def capital_of(m, state: dict) -> dict | None:
    items = m.get("burgs")
    capital = state.get("capital")
    if isinstance(capital, int) and 0 < capital < len(items) and isinstance(items[capital], dict):
        return items[capital]
    return None


def relation(m, a: int, b: int) -> str:
    """Relation de l'état `a` envers l'état `b`, telle que réglée dans FMG."""
    diplomacy = get(m, "state", a).get("diplomacy") or []
    get(m, "state", b)
    return diplomacy[b] if b < len(diplomacy) else "Unknown"


def cell_owner_counts(m, owner_block: str, within_state: int | None = None) -> dict[int, int]:
    """Nombre de cellules par propriétaire dans un bloc d'appartenance (`cell_culture`…),
    sur toute la carte ou sur le territoire d'un état."""
    values = m.get(owner_block)
    if layout.block(owner_block).kind != layout.CSV:
        raise ValueError(f"{owner_block} n'est pas un bloc par cellule")
    counts: dict[int, int] = {}
    if within_state is None:
        for value in values:
            counts[value] = counts.get(value, 0) + 1
    else:
        for owner, value in zip(m.get("cell_state"), values):
            if owner == within_state:
                counts[value] = counts.get(value, 0) + 1
    return counts


# =============================================================================================
# Édition (E11). Chaque fonction cite la fonction FMG qu'elle porte (D20).
# =============================================================================================

class NotSupported(EditError):
    """Opération que le fichier .map ne permet pas de faire sans FMG (géométrie, statistiques)."""


_FMG_HINT = " Fais-le dans FMG, enregistre la carte, puis renvoie-la-moi."
_LABEL_THE = {"state": "l'état", "burg": "la ville", "province": "la province", "culture": "la culture",
              "religion": "la religion"}


def _collection(kind: str) -> str:
    """Nom du bloc d'un genre d'entité, ou un refus lisible."""
    if kind not in _KINDS:
        raise EditError(f"Genre d'entité inconnu : {kind!r}. Attendu : {', '.join(_KINDS)} (au singulier).")
    return _KINDS[kind]


def _entity(m, kind: str, identifier, allow_zero: bool = False) -> dict:
    """Entité vivante, comme `living()` dans FMG. L'élément 0 (terres neutres, « Wildlands »,
    « No religion ») n'est accepté que si FMG l'accepte pour l'opération."""
    items = m.get(_collection(kind))
    if allow_zero and identifier == 0 and items and isinstance(items[0], dict) and not items[0].get("removed"):
        return items[0]
    try:
        return get(m, kind, identifier)
    except NotFound:
        raise EditError(f"{_LABEL_THE[kind].capitalize()} n°{identifier} n'existe pas (ou a été supprimée).") from None


def _touch(m, *blocks: str) -> None:
    """Déclare les blocs modifiés avant d'y toucher (refuse une carte en lecture seule)."""
    for block in blocks:
        m.mark_dirty(block)


def _groups(m) -> list[dict]:
    return (m.get("settings").get("burgs") or {}).get("groups") or []


def _living_populations(m) -> list:
    return sorted(b.get("population") for b in m.get("burgs")
                  if isinstance(b, dict) and b.get("i") and not b.get("removed") and b.get("population") is not None)


def define_group(m, burg: dict, populations: list) -> None:
    """`Burgs.defineGroup` (`burgs-generator.ts:548`) : premier groupe actif qui convient, dans
    l'ordre des réglages ; sinon le groupe par défaut. Une ville verrouillée garde son groupe.

    Depuis FMG 1.163.0, un groupe peut être réservé à des climats de Köppen. FMG calcule la classe
    d'une cellule à partir du climat de chaque mois, absent du fichier : si le groupe d'une ville
    en dépend, l'édition est refusée plutôt que devinée."""
    groups = _groups(m)
    if burg.get("lock") and burg.get("group") and any(g.get("name") == burg["group"] for g in groups):
        return
    default = next((g for g in groups if g.get("isDefault")), None)
    if default is None:
        return  # FMG : « No default group defined », rien n'est changé
    burg["group"] = default["name"]
    label = burg.get("label")
    if isinstance(label, dict) and label.get("group"):
        del label["group"]
    population = burg.get("population")
    cell = burg.get("cell")
    for group in groups:
        if not group.get("active"):
            continue
        if js_truthy(group.get("min")) and not (population is not None and population >= group["min"]):
            continue
        if js_truthy(group.get("max")) and not (population is not None and population <= group["max"]):
            continue
        features = group.get("features")
        if js_truthy(features) and not all(js_truthy(burg.get(name)) == bool(value) for name, value in features.items()):
            continue
        koppen = group.get("koppen")
        if koppen is not None and not koppen:
            continue  # une liste vide n'accepte aucun climat
        if js_truthy(group.get("states")) and (burg.get("state") or 0) not in group["states"]:
            continue
        if js_truthy(group.get("cultures")) and (burg.get("culture") or 0) not in group["cultures"]:
            continue
        if js_truthy(group.get("religions")) and m.get("cell_religion")[cell] not in group["religions"]:
            continue
        if js_truthy(group.get("percentile")):
            index = bisect.bisect_left(populations, population) if population is not None else 0
            if not index >= math.floor(len(populations) * group["percentile"] / 100):
                continue
        if koppen and not set(climate_data.KOPPEN_CODES) <= set(koppen):
            raise NotSupported(f"Le groupe de la ville {burg.get('name')} (n°{burg.get('i')}) dépend du climat de sa "
                               f"cellule (groupe « {group.get('name')} », réservé à {', '.join(koppen[:4])}…), que le "
                               "fichier ne contient pas." + _FMG_HINT)
        burg["group"] = group["name"]
        return


def _change_group(m, burg: dict, group: str | None = None) -> None:
    """`Burgs.changeGroup` (`:952`) ; `group` est un sous-champ dérivé que l'opération autorise."""
    m.allow_derived("burgs", burg["i"], "group")
    if group:
        burg["group"] = group
    else:
        define_group(m, burg, _living_populations(m))


# --- Opérations communes à plusieurs entités --------------------------------------------------

def _set_proper_meaning(m, kind: str, entity: dict, name: str) -> None:
    """`Toponyms.properOf` (`toponyms-generator.ts:556`, FMG 1.160.0) : un nom donné à la main est un
    nom propre, dans la base de noms de la culture du lieu ; sans culture, il n'a pas de sens noté."""
    cultures_ = m.get("cultures")
    if kind == "province":
        center, owners = entity.get("center"), m.get("cell_culture")
        culture_id = owners[center] if isinstance(center, int) and 0 <= center < len(owners) else None
    else:
        culture_id = entity.get("culture") if kind == "burg" or entity.get("i") else None  # l'état 0 n'est pas un lieu
    culture = cultures_[culture_id] if isinstance(culture_id, int) and 0 <= culture_id < len(cultures_) else None
    base = culture.get("base") if isinstance(culture, dict) else None
    if base is None:
        entity.pop("meaning", None)
    else:
        entity["meaning"] = {"pattern": "proper", "tokens": [f"~{name}"], "origin": base}


def rename(m, kind: str, identifier: int, name: str) -> None:
    """Renomme une entité, comme `Burgs.rename`, `States.rename`, `Provinces.rename`,
    `Cultures.rename` ou `Religions.rename`.

    Ville : l'étiquette suit. État et province : l'ancien nom est remplacé comme mot entier dans
    le nom complet et l'étiquette ; s'il n'y figure pas, le nom complet est reconstruit. Culture et
    religion : le code abrégé est recalculé. Depuis FMG 1.160.0, une ville, un état ou une province
    renommé devient un nom propre (`meaning`), quel que soit le sens de l'ancien nom.
    """
    _touch(m, _collection(kind))
    entity = _entity(m, kind, identifier, allow_zero=kind in ("state", "culture", "religion"))
    new = require_name(name)
    old = entity.get("name")
    entity["name"] = new
    if kind in ("burg", "state", "province"):
        _set_proper_meaning(m, kind, entity, new)
    label = entity.get("label") if isinstance(entity.get("label"), dict) else None
    if kind == "burg":
        if label is not None and "text" in label:
            label["text"] = new
    elif kind == "state":
        entity["fullName"] = replace_whole_word(entity.get("fullName"), old, new) or state_full_name(entity)
        if label is not None and label.get("text"):
            label["text"] = replace_whole_word(label["text"], old, new) or label["text"]
    elif kind == "province":
        form = entity.get("formName")
        entity["fullName"] = replace_whole_word(entity.get("fullName"), old, new) or (f"{new} {form}" if form else new)
        if label is not None and label.get("text"):
            label["text"] = replace_whole_word(label["text"], old, new) or label["text"]
    else:
        others = [o.get("code") for o in m.get(_collection(kind)) if isinstance(o, dict) and o is not entity and o.get("code")]
        entity["code"] = abbreviate(new, others)


def recolor(m, kind: str, identifier: int, color: str) -> None:
    """Couleur d'un état, d'une province, d'une culture ou d'une religion (`recolor`)."""
    if kind == "burg":
        raise EditError("Une ville n'a pas de couleur propre : elle prend celle de son groupe dans le style.")
    _touch(m, _collection(kind))
    entity = _entity(m, kind, identifier, allow_zero=kind in ("state", "culture", "religion"))
    entity["color"] = require_color(color)


def set_tags(m, kind: str, identifier: int, tags) -> None:
    """Étiquettes (tags), normalisées comme `Tags.set` ; l'état 0 n'en a pas (`States.setTags`)."""
    _touch(m, _collection(kind))
    entity = _entity(m, kind, identifier, allow_zero=kind in ("culture", "religion"))
    entity["tags"] = parse_tags(tags)


def set_note(m, kind: str, identifier: int, html: str) -> None:
    """Note HTML (`Notes.write`, `notes.ts:28`) : sous-ensemble de l'éditeur de notes ; vide → retirée."""
    if not isinstance(html, str):
        raise EditError("La note doit être un texte HTML.")
    if html and not is_safe_html(html):
        raise EditError("La note doit rester dans le HTML des notes de FMG : pas de script, d'iframe, "
                        "d'attribut d'événement ni de lien javascript.")
    _touch(m, _collection(kind))
    entity = _entity(m, kind, identifier, allow_zero=kind in ("state", "culture", "religion"))
    if html:
        entity["note"] = html
    else:
        entity.pop("note", None)


def set_locked(m, kind: str, identifier: int, locked: bool) -> None:
    """Verrou contre la régénération (`setLocked`) ; l'état 0 n'en a pas."""
    _touch(m, _collection(kind))
    entity = _entity(m, kind, identifier)
    if locked:
        entity["lock"] = True
    else:
        entity.pop("lock", None)


def set_emblem(m, kind: str, identifier: int, coa: dict) -> None:
    """`Emblems.set` (`emblems-generator.ts:518`) : blason d'une ville, d'un état ou d'une province.

    Un blason héraldique doit employer le vocabulaire du générateur (teintures, écu, partition,
    lignes, pièces, meubles : `requireHeraldic`, `:591`) ; `{"icon": …}` doit désigner une icône
    connue. La place de l'emblème sur la carte (`size`, `x`, `y`) est conservée.
    """
    if kind not in ("burg", "state", "province"):
        raise EditError("Seuls les villes, les états et les provinces ont un blason.")
    if not isinstance(coa, dict):
        raise EditError("Un blason est un objet, comme ceux du champ coa de la carte.")
    if "icon" in coa:
        if not icon_kind(coa["icon"]) if isinstance(coa["icon"], str) else True:
            raise EditError(f"L'icône {coa['icon']!r} n'existe pas.")
    else:
        _require_heraldic(coa)
    _touch(m, _collection(kind))
    entity = _entity(m, kind, identifier)
    old = entity.get("coa") if isinstance(entity.get("coa"), dict) else {}
    new = copy.deepcopy(coa)
    for key in ("size", "x", "y"):  # Emblems.placement : la place de l'emblème reste
        if key in old:
            new[key] = old[key]
    entity["coa"] = new


def _charge_art(charge) -> bool:
    """`Emblems.chargeArt` : un meuble des jeux d'icônes héraldiques, ou une icône connue."""
    return isinstance(charge, str) and (charge.replace("/", "-") in heraldry_data.CHARGES or bool(icon_kind(charge)))


def _is_tincture(value) -> bool:
    """`Emblems.isTincture` (`:582`)."""
    if not isinstance(value, str):
        return False
    if value in heraldry_data.PLAIN:
        return True
    parts = value.split("-")
    pattern, first, second = (parts + ["", "", ""])[:3]
    if not first or not second or first not in heraldry_data.PLAIN or second not in heraldry_data.PLAIN:
        return False
    return pattern in heraldry_data.PATTERNS or (pattern.startswith("semy_of_") and _charge_art(pattern[8:]))


def _require_heraldic(coa: dict) -> None:
    """`Emblems.requireHeraldic` (`:591`)."""
    def fail(what: str):
        raise EditError(f"Le blason emploie {what} que le générateur de FMG ne connaît pas.")

    def line_ok(name) -> bool:
        return name is None or (isinstance(name, str) and name in heraldry_data.LINES)

    if not _is_tincture(coa.get("t1")):
        fail("une teinture de champ (t1)")
    if "shield" in coa and coa["shield"] not in heraldry_data.SHIELDS:
        fail("une forme d'écu (shield)")
    division = coa.get("division")
    if js_truthy(division):
        if (not isinstance(division, dict) or division.get("division") not in heraldry_data.DIVISIONS
                or not _is_tincture(division.get("t")) or not line_ok(division.get("line"))):
            fail("une partition (division)")
    for key, label in (("ordinaries", "une pièce (ordinaries)"), ("charges", "un meuble (charges)")):
        items = coa.get(key)
        if items is None:
            continue
        if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
            fail(label)
        for item in items:
            if key == "ordinaries":
                if (item.get("ordinary") not in heraldry_data.ORDINARIES or not _is_tincture(item.get("t"))
                        or not line_ok(item.get("line"))):
                    fail(f"la pièce {item.get('ordinary')!r}")
            elif not _charge_art(item.get("charge")) or not _is_tincture(item.get("t")) or not isinstance(item.get("p"), str):
                fail(f"le meuble {item.get('charge')!r}")


def set_type(m, kind: str, identifier: int, value: str) -> None:
    """Type d'une ville, d'un état ou d'une culture (7 types) ou d'une religion (4 types)."""
    allowed = RELIGION_TYPES if kind == "religion" else CULTURE_TYPES
    require_one_of(value, allowed, "Le type")
    if kind == "province":
        raise EditError("Une province n'a pas de type.")
    _touch(m, _collection(kind))
    _entity(m, kind, identifier, allow_zero=kind in ("state", "culture", "religion"))["type"] = value


def set_expansionism(m, kind: str, identifier: int, value: float) -> None:
    """Expansionnisme d'un état, d'une culture ou d'une religion : de 0 à 99."""
    if kind not in ("state", "culture", "religion"):
        raise EditError("Seuls les états, les cultures et les religions ont un expansionnisme.")
    require_number_range(value, 0, 99, "L'expansionnisme")
    _touch(m, _collection(kind))
    _entity(m, kind, identifier, allow_zero=True)["expansionism"] = value


# --- Villes (burgs-generator.ts) --------------------------------------------------------------

def set_burg_population(m, burg_id: int, people: float) -> None:
    """`Burgs.setPopulation` (`:971`) : habitants → points arrondis à 4 décimales."""
    if isinstance(people, bool) or not isinstance(people, (int, float)) or not math.isfinite(people) or people < 0:
        raise EditError("La population doit être un nombre d'habitants positif ou nul.")
    _touch(m, "burgs")
    burg = _entity(m, "burg", burg_id)
    burg["population"] = rn(people / population_scale(m) / urbanization_rate(m), 4)


def set_burg_building(m, burg_id: int, building: str, present: bool) -> None:
    """`Burgs.setBuilding` (`:991`) ; la plaza d'un centre de marché ne se retire pas."""
    require_one_of(building, BUILDINGS, "Le bâtiment")
    _touch(m, "burgs")
    burg = _entity(m, "burg", burg_id)
    if building == "plaza" and not present and any(market.get("centerBurgId") == burg_id for market in m.get("markets")):
        raise EditError(f"La ville n°{burg_id} est le centre d'un marché et garde sa plaza ; retire d'abord le marché.")
    if building == "plaza" and js_truthy(burg.get("plaza")) != bool(present):
        m.allow_derived("burgs", burg_id, "plaza")
    burg[building] = 1 if present else 0


def set_burg_culture(m, burg_id: int, culture_id: int) -> None:
    """`Burgs.setCulture` (`:1000`) : culture existante et non supprimée."""
    cultures_ = m.get("cultures")
    culture = cultures_[culture_id] if isinstance(culture_id, int) and 0 <= culture_id < len(cultures_) else None
    if not isinstance(culture, dict) or culture.get("removed"):
        raise EditError(f"La culture n°{culture_id} n'existe pas.")
    _touch(m, "burgs")
    _entity(m, "burg", burg_id)["culture"] = culture_id


def set_burg_group(m, burg_id: int, group: str) -> None:
    """`Burgs.setGroup` (`:980`) : un groupe existant et non supprimé des réglages."""
    names = [g.get("name") for g in _groups(m) if not g.get("removed")]
    require_one_of(group, names, "Le groupe")
    _touch(m, "burgs")
    _change_group(m, _entity(m, "burg", burg_id), group)


def set_burg_port(m, burg_id: int, port: bool) -> None:
    """`Burgs.setPort` (`:1007`) : seul le retrait est possible hors de FMG."""
    if port:
        raise NotSupported("Je ne peux pas faire de cette ville un port : le plan d'eau se déduit de la géométrie "
                           "des cellules, absente du fichier." + _FMG_HINT)
    _touch(m, "burgs")
    burg = _entity(m, "burg", burg_id)
    if burg.get("port"):
        m.allow_derived("burgs", burg_id, "port")
    burg["port"] = 0


def set_burg_link(m, burg_id: int, url: str) -> None:
    """`Burgs.setLink` (`:1092`) : lien http(s) vers un plan de ville ; vide → retiré."""
    _touch(m, "burgs")
    burg = _entity(m, "burg", burg_id)
    if not url:
        burg.pop("link", None)
        return
    if not isinstance(url, str) or not re.match(r"^https?://", url.strip(), re.IGNORECASE):
        raise EditError("Le lien doit être une adresse http(s).")
    burg["link"] = require_plain_text(url.strip(), "Le lien")


def set_adjustments(m, kind: str, identifier: int, adjustments) -> None:
    """Ajustements d'une ville (`Burgs.setAdjustments`, `:1080`) ou d'un état
    (`States.setAdjustments`) : lignes `{name, value}`. L'économie devient périmée."""
    lines = require_adjustments(adjustments)
    if kind == "burg":
        _touch(m, "burgs")
        _entity(m, "burg", identifier)["adjustments"] = lines
    elif kind == "state":
        _touch(m, "states")
        state = _entity(m, "state", identifier)
        if not identifier:
            raise EditError("Les terres neutres n'ont pas de gouvernement.")
        state.setdefault("economy", {})["adjustments"] = lines
    else:
        raise EditError("Seuls les villes et les états ont des ajustements.")


def set_capital(m, burg_id: int) -> None:
    """`Burgs.setCapital` (`burgs-generator.ts:1034`) : la ville devient la capitale de son état.

    `state.capital`, `state.center` (cellule de la ville), `capital` des deux villes, le groupe
    des deux villes recalculé par `defineGroup`, et, depuis FMG 1.159.0, l'acte inscrit dans
    l'histoire (« X moves its capital to Y », `Events.logAct`).
    """
    _touch(m, "burgs", "states")
    burg = _entity(m, "burg", burg_id)
    states_ = m.get("states")
    state_id = burg.get("state") or 0
    state = states_[state_id] if 0 <= state_id < len(states_) else None
    if not state_id or not isinstance(state, dict) or state.get("removed"):
        raise EditError(f"La ville n°{burg_id} est en terres neutres, qui n'ont pas de capitale.")
    if js_truthy(burg.get("capital")):
        return
    from . import events as _events
    _events.log_act(m, f"capital:{state_id}", f"{state.get('name')} moves its capital to {burg.get('name')}",
                    [state_id], "capital")
    burgs_ = m.get("burgs")
    old_id = state.get("capital")
    old = burgs_[old_id] if isinstance(old_id, int) and 0 <= old_id < len(burgs_) else None
    state["capital"] = burg_id
    state["center"] = burg["cell"]
    burg["capital"] = 1
    _change_group(m, burg)
    if isinstance(old, dict) and old.get("i") and old["i"] != burg_id:
        old["capital"] = 0
        _change_group(m, old)


def move_burg(m, burg_id: int, *args) -> None:
    """`Burgs.move` n'est pas porté (étude de E11, D16)."""
    raise NotSupported("Je ne peux pas déplacer une ville : FMG en déduit la cellule, l'élément géographique, "
                       "le port et la connexion aux routes à partir de la géométrie des cellules, absente du "
                       "fichier." + _FMG_HINT)


def add_burg(m, *args) -> None:
    """`Burgs.add` n'est pas porté (étude de E11, D16)."""
    raise NotSupported("Je ne peux pas créer de ville : FMG la place à partir de la géométrie des cellules "
                       "(cellule, port, routes), absente du fichier." + _FMG_HINT)


# --- États (states-generator.ts) --------------------------------------------------------------

def state_full_name(state: dict) -> str:
    """`States.getFullName` (`:1143`)."""
    name, form = state.get("name") or "", state.get("formName")
    if not form:
        return name
    if form in name.split(" "):
        return name  # FMG 1.160.0 : « Nugas Ulus » garde son nom
    if not name:
        return f"The {form}"
    if form in ADJECTIVE_FORMS and not re.search(r"-| ", name):
        return f"{get_adjective(name)} {form}"
    return f"{form} of {name}"


def set_full_name(m, kind: str, identifier: int, full_name: str) -> None:
    """Nom complet d'un état ou d'une province (`setFullName`)."""
    if kind not in ("state", "province"):
        raise EditError("Seuls les états et les provinces ont un nom complet.")
    value = require_name(full_name)
    _touch(m, _collection(kind))
    _entity(m, kind, identifier, allow_zero=kind == "state")["fullName"] = value


def set_form(m, kind: str, identifier: int, form_name: str, government: str | None = None) -> None:
    """Forme d'un état (`States.setForm`, `:1190`) ou d'une province (`Provinces.setForm`, `:366`).

    État : la forme de gouvernement suit un nom de forme listé, ou `government` pour un nom
    libre ; vide retire le nom de forme. Le nom complet est reconstruit.
    """
    if not isinstance(form_name, str):
        raise EditError("Le nom de forme doit être un texte.")
    name = require_plain_text(form_name.strip(), "Le nom de forme")
    if kind == "state":
        form = state_form_of(name) if government is None else require_one_of(government, tuple(STATE_FORMS),
                                                                            "La forme de gouvernement")
        _touch(m, "states")
        state = _entity(m, "state", identifier, allow_zero=True)
        if name:
            state["formName"] = name
        else:
            state.pop("formName", None)
        if form:
            state["form"] = form
        state["fullName"] = state_full_name(state)
    elif kind == "province":
        _touch(m, "provinces")
        province = _entity(m, "province", identifier)
        province["formName"] = name
        province["fullName"] = f"{province['name']} {name}" if name else province["name"]
    else:
        raise EditError("Seuls les états et les provinces ont une forme.")


def set_state_culture(m, state_id: int, culture_id: int) -> None:
    """`States.setCulture` (`:1202`) : culture existante et non supprimée."""
    cultures_ = m.get("cultures")
    culture = cultures_[culture_id] if isinstance(culture_id, int) and 0 <= culture_id < len(cultures_) else None
    if not isinstance(culture, dict) or culture.get("removed"):
        raise EditError(f"La culture n°{culture_id} n'existe pas.")
    _touch(m, "states")
    _entity(m, "state", state_id, allow_zero=True)["culture"] = culture_id


RELATIONS = ("Ally", "Friendly", "Neutral", "Suspicion", "Enemy", "Unknown", "Rival", "Vassal", "Suzerain")


def inverse_relation(relation_: str) -> str:
    """`getInverseRelation` (`diplomacy.ts:84`) : Vassal ↔ Suzerain, identique sinon."""
    return {"Vassal": "Suzerain", "Suzerain": "Vassal"}.get(relation_, relation_)


def set_relation(m, state_id: int, other_id: int, relation_: str) -> None:
    """`States.setRelation` (`states-generator.ts:1196`) : relation de `state_id` envers `other_id`,
    et relation inverse. Depuis FMG 1.159.0, une guerre, une alliance ou une vassalité suit la
    relation dans l'histoire (`Events.followRelations`) : passer deux états à `Enemy` ouvre une
    guerre, les en sortir la finit (à l'année courante) ; l'ancienne chronique n'existe plus."""
    _touch(m, "states")
    subject, obj = _entity(m, "state", state_id), _entity(m, "state", other_id)
    if subject is obj:
        raise EditError("Une relation se noue entre deux états différents.")
    require_one_of(relation_, RELATIONS, "La relation")
    for state, index in ((subject, other_id), (obj, state_id)):
        diplomacy = state.setdefault("diplomacy", [])
        if not isinstance(diplomacy, list) or index >= len(diplomacy):
            raise EditError(f"La diplomatie de l'état n°{state['i']} est incomplète : ouvre la carte dans FMG "
                            "et ré-enregistre-la avant cette édition.")
    old = subject["diplomacy"][other_id]
    subject["diplomacy"][other_id] = relation_
    obj["diplomacy"][state_id] = inverse_relation(relation_)  # une relation inchangée répare aussi son inverse
    if old == relation_:
        return
    from . import events as _events
    _events.follow_relations(m, [(state_id, other_id)])


def set_chronicle_entry(m, index: int, lines: list[str]) -> None:
    """Retiré avec FMG 1.159.0 : `States.setChronicleEntry` et la chronique des relations
    (`states[0].diplomacy`) n'existent plus. L'histoire est le bloc 56 (module `fmg.events`)."""
    raise NotSupported("Depuis FMG 1.159.0, la chronique est l'histoire de la carte (Chronique) : utilise "
                       "add_event, update_event, remove_event ou set_event_note. L'ancienne chronique a été "
                       "convertie par FMG en un événement nommé « Relations history ».")


def remove_state(m, state_id: int) -> None:
    """`States.remove` n'est pas porté : il recalcule les statistiques à partir des surfaces des cellules."""
    raise NotSupported("Je ne peux pas supprimer un état : FMG recalcule alors les statistiques de tous les états "
                       "à partir de la surface des cellules, absente du fichier." + _FMG_HINT)


def add_state(m, *args) -> None:
    """Création d'état : hors périmètre (D17)."""
    raise NotSupported("Je ne peux pas créer d'état : il faut lui donner des cellules, ce qui demande la géométrie "
                       "de la carte." + _FMG_HINT)


# --- Provinces, cultures, religions -------------------------------------------------------------

def set_province_capital(m, province_id: int, burg_id: int) -> None:
    """`Provinces.setCapital` (`provinces-generator.ts:374`) : ville vivante située dans la province."""
    _touch(m, "provinces")
    province = _entity(m, "province", province_id)
    burg = _entity(m, "burg", burg_id)
    if m.get("cell_province")[burg["cell"]] != province_id:
        raise EditError(f"La ville n°{burg_id} n'est pas dans la province n°{province_id}.")
    province["burg"] = burg_id
    province["center"] = burg["cell"]


def set_culture_ancestry(m, culture_id: int, ancestry: str) -> None:
    """`Cultures.setAncestry` (`cultures-generator.ts:1551`) ; vide → retirée."""
    _touch(m, "cultures")
    culture = _entity(m, "culture", culture_id, allow_zero=True)
    value = require_plain_text((ancestry or "").strip(), "L'ascendance")
    if value:
        culture["ancestry"] = value
    else:
        culture.pop("ancestry", None)


def set_culture_base(m, culture_id: int, base_id: str) -> None:
    """`Cultures.setBase` (`:1985`) : identifiant d'une base de noms (« french », « nordic »… ou une
    base de la carte). Depuis FMG 1.160.0, une base se désigne par son identifiant, plus par un numéro."""
    known = [base["id"] for base in name_bases(m)]
    if base_id not in known:
        raise EditError(f"La base de noms {base_id!r} n'existe pas. Identifiants : {', '.join(known)}.")
    _touch(m, "cultures")
    _entity(m, "culture", culture_id, allow_zero=True)["base"] = base_id


def set_culture_development(m, culture_id: int, development: int) -> None:
    """`Cultures.setDevelopment` (`:1582`) : entier de 1 à 100 ; effet à la régénération du développement."""
    require_number_range(development, 1, 100, "Le développement", integer=True)
    _touch(m, "cultures")
    _entity(m, "culture", culture_id, allow_zero=True)["development"] = int(development)


def set_religion_deity(m, religion_id: int, deity: str) -> None:
    """`Religions.setDeity` (`religions-generator.ts:1294`) ; vide → `null`."""
    value = require_plain_text(str(deity or "").strip(), "La divinité")
    _touch(m, "religions")
    _entity(m, "religion", religion_id, allow_zero=True)["deity"] = value or None


def set_religion_form(m, religion_id: int, form: str) -> None:
    """`Religions.setForm` (`:1304`) : libellé libre non vide."""
    value = require_name(form)
    _touch(m, "religions")
    _entity(m, "religion", religion_id, allow_zero=True)["form"] = value


def set_religion_expansion(m, religion_id: int, expansion: str) -> None:
    """`Religions.setExpansion` (`:1309`) : global, state ou culture."""
    require_one_of(expansion, RELIGION_EXPANSIONS, "L'expansion")
    _touch(m, "religions")
    _entity(m, "religion", religion_id, allow_zero=True)["expansion"] = expansion


# --- Suppressions (D17 ; entretien des références selon D6) --------------------------------------

def remove(m, kind: str, identifier: int) -> None:
    """Supprime une ville, une province, une culture ou une religion, comme la fonction `remove`
    de FMG. Un état ne se supprime pas ici (`remove_state`)."""
    if kind == "state":
        remove_state(m, identifier)
    {"burg": _remove_burg, "province": _remove_province, "culture": _remove_culture,
     "religion": _remove_religion}[kind](m, identifier)


def _remove_burg(m, burg_id: int) -> None:
    """`Burgs.remove` (`:1110`)."""
    _touch(m, "burgs", "provinces")
    burg = _entity(m, "burg", burg_id)
    if js_truthy(burg.get("capital")):
        raise EditError(f"La ville n°{burg_id} est une capitale : fais d'abord d'une autre ville la capitale.")
    if any(market.get("centerBurgId") == burg_id for market in m.get("markets")):
        raise EditError(f"La ville n°{burg_id} est le centre d'un marché : retire d'abord le marché, dans FMG.")
    if burg.get("lock"):
        raise EditError(f"La ville n°{burg_id} est verrouillée : déverrouille-la d'abord (FMG réparerait sinon la "
                        "carte au chargement suivant).")
    cell = burg["cell"]
    cell_burg = m.maintain("cell_burg")
    cell_burg[cell] = 0
    # Development.vacate : une cellule terrestre sans habitants ni ville perd son développement
    if not (m.get("cell_pop")[cell] > 0):
        m.maintain("cell_development")[cell] = 0
    burg["removed"] = True
    burg.pop("note", None)
    burg.pop("coa", None)
    for province in m.get("provinces"):
        if isinstance(province, dict) and province.get("burg") == burg_id:
            province["burg"] = 0
    deals = m.get("deals")
    if any(deal[0] == burg_id for deal in deals):
        m.maintain("deals")[:] = [deal for deal in deals if deal[0] != burg_id]


def _remove_province(m, province_id: int) -> None:
    """`Provinces.remove` (`provinces-generator.ts:460`)."""
    _touch(m, "provinces", "states")
    province = _entity(m, "province", province_id)
    cells = m.maintain("cell_province")
    for cell, owner in enumerate(cells):
        if owner == province_id:
            cells[cell] = 0
    states_ = m.get("states")
    owner_id = province.get("state")
    state = states_[owner_id] if isinstance(owner_id, int) and 0 <= owner_id < len(states_) else None
    if isinstance(state, dict) and state.get("provinces"):
        state["provinces"] = [p for p in state["provinces"] if p != province_id]
    for field in layout.DERIVED_FIELDS["provinces"]:
        m.allow_derived("provinces", province_id, field)
    m.get("provinces")[province_id] = {"i": province_id, "removed": True}


def _remove_culture(m, culture_id: int) -> None:
    """`Cultures.remove` (`cultures-generator.ts:1595`)."""
    if not culture_id:
        raise EditError("Les terres sauvages (culture 0) ne se suppriment pas.")
    _touch(m, "cultures", "burgs", "states", "religions")
    culture = _entity(m, "culture", culture_id)
    for burg in m.get("burgs"):
        if isinstance(burg, dict) and burg.get("i") and burg.get("culture") == culture_id:
            burg["culture"] = 0
    for items in (m.get("states"), m.get("religions")):
        for entity in items:
            if isinstance(entity, dict) and entity.get("culture") == culture_id:
                entity["culture"] = 0
    cells = m.maintain("cell_culture")
    for cell, owner in enumerate(cells):
        if owner == culture_id:
            cells[cell] = 0
    culture["removed"] = True
    _clean_origins(m.get("cultures"), culture_id)


def _remove_religion(m, religion_id: int) -> None:
    """`Religions.remove` (`religions-generator.ts:1321`)."""
    if not religion_id:
        raise EditError("« Pas de religion » (religion 0) ne se supprime pas.")
    _touch(m, "religions")
    religion = _entity(m, "religion", religion_id)
    cells = m.maintain("cell_religion")
    for cell, owner in enumerate(cells):
        if owner == religion_id:
            cells[cell] = 0
    religion["removed"] = True
    _clean_origins(m.get("religions"), religion_id)


def _clean_origins(items, removed_id: int) -> None:
    for other in items:
        if not isinstance(other, dict) or not other.get("i") or other.get("removed") or not other.get("origins"):
            continue
        other["origins"] = [origin for origin in other["origins"] if origin != removed_id] or [0]
