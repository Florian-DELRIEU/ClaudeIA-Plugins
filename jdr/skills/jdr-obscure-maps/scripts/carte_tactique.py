#!/usr/bin/env python3
"""Carte tactique de bataille, conventions inspirées des cartes Obscure Battles.
Terrain procédural contraint par une rivière et une ville d'une carte FMG (Azgaar).
Usage : carte_tactique.py CONFIG.json MPP PREFIXE [THEME]
  MPP = mètres par pixel (8 aperçu, 2 rendu final) ; THEME remplace celui de la config.
Sorties : PREFIXE_base.png (terrain), PREFIXE_labels.png (noms, transparent),
          PREFIXE_full_nolegend.png, PREFIXE_meta.json, PREFIXE_theme.json
Format de CONFIG.json : voir references/config.md du skill jdr-obscure-maps.
"""
import sys, json, glob, math, colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
from scipy.interpolate import CubicSpline

import os
if len(sys.argv) < 4:
    sys.exit(__doc__)
CFG = json.load(open(sys.argv[1], encoding='utf-8'))
CFG_DIR = os.path.dirname(os.path.abspath(sys.argv[1]))
MPP = float(sys.argv[2]); OUT = sys.argv[3]
THEME_NAME = sys.argv[4] if len(sys.argv) > 4 else CFG.get('theme', 'gris')
HERE = os.path.dirname(os.path.abspath(__file__))
def cpath(p): return p if os.path.isabs(p) else os.path.join(CFG_DIR, p)
THEMES = {
  # sol, ombre/lumière du relief, prairie, eau, bois (mode, couleur), champs (couleurs), toits, texte
  'gris':   dict(ground=(229,229,228), relief=(22,40), meadow=(208,216,205), forest='crowns', crown=(140,136,128), canopy=(70,76,60),
                 fields=None, roof=(224,222,216), garden=(238,236,231), label=(122,122,122), label_hi=(255,255,255), road=(214,206,188), road_edge=(168,160,144)),
  'hiver':  dict(ground=(236,234,229), relief=(14,34), meadow=(226,228,224), forest='crowns', crown=(138,118,96), canopy=(110,96,80),
                 fields=None, roof=(240,240,236), garden=(242,242,238), label=(118,118,118), label_hi=(255,255,255), road=(206,200,190), road_edge=(170,164,154)),
  'olive':  dict(ground=(152,146,78), relief=(26,46), meadow=(132,138,70), forest='canopy', crown=(70,84,30), canopy=(44,58,18),
                 fields=[(176,160,82),(128,128,58),(166,150,74),(112,120,52),(186,168,92)], roof=(170,82,58), garden=(150,156,80),
                 label=(200,198,190), label_hi=(250,250,245), road=(214,206,170), road_edge=(118,110,70)),
  'vert':   dict(ground=(150,160,62), relief=(26,44), meadow=(126,150,70), forest='canopy', crown=(60,90,30), canopy=(46,74,22),
                 fields=[(196,178,82),(214,196,104),(132,146,52),(176,168,70),(110,128,44)], roof=(168,86,62), garden=(140,158,70),
                 label=(70,70,64), label_hi=(220,224,200), road=(222,214,172), road_edge=(120,112,72)),
  'ocre':   dict(ground=(206,180,106), relief=(26,46), meadow=(176,172,104), forest='crowns', crown=(92,104,40), canopy=(70,80,30),
                 fields=[(196,170,92),(178,168,96),(214,190,110),(160,150,80),(188,158,84),(150,154,82)], roof=(178,84,58), garden=(170,170,96),
                 label=(108,98,80), label_hi=(236,226,196), road=(238,230,200), road_edge=(150,132,90)),
}
TH = THEMES[THEME_NAME]
W_M, H_M = float(CFG.get('largeur_km', 10)) * 1000, float(CFG.get('hauteur_km', 13)) * 1000
FX, FY = W_M / 10000.0, H_M / 13000.0   # facteurs d'échelle des positions par défaut
W, H = int(W_M / MPP), int(H_M / MPP)
rng = np.random.default_rng(int(CFG.get('graine', 1848)))
S = 1.0 / MPP                     # m -> px
def px(v): return v * S

# ---------------------------------------------------------------- terrain
TM = 8.0                           # résolution du champ de hauteur (m/px)
gw, gh = int(W_M / TM), int(H_M / TM)

def fbm(wl_m, seed):
    r = np.random.default_rng(seed)
    n = r.standard_normal((gh, gw)).astype(np.float32)
    n = ndi.gaussian_filter(n, wl_m / TM / 3.0, mode='reflect')
    n -= n.mean(); n /= n.std()
    return n

# ---- rivière : tracé FMG du Hirvinikmo autour de Velca
lon0, latN, k, kl = CFG['calage_lonlat']          # px = (lon - lon0) / k ; py = (latN - lat) / kl
RV = CFG['riviere']
rv = [f for f in json.load(open(cpath(RV['geojson']), encoding='utf-8'))['features']
      if f['properties'].get('id') == RV.get('id') or f['properties'].get('name') == RV.get('nom')][0]
pts = np.array([((c[0] - lon0) / k, (latN - c[1]) / kl) for c in rv['geometry']['coordinates']])
CX, CY = CFG['centre_px']           # centre de la carte en pixels FMG
KM_PX = float(CFG['m_par_px_fmg'])  # mètres par pixel FMG (barre d'échelle de FMG)
loc = np.column_stack([(pts[:, 0] - CX) * KM_PX + W_M / 2, (pts[:, 1] - CY) * KM_PX + H_M / 2])
loc = loc[(loc[:, 1] > -3000) & (loc[:, 1] < H_M + 3000)]
loc = loc[np.argsort(loc[:, 1])]
_, ui = np.unique(loc[:, 1], return_index=True); loc = loc[ui]
cs = CubicSpline(loc[:, 1], loc[:, 0])
ys = np.arange(-1500, H_M + 1500, 25.0)
xs = cs(ys)
# méandres
ph = rng.uniform(0, 6.28, 4)
xs = xs + 140 * np.sin(ys / 1500 * 6.28 + ph[0]) + 70 * np.sin(ys / 640 * 6.28 + ph[1]) + 30 * np.sin(ys / 250 * 6.28 + ph[2])
xs = ndi.gaussian_filter1d(xs, 2)
RIVER = np.column_stack([xs, ys])

def line_dist_grid(poly, step=TM):
    """distance (m) à une polyligne, sur la grille de terrain"""
    m = np.zeros((gh, gw), bool)
    for (x, y) in poly:
        i, j = int(y / step), int(x / step)
        if 0 <= i < gh and 0 <= j < gw: m[i, j] = True
    # densifier
    for a, b in zip(poly[:-1], poly[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) / step) + 1
        for t in np.linspace(0, 1, n):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            i, j = int(y / step), int(x / step)
            if 0 <= i < gh and 0 <= j < gw: m[i, j] = True
    return ndi.distance_transform_edt(~m) * step

