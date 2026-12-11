"""Catalogue des positions empruntables (décision D16).

Le fichier ne contient pas la géométrie des cellules : la lib ne peut pas calculer quelle
cellule contient un point. Pour placer quelque chose, elle **emprunte** donc un triplet
`(x, y, cellule)` que FMG a déjà écrit dans la carte.

Toutes les sources ne se valent pas. Mesuré au banc sur les cartes de test (part des points
réellement situés dans leur cellule, d'après `FMG.Pack.findCell`) :

- marqueurs : 100 % ;
- villes : 100 % sur une carte neuve (une ancienne carte migrée peut en avoir de décalées) ;
- ancres de routes et de voyages (premier point d'un passage dans une cellule) : 100 % sur une
  carte neuve, environ 98 % sur une ancienne carte migrée ;
- **régiments : non fiables** (moins d'un sur deux), car FMG décale leurs boîtes pour
  l'affichage. Ils ne sont pas dans le catalogue.
"""
from __future__ import annotations

from typing import NamedTuple

from .entities import living

__all__ = ["Position", "PlacementError", "REFUSAL", "catalogue", "at_cell", "resolve", "RELIABILITY"]

REFUSAL = (
    "Je ne peux pas placer cet élément à cet endroit : la géométrie des cellules n'est pas dans le fichier .map.\n"
    "Je peux le poser sur une position déjà connue de la carte (ville, marqueur, point de route ou de voyage).\n"
    "Sinon, fais ce placement dans FMG."
)

# du plus sûr au moins sûr
RELIABILITY = ("marker", "burg", "route", "journey")


class PlacementError(ValueError):
    """Destination absente du catalogue : le placement doit se faire dans FMG."""


class Position(NamedTuple):
    x: float
    y: float
    cell: int
    origin: str   # marker, burg, route ou journey
    ref: str      # d'où vient le triplet, lisible : « ville 12 (Bineters) », « route 302 »


def _anchors(points):
    """Premier point de chaque passage dans une cellule : les suivants sont des points de
    méandre, qui portent la cellule de l'ancre mais peuvent déborder sur la voisine."""
    previous = None
    for point in points or []:
        if len(point) >= 3 and point[2] != previous:
            yield point
        previous = point[2] if len(point) >= 3 else previous


def catalogue(m) -> list[Position]:
    """Tous les triplets `(x, y, cellule)` empruntables de la carte, sans doublon, les sources
    les plus sûres d'abord."""
    seen: set[tuple[float, float, int]] = set()
    result: list[Position] = []

    def add(x, y, cell, origin, ref):
        if isinstance(cell, int) and not isinstance(cell, bool) and 0 <= cell < m.cells and x is not None and y is not None:
            key = (x, y, cell)
            if key not in seen:
                seen.add(key)
                result.append(Position(x, y, cell, origin, ref))

    for marker in m.get("markers"):
        add(marker.get("x"), marker.get("y"), marker.get("cell"), "marker",
            f"marqueur {marker.get('i')} ({marker.get('name') or marker.get('type')})")
    for burg in living(m.get("burgs")):
        add(burg.get("x"), burg.get("y"), burg.get("cell"), "burg", f"ville {burg['i']} ({burg.get('name')})")
    for route in m.get("routes"):
        for x, y, cell in _anchors(route.get("points")):
            add(x, y, cell, "route", f"route {route.get('i')}")
    for journey in m.get("journeys"):
        for segment in journey.get("segments") or []:
            for x, y, cell in _anchors(segment.get("points")):
                add(x, y, cell, "journey", f"voyage {journey.get('i')} ({journey.get('name')})")
    return result


def at_cell(m, cell: int) -> list[Position]:
    """Positions empruntables situées dans une cellule, les plus sûres d'abord."""
    return [position for position in catalogue(m) if position.cell == cell]


def resolve(m, cell: int | None = None, x: float | None = None, y: float | None = None,
            tolerance: float = 0.01) -> Position:
    """Position du catalogue pour une cellule, ou pour un point donné à `tolerance` près.

    Lève `PlacementError`, avec le message destiné à l'utilisateur, si la destination n'est
    pas une position connue de la carte.
    """
    candidates = catalogue(m)
    if x is not None and y is not None:
        matches = [p for p in candidates if abs(p.x - x) <= tolerance and abs(p.y - y) <= tolerance
                   and (cell is None or p.cell == cell)]
    elif cell is not None:
        matches = [p for p in candidates if p.cell == cell]
    else:
        raise ValueError("donne une cellule, ou un point (x, y)")
    if not matches:
        raise PlacementError(REFUSAL)
    return matches[0]
