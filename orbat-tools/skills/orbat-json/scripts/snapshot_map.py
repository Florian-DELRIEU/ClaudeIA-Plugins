#!/usr/bin/env python3
"""
snapshot_map.py — contrôle visuel d'un scénario : page HTML (Leaflet + fond
OSM) des unités positionnées à un ou plusieurs instants. SKILL.md Tâche 10.

    python3 snapshot_map.py ORBAT.json --out controle.html
    python3 snapshot_map.py ORBAT.json --at 1805-10-09T09:00:00+01:00 --at 1805-10-09T16:45:00+01:00

Sans --at : un instant par événement global, plus l'heure de départ du
scénario. La page propose un bouton par instant ; chaque unité placée est un
point à la couleur de son camp, étiqueté par son shortName (à défaut, son
nom) préfixé par sa formation mère — « 20e/1er BT » se lit sans ambiguïté.
`--trajets` trace aussi le `via` de la dernière étape de chaque unité.

C'est le contrôle qui trouve ce que validate.py ne voit pas : une unité du
mauvais côté d'une rivière, un bataillon resté à l'ancienne position, deux
unités au même point. Publier la page en artifact (ou l'ouvrir dans le
navigateur) et la regarder instant par instant, zoomée sur les ponts et les
berges.
"""
import argparse
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import orbat_lib as ol  # noqa: E402

DEFAULT_COLORS = ["#2b6cb0", "#c53030", "#2f855a", "#b7791f", "#6b46c1"]


def _label(u, path):
    own = (u.get("shortName") or u.get("name") or "?").replace(" Ø", "")
    parent = path[-1] if path else ""
    tag = parent.split()[0] if parent and parent[0].isdigit() else ""
    return f"{tag}/{own}" if tag else own


def snapshots(orbat, instants, trajets=False):
    """{instant: [[lat, lon, indice_camp, étiquette, titre, via]]} pour les unités placées."""
    sides = [s.get("name") for s in orbat.get("sides", [])]
    out = {}
    for t in instants:
        rows = []
        for u, path in ol.iter_units(orbat, with_path=True):
            pos = ol.position_at(u, t)
            if not pos:
                continue
            title, via = "", []
            for st in ol.sorted_states(u):
                if ol._time_key(st.get("t")) > ol.parse_time(t):
                    break
                if st.get("title"):
                    title = f"{st['t'][11:16]} {st['title']}"
                if "location" in st:
                    via = st.get("via") or []
            side = sides.index(path[0]) if path and path[0] in sides else 0
            pts = [[p[1], p[0]] for p in via] if trajets else []
            rows.append([round(pos[1], 6), round(pos[0], 6), side, _label(u, path), title, pts])
        out[t] = rows
    return out


def default_instants(orbat):
    ts = [orbat.get("startTime")] + [e.get("startTime") for e in orbat.get("events", []) or []]
    ts = [t for t in ts if t]
    uniq = sorted(set(ts), key=ol.parse_time)
    return uniq or [None]