DR = line_dist_grid(RIVER)

hill = (24 * fbm(4200, 1) + 11 * fbm(1900, 2) + 2.2 * fbm(600, 3) + 0.5 * fbm(180, 4))
# collines nommées
YY, XX = np.mgrid[0:gh, 0:gw].astype(np.float32); XX *= TM; YY *= TM
_HPOS = [(7600, 2300, 1200, 70), (2300, 4200, 1000, 55), (8200, 9900, 1100, 62), (1700, 10600, 900, 50), (5600, 11800, 800, 42),
         (5200, 1200, 900, 48), (900, 7400, 900, 44), (9100, 6300, 900, 46)]
HILLS = []   # (x, y, rayon m, hauteur m, nom)
for i, h_ in enumerate(CFG.get('collines', [])):
    h_ = {'nom': h_} if isinstance(h_, str) else h_
    dx_, dy_, dr_, da_ = _HPOS[i % len(_HPOS)]
    HILLS.append((h_['x_km'] * 1000 if 'x_km' in h_ else dx_ * FX, h_['y_km'] * 1000 if 'y_km' in h_ else dy_ * FY,
                  h_.get('rayon_m', dr_), h_.get('hauteur_m', da_), h_['nom']))
for (x, y, r, a, _) in HILLS:
    hill += a * np.exp(-(((XX - x) ** 2 + (YY - y) ** 2) / (2 * (r / 1.6) ** 2)))
# crête entre le fleuve et Velca (terrain clé)
RIDGE = tuple(CFG['crete']) if CFG.get('crete') else (0, 0, 1, 1, 0)   # (x m, y m, demi-largeur, demi-longueur, hauteur)
hill += RIDGE[4] * np.exp(-(((XX - RIDGE[0]) ** 2) / (2 * (RIDGE[2] / 1.5) ** 2) + ((YY - RIDGE[1]) ** 2) / (2 * (RIDGE[3] / 1.5) ** 2)))
Hh = 100 + hill
valley = np.exp(-(DR / 650.0) ** 2)
Hh = Hh - 20 * valley
flat = np.exp(-(DR / 260.0) ** 2)              # lit majeur plat
Hh = Hh * (1 - 0.8 * flat) + (Hh.mean() - 22) * 0.8 * flat
Hh = ndi.gaussian_filter(Hh, 1.2)

# ---- ruisseaux : descente de gradient depuis les hauteurs
gy, gx = np.gradient(ndi.gaussian_filter(Hh, 3.0), TM)
def sample(a, x, y):
    return a[min(max(int(y / TM), 0), gh - 1), min(max(int(x / TM), 0), gw - 1)]
def river_d(x, y):
    return DR[min(max(int(y / TM), 0), gh - 1), min(max(int(x / TM), 0), gw - 1)]
STREAMS = []
seeds = []
tries = 0
while len(seeds) < 11 and tries < 4000:
    tries += 1
    x, y = rng.uniform(300, W_M - 300), rng.uniform(300, H_M - 300)
    if river_d(x, y) < 1200 or sample(Hh, x, y) < 108: continue
    if all(math.hypot(x - a, y - b) > 1700 for a, b in seeds): seeds.append((x, y))
def nearest_river(x, y):
    i = int(np.argmin(np.hypot(RIVER[:, 0] - x, RIVER[:, 1] - y)))
    return RIVER[i]
for (x, y) in seeds:
    path = [(x, y)]
    vx = vy = 0.0
    tx, ty = nearest_river(x, y)
    for _ in range(1400):
        ggx, ggy = sample(gx, x, y), sample(gy, x, y)
        n = math.hypot(ggx, ggy) + 1e-9
        dx, dy = tx - x, ty - y; dn = math.hypot(dx, dy) + 1e-9
        vx = 0.88 * vx + 0.12 * (0.55 * dx / dn - 0.45 * ggx / n) + rng.normal(0, 0.05)
        vy = 0.88 * vy + 0.12 * (0.55 * dy / dn - 0.45 * ggy / n) + rng.normal(0, 0.05)
        l = math.hypot(vx, vy) + 1e-9
        x += 30 * vx / l; y += 30 * vy / l
        path.append((x, y))
        if river_d(x, y) < 25 or not (-200 < x < W_M + 200 and -200 < y < H_M + 200): break
    pa = np.array(path)
    straight = math.hypot(*(pa[-1] - pa[0])) + 1
    plen = np.hypot(*(pa[1:] - pa[:-1]).T).sum()
    if len(path) > 25 and plen / straight < 1.5:
        STREAMS.append(pa)

