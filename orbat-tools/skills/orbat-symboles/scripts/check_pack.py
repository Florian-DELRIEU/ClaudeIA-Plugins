#!/usr/bin/env python3
"""Contrôle d'un pack de symboles orbat-mapper (bibliothèque standard seule).

    python3 check_pack.py <pack.json> [<pack2.json> ...]

Vérifie ce qui ferait échouer ou dégrader l'import dans orbat-mapper :
structure de scénario, identifiants uniques, SIDC à 20 chiffres cohérents avec
l'identité et l'échelon annoncés, images SVG carrées en Data URL, ancre dans
[0, 1], unités d'aperçu qui pointent vers des symboles existants.
Code de sortie 0 = aucun problème bloquant.
"""
import base64
import json
import re
import sys

IDENT = {"f": "3", "h": "6", "n": "4", "u": "1"}
ECHELONS = {"00", "11", "12", "13", "14", "15", "16", "17", "18", "21", "22", "23", "24"}
SEP = "--"


def check(path):
    errors, warnings = [], []
    try:
        with open(path, encoding="utf-8") as f:
            pack = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        return [f"lecture impossible : {e}"], []
    if pack.get("type") != "ORBAT-mapper":
        errors.append("type ≠ ORBAT-mapper : ce n'est pas un fichier de scénario")
    meta = pack.get("symbolPack")
    if not meta:
        warnings.append("clé symbolPack absente : fichier utilisable à l'import, mais pas régénérable par le script")
    syms = (pack.get("settings") or {}).get("customSymbols")
    if not isinstance(syms, list) or not syms:
        return errors + ["settings.customSymbols vide ou absent"], warnings
    seen = set()
    for s in syms:
        sid = s.get("id", "")
        where = f"symbole « {sid or '?'} »"
        if not sid or sid in seen:
            errors.append(f"{where} : identifiant vide ou en double")
        seen.add(sid)
        if ":" in sid:
            errors.append(f"{where} : « : » interdit dans l'identifiant (sépare le code custom1:sidc:id)")
        for k in ("name", "src", "sidc"):
            if not s.get(k):
                errors.append(f"{where} : champ {k} manquant")
        sidc = s.get("sidc", "")
        if not re.fullmatch(r"\d{20}", sidc):
            errors.append(f"{where} : SIDC « {sidc} » n'a pas 20 chiffres")
        parts = sid.split(SEP)
        if len(parts) == 3 and re.fullmatch(r"[fhnu]-\d\d", parts[2]):
            ident, ech = parts[2].split("-")
            if sidc[3:4] != IDENT[ident]:
                errors.append(f"{where} : identité du SIDC ({sidc[3:4]}) ≠ variante {ident}")
            if ech not in ECHELONS or sidc[8:10] != ech:
                errors.append(f"{where} : échelon du SIDC ({sidc[8:10]}) ≠ variante {ech}")
        src = s.get("src", "")
        m = re.match(r"data:image/svg\+xml;base64,(.+)$", src, re.S)
        if not m:
            warnings.append(f"{where} : src n'est pas un SVG en Data URL (URL externe ou autre format)")
        else:
            try:
                svg = base64.b64decode(m.group(1)).decode("utf-8")
            except Exception:  # noqa: BLE001
                errors.append(f"{where} : Data URL illisible")
                svg = ""
            vb = re.search(r'viewBox="([^"]+)"', svg)
            if svg and not vb:
                errors.append(f"{where} : SVG sans viewBox")
            elif vb:
                w, h = map(float, re.split(r"[\s,]+", vb.group(1).strip())[2:4])
                if abs(w - h) > 0.01 * max(w, h):
                    errors.append(f"{where} : image non carrée ({w:g}×{h:g}) — orbat-mapper l'étirerait")
        a = s.get("anchor")
        if a is not None and not (isinstance(a, list) and len(a) == 2 and all(0 <= v <= 1 for v in a)):
            errors.append(f"{where} : ancre invalide {a}")
    for side in pack.get("sides", []):
        for g in side.get("groups", []):
            for u in g.get("subUnits", []):
                code = u.get("sidc", "")
                if code.startswith("custom1:") and code.split(":")[-1] not in seen:
                    errors.append(f"unité d'aperçu « {u.get('name')} » : symbole {code.split(':')[-1]} absent")
    size = len(json.dumps(pack)) // 1024
    if size > 1500:
        warnings.append(f"pack de {size} Ko : alourdit chaque scénario qui l'importe en entier")
    return errors, warnings


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    bad = 0
    for p in argv:
        errors, warnings = check(p)
        with open(p, encoding="utf-8") as f:
            n = len((json.load(f).get("settings") or {}).get("customSymbols") or [])
        print(f"{p} : {n} symboles — {len(errors)} erreur(s), {len(warnings)} avertissement(s)")
        for e in errors:
            print("  ERREUR  " + e)
        for w in warnings:
            print("  avert.  " + w)
        bad += bool(errors)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
