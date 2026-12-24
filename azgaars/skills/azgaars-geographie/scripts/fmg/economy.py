"""Lecture du modèle économique.

L'économie de FMG est la photographie d'une journée type. Elle n'est recalculée que sur
demande (Tools → Regenerate → Economy) : une carte peut donc porter des valeurs périmées, ou
aucune valeur du tout (`is_computed`). Le plugin ne recalcule jamais rien (décision D7) : il
lit, il édite les **entrées**, et il prévient qu'il faut régénérer.
"""
from __future__ import annotations

import copy
import math
import re
from typing import NamedTuple

from .climate_data import KOPPEN_CODES, KOPPEN_GROUPS
from .entities import living
from .fmg_rules import (CULTURE_TYPES, EditError, js_round, parse_tags, require_color, require_name, require_plain_text,
                        require_one_of, rn)

__all__ = [
    "INPUT_FIELDS", "OUTPUT_FIELDS", "DEAL_KINDS", "Deal", "is_computed", "goods", "deals",
    "markets", "market_state", "state_finance", "market_value_by_state", "good_stock_by_state",
    "trade_flows_by_state",
    # édition (E15)
    "EXPENSES", "DEMAND_PRIORITY", "DISTRIBUTION_METHODS", "set_taxes", "set_corruption", "set_budget",
    "set_market_fee", "set_tariffs", "rename_good", "set_good_icon", "recolor_good", "set_good_price",
    "set_good_carriage", "set_good_development", "set_good_unit", "set_good_tags", "set_good_production",
    "check_distribution", "next_good_id", "add_good", "add_deposit", "remove_deposit", "rename_market",
    "recolor_market",
]

# Ce que l'utilisateur règle (éditable) et ce que FMG calcule (jamais édité).
INPUT_FIELDS = {
    "states": ("economy.salesTax", "economy.pollTax", "economy.marketFee", "economy.adjustments",
               "economy.budget", "economy.tariffs"),
    "burgs": ("adjustments",),
    "markets": ("centerBurgId", "color", "name"),
    "settings": ("goods",),
    "cell_good": ("gisements",),
}
OUTPUT_FIELDS = {
    "states": ("economy.collected", "economy.spent", "economy.pocketed", "economy.treasury"),
    "burgs": ("product", "production", "treasury", "pollTaxPaid"),
    "markets": ("goods", "feePaid", "rural"),
    "blocs": ("deals", "cell_market", "cell_prosperity"),
}

# src/model/economy/deals.ts : nature d'un échange entre une ville et un marché
DEAL_KINDS = {0: "sale", 1: "input", 2: "demand", 3: "kept", 4: "order"}
DEAL_KIND_LABELS = {0: "vente", 1: "intrant", 2: "demande", 3: "conservé", 4: "commande d'état"}


class Deal(NamedTuple):
    """Un échange du bloc 43 (`src/types/economy.ts`). Prix et transport par unité ; taxe et
    tarif en total."""
    burg: int
    market: int
    good: int
    kind: int
    units: float
    price: float
    tax: float
    tariff: float
    carriage: float

    @property
    def value(self) -> float:
        return self.units * self.price


def is_computed(m) -> bool:
    """Vrai si la production a été calculée au moins une fois. Sinon les valeurs économiques
    sont **absentes** : ne pas les lire comme des zéros."""
    return any("product" in burg for burg in living(m.get("burgs")))


def goods(m) -> dict[int, dict]:
    """`{identifiant: définition}` des biens (`settings.goods`)."""
    return {good["i"]: good for good in m.get("settings").get("goods", [])}


def markets(m) -> list[dict]:
    return list(m.get("markets"))


def deals(m) -> list[Deal]:
    return [Deal(*deal) for deal in m.get("deals")]


