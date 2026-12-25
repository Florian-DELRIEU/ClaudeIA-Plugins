#!/usr/bin/env python3
"""Repère les notes qu'une modification de carte a pu rendre fausses. Lecture seule.

Usage :
    python fmg_coherence.py "Référence.map" "Actuelle.map"
    python fmg_coherence.py "Référence.map" "Actuelle.map" --seuil 0.05 --json --out constats.json
    python fmg_coherence.py "Actuelle.map"            une seule carte : notes d'État contre effectifs réels

Compare deux sauvegardes entité par entité (par numéro `i`, jamais par nom), traduit chaque
changement en sections de notes à revoir (table de `references/correspondances.md`), puis
cherche dans le texte de TOUTES les notes de la carte actuelle les noms d'entités supprimées ou
renommées. Rend une liste de constats numérotés C-001, C-002… : décisions d'abord, puis par
élément de la carte.

Types de constat : correction (nom ou réglage à reporter), réécriture (passage à reformuler),
décision (point de canon à trancher), à relire (le script ne peut pas juger le texte).

Avec une seule carte, contrôle ce qui est DÉJÀ faux : l'effectif cité par la note de chaque État, contre la somme de
ses régiments. Les notes de formation sont laissées de côté : elles donnent des effectifs théoriques, c'est voulu.

Ne juge pas le sens d'une phrase : il signale où regarder. Le bruit (blocs 0 et 5, géométrie,
voisins, recalculs de surface) est écarté ; une variation de chiffre sous le seuil est ignorée.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

from _common import bootstrap

bootstrap()

from fmg import FmgMap, MapError, analysis, economy, entities, events, military  # noqa: E402

TYPES = ("décision", "correction", "réécriture", "à relire")
KIND_LABEL = {"state": "état", "burg": "ville", "province": "province", "culture": "culture",
              "religion": "religion", "regiment": "formation", "marker": "marqueur", "zone": "zone",
              "event": "événement", "journey": "voyage", "market": "marché", "label": "étiquette"}
MIN_NAME = 4  # un nom plus court donne trop de faux positifs dans le texte


# ---------------------------------------------------------------------------------------------
# Instantané d'une carte : ce qui compte pour les notes, rien d'autre
# ---------------------------------------------------------------------------------------------

def plain(note: str) -> str:
    text = re.sub(r"<[^>]+>", " ", note or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def _top(rows, key):
    return rows[0][key] if rows else None


def snapshot(m) -> dict:
    computed = economy.is_computed(m)
    names = {s["i"]: s.get("name") for s in m.get("states") if isinstance(s, dict) and "i" in s}
    burg_names = {b["i"]: b.get("name") for b in m.get("burgs") if isinstance(b, dict) and "i" in b}
    snap: dict = {"state": {}, "burg": {}, "province": {}, "culture": {}, "religion": {},
                  "regiment": {}, "marker": {}, "zone": {}, "event": {}, "diplomacy": {}, "notes": []}
    for s in entities.states(m):
        fin = s.get("economy") or {}
        snap["state"][s["i"]] = {
            "name": s.get("name"), "fullName": s.get("fullName"), "formName": s.get("formName"),
            "form": s.get("form"), "type": s.get("type"),
            "capital": burg_names.get(s.get("capital")), "capitalId": s.get("capital"),
            "population": entities.state_inhabitants(m, s),
            "provinces": len(analysis.state_provinces(m, s)), "burgs": s.get("burgs"),
            "regiments": len(s.get("military") or []), "troops": military.state_troops(m, s),
            "culture": _top(analysis.dominant_cultures(m, s, 1), "culture"),
            "religion": _top(analysis.dominant_religions(m, s, 1), "religion"),
            "salesTax": fin.get("salesTax"), "pollTax": fin.get("pollTax"),
            "budget": fin.get("budget"), "adjustments": fin.get("adjustments"),
            "tariffs": fin.get("tariffs"), "alert": s.get("alert"),
            "treasury": fin.get("treasury") if computed else None,
            "note": s.get("note", ""),
        }
        relations = s.get("diplomacy") or []
        for j, rel in enumerate(relations):
            if j and j != s["i"]:
                snap["diplomacy"][(s["i"], j)] = rel
    for b in entities.burgs(m):
        snap["burg"][b["i"]] = {"name": b.get("name"), "state": b.get("state") or 0,
                                "capital": bool(b.get("capital")), "population": entities.burg_inhabitants(m, b),
                                "port": bool(b.get("port")), "culture": b.get("culture"), "note": b.get("note", "")}
    for p in entities.provinces(m):
        snap["province"][p["i"]] = {"name": p.get("name"), "fullName": p.get("fullName"),
                                    "formName": p.get("formName"), "state": p.get("state"),
                                    "capital": burg_names.get(p.get("burg")), "note": p.get("note", "")}
    for c in entities.cultures(m):
        snap["culture"][c["i"]] = {"name": c.get("name"), "type": c.get("type"),
                                   "development": c.get("development"), "note": c.get("note", "")}
    for r in entities.religions(m):
        snap["religion"][r["i"]] = {"name": r.get("name"), "type": r.get("type"), "form": r.get("form"),
                                    "deity": r.get("deity"), "note": r.get("note", "")}
    for g in military.regiments(m):
        snap["regiment"][f"{g['state']}-{g['i']}"] = {
            "name": g.get("name"), "state": g["state"], "stateName": g.get("stateName"),
            "troops": g.get("troops"), "units": g.get("units"), "naval": g.get("naval"),
            "cell": g.get("cell"), "note": g.get("note", "")}
    for k in m.get("markers") or []:
        if isinstance(k, dict) and "i" in k:
            snap["marker"][k["i"]] = {"name": k.get("name"), "type": k.get("type"), "cell": k.get("cell"),
                                      "note": k.get("note", "")}
    for z in m.get("zones") or []:
        if isinstance(z, dict) and "i" in z:
            snap["zone"][z["i"]] = {"name": z.get("name"), "type": z.get("type"),
                                    "cells": len(z.get("cells") or []), "hidden": bool(z.get("hidden")),
                                    "note": z.get("note", "")}
    for e in events.events(m):
        snap["event"][e.get("i")] = {"name": e.get("name"), "type": e.get("type"), "start": e.get("start"),
                                     "end": e.get("end"), "winner": e.get("winner"),
                                     "states": sorted(events.states_of(e)), "generated": bool(e.get("auto")),
                                     "note": e.get("note", "")}
    from fmg import annotations  # noqa: E402  (import tardif : seul usage)
    snap["notes"] = annotations.notes(m)
    snap["stateNames"] = names
    return snap


# ---------------------------------------------------------------------------------------------
# Constats
# ---------------------------------------------------------------------------------------------

class Findings:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, kind, ident, name, section, constat, ftype, skills, note_changed=None, extra=None):
        assert ftype in TYPES, ftype
        self.items.append({"kind": kind, "id": ident, "name": name, "section": section, "constat": constat,
                           "type": ftype, "skills": skills, "noteChanged": note_changed, **(extra or {})})

    def numbered(self) -> list[dict]:
        order = {"state": 0, "regiment": 1, "province": 2, "burg": 3, "culture": 4, "religion": 5,
                 "marker": 6, "zone": 7, "event": 8}
        items = sorted(self.items, key=lambda f: (f["type"] != "décision", order.get(f["kind"], 9),
                                                  str(f["name"]), f["type"] == "à relire"))
        for n, item in enumerate(items, 1):
            item["ref"] = f"C-{n:03d}"
        return items


def fmt(value) -> str:
    if isinstance(value, float):
        value = round(value, 3)
    if isinstance(value, int) and abs(value) >= 1000:
        return f"{value:,}".replace(",", " ")
    return json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else str(value)


def moved(a, b, seuil) -> bool:
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        return a != b
    if a == b:
        return False
    base = max(abs(a), abs(b))
    return base > 0 and abs(a - b) / base >= seuil


def note_changed(before: dict, after: dict, kind, ident) -> bool | None:
    a, b = before[kind].get(ident), after[kind].get(ident)
    if a is None or b is None:
        return None
    return a.get("note", "") != b.get("note", "")


def cites_number(note: str, value) -> bool:
    """La note cite-t-elle ce chiffre (écrit 12345, 12 345, 12.345 ou 12,345) ?"""
    if not isinstance(value, (int, float)) or value < 100:
        return False
    n = int(round(value))
    raw = str(n)
    groups = f"{n:,}"
    variants = {raw, groups.replace(",", " "), groups.replace(",", " "), groups.replace(",", " "),
                groups.replace(",", "."), groups}
    text = plain(note)
    return any(re.search(rf"(?<![\d.,]){re.escape(v)}(?![\d])", text) for v in variants)


def compare_states(before, after, f: Findings, seuil):
    sn_a, sn_b = before["state"], after["state"]
    # une culture ou une religion seulement renommée n'est pas un changement de dominante
    renames = {kind: {a["name"]: after[kind][i]["name"] for i, a in before[kind].items() if i in after[kind]}
               for kind in ("culture", "religion")}
    for i, a in sn_a.items():
        if i not in sn_b:
            # qui a récupéré ses provinces ?
            heirs = {after["province"][p]["state"] for p, pa in before["province"].items()
                     if pa.get("state") == i and p in after["province"]}
            heirs |= {after["burg"][b]["state"] for b, ba in before["burg"].items()
                      if ba.get("state") == i and b in after["burg"]}
            heirs = sorted(heirs - {i, 0, None})
            heir_names = ", ".join(after["stateNames"].get(h, f"état {h}") for h in heirs) or "personne"
            f.add("state", i, a["name"], "toute la note",
                  f"état supprimé ; provinces passées à : {heir_names}", "décision", ["azgaars-note"],
                  extra={"heirs": heirs})
    for i, b in sn_b.items():
        a = sn_a.get(i)
        nc = note_changed(before, after, "state", i)
        if a is None:
            f.add("state", i, b["name"], "toute la note", "nouvel état (aucune note de référence)",
                  "à relire", ["azgaars-note"], nc)
            continue
        for key, label in (("name", "nom"), ("fullName", "nom complet"), ("formName", "forme"), ("form", "type de régime")):
            if a[key] != b[key]:
                f.add("state", i, b["name"], "en-tête", f"{label} : {fmt(a[key])} → {fmt(b[key])}",
                      "correction", ["azgaars-editer", "azgaars-note"], nc)
        if a["capitalId"] != b["capitalId"]:
            f.add("state", i, b["name"], "identité (capitale)", f"capitale : {a['capital']} → {b['capital']}",
                  "correction", ["azgaars-note"], nc)
        terr = []
        for key, label in (("provinces", "provinces"), ("burgs", "villes")):
            if a[key] != b[key]:
                terr.append(f"{label} {fmt(a[key])} → {fmt(b[key])}")
        if moved(a["population"], b["population"], seuil):
            terr.append(f"population {fmt(a['population'])} → {fmt(b['population'])} h")
        if terr:
            ftype = "correction" if cites_number(b["note"], a["population"]) else "réécriture"
            f.add("state", i, b["name"], "territoire et population", " ; ".join(terr), ftype, ["azgaars-note"], nc)
        army = []
        if a["regiments"] != b["regiments"]:
            army.append(f"formations {a['regiments']} → {b['regiments']}")
        if moved(a["troops"], b["troops"], seuil):
            army.append(f"effectif total {fmt(a['troops'])} → {fmt(b['troops'])} h")
        if army:
            ftype = "réécriture" if a["regiments"] != b["regiments"] else "à relire"
            if cites_number(b["note"], a["troops"]):
                ftype = "correction"
            f.add("state", i, b["name"], "armée", " ; ".join(army), ftype, ["azgaars-militaire", "azgaars-note"], nc)
        if a["alert"] != b["alert"]:
            f.add("state", i, b["name"], "armée", f"alerte de guerre : {fmt(a['alert'])} → {fmt(b['alert'])}",
                  "à relire", ["azgaars-note"], nc)
        eco = [f"{label} {fmt(a[key])} → {fmt(b[key])}" for key, label in
               (("salesTax", "taxe sur les ventes"), ("pollTax", "capitation"))
               if a[key] != b[key]]
        if a["budget"] != b["budget"]:
            eco.append("budget modifié")
        if a["adjustments"] != b["adjustments"]:
            eco.append("ajustements de revenu modifiés")
        if _manual_tariffs(a["tariffs"]) != _manual_tariffs(b["tariffs"]):
            eco.append("tarifs ou embargos modifiés")
        if eco:
            f.add("state", i, b["name"], "économie et finances", " ; ".join(eco), "correction",
                  ["azgaars-economie", "azgaars-note"], nc)
        if moved(a["treasury"], b["treasury"], seuil) and a["treasury"] is not None and b["treasury"] is not None:
            f.add("state", i, b["name"], "finances (chiffres datés)",
                  f"trésor {fmt(a['treasury'])} → {fmt(b['treasury'])} (recalcul de FMG)", "à relire",
                  ["azgaars-economie"], nc)
        soc = [f"{label} dominante : {a[key]} → {b[key]}" for key, label in
               (("culture", "culture"), ("religion", "religion"))
               if a[key] != b[key] and renames[key].get(a[key]) != b[key]]
        if soc:
            f.add("state", i, b["name"], "société", " ; ".join(soc), "réécriture", ["azgaars-note"], nc)


def _manual_tariffs(tariffs):
    """Les tarifs vers un état supprimé disparaissent seuls : on ne garde que ce que Florian règle,
    sans la liste des états visés (recalculée par FMG)."""
    if not isinstance(tariffs, list):
        return tariffs
    return [{k: v for k, v in t.items() if k != "states"} if isinstance(t, dict) else t for t in tariffs]


def compare_diplomacy(before, after, f: Findings):
    names = after["stateNames"]
    alive = set(after["state"]) & set(before["state"])
    new_events = [e for i, e in after["event"].items() if i not in before["event"]]
    seen = set()
    for (i, j), rel in after["diplomacy"].items():
        if i not in alive or j not in alive or (min(i, j), max(i, j)) in seen:
            continue
        old_ij, old_ji = before["diplomacy"].get((i, j)), before["diplomacy"].get((j, i))
        new_ij, new_ji = rel, after["diplomacy"].get((j, i))
        if (old_ij, old_ji) == (new_ij, new_ji):
            continue
        seen.add((min(i, j), max(i, j)))
        explained = any(i in e["states"] and j in e["states"] for e in new_events)
        constat = (f"{names.get(i)} envers {names.get(j)} : {old_ij} → {new_ij} ; "
                   f"{names.get(j)} envers {names.get(i)} : {old_ji} → {new_ji}")
        ftype = "réécriture" if explained else "décision"
        for s in (i, j):
            f.add("state", s, names.get(s), "diplomatie", constat, ftype, ["azgaars-note", "azgaars-editer"],
                  note_changed(before, after, "state", s),
                  {"explainedByEvent": explained})


def compare_provinces_and_burgs(before, after, f: Findings, seuil):
    names_a, names_b = before["stateNames"], after["stateNames"]
    transfers: dict[tuple, list[str]] = {}
    for i, b in after["province"].items():
        a = before["province"].get(i)
        nc = note_changed(before, after, "province", i)
        if a is None:
            continue
        if a["state"] != b["state"]:
            transfers.setdefault((a["state"], b["state"]), []).append(b["name"])
            if b["note"]:
                f.add("province", i, b["name"], "toute la note",
                      f"passée de {names_a.get(a['state'])} à {names_b.get(b['state'])}", "réécriture",
                      ["azgaars-note"], nc)
        for key, label in (("name", "nom"), ("fullName", "nom complet"), ("formName", "forme")):
            if a[key] != b[key]:
                f.add("province", i, b["name"], "en-tête", f"{label} : {fmt(a[key])} → {fmt(b[key])}",
                      "correction", ["azgaars-editer", "azgaars-note"], nc)
        if a["capital"] != b["capital"] and b["note"]:
            f.add("province", i, b["name"], "capitale", f"{a['capital']} → {b['capital']}", "correction",
                  ["azgaars-note"], nc)
    for i, a in before["province"].items():
        if i not in after["province"] and a["note"]:
            f.add("province", i, a["name"], "toute la note", "province supprimée (sa note disparaît avec elle)",
                  "à relire", ["azgaars-note"])
    for (src, dst), provs in transfers.items():
        for s, role in ((src, "cède"), (dst, "reçoit")):
            if s in after["state"]:
                f.add("state", s, names_b.get(s), "territoire",
                      f"{role} {len(provs)} province(s) ({'cédées à' if role == 'cède' else 'venues de'} "
                      f"{names_b.get(dst if role == 'cède' else src) or names_a.get(dst if role == 'cède' else src)}) : "
                      + ", ".join(sorted(provs)[:8]) + (" …" if len(provs) > 8 else ""),
                      "réécriture", ["azgaars-note"], note_changed(before, after, "state", s))
    for i, b in after["burg"].items():
        a = before["burg"].get(i)
        if a is None:
            continue
        nc = note_changed(before, after, "burg", i)
        if a["name"] != b["name"]:
            f.add("burg", i, b["name"], "en-tête", f"nom : {a['name']} → {b['name']}", "correction",
                  ["azgaars-editer", "azgaars-note"], nc)
        if not b["note"]:
            continue
        if a["state"] != b["state"]:
            f.add("burg", i, b["name"], "appartenance",
                  f"passée de {names_a.get(a['state'])} à {names_b.get(b['state'])}", "réécriture", ["azgaars-note"], nc)
        if a["capital"] != b["capital"]:
            f.add("burg", i, b["name"], "rôle", "n'est plus capitale" if a["capital"] else "devient capitale",
                  "réécriture", ["azgaars-note"], nc)
        if moved(a["population"], b["population"], seuil) and cites_number(b["note"], a["population"]):
            f.add("burg", i, b["name"], "population", f"{fmt(a['population'])} → {fmt(b['population'])} h",
                  "correction", ["azgaars-note"], nc)


def compare_named(kind, before, after, f: Findings, fields):
    for i, b in after[kind].items():
        a = before[kind].get(i)
        if a is None:
            continue
        nc = note_changed(before, after, kind, i)
        for key, label in fields:
            if a.get(key) != b.get(key):
                section = "en-tête" if key == "name" else "identité"
                f.add(kind, i, b["name"], section, f"{label} : {fmt(a.get(key))} → {fmt(b.get(key))}",
                      "correction", ["azgaars-editer", "azgaars-note"] if kind in ("culture", "religion")
                      else ["azgaars-annotations", "azgaars-note"], nc)
    for i, a in before[kind].items():
        if i not in after[kind] and a.get("note"):
            f.add(kind, i, a["name"], "toute la note", f"{KIND_LABEL[kind]} supprimé(e) avec sa note", "à relire",
                  ["azgaars-note"])


def regiment_transfers(before, after) -> dict:
    """Formation disparue d'un état et apparue sous le même nom dans un autre : un transfert, pas
    une dissolution suivie d'une création. Rend {ancienne clé: nouvelle clé}."""
    gone = {k: a for k, a in before["regiment"].items() if k not in after["regiment"]}
    new = {k: b for k, b in after["regiment"].items() if k not in before["regiment"]}
    pairs = {}
    for k, a in gone.items():
        for k2, b in new.items():
            if k2 not in pairs.values() and a["name"] == b["name"] and a["naval"] == b["naval"]:
                pairs[k] = k2
                break
    return pairs


