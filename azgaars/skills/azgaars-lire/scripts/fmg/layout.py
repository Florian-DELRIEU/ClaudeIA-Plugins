"""Table des 57 blocs d'une sauvegarde FMG 1.159.0 (la 1.158.0 en avait 56 : la 1.159.0 ajoute le bloc 56, l'histoire).

Une sauvegarde `.map` est une suite de blocs séparés par CRLF. Leur ordre est fixé par le
tableau `mapData` de `src/services/io/save.ts` (lignes 161 à 219 au commit épinglé), et leur
lecture par `src/services/io/load.ts`. Cette table dit, pour chaque bloc : ce qu'il contient,
comment il se lit, et ce que la lib a le droit d'y écrire.

`cli/fmg_layout_check.py` compare cette table au code de FMG.
"""
from __future__ import annotations

from typing import NamedTuple

BLOCK_COUNT = 57

# --- Nature du contenu -------------------------------------------------------------------------
JSON = "json"    # un document JSON sur une ligne
CSV = "csv"      # nombres séparés par des virgules, un par cellule
TEXT = "text"    # texte à séparateurs propres (en-tête, bases de noms)
SVG = "svg"      # le seul bloc qui contient des sauts de ligne (LF simples)
EMPTY = "empty"  # toujours vide

# --- Catégories (décision D6 du plan) ----------------------------------------------------------
HEADER = "header"      # en-tête : FMG le réécrit à chaque sauvegarde, la lib n'y touche jamais
PRIMARY = "primary"    # donnée saisie ou générée une fois : éditable
MIXED = "mixed"        # contient des entrées éditables ET des sous-champs dérivés (voir DERIVED_FIELDS)
DERIVED = "derived"    # recalculé par FMG : jamais édité
INDEX = "index"        # index dérivé d'un autre bloc, tenu à jour par la lib
GEOMETRY = "geometry"  # forme du monde : lecture seule en v1 (D12)
PAINT = "paint"        # appartenance des cellules : géométrie, sauf le nettoyage de D6
VESTIGE = "vestige"    # encore écrit par FMG mais jamais relu
OBSOLETE = "obsolete"  # toujours vide

# --- Droit d'écriture de la lib en v1 ----------------------------------------------------------
WRITE_API = "api"                  # par les fonctions d'édition de la lib
WRITE_MAINTENANCE = "maintenance"  # seulement l'entretien des références (D6) : remise à 0, filtrage
WRITE_NONE = "none"                # jamais

# --- Types des tableaux par cellule, tels que load.ts les relit --------------------------------
DTYPE_RANGES: dict[str, tuple[int, int] | None] = {
    "u8": (0, 255),
    "u16": (0, 65535),
    "i8": (-128, 127),
    "i16": (-32768, 32767),
    "f32": None,
}

GRID = "grid"  # un nombre par cellule de la grille d'origine (blocs 7 à 11)
PACK = "pack"  # un nombre par cellule du graphe « pack », celui des entités (blocs 16 et suivants)


class Block(NamedTuple):
    index: int
    name: str
    kind: str
    category: str
    write: str
    expr: str          # l'expression écrite à cette place dans `mapData` (save.ts)
    load_line: int     # ligne de load.ts qui relit le bloc ; 0 si le bloc n'est pas relu
    about: str
    dtype: str | None = None  # blocs CSV seulement
    per: str | None = None    # GRID ou PACK, blocs CSV seulement

    @property
    def save_line(self) -> int:
        """Ligne du bloc dans save.ts : `mapData` s'ouvre à la ligne 161."""
        return 162 + self.index

    @property
    def source(self) -> str:
        load = f"load.ts:{self.load_line}" if self.load_line else "jamais relu"
        return f"save.ts:{self.save_line}, {load}"


def _cells(index, name, dtype, per, category, write, expr, load_line, about) -> Block:
    return Block(index, name, CSV, category, write, expr, load_line, about, dtype, per)