def market_state(m) -> dict[int, int]:
    """`{marché: état de sa ville centre}`."""
    items = m.get("burgs")
    result = {}
    for market in m.get("markets"):
        center = market.get("centerBurgId")
        burg = items[center] if isinstance(center, int) and 0 <= center < len(items) else None
        result[market["i"]] = (burg.get("state") or 0) if isinstance(burg, dict) else 0
    return result


def state_finance(state: dict) -> dict:
    """Les finances d'un état, entrées et sorties séparées."""
    economy = state.get("economy") or {}
    return {
        "inputs": {key: economy.get(key) for key in ("salesTax", "pollTax", "marketFee", "adjustments", "budget", "tariffs")},
        "outputs": {key: economy.get(key) for key in ("collected", "spent", "pocketed", "treasury")},
    }


def market_value_by_state(m) -> dict[int, float]:
    """Valeur des stocks par état : stock × valeur de base du bien, sur les marchés dont la
    ville centre est dans l'état. Vide si l'économie n'est pas calculée."""
    if not is_computed(m):
        return {}
    values = {identifier: good.get("value", 1) for identifier, good in goods(m).items()}
    owner = market_state(m)
    result: dict[int, float] = {}
    for market in m.get("markets"):
        total = sum(float(entry.get("stock", 0)) * values.get(int(good), 1)
                    for good, entry in (market.get("goods") or {}).items())
        state = owner[market["i"]]
        result[state] = result.get(state, 0) + total
    return result


def good_stock_by_state(m) -> dict[int, dict[int, float]]:
    """`{état: {bien: stock total}}` sur les marchés de l'état. Vide si l'économie n'est pas calculée."""
    if not is_computed(m):
        return {}
    owner = market_state(m)
    result: dict[int, dict[int, float]] = {}
    for market in m.get("markets"):
        bucket = result.setdefault(owner[market["i"]], {})
        for good, entry in (market.get("goods") or {}).items():
            bucket[int(good)] = bucket.get(int(good), 0) + float(entry.get("stock", 0))
    return result


def trade_flows_by_state(m) -> dict[str, float]:
    """`{"i-j" (i<j): valeur échangée}` entre deux états : les échanges d'une ville avec un
    marché dont la ville centre est dans un autre état (unités × prix). Les biens conservés
    ne comptent pas. Vide si l'économie n'est pas calculée."""
    if not is_computed(m):
        return {}
    items = m.get("burgs")
    owner = market_state(m)
    flows: dict[str, float] = {}
    for burg, market, _good, kind, units, price, *_ in m.get("deals"):
        if kind == 3:
            continue
        seller = items[burg].get("state") or 0 if 0 <= burg < len(items) and isinstance(items[burg], dict) else 0
        buyer = owner.get(market, 0)
        if not seller or not buyer or seller == buyer:
            continue
        key = f"{min(seller, buyer)}-{max(seller, buyer)}"
        flows[key] = flows.get(key, 0) + units * price
    return flows


# =============================================================================================
# Édition des entrées (E15). Chaque fonction cite la fonction FMG qu'elle porte (D20). Toute
# écriture ici rend l'économie périmée : `save()` rend l'avertissement « Économie à régénérer ».
# =============================================================================================

EXPENSES = ("court", "administration", "infrastructure", "military")  # data/expenses.ts:2
DEMAND_PRIORITY = ("food", "utilities", "construction", "military", "luxury")  # economy/demand.ts:5
# goods-generator.ts:147 (getMethods) : les seules fonctions qu'une distribution peut appeler
DISTRIBUTION_METHODS = ("random", "nth", "minPop", "maxPop", "minHabitability", "habitability", "elevation", "koppen",
                        "minHeight", "maxHeight", "minTemp", "maxTemp", "minPrec", "maxPrec", "shore", "type",
                        "river")  # koppen (au lieu de biome), minPrec, maxPrec : 1.163
