"""Réparations sûres d'une sauvegarde FMG abîmée (étape E17).

Seules ces réparations sont faites, parce qu'elles ne demandent aucune décision :

1. fichier compressé en gzip ou encodé en base64 → réécrit en clair ;
2. fins de ligne : fichier tout en LF (éditeur, transfert, git) → CRLF remis entre les blocs, LF
   gardé dans le dessin ; CRLF dans le dessin (bloc 5) ramenés à LF, comme FMG ; CRLF parasite qui
   coupe un bloc JSON en deux → retiré ;
3. `NaN` : dans un bloc JSON, remplacé par `null` (ce que `JSON.stringify` de FMG écrit), jamais à
   l'intérieur d'un texte ; refusé dans les réglages (bloc 1 : FMG remettrait en silence la valeur
   par défaut) et pour des coordonnées ; dans un bloc par cellule, remplacé par 0 (ce que les
   tableaux typés de FMG en font au chargement) ;
4. champ `i` **isolé** d'un état, d'une ville, d'une province, d'une culture ou d'une religion qui
   n'est pas sa position → remis à sa position (FMG désigne ces entités par leur position). Une suite
   d'entités décalées (une entité retirée du milieu du tableau) n'est pas renumérotée : les
   références de la carte suivent peut-être les anciens numéros ;
5. bloc 17 (cellule → ville) en désaccord avec les villes → reconstruit à partir des villes, sauf si
   le bloc 17 place une ville ailleurs que dans la cellule de son champ `cell` (et jamais dans
   celle-ci) : rien ne dit alors lequel des deux est juste.

Tout le reste est déclaré **non réparable** ici, avec le conseil de charger la carte dans FMG (sa
réparation automatique agit au chargement) puis de la ré-enregistrer ; si FMG ne peut pas ouvrir le
fichier (défaut de structure), avec celui de récupérer une sauvegarde (`ADVICE_STRUCTURE`). Une réparation n'écrit un
fichier que si le résultat ne porte plus aucune erreur ; elle n'écrase jamais rien.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import NamedTuple

from . import SUPPORTED_VERSION, layout
from .checks import has_errors, run_checks
from .mapfile import _SVG_RECORD, FmgMap, MapError, _decode_container
from .serialize import loads

__all__ = ["RepairResult", "repair", "repair_file", "ADVICE", "ADVICE_STRUCTURE"]

ADVICE = ("Charge-la dans FMG (sa réparation automatique agit au chargement), puis ré-enregistre-la ; "
          "ce que FMG ne répare pas se corrige dans ses éditeurs.")
ADVICE_STRUCTURE = ("FMG ne pourra pas ouvrir ce fichier : récupère une sauvegarde antérieure, ou l'autosauvegarde "
                    "de FMG, gardée dans le navigateur (Load → browser storage, ou F9).")
INDEXED = ("states", "burgs", "provinces", "cultures", "religions")
# NaN que FMG ne remplacerait pas par une valeur sans conséquence : réglages (bloc 1), où son
# schéma remet en silence la valeur par défaut, et coordonnées, que sa vérification signale
_NAN_REFUSED_KEYS = {"x", "y", "bx", "by"}
_NAN_REFUSED_BLOCKS = {1}


def _scan_json(raw: bytes) -> tuple[list[tuple[int, int, str | None]], bool]:
    """Parcourt un texte JSON jeton par jeton, sans entrer dans les chaînes. Rend les `NaN` et
    `-NaN` trouvés hors des chaînes (début, fin, clé qui les précède), et si le texte se termine à
    l'intérieur d'une chaîne."""
    found: list[tuple[int, int, str | None]] = []
    i, n = 0, len(raw)
    last_string: bytes | None = None
    key: str | None = None
    while i < n:
        c = raw[i]
        if c == 0x22:  # "
            j = i + 1
            while j < n and raw[j] != 0x22:
                j += 2 if raw[j] == 0x5C else 1  # \ échappe le caractère suivant
            if j >= n:
                return found, True
            last_string = raw[i + 1:j]
            i = j + 1
            continue
        if c == 0x3A:  # :
            key = last_string.decode("utf-8", "replace") if last_string is not None else None
        elif c in (0x5B, 0x7B):  # [ {
            key = last_string = None
        for token in (b"-NaN", b"NaN"):
            if raw.startswith(token, i):
                found.append((i, i + len(token), key))
                i += len(token)
                break
        else:
            i += 1
    return found, False


class RepairResult(NamedTuple):
    data: bytes | None       # le fichier réparé, ou None si rien à écrire
    repairs: list[str]       # réparations faites
    remaining: list[str]     # erreurs qui restent (non réparables ici)
    nothing_to_do: bool      # la carte n'avait rien à réparer
    structural: bool = False  # défaut de structure : FMG ne pourra pas ouvrir le fichier

    @property
    def advice(self) -> str | None:
        if not self.remaining:
            return None
        return ADVICE_STRUCTURE if self.structural else ADVICE


def _quote(error) -> str:
    return error.render() if hasattr(error, "render") else str(error)


def _split_lf(content: bytes) -> list[bytes] | None:
    """Fichier dont toutes les fins de ligne sont en LF : les blocs JSON et par cellule n'en
    contiennent jamais (JSON échappe les sauts de ligne), seul le dessin (bloc 5) en a. Les 5
    premières lignes sont donc les blocs 0 à 4, les 51 dernières les blocs 6 à 56, le reste le dessin."""
    lines = content.split(b"\n")
    after = layout.BLOCK_COUNT - 6
    if len(lines) < layout.BLOCK_COUNT:
        return None
    svg = b"\n".join(lines[5:len(lines) - after])
    if svg and not (svg.startswith(b"<svg") and svg.endswith(b"</svg>")):
        return None  # le dessin ne tombe pas à sa place : un bloc manque ou est en trop
    return lines[:5] + [svg] + lines[len(lines) - after:]


def _merge_stray_crlf(blocks: list[bytes], repairs: list[str]) -> list[bytes]:
    """Retire les CRLF parasites qui coupent un bloc JSON, en partant du début : avant le premier
    CRLF parasite, chaque bloc est à sa place dans la table."""
    blocks = list(blocks)
    index = 0
    while len(blocks) > layout.BLOCK_COUNT and index < layout.BLOCK_COUNT:
        block = layout.BLOCKS[index]
        if block.kind == layout.JSON and blocks[index][:1] in (b"[", b"{"):
            merged = blocks[index]
            extra = 0
            while extra < len(blocks) - layout.BLOCK_COUNT:
                try:
                    loads(merged)
                    break
                except ValueError:
                    extra += 1
                    merged = merged + blocks[index + extra]
            else:
                try:
                    loads(merged)
                except ValueError:
                    return blocks  # pas un simple CRLF parasite
            if extra:
                pieces = blocks[index:index + extra + 1]
                in_text = sum(1 for k in range(1, len(pieces)) if _scan_json(b"".join(pieces[:k]))[1])
                blocks[index:index + extra + 1] = [merged]
                note = (f" ; {in_text} était dans un texte (nom, note…), qui perd ce saut de ligne : relis-le"
                        if in_text else "")
                repairs.append(f"Bloc {index} ({block.name}) : {extra} saut(s) de ligne parasite(s) retiré(s){note}.")
        index += 1
    return blocks


def _fix_nan(blocks: list[bytes], repairs: list[str], refusals: list[str]) -> list[bytes]:
    blocks = list(blocks)
    for block in layout.BLOCKS:
        raw = blocks[block.index]
        if b"NaN" not in raw:
            continue
        if block.kind == layout.JSON:
            try:
                loads(raw)
                continue  # NaN dans une chaîne : rien à faire
            except ValueError:
                pass
            found, _ = _scan_json(raw)
            if not found:
                continue
            refused = sorted({key or "?" for _, _, key in found
                              if block.index in _NAN_REFUSED_BLOCKS or key in _NAN_REFUSED_KEYS})
            if refused:
                why = ("FMG remettrait en silence la valeur par défaut" if block.index in _NAN_REFUSED_BLOCKS
                       else "ce sont des coordonnées, que rien ne permet de retrouver")
                refusals.append(f"Bloc {block.index} ({block.name}) : NaN pour {', '.join(refused[:5])} ; {why}. "
                                "Non réparé : la valeur d'origine est perdue, donne-la toi-même.")
                continue
            parts, start = [], 0
            for begin, end, _ in found:
                parts += [raw[start:begin], b"null"]
                start = end
            fixed = b"".join(parts) + raw[start:]
            try:
                loads(fixed)
            except ValueError:
                continue
            blocks[block.index] = fixed
            keys = sorted({key or "?" for _, _, key in found})
            repairs.append(f"Bloc {block.index} ({block.name}) : {len(found)} NaN remplacé(s) par null, comme FMG "
                           f"l'écrirait ({', '.join(keys[:5])}) ; vérifie ces valeurs dans FMG.")
        elif block.kind == layout.CSV:
            values = raw.split(b",")
            count = sum(1 for v in values if v.strip() in (b"NaN", b"-NaN"))
            if count:
                blocks[block.index] = b",".join(b"0" if v.strip() in (b"NaN", b"-NaN") else v for v in values)
                how = ("FMG garderait NaN, que sa vérification signale" if block.dtype == "f32"
                       else "comme les tableaux d'entiers de FMG le liraient")
                repairs.append(f"Bloc {block.index} ({block.name}) : {count} NaN remplacé(s) par 0 ({how}).")
    return blocks


def _fix_indices(m: FmgMap, repairs: list[str], refusals: list[str]) -> None:
    """Remet à sa position le `i` d'une entité isolée (ses voisines sont justes). Une suite
    d'entités décalées, un décalage en fin de tableau ou une ville que le bloc 17 désigne par son
    `i` faux sont laissés tels quels : c'est une entité retirée, et renuméroter réattribuerait en
    silence les références (bloc 17, provinces, marchés, échanges)."""
    cell_burg = m.get("cell_burg")
    for name in INDEXED:
        items = m.get(name)

        def right(k: int) -> bool:
            e = items[k]
            return not isinstance(e, dict) or "i" not in e or e["i"] == k

        wrong = [k for k in range(1, len(items)) if not right(k)]
        if not wrong:
            continue
        fixable, kept = [], []
        for k in wrong:
            e = items[k]
            run = (k > 1 and not right(k - 1)) or (k + 1 < len(items) and not right(k + 1))
            tail = k == len(items) - 1 and e["i"] == k + 1
            cell = e.get("cell")
            follows_i = (name == "burgs" and isinstance(cell, int) and 0 <= cell < len(cell_burg)
                         and cell_burg[cell] == e["i"] != k)
            (kept if run or tail or follows_i else fixable).append(k)
        if fixable:
            m.mark_dirty(name)
            for k in fixable:
                items[k]["i"] = k
            repairs.append(f"{name} : champ i remis à la position pour {len(fixable)} entité(s) isolée(s) "
                           f"(ex. {', '.join(map(str, fixable[:5]))}).")
        if kept:
            first = kept[0]
            refusals.append(
                f"{name} : {len(kept)} entité(s) ont un i qui n'est pas leur position, en suite ou que la carte "
                f"suit (à partir de la position {first}, qui porte i={items[first]['i']}) : une entité a sans doute "
                "été retirée du milieu du tableau. Rien n'est renuméroté, car les références de la carte suivent "
                "peut-être les anciens numéros ; restaure une sauvegarde, ou remets l'entité retirée à sa place.")


def _rebuild_cell_burg(m: FmgMap, repairs: list[str], refusals: list[str]) -> bool:
    """Reconstruit le bloc 17 à partir des villes vivantes ; refuse si deux villes partagent une
    cellule, si une ville est hors de la carte, ou si le bloc 17 place une ville ailleurs que
    dans la cellule de son champ `cell`, et jamais dans celle-ci : c'est peut-être ce champ qui
    est faux, et la géométrie, absente du fichier, ne permet pas de trancher. Une ville absente
    du bloc 17, ou un numéro de ville morte ou inconnue, se corrige sans doute possible."""
    burgs = m.get("burgs")
    n = m.cells
    expected = [0] * n
    for burg in burgs:
        if not isinstance(burg, dict) or not burg.get("i") or burg.get("removed"):
            continue
        cell = burg.get("cell")
        if not isinstance(cell, int) or not 0 <= cell < n or expected[cell]:
            return False
        expected[cell] = burg["i"]
    current = m.get("cell_burg")
    placed: dict[int, list[int]] = {}
    for cell, value in enumerate(current):
        if value:
            placed.setdefault(value, []).append(cell)
    doubtful = []
    for burg in burgs:
        if not isinstance(burg, dict) or not burg.get("i") or burg.get("removed"):
            continue
        cells = placed.get(burg["i"], [])
        if cells and burg["cell"] not in cells:
            doubtful.append(f"ville {burg['i']} : champ cell {burg['cell']}, bloc 17 cellule {cells[0]}")
    if doubtful:
        refusals.append(
            f"Bloc 17 et villes se contredisent sur la cellule de {len(doubtful)} ville(s) "
            f"({'; '.join(doubtful[:5])}) : hors de FMG, rien ne dit lequel est juste. Rien n'est reconstruit ; "
            "vérifie la position de ces villes dans FMG.")
        return False
    if current == expected:
        return True
    changed = sum(1 for a, b in zip(current, expected) if a != b)
    m.maintain("cell_burg")[:] = expected
    repairs.append(f"Bloc 17 (cell_burg) reconstruit à partir des villes : {changed} cellule(s) corrigée(s).")
    return True


def repair(raw: bytes) -> RepairResult:
    """Répare ce qui peut l'être sans risque. Ne lit ni n'écrit aucun fichier."""
    repairs: list[str] = []
    try:
        content, container = _decode_container(raw)
    except MapError as error:
        return RepairResult(None, [], [f"Fichier illisible : {error}"], False)
    if container != "plain":
        repairs.append(f"Fichier {container} décodé : il est réécrit en clair.")

    blocks = content.split(b"\r\n")
    if len(blocks) == 1 and b"\n" in content:
        split = _split_lf(content)
        if split is not None:
            blocks = split
            repairs.append("Fins de ligne : le fichier était tout en LF (éditeur, transfert ou git) ; CRLF remis "
                           "entre les blocs, LF gardé dans le dessin (bloc 5), comme FMG l'écrit.")
    if len(blocks) != layout.BLOCK_COUNT:
        fixed = _SVG_RECORD.sub(lambda match: match.group().replace(b"\r\n", b"\n"), content, count=1)
        if fixed != content:
            blocks = fixed.split(b"\r\n")
            repairs.append("Bloc 5 (svg) : fins de ligne CRLF ramenées à LF, comme FMG.")
    if len(blocks) > layout.BLOCK_COUNT:
        blocks = _merge_stray_crlf(blocks, repairs)
    if len(blocks) != layout.BLOCK_COUNT:
        if len(blocks) == 1 and b"\n" in content:
            why = f"aucune fin de ligne CRLF, et les lignes en LF ne se découpent pas en {layout.BLOCK_COUNT} blocs"
        else:
            why = "un bloc manque, en trop, ou le fichier est coupé"
        return RepairResult(None, repairs, [f"{len(blocks)} blocs au lieu de {layout.BLOCK_COUNT} : {why}."],
                            False, True)
    nan_refusals: list[str] = []
    blocks = _fix_nan(blocks, repairs, nan_refusals)
    if nan_refusals:
        # un NaN dans un bloc JSON empêche FMG de lire le fichier (JSON.parse)
        return RepairResult(None, repairs, nan_refusals, False, True)

    m = FmgMap(b"\r\n".join(blocks))
    if m.version_status != "supported":
        return RepairResult(None, repairs, [m.read_only_reason or f"Version {m.version_text} : rien n'est réparé "
                                            f"hors de la version {SUPPORTED_VERSION}."], False,
                            m.version_status == "unknown")
    structure = m.structure_problems()
    if structure:
        return RepairResult(None, repairs, structure, False, True)

    refusals: list[str] = []
    codes = {d.code for d in run_checks(m) if d.level == "error"}
    if "INDEX_MISMATCH" in codes:
        _fix_indices(m, repairs, refusals)
    if codes & {"burg-cells", "cell-burgs", "REPAIR_BURG_CELL"}:
        _rebuild_cell_burg(m, repairs, refusals)

    data = m.to_bytes()
    final = run_checks(FmgMap(data))
    remaining = refusals + [d.render() for d in final if d.level == "error"]
    if remaining:
        return RepairResult(None, repairs, remaining, False)
    if not repairs:
        return RepairResult(None, [], [], True)
    return RepairResult(data, repairs, [], False)


def repair_file(path: str | os.PathLike, out: str | os.PathLike | None = None) -> tuple[RepairResult, Path | None]:
    """Répare un fichier et écrit le résultat dans un NOUVEAU fichier (`<nom>_repare-<date>.map`
    par défaut). Rend le résultat et le chemin écrit (None si rien n'est écrit)."""
    source = Path(path)
    result = repair(source.read_bytes())
    if result.data is None:
        return result, None
    if out is None:
        import datetime

        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
        outputs = Path("/mnt/user-data/outputs")
        folder = outputs if outputs.is_dir() else source.parent
        stem = source.name
        for suffix in (".gz", ".map"):
            if stem.lower().endswith(suffix):
                stem = stem[: -len(suffix)]
        target = folder / f"{stem}_repare-{stamp}.map"
        number = 2
        while target.exists():
            target = folder / f"{stem}_repare-{stamp}-{number}.map"
            number += 1
    else:
        target = Path(out)
    if target.exists() or (target.resolve() == source.resolve()):
        raise MapError(f"{target} existe déjà : je n'écrase jamais un fichier.")
    with open(target, "xb") as stream:
        stream.write(result.data)
    return result, target