BLOCKS: tuple[Block, ...] = (
    Block(0, "header", TEXT, HEADER, WRITE_NONE, "params", 220,
          "version|licence|date|seed|largeur|hauteur|identifiant de carte"),
    Block(1, "settings", JSON, PRIMARY, WRITE_API, "settings", 285,
          "réglages de la carte : unités, biens, types d'unités militaires, ères, groupes de villes…"),
    Block(2, "legacy_coordinates", EMPTY, OBSOLETE, WRITE_NONE, '""', 0,
          "anciennes coordonnées, désormais dans settings.geography.coordinates"),
    Block(3, "biomes", JSON, PRIMARY, WRITE_NONE, "biomes", 322,
          "biomes ; lecture seule en v1"),
    Block(4, "legacy_notes", EMPTY, OBSOLETE, WRITE_NONE, '""', 0,
          "anciennes notes, désormais portées par chaque entité (champ note)"),
    Block(5, "svg", SVG, VESTIGE, WRITE_NONE, "serializedSVG", 0,
          "image SVG : FMG l'écrit encore mais ne la relit pas, et annonce sa suppression"),
    Block(6, "grid", JSON, GEOMETRY, WRITE_NONE, "gridGeneral", 311,
          "grille : spacing, cellsX, cellsY, boundary, points, features"),
    _cells(7, "grid_h", "u8", GRID, GEOMETRY, WRITE_NONE, "grid.cells.h", 315, "hauteur"),
    _cells(8, "grid_prec", "u8", GRID, GEOMETRY, WRITE_NONE, "grid.cells.prec", 316, "précipitations"),
    _cells(9, "grid_f", "u16", GRID, GEOMETRY, WRITE_NONE, "grid.cells.f", 317, "élément géographique de la grille"),
    _cells(10, "grid_t", "i8", GRID, GEOMETRY, WRITE_NONE, "grid.cells.t", 318, "distance à la côte"),
    _cells(11, "grid_temp", "i8", GRID, GEOMETRY, WRITE_NONE, "grid.cells.temp", 319, "température"),
    Block(12, "features", JSON, GEOMETRY, WRITE_NONE, "packFeatures", 340,
          "éléments géographiques : océans, îles, lacs"),
    Block(13, "cultures", JSON, PRIMARY, WRITE_API, "cultures", 341, "cultures"),
    Block(14, "states", JSON, MIXED, WRITE_API, "states", 342,
          "états, avec leurs régiments (military) et leur économie ; depuis la 1.159.0, l'état 0 n'a plus de chronique"),
    Block(15, "burgs", JSON, MIXED, WRITE_API, "burgs", 343, "villes"),
    _cells(16, "cell_biome", "u8", PACK, GEOMETRY, WRITE_NONE, "pack.cells.biome", 350, "biome"),
    _cells(17, "cell_burg", "u16", PACK, INDEX, WRITE_MAINTENANCE, "pack.cells.burg", 351,
           "ville de la cellule : index inverse de burgs[].cell"),
    _cells(18, "cell_conf", "u16", PACK, GEOMETRY, WRITE_NONE, "pack.cells.conf", 352, "confluence"),
    _cells(19, "cell_culture", "u16", PACK, PAINT, WRITE_MAINTENANCE, "pack.cells.culture", 353, "culture"),
    _cells(20, "cell_fl", "u16", PACK, GEOMETRY, WRITE_NONE, "pack.cells.fl", 354, "débit"),
    _cells(21, "cell_pop", "f32", PACK, GEOMETRY, WRITE_NONE, "pop", 355,
           "population rurale, en points, arrondie à 4 décimales"),
    _cells(22, "cell_r", "u16", PACK, GEOMETRY, WRITE_NONE, "pack.cells.r", 356, "rivière"),
    Block(23, "legacy_cell_road", EMPTY, OBSOLETE, WRITE_NONE, "[]", 0, "ancien pack.cells.road"),
    _cells(24, "cell_s", "i16", PACK, GEOMETRY, WRITE_NONE, "pack.cells.s", 358, "attrait de la cellule"),
    _cells(25, "cell_state", "u16", PACK, PAINT, WRITE_MAINTENANCE, "pack.cells.state", 359, "état"),
    _cells(26, "cell_religion", "u16", PACK, PAINT, WRITE_MAINTENANCE, "pack.cells.religion", 360, "religion"),
    _cells(27, "cell_province", "u16", PACK, PAINT, WRITE_MAINTENANCE, "pack.cells.province", 363, "province"),
    Block(28, "legacy_cell_crossroad", EMPTY, OBSOLETE, WRITE_NONE, "[]", 0, "ancien pack.cells.crossroad"),
    Block(29, "religions", JSON, PRIMARY, WRITE_API, "religions", 344, "religions"),
    Block(30, "provinces", JSON, PRIMARY, WRITE_API, "provinces", 345, "provinces"),
    Block(31, "name_bases", TEXT, PRIMARY, WRITE_NONE, "namesData", 386,
          "bases de noms, séparées par / et | ; lecture seule en v1"),
    Block(32, "rivers", JSON, GEOMETRY, WRITE_NONE, "rivers", 346, "rivières"),
    Block(33, "legacy_rulers", EMPTY, OBSOLETE, WRITE_NONE, '""', 0, "anciennes règles, désormais measurers"),
    Block(34, "fonts", JSON, DERIVED, WRITE_NONE, "fonts", 295,
          "polices utilisées : recalculées à chaque sauvegarde à partir des styles et des notes"),
    Block(35, "markers", JSON, PRIMARY, WRITE_API, "markers", 347, "marqueurs"),
    Block(36, "cell_routes", JSON, DERIVED, WRITE_NONE, "cellRoutes", 368,
          "liaisons cellule → cellule → route"),
    Block(37, "routes", JSON, GEOMETRY, WRITE_NONE, "routes", 348, "routes"),
    Block(38, "zones", JSON, MIXED, WRITE_API, "zones", 349,
          "zones, dont les rebelles ; les cellules sont de la géométrie"),
    Block(39, "ice", JSON, GEOMETRY, WRITE_NONE, "ice", 369, "glace"),
    _cells(40, "cell_good", "u16", PACK, PRIMARY, WRITE_API, "pack.cells.good", 370,
           "gisement de bien ; en v1, seulement l'ajout ponctuel d'un gisement"),
    Block(41, "legacy_goods", EMPTY, OBSOLETE, WRITE_NONE, '""', 371, "anciens biens, désormais settings.goods"),
    Block(42, "markets", JSON, MIXED, WRITE_API, "markets", 372, "marchés"),
    Block(43, "deals", JSON, DERIVED, WRITE_MAINTENANCE, "deals", 373,
          "échanges : [ville, marché, bien, type, unités, prix, taxe, tarif, transport]"),
    _cells(44, "cell_market", "u16", PACK, DERIVED, WRITE_NONE, "pack.cells.market", 374, "marché de la cellule"),
    Block(45, "legacy_custom_icons", EMPTY, OBSOLETE, WRITE_NONE, '""', 0,
          "anciennes icônes, désormais settings.customIcons"),
    Block(46, "measurers", JSON, PRIMARY, WRITE_API, "measurers", 377, "règles de mesure"),
    Block(47, "added_labels", JSON, PRIMARY, WRITE_API, "labels", 378,
          "étiquettes ajoutées à la main ; celles des entités sont dans state.label et burg.label"),
    Block(48, "styles", JSON, PRIMARY, WRITE_NONE, "styleData", 399, "styles ; lecture seule en v1"),
    Block(49, "relief", JSON, GEOMETRY, WRITE_NONE, "relief", 379, "icônes de relief"),
    Block(50, "layers", JSON, PRIMARY, WRITE_API, "layers", 405, "calques : order et active"),
    Block(51, "graph_override", JSON, GEOMETRY, WRITE_NONE, "graphOverride", 406,
          "sommets déplacés à la main"),
    Block(52, "journeys", JSON, MIXED, WRITE_API, "journeys", 380,
          "voyages ; les segments et leurs points sont de la géométrie"),
    Block(53, "legends", JSON, PRIMARY, WRITE_API, "legends", 381, "légendes"),
    _cells(54, "cell_prosperity", "u8", PACK, DERIVED, WRITE_NONE, "pack.cells.prosperity", 375, "prospérité"),
    _cells(55, "cell_development", "u8", PACK, PRIMARY, WRITE_MAINTENANCE, "pack.cells.development", 376,
           "développement ; entretien seulement : remis à 0 quand une ville supprimée laisse sa cellule vide"),
    Block(56, "events", JSON, PRIMARY, WRITE_API, "events", 382,
          "histoire de la carte (Chronique) : guerres, batailles, alliances, vassalités, événements libres ; "
          "FMG 1.159.0"),
)