_HATCH_FILL = re.compile(r"^url\(#(hatch\d+)(?:-([\da-f]{6}))?(?:-s([5-9]\d|1\d\d|200))?\)$")  # color-utils.ts:36
_DISTRIBUTION_TOKEN = re.compile(r"""[ \t]*(?:(?P<name>[A-Za-z_][A-Za-z0-9_]*)|(?P<number>-?[0-9]+(?:\.[0-9]+)?)|(?P<string>"[A-Za-z_ -]*"|'[A-Za-z_ -]*')|(?P<op>&&|\|\||!|\(|\)|,))""")


def _number(value, label: str, low: float = 0, high: float = math.inf) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
        bound = f"de {low:g} à {high:g}" if math.isfinite(high) else "positif ou nul"
        raise EditError(f"{label} doit être un nombre {bound}.")
    return value


def _ruled_finance(m, state_id: int) -> dict:
    """État vivant qui n'est pas les terres neutres (`States.ruled`), et son économie."""
    states = m.get("states")
    state = states[state_id] if isinstance(state_id, int) and 0 < state_id < len(states) else None
    if not isinstance(state, dict) or state.get("removed"):
        raise EditError(f"L'état n°{state_id} n'existe pas (les terres neutres n'ont pas de gouvernement).")
    economy = state.get("economy")
    if not isinstance(economy, dict):
        raise EditError(f"L'état n°{state_id} n'a pas de données économiques : régénère l'économie dans FMG.")
    return economy


def _budget(m, state_id: int) -> dict:
    budget = _ruled_finance(m, state_id).get("budget")
    if not isinstance(budget, dict):
        raise EditError(f"L'état n°{state_id} n'a pas de budget : régénère l'économie dans FMG.")
    return budget


def set_taxes(m, state_id: int, sales_tax: float, poll_tax: float) -> None:
    """`States.setTaxes` (`states-generator.ts:1475`) : taxe sur les ventes de 0 à 1, capitation ≥ 0,
    arrondies au dix-millième."""
    _number(sales_tax, "La taxe sur les ventes", 0, 1)
    _number(poll_tax, "La capitation")
    m.mark_dirty("states")
    economy = _ruled_finance(m, state_id)
    economy["salesTax"] = rn(sales_tax, 4)
    economy["pollTax"] = rn(poll_tax, 4)


def set_corruption(m, state_id: int, percent: float) -> None:
    """`States.setCorruption` (`:1486`) : part de chaque dépense détournée, de 0 à 100, arrondie."""
    _number(percent, "La corruption", 0, 100)
    m.mark_dirty("states")
    _budget(m, state_id)["corruption"] = int(js_round(percent))


def set_budget(m, state_id: int, expenses: dict) -> None:
    """`States.setBudget` (`:1494`) : dépenses en pourcentage entier des taxes (cour, administration,
    infrastructure, armée), de 0 à 100 chacune ; plus de 100 au total endette le trésor."""
    if not isinstance(expenses, dict):
        raise EditError("Le budget est un objet {dépense: pourcentage}.")
    for expense, percent in expenses.items():
        require_one_of(expense, EXPENSES, "La dépense")
        _number(percent, f"La dépense {expense}", 0, 100)
    m.mark_dirty("states")
    budget = _budget(m, state_id)
    for expense, percent in expenses.items():
        budget[expense] = int(js_round(percent))


def set_market_fee(m, state_id: int, fee: float) -> None:
    """`States.setMarketFee` (`:1505`) : licence par jour et par marché centré dans l'état, arrondie."""
    _number(fee, "La licence de marché")
    m.mark_dirty("states")
    _ruled_finance(m, state_id)["marketFee"] = int(js_round(fee))


