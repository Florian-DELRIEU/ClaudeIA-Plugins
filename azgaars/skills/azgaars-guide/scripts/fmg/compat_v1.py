"""Compatibilité avec l'ancien `azgaar_lib` (skill /azgaars), pour /gm-worlds. **Lecture seule.**

`AzgaarMap` expose les fonctions de lecture de l'ancienne lib, avec les mêmes signatures et les
mêmes unités (effectifs en hommes), sur une carte FMG 1.159.

Les écritures de l'ancienne API (`save`, `set_options`, `mark_dirty`…) lèvent
`CompatReadOnlyError`. /gm-worlds rangeait son état et sa chronique dans l'ancien bloc des
notes : FMG 1.159 l'ignore, donc ces écritures seraient perdues sans erreur. Mieux vaut un
refus net qu'une perte silencieuse (décision D13).
"""
from __future__ import annotations

from pathlib import Path

from . import analysis, economy, entities, layout, military
from .mapfile import FmgMap, MapError

__all__ = ["AzgaarMap", "CompatReadOnlyError"]

WRITE_REFUSAL = (
    "L'ancienne API d'écriture ({name}) n'existe plus pour les cartes FMG 1.159 : cette couche de "
    "compatibilité est en lecture seule. L'ancien bloc des notes, où /gm-worlds rangeait son état et "
    "sa chronique, est vide et ignoré par FMG depuis la 1.157 : une écriture y serait perdue sans "
    "erreur. Pour éditer une carte, utilise les skills du plugin azgaars ; pour /gm-worlds, il faut "
    "d'abord décider où ranger ses données (correctif à venir)."
)

# anciens noms de blocs par cellule → noms de la table 1.159
_CELL_NAMES = {
    "cells_biome": "cell_biome", "cells_burg": "cell_burg", "cells_conf": "cell_conf",
    "cells_culture": "cell_culture", "cells_fl": "cell_fl", "cells_pop": "cell_pop", "cells_r": "cell_r",
    "cells_s": "cell_s", "cells_state": "cell_state", "cells_religion": "cell_religion",
    "cells_province": "cell_province", "grid_h": "grid_h", "grid_prec": "grid_prec", "grid_f": "grid_f",
    "grid_t": "grid_t", "grid_temp": "grid_temp",
}


class CompatReadOnlyError(MapError):
    """Appel d'une fonction d'écriture de l'ancienne API."""


def _refuse(name: str):
    def method(self, *args, **kwargs):
        raise CompatReadOnlyError(WRITE_REFUSAL.format(name=name))

    method.__name__ = name
    method.__doc__ = "Refusé : la couche de compatibilité est en lecture seule."
    return method


