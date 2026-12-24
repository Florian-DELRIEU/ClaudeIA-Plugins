"""Interprétation stratégique d'une carte, en lecture seule.

Portage de la couche d'analyse de l'ancien `azgaar_lib`, sur les champs natifs de FMG 1.163 :
les finances viennent de `state.economy`, l'année de `settings.lore.calendar`, les effectifs
sont convertis des points en hommes. Tout est recalculé à chaque appel à partir du fichier :
aucune mémoire, aucune écriture.
"""
from __future__ import annotations

import math

from . import economy, entities, military

__all__ = [
    "state_provinces", "biome_names", "dominant_biomes", "dominant_cultures", "dominant_religions",
    "approx_relief", "diplomacy_matrix", "current_wars", "aggression_of", "stability_of",
    "ports_by_state", "industry_index", "strategic_snapshot",
]


def state_provinces(m, state: dict) -> list[int]:
    """Identifiants des provinces vivantes d'un état."""
    return sorted(p["i"] for p in entities.provinces(m) if p.get("state") == state["i"])


def biome_names(m) -> list[str]:
    """Noms des biomes, rangés par identifiant."""
    biomes = entities.biomes(m)
    names = [""] * (max((b.get("i", 0) for b in biomes), default=-1) + 1)
    for biome in biomes:
        names[biome["i"]] = biome.get("name", f"biome#{biome['i']}")
    return names


def _dominant(m, state: dict, block: str, names: list[str], label: str, top: int) -> list[dict]:
    counts = entities.cell_owner_counts(m, block, within_state=state["i"])
    total = sum(counts.values())
    ranked = sorted(counts.items(), key=lambda item: -item[1])[:top]
    return [{label: names[value] if value < len(names) and names[value] else f"{label}#{value}",
             "cellules": count, "part": round(count / total, 3) if total else 0}
            for value, count in ranked]


def dominant_biomes(m, state: dict, top: int = 3) -> list[dict]:
    """Biomes dominants du territoire d'un état : `[{"biome", "cellules", "part"}]`."""
    return _dominant(m, state, "cell_biome", biome_names(m), "biome", top)


def dominant_cultures(m, state: dict, top: int = 3) -> list[dict]:
    """Cultures dominantes du territoire. Plusieurs parts comparables : tension culturelle latente."""
    names = [c.get("name", "") if isinstance(c, dict) else "" for c in m.get("cultures")]
    return _dominant(m, state, "cell_culture", names, "culture", top)


def dominant_religions(m, state: dict, top: int = 3) -> list[dict]:
    names = [r.get("name", "") if isinstance(r, dict) else "" for r in m.get("religions")]
    return _dominant(m, state, "cell_religion", names, "religion", top)


def approx_relief(m, state: dict) -> dict | None:
    """Relief approché d'un état, échantillonné **sous ses villes** (biaisé vers les zones
    habitées : un indice, pas une carte). None si l'état n'a aucune ville.

    Le fichier ne donne de hauteur que pour les cellules de la grille d'origine. Chaque ville
    est rattachée à sa case de grille par le même calcul que `findGridCell` dans FMG.
    """
    burgs = entities.burgs_by_state(m).get(state["i"], [])
    if not burgs:
        return None
    grid = m.get("grid")
    spacing, cells_x, cells_y = grid["spacing"], grid["cellsX"], grid["cellsY"]
    height, rain, temperature = m.get("grid_h"), m.get("grid_prec"), m.get("grid_temp")
    cells = [
        math.floor(min(burg["y"] / spacing, cells_y - 1)) * cells_x + math.floor(min(burg["x"] / spacing, cells_x - 1))
        for burg in burgs
    ]
    cells = [cell for cell in cells if 0 <= cell < len(height)]
    if not cells:
        return None

    def mean(values) -> float:
        return round(sum(values[cell] for cell in cells) / len(cells), 1)

    return {
        "altitude": mean(height),
        "precipitations": mean(rain),
        "temperature": mean(temperature),
        "villesEchantillonnees": len(cells),
        "avertissement": "estimation via les villes uniquement, pas une couverture du territoire entier",
    }


def diplomacy_matrix(m) -> dict[str, str]:
    """`{"i-j" (i<j): relation de i envers j}`, lue dans `states[].diplomacy`."""
    states = entities.states(m)
    result = {}
    for state in states:
        relations = state.get("diplomacy") or []
        for other in states:
            if other["i"] > state["i"]:
                result[f"{state['i']}-{other['i']}"] = relations[other["i"]] if other["i"] < len(relations) else "Unknown"
    return result