def set_tariffs(m, state_id: int, tariffs: list) -> None:
    """`States.setTariffs` (`:1513`) : règles `{states: "all" | [ids], goods: "all" | [ids], rate:
    0 à 10 | "embargo"}`. Comme FMG, les états et biens inconnus sont retirés en silence, et une
    règle qui n'en garde aucun est abandonnée."""
    if not isinstance(tariffs, list):
        raise EditError("Les tarifs sont une liste de règles.")
    states = m.get("states")
    valid_states = {s["i"] for s in living(states) if s["i"] != state_id}
    goods_list = m.get("settings").get("goods") or []
    has_goods = bool(goods_list)
    valid_goods = {g.get("i") for g in goods_list if isinstance(g, dict) and g.get("i") is not None}

    def ints(values) -> list:
        # Number.isInteger : 2.0 est un entier en JavaScript
        return [int(v) for v in values if not isinstance(v, bool) and (isinstance(v, int) or (
            isinstance(v, float) and v.is_integer()))]

    normalized = []
    for rule in tariffs:
        if not isinstance(rule, dict):
            raise EditError("Chaque règle de tarif est un objet.")
        if rule.get("states") == "all":
            rule_states = "all"
        elif isinstance(rule.get("states"), list):
            rule_states = list(dict.fromkeys(v for v in ints(rule["states"]) if v in valid_states))
            if not rule_states:
                continue
        else:
            raise EditError('Les états d\'une règle valent "all" ou une liste de numéros d\'états.')
        if rule.get("goods") == "all":
            rule_goods = "all"
        elif isinstance(rule.get("goods"), list):
            rule_goods = list(dict.fromkeys(v for v in ints(rule["goods"]) if v >= 0 and (not has_goods or v in valid_goods)))
            if not rule_goods:
                continue
        else:
            raise EditError('Les biens d\'une règle valent "all" ou une liste de numéros de biens.')
        rate = rule.get("rate")
        if rate != "embargo":
            if isinstance(rate, bool) or not isinstance(rate, (int, float)) or not math.isfinite(rate) or not 0 <= rate <= 10:
                raise EditError('Le taux d\'une règle vaut "embargo" ou un nombre de 0 à 10.')
            rate = rn(rate, 4)
        normalized.append({"states": rule_states, "goods": rule_goods, "rate": rate})
    m.mark_dirty("states")
    _ruled_finance(m, state_id)["tariffs"] = normalized


# --- Biens (goods-generator.ts) ------------------------------------------------------------------

def _good(m, good_id: int) -> dict:
    """`Goods.edit` : le bien de ce numéro."""
    found = next((g for g in m.get("settings").get("goods") or [] if isinstance(g, dict) and g.get("i") == good_id), None)
    if found is None:
        raise EditError(f"Le bien n°{good_id} n'existe pas.")
    return found


def rename_good(m, good_id: int, name: str) -> None:
    """`Goods.rename` (`:184`)."""
    value = require_name(name)
    m.mark_dirty("settings")
    _good(m, good_id)["name"] = value


def set_good_icon(m, good_id: int, icon: str) -> None:
    """`Goods.setIcon` (`:189`)."""
    from .annotations import icon_reference

    value = icon_reference(icon)
    m.mark_dirty("settings")
    _good(m, good_id)["icon"] = value


def recolor_good(m, good_id: int, color: str) -> None:
    """`Goods.recolor` (`:194`)."""
    value = require_color(color)
    m.mark_dirty("settings")
    _good(m, good_id)["color"] = value


def set_good_price(m, good_id: int, value: float) -> None:
    """`Goods.setPrice` (`:199`) : valeur de base par unité, ≥ 0."""
    _number(value, "La valeur")
    m.mark_dirty("settings")
    _good(m, good_id)["value"] = value


def set_good_carriage(m, good_id: int, carriage: float) -> None:
    """`Goods.setCarriage` (`:206`) : prix du transport d'une unité sur un dixième de la diagonale."""
    _number(carriage, "Le prix du transport")
    m.mark_dirty("settings")
    _good(m, good_id)["carriage"] = carriage


def set_good_development(m, good_id: int, development: int) -> None:
    """`Goods.setDevelopment` (`:213`) : développement minimal pour produire, entier de 0 à 100 ;
    0 retire la condition."""
    if isinstance(development, bool) or not isinstance(development, int) or not 0 <= development <= 100:
        raise EditError("Le développement doit être un nombre entier de 0 à 100.")
    m.mark_dirty("settings")
    good = _good(m, good_id)
    if development:
        good["development"] = development
    else:
        good.pop("development", None)