def compare_regiments(before, after, f: Findings, seuil):
    transfers = regiment_transfers(before, after)
    for old_key, new_key in transfers.items():
        a, b = before["regiment"][old_key], after["regiment"][new_key]
        f.add("regiment", new_key, b["name"], "bannière et organisation",
              f"transférée de {a['stateName']} à {b['stateName']} (ancienne clé {old_key}) : vérifier l'échelon "
              "qui la regroupe (« Fait partie de… »)", "à relire", ["azgaars-note"],
              a["note"] != b["note"], {"from": old_key})
    for key, a in before["regiment"].items():
        if key in transfers:
            continue
        if key not in after["regiment"]:
            f.add("regiment", key, a["name"], "toute la note", f"formation dissoute ({a['stateName']})",
                  "à relire" if not a["note"] else "décision", ["azgaars-militaire", "azgaars-note"])
    for key, b in after["regiment"].items():
        if key in transfers.values():
            continue
        a = before["regiment"].get(key)
        nc = note_changed(before, after, "regiment", key)
        if a is None:
            f.add("regiment", key, b["name"], "toute la note",
                  f"nouvelle formation ({b['stateName']}, {fmt(b['troops'])} h)" + ("" if b["note"] else ", sans note"),
                  "à relire", ["azgaars-militaire", "azgaars-note"], nc)
            continue
        if a["name"] != b["name"]:
            f.add("regiment", key, b["name"], "bannière", f"nom : {a['name']} → {b['name']}", "correction",
                  ["azgaars-note"], nc)
        if moved(a["troops"], b["troops"], seuil) or a["units"] != b["units"] and moved(
                sum((a["units"] or {}).values()), sum((b["units"] or {}).values()), seuil):
            f.add("regiment", key, b["name"], "composition",
                  f"effectif {fmt(a['troops'])} → {fmt(b['troops'])} h (la note garde les effectifs théoriques ; "
                  "à corriger seulement si le changement est permanent)", "à relire", ["azgaars-note"], nc)


