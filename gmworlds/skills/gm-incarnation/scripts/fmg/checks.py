"""Diagnostic d'une carte : structure, références croisées, règles d'intégrité de FMG.

Trois familles de contrôles :

1. **Structure** : nombre de blocs, forme de chaque bloc, plages des tableaux typés.
2. **Réparations de FMG** (`REPAIR_…`) : ce que `MapRepair` corrigerait d'office au chargement
   (`src/services/io/map-repair.ts`). Une carte saine n'en déclenche aucune.
3. **Règles d'intégrité de FMG**, sous leur nom d'origine (`burg-cells`, `state-capitals`…) :
   la partie de `src/model/map-integrity.ts` calculable sans la géométrie des cellules, que le
   fichier ne contient pas. Les autres règles ne se vérifient qu'au banc (`BENCH_ONLY_RULES`).

Niveaux : `error` = la carte est abîmée, ne pas l'éditer ; `warning` = à savoir, FMG la charge
et des cartes sorties de FMG sont dans ce cas ; `info`.
"""
from __future__ import annotations

from typing import NamedTuple

from . import entities

__all__ = ["Diagnostic", "run_checks", "has_errors", "new_diagnostics", "OFFLINE_RULES", "BENCH_ONLY_RULES",
           "STRUCTURE_RULES"]

ERROR, WARNING, INFO = "error", "warning", "info"
MAX_EXAMPLES = 5

# Règles de map-integrity.ts portées ici, entièrement ou pour leur partie calculable hors ligne.
OFFLINE_RULES = (
    "river-cells", "river-ends", "river-parent", "river-unique", "river-outlet",
    "route-links",
    "burg-cells", "burg-routes", "burg-markets", "cell-burgs",
    "state-centers", "state-capitals", "state-provinces",
    "province-centers", "province-capitals",
    "culture-centers", "religion-centers",
    "regiment-cells", "zone-cells", "market-centers",
    "cell-owners", "lake-links", "feature-data",
)
# Règles de FMG couvertes par le contrôle de structure (code STRUCTURE) : un tableau par cellule de
# mauvaise longueur, ou une valeur non numérique, rend le bloc illisible avant toute règle.
STRUCTURE_RULES = ("cell-arrays", "cell-values")
# Règles qui demandent la position ou le voisinage des cellules : vérifiables au banc seulement.
BENCH_ONLY_RULES = (
    "river-points", "river-ownership", "river-sea",
    "route-points", "route-steps", "route-cache",
    "journey-points", "journey-steps",
    "marker-cells", "burg-positions", "burg-features",
)

