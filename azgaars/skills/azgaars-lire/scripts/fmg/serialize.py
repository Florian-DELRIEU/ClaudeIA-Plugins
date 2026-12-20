"""Sérialisation identique à celle de JavaScript.

FMG écrit ses blocs avec `JSON.stringify` et `Array.prototype.join`. Pour qu'un bloc relu puis
réécrit sans modification redonne **exactement les mêmes octets**, la lib doit écrire :

- les nombres comme `String(x)` en JavaScript (`js_number`) ;
- les chaînes comme `JSON.stringify`, y compris les moitiés de caractères UTF-16 isolées,
  que FMG laisse dans certaines notes et qu'il échappe en `\\udxxx` (`dumps_js`) ;
- les clés entières d'un objet dans l'ordre où JavaScript les range (`js_key_order`, `set_key`).

Python diffère de JavaScript sur chacun de ces points, d'où ce module.
"""
from __future__ import annotations

import json
import re
from decimal import Decimal
from json.encoder import encode_basestring as _quote

from . import layout

__all__ = [
    "js_number", "dumps_js", "loads", "csv_parse", "csv_dumps",
    "js_key_order", "set_key", "is_js_ordered",
]

# En Python, un caractère hors du plan de base est UN point de code : tout point de code de
# D800 à DFFF présent dans une chaîne est donc une moitié isolée.
_LONE_SURROGATE = re.compile("[\ud800-\udfff]")
# Clé « indice de tableau » au sens de JavaScript : entier canonique de 0 à 2^32 - 2.
_INDEX_KEY = re.compile(r"0|[1-9][0-9]{0,9}")
_MAX_INDEX = 2**32 - 2


def js_number(x: int | float) -> str:
    """`String(x)` de JavaScript.

    >>> js_number(1.0), js_number(0.00001), js_number(1e-07), js_number(1e21)
    ('1', '0.00001', '1e-7', '1e+21')
    """
    if isinstance(x, bool):
        raise TypeError("un booléen n'est pas un nombre")
    if isinstance(x, int):
        return str(x)
    if x != x or x in (float("inf"), float("-inf")):
        raise ValueError(f"{x!r} n'a pas d'écriture en JSON : FMG ne relirait pas le fichier")
    if x == 0:
        return "0"  # y compris -0.0
    # repr() donne les chiffres les plus courts qui redonnent le même flottant, comme JavaScript.
    # Seule la mise en forme diffère : on la refait selon la règle d'ECMAScript (Number::toString).
    sign, raw_digits, exponent = Decimal(repr(x)).as_tuple()
    digits = "".join(map(str, raw_digits)).rstrip("0")
    exponent += len(raw_digits) - len(digits)
    k = len(digits)
    n = k + exponent  # position de la virgule : valeur = 0.digits × 10^n
    if k <= n <= 21:
        body = digits + "0" * (n - k)
    elif 0 < n <= 21:
        body = digits[:n] + "." + digits[n:]
    elif -6 < n <= 0:
        body = "0." + "0" * (-n) + digits
    else:
        e = n - 1
        mantissa = digits[0] + ("." + digits[1:] if k > 1 else "")
        body = f"{mantissa}e{'+' if e >= 0 else '-'}{abs(e)}"
    return ("-" if sign else "") + body


def _encode(value, out: list[str]) -> None:
    # l'ordre des tests suit la fréquence dans une sauvegarde : nombres, chaînes, objets, tableaux
    if value is None:
        out.append("null")
    elif value is True:
        out.append("true")
    elif value is False:
        out.append("false")
    elif isinstance(value, (int, float)):
        out.append(js_number(value))
    elif isinstance(value, str):
        out.append(_quote(value))
    elif isinstance(value, dict):
        if not value:
            out.append("{}")
            return
        out.append("{")
        first = True
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError(f"clé d'objet non textuelle : {key!r}")
            out.append(_quote(key) + ":" if first else "," + _quote(key) + ":")
            first = False
            _encode(item, out)
        out.append("}")
    elif isinstance(value, (list, tuple)):
        if not value:
            out.append("[]")
            return
        out.append("[")
        first = True
        for item in value:
            if not first:
                out.append(",")
            first = False
            _encode(item, out)
        out.append("]")
    else:
        raise TypeError(f"type non sérialisable : {type(value).__name__}")