class AzgaarMap:
    def __init__(self, fmg_map: FmgMap):
        if fmg_map.block_count != layout.BLOCK_COUNT or fmg_map.version_status in ("older", "unknown"):
            raise MapError(fmg_map.read_only_reason or "Carte non reconnue.")
        self.map = fmg_map
        self.source = str(fmg_map.path) if fmg_map.path else None
        self._parsed: dict = {}  # l'ancien cache : /gm-worlds y écrivait avant mark_dirty
        self._states: list | None = None

    @classmethod
    def load(cls, path: str | Path) -> "AzgaarMap":
        return cls(FmgMap.load(path))

    # --- écritures : toutes refusées ---------------------------------------------------------
    save = _refuse("save")
    set_options = _refuse("set_options")
    mark_dirty = _refuse("mark_dirty")
    set_raw = _refuse("set_raw")
    set_cells = _refuse("set_cells")
    set_military_types = _refuse("set_military_types")
    set_state_military = _refuse("set_state_military")
    clear_army_svg = _refuse("clear_army_svg")
    sync_svg_label = _refuse("sync_svg_label")
    rename_burg = _refuse("rename_burg")
    rename_state = _refuse("rename_state")

    def _idx(self, key):
        return key

    # --- en-tête et réglages -----------------------------------------------------------------
    @property
    def n_blocks(self) -> int:
        return self.map.block_count

    @property
    def version(self) -> str:
        return self.map.version_text

    @property
    def seed(self) -> str:
        return self.map.header.get("seed", "")

    @property
    def size(self) -> tuple[int, int]:
        return int(self.map.header["width"]), int(self.map.header["height"])

    @property
    def options(self) -> dict:
        """Copie des réglages utiles à l'ancienne API : `year`, `era`, `military` (types d'unités)."""
        cal = entities.calendar(self.map)
        return {
            "year": int(cal.get("year") or 0),
            "era": cal.get("era") or "",
            "eraShort": cal.get("eraShort") or "",
            "military": military.unit_types(self.map),
        }

    @property
    def map_name(self) -> str:
        return entities.map_name(self.map)

    @property
    def population_rate(self) -> float:
        return float(entities.population_scale(self.map))

    @property
    def urbanization(self) -> float:
        return float(entities.urbanization_rate(self.map))

    # --- collections -------------------------------------------------------------------------
    @property
    def notes(self) -> list:
        """Toujours vide : FMG 1.159 range les notes sur les entités (voir `fmg.annotations.notes`)."""
        return []

    @property
    def states(self) -> list:
        """États, avec leurs régiments **en hommes** comme dans l'ancienne lib (copies), et
        `treasury` repris de `economy.treasury`."""
        if self._states is None:
            scale = entities.population_scale(self.map)
            converted = []
            for state in self.map.get("states"):
                if not isinstance(state, dict):
                    converted.append(state)
                    continue
                copy = dict(state)
                copy["military"] = [
                    {**regiment,
                     "a": military.to_troops(regiment.get("a"), scale),
                     "u": {unit: military.to_troops(points, scale) for unit, points in (regiment.get("u") or {}).items()}}
                    for regiment in state.get("military") or []
                ]
                if "economy" in state and "treasury" not in copy:
                    copy["treasury"] = (state["economy"] or {}).get("treasury")
                converted.append(copy)
            self._states = converted
        return self._states

    def _list(self, name: str) -> list:
        return self.map.get(name)

    burgs = property(lambda self: self._list("burgs"))
    cultures = property(lambda self: self._list("cultures"))
    religions = property(lambda self: self._list("religions"))
    provinces = property(lambda self: self._list("provinces"))
    rivers = property(lambda self: self._list("rivers"))
    markers = property(lambda self: self._list("markers"))
    routes = property(lambda self: self._list("routes"))
    zones = property(lambda self: self._list("zones"))
    features = property(lambda self: self._list("features"))
    ice = property(lambda self: self._list("ice"))
    markets = property(lambda self: self._list("markets"))

    @property
    def goods(self) -> list:
        return list(self.map.get("settings").get("goods", []))

    @property
    def rebels(self) -> list:
        return [zone for zone in self.map.get("zones") if zone.get("type") == "Rebels"]

    @property
    def has_economy(self) -> bool:
        """Vrai si l'économie de la carte a été calculée."""
        return economy.is_computed(self.map)

    def cells(self, name: str, as_float: bool = False) -> list:
        return list(self.map.get(_CELL_NAMES.get(name, name)))

    # --- recherches --------------------------------------------------------------------------
    def find_burg(self, name: str) -> dict | None:
        low = name.lower()
        return next((b for b in self.burgs if isinstance(b, dict) and b.get("name", "").lower() == low), None)

    def find_state(self, name: str) -> dict | None:
        low = name.lower()
        return next((s for s in self.states if isinstance(s, dict) and s.get("name", "").lower() == low), None)

    def regiments(self) -> list[dict]:
        """Régiments de tous les états, en hommes, avec `stateName` et `legend` (la note)."""
        result = []
        for state in self.active_states():
            for regiment in state.get("military") or []:
                entry = dict(regiment)
                entry["stateName"] = state.get("name")
                if regiment.get("note"):
                    entry["legend"] = regiment["note"]
                result.append(entry)
        return result

    def real_population(self, points: float) -> int:
        return round(points * self.population_rate)

    def _source_state(self, state: dict) -> dict:
        """L'état d'origine (régiments en points) pour un état de cette couche (en hommes)."""
        return self.map.get("states")[state["i"]]

    # --- analyses ----------------------------------------------------------------------------
    def burgs_by_state(self, include_removed: bool = False) -> dict[int, list]:
        if not include_removed:
            return entities.burgs_by_state(self.map)
        result: dict[int, list] = {}
        for burg in self.burgs:
            if isinstance(burg, dict) and burg.get("i"):
                result.setdefault(burg.get("state") or 0, []).append(burg)
        for items in result.values():
            items.sort(key=lambda burg: -(burg.get("population") or 0))
        return result

    def ports_by_state(self) -> dict[int, list]:
        return analysis.ports_by_state(self.map)

    def market_value_by_state(self) -> dict[int, float]:
        return economy.market_value_by_state(self.map)

    def good_stock_by_state(self) -> dict[int, dict[int, float]]:
        return economy.good_stock_by_state(self.map)

    def trade_flows_by_state(self) -> dict[str, float]:
        return economy.trade_flows_by_state(self.map)

    def industry_index(self) -> dict[int, float]:
        return analysis.industry_index(self.map)

    def active_states(self) -> list[dict]:
        return [s for s in self.states if isinstance(s, dict) and s.get("i") and not s.get("removed")]

    def unit_powers(self) -> dict[str, float]:
        return military.unit_powers(self.map)

    def state_power(self, state: dict, powers: dict | None = None) -> float:
        return military.state_power(self.map, self._source_state(state), powers)

    def state_effectif(self, state: dict) -> int:
        return military.state_troops(self.map, self._source_state(state))

    def state_provinces(self, state: dict) -> list[int]:
        return analysis.state_provinces(self.map, state)

    def dominant_biomes(self, state: dict, top: int = 3) -> list[dict]:
        return analysis.dominant_biomes(self.map, state, top)

    def dominant_cultures(self, state: dict, top: int = 3) -> list[dict]:
        return analysis.dominant_cultures(self.map, state, top)

    def dominant_religions(self, state: dict, top: int = 3) -> list[dict]:
        return analysis.dominant_religions(self.map, state, top)

    def approx_relief(self, state: dict) -> dict | None:
        return analysis.approx_relief(self.map, state)

    def biomes_names(self) -> list[str]:
        return analysis.biome_names(self.map)

    def diplomacy_matrix(self) -> dict[str, str]:
        return analysis.diplomacy_matrix(self.map)

    def current_wars(self) -> list[tuple[int, int]]:
        return analysis.current_wars(self.map)

    def aggression_of(self, state: dict) -> float:
        return analysis.aggression_of(state)

    def stability_of(self, state: dict, at_war: bool = False) -> float:
        return analysis.stability_of(state, at_war)

    def strategic_snapshot(self) -> dict:
        return analysis.strategic_snapshot(self.map)

    def summary(self) -> dict:
        """Résumé court de la carte."""
        m = self.map
        return {
            "nom": self.map_name,
            "version": self.version,
            "blocs": self.n_blocks,
            "taille": list(self.size),
            "etats": len(entities.states(m)),
            "villes": len(entities.burgs(m)),
            "provinces": len(entities.provinces(m)),
            "cultures": len(entities.cultures(m)),
            "religions": len(entities.religions(m)),
            "regiments": len(military.regiments(m)),
            "economieCalculee": self.has_economy,
        }
