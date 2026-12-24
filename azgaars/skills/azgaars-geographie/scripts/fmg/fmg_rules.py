"""Portages des petites règles de FMG dont dépendent les éditions (D20).

Chaque fonction cite sa source au commit épinglé. Les messages d'erreur sont en français ;
le comportement suit celui de FMG, sauf mention contraire.
"""
from __future__ import annotations

import math
import re
import unicodedata
from html.parser import HTMLParser

__all__ = [
    "EditError", "js_round", "rn", "js_truthy", "require_name", "require_plain_text", "require_color", "require_one_of",
    "require_adjustments", "require_number_range", "parse_tags", "is_safe_html", "escape_html",
    "replace_whole_word", "get_adjective", "trim_vowels", "abbreviate", "CULTURE_TYPES", "BUILDINGS",
    "RELIGION_TYPES", "RELIGION_EXPANSIONS", "STATE_FORMS", "ADJECTIVE_FORMS", "state_form_of", "icon_kind",
]


class EditError(ValueError):
    """Édition refusée : valeur invalide, ou opération que FMG refuserait."""


# --- Nombres --------------------------------------------------------------------------------

def js_round(value: float) -> float:
    """`Math.round` : arrondi à l'entier, les demis vers +∞ (Python arrondit au pair)."""
    return float(math.floor(value + 0.5))


def rn(value: float, decimals: int = 0) -> float:
    """`rn` de `utils/number-utils.ts:7` : `Math.round(v * 10^d) / 10^d`."""
    factor = 10 ** decimals
    result = js_round(value * factor) / factor
    return int(result) if result == int(result) else result


def js_truthy(value) -> bool:
    """Vérité au sens de JavaScript : 0, "", null, undefined, false et NaN sont faux ; un tableau
    ou un objet, même vide, est vrai."""
    if value is None or value is False:
        return False
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value != 0 and not (isinstance(value, float) and math.isnan(value))
    if isinstance(value, str):
        return value != ""
    return True


# --- Validations (utils/validation-utils.ts, utils/color-utils.ts) --------------------------

_HTML_ENTITY = re.compile(r"&(?:#[0-9]+|#[xX][0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]*);")


def require_plain_text(value: str, what: str = "Le texte") -> str:
    """Refuse `<`, `>`, `"` et les entités HTML (`&lt;`…) dans un texte libre autre qu'une note.

    Plus strict que FMG, exprès (C0.4 M4) : plusieurs éditeurs de FMG insèrent les noms tels quels
    dans leur HTML (`burgs-overview.ts:446` : `data-name="${b.name}"`), toujours entre guillemets
    doubles ; un nom qui contient `">` puis une balise y exécuterait du code. L'apostrophe reste
    permise (aucun attribut de FMG n'est entre apostrophes)."""
    bad = [c for c in '<>"' if c in value]
    if bad or _HTML_ENTITY.search(value):
        shown = " ".join(bad) if bad else "entité HTML (&…;)"
        raise EditError(f"{what} ne doit contenir ni <, ni >, ni \", ni entité HTML (trouvé : {shown}) : FMG insère "
                        "ces textes tels quels dans le HTML de ses éditeurs.")
    return value


def require_name(name, what: str = "Le nom") -> str:
    """`requireName` : texte non vide, espaces de bord retirés ; sans caractère actif en HTML
    (`require_plain_text`)."""
    value = name.strip() if isinstance(name, str) else ""
    if not value:
        raise EditError(f"{what} ne doit pas être vide.")
    return require_plain_text(value, what)


_HEX = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def require_color(value) -> str:
    """`requireColor` (`color-utils.ts:29`), restreint aux couleurs HEX.

    Comme `toHEX` (`color-utils.ts:16`), une couleur HEX est gardée telle qu'écrite, espaces de
    bord retirés (« #ABC » reste « #ABC » : vérifié au banc). FMG accepte aussi les noms de
    couleurs CSS et rgb()/hsl() (via d3) ; la lib demande la forme HEX.
    """
    if not isinstance(value, str) or not _HEX.match(value.strip()):
        raise EditError("La couleur doit être une couleur HEX comme #a1b2c3.")
    return value.strip()


def require_one_of(value, allowed, label: str):
    if value not in allowed:
        raise EditError(f"{label} doit être l'une des valeurs : {', '.join(map(str, allowed))}.")
    return value


