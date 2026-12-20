"""Chargement et sauvegarde d'une carte FMG, avec les garde-fous d'écriture.

Principes :
- le fichier est lu en binaire et découpé sur CRLF ; chaque bloc n'est analysé qu'à la demande ;
- un bloc non modifié est réécrit **octet pour octet** ;
- on n'écrit jamais sur le fichier d'origine, ni sur un fichier existant ;
- la lib refuse d'écrire ce que FMG recalcule (catégories de `layout.py`, décision D6) ;
- une carte d'une autre version que la version supportée est en lecture seule, sauf la fenêtre
  de compatibilité des versions plus récentes (décision D5) ;
- une carte plus ancienne (à partir de la 1.108) se lit à travers une conversion en mémoire
  (`legacy.py`) : `get` rend la forme actuelle, `raw_block` les octets du fichier.
"""
from __future__ import annotations

import base64
import datetime
import gzip
import os
import re
from pathlib import Path
from urllib.parse import unquote_to_bytes

from . import SUPPORTED_VERSION, layout
from .serialize import csv_dumps, csv_parse, dumps_js, loads

__all__ = ["FmgMap", "MapError", "ReadOnlyError", "WriteForbiddenError", "STALE_ECONOMY_WARNING"]

STALE_ECONOMY_WARNING = (
    "⚠️ Économie à régénérer : les valeurs dérivées (production, trésoreries, échanges, prospérité) "
    "ne reflètent pas encore tes modifications.\n"
    "Dans FMG : Tools → Regenerate → Economy, laisse « Production » coché, puis ré-enregistre la carte.\n"
    "Régénérer l'Économie ne touche pas aux régiments. Régénérer les États ou le Militaire les recrée tous."
)

OLDER_MESSAGE = (
    "Cette carte est en version {version}, plus ancienne que la version supportée ({supported}). "
    "Je peux la lire, pas l'éditer : pour la modifier, ouvre-la dans FMG, qui la migre, puis ré-enregistre-la."
)
OLDER_UNREADABLE_MESSAGE = (
    "Cette carte est en version {version}, plus ancienne que la version supportée ({supported}), et je ne sais pas "
    "lire son contenu : {why}. Ouvre-la dans FMG, qui la migre, puis ré-enregistre-la."
)
NEWER_MESSAGE = (
    "⚠️ Cette carte est en version {version}, plus récente que la version supportée ({supported}).\n"
    f"Sa structure est reconnue ({layout.BLOCK_COUNT} blocs, tous les contrôles passent), mais le sens d'un champ "
    "a pu changer.\n"
    "Je peux l'éditer si tu le confirmes. Vérifie ensuite le résultat dans FMG, et pense à lancer azgaars-version."
)

_SVG_RECORD = re.compile(rb'<svg[^>]*id="map"[\s\S]*?</svg>')


class MapError(Exception):
    """Carte illisible, ou opération refusée."""


class ReadOnlyError(MapError):
    """La carte est en lecture seule (autre version, structure non reconnue)."""


class WriteForbiddenError(MapError):
    """Ce bloc n'est pas éditable (dérivé, géométrie, vestige…)."""


def parse_version(text: str) -> tuple[int, ...] | None:
    """`"1.158.0"` → `(1, 158, 0)` ; None si ce n'est pas un numéro de version."""
    if not re.fullmatch(r"\d+(\.\d+){1,2}", text.strip()):
        return None
    parts = tuple(int(part) for part in text.strip().split("."))
    return parts + (0,) * (3 - len(parts))