PAGE = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
<style>
:root{--bg:#f7f7f5;--fg:#1d1d1b;--muted:#5f5f5a;--line:#d8d8d2;--accent:#2b6cb0}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#161615;--fg:#ecece8;--muted:#a3a39c;--line:#3a3a36;--accent:#7fb2e5}}
:root[data-theme="dark"]{--bg:#161615;--fg:#ecece8;--muted:#a3a39c;--line:#3a3a36;--accent:#7fb2e5}
html,body{margin:0;height:100%;background:var(--bg);color:var(--fg);font:14px/1.4 system-ui,sans-serif}
header{padding:10px 16px;border-bottom:1px solid var(--line)}
h1{font-size:16px;margin:0 0 6px}
#t{display:flex;flex-wrap:wrap;gap:6px}
#t button{border:1px solid var(--line);background:transparent;color:var(--fg);border-radius:6px;padding:4px 10px;cursor:pointer}
#t button.on{background:var(--accent);border-color:var(--accent);color:#fff}
#info{color:var(--muted);font-size:12px;margin-top:6px}
#m{height:calc(100% - 92px)}
.lbl{font:11px system-ui,sans-serif;font-weight:600;background:none;border:none;box-shadow:none;color:#111;text-shadow:0 0 3px #fff}
</style></head><body>
<header><h1>__TITLE__</h1><div id="t"></div><div id="info"></div></header>
<div id="m"></div>
<script>
var S=__DATA__, C=__COLORS__, SIDES=__SIDES__;
var m=L.map('m'), lay=L.layerGroup().addTo(m), first=true;
L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap'}).addTo(m);
function show(k,btn){
  lay.clearLayers(); var b=[];
  S[k].forEach(function(r){
    var c=C[r[2]%C.length];
    if(r[5].length){L.polyline(r[5].concat([[r[0],r[1]]]),{color:c,weight:2,dashArray:'4 4',opacity:.7}).addTo(lay);}
    L.circleMarker([r[0],r[1]],{radius:6,color:c,fillColor:c,fillOpacity:.85,weight:1})
      .bindTooltip(r[3],{permanent:true,direction:'right',className:'lbl'})
      .bindPopup('<b>'+r[3]+'</b><br>'+(r[4]||'')).addTo(lay);
    b.push([r[0],r[1]]);
  });
  if(first&&b.length){m.fitBounds(b,{padding:[30,30]});first=false;}
  document.querySelectorAll('#t button').forEach(function(x){x.classList.toggle('on',x===btn);});
  var info=document.getElementById('info'); info.textContent=S[k].length+' unités placées — ';
  SIDES.forEach(function(s,i){var d=document.createElement('span');d.style.cssText='display:inline-block;width:9px;height:9px;border-radius:50%;margin:0 4px 0 8px;background:'+C[i%C.length];info.appendChild(d);info.appendChild(document.createTextNode(s));});
}
var keys=Object.keys(S);
keys.forEach(function(k,i){var b=document.createElement('button');b.textContent=k.slice(11,16)||k;b.onclick=function(){show(k,b)};document.getElementById('t').appendChild(b);if(i===0)show(k,b);});
</script></body></html>
"""


def build_page(orbat, instants, trajets=False, titre=None):
    data = snapshots(orbat, instants, trajets)
    sides = [s.get("name", "?") for s in orbat.get("sides", [])]
    colors = []
    for i, s in enumerate(orbat.get("sides", [])):
        fc = (s.get("symbolOptions") or {}).get("fillColor")
        colors.append(fc if fc and fc.startswith("#") and fc.lower() not in ("#80e0ff", "#ff8080")
                      else DEFAULT_COLORS[i % len(DEFAULT_COLORS)])
    title = html.escape(titre or f"Contrôle — {orbat.get('name', 'scénario')}")
    return (PAGE.replace("__TITLE__", title)
                .replace("__DATA__", json.dumps(data, ensure_ascii=False))
                .replace("__COLORS__", json.dumps(colors))
                .replace("__SIDES__", json.dumps(sides, ensure_ascii=False)))


def main():
    ap = argparse.ArgumentParser(description="Page HTML de contrôle visuel des positions d'un scénario.")
    ap.add_argument("orbat")
    ap.add_argument("--at", action="append", help="instant ISO 8601 (répétable) ; défaut : départ + événements")
    ap.add_argument("--out", default="controle_positions.html")
    ap.add_argument("--trajets", action="store_true", help="tracer le via de la dernière étape")
    ap.add_argument("--titre")
    args = ap.parse_args()
    orbat = ol.load(args.orbat)
    instants = args.at or default_instants(orbat)
    for t in instants:
        if t:
            ol.parse_time(t)
    page = build_page(orbat, instants, args.trajets, args.titre)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(page)
    data = snapshots(orbat, instants)
    print(f"Écrit {args.out} — " + ", ".join(f"{(t or '?')[11:16]} : {len(v)} unités" for t, v in data.items()))


if __name__ == "__main__":
    main()
