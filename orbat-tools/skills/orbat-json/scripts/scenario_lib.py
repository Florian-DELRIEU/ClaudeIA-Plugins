#!/usr/bin/env python3
"""
scenario_lib.py — écrire la timeline d'un scénario orbat-mapper.app
(SKILL.md Tâche 10, references/scenario.md).

Bibliothèque (pas de CLI) :
  add_state(unit, t, location=None, *, title=None, via=None, diff=None,
            update=None, hide=False, sidc=None)   -> l'entrée state posée/fusionnée
  remove_from_map(unit, t, title=None)            -> location: null (unité retirée)
  set_events(orbat, [(t, titre), …])               -> événements globaux, triés
  sort_states(orbat)                               -> tri chronologique de tous les state[]
  scenario_issues(orbat)                           -> [(niveau, message)] (repris par validate.py)

Conventions (constatées sur le scénario Günzburg 1805, novembre 2026) :
  - UNE entrée par instant et par unité : add_state fusionne dans l'entrée
    existante de même `t` (titres joints par « ; », diff cumulés) au lieu d'en
    créer une seconde.
  - `location` = [lng, lat] ; on passe ici (lat, lon), l'ordre de lecture humain,
    converti à l'écriture. `via` = points intermédiaires (lat, lon) du trajet.
  - Pertes et consommations : `diff` négatif (`{"personnel": [("INF-F", -30)]}`) ;
    `update` = valeur absolue. Le code doit exister dans le catalogue racine.
  - Unité capturée ou dissoute : la perte d'abord (diff), puis remove_from_map
    à un instant ultérieur — sans perte enregistrée, `location: null` se lit
    « réembarquement / regroupement » (format.md).
  - Toujours finir par sort_states(orbat) : on écrit une timeline par thème
    (pertes, retraite…), pas dans l'ordre chronologique.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbat_lib as ol  # noqa: E402


def _loc(p):
    """(lat, lon) -> [lng, lat] arrondi au µ° (≈ 0,1 m)."""
    lat, lon = p
    return [round(float(lon), 6), round(float(lat), 6)]


def _resources(block):
    """{"personnel": [("CODE", n), …]} -> {"personnel": [{"name", "onHand"}]}."""
    out = {}
    for kind, items in (block or {}).items():
        lst = []
        for item in items:
            if isinstance(item, dict):
                raise TypeError(f"{kind} attend des tuples (code, valeur), pas des dicts : {item!r}")
            code, n = item
            lst.append({"name": code, "onHand": n})
        out[kind] = lst
    return out


def add_state(unit, t, location=None, *, title=None, via=None, diff=None, update=None,
              hide=False, sidc=None):
    """Pose (ou fusionne) l'entrée state de `unit` à l'instant `t` (ISO 8601).

    location : (lat, lon) ou None (position inchangée) ; hide=True écrit
    `location: null` (retrait de la carte). Une entrée existante au même
    instant est complétée : la dernière position l'emporte, les titres sont
    joints, les diff/update s'ajoutent (une même ligne de code est cumulée).
    """
    ol.parse_time(t)  # échoue tout de suite sur un horodatage illisible
    states = unit.setdefault("state", [])
    same = [s for s in states if s.get("t") == t]
    st = same[0] if same else {"id": ol.gen_id(), "t": t}
    if hide:
        st["location"] = None
        st.pop("via", None)
    elif location is not None:
        st["location"] = _loc(location)
    if via:
        st["via"] = [_loc(p) for p in via]
    if title:
        st["title"] = f"{st['title']} ; {title}" if st.get("title") else title
    if sidc:
        st["sidc"] = sidc
    for key, block in (("diff", diff), ("update", update)):
        if not block:
            continue
        cur = st.setdefault(key, {})
        for kind, items in _resources(block).items():
            lst = cur.setdefault(kind, [])
            for it in items:
                prev = next((x for x in lst if x["name"] == it["name"]), None)
                if prev is None:
                    lst.append(it)
                elif key == "diff":
                    prev["onHand"] += it["onHand"]
                else:
                    prev["onHand"] = it["onHand"]
    if not same:
        states.append(st)
    return st


def remove_from_map(unit, t, title=None):
    """Retire l'unité de la carte à `t` (location: null) — après la perte
    qui l'explique, sinon la lecture est « regroupement » (format.md)."""
    return add_state(unit, t, hide=True, title=title)


def set_events(orbat, events):
    """Remplace les événements globaux par [(t, titre)], triés."""
    evs = [{"id": ol.gen_id(), "title": title, "startTime": t} for t, title in events]
    evs.sort(key=lambda e: ol.parse_time(e["startTime"]))
    orbat["events"] = evs
    return evs


def sort_states(orbat):
    """Trie chronologiquement le state[] de chaque unité. Renvoie le nombre
    d'unités dont l'ordre a changé."""
    n = 0
    for u in ol.iter_units(orbat):
        st = u.get("state") or []
        if len(st) > 1:
            new = ol.sorted_states(u)
            if new != st:
                u["state"] = new
                n += 1
    return n


def scenario_issues(orbat):
    """Défauts de timeline : [("WARN"|"ERREUR", message)].

    - états hors ordre chronologique (WARN) ;
    - deux entrées au même instant pour une unité (WARN) ;
    - diff/update sur un code absent du catalogue racine (WARN) ;
    - ressource négative à un instant quelconque (ERREUR : perte supérieure à
      l'effectif) ;
    - position posée après un retrait de la carte sans titre ni perte qui
      l'explique : laissé à l'appréciation (pas signalé).
    """
    out = []
    cats = {k: set(ol.catalog_map(orbat, k)) for k in ("equipment", "personnel", "supplies")}
    for u, path in ol.iter_units(orbat, with_path=True):
        st = u.get("state") or []
        if not st:
            continue
        loc = " > ".join(path + [u.get("name", "?")])
        try:
            keys = [ol.parse_time(s.get("t")) for s in st]
        except (ValueError, TypeError, OverflowError):
            continue  # horodatage illisible : déjà une ERREUR de validate.py
        if keys != sorted(keys):
            out.append(("WARN", f"[{loc}] états hors ordre chronologique — scenario_lib.sort_states()"))
        seen = {}
        for s, k in zip(st, keys):
            if k in seen:
                out.append(("WARN", f"[{loc}] deux entrées state au même instant {s.get('t')} — "
                                    "à fusionner (scenario_lib.add_state le fait)"))
            seen[k] = True
            for key in ("diff", "update"):
                for kind, items in (s.get(key) or {}).items():
                    for it in items or []:
                        if kind in cats and it.get("name") not in cats[kind]:
                            out.append(("WARN", f"[{loc}] {key}.{kind} sur un code hors catalogue : "
                                                f"{it.get('name')!r} ({s.get('t')})"))
        neg = set()
        for kind in ("equipment", "personnel", "supplies"):
            for s in ol.sorted_states(u):
                if not any((s.get(k) or {}).get(kind) for k in ("diff", "update")):
                    continue
                for code, v in ol.resource_at(u, kind, s.get("t")).items():
                    if v < 0 and (kind, code) not in neg:
                        neg.add((kind, code))
                        out.append(("ERREUR", f"[{loc}] {kind} {code!r} négatif ({v}) à {s.get('t')} — "
                                              "perte supérieure à l'effectif"))
    return out