def compare_events(before, after, f: Findings):
    names = after["stateNames"]
    for i, b in after["event"].items():
        a = before["event"].get(i)
        who = ", ".join(names.get(s, f"état {s}") for s in b["states"][:6])
        if a is None:
            if b["generated"]:
                continue
            for s in b["states"]:
                if s in after["state"]:
                    f.add("state", s, names.get(s), "événements récents",
                          f"nouvel événement « {b['name']} » ({b['type']}, {b['start']})", "à relire",
                          ["azgaars-note"], note_changed(before, after, "state", s), {"event": i})
            f.add("event", i, b["name"], "fichier d'événement",
                  f"nouvel événement ({b['type']}, {b['start']}, {who}) : vérifier qu'un fichier existe dans evenements/",
                  "à relire", ["azgaars-note"], note_changed(before, after, "event", i))
            continue
        if a.get("end") != b.get("end") and b.get("end"):
            f.add("event", i, b["name"], "note", f"terminé le {b['end']}", "à relire", ["azgaars-note"],
                  note_changed(before, after, "event", i))
        if a.get("winner") != b.get("winner"):
            f.add("event", i, b["name"], "note", f"vainqueur : {a.get('winner')} → {b.get('winner')}", "correction",
                  ["azgaars-note"], note_changed(before, after, "event", i))