# code -> (niveau, blocs concernés, message)
CATALOG: dict[str, tuple[str, str, str]] = {
    # --- structure ---
    "BLOCK_COUNT": (ERROR, "fichier", "Nombre de blocs inattendu"),
    "BAD_HEADER": (ERROR, "header", "En-tête illisible"),
    "OLD_FORMAT": (WARNING, "fichier", "Ancien format : lecture seule"),
    "NEWER_VERSION": (WARNING, "header", "Version plus récente que la version supportée"),
    "NEWER_VERSION_UNKNOWN_LAYOUT": (ERROR, "fichier", "Version plus récente, structure non reconnue"),
    "CONTAINER": (INFO, "fichier", "Fichier compressé ou encodé"),
    "SVG_CRLF": (WARNING, "svg", "Fins de ligne CRLF dans le SVG"),
    "STRUCTURE": (ERROR, "fichier", "Bloc illisible ou hors de la forme attendue"),
    "ENTITY_SHAPE": (ERROR, "fichier", "Entité de forme inattendue (élément vide, champ manquant ou mal typé)"),
    "CHECK_CRASH": (ERROR, "fichier", "Contrôle interrompu par une donnée inattendue"),
    # --- réparations que FMG ferait au chargement ---
    "REPAIR_RIVER_SHORT": (ERROR, "rivers", "Rivière de moins de 2 cellules (FMG la supprimerait)"),
    "REPAIR_RIVER_CELLS": (WARNING, "rivers, cell_r", "Rivière passant par des cellules qui ne lui sont pas rattachées (FMG 1.163 les marque)"),
    "REPAIR_CELL_RIVER": (ERROR, "cell_r", "Cellules rattachées à une rivière inexistante"),
    "REPAIR_BURG_LOCK": (ERROR, "burgs", "Ville 0 ou ville supprimée marquée verrouillée"),
    "REPAIR_BURG_PLACE": (ERROR, "burgs", "Ville sans cellule ou sans coordonnées (FMG la supprimerait)"),
    "REPAIR_BURG_PORT": (ERROR, "burgs", "Ville au port négatif"),
    "REPAIR_BURG_CELL": (ERROR, "burgs", "Ville sur une cellule hors de la carte"),
    "REPAIR_BURG_STATE": (ERROR, "burgs", "Ville rattachée à un état absent ou supprimé"),
    "REPAIR_BURG_CAPITAL_TYPE": (ERROR, "burgs", "Champ capital booléen au lieu de 0 ou 1"),
    "REPAIR_CAPITALS": (ERROR, "burgs, states", "Capitales incohérentes (aucune, plusieurs, ou en terres neutres)"),
    "REPAIR_PROVINCE_STATE": (ERROR, "provinces", "Province rattachée à un état absent ou supprimé"),
    "REPAIR_ROUTE_SHORT": (ERROR, "routes", "Route de moins de 2 points (FMG la supprimerait)"),
    "REPAIR_ROUTE_LINK": (ERROR, "cell_routes", "Liaison vers une route inexistante"),
    "REPAIR_MARKER_ID": (ERROR, "markers", "Marqueurs au même identifiant (FMG les renuméroterait)"),
    "REPAIR_RIVER_POINTS": (ERROR, "rivers", "Rivière dont les points ne suivent pas les cellules (FMG 1.159 retire les points)"),
    "REPAIR_ROUTE_CELL": (ERROR, "cell_routes", "Liaison de route depuis ou vers une cellule absente (FMG 1.159 la retire)"),
    "REPAIR_EVENT_ID": (ERROR, "events", "Événement au numéro invalide ou en double (FMG le renumérote)"),
    "REPAIR_EVENT_PARENT": (ERROR, "events", "Événement rattaché à un événement absent (FMG retire le lien)"),
    "REPAIR_EVENT_REGIMENT": (ERROR, "events", "Bataille liée à un régiment absent (FMG retire le lien)"),
    # --- règles d'intégrité de FMG ---
    "river-cells": (WARNING, "rivers", "Rivière aux cellules invalides"),
    "river-ends": (WARNING, "rivers", "Rivière à la source ou à l'embouchure invalide"),
    "river-parent": (WARNING, "rivers", "Rivière dont le parent n'existe pas"),
    "river-unique": (WARNING, "rivers", "Rivière qui repasse par une cellule"),
    "river-outlet": (WARNING, "rivers", "Sortie de carte (-1) ailleurs qu'en fin de rivière"),
    "route-links": (WARNING, "cell_routes", "Liaison de cellules qui ne suit aucune route"),
    "burg-cells": (ERROR, "burgs, cell_burg", "Ville dont la cellule ne lui est pas réservée (bloc 17), partagée, ou en mer"),
    "burg-routes": (WARNING, "burgs", "Ville hors du réseau de routes : elle ne peut pas commercer"),
    "burg-markets": (WARNING, "burgs", "Ville hors de tout marché : elle ne prend pas part à l'économie"),
    "cell-burgs": (ERROR, "cell_burg", "Cellule qui désigne une ville absente, supprimée, ou placée ailleurs"),
    "state-centers": (ERROR, "states", "État dont le centre n'est pas la cellule de sa capitale"),
    "state-capitals": (ERROR, "states", "État sans capitale vivante"),
    "state-provinces": (ERROR, "states", "État qui liste une province absente ou supprimée"),
    "province-centers": (WARNING, "provinces", "Province au centre invalide"),
    "province-capitals": (ERROR, "provinces", "Province dont la capitale est une ville absente ou supprimée"),
    "culture-centers": (WARNING, "cultures", "Culture au centre invalide ou en mer"),
    "religion-centers": (WARNING, "religions", "Religion au centre invalide ou en mer"),
    "regiment-cells": (ERROR, "states", "Régiment sur une cellule hors de la carte (FMG le rattache à sa base au chargement)"),
    "zone-cells": (ERROR, "zones", "Zone contenant une cellule hors de la carte"),
    "market-centers": (ERROR, "markets", "Marché dont le centre est une ville absente ou supprimée"),
    "cell-owners": (ERROR, "cell_state, cell_culture, cell_province, cell_religion",
                    "Cellules attribuées à un état, une culture, une province ou une religion absent ou supprimé"),
    "lake-links": (WARNING, "features", "Lac relié à une rivière inexistante"),
    "feature-data": (WARNING, "features", "Élément géographique sans nom ou sans groupe"),
    # --- contrôles propres à la lib ---
    "INDEX_MISMATCH": (ERROR, "entités", "Entité dont le champ i ne correspond pas à sa position dans le tableau"),
    "DUPLICATE_ID": (ERROR, "entités", "Identifiants en double"),
    "BURG_CULTURE": (ERROR, "burgs", "Ville rattachée à une culture absente ou supprimée"),
    "STATE_CULTURE": (WARNING, "states", "État rattaché à une culture absente ou supprimée"),
    "REGIMENT_ID": (ERROR, "states", "Régiments au même identifiant dans un état"),
    "REGIMENT_STATE": (ERROR, "states", "Régiment rangé dans un autre état que le sien"),
    "REGIMENT_TOTAL": (WARNING, "states", "Régiment dont le total (a) n'est pas la somme de ses unités (u)"),
    "UNKNOWN_UNIT": (WARNING, "states", "Régiment avec un type d'unité absent des réglages"),
    "DIPLOMACY_LENGTH": (WARNING, "states", "Liste de relations plus courte ou plus longue que la liste des états"),
    "EVENT_STATE": (WARNING, "events", "Événement qui nomme un état absent de la carte"),
    "UNIT_TRAITS": (ERROR, "settings", "Type d'unité sans caractéristiques de combat (attack, defense, speed, range, morale)"),
    "CULTURE_BASE": (WARNING, "cultures", "Culture dont la base de noms n'existe pas (FMG prend alors la première)"),
    "MARKER_CELL": (ERROR, "markers", "Marqueur sur une cellule hors de la carte"),
    "CELL_GOOD": (ERROR, "cell_good", "Gisement d'un bien absent des réglages"),
    "CELL_MARKET": (WARNING, "cell_market", "Cellules rattachées à un marché inexistant"),
    "GOODS_ID": (ERROR, "settings", "Biens au même identifiant"),
    "LAYERS_ACTIVE": (ERROR, "layers", "Calque actif absent de la liste des calques"),
    "JOURNEY_CELL": (WARNING, "journeys", "Voyage passant par une cellule hors de la carte"),
    "JOURNEY_TRANSPORT": (WARNING, "journeys", "Voyage utilisant un transport absent des réglages"),
    "ECONOMY_NOT_COMPUTED": (WARNING, "burgs, markets, deals",
                             "Économie non calculée : aucune ville n'a de production. "
                             "Les valeurs économiques sont absentes, pas nulles. Dans FMG : Tools → Regenerate → Economy"),
}