def set_good_unit(m, good_id: int, unit: str) -> None:
    """`Goods.setUnit` (`:225`) : unité de compte (« barrel ») ; vide pour aucune."""
    if not isinstance(unit, str):
        raise EditError("L'unité doit être un texte.")
    value = require_plain_text(unit.strip(), "L'unité")
    m.mark_dirty("settings")
    _good(m, good_id)["unit"] = value


def set_good_tags(m, good_id: int, tags: list) -> None:
    """`Goods.setTags` (`:231`) : liste de mots."""
    if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
        raise EditError("Les tags d'un bien sont une liste de mots.")
    m.mark_dirty("settings")
    _good(m, good_id)["tags"] = parse_tags(tags)


_NO_BIOME = ("Depuis FMG 1.163.0, un bien suit les climats de Köppen, plus les biomes : écris koppenOutput "
             "({\"Cfb\": 0.05}) et le multiplicateur koppen.")


def _check_production(m, rules: dict, own_id: int | None) -> dict:
    """Validations de `Goods.setProduction` (`:250`)."""
    if not isinstance(rules, dict):
        raise EditError("Les règles de production sont un objet.")
    known = {g.get("i") for g in m.get("settings").get("goods") or [] if isinstance(g, dict)}
    if own_id is not None:
        known.add(own_id)

    def record(value, label: str, key_ok) -> None:
        if not isinstance(value, dict):
            raise EditError(f"{label} doit être un objet.")
        for key, amount in value.items():
            if not key_ok(str(key)):
                raise EditError(f"{label} cite une clé inconnue : {key}.")
            _number(amount, f"{label} {key}")

    def is_id(key: str) -> bool:
        return bool(re.fullmatch(r"\d+", key))

    def is_koppen(key: str) -> bool:
        return key in KOPPEN_CODES

    for key, value in rules.items():
        if value is None:
            continue
        if key == "deposits":
            if not isinstance(value, list) or len(value) != 2:
                raise EditError("Les gisements sont un intervalle [min, max].")
            _number(value[0], "Le minimum de gisements")
            _number(value[1], "Le maximum de gisements")
            if value[0] > value[1]:
                raise EditError("Le minimum de gisements ne doit pas dépasser le maximum.")
        elif key == "depositYield":
            _number(value, "Le rendement des gisements")  # 1.158.0 : multiplicateur de chaque gisement, absent = 1
        elif key == "clustering":
            # 1.159.0 : chance qu'un gisement tombe à côté du précédent du même bien ; absent = 0.5
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 1:
                raise EditError("Le regroupement des gisements (clustering) est un nombre de 0 à 1.")
        elif key == "recipes":
            if not isinstance(value, list):
                raise EditError("Les recettes sont une liste de {bien: quantité}.")
            for recipe in value:
                record(recipe, "Une recette", lambda k: is_id(k) and int(k) in known)
                if not recipe:
                    raise EditError("Chaque recette a au moins un ingrédient.")
                if any(not amount for amount in recipe.values()):
                    raise EditError("Les quantités d'une recette sont positives.")
        elif key == "koppenOutput":
            record(value, "La production par climat (Köppen)", is_koppen)
        elif key == "biomeOutput":
            raise EditError(_NO_BIOME)
        elif key == "demandCoverage":
            record(value, "La couverture des besoins", lambda k: k in DEMAND_PRIORITY)
        elif key == "multipliers":
            if not isinstance(value, dict):
                raise EditError("Les multiplicateurs sont un objet.")
            dimensions = {"cultureType": lambda k: k in CULTURE_TYPES, "culture": is_id, "state": is_id,
                          "religion": is_id, "koppen": is_koppen, "zone": is_id}
            for dimension, factors in value.items():
                if dimension == "biome":
                    raise EditError(_NO_BIOME)
                if dimension not in dimensions:
                    raise EditError(f"Multiplicateur inconnu : {dimension} ; connus : {', '.join(dimensions)}.")
                record(factors, f"Le multiplicateur {dimension}", dimensions[dimension])
        else:
            raise EditError(f"Règle de production inconnue : {key} ; connues : deposits, depositYield, clustering, "
                            "recipes, koppenOutput, multipliers, demandCoverage.")
    return rules


