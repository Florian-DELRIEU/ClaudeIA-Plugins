#!/usr/bin/env python3
"""Calage lon/lat -> pixels d'une carte FMG, à partir de l'export GeoJSON des marqueurs.
FMG exporte ses GeoJSON en lon/lat fictifs (Options > Configure > coordonnées) ; les marqueurs
portent aussi leurs pixels (propriétés x, y). On ajuste px = (lon - lon0)/k, py = (latN - lat)/kl.
Usage : calage_fmg.py MARKERS.geojson   -> affiche la valeur "calage_lonlat" à mettre dans la config.
"""
import json, sys
import numpy as np
if len(sys.argv) < 2: sys.exit(__doc__)
F = [f for f in json.load(open(sys.argv[1], encoding='utf-8'))['features'] if 'x' in f['properties']]
if len(F) < 2: sys.exit("Il faut au moins deux marqueurs avec x, y.")
lon = np.array([f['geometry']['coordinates'][0] for f in F]); lat = np.array([f['geometry']['coordinates'][1] for f in F])
x = np.array([f['properties']['x'] for f in F]); y = np.array([f['properties']['y'] for f in F])
ax, bx = np.polyfit(x, lon, 1); ay, by = np.polyfit(y, lat, 1)   # lon = ax*x + bx ; lat = ay*y + by
k, lon0, kl, latN = ax, bx, -ay, by
res = max(np.abs((lon - lon0) / k - x).max(), np.abs((latN - lat) / kl - y).max())
print(json.dumps({"calage_lonlat": [round(lon0, 6), round(latN, 6), round(k, 8), round(kl, 8)]}))
print(f"écart maximal : {res:.2f} px sur {len(F)} marqueurs", file=sys.stderr)