def stale_mentions(before, after, f: Findings, only_current: bool = False):
    """Noms d'entités supprimées ou renommées encore présents dans les notes actuelles."""
    targets: list[tuple[str, object, str, str]] = []  # (kind, id, ancien nom, raison)
    for kind in ("state", "burg", "province", "culture", "religion", "regiment", "marker", "zone"):
        for i, a in before[kind].items():
            old = a.get("name") or ""
            if len(old) < MIN_NAME:
                continue
            b = after[kind].get(i)
            if b is None:
                targets.append((kind, i, old, "supprimé(e)"))
            elif b.get("name") != old:
                targets.append((kind, i, old, f"renommé(e) en {b.get('name')}"))
    # un nom encore porté par une entité vivante n'est pas « périmé »
    alive = {e.get("name") for kind in ("state", "burg", "province", "culture", "religion", "regiment",
                                        "marker", "zone") for e in after[kind].values()}
    for note in after["notes"]:
        text = plain(note["note"])
        for kind, i, old, why in targets:
            if old in alive:
                continue
            if note["kind"] == kind and str(note["id"]) == str(i):
                continue  # la note de l'entité elle-même est traitée ailleurs
            if old in (note.get("name") or ""):
                continue  # une formation « Rocia » cite forcément Rocia
            hits = len(re.findall(rf"(?<!\w){re.escape(old)}(?!\w)", text))
            if hits:
                f.add(note["kind"], note["id"], note["name"], "mentions",
                      f"cite {hits} fois « {old} » ({KIND_LABEL[kind]} {why})", "à relire", ["azgaars-note"],
                      extra={"mention": old})