def set_good_production(m, good_id: int, rules: dict) -> None:
    """`Goods.setProduction` (`:254`) : gisements, rendement des gisements (`depositYield`, FMG 1.158),
    regroupement des gisements (`clustering`, de 0 à 1, FMG 1.159), recettes, production par climat
    de Köppen (`koppenOutput`, FMG 1.163), multiplicateurs, couverture des besoins ; une clé à `None` est retirée."""
    _check_production(m, rules, good_id)
    m.mark_dirty("settings")
    good = _good(m, good_id)
    for key, value in rules.items():
        if value is None:
            good.pop(key, None)
        else:
            good[key] = copy.deepcopy(value)


def _distribution_tokens(text: str) -> list[tuple[str, str]]:
    tokens, position = [], 0
    while position < len(text):
        if text[position] in " \t":
            position += 1
            continue
        match = _DISTRIBUTION_TOKEN.match(text, position)
        if not match or match.end() == position:
            raise EditError(f"Distribution refusée à « {text[position:position + 15]} » : seules les fonctions "
                            f"{', '.join(DISTRIBUTION_METHODS)}, des nombres, des textes entre guillemets et "
                            "&& || ! ( ) , sont permis (chiffres et espaces ordinaires seulement).")
        kind = match.lastgroup
        tokens.append((kind, match.group(kind)))
        position = match.end()
    return tokens


def check_distribution(code: str) -> str:
    """Une distribution de gisements est du code que FMG exécute (`new Function`) : la lib n'accepte
    que la grammaire des distributions de FMG, analysée en entier :

        expression := terme (("&&" | "||") terme)*
        terme      := "!"* (appel | "(" expression ")")
        appel      := fonction "(" [argument ("," argument)*] ")"
        argument   := nombre | texte entre guillemets

    où `fonction` est l'une de `getMethods` (`goods-generator.ts:147`). Chiffres et blancs ASCII
    seulement. Une expression toujours vraie (« 5 ») ou mal formée (« river() river() ») est
    refusée : FMG lèverait une erreur au milieu d'une régénération des gisements.
    """
    if not isinstance(code, str) or not code.strip():
        raise EditError("La distribution est une expression non vide, comme « koppen(\"Cfb\", \"D\") && random(30) ».")
    tokens = _distribution_tokens(code)
    position = 0

    def peek(kind: str | None = None, value: str | None = None) -> bool:
        if position >= len(tokens):
            return False
        token_kind, token_value = tokens[position]
        return (kind is None or token_kind == kind) and (value is None or token_value == value)

    def fail(what: str):
        found = tokens[position][1] if position < len(tokens) else "la fin"
        raise EditError(f"Distribution mal formée : {what} attendu avant « {found} ».")

    def take(kind: str, value: str | None = None) -> str:
        nonlocal position
        if not peek(kind, value):
            fail(value or {"name": "une fonction", "op": "un opérateur"}.get(kind, kind))
        position += 1
        return tokens[position - 1][1]

    def expression() -> None:
        term()
        while peek("op", "&&") or peek("op", "||"):
            take("op")
            term()

    def term() -> None:
        nonlocal position
        while peek("op", "!"):
            position += 1
        if peek("op", "("):
            take("op", "(")
            expression()
            take("op", ")")
            return
        if not peek("name"):
            fail("une fonction (koppen(…), random(…)…) ou une parenthèse")
        name = take("name")
        if name == "biome":
            raise EditError(_NO_BIOME + " Dans une distribution : koppen(\"Cfb\", \"D\").")
        if name not in DISTRIBUTION_METHODS:
            raise EditError(f"Fonction de distribution inconnue : {name}.")
        take("op", "(")
        first = position
        if not peek("op", ")"):
            argument()
            while peek("op", ","):
                take("op", ",")
                argument()
        if name == "koppen":  # une classe (« Cfb ») ou un groupe (« C », « BW »), entre guillemets
            for kind, value in tokens[first:position]:
                if kind != "op" and not (kind == "string" and value[1:-1] in KOPPEN_CODES + KOPPEN_GROUPS):
                    raise EditError(f"koppen({value}) : écris une classe ou un groupe de Köppen entre guillemets, "
                                    "comme \"Cfb\", \"BW\" ou \"D\".")
        take("op", ")")

    def argument() -> None:
        nonlocal position
        if peek("number") or peek("string"):
            position += 1
        else:
            fail("un nombre ou un texte entre guillemets")

    expression()
    if position != len(tokens):
        fail("la fin de l'expression")
    return code