def dumps_js(obj) -> str:
    """`JSON.stringify(obj)` de JavaScript : compact, non-ASCII laissé tel quel, moitiés isolées échappées.

    Le résultat s'encode toujours en UTF-8. `NaN` et l'infini lèvent `ValueError`.
    L'ordre des clés est celui du dictionnaire : voir `set_key` pour ajouter une clé à la bonne place.
    """
    out: list[str] = []
    _encode(obj, out)
    text = "".join(out)
    if _LONE_SURROGATE.search(text):
        # hors des chaînes, le JSON est de l'ASCII : une moitié isolée est forcément dans une chaîne
        text = _LONE_SURROGATE.sub(lambda match: "\\u%04x" % ord(match.group()), text)
    return text


def _reject_constant(name: str):
    raise ValueError(f"{name} n'est pas du JSON valide")


def loads(raw: bytes | str):
    """Lit un bloc JSON. Les échappements `\\udxxx` isolés deviennent des moitiés isolées en mémoire."""
    text = raw.decode("utf-8") if isinstance(raw, (bytes, bytearray)) else raw
    return json.loads(text, parse_constant=_reject_constant)


# --- Blocs par cellule -------------------------------------------------------------------------

def csv_parse(raw: bytes | str, dtype: str) -> list[int] | list[int | float]:
    """Valeurs d'un bloc par cellule. Entiers pour les types entiers ; pour `f32`, chaque valeur
    garde sa forme (entier si elle est écrite sans virgule), ce qui permet de la réécrire à l'identique."""
    text = raw.decode("ascii") if isinstance(raw, (bytes, bytearray)) else raw
    if dtype not in layout.DTYPE_RANGES:
        raise ValueError(f"type de tableau inconnu : {dtype!r}")
    if text == "":
        return []
    parts = text.split(",")
    if "_" in text:  # Python lit « 1_000 », JavaScript non (Number donne NaN, soit 0 dans le tableau)
        raise ValueError("valeur illisible pour JavaScript (trait de soulignement)")
    if dtype == "f32":
        return [float(part) if ("." in part or "e" in part) else int(part) for part in parts]
    return [int(part) for part in parts]


def csv_dumps(values, dtype: str) -> str:
    """Écrit un bloc par cellule comme `TypedArray.join(",")`. Refuse une valeur hors de la plage
    du type : FMG la ferait reboucler en silence à la relecture."""
    bounds = layout.DTYPE_RANGES[dtype]
    if bounds is None:
        return ",".join(map(js_number, values))
    low, high = bounds
    for position, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"cellule {position} : {value!r} n'est pas un entier ({dtype})")
        if not low <= value <= high:
            raise ValueError(f"cellule {position} : {value} hors de la plage {low}..{high} du type {dtype}")
    return ",".join(map(str, values))


# --- Ordre des clés ----------------------------------------------------------------------------

def _is_index_key(key: str) -> bool:
    return bool(_INDEX_KEY.fullmatch(key)) and int(key) <= _MAX_INDEX


def js_key_order(keys) -> list[str]:
    """Ordre dans lequel JavaScript énumère ces clés : les clés entières d'abord, en ordre
    croissant, puis les autres dans leur ordre d'insertion.

    >>> js_key_order(["b", "10", "a", "8"])
    ['8', '10', 'b', 'a']
    """
    keys = list(keys)
    indexes = sorted((key for key in keys if _is_index_key(key)), key=int)
    return indexes + [key for key in keys if not _is_index_key(key)]


def is_js_ordered(d: dict) -> bool:
    keys = list(d)
    return keys == js_key_order(keys)


def set_key(d: dict, key: str, value) -> None:
    """`d[key] = value`, en laissant le dictionnaire dans l'ordre où JavaScript l'écrirait.

    Sans cela, une clé entière ajoutée en fin de dictionnaire (un bien dans `market.goods`, un
    état dans `multipliers.state`) sortirait à une place que FMG ne produit jamais.
    """
    if not isinstance(key, str):
        raise TypeError(f"clé d'objet non textuelle : {key!r}")
    existed = key in d
    d[key] = value
    if existed or not _is_index_key(key) or is_js_ordered(d):
        return
    items = {k: d[k] for k in js_key_order(d)}
    d.clear()
    d.update(items)