def _decode_container(raw: bytes) -> tuple[bytes, str]:
    """Rend le contenu en clair et la forme d'origine : `plain`, `gzip` ou `base64` (load.ts:209-229)."""
    if raw[:2] == b"\x1f\x8b":
        try:
            return gzip.decompress(raw), "gzip"
        except (OSError, EOFError) as error:
            raise MapError(f"Fichier compressé en gzip mais illisible : {error}") from None
    if b"|" in raw[:10]:
        return raw, "plain"
    try:
        # FMG : decodeURIComponent(atob(contenu))
        decoded = unquote_to_bytes(base64.b64decode(raw.strip(), validate=True))
    except (ValueError, TypeError):
        decoded = b""
    if b"|" in decoded[:10]:
        return decoded, "base64"
    raise MapError(
        "Ce fichier ne ressemble pas à une sauvegarde FMG : pas d'en-tête « version|… », "
        "et ni gzip ni base64 reconnu."
    )


class FmgMap:
    """Une sauvegarde FMG en mémoire.

    >>> m = FmgMap.load("Ma carte.map")
    >>> burgs = m.get("burgs")          # analysé à la demande, gardé en cache
    >>> burgs[12]["name"] = "Port-Vieux"
    >>> m.mark_dirty("burgs")           # obligatoire : sinon save() refuse d'écrire
    >>> m.save(m.default_output_path())
    """

    def __init__(self, raw: bytes, path: str | os.PathLike | None = None, allow_newer: bool = False):
        self.path = Path(path) if path is not None else None
        self.diagnostics: list[dict] = []
        self.stale: set[str] = set()
        content, self.container = _decode_container(raw)
        if self.container != "plain":
            self._note("info", "CONTAINER", f"Fichier fourni en {self.container} : il sera réécrit en clair.")

        blocks = content.split(b"\r\n")
        if len(blocks) != layout.BLOCK_COUNT:
            # comme FMG : des CRLF à l'intérieur du SVG fausseraient le découpage
            fixed = _SVG_RECORD.sub(lambda match: match.group().replace(b"\r\n", b"\n"), content, count=1)
            if fixed != content and len(fixed.split(b"\r\n")) == layout.BLOCK_COUNT:
                blocks = fixed.split(b"\r\n")
                self._note("warning", "SVG_CRLF", "Fins de ligne CRLF dans le SVG : normalisées en LF, comme le fait FMG.")
        self._file_blocks: list[bytes] = blocks  # les blocs du fichier, tels quels
        self._raw: list[bytes] = blocks          # ceux que la table décrit : convertis pour une ancienne carte
        self.conversion_remarks: list[str] = []  # ancienne carte : ce qui manque ou n'est pas converti
        self._lf_only = len(blocks) == 1 and content.count(b"\n") >= layout.BLOCK_COUNT - 1
        self._cache: dict[int, object] = {}
        self._dirty: set[int] = set()
        self._derived_allowed: set[tuple[int, int, str]] = set()

        header = blocks[0].decode("utf-8", errors="replace").split("|")
        self.version_text = header[0]
        self.version = parse_version(header[0])
        self.header = dict(zip(("version", "license", "date", "seed", "width", "height", "map_id"), header))
        self._allow_newer = allow_newer
        self._readable = len(blocks) == layout.BLOCK_COUNT and self.version_status in ("supported", "newer")
        self.writable, self.read_only_reason = self._decide_writable()

    # --- Construction ------------------------------------------------------------------------

    @classmethod
    def load(cls, path: str | os.PathLike, allow_newer: bool = False) -> "FmgMap":
        """Lit une carte. `allow_newer=True` seulement après la confirmation explicite de l'utilisateur."""
        path = Path(path)
        try:
            raw = path.read_bytes()  # toujours en binaire : le mode texte convertirait les fins de ligne
        except OSError as error:
            raise MapError(f"Impossible de lire {path} : {error}") from None
        return cls(raw, path, allow_newer)

    def _note(self, level: str, code: str, message: str) -> None:
        self.diagnostics.append({"level": level, "code": code, "message": message})

    def _decide_writable(self) -> tuple[bool, str | None]:
        supported = parse_version(SUPPORTED_VERSION)
        count = len(self._raw)
        if self.version is None or self.version_status == "unknown":
            reason = f"En-tête illisible : « {self.version_text[:40]} » n'est pas un numéro de version canonique."
            self._note("error", "BAD_HEADER", reason)
            return False, reason
        if self.version < supported:
            from . import legacy  # import tardif : legacy se sert des modules d'entités

            try:
                self._raw, self.conversion_remarks = legacy.convert(self._file_blocks, self.version)
                self._readable = True
                reason = OLDER_MESSAGE.format(version=self.version_text, supported=SUPPORTED_VERSION)
            except legacy.LegacyError as error:
                reason = OLDER_UNREADABLE_MESSAGE.format(version=self.version_text, supported=SUPPORTED_VERSION, why=error)
            self._note("warning", "OLD_FORMAT", f"Ancien format ({count} blocs). " + reason)
            return False, reason
        if count != layout.BLOCK_COUNT:
            reason = (f"Structure non reconnue : {count} blocs au lieu de {layout.BLOCK_COUNT} "
                      f"pour une carte en version {self.version_text}.")
            if self._lf_only:
                reason += (" Aucune fin de ligne CRLF : le fichier a sans doute été converti en LF (éditeur, "
                           "transfert ou git) ; FMG ne peut pas l'ouvrir ainsi, fmg_repair.py sait le remettre.")
            self._note("error", "BLOCK_COUNT", reason)
            return False, reason
        if self.version == supported:
            return True, None
        # version plus récente : fenêtre de compatibilité (D5)
        problems = self.structure_problems()
        if problems:
            reason = (f"Carte en version {self.version_text}, plus récente que {SUPPORTED_VERSION}, et sa structure "
                      f"n'est pas celle attendue : {problems[0]} Lance azgaars-version.")
            self._note("error", "NEWER_VERSION_UNKNOWN_LAYOUT", reason)
            return False, reason
        from .checks import run_checks  # import tardif : checks ne sert qu'ici et lit la carte déjà chargée

        errors = [d for d in run_checks(self) if d.level == "error"]
        if errors:
            reason = (f"Carte en version {self.version_text}, plus récente que {SUPPORTED_VERSION}, et les contrôles "
                      f"y trouvent {len(errors)} erreur(s), dont : {errors[0].render()} Lance azgaars-version.")
            self._note("error", "NEWER_VERSION_UNKNOWN_LAYOUT", reason)
            return False, reason
        message = NEWER_MESSAGE.format(version=self.version_text, supported=SUPPORTED_VERSION)
        self._note("warning", "NEWER_VERSION", message)
        if self._allow_newer:
            return True, None
        return False, message

    @property
    def version_status(self) -> str:
        """`supported`, `older`, `newer` ou `unknown`."""
        supported = parse_version(SUPPORTED_VERSION)
        if self.version is None:
            return "unknown"
        if self.version == supported and self.version_text != SUPPORTED_VERSION:
            return "unknown"  # « 1.158 », « 01.158.0 » : FMG écrit toujours la forme exacte
        return "supported" if self.version == supported else ("older" if self.version < supported else "newer")

    # --- Lecture -----------------------------------------------------------------------------

    @property
    def block_count(self) -> int:
        """Nombre de blocs du fichier (39 à 57 selon la version)."""
        return len(self._file_blocks)

    @property
    def readable(self) -> bool:
        """`get` s'applique-t-il ? Vrai pour la version supportée, une plus récente de même structure
        et une ancienne carte que `legacy.py` sait convertir."""
        return self._readable

    @property
    def converted(self) -> bool:
        """Ancienne carte lue à travers une conversion en mémoire (voir `conversion_remarks`)."""
        return self._readable and self.version_status == "older"

    def _index(self, key: int | str) -> int:
        index = layout.index_of(key)
        if self.version_status in ("older", "unknown") and not self._readable:
            raise ReadOnlyError(
                f"Carte en version « {self.version_text[:20]} » : la table des blocs de la version "
                f"{SUPPORTED_VERSION} ne s'y applique pas. Ouvre-la dans FMG, qui la migre, puis "
                "ré-enregistre-la. raw_block(numéro) reste disponible pour un diagnostic."
            )
        if len(self._raw) != layout.BLOCK_COUNT:
            raise ReadOnlyError(
                f"Cette carte a {len(self._raw)} blocs : la table des blocs de la version "
                f"{SUPPORTED_VERSION} ne s'y applique pas. Utilise raw_block(numéro) pour un diagnostic."
            )
        return index

    def raw_block(self, number: int) -> bytes:
        """Octets d'un bloc du fichier par sa position, quelle que soit la version de la carte."""
        return self._file_blocks[number]

    def raw(self, key: int | str) -> bytes:
        """Octets d'un bloc de la table (`"burgs"` ou 15) ; convertis à la forme actuelle pour une
        ancienne carte."""
        return self._raw[self._index(key)]

    def get(self, key: int | str):
        """Contenu analysé d'un bloc, gardé en cache : objet JSON, liste de nombres ou texte.

        Après toute modification de l'objet rendu, appeler `mark_dirty`.
        """
        index = self._index(key)
        if index not in self._cache:
            self._cache[index] = self._parse(layout.BLOCKS[index], self._raw[index])
        return self._cache[index]

    @staticmethod
    def _parse(block: layout.Block, raw: bytes):
        try:
            if block.kind == layout.JSON:
                return loads(raw)
            if block.kind == layout.CSV:
                return csv_parse(raw, block.dtype)
            return raw.decode("utf-8")
        except (ValueError, UnicodeDecodeError) as error:
            raise MapError(f"Bloc {block.index} ({block.name}) illisible : {error}") from None

    @property
    def cells(self) -> int:
        """Nombre de cellules du graphe « pack », celui des entités."""
        return self._raw[self._index("cell_biome")].count(b",") + 1

    @property
    def grid_cells(self) -> int:
        return self._raw[self._index("grid_h")].count(b",") + 1

    def structure_report(self) -> list[tuple[int | None, str]]:
        """Écarts entre le fichier et la table des blocs, en couples (numéro de bloc, message).

        Vérifie le type de chaque bloc, les plages des tableaux typés et leurs longueurs.
        Liste vide si chaque bloc se lit comme la table l'attend. Analyse tout le fichier.
        """
        if len(self._raw) != layout.BLOCK_COUNT:
            return [(None, f"{len(self._raw)} blocs au lieu de {layout.BLOCK_COUNT}.")]
        problems: list[tuple[int | None, str]] = []
        if len(self._raw[0].split(b"|")) != 7:
            problems.append((0, "Bloc 0 (header) : l'en-tête n'a pas 7 champs."))
        sizes: dict[str, int] = {}
        for block, raw in zip(layout.BLOCKS, self._raw):
            label = f"Bloc {block.index} ({block.name})"
            if block.kind == layout.EMPTY:
                # FMG relit encore le bloc 41 s'il est rempli : tout bloc « vide » rempli est suspect
                if raw:
                    problems.append((block.index, f"{label} : devrait être vide, contient {len(raw)} octets."))
            elif block.kind == layout.SVG:
                if raw and not raw.lstrip().startswith(b"<svg"):
                    problems.append((block.index, f"{label} : ne commence pas par <svg."))
            elif block.kind == layout.JSON:
                try:
                    self.get(block.index)
                except MapError as error:
                    hint = " (NaN n'est pas du JSON : FMG ne relirait pas ce bloc)" if b"NaN" in raw else ""
                    problems.append((block.index, f"{error}{hint}"))
            elif block.kind == layout.CSV:
                try:
                    values = self.get(block.index)
                    csv_dumps(values, block.dtype)  # contrôle de plage
                except (MapError, ValueError) as error:
                    problems.append((block.index, f"{label} : {error}"))
                    continue
                expected = sizes.setdefault(block.per, len(values))
                if len(values) != expected:
                    problems.append((block.index, f"{label} : {len(values)} valeurs, {expected} attendues."))
        return problems

    def structure_problems(self) -> list[str]:
        """Les messages de `structure_report`."""
        return [message for _, message in self.structure_report()]

    # --- Écriture ----------------------------------------------------------------------------

    def _require_writable(self) -> None:
        if not self.writable:
            raise ReadOnlyError(self.read_only_reason or "Carte en lecture seule.")

    def mark_dirty(self, key: int | str) -> None:
        """Déclare qu'un bloc a été modifié. Refusé pour tout bloc que la lib ne doit pas écrire."""
        self._require_writable()
        block = layout.block(key)
        if block.write != layout.WRITE_API:
            hint = (" Seul l'entretien des références y est permis (maintain)."
                    if block.write == layout.WRITE_MAINTENANCE else "")
            raise WriteForbiddenError(
                f"Bloc {block.index} ({block.name}) : catégorie « {layout.CATEGORY_LABELS[block.category]} », "
                f"non éditable.{hint}"
            )
        self.get(block.index)
        self._dirty.add(block.index)

    def maintain(self, key: int | str):
        """Ouvre un bloc à l'entretien des références (D6) et rend son contenu.

        Réservé à la suppression d'une entité : remettre à 0 ses références dans les blocs par
        cellule, retirer ses échanges. Aucune autre écriture n'est légitime ici.
        """
        self._require_writable()
        block = layout.block(key)
        if block.write != layout.WRITE_MAINTENANCE:
            raise WriteForbiddenError(f"Bloc {block.index} ({block.name}) : l'entretien ne le concerne pas.")
        value = self.get(block.index)
        self._dirty.add(block.index)
        return value

    def set(self, key: int | str, value) -> None:
        """Remplace le contenu d'un bloc éditable."""
        self.mark_dirty(key)
        self._cache[layout.index_of(key)] = value

    @property
    def dirty_blocks(self) -> list[int]:
        return sorted(self._dirty)

    def _serialize(self, index: int) -> bytes:
        return self._serialize_value(layout.BLOCKS[index], self._cache[index])

    @staticmethod
    def _serialize_value(block: layout.Block, value) -> bytes:
        if block.kind == layout.JSON:
            return dumps_js(value).encode("utf-8")
        if block.kind == layout.CSV:
            return csv_dumps(value, block.dtype).encode("ascii")
        return value.encode("utf-8")

    def allow_derived(self, key: int | str, entity_id: int, field: str) -> None:
        """Autorise une opération d'édition à écrire UN sous-champ dérivé d'une entité.

        Réservé aux fonctions d'édition de la lib qui reproduisent un effet de FMG : par
        exemple `group` de deux villes après un changement de capitale (`Burgs.setCapital`).
        """
        block = layout.block(key)
        if field not in layout.DERIVED_FIELDS.get(block.name, {}):
            raise ValueError(f"{block.name}.{field} n'est pas un sous-champ dérivé.")
        self._derived_allowed.add((block.index, entity_id, field))

    def _guard_derived(self, index: int) -> None:
        """Refuse tout changement d'un sous-champ dérivé non autorisé (D6) ; note l'économie périmée."""
        block = layout.BLOCKS[index]
        derived = layout.DERIVED_FIELDS.get(block.name, {})
        inputs = _ECONOMY_INPUTS.get(block.name)
        if not derived and inputs is None:
            return
        before, after = loads(self._raw[index]), self._cache[index]
        if inputs == ():  # bloc entièrement « entrée » de l'économie
            if before != after:
                self.stale.add("economy")
            return
        changed = []
        for identifier, old, new in _paired_entities(block.name, before, after):
            for field in derived:
                if (index, identifier, field) in self._derived_allowed:
                    continue
                if _field(old, field) != _field(new, field):
                    changed.append(f"{block.name}[i={identifier}].{field} ({derived[field]})")
            if inputs and any(_economic(field, _field(old, field)) != _economic(field, _field(new, field))
                              for field in inputs):
                self.stale.add("economy")
        if changed:
            more = f" … et {len(changed) - 3} autres" if len(changed) > 3 else ""
            raise WriteForbiddenError(
                f"Sous-champ dérivé modifié, que FMG recalcule (D6) : {', '.join(changed[:3])}{more}. "
                "Rien n'est écrit."
            )

    def to_bytes(self) -> bytes:
        """Le fichier tel qu'il serait écrit. Les blocs non modifiés reprennent leurs octets d'origine.

        Refuse d'écrire un sous-champ dérivé d'un bloc mixte que l'édition n'a pas autorisé
        (`allow_derived`), et ajoute `economy` à `stale` si une entrée de l'économie a changé.
        Une ancienne carte rend le fichier d'origine : sa conversion ne s'écrit jamais.
        """
        if self.converted:
            return b"\r\n".join(self._file_blocks)
        blocks = list(self._raw)
        for index in sorted(self._cache):
            block = layout.BLOCKS[index]
            label = f"Bloc {index} ({block.name})"
            if index not in self._dirty:
                # garde-fou : un objet rendu par get() a-t-il été modifié sans mark_dirty ? On compare
                # à la ré-écriture du bloc d'origine, pour ne pas confondre une écriture autre que
                # celle de FMG (espaces, « 1.0 ») avec une modification.
                if block.kind in (layout.JSON, layout.CSV):
                    current = self._serialize(index)
                    if current == self._raw[index]:
                        continue
                    original = self._serialize_value(block, self._parse(block, self._raw[index]))
                    if current == original:
                        continue
                    raise MapError(
                        f"{label} a été modifié sans passer par l'API (mark_dirty manquant) : "
                        "rien n'est écrit, pour ne pas perdre ni corrompre cette modification."
                    )
                continue
            if block.kind == layout.JSON:
                self._guard_derived(index)
            try:
                data = self._serialize(index)
            except (ValueError, TypeError) as error:
                raise MapError(f"{label} : contenu impossible à écrire : {error}") from None
            if block.kind != layout.JSON and block.name in _ECONOMY_INPUTS and data != self._raw[index]:
                self.stale.add("economy")
            if b"\r" in data or b"\n" in data:
                raise MapError(f"{label} : un saut de ligne brut casserait le découpage du fichier.")
            if block.kind == layout.CSV and data.count(b",") != self._raw[index].count(b","):
                raise MapError(f"{label} : le nombre de cellules a changé.")
            blocks[index] = data
        return b"\r\n".join(blocks)

    def default_output_path(self, now: datetime.datetime | None = None) -> Path:
        """`<nom>_edit-<AAAAMMJJ-HHMM>.map`, à côté de la source (ou dans les sorties du chat)."""
        if self.path is None:
            raise MapError("Carte chargée sans chemin : donne un chemin de sortie.")
        stamp = (now or datetime.datetime.now()).strftime("%Y%m%d-%H%M")
        outputs = Path("/mnt/user-data/outputs")
        folder = outputs if outputs.is_dir() else self.path.parent
        stem = self.path.name
        for suffix in (".gz", ".map"):
            if stem.lower().endswith(suffix):
                stem = stem[: -len(suffix)]
        candidate = folder / f"{stem}_edit-{stamp}.map"
        number = 2
        while candidate.exists():  # deux éditions dans la même minute
            candidate = folder / f"{stem}_edit-{stamp}-{number}.map"
            number += 1
        return candidate

    def save(self, path: str | os.PathLike) -> list[str]:
        """Écrit la carte dans un NOUVEAU fichier et rend les avertissements à montrer à l'utilisateur.

        Refuse le chemin de la source et tout fichier existant : on n'écrase jamais rien.
        """
        self._require_writable()
        target = Path(path)
        if self.path is not None and _same_file(target, self.path):
            raise MapError("Refus d'écrire sur le fichier d'origine : choisis un autre nom.")
        if target.exists():
            raise MapError(f"{target} existe déjà : je n'écrase jamais un fichier. Choisis un autre nom.")
        data = self.to_bytes()
        with open(target, "xb") as stream:  # binaire, et échec si le fichier apparaît entre-temps
            stream.write(data)

        warnings = []
        if "economy" in self.stale:
            warnings.append(STALE_ECONOMY_WARNING)
        if self.version_status == "newer":
            warnings.append(
                f"Carte en version {self.version_text}, plus récente que la version supportée "
                f"({SUPPORTED_VERSION}) : vérifie le résultat dans FMG et pense à lancer azgaars-version."
            )
        if self.container != "plain":
            warnings.append(f"La source était en {self.container} : le fichier écrit est en clair.")
        return warnings