class Diagnostic(NamedTuple):
    level: str
    code: str
    message: str
    where: str
    count: int = 1
    examples: tuple[str, ...] = ()

    def render(self) -> str:
        detail = f" : {self.count}" if self.count > 1 or self.examples else ""
        examples = f" (ex. {', '.join(self.examples)})" if self.examples else ""
        return f"[{self.code}] {self.message}{detail}{examples}"


class _Report:
    def __init__(self) -> None:
        self.found: dict[str, list[str]] = {}
        self.extra: list[Diagnostic] = []

    def fail(self, code: str, example) -> None:
        self.found.setdefault(code, []).append(str(example))

    def note(self, level: str, code: str, message: str, where: str | None = None) -> None:
        self.extra.append(Diagnostic(level, code, message, where or CATALOG.get(code, ("", "fichier", ""))[1]))

    def diagnostics(self) -> list[Diagnostic]:
        result = list(self.extra)
        for code in CATALOG:  # ordre stable : celui du catalogue
            examples = self.found.get(code)
            if examples:
                level, where, message = CATALOG[code]
                result.append(Diagnostic(level, code, message, where, len(examples), tuple(examples[:MAX_EXAMPLES])))
        order = {ERROR: 0, WARNING: 1, INFO: 2}
        return sorted(result, key=lambda d: order[d.level])


def _entities(items) -> list[dict]:
    """Entités vivantes d'un tableau indexé : l'élément 0 est réservé, sa forme varie."""
    return [e for e in items if isinstance(e, dict) and e.get("i") and not e.get("removed")]


def _alive(items, identifier) -> bool:
    if isinstance(identifier, bool) or not isinstance(identifier, int) or not 0 <= identifier < len(items):
        return False
    entity = items[identifier]
    return isinstance(entity, dict) and bool(entity.get("i")) and not entity.get("removed")