def require_number_range(value, low: float, high: float, label: str, integer: bool = False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or (isinstance(value, float) and math.isnan(value)):
        raise EditError(f"{label} doit être un nombre.")
    if integer and value != int(value):
        raise EditError(f"{label} doit être un nombre entier.")
    if not low <= value <= high:
        raise EditError(f"{label} doit être compris entre {low:g} et {high:g}.")
    return int(value) if integer else value


def require_adjustments(lines) -> list[dict]:
    """`requireAdjustments` : lignes `{name, value}`, nom sans espaces de bord, valeur au centième."""
    if not isinstance(lines, list):
        raise EditError("Les ajustements sont une liste de lignes {name, value}.")
    result = []
    for line in lines:
        if not isinstance(line, dict):
            raise EditError("Chaque ajustement est un objet {name, value}.")
        name, value = line.get("name"), line.get("value")
        if not isinstance(name, str):
            raise EditError("Le nom d'un ajustement doit être un texte.")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise EditError("La valeur d'un ajustement doit être un nombre.")
        rounded = js_round(value * 100) / 100
        result.append({"name": name.strip(), "value": int(rounded) if rounded == int(rounded) else rounded})
    return result


# --- Étiquettes (model/tags.ts) ---------------------------------------------------------------

def _normalize_tag(tag) -> str:
    if not isinstance(tag, str):
        return ""
    kept = "".join(c for c in tag if unicodedata.category(c)[0] in "LMN" or c.isspace() or c in "_'.-")
    return re.sub(r"\s+", " ", kept).strip().lower()


def parse_tags(value) -> list[str]:
    """`Tags.parse` : texte séparé par `,` ou `;`, ou liste ; uniques, dans l'ordre."""
    if not value:
        return []
    pieces = ([p for item in value if isinstance(item, str) for p in re.split(r"[,;]", item)]
              if isinstance(value, list) else re.split(r"[,;]", value) if isinstance(value, str) else [])
    result: list[str] = []
    for piece in pieces:
        tag = _normalize_tag(piece)
        if tag and tag not in result:
            result.append(tag)
    return result


# --- HTML des notes (utils/validation-utils.ts:63, utils/string-utils.ts:32) ------------------

_SAFE_TAGS = set("p div br hr span strong b em i u s strike a img ol ul li blockquote code h1 h2 h3 h4 h5 h6 "
                 "sub sup table tbody tr td".split())
_SAFE_ATTRIBUTES = {"href", "src", "alt", "title", "style", "colspan", "rowspan"}


class _SafeHtmlChecker(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.safe = True

    def handle_starttag(self, tag, attrs) -> None:
        if tag not in _SAFE_TAGS:
            self.safe = False
            return
        for name, value in attrs:
            name, value = name.lower(), (value or "").strip()
            if name not in _SAFE_ATTRIBUTES:
                self.safe = False
            elif name == "style":
                if re.search(r"url\s*\(|expression\s*\(|@import", value, re.IGNORECASE):
                    self.safe = False
            elif name in ("href", "src"):
                compact = "".join(c for c in value if ord(c) > 32)
                if re.match(r"^[a-z][a-z\d+.-]*:", compact, re.IGNORECASE):
                    allowed = (r"^(?:https?:|data:image/(?:png|jpeg|gif|webp);base64,)" if name == "src"
                               else r"^(?:https?|mailto):")
                    if not re.match(allowed, compact, re.IGNORECASE):
                        self.safe = False

    handle_startendtag = handle_starttag


# Filet indépendant de l'analyseur : `html.parser` ne découpe pas un commentaire mal formé de la
# même façon selon la version de Python (« <!--><img onerror=…> » passe en 3.12, pas en 3.14),
# alors que FMG juge la note avec l'analyseur du navigateur. Ce qui suit est refusé d'office.
_RAW_UNSAFE = (
    re.compile(r"<\s*[!?]"),                                 # commentaire, doctype, CDATA, instruction
    re.compile(r"<\s*/?\s*(?:script|style|iframe|object|embed|svg|math|template|base|link|meta|form)\b",
               re.IGNORECASE),
    re.compile(r"<[^>]*[\s/\"'`]on[a-z]+\s*=", re.IGNORECASE),  # attribut d'événement, même mal formé
)
_SCHEMES = re.compile(r"(?:javascript|vbscript|livescript):|data:text/", re.IGNORECASE)


def is_safe_html(html: str) -> bool:
    """`isSafeHtml` (`validation-utils.ts:63`) : balises et attributs du sous-ensemble de l'éditeur
    de notes seulement.

    Plus strict que FMG, pour ne pas dépendre de l'analyseur HTML de la version de Python : tout
    commentaire (`<!--`), toute balise sensible et tout attribut d'événement sont refusés d'après
    le texte brut, ainsi qu'un lien `javascript:` même déguisé par des espaces ou des entités.
    """
    if not isinstance(html, str):
        return False
    if any(pattern.search(html) for pattern in _RAW_UNSAFE):
        return False
    import html as html_module

    compact = "".join(c for c in html_module.unescape(html) if ord(c) > 32)
    if _SCHEMES.search(compact):
        return False
    checker = _SafeHtmlChecker()
    checker.feed(html)
    checker.close()
    return checker.safe


def escape_html(text) -> str:
    """`escapeHtml` : & < > " ' échappés."""
    return (str("" if text is None else text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))


# --- Langue (utils/language-utils.ts) --------------------------------------------------------

_VOWELS = ("aeiouyɑ'əøɛœæɶɒɨɪɔɐʊɤɯаоиеёэыуюяàèìòùỳẁȁȅȉȍȕáéíóúýẃőűâêîôûŷŵäëïöüÿẅãẽĩõũỹąęįǫųāēīōūȳăĕĭŏŭǎěǐǒǔ"
           "ȧėȯẏẇạẹịọụỵẉḛḭṵṳ")


def trim_vowels(text: str, min_length: int = 3) -> str:
    while len(text) > min_length and text and text[-1] in _VOWELS:
        text = text[:-1]
    return text


def _land(noun: str) -> str:
    if len(noun) > 9:
        return noun[:-4]
    root = trim_vowels(noun[:-4], 0)
    if len(root) < 4 or not any(char in _VOWELS for char in root.lower()):
        return f"{noun}ic"
    return f"{root}ish"


def _os(noun: str) -> str:
    root = trim_vowels(noun[:-2], 0)
    return noun[:-1] if len(root) < 3 else f"{root}ian"


def _es(noun: str) -> str:
    root = trim_vowels(noun[:-2], 0)
    return noun if len(root) > 7 else f"{root}ian"


# (probabilité, condition, action) dans l'ordre de FMG 1.163.0 (`language-utils.ts:33`)
_ADJECTIVE_RULES = (
    (1, r" Guo$", lambda n: n[:-4]),
    (1, r"orsz[aá]g$", lambda n: f"{n}ian" if len(n) < 9 else n[:-6]),
    (1, r"stan$", lambda n: f"{n}i"),
    (1, r"land$", _land),
    (1, r"que$", lambda n: re.sub(r"que$", "can", n)),
    (1, r"(?:shire|czyzna|[^aeiou]en)$", lambda n: n),
    (1, r"[^aeouy]e$", lambda n: re.sub(r"i?e$", "ian", n, count=1)),
    (1, r"a$", lambda n: f"{n}n"),
    (1, r"o$", lambda n: re.sub(r"o$", "an", n)),
    (1, r"u$", lambda n: f"{n}an"),
    (1, r"i$", lambda n: f"{n}an"),
    (1, r"e$", lambda n: f"{n}an"),
    (1, r"ay$", lambda n: f"{n}an"),
    (1, r"os$", _os),
    (1, r"es$", _es),
    (0.8, r"l$", lambda n: f"{n}ese"),
    (0.8, r"n$", lambda n: f"{n}ese"),
    (0.8, r"ad$", lambda n: f"{n}ian"),
    (0.8, r"an$", lambda n: f"{n}ian"),
    (0.25, r"^[a-zA-Z]{6}$", lambda n: f"{trim_vowels(n[:-1])}ish"),
    (0.5, r"^[a-zA-Z]{0,7}$", lambda n: f"{trim_vowels(n)}an"),
)


def seeded_random(seed: str):
    """`seededRandom` (`probability-utils.ts:133`) : la suite de nombres que FMG tire d'un texte."""
    mask = 0xFFFFFFFF
    state = 0x811C9DC5
    units = seed.encode("utf-16-le", "surrogatepass")
    for k in range(0, len(units), 2):  # charCodeAt : des unités UTF-16
        state = ((state ^ int.from_bytes(units[k:k + 2], "little")) * 0x01000193) & mask

    def draw() -> float:
        nonlocal state
        state = (state + 0x6D2B79F5) & mask
        roll = ((state ^ (state >> 15)) * (state | 1)) & mask
        roll ^= (roll + (((roll ^ (roll >> 7)) * (roll | 61)) & mask)) & mask
        return (roll ^ (roll >> 14)) / 0x100000000

    return draw


def get_adjective(noun: str) -> str:
    """`getAdjective` (`language-utils.ts:30`, FMG 1.163.0) : un même nom donne toujours le même
    adjectif, tiré d'une suite qui lui est propre (`seeded("adjective|<nom>")`)."""
    if re.search(r"[ -]", noun) and not noun.endswith(" Guo"):
        return noun
    if len(noun) >= 2 and all(unicodedata.category(c) == "Lu" or c in "0123456789" for c in noun):
        return noun  # un code ne prend pas de terminaison
    draw = seeded_random(f"adjective|{noun}")
    for probability, condition, action in _ADJECTIVE_RULES:
        if re.search(condition, noun) and (probability >= 1 or draw() < probability):
            return action(noun)
    return noun


def replace_whole_word(text, name: str, replacement: str) -> str | None:
    """`replaceWholeWord` : remplace la première occurrence de `name` comme mot entier, ou None."""
    if not text or not name:
        return None
    pattern = re.compile(rf"(?<![^\W_]){re.escape(name)}(?![^\W_])")
    if not pattern.search(text):
        return None
    return pattern.sub(lambda _: replacement, text, count=1)


def abbreviate(name: str, restricted: list[str]) -> str:
    """`abbreviate` : code de 2 lettres qui évite les codes déjà pris."""
    parsed = re.sub(r"[()]", "", name.replace("Old ", "O ", 1))
    words = parsed.split(" ")
    letters = "".join(words)
    code = (words[0][:1] + words[1][:1]) if len(words) == 2 else letters[:2]
    i = 1
    while i < len(letters) - 1 and code in restricted:
        code = letters[0] + letters[i].upper()
        i += 1
    return code


# --- Icônes (model/icons.ts, model/icon-sets.ts) -----------------------------------------------

_SAFE_ID = re.compile(r"^[A-Za-z0-9_-]+$")  # icons.ts:74, \w de JavaScript (ASCII)
# Jeux d'icônes intégrés : une référence de jeu commence par « <jeu>- ». Les jeux de reliefs ne
# sont pas vérifiés un à un (préfixe « relief- »).
_ICON_SET_PREFIXES = ("burgs-", "ports-", "goods-", "relief-")


def icon_kind(reference) -> str | None:
    """`Icons.kind` (`icons.ts:136`) : glyph, custom, set, ou None si ce n'est pas une icône."""
    from . import heraldry_data

    if not isinstance(reference, str) or not _SAFE_ID.match(reference):
        return None
    if reference.startswith("glyph-"):
        return "glyph"
    if reference.startswith("custom-"):
        return "custom"
    charge_sets = tuple(f"charges-{name}-" for name in heraldry_data.CHARGE_SETS)
    return "set" if reference.startswith(_ICON_SET_PREFIXES + charge_sets) else None


# --- Listes de FMG ---------------------------------------------------------------------------

CULTURE_TYPES = ("Generic", "Hunting", "Highland", "River", "Lake", "Naval", "Nomadic")  # data/culture-types.ts
BUILDINGS = ("citadel", "plaza", "shanty", "temple", "walls")  # burgs-generator.ts:26
RELIGION_TYPES = ("Folk", "Organized", "Cult", "Heresy")  # religions-generator.ts:29
RELIGION_EXPANSIONS = ("global", "state", "culture")  # religions-generator.ts:30

# states-generator.ts:111 : STATE_FORMS (formes de gouvernement → noms de forme listés), recopié
# du code ; tests/test_editing.py le compare au clone de FMG
STATE_FORMS = {
    "Monarchy": ("Beylik", "Chiefdom", "Despotate", "Dominion", "Duchy", "Emirate", "Empire", "Horde", "Grand Duchy", "Heptarchy", "Khaganate", "Khanate", "Kingdom", "Marches", "Paramount Chiefdom", "Principality", "Satrapy", "Shogunate", "Sultanate", "Tsardom", "Tribe", "Ulus", "Viceroyalty"),
    "Republic": ("Chancellery", "City-state", "Diarchy", "Federation", "Free City", "Junta", "Most Serene Republic", "Oligarchy", "Protectorate", "Republic", "Tetrarchy", "Trade Company", "Tribal Council", "Triumvirate"),
    "Union": ("Clans Union", "Confederacy", "Confederation", "Conglomerate", "Commonwealth", "League", "Union", "United Hordes", "United Kingdom", "United Provinces", "United Republic", "United States", "United Tribes"),
    "Theocracy": ("Bishopric", "Brotherhood", "Caliphate", "Diocese", "Divine Duchy", "Divine Grand Duchy", "Divine Principality", "Divine Kingdom", "Divine Empire", "Eparchy", "Exarchate", "Holy State", "Imamah", "Patriarchate", "See", "Shamanate", "Thearchy", "Theocracy", "Priesthood"),
    "Anarchy": ("Commune", "Community", "Council", "Free Territory", "Tribes"),
}

# states-generator.ts:1144 (getFullName) : formes écrites « Adjectif Forme »
ADJECTIVE_FORMS = ("Empire", "Sultanate", "Khaganate", "Shogunate", "Caliphate", "Despotate", "Theocracy",
                   "Oligarchy", "Union", "Confederation", "Trade Company", "League", "Tetrarchy", "Triumvirate",
                   "Diarchy", "Horde", "Marches")


def state_form_of(form_name: str) -> str | None:
    """`getStateForm` : la forme de gouvernement d'un nom de forme listé."""
    return next((form for form, names in STATE_FORMS.items() if form_name in names), None)