assert len(BLOCKS) == BLOCK_COUNT and all(block.index == i for i, block in enumerate(BLOCKS))

_BY_NAME = {block.name: block for block in BLOCKS}

# Sous-champs que FMG recalcule dans les blocs mixtes : la lib les lit mais ne les écrit pas
# librement. La valeur dit d'où vient le champ. Un point marque un champ imbriqué.
DERIVED_FIELDS: dict[str, dict[str, str]] = {
    "states": {
        "cells": "statistique (States.collectStatistics)",
        "area": "statistique",
        "burgs": "statistique",
        "rural": "statistique",
        "urban": "statistique",
        "neighbors": "statistique",
        "pole": "position de l'étiquette, tirée de la géométrie",
        "economy.collected": "sortie de l'économie",
        "economy.spent": "sortie de l'économie",
        "economy.pocketed": "sortie de l'économie",
        "economy.treasury": "sortie de l'économie",
    },
    "burgs": {
        "product": "sortie de l'économie",
        "production": "sortie de l'économie",
        "treasury": "sortie de l'économie",
        "pollTaxPaid": "sortie de l'économie",
        "state": "état de la cellule (bloc 25)",
        "feature": "élément géographique de la cellule, absent du fichier",
        "port": "plan d'eau voisin, tiré de la géométrie",
        "plaza": "lié aux marchés : un centre de marché garde sa plaza",
        "group": "tiré des règles de settings.burgs.groups, sauf choix explicite",
    },
    "provinces": {
        "pole": "position de l'étiquette, tirée de la géométrie",
        "area": "statistique de l'éditeur de provinces",
        "rural": "statistique",
        "urban": "statistique",
        "burgs": "statistique",
    },
    "cultures": {"cells": "statistique", "area": "statistique", "rural": "statistique", "urban": "statistique"},
    "religions": {"cells": "statistique", "area": "statistique", "rural": "statistique", "urban": "statistique"},
    "biomes": {"cells": "ignoré au chargement", "area": "ignoré au chargement",
               "rural": "ignoré au chargement", "urban": "ignoré au chargement"},
    "markets": {
        "goods": "stocks et prix, sortie de l'économie",
        "feePaid": "sortie de l'économie",
        "rural": "sortie de l'économie",
    },
    "zones": {"cells": "géométrie"},
    "journeys": {"segments": "géométrie (tracé)"},
}