# Données qu'une ancienne carte n'avait pas, ou que `legacy.py` ne convertit pas : pas des défauts.
_NOT_CONVERTED = ("feature-data", "LAYERS_ACTIVE", "burg-markets", "ECONOMY_NOT_COMPUTED")


def run_checks(m) -> list[Diagnostic]:
    """Tous les diagnostics d'une carte, erreurs d'abord. Ne modifie rien."""
    report = _Report()
    for d in m.diagnostics:
        report.note(d["level"], d["code"], d["message"])
    if not m.readable:
        return report.diagnostics()  # la table des blocs ne s'applique pas : diagnostic de structure seul
    structure = m.structure_report()
    for _, message in structure:
        report.note(ERROR, "STRUCTURE", message)
    if structure:
        return report.diagnostics()  # les contrôles suivants supposent des blocs lisibles

    shapes = _check_shapes(m)
    for example in shapes:
        report.fail("ENTITY_SHAPE", example)
    if shapes:
        return report.diagnostics()  # les règles supposent des entités bien formées
    try:
        _check_entities(m, report)
    except Exception as error:  # noqa: BLE001 - un diagnostic ne doit jamais planter
        report.fail("CHECK_CRASH", f"{type(error).__name__} : {error}")
    if m.converted:  # FMG répare une ancienne carte en l'ouvrant : ses défauts sont à savoir, pas bloquants
        return [d._replace(level=WARNING) if d.level == ERROR and d.code != "CHECK_CRASH" else d
                for d in report.diagnostics() if d.code not in _NOT_CONVERTED]
    return report.diagnostics()


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _triplets(points) -> bool:
    return isinstance(points, list) and all(
        isinstance(p, list) and len(p) >= 3 and _is_number(p[0]) and _is_number(p[1]) for p in points)


def _check_shapes(m) -> list[str]:  # noqa: C901 - une forme après l'autre
    """Forme minimale des entités que supposent les règles ; liste d'exemples de défauts."""
    bad: list[str] = []
    settings = m.get("settings")
    if not isinstance(settings, dict):
        return ["settings : pas un objet"]
    graph = settings.get("graph")
    if not isinstance(graph, dict) or not _is_number(graph.get("width")) or not _is_number(graph.get("height")):
        bad.append("settings.graph : largeur ou hauteur absente")
    units = settings.get("units")
    population = units.get("population") if isinstance(units, dict) else None
    if not isinstance(population, dict) or not _is_number(population.get("scale")):
        bad.append("settings.units.population.scale : absent ou non numérique")
    biomes = settings.get("biomes")
    if not isinstance(biomes, list) or not biomes or any(not isinstance(b, dict) or not _is_int(b.get("i")) for b in biomes):
        bad.append("settings.biomes : liste de biomes absente ou mal formée")
    for key in ("goods", "transports"):
        items = settings.get(key) or []
        if not isinstance(items, list):
            bad.append(f"settings.{key} : pas un tableau")
            continue
        for position, item in enumerate(items):
            if not isinstance(item, dict) or (key == "goods" and not _is_int(item.get("i"))):
                bad.append(f"settings.{key}[{position}]")
    military = settings.get("military", {})
    unit_types = military.get("units", []) if isinstance(military, dict) else None
    if not isinstance(unit_types, list) or any(not isinstance(unit, dict) for unit in unit_types):
        bad.append("settings.military.units")

    # tableaux indexés : l'élément 0 est réservé, les suivants sont des objets
    for name in ("states", "burgs", "provinces", "cultures", "religions"):
        items = m.get(name)
        if not isinstance(items, list):
            bad.append(f"{name} : pas un tableau")
            continue
        for position, entity in enumerate(items[1:], 1):
            if not isinstance(entity, dict):
                bad.append(f"{name}[{position}] : {type(entity).__name__}")
    # tableaux d'objets identifiés par i
    for name in ("rivers", "routes", "markers", "zones", "markets", "journeys"):
        items = m.get(name)
        if not isinstance(items, list):
            bad.append(f"{name} : pas un tableau")
            continue
        for position, entity in enumerate(items):
            if not isinstance(entity, dict) or not _is_int(entity.get("i")):
                bad.append(f"{name}[{position}] : objet sans i")
    features = m.get("features")
    if not isinstance(features, list) or any(not isinstance(f, dict) for f in features[1:]):
        bad.append("features : élément qui n'est pas un objet")
    history = m.get("events")
    if not isinstance(history, list):
        bad.append("events : pas un tableau")
    else:
        for position, event in enumerate(history):
            if not isinstance(event, dict) or not isinstance(event.get("type"), str) or not isinstance(event.get("start"), str):
                bad.append(f"events[{position}] : événement sans type ou sans date de début")
    if bad:
        return bad

    for route in m.get("routes"):
        if not _triplets(route.get("points") or []):
            bad.append(f"routes i={route.get('i')} : points qui ne sont pas des triplets")
    for journey in m.get("journeys"):
        segments = journey.get("segments") or []
        if not isinstance(segments, list) or any(
                not isinstance(s, dict) or not _triplets(s.get("points") or []) for s in segments):
            bad.append(f"journeys i={journey.get('i')} : segment ou points mal formés")
    for state in m.get("states")[1:]:
        regiments = state.get("military") or []
        if not isinstance(regiments, list):
            bad.append(f"states i={state.get('i')} : military n'est pas un tableau")
            continue
        for regiment in regiments:
            if not isinstance(regiment, dict):
                bad.append(f"régiment de l'état {state.get('i')} : pas un objet")
                continue
            units = regiment.get("u", {})
            if not isinstance(units, dict) or any(not _is_number(v) for v in units.values()):
                bad.append(f"régiment {state.get('i')}-{regiment.get('i')} : u mal formé")
    deals = m.get("deals")
    if not isinstance(deals, list) or any(
            not isinstance(d, list) or len(d) != 9 or not all(map(_is_number, d)) for d in deals):
        bad.append("deals : échange qui n'est pas un tableau de 9 nombres")
    return bad