# ---------------------------------------------------------------------------------------------
# Une seule carte : ce que la note affirme contre ce que la carte contient
# ---------------------------------------------------------------------------------------------

_NOMBRE = r"(?<![\d.,])(\d{1,3}(?:[ .,]\d{3})+|\d+)(?![\d.,]*\d)"
_EFFECTIF = re.compile(rf"{_NOMBRE} (?:hommes|soldats|militaires|combattants)\b"
                       rf"|\beffectifs?(?: total| totaux| actuels?)?(?: est| sont)?(?: de| :)? ?{_NOMBRE}(?! ?%)", re.I)
MIN_EFFECTIF = 100  # en dessous, le chiffre parle d'une garde ou d'une unité, pas de l'armée


def cited_troops(note: str) -> list[int]:
    """Effectifs cités par une note (« 4 538 soldats », « effectif total : 4 538 »), sans doublon."""
    values = [int(re.sub(r"\D", "", a or b)) for a, b in _EFFECTIF.findall(plain(note))]
    return list(dict.fromkeys(v for v in values if v >= MIN_EFFECTIF))


def check_single(snap: dict, f: Findings, seuil) -> tuple[int, int]:
    """Signale une note d'État dont aucun effectif cité n'approche le total réel. Rend (notes contrôlées, notes d'État)."""
    noted = checked = 0
    for i, s in snap["state"].items():
        if not s["note"]:
            continue
        noted += 1
        cited = cited_troops(s["note"])
        if not cited:
            continue
        checked += 1
        if any(not moved(v, s["troops"], seuil) for v in cited):
            continue
        f.add("state", i, s["name"], "armée",
              f"la note cite {', '.join(fmt(v) for v in cited[:4])} h ; les régiments de la carte en totalisent "
              f"{fmt(s['troops'])}", "correction" if len(cited) == 1 else "à relire",
              ["azgaars-note", "azgaars-militaire"], extra={"cited": cited, "actual": s["troops"]})
    return checked, noted