_GOOD_ORDER = ("i", "name", "tags", "icon", "color", "value", "carriage", "development", "deposits", "depositYield",
               "clustering", "unit",
               "demandCoverage", "multipliers", "distribution", "koppenOutput", "recipes")


def next_good_id(m) -> int:
    """Numéro d'un nouveau bien, comme l'éditeur des biens (`good-editor.ts`, getNextId) : à partir
    du dernier bien, le premier numéro qu'aucun bien ni aucun type d'unité n'emploie."""
    goods_list = m.get("settings").get("goods") or []
    used = {g.get("i") for g in goods_list if isinstance(g, dict)}
    equipping = {good for unit in (m.get("settings").get("military") or {}).get("units", []) for good in unit.get("goods", [])}
    next_id = goods_list[-1].get("i", 1) if goods_list else 1
    while next_id in used or next_id in equipping:
        next_id += 1
    return next_id


def add_good(m, definition: dict) -> int:
    """Ajoute un bien comme l'éditeur des biens de FMG (`good-editor.ts`, création). Rend son numéro.

    Champs : name, tags, icon, color, value, carriage, development, deposits, depositYield (gardé
    seulement s'il y a une distribution et qu'il diffère de 1, comme l'éditeur), clustering (gardé
    seulement s'il y a une distribution et qu'il diffère de 0.5), unit, demandCoverage,
    multipliers, distribution, koppenOutput, recipes. Les gisements ne sont pas placés au hasard
    comme dans FMG : on les pose avec `add_deposit`.
    """
    from .annotations import icon_reference

    if not isinstance(definition, dict):
        raise EditError("Un bien est un objet {name, icon, color, value, carriage…}.")
    if "biomeOutput" in definition:
        raise EditError(_NO_BIOME)
    unknown = set(definition) - set(_GOOD_ORDER)
    if unknown:
        raise EditError(f"Champs inconnus pour un bien : {', '.join(sorted(unknown))}.")
    identifier = next_good_id(m)
    if "i" in definition and definition["i"] != identifier:
        raise EditError(f"Le nouveau bien prend le numéro {identifier}, pas {definition['i']}.")
    for field in ("name", "icon", "color", "value"):
        if field not in definition:
            raise EditError(f"Champ manquant pour un bien : {field}.")
    good = {"i": identifier, "name": require_name(definition["name"]),
            "tags": parse_tags(definition.get("tags") or []), "icon": icon_reference(definition["icon"]),
            "color": require_color(definition["color"]), "value": _number(definition["value"], "La valeur"),
            "carriage": _number(definition.get("carriage", rn(definition["value"] / 10, 1)), "Le prix du transport")}
    development = definition.get("development")
    if development:
        if isinstance(development, bool) or not isinstance(development, int) or not 0 <= development <= 100:
            raise EditError("Le développement doit être un nombre entier de 0 à 100.")
        good["development"] = development
    production = {key: definition[key] for key in ("deposits", "depositYield", "clustering", "demandCoverage", "multipliers",
                                                   "koppenOutput", "recipes")
                  if definition.get(key) is not None}
    _check_production(m, production, identifier)
    distribution = definition.get("distribution")
    if distribution:
        check_distribution(distribution)
    if "deposits" in production and distribution:
        good["deposits"] = copy.deepcopy(production["deposits"])
    if distribution and production.get("depositYield") not in (None, 1):
        good["depositYield"] = production["depositYield"]  # good-editor.ts : absent quand il vaut 1
    if distribution and production.get("clustering") not in (None, 0.5):
        good["clustering"] = production["clustering"]  # good-editor.ts:209 : absent quand il vaut DEFAULT_CLUSTERING
    unit = definition.get("unit", "")
    if not isinstance(unit, str):
        raise EditError("L'unité doit être un texte.")
    good["unit"] = require_plain_text(unit.strip(), "L'unité")
    good["demandCoverage"] = copy.deepcopy(definition.get("demandCoverage") or {})
    if definition.get("multipliers"):
        good["multipliers"] = copy.deepcopy(definition["multipliers"])
    if distribution:
        good["distribution"] = distribution
    if definition.get("koppenOutput"):
        good["koppenOutput"] = copy.deepcopy(definition["koppenOutput"])
    if definition.get("recipes"):
        good["recipes"] = copy.deepcopy(definition["recipes"])
    m.mark_dirty("settings")
    m.get("settings").setdefault("goods", []).append(good)
    return identifier


