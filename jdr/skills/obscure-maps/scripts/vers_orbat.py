#!/usr/bin/env python3
"""Crée un scénario orbat-mapper.app contenant la carte en deux calques image (terrain + noms).
La carte est posée en 0°N 0°E (en mer, distorsion de Mercator nulle), donc les distances sont justes.
Usage : vers_orbat.py PREFIXE SORTIE.json "Nom du scénario" [LARGEUR_PX]
  PREFIXE = préfixe des sorties de carte_tactique.py ; LARGEUR_PX (défaut 2500) réduit les images
  pour que le fichier reste chargeable (viser moins de 3,5 Mo).
Le scénario n'a aucune unité : y importer ensuite l'ORBAT (Import data > Group).
"""
import sys, json, base64, secrets, string, os, io
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
if len(sys.argv) < 4: sys.exit(__doc__)
pre, out, name = sys.argv[1:4]
tw = int(sys.argv[4]) if len(sys.argv) > 4 else 2500
meta = json.load(open(pre + '_meta.json'))
W, H = meta['size']; mpp = meta['mpp']
th = round(H * tw / W); scale = mpp * W / tw           # mètres par pixel de l'image réduite
AL = string.ascii_letters + string.digits
rid = lambda: ''.join(secrets.choice(AL) for _ in range(10))
def enc(path, fmt):
    im = Image.open(path); im = im.convert('RGB' if fmt == 'JPEG' else 'RGBA').resize((tw, th), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, fmt, **({'quality': 84} if fmt == 'JPEG' else {'optimize': True}))
    return ('data:image/jpeg;base64,' if fmt == 'JPEG' else 'data:image/png;base64,') + base64.b64encode(b.getvalue()).decode()
def layer(n, url): return {'id': rid(), 'name': n, 'type': 'ImageLayer', 'url': url, 'imageCenter': [0, 0],
                           'imageScale': scale, 'imageRotate': 0, 'opacity': 1}
sc = {'id': rid(), 'type': 'ORBAT-mapper', 'version': '2.0.0', 'meta': {}, 'name': name,
      'startTime': '2025-01-01T00:00:00+01:00', 'timeZone': 'Europe/Paris',
      'description': f"Carte tactique {W * mpp / 1000:g} x {H * mpp / 1000:g} km, 1 px = {scale:g} m, centrée en 0°/0°.",
      'symbologyStandard': 'app6',
      'sides': [{'name': 'Bleu', 'standardIdentity': '3', 'symbolOptions': {'fillColor': '#80e0ff'}, 'units': [], 'id': rid(),
                 'groups': [{'name': 'Groupe 1', 'id': rid(), 'subUnits': [], 'symbolOptions': {}}]}],
      'layers': [{'name': 'Features', 'id': rid(), 'features': []}], 'events': [],
      'mapLayers': [layer('Terrain', enc(pre + '_base.png', 'JPEG')), layer('Noms', enc(pre + '_labels.png', 'PNG'))],
      'equipment': [], 'personnel': [], 'supplyCategories': [],
      'settings': {'rangeRingGroups': [], 'statuses': [], 'supplyClasses': [], 'supplyUoMs': [], 'map': {'baseMapId': 'osm'},
                   'symbolFillColors': [], 'customSymbols': []}}
json.dump(sc, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print(f"{out} : {os.path.getsize(out) / 1e6:.1f} Mo, imageScale {scale:g} m/px")