# ---------------------------------------------------------------- relief ombré
Hs = ndi.gaussian_filter(Hh, 1.6)
dz_dy, dz_dx = np.gradient(Hs, TM)
EXAG = 8.0
az, alt = math.radians(315), math.radians(42)
slope = np.arctan(EXAG * np.hypot(dz_dx, dz_dy))
aspect = np.arctan2(-dz_dx, dz_dy)
shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
shade = (shade - shade.mean()) / (shade.std() + 1e-6)
shade_img = Image.fromarray(np.clip(128 + shade * 19, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
shade_arr = np.asarray(shade_img).astype(np.float32) / 128.0
hm_img = Image.fromarray(np.clip((Hh - Hh.min()) / (Hh.max() - Hh.min()) * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
hm_arr = np.asarray(hm_img).astype(np.float32) / 255.0

# couleur de base : gris-beige clair, un peu plus vert/humide près de l'eau, plus chaud en hauteur
dist_img = Image.fromarray(np.clip(DR / 12.0, 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
wet = np.exp(-(np.asarray(dist_img).astype(np.float32) * 12.0 / 900.0) ** 2)
base = np.zeros((H, W, 3), np.float32)
base[..., 0] = 232 - 14 * wet - 6 * hm_arr
base[..., 1] = 232 - 5 * wet - 6 * hm_arr
base[..., 2] = 226 - 16 * wet - 12 * hm_arr
# mouchetis léger (champs)
rg = np.random.default_rng(7)
mott = ndi.gaussian_filter(rg.standard_normal((H // 4 + 1, W // 4 + 1)).astype(np.float32), 6)
mott = np.asarray(Image.fromarray(((mott - mott.min()) / (mott.max() - mott.min()) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255.0
base += (mott[..., None] - 0.5) * np.array([10, 8, 12])
img = np.clip(base * (0.52 + 0.48 * np.clip(shade_arr, 0.5, 1.5))[..., None], 0, 255)
canvas = Image.fromarray(img.astype(np.uint8)).convert('RGBA')

# ---------------------------------------------------------------- places à décrire
TOWN = CFG['ville']                      # ville principale : nom, x_px, y_px (FMG), taille (maisons ; > 100 = bourg quadrillé)
VELCA = (W_M / 2 + (TOWN['x_px'] - CX) * KM_PX, H_M / 2 + (TOWN['y_px'] - CY) * KM_PX)
VILLAGES = [(TOWN['nom'], VELCA[0], VELCA[1], int(TOWN.get('taille', 230)))]
names = list(CFG.get('villages', []))
sizes = [58, 52, 46, 40, 34, 28, 22, 16, 12, 10, 10, 10][:len(names)]
placed = [(VELCA[0], VELCA[1])]
tries = 0
ni = 0
while ni < len(names) and tries < 20000:
    tries += 1
    x, y = rng.uniform(600, W_M - 600), rng.uniform(900, H_M - 900)
    d = river_d(x, y)
    if d < 450 or d > 2600: continue
    if sample(Hh, x, y) > 128: continue
    if min(math.hypot(x - a, y - b) for a, b in placed) < 1900: continue
    placed.append((x, y)); VILLAGES.append((names[ni], x, y, sizes[ni])); ni += 1

# ---------------------------------------------------------------- routes
def smooth(poly, it=3):
    p = np.array(poly, float)
    for _ in range(it):
        q = np.empty((len(p) * 2 - 2, 2))
        q[0::2] = 0.75 * p[:-1] + 0.25 * p[1:]
        q[1::2] = 0.25 * p[:-1] + 0.75 * p[1:]
        p = np.vstack([p[0], q, p[-1]])
    return p

def route(a, b, wob=130, seg=550):
    a, b = np.array(a, float), np.array(b, float)
    n = max(2, int(np.hypot(*(b - a)) / seg))
    pts = [a]
    d = (b - a) / np.hypot(*(b - a)); nrm = np.array([-d[1], d[0]])
    for i in range(1, n):
        t = i / n
        pts.append(a + (b - a) * t + nrm * rng.normal(0, wob))
    pts.append(b)
    return smooth(pts)

ROADS_MAIN, ROADS_SEC = [], []
vpos = [(v[1], v[2]) for v in VILLAGES]
# routes principales à travers Velca : nord–sud + ouest (pont)
ROADS_MAIN.append(route((VELCA[0] - 300, -200), VELCA))
ROADS_MAIN.append(route(VELCA, (VELCA[0] + 400, H_M + 200)))
ROADS_MAIN.append(route(VELCA, (-200, VELCA[1] - 1200)))
# MST village → plus proche déjà relié
done = [0]; rest = list(range(1, len(VILLAGES)))
while rest:
    best = None
    for i in rest:
        for j in done:
            dd = math.hypot(vpos[i][0] - vpos[j][0], vpos[i][1] - vpos[j][1])
            if best is None or dd < best[0]: best = (dd, i, j)
    _, i, j = best
    (ROADS_MAIN if VILLAGES[i][3] >= 40 else ROADS_SEC).append(route(vpos[i], vpos[j]))
    done.append(i); rest.remove(i)
# quelques liaisons de plus (chemins)
for _ in range(1):
    i, j = rng.choice(len(VILLAGES), 2, replace=False)
    ROADS_SEC.append(route(vpos[i], vpos[j]))
# chemins vers les bords
for i in rng.choice(len(VILLAGES), 2, replace=False):
    side = rng.integers(0, 4)
    tgt = [(rng.uniform(0, W_M), -200), (rng.uniform(0, W_M), H_M + 200), (-200, rng.uniform(0, H_M)), (W_M + 200, rng.uniform(0, H_M))][side]
    ROADS_SEC.append(route(vpos[i], tgt))

# ======================================================================
# RENDU v2 — conventions relevées sur les cartes de bataille de référence
# ======================================================================
FONTS = os.path.join(HERE, '..', 'assets', 'fonts') + os.sep
def P(poly): return [(float(x) * S, float(y) * S) for x, y in poly]
def blur_up(arr, sigma_px=0):
    im = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    if sigma_px: im = im.filter(ImageFilter.GaussianBlur(sigma_px))
    return np.asarray(im).astype(np.float32) / 255.0

# ---- 1. sol gris neutre + relief très doux (lumière du nord-ouest : hémisphère sud, soleil au nord)
Hs = ndi.gaussian_filter(Hh, 55.0 / TM * 1.0)
dz_dy, dz_dx = np.gradient(Hs, TM)
az, alt = math.radians(315), math.radians(38)
slope = np.arctan(14.0 * np.hypot(dz_dx, dz_dy)); aspect = np.arctan2(-dz_dx, dz_dy)
sh = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
sh = (sh - np.median(sh)) / (np.percentile(np.abs(sh - np.median(sh)), 99) + 1e-6)
sh = np.clip(sh, -1, 1)
shu = blur_up((sh + 1) / 2, 2) * 2 - 1
gr_ = np.array(TH['ground'], np.float32)
hi_, lo_ = TH['relief']
fac = 1 + np.where(shu > 0, shu * hi_ / 229.0, shu * lo_ / 229.0)
base = gr_[None, None, :] * fac[..., None]
base = base + np.where(shu[..., None] > 0, shu[..., None] * (255 - gr_) * 0.10, 0)
rg = np.random.default_rng(5)
base += rg.normal(0, 4.0 if THEME_NAME == 'hiver' else 1.4, (H, W, 1)).astype(np.float32)
canvas = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L, 'RGBA')
def flush():
    global canvas, L, d
    canvas = Image.alpha_composite(canvas, L); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L, 'RGBA')

# ---- 2. prairies humides (fonds de vallée), teinte sauge pâle à bord flou
DS = np.full((gh, gw), 1e9, np.float32)
for st in STREAMS: DS = np.minimum(DS, line_dist_grid(st[::3]))
low = (Hh < np.percentile(Hh, 30)).astype(np.float32)
wn = fbm(900, 21) * 0.6 + fbm(260, 22) * 0.4
MW = 520 if TH['fields'] is None else 260
meadow = ((DR < MW + 200 * wn) | ((DS < 110 + 70 * wn) & (low > 0))).astype(np.float32)
meadow[DR < 30] = 0
meadow = ndi.gaussian_filter(meadow, 1.0)
mm = blur_up(meadow, 1.5)
tint = Image.new('RGBA', (W, H), TH['meadow'] + (255,)); tint.putalpha(Image.fromarray((np.clip(mm * 1.5 - 0.25, 0, 1) * 235).astype(np.uint8)))
canvas = Image.alpha_composite(canvas, tint)

# ---- 3. eau : fleuve, ruisseaux (berges piquetées), étangs
WATER = (34, 80, 96, 255); WATER_E = (24, 58, 70, 255); STREAM = (50, 76, 84, 255)
def bank_stipple(poly, off_m, dens):
    p = np.array(poly)
    for a, b in zip(p[:-1], p[1:]):
        seg = b - a; l = np.hypot(*seg)
        if l == 0: continue
        u = seg / l; n = np.array([-u[1], u[0]])
        for _ in range(rng.poisson(l * dens)):
            t = rng.uniform(0, l); s = rng.choice([-1, 1])
            q = a + u * t + n * s * (off_m + abs(rng.normal(0, off_m * 0.4)))
            r = rng.uniform(1.6, 3.4) * S * 2
            col = (122 + int(rng.integers(-12, 12)), 114, 100, 210)
            d.ellipse([q[0] * S - r, q[1] * S - r, q[0] * S + r, q[1] * S + r], fill=col)
for st in STREAMS:
    sp = smooth(st[::2], 2); bank_stipple(sp, 9, 0.05)
flush()
for st in STREAMS:
    d.line(P(smooth(st[::2], 2)), fill=STREAM, width=max(2, int(4.5 * S + 0.5)), joint='curve')
bank_stipple(RIVER, 26, 0.06)
d.line(P(RIVER), fill=WATER_E, width=int(36 * S), joint='curve')
d.line(P(RIVER), fill=WATER, width=int(30 * S), joint='curve')
ponds = []
for _ in range(400):
    x, y = rng.uniform(700, W_M - 700), rng.uniform(700, H_M - 700)
    if 300 < river_d(x, y) < 3000 and sample(Hh, x, y) < np.percentile(Hh, 35) and all(math.hypot(x - a, y - b) > 1600 for a, b, _ in ponds):
        ponds.append((x, y, rng.uniform(60, 150)))
    if len(ponds) >= 5: break
POND_POLYS = []
for (x, y, r) in ponds:
    th = np.linspace(0, 2 * np.pi, 48, endpoint=False); ph_ = rng.uniform(0, 6.3, 3)
    rr = r * (1 + 0.25 * np.sin(2 * th + ph_[0]) + 0.15 * np.sin(3 * th + ph_[1]) + 0.08 * np.sin(5 * th + ph_[2]))
    el = rng.uniform(1.0, 1.8); rot = rng.uniform(0, 3.14)
    pts = [(x + rr[i] * el * math.cos(th[i]) * math.cos(rot) - rr[i] * math.sin(th[i]) * math.sin(rot),
            y + rr[i] * el * math.cos(th[i]) * math.sin(rot) + rr[i] * math.sin(th[i]) * math.cos(rot)) for i in range(len(th))]
    POND_POLYS.append(pts)
    bank_stipple(pts + [pts[0]], 8, 0.08)
    d.polygon(P(pts), fill=WATER, outline=WATER_E)
flush()

def gval(a, x, y): return a[min(max(int(y / TM), 0), gh - 1), min(max(int(x / TM), 0), gw - 1)]
def VEXT(n_): return (900, 520) if n_ > 100 else (max(140, n_ * 11), 140)
# ---- 6. bois : masque, puis houppiers individuels (ombre portée SE, reflet NO)
fm = fbm(2200, 11) * 0.7 + fbm(700, 12) * 0.5 + 0.30 * fbm(160, 13) + 0.35 * (Hh - 100) / 25.0
fm = fm - np.percentile(fm, 78)
forest = (fm > 0).astype(np.float32)
forest[DR < 120] = 0
_cl_noise = fbm(500, 41)
for (nm, x, y, n_) in VILLAGES:
    ex, ey = VEXT(n_); r = max(ex, ey) + 200
    forest[np.sqrt((XX - x) ** 2 + (YY - y) ** 2) < r * (1 + 0.45 * np.clip(_cl_noise, 0, None))] = 0
def stamp(poly, r):
    m = np.zeros((gh, gw), bool)
    for (x, y) in poly:
        i, j = int(y / TM), int(x / TM)
        if 0 <= i < gh and 0 <= j < gw: m[i, j] = True
    return ndi.distance_transform_edt(~m) * TM < r
for rd in ROADS_MAIN + ROADS_SEC: forest[stamp(rd[::2], 14)] = 0
for pp in POND_POLYS: forest[stamp(pp, 120)] = 0
edge = ndi.distance_transform_edt(forest > 0) * TM       # distance à la lisière (m)

# ---- 3b. champs en lanières, vergers, vignes, haies (palettes de campagne cultivée)
from scipy.spatial import Voronoi
FL = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(FL, 'RGBA')
def clip_half(poly, nvec, c):
    """garde la partie du polygone où dot(p, nvec) >= c (Sutherland-Hodgman)"""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        dp, dq = p[0] * nvec[0] + p[1] * nvec[1] - c, q[0] * nvec[0] + q[1] * nvec[1] - c
        if dp >= 0: out.append(p)
        if (dp >= 0) != (dq >= 0):
            t = dp / (dp - dq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out
def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def tex_tile(poly_px, fill, kind, ang, spacing_px):
    xs_ = [p[0] for p in poly_px]; ys_ = [p[1] for p in poly_px]
    x0, y0, x1, y1 = int(min(xs_)) - 1, int(min(ys_)) - 1, int(max(xs_)) + 2, int(max(ys_)) + 2
    w_, h_ = max(2, x1 - x0), max(2, y1 - y0)
    tile = Image.new('RGBA', (w_, h_), fill + (255,)); td = ImageDraw.Draw(tile, 'RGBA')
    ca_, sa_ = math.cos(ang), math.sin(ang); Ld = math.hypot(w_, h_)
    if kind in ('rows', 'vine'):
        col = shade(fill, 0.80 if kind == 'rows' else 0.62)
        k_ = -Ld
        while k_ < Ld:
            cx_, cy_ = w_ / 2 - sa_ * k_, h_ / 2 + ca_ * k_
            td.line([cx_ - ca_ * Ld, cy_ - sa_ * Ld, cx_ + ca_ * Ld, cy_ + sa_ * Ld], fill=col + (150,), width=1)
            k_ += spacing_px
    elif kind == 'wheat':
        n_ = int(w_ * h_ / 9)
        xs2 = rng.uniform(0, w_, n_); ys2 = rng.uniform(0, h_, n_)
        for x_, y_ in zip(xs2, ys2): td.point((x_, y_), fill=shade(fill, rng.uniform(0.78, 1.12)) + (255,))
    elif kind == 'orchard':
        sp = 12 * S; jj = 0
        for yy_ in np.arange(-h_, 2 * h_, sp):
            for xx_ in np.arange(-w_, 2 * w_, sp):
                X = w_ / 2 + (xx_ - w_ / 2) * ca_ - (yy_ - h_ / 2) * sa_; Y = h_ / 2 + (xx_ - w_ / 2) * sa_ + (yy_ - h_ / 2) * ca_
                if -4 < X < w_ + 4 and -4 < Y < h_ + 4:
                    r_ = 3.6 * S
                    td.ellipse([X - r_ + 1, Y - r_ + 1.5, X + r_ + 1, Y + r_ + 1.5], fill=(40, 40, 30, 90))
                    td.ellipse([X - r_, Y - r_, X + r_, Y + r_], fill=TH['crown'] + (255,))
    m_ = Image.new('L', (w_, h_), 0); ImageDraw.Draw(m_).polygon([(p[0] - x0, p[1] - y0) for p in poly_px], fill=255)
    FL.paste(tile, (x0, y0), m_)
OPEN = (forest <= 0) & (DR > 150) & (meadow < 0.35) & (DS > 35)
for pp in POND_POLYS: OPEN &= ~stamp(pp, 40)
HEDGES = []
if TH['fields']:
    SPF = 420.0
    pts = np.array([(x + rng.normal(0, SPF * 0.28), y + rng.normal(0, SPF * 0.28))
                    for y in np.arange(-SPF, H_M + SPF * 2, SPF) for x in np.arange(-SPF, W_M + SPF * 2, SPF)])
    vor = Voronoi(pts)
    def road_ang(x, y):
        best = None
        for rd in ROADS_MAIN + ROADS_SEC:
            dd = np.hypot(rd[:, 0] - x, rd[:, 1] - y); i = int(np.argmin(dd))
            if best is None or dd[i] < best[0]:
                v = rd[min(i + 1, len(rd) - 1)] - rd[max(i - 1, 0)]; best = (dd[i], math.atan2(v[1], v[0]))
        return best
    for ri in vor.point_region:
        reg = vor.regions[ri]
        if -1 in reg or len(reg) < 3: continue
        poly = [tuple(vor.vertices[i]) for i in reg]
        cx_, cy_ = np.mean([p[0] for p in poly]), np.mean([p[1] for p in poly])
        if not (-300 < cx_ < W_M + 300 and -300 < cy_ < H_M + 300): continue
        if gval(OPEN.astype(np.float32), cx_, cy_) <= 0 and rng.random() < 0.7: continue
        near_v = min(math.hypot(cx_ - v[1], cy_ - v[2]) for v in VILLAGES)
        if rng.random() > 0.10 + 0.9 * math.exp(-(near_v / 1700.0) ** 2): continue
        rdist, rang = road_ang(cx_, cy_)
        ang = rang + (math.pi / 2 if rng.random() < 0.5 else 0) if rdist < 700 else rng.uniform(0, math.pi)
        ang += rng.normal(0, 0.06)
        nvec = (-math.sin(ang), math.cos(ang))
        proj = [p[0] * nvec[0] + p[1] * nvec[1] for p in poly]
        k = int(rng.choice([2, 3, 4, 5, 6, 8], p=[0.1, 0.15, 0.2, 0.2, 0.2, 0.15]))
        cuts = np.sort(rng.uniform(min(proj), max(proj), k - 1)) if k > 1 else []
        edges_ = [min(proj) - 1] + list(cuts) + [max(proj) + 1]
        slope_ = gval(Hh, cx_, cy_) > np.percentile(Hh, 70)
        for j in range(len(edges_) - 1):
            strip = clip_half(poly, nvec, edges_[j])
            strip = clip_half(strip, (-nvec[0], -nvec[1]), -edges_[j + 1])
            if len(strip) < 3: continue
            r_ = rng.random()
            if near_v < 1300 and r_ < 0.16: kind = 'orchard'; fill = shade(TH['ground'], 1.02)
            elif slope_ and THEME_NAME in ('ocre', 'vert') and r_ < 0.14: kind = 'vine'; fill = shade(TH['fields'][1], 1.05)
            elif r_ < 0.22: continue                       # pâture : sol nu
            else:
                fill = TH['fields'][int(rng.integers(0, len(TH['fields'])))]
                fill = shade(fill, rng.uniform(0.94, 1.06))
                kind = rng.choice(['rows', 'wheat', 'flat'], p=[0.45, 0.35, 0.2])
            pp_ = P(strip)
            tex_tile(pp_, fill, kind, ang, (rng.uniform(6, 10) if kind == 'rows' else 3.2) * S)
            fd.polygon(pp_, outline=shade(TH['ground'], 1.10) + (150,))
        if THEME_NAME in ('olive', 'vert', 'ocre') and rng.random() < 0.14:
            HEDGES.append(poly)
    for poly in HEDGES:
        for a_, b_ in zip(poly, poly[1:] + poly[:1]):
            if rng.random() < 0.5: continue
            Lg = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
            for t in np.arange(0, Lg, 11.0):
                x_ = a_[0] + (b_[0] - a_[0]) * t / Lg; y_ = a_[1] + (b_[1] - a_[1]) * t / Lg
                r_ = rng.uniform(2.6, 4.0) * S
                fd.ellipse([x_ * S - r_, y_ * S - r_, x_ * S + r_, y_ * S + r_], fill=shade(TH['crown'], rng.uniform(0.7, 1.0)) + (240,))
    om = blur_up(ndi.gaussian_filter(OPEN.astype(np.float32), 0.8), 1.0)
    al = np.asarray(FL.getchannel('A')).astype(np.float32) * np.clip(om * 1.6 - 0.3, 0, 1)
    FL.putalpha(Image.fromarray(al.astype(np.uint8)))
    canvas = Image.alpha_composite(canvas, FL)
del FL

# ---- 4. routes : fines, beige pâle, liseré discret
def draw_road(poly, w_m, edge=True):
    pp = P(poly); w = max(2, int(w_m * S))
    if edge: d.line(pp, fill=TH['road_edge'] + (255,), width=w + 2, joint='curve')
    d.line(pp, fill=TH['road'] + (255,), width=w, joint='curve')
for rd in ROADS_SEC: draw_road(rd, 4.5, edge=False)
for rd in ROADS_MAIN: draw_road(rd, 8.0)
def seg_inter(p1, p2, p3, p4):
    r = p2 - p1; s_ = p4 - p3; den = r[0] * s_[1] - r[1] * s_[0]
    if abs(den) < 1e-9: return None
    t = ((p3[0] - p1[0]) * s_[1] - (p3[1] - p1[1]) * s_[0]) / den
    u = ((p3[0] - p1[0]) * r[1] - (p3[1] - p1[1]) * r[0]) / den
    return (p1 + t * r) if (0 <= t <= 1 and 0 <= u <= 1) else None
BRIDGES = []
for rd in ROADS_MAIN + ROADS_SEC:
    for a, b in zip(rd[:-1], rd[1:]):
        for c, e in zip(RIVER[::2][:-1], RIVER[::2][1:]):
            q = seg_inter(a, b, c, e)
            if q is not None and all(math.hypot(*(q - o)) > 300 for o in BRIDGES):
                BRIDGES.append(q)
                v = (b - a) / np.hypot(*(b - a)); n = np.array([-v[1], v[0]])
                a1, a2 = q - v * 30, q + v * 30
                d.polygon(P([a1 + n * 6, a2 + n * 6, a2 - n * 6, a1 - n * 6]), fill=(222, 214, 196, 255), outline=(70, 66, 60, 255))
                for sg in (-1, 1):
                    d.line(P([a1 + n * sg * 6 - v * 4 + n * sg * 4, a1 + n * sg * 6]), fill=(70, 66, 60, 255), width=1)
                    d.line(P([a2 + n * sg * 6 + v * 4 + n * sg * 4, a2 + n * sg * 6]), fill=(70, 66, 60, 255), width=1)
flush()

# ---- 5. villages : parcelles en lanières le long des rues, bâtiments en trait, arbres de jardin
def local_dir(x, y):
    best = None
    for rd in ROADS_MAIN + ROADS_SEC:
        dd = np.hypot(rd[:, 0] - x, rd[:, 1] - y); i = int(np.argmin(dd))
        if best is None or dd[i] < best[0]:
            j = min(i + 1, len(rd) - 1); i0 = max(i - 1, 0); v = rd[j] - rd[i0]; best = (dd[i], math.atan2(v[1], v[0]))
    return best[1] if best else 0.0
LINE = (112, 110, 106, 255)
GARDEN_TREES = []
VILL_EXT = {}
occ = {}
def parcel_strip(p0, p1, depth_rng, width_rng, side_mask=(-1, 1), house_p=0.85):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    u = (p1 - p0); Lg = np.hypot(*u); u /= Lg; n = np.array([-u[1], u[0]])
    for s in side_mask:
        t = 0.0
        while t < Lg - 15:
            w = rng.uniform(*width_rng); w = min(w, Lg - t)
            dep = rng.uniform(*depth_rng)
            a = p0 + u * t + n * s * 7; b = a + u * w
            c = b + n * s * dep; e = a + n * s * dep
            key = (int((a[0] + b[0] + c[0] + e[0]) / 4 // 30), int((a[1] + b[1] + c[1] + e[1]) / 4 // 30))
            mid = (a + c) / 2
            if key not in occ and river_d(*mid) > 60:
                occ[key] = 1
                d.polygon(P([a, b, c, e]), fill=TH['garden'] + (255,), outline=LINE)
                if rng.random() < house_p:      # ferme : corps de logis sur rue + grange en fond / en L
                    hw = min(w - 5, rng.uniform(14, 24)); hd = rng.uniform(9, 13)
                    h0 = a + u * rng.uniform(2, max(2.5, w - hw - 2)) + n * s * 2
                    house = [h0, h0 + u * hw, h0 + u * hw + n * s * hd, h0 + n * s * hd]
                    d.polygon(P(house), fill=TH['roof'] + (255,), outline=(70, 60, 52, 255))
                    r_ = rng.random()
                    if r_ < 0.55:                # aile en L
                        g0 = house[1] - u * 7; g1 = g0 + u * 7
                        ld = rng.uniform(18, min(40, dep - 12))
                        d.polygon(P([g0, g1, g1 + n * s * ld, g0 + n * s * ld]), fill=TH['roof'] + (255,), outline=(70, 60, 52, 255))
                    if r_ < 0.35 and dep > 55:   # grange au fond de cour
                        gb = h0 + n * s * rng.uniform(30, dep - 18)
                        d.polygon(P([gb, gb + u * hw, gb + u * hw + n * s * 9, gb + n * s * 9]), fill=TH['roof'] + (255,), outline=(70, 60, 52, 255))
                for _ in range(rng.integers(0, 4)):  # arbres de verger
                    GARDEN_TREES.append(a + u * rng.uniform(3, w - 3) + n * s * rng.uniform(dep * 0.55, dep - 4))
            t += w
for (nm, vx, vy, n_) in VILLAGES:
    ang = local_dir(vx, vy); ca, sa = math.cos(ang), math.sin(ang)
    u = np.array([ca, sa]); nv = np.array([-sa, ca]); c = np.array([vx, vy])
    if n_ > 100:   # bourg : rue principale, deux parallèles, cinq traverses, place
        Lm = 900
        streets = [(c - u * Lm, c + u * Lm)]
        for off in (-260, 260): streets.append((c + nv * off - u * Lm * 0.7, c + nv * off + u * Lm * 0.7))
        for off in (-560, -280, 280, 560): streets.append((c + u * off - nv * 380, c + u * off + nv * 380))
        for (p0, p1) in streets:
            d.line(P([p0, p1]), fill=TH['road'] + (255,), width=max(2, int(8 * S)))
        # place centrale avec église
        sq = [c - u * 70 - nv * 50, c + u * 70 - nv * 50, c + u * 70 + nv * 50, c - u * 70 + nv * 50]
        occ[(int(vx // 30), int(vy // 30))] = 1
        for (p0, p1) in streets:
            parcel_strip(p0, p1, (55, 95), (16, 30), house_p=0.97)
        d.polygon(P(sq), fill=(230, 226, 216, 255), outline=LINE)
        VILL_EXT[nm] = (900, 520)
        ch = c + u * 10
    else:          # village-rue
        Lm = max(140, n_ * 11)
        p0, p1 = c - u * Lm, c + u * Lm
        parcel_strip(p0, p1, (60, 120), (24, 46))
        if n_ > 30:
            for off in (-0.5, 0.45):
                q = c + u * off * Lm
                parcel_strip(q, q + nv * (110 + n_ * 1.2), (50, 90), (24, 40), side_mask=(-1,))
        VILL_EXT[nm] = (Lm, 140)
        ch = c + nv * 45
    # église : nef + chœur + clocher
    cu, cn = np.array([1.0, 0.0]), np.array([0.0, 1.0])    # orientée est-ouest
    nef = [ch - cu * 22 - cn * 8, ch + cu * 14 - cn * 8, ch + cu * 14 + cn * 8, ch - cu * 22 + cn * 8]
    d.polygon(P(nef), fill=(196, 192, 184, 255), outline=(40, 38, 36, 255))
    d.polygon(P([ch + cu * 14 - cn * 5, ch + cu * 21 - cn * 5, ch + cu * 21 + cn * 5, ch + cu * 14 + cn * 5]), fill=(196, 192, 184, 255), outline=(40, 38, 36, 255))
    d.rectangle(P([ch - cu * 30 - cn * 6, ch - cu * 22 + cn * 6]), fill=(120, 116, 110, 255), outline=(40, 38, 36, 255))
flush()

# ---- 6. bois : dessin
sparse = (fbm(1500, 31) > 0.9).astype(np.float32)          # bois clairs
def gval(a, x, y): return a[min(max(int(y / TM), 0), gh - 1), min(max(int(x / TM), 0), gw - 1)]
TREES = []
SP = 17.0
for yy in np.arange(0, H_M, SP * 0.87):
    off = (int(yy / (SP * 0.87)) % 2) * SP / 2
    for xx in np.arange(off, W_M, SP):
        x, y = xx + rng.normal(0, 4.5), yy + rng.normal(0, 4.5)
        if gval(forest, x, y) <= 0: continue
        e = gval(edge, x, y); p_ = min(1.0, 0.35 + e / 60.0)
        if TH['forest'] == 'canopy':
            if e > 18: continue
            p_ = 0.55
        if gval(sparse, x, y) > 0: p_ *= 0.45
        if rng.random() < p_: TREES.append((x, y, 1.0))
for _ in range(int(W_M * H_M / 1e6 * 3)):                  # arbres isolés en champ
    x, y = rng.uniform(0, W_M), rng.uniform(0, H_M)
    if gval(forest, x, y) <= 0 and river_d(x, y) > 40: TREES.append((x, y, 0.9))
for (x, y) in GARDEN_TREES: TREES.append((x, y, 0.75))
for st in STREAMS:                                          # saules le long des ruisseaux
    for q in st[::9]:
        if rng.random() < 0.18: TREES.append((q[0] + rng.normal(0, 14), q[1] + rng.normal(0, 14), 0.8))
TREES.sort(key=lambda t: t[1])
if TH['forest'] == 'canopy':
    fmb = blur_up(np.clip(forest, 0, 1), 1.2)
    sh_m = np.asarray(Image.fromarray((fmb * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5 * S + 1))).astype(np.float32) / 255
    sh_m = np.roll(np.roll(sh_m, int(9 * S) + 1, 0), int(7 * S) + 1, 1)
    arr_ = np.asarray(canvas.convert('RGB')).astype(np.float32) * (1 - 0.30 * sh_m[..., None])
    rgt = np.random.default_rng(77)
    hf = ndi.gaussian_filter(rgt.standard_normal((H, W)).astype(np.float32), 1.6 * S * 2)
    hf = hf / (hf.std() + 1e-6)
    mf = ndi.gaussian_filter(rgt.standard_normal((H // 8 + 1, W // 8 + 1)).astype(np.float32), 6)
    mf = np.asarray(Image.fromarray(((mf - mf.min()) / (np.ptp(mf) + 1e-6) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    can = np.array(TH['canopy'], np.float32)[None, None, :] * (0.78 + 0.16 * np.clip(hf, -2, 2) + 0.28 * mf)[..., None]
    can = can * (1 + 0.55 * shu[..., None]).clip(0.5, 1.6)
    al_ = np.clip(fmb * 1.25 - 0.1, 0, 1)[..., None]
    arr_ = arr_ * (1 - al_) + can * al_
    canvas = Image.fromarray(np.clip(arr_, 0, 255).astype(np.uint8)).convert('RGBA')
    del sh_m, hf, mf, can, al_, arr_
for (x, y, sc) in TREES:
    r = rng.uniform(7.5, 10.5) * sc * S
    cx_, cy_ = x * S, y * S
    d.ellipse([cx_ - r + r * 0.45, cy_ - r + r * 0.55, cx_ + r + r * 0.45, cy_ + r + r * 0.55], fill=(96, 94, 92, 85))
flush()
for (x, y, sc) in TREES:
    r = rng.uniform(7.0, 10.0) * sc * S
    cx_, cy_ = x * S, y * S
    v_ = rng.uniform(0.88, 1.10); c0 = shade(TH['crown'], v_)
    d.ellipse([cx_ - r, cy_ - r * 0.92, cx_ + r, cy_ + r * 0.92], fill=c0 + (255,))
    d.ellipse([cx_ - r * 0.25, cy_ - r * 0.1, cx_ + r * 0.95, cy_ + r * 0.9], fill=shade(c0, 0.82) + (160,))
    d.ellipse([cx_ - r * 0.75, cy_ - r * 0.75, cx_ + r * 0.05, cy_ + r * 0.05], fill=shade(c0, 1.25) + (170,))
flush()

# ---- 7. moulins à vent (pivot) sur les hauteurs
MILLS = []
for _ in range(400):
    x, y = rng.uniform(600, W_M - 600), rng.uniform(600, H_M - 600)
    if gval(forest, x, y) <= 0 and sample(Hh, x, y) > np.percentile(Hh, 80) and all(math.hypot(x - a, y - b) > 2200 for a, b in MILLS):
        MILLS.append((x, y))
    if len(MILLS) >= 4: break
for (x, y) in MILLS:
    c_ = np.array([x, y]); k_ = 22
    for dv in ((1, 1), (1, -1)):
        v_ = np.array(dv) / math.sqrt(2)
        d.line(P([c_ - v_ * k_, c_ + v_ * k_]), fill=(40, 38, 36, 255), width=max(2, int(2.5 * S)))
    d.rectangle(P([c_ - 5, c_ + 5]), fill=(40, 38, 36, 255))
flush()
canvas.convert('RGB').save(OUT + '_base.png')

# ---- 8. toponymie
def F(name, size_m): return ImageFont.truetype(FONTS + name, max(9, int(size_m * S)))
LB = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(LB)
def emboss(xy, text, f, fill, anchor='mm', halo=False):
    o = max(1, int(f.size * 0.025))
    if halo: ld.text(xy, text, font=f, fill=(0, 0, 0, 0), anchor=anchor, stroke_width=max(2, f.size // 9), stroke_fill=shade(TH['ground'], 1.05) + (190,))
    ld.text((xy[0] - o, xy[1] - o), text, font=f, fill=TH['label_hi'] + (220,), anchor=anchor)
    ld.text((xy[0] + o, xy[1] + o), text, font=f, fill=(90, 90, 90, 70), anchor=anchor)
    ld.text(xy, text, font=f, fill=fill, anchor=anchor)
def in_forest(x, y): return gval(forest, x, y) > 0
def spaced(text, n=1): return (' ' * n).join(text)
def text_along(poly, text, f, fill):
    p = np.array(poly)
    if p[-1][0] < p[0][0]: p = p[::-1]
    seg = np.hypot(*(p[1:] - p[:-1]).T); cum = np.concatenate([[0], np.cumsum(seg)])
    total = sum(f.getlength(ch) for ch in text)
    if total > cum[-1] * 0.95: return
    s0 = (cum[-1] - total) / 2
    for ch in text:
        w = f.getlength(ch); s = s0 + w / 2; s0 += w
        i = max(0, min(int(np.searchsorted(cum, s)) - 1, len(seg) - 1))
        t = (s - cum[i]) / seg[i]; pt = p[i] + (p[i + 1] - p[i]) * t
        ang = math.atan2(*(p[min(i + 2, len(p) - 1)] - p[max(i - 1, 0)])[::-1])
        tile = Image.new('RGBA', (int(w * 2 + 10), int(f.size * 2.2)), (0, 0, 0, 0))
        ImageDraw.Draw(tile).text((tile.width / 2, tile.height / 2), ch, font=f, fill=fill, anchor='mm', stroke_width=max(1, f.size // 14), stroke_fill=(236, 238, 236, 200))
        tile = tile.rotate(-math.degrees(ang), resample=Image.BICUBIC, expand=True)
        LB.alpha_composite(tile, (int(pt[0] - tile.width / 2), int(pt[1] - tile.height / 2)))

TEXT_GRAY = TH['label'] + (255,)
for (nm, vx, vy, n_) in VILLAGES:
    ex, ey = VILL_EXT[nm]
    if n_ > 100: emboss((vx * S + 1150 * S, vy * S - 80 * S), nm, F('ZillaSlab-Bold.ttf', 290), TEXT_GRAY, halo=True)
    else:
        fs = 165 if n_ > 35 else 135
        lx_, ly_ = vx, vy - ex * 0.55 - 190
        emboss((lx_ * S, ly_ * S), nm, F('ZillaSlab-Bold.ttf', fs), TEXT_GRAY, halo=in_forest(lx_, ly_))
for (x, y, r, a, nm) in HILLS:
    cands = [(x + dx_, y + dy_) for dx_, dy_ in ((0, 0), (0, 500), (0, -500), (700, 0), (-700, 0), (0, 1000), (0, -1000), (900, 700), (-900, 700))]
    cands = [c_ for c_ in cands if 700 < c_[0] < W_M - 700 and 300 < c_[1] < H_M - 300]
    x, y = max(cands, key=lambda c_: min(min(math.hypot(c_[0] - v[1], c_[1] - v[2] + 300) for v in VILLAGES), 1600) - 400 * in_forest(*c_) - 0.2 * math.hypot(c_[0] - x, c_[1] - y))
    emboss((x * S, y * S), nm, F('ZillaSlab-Italic.ttf', 150), shade(TH['label'], 1.04) + (255,), halo=in_forest(x, y))
lbl, nlab = ndi.label(forest > 0)
sz = ndi.sum(forest > 0, lbl, range(1, nlab + 1))
FOREST_NAMES = list(CFG.get('bois', [])) + [''] * 4
OFF = [(o['nom'], o['cap'], o['km']) for o in CFG.get('hors_carte', [])]   # cap en degrés depuis le nord
OFF_PTS = []
for nm, brg, dist in OFF:
    b = math.radians(brg); dx, dy = math.sin(b), -math.cos(b)
    t = min((W_M / 2 - 380) / abs(dx) if abs(dx) > 1e-6 else 1e9, (H_M / 2 - 380) / abs(dy) if abs(dy) > 1e-6 else 1e9)
    OFF_PTS.append((W_M / 2 + dx * (t - 160), H_M / 2 + dy * (t - 160)))
kept = 0
for idx in np.argsort(sz)[::-1][:8]:
    if kept >= 4: break
    near_off = np.zeros_like(forest, bool)
    for a, b in OFF_PTS: near_off |= ((XX - a) ** 2 + (YY - b) ** 2) < 1700 ** 2
    near_off |= (XX < 900) | (XX > W_M - 900) | (YY < 500) | (YY > H_M - 500)
    dist_in = ndi.distance_transform_edt((lbl == idx + 1) & ~near_off)
    if dist_in.max() < 20: continue
    ci, cj = np.unravel_index(np.argmax(dist_in), dist_in.shape)
    k_ = kept; kept += 1
    nm = FOREST_NAMES[k_]
    if not nm: continue
    cj = min(max(cj, int(900 / TM)), int((W_M - 900) / TM)); ci = min(max(ci, int(500 / TM)), int((H_M - 500) / TM))
    f_ = F('ZillaSlab-BoldItalic.ttf', 200 if k_ < 2 else 160)
    words = nm.split(' ')
    for wi, wd in enumerate(words):
        ld.text((cj * TM * S, (ci * TM + (wi - (len(words) - 1) / 2) * 210) * S), wd, font=f_, fill=((214, 214, 200, 255) if TH['forest'] == 'canopy' else (66, 66, 66, 255)), anchor='mm',
                stroke_width=max(1, f_.size // 16), stroke_fill=((30, 36, 14, 160) if TH['forest'] == 'canopy' else (200, 198, 194, 180)))
# fleuve
best = None
for y0 in range(800, int(H_M - 2500), 300):
    seg_ = RIVER[(RIVER[:, 1] > y0) & (RIVER[:, 1] < y0 + 1900)]
    if len(seg_) < 10: continue
    sc_ = 0.0
    for (xx_, yy_) in seg_[::5]:
        i_, j_ = int(yy_ / TM), int(xx_ / TM)
        sc_ += forest[max(0, i_ - 30):i_ + 30, max(0, j_ - 30):j_ + 30].mean() * 3 + sum(1 for v in VILLAGES if math.hypot(v[1] - xx_, v[2] - yy_) < 1100)
    sc_ += 0.4 * np.std(np.diff(seg_[:, 0]))
    if best is None or sc_ < best[0]: best = (sc_, seg_)
rs = best[1].copy(); rs[:, 0] += 120
text_along(P(rs), spaced(RV.get('nom') or '', 1), F('ZillaSlab-Italic.ttf', 160), (70, 138, 186, 255))
# flèches vers les villes hors carte (direction et distance réelles, d'après FMG)
for nm, brg, dist in OFF:
    b = math.radians(brg); dx, dy = math.sin(b), -math.cos(b)
    t = min((W_M / 2 - 380) / abs(dx) if abs(dx) > 1e-6 else 1e9, (H_M / 2 - 380) / abs(dy) if abs(dy) > 1e-6 else 1e9)
    ex_, ey_ = W_M / 2 + dx * t, H_M / 2 + dy * t
    tip = np.array([ex_ + dx * 230, ey_ + dy * 230]); tail = np.array([ex_ - dx * 60, ey_ - dy * 60])
    ld.line(P([tail, tip]), fill=(70, 70, 70, 255), width=max(2, int(4 * S)))
    nrm = np.array([-dy, dx]); hb = tip - np.array([dx, dy]) * 55
    ld.polygon(P([tip, hb + nrm * 22, hb - nrm * 22]), fill=(70, 70, 70, 255))
    lx, ly = ex_ - dx * 160, ey_ - dy * 160
    emboss((lx * S, (ly - 45) * S), nm, F('ZillaSlab-Bold.ttf', 120), (100, 100, 100, 255), halo=True)
    ld.text((lx * S, (ly + 60) * S), f'{dist} km', font=F('ZillaSlab-Bold.ttf', 80), fill=(100, 100, 100, 255), anchor='mm', stroke_width=3, stroke_fill=(232, 232, 230, 200))
LB.save(OUT + '_labels.png')
json.dump({k: v for k, v in TH.items() if k != 'fields'}, open(OUT + '_theme.json', 'w'))
Image.alpha_composite(canvas, LB).convert('RGB').save(OUT + '_full_nolegend.png')
json.dump({'villages': [(v[0], v[1], v[2], v[3]) for v in VILLAGES], 'hills': [(h[4], h[0], h[1]) for h in HILLS],
           'bridges': [list(map(float, b)) for b in BRIDGES], 'mills': MILLS, 'mpp': MPP, 'size': [W, H],
           'center_fmg_px': [CX, CY]}, open(OUT + '_meta.json', 'w'), default=float, ensure_ascii=False)
print('ok', W, H, len(TREES), 'arbres', len(VILLAGES), 'villages', len(STREAMS), 'ruisseaux', len(BRIDGES), 'ponts', len(MILLS), 'moulins')