# ---------------------------------------------------------------------------------------------

def render(items: list[dict], title: str, nothing: str = "Aucun changement qui touche les notes.") -> str:
    lines = [f"Constats : {title}", ""]
    if not items:
        return "\n".join(lines + [nothing])
    counts = {t: sum(1 for i in items if i["type"] == t) for t in TYPES}
    lines.append(" · ".join(f"{t} : {n}" for t, n in counts.items() if n))
    lines.append("")
    for it in items:
        flag = " [note déjà modifiée depuis la référence]" if it.get("noteChanged") else ""
        lines.append(f"{it['ref']} | {it['type']} | {KIND_LABEL.get(it['kind'], it['kind'])} {it['id']} "
                     f"« {it['name']} » | {it['section']} | {it['constat']} | {', '.join(it['skills'])}{flag}")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Repère les notes à mettre à jour entre deux sauvegardes FMG.")
    parser.add_argument("reference", help="carte de référence (avant), ou la seule carte à contrôler")
    parser.add_argument("actuelle", nargs="?", help="carte actuelle (après) ; absente : contrôle d'une seule carte")
    parser.add_argument("--seuil", type=float, default=0.05, help="variation relative ignorée en dessous (0.05 = 5 %%)")
    parser.add_argument("--json", action="store_true", help="sortie JSON")
    parser.add_argument("--out", type=Path, help="écrit la sortie dans un NOUVEAU fichier .json ou .txt")
    args = parser.parse_args(argv)
    try:
        ma = FmgMap.load(args.reference)
        mb = FmgMap.load(args.actuelle) if args.actuelle else ma
        for carte in (ma, mb):
            if not carte.readable:
                raise MapError(carte.read_only_reason or "carte illisible.")
        if min(ma.version, mb.version) < (1, 159, 0) <= max(ma.version, mb.version):
            raise MapError(f"les cartes sont en {ma.version_text} et {mb.version_text} : avant la 1.159, l'histoire n'avait "
                           "pas la même forme et chaque guerre passerait pour un changement. Ré-enregistre la plus "
                           "ancienne dans FMG.")
        after = snapshot(mb)
        before = snapshot(ma) if args.actuelle else after
    except MapError as error:
        print(f"ERREUR : {error}", file=sys.stderr)
        return 2
    f = Findings()
    if not args.actuelle:
        checked, noted = check_single(after, f, args.seuil)
        scope = f"{checked} note(s) d'État sur {noted} citent un effectif"
        return output(f.numbered(), f"{Path(args.reference).name}, seule ({scope})",
                      "Ces effectifs correspondent aux régiments de la carte." if checked else "Rien à contrôler.", args)
    compare_states(before, after, f, args.seuil)
    compare_diplomacy(before, after, f)
    compare_provinces_and_burgs(before, after, f, args.seuil)
    compare_named("culture", before, after, f, (("name", "nom"), ("type", "type")))
    compare_named("religion", before, after, f, (("name", "nom"), ("type", "type"), ("form", "forme"),
                                                 ("deity", "divinité")))
    compare_named("marker", before, after, f, (("name", "nom"), ("type", "type"), ("cell", "position")))
    compare_named("zone", before, after, f, (("name", "nom"), ("type", "type"), ("hidden", "masquée")))
    compare_regiments(before, after, f, args.seuil)
    compare_events(before, after, f)
    stale_mentions(before, after, f)
    return output(f.numbered(), f"{Path(args.reference).name} → {Path(args.actuelle).name}",
                  "Aucun changement qui touche les notes.", args)


def output(items: list[dict], title: str, nothing: str, args) -> int:
    text = json.dumps(items, ensure_ascii=False, indent=1, default=str) if args.json else render(items, title, nothing)
    if args.out:
        if args.out.suffix.lower() not in (".json", ".txt"):
            print("REFUS : la sortie s'écrit en .json ou .txt.", file=sys.stderr)
            return 2
        try:
            with open(args.out, "x", encoding="utf-8", errors="backslashreplace") as stream:
                stream.write(text)
        except FileExistsError:
            print(f"REFUS : {args.out} existe déjà ; je n'écrase jamais un fichier.", file=sys.stderr)
            return 2
        print(f"{len(items)} constat(s) écrits dans {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