# Blocs où la lib peut nettoyer les références à une entité supprimée (D6), et rien d'autre.
MAINTENANCE_BLOCKS = tuple(block.index for block in BLOCKS if block.write == WRITE_MAINTENANCE)


def block(key: int | str) -> Block:
    """Bloc par index (0 à 56) ou par nom (`"burgs"`)."""
    if isinstance(key, int):
        if not 0 <= key < BLOCK_COUNT:
            raise KeyError(f"Bloc {key} : l'index va de 0 à {BLOCK_COUNT - 1}")
        return BLOCKS[key]
    try:
        return _BY_NAME[key]
    except KeyError:
        raise KeyError(f"Bloc inconnu : {key!r}") from None


def index_of(key: int | str) -> int:
    return block(key).index


def json_blocks() -> tuple[Block, ...]:
    return tuple(b for b in BLOCKS if b.kind == JSON)


def cell_blocks() -> tuple[Block, ...]:
    return tuple(b for b in BLOCKS if b.kind == CSV)


def is_derived_field(block_name: str, field: str) -> bool:
    return field in DERIVED_FIELDS.get(block_name, {})


CATEGORY_LABELS = {
    HEADER: "en-tête",
    PRIMARY: "primaire",
    MIXED: "mixte",
    DERIVED: "dérivé",
    INDEX: "index dérivé",
    GEOMETRY: "géométrie",
    PAINT: "géométrie (peinture)",
    VESTIGE: "vestige",
    OBSOLETE: "obsolète",
}
WRITE_LABELS = {WRITE_API: "oui", WRITE_MAINTENANCE: "entretien seulement", WRITE_NONE: "non"}


def markdown_table() -> str:
    """La table des blocs en Markdown, pour `docs/format-1.159.md` (un test garde les deux alignés)."""
    lines = [
        "| Bloc | Nom | Contenu | Forme | Catégorie | Écriture | Source |",
        "|---|---|---|---|---|---|---|",
    ]
    for b in BLOCKS:
        shape = f"{b.kind} {b.dtype}, par cellule ({b.per})" if b.kind == CSV else b.kind
        about = b.about.replace("|", "\\|")  # une barre nue couperait la cellule du tableau
        lines.append(
            f"| {b.index} | `{b.name}` | {about} | {shape} | {CATEGORY_LABELS[b.category]} "
            f"| {WRITE_LABELS[b.write]} | {b.source} |"
        )
    return "\n".join(lines)