def current_wars(m) -> list[tuple[int, int]]:
    """Paires d'états en guerre d'après la diplomatie actuelle (`Enemy` dans un sens ou l'autre)."""
    states = {state["i"]: state for state in entities.states(m)}
    wars = []
    for state in states.values():
        relations = state.get("diplomacy") or []
        for other, status in enumerate(relations):
            if other not in states or other <= state["i"]:
                continue
            back = states[other].get("diplomacy") or []
            if status == "Enemy" or (state["i"] < len(back) and back[state["i"]] == "Enemy"):
                wars.append((state["i"], other))
    return wars


def aggression_of(state: dict) -> float:
    """Posture agressive synthétique de 0,1 à 1,6, tirée de `expansionism`, `alert` et `type`."""
    expansion = float(state.get("expansionism", 1))
    alert = float(state.get("alert", 0.5))
    bonus = 0.25 if state.get("type") == "Nomadic" else 0
    return round(max(0.1, min(1.6, expansion / 3 + alert / 4 + bonus)), 2)


def stability_of(state: dict, at_war: bool = False) -> float:
    """Stabilité synthétique de 0,05 à 1, tirée de l'alerte et du fait d'être en guerre."""
    alert = float(state.get("alert", 0.5))
    base = 0.65 - 0.12 * max(0, alert - 1) - (0.15 if at_war else 0)
    return round(max(0.05, min(1.0, base)), 2)


def ports_by_state(m) -> dict[int, list[dict]]:
    return {state: [burg for burg in burgs if burg.get("port")]
            for state, burgs in entities.burgs_by_state(m).items() if any(burg.get("port") for burg in burgs)}


def industry_index(m) -> dict[int, float]:
    """Indice industriel de 0 à 1 par état : 60 % valeur des stocks de ses marchés (0 si
    l'économie n'est pas calculée), 40 % population urbaine, chacun rapporté au maximum."""
    market = economy.market_value_by_state(m)
    states = entities.states(m)
    top_market = max((market.get(s["i"], 0) for s in states), default=0) or 1
    top_urban = max((s.get("urban", 0) for s in states), default=0) or 1
    return {s["i"]: 0.6 * market.get(s["i"], 0) / top_market + 0.4 * s.get("urban", 0) / top_urban for s in states}


def strategic_snapshot(m) -> dict:
    """Photographie du monde, purement lue : par état, population, forces, industrie, finances,
    ports, provinces, biomes, cultures et religions dominants, capitale, guerres en cours.

    Les clés historiques sont conservées pour `/jdr-worlds`. Ajouts de la 1.157 : `finances`
    (recettes, dépenses, taux) et `economieCalculee`.
    """
    computed = economy.is_computed(m)
    powers = military.unit_powers(m)
    industry = industry_index(m)
    ports = ports_by_state(m)
    states = entities.states(m)
    wars = current_wars(m)
    at_war_with: dict[int, list[int]] = {}
    for a, b in wars:
        at_war_with.setdefault(a, []).append(b)
        at_war_with.setdefault(b, []).append(a)
    cal = entities.calendar(m)
    all_states = m.get("states")

    snapshot = {
        "year": int(cal.get("year") or 0),
        "era": cal.get("era") or "",
        "n_blocs": m.block_count,
        "has_economy": computed,
        "economieCalculee": computed,
        "states": {},
    }
    for state in states:
        identifier = state["i"]
        finance = state.get("economy") or {}
        capital = entities.capital_of(m, state)
        snapshot["states"][str(identifier)] = {
            "nom": state.get("name"),
            "population": entities.state_inhabitants(m, state),
            "puissanceMilitaire": round(military.state_power(m, state, powers)),
            "effectifTotal": military.state_troops(m, state),
            "nbRegiments": len(state.get("military") or []),
            "industrie": round(industry.get(identifier, 0), 3),
            "alerte": state.get("alert", 0),
            "agressivite": aggression_of(state),
            "stabilite": stability_of(state, identifier in at_war_with),
            "tresor": finance.get("treasury") if computed else None,
            "finances": {
                "recettes": finance.get("collected"),
                "depenses": finance.get("spent"),
                "taxeVentes": finance.get("salesTax"),
                "capitation": finance.get("pollTax"),
            } if computed else None,
            "ports": len(ports.get(identifier, [])),
            "provinces": state_provinces(m, state),
            "biomesDominants": dominant_biomes(m, state),
            "culturesDominantes": dominant_cultures(m, state),
            "religionsDominantes": dominant_religions(m, state),
            "reliefApprox": approx_relief(m, state),
            "capitale": capital.get("name") if capital else None,
            "enGuerreAvec": at_war_with.get(identifier, []),
        }
    snapshot["guerres"] = [{"a": a, "b": b, "aNom": all_states[a].get("name"), "bNom": all_states[b].get("name")}
                           for a, b in wars]
    snapshot["diplomatie"] = diplomacy_matrix(m)
    return snapshot