def add_deposit(m, good_id: int, cell: int) -> None:
    """Pose un gisement d'un bien existant sur une cellule libre (bloc 40), comme le placement de
    FMG ou l'éditeur des biens. La cellule est un numéro : un gisement n'a pas de position."""
    _good(m, good_id)
    m.mark_dirty("cell_good")
    cells = m.get("cell_good")
    if isinstance(cell, bool) or not isinstance(cell, int) or not 0 <= cell < len(cells):
        raise EditError(f"La cellule {cell} n'existe pas (0 à {len(cells) - 1}).")
    if cells[cell]:
        raise EditError(f"La cellule {cell} porte déjà un gisement du bien n°{cells[cell]}.")
    cells[cell] = good_id


def remove_deposit(m, cell: int) -> None:
    """Retire le gisement d'une cellule (bloc 40)."""
    m.mark_dirty("cell_good")
    cells = m.get("cell_good")
    if isinstance(cell, bool) or not isinstance(cell, int) or not 0 <= cell < len(cells) or not cells[cell]:
        raise EditError(f"La cellule {cell} ne porte pas de gisement.")
    cells[cell] = 0


# --- Marchés (markets-generator.ts) -------------------------------------------------------------

def _market(m, market_id: int) -> dict:
    found = next((market for market in m.get("markets") if market.get("i") == market_id), None)
    if found is None:
        raise EditError(f"Le marché n°{market_id} n'existe pas.")
    return found


def rename_market(m, market_id: int, name: str) -> None:
    """`Markets.rename` (`markets-generator.ts:275`) : vide → reprend le nom de sa ville centre."""
    if not isinstance(name, str):
        raise EditError("Le nom doit être un texte.")
    value = require_plain_text(name.strip(), "Le nom")
    m.mark_dirty("markets")
    market = _market(m, market_id)
    if value:
        market["name"] = value
    else:
        market.pop("name", None)


def recolor_market(m, market_id: int, color: str) -> None:
    """`Markets.recolor` (`:283`) : couleur HEX, ou hachure `url(#hatchN…)`."""
    value = color if isinstance(color, str) and _HATCH_FILL.match(color) else require_color(color)
    m.mark_dirty("markets")
    _market(m, market_id)["color"] = value