# Entrées de l'économie par bloc : les champs que lit le code économique de FMG
# (`src/model/economy/*.ts`, relevé à C0.2). Les changer rend l'économie périmée (D7).
# `()` : le bloc entier est une entrée.
_ECONOMY_INPUTS: dict[str, tuple[str, ...]] = {
    "states": ("economy.salesTax", "economy.pollTax", "economy.marketFee", "economy.adjustments",
               "economy.budget", "economy.tariffs", "capital", "culture", "removed"),
    "burgs": ("adjustments", "population", "capital", "plaza", "port", "removed", "type", "culture", "cell",
              "x", "y"),
    "cultures": ("type", "removed"),
    "markets": ("centerBurgId",),
    "settings": ("goods",),
    "deals": (),
    "cell_good": (),
    "cell_burg": (),
    "cell_state": (),
    "cell_province": (),
    "cell_culture": (),
    "cell_religion": (),
    "cell_development": (),
}
_MISSING = object()
# Champs d'un bien que le calcul de l'économie ne lit pas (affichage seulement, relevé à C0.3).
_GOOD_DISPLAY_FIELDS = {"name", "icon", "color", "unit", "tags", "visible"}


def _economic(field: str, value):
    """La part d'une entrée que l'économie lit : pour les biens, sans leurs champs d'affichage."""
    if field == "goods" and isinstance(value, list):
        return [{k: v for k, v in good.items() if k not in _GOOD_DISPLAY_FIELDS} if isinstance(good, dict) else good
                for good in value]
    return value