def has_errors(diagnostics) -> bool:
    return any(d.level == ERROR for d in diagnostics)


def new_diagnostics(before, after) -> list[Diagnostic]:
    """Ce qu'une édition a fait apparaître ou aggravé : les diagnostics d'`after` absents de
    `before`, ou plus nombreux. C'est l'équivalent hors ligne du critère (a) du banc."""
    previous = {d.code: d for d in before}

    def worse(d: Diagnostic) -> bool:
        old = previous.get(d.code)
        if old is None or d.count > old.count:
            return True
        # même nombre de cas : un cas réparé et un autre créé se voient quand les exemples sont complets
        complete = d.count <= MAX_EXAMPLES and old.count <= MAX_EXAMPLES
        return complete and bool(set(d.examples) - set(old.examples))

    return [d for d in after if d.code not in ("CONTAINER",) and worse(d)]


def _check_entities(m, report: _Report) -> None:  # noqa: C901 - une règle après l'autre, comme dans FMG
    fail = report.fail
    n = m.cells
    settings = m.get("settings")
    states, burgs, provinces = m.get("states"), m.get("burgs"), m.get("provinces")
    cultures, religions = m.get("cultures"), m.get("religions")
    rivers, routes, features = m.get("rivers"), m.get("routes"), m.get("features")
    markers, zones, markets = m.get("markers"), m.get("zones"), m.get("markets")
    cell_burg, cell_biome = m.get("cell_burg"), m.get("cell_biome")
    cell_routes, cell_market = m.get("cell_routes"), m.get("cell_market")
    water = entities.water_biomes(m)

    def valid(cell) -> bool:
        return isinstance(cell, int) and not isinstance(cell, bool) and 0 <= cell < n

    def land(cell) -> bool:
        # FMG teste la hauteur, absente du fichier ; un biome d'eau (types : water) en tient lieu
        return valid(cell) and cell_biome[cell] not in water

    # --- identifiants ------------------------------------------------------------------------
    for name, items in (("states", states), ("burgs", burgs), ("provinces", provinces),
                        ("cultures", cultures), ("religions", religions)):
        for position, entity in enumerate(items):
            if isinstance(entity, dict) and "i" in entity and entity["i"] != position:
                fail("INDEX_MISMATCH", f"{name}[{position}] porte i={entity['i']}")
    for name, items in (("zones", zones), ("rivers", rivers), ("routes", routes), ("markets", markets),
                        ("journeys", m.get("journeys"))):
        seen = set()
        for entity in items:
            identifier = entity.get("i") if isinstance(entity, dict) else None
            if identifier is None:
                continue
            if identifier in seen:
                fail("DUPLICATE_ID", f"{name} {identifier}")
            seen.add(identifier)

    # --- rivières ----------------------------------------------------------------------------
    river_ids = {river["i"] for river in rivers}
    width, height = settings["graph"]["width"], settings["graph"]["height"]
    for river in rivers:
        cells = river.get("cells")
        if not isinstance(cells, list):
            fail("river-cells", river["i"])
            continue
        if len(cells) < 2:
            fail("REPAIR_RIVER_SHORT", river["i"])
        points = river.get("points")
        if any(cell != -1 and not valid(cell) for cell in cells):
            fail("river-cells", river["i"])
        elif points and len(points) != len(cells):
            fail("REPAIR_RIVER_POINTS", river["i"])  # map-repair.ts:63, FMG 1.159
        mouth = river.get("mouth")
        if not valid(river.get("source")) or not (valid(mouth) or mouth == -1):
            fail("river-ends", river["i"])
        if river.get("parent") and river["parent"] not in river_ids:
            fail("river-parent", river["i"])
        course = [cell for k, cell in enumerate(cells) if cell != -1 and (k == 0 or cell != cells[k - 1])]
        if len(set(course)) != len(course):
            fail("river-unique", river["i"])
        if -1 in cells:
            outlet = cells.index(-1)
            end = points[-1] if points else None
            inside = bool(end) and 0 < end[0] < width and 0 < end[1] < height
            if outlet < len(cells) - 1 or inside:
                fail("river-outlet", river["i"])
    cell_river = m.get("cell_r")
    for river in rivers:  # map-repair.ts:71, FMG 1.163.0
        if any(land(cell) and not cell_river[cell] for cell in river.get("cells") or [] if cell != -1):
            fail("REPAIR_RIVER_CELLS", river["i"])
    invalid_rivers = {river for river in set(m.get("cell_r")) if river and river not in river_ids}
    for river in sorted(invalid_rivers):
        fail("REPAIR_CELL_RIVER", river)

    # --- routes ------------------------------------------------------------------------------
    route_ids = set()
    route_pairs = set()
    for route in routes:
        points = route.get("points") or []
        if len(points) < 2:
            fail("REPAIR_ROUTE_SHORT", route.get("i"))
            continue
        route_ids.add(route["i"])
        for k in range(1, len(points)):
            a, b = points[k - 1][2], points[k][2]
            route_pairs.add((a, b))
            route_pairs.add((b, a))
    for source, links in cell_routes.items():
        if not (source.isdigit() and valid(int(source))):
            fail("REPAIR_ROUTE_CELL", f"liaisons depuis la cellule {source}")  # map-repair.ts:235, FMG 1.159
            continue
        for target, route_id in links.items():
            if not (target.isdigit() and valid(int(target))):
                fail("REPAIR_ROUTE_CELL", f"route {route_id} de {source} vers la cellule {target}")
            elif route_id not in route_ids:
                fail("REPAIR_ROUTE_LINK", f"route {route_id} de {source} à {target}")
            elif not (source.isdigit() and target.isdigit() and valid(int(source)) and valid(int(target))
                      and (int(source), int(target)) in route_pairs):
                fail("route-links", source)

    # --- villes ------------------------------------------------------------------------------
    market_ids = {market["i"] for market in markets}
    taken: set[int] = set()
    for burg in burgs:
        if not isinstance(burg, dict):
            continue
        identifier = burg.get("i")
        if isinstance(burg.get("capital"), bool):
            fail("REPAIR_BURG_CAPITAL_TYPE", identifier)
        if burg.get("lock") and (not identifier or burg.get("removed")):
            fail("REPAIR_BURG_LOCK", identifier or 0)
        if not identifier or burg.get("removed"):
            continue
        cell = burg.get("cell")
        if cell is None or burg.get("x") is None or burg.get("y") is None:
            fail("REPAIR_BURG_PLACE", identifier)
            continue
        if (burg.get("port") or 0) < 0:
            fail("REPAIR_BURG_PORT", identifier)
        if not valid(cell):
            fail("REPAIR_BURG_CELL", identifier)
            fail("burg-cells", identifier)
            continue
        state = burg.get("state")
        if state is None or (state and not _alive(states, state)):
            fail("REPAIR_BURG_STATE", identifier)
        culture = burg.get("culture")
        if culture and not _alive(cultures, culture):
            fail("BURG_CULTURE", identifier)
        if not land(cell) or cell_burg[cell] != identifier or cell in taken:
            fail("burg-cells", identifier)
        taken.add(cell)
        if not cell_routes.get(str(cell)):
            fail("burg-routes", identifier)
        if cell_market[cell] not in market_ids:
            fail("burg-markets", identifier)
    for cell, identifier in enumerate(cell_burg):
        if identifier and (not _alive(burgs, identifier) or burgs[identifier].get("cell") != cell):
            fail("cell-burgs", f"cellule {cell} → ville {identifier}")

    # --- capitales (MapRepair.repairCapitals) ------------------------------------------------
    living_burgs = _entities(burgs)
    by_state: dict[int, list[dict]] = {}
    for burg in living_burgs:
        by_state.setdefault(burg.get("state") or 0, []).append(burg)
    for state in states:
        if not isinstance(state, dict) or state.get("removed"):
            continue
        identifier = state.get("i") or 0
        state_burgs = by_state.get(identifier, [])
        capitals = [burg["i"] for burg in state_burgs if burg.get("capital")]
        if not identifier and capitals:
            fail("REPAIR_CAPITALS", f"villes neutres marquées capitales : {capitals[:3]}")
        elif len(capitals) > 1:
            fail("REPAIR_CAPITALS", f"état {identifier} : {len(capitals)} capitales")
        elif identifier and state_burgs and not capitals:
            fail("REPAIR_CAPITALS", f"état {identifier} : aucune capitale")

    # --- états et régiments ------------------------------------------------------------------
    unit_names = {unit.get("name") for unit in settings.get("military", {}).get("units", [])}
    for state in _entities(states):
        identifier = state["i"]
        capital = state.get("capital")
        if not capital or not _alive(burgs, capital):
            fail("state-capitals", identifier)
        elif state.get("center") != burgs[capital].get("cell"):
            fail("state-centers", identifier)
        if not capital:  # seconde clause de FMG (map-integrity.ts:190)
            center = state.get("center")
            if not valid(center) or m.get("cell_state")[center] != identifier:
                fail("state-centers", identifier)
        if any(not _alive(provinces, province) for province in state.get("provinces") or []):
            fail("state-provinces", identifier)
        if state.get("culture") and not _alive(cultures, state["culture"]):
            fail("STATE_CULTURE", identifier)
        diplomacy = state.get("diplomacy")
        if isinstance(diplomacy, list) and len(diplomacy) != len(states):
            fail("DIPLOMACY_LENGTH", f"état {identifier} : {len(diplomacy)} pour {len(states)} états")
        seen = set()
        for regiment in state.get("military") or []:
            label = f"{identifier}-{regiment.get('i')}"
            if not valid(regiment.get("cell")):
                fail("regiment-cells", label)
            if regiment.get("i") in seen:
                fail("REGIMENT_ID", label)
            seen.add(regiment.get("i"))
            if regiment.get("state") != identifier:
                fail("REGIMENT_STATE", label)
            units = regiment.get("u") or {}
            if any(unit not in unit_names for unit in units):
                fail("UNKNOWN_UNIT", label)
            total = regiment.get("a")
            if isinstance(total, (int, float)) and abs(total - sum(units.values())) > 0.0015:
                fail("REGIMENT_TOTAL", label)

    # --- provinces, cultures, religions, zones, marchés, marqueurs ---------------------------
    cell_province = m.get("cell_province")
    for province in _entities(provinces):
        identifier = province["i"]
        # MapRepair.repairProvinces : l'état doit exister et ne pas être supprimé (l'état 0 convient)
        owner = province.get("state")
        if not (_is_int(owner) and 0 <= owner < len(states) and isinstance(states[owner], dict)
                and not states[owner].get("removed")):
            fail("REPAIR_PROVINCE_STATE", identifier)
        burg = province.get("burg")
        if burg and not _alive(burgs, burg):
            fail("province-capitals", identifier)
        center = province.get("center")
        own_center = valid(center) and cell_province[center] == identifier
        burg_cell = burgs[burg].get("cell") if _alive(burgs, burg) else None
        if not valid(center) or (not own_center and burg_cell != center):
            fail("province-centers", identifier)
    for culture in _entities(cultures):
        if not land(culture.get("center")):
            fail("culture-centers", culture["i"])
    for religion in _entities(religions):
        if not land(religion.get("center")):
            fail("religion-centers", religion["i"])
    for zone in zones:
        if any(not valid(cell) for cell in zone.get("cells") or []):
            fail("zone-cells", zone.get("i"))
    for market in markets:
        if not _alive(burgs, market.get("centerBurgId")):
            fail("market-centers", market.get("i"))
    seen = set()
    for marker in markers:
        if marker.get("i") in seen:
            fail("REPAIR_MARKER_ID", marker.get("i"))
        seen.add(marker.get("i"))
        if not valid(marker.get("cell")):
            fail("MARKER_CELL", marker.get("i"))

    # --- histoire (bloc 56, FMG 1.159 : Events.repair, events.ts:333) ------------------------
    history = m.get("events")
    event_ids = set()
    for event in history:
        identifier = event.get("i")
        if not _is_int(identifier) or identifier < 0 or identifier in event_ids:
            fail("REPAIR_EVENT_ID", str(identifier)[:20])
        event_ids.add(identifier)
    regiments_by_state = {state["i"]: {r.get("i") for r in state.get("military") or []}
                          for state in _entities(states)}
    for event in history:
        if "parent" in event and event["parent"] not in event_ids:
            fail("REPAIR_EVENT_PARENT", f"événement {event.get('i')} → {event['parent']}")
        for ref in event.get("regiments") or [] if event.get("type") == "battle" else []:
            if ref.get("i") not in regiments_by_state.get(ref.get("state"), set()):
                fail("REPAIR_EVENT_REGIMENT", f"bataille {event.get('i')} → régiment {ref.get('state')}-{ref.get('i')}")
        named = [*(event.get("attackers") or []), *(event.get("defenders") or []), *(event.get("states") or []),
                 *[event.get(k) for k in ("suzerain", "vassal") if event.get(k)]]
        if event.get("type") != "battle" and any(_is_int(s) and s and not 0 <= s < len(states) for s in named):
            fail("EVENT_STATE", f"événement {event.get('i')}")
    for unit in (settings.get("military") or {}).get("units") or []:
        if isinstance(unit, dict) and "power" not in unit and not all(k in unit for k in
                                                                      ("attack", "defense", "speed", "range", "morale")):
            fail("UNIT_TRAITS", unit.get("name"))
    known_bases = {base["id"] for base in entities.name_bases(m)}
    for culture in _entities(cultures):
        if culture.get("base") not in known_bases:
            fail("CULTURE_BASE", f"culture {culture['i']} → {culture.get('base')!r}")
    transports = {transport.get("name") for transport in settings.get("transports", [])}
    for journey in m.get("journeys"):
        segments = journey.get("segments") or []
        if any(not valid(point[2]) for segment in segments for point in segment.get("points") or []):
            fail("JOURNEY_CELL", journey.get("i"))
        for name in sorted({segment.get("transport") for segment in segments} - transports):
            fail("JOURNEY_TRANSPORT", f"voyage {journey.get('i')} : {name}")

    # --- appartenance des cellules -----------------------------------------------------------
    for block_name, items in (("cell_state", states), ("cell_culture", cultures),
                              ("cell_province", provinces), ("cell_religion", religions)):
        dead = {value for value in set(m.get(block_name)) if value and not _alive(items, value)}
        for value in sorted(dead):
            fail("cell-owners", f"{block_name} → {value}")
    good_ids = [good.get("i") for good in settings.get("goods", [])]
    if len(set(good_ids)) != len(good_ids):
        fail("GOODS_ID", sorted({i for i in good_ids if good_ids.count(i) > 1})[:5])
    for value in sorted(set(m.get("cell_good")) - set(good_ids) - {0}):
        fail("CELL_GOOD", f"bien {value}")
    for value in sorted(set(cell_market) - market_ids - {0}):
        fail("CELL_MARKET", f"marché {value}")

    # --- géographie --------------------------------------------------------------------------
    for feature in features:
        if not isinstance(feature, dict):
            continue
        if feature.get("type") == "lake":
            outlet = feature.get("outlet")
            if (outlet and outlet not in river_ids) or any(i not in river_ids for i in feature.get("inlets") or []):
                fail("lake-links", feature.get("i"))
        if not feature.get("name") or (feature.get("type") != "ocean" and not feature.get("group")):
            fail("feature-data", feature.get("i"))

    # --- calques, économie -------------------------------------------------------------------
    layers = m.get("layers")
    missing = [name for name in layers.get("active", []) if name not in layers.get("order", [])]
    for name in missing:
        fail("LAYERS_ACTIVE", name)
    if living_burgs and not any("product" in burg for burg in living_burgs):
        fail("ECONOMY_NOT_COMPUTED", f"{len(living_burgs)} villes, {len(m.get('deals'))} échange")