def _field(entity, path: str):
    value = entity
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            return _MISSING
        value = value[part]
    return value


# Tableaux indexés : la position d'une entité est son `i`, et une entité supprimée y reste.
_INDEXED_BLOCKS = {"states", "burgs", "provinces", "cultures", "religions"}


def _paired_entities(block_name: str, before, after):
    """Couples (identifiant, ancienne, nouvelle) des entités de deux versions d'un bloc.

    Les tableaux indexés (états, villes…) sont appariés par position ; les autres (zones,
    marchés, voyages…) toujours par `i`, puisqu'une suppression décale les suivantes. Une entité
    ajoutée est comparée à une entité vide ; une entité retirée n'est pas comparée.
    """
    if isinstance(before, dict) and isinstance(after, dict):
        return [(None, before, after)]
    if not isinstance(before, list) or not isinstance(after, list):
        return []
    if block_name in _INDEXED_BLOCKS:
        return [(k, before[k] if k < len(before) else {}, e) for k, e in enumerate(after)]
    old = {e.get("i"): e for e in before if isinstance(e, dict)}
    return [(e.get("i"), old.get(e.get("i"), {}), e) for e in after if isinstance(e, dict)]


def _same_file(a: Path, b: Path) -> bool:
    try:
        if a.exists() and b.exists():
            return os.path.samefile(a, b)
    except OSError:
        pass
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))
