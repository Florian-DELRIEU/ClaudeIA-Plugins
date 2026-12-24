import json, sys
if len(sys.argv) < 3: sys.exit('Usage : poster.py PREFIXE SORTIE.jpg [CONFIG.json]')
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
m = json.load(open(sys.argv[1]+'_meta.json')); mpp = m['mpp']
body = Image.open(sys.argv[1]+'_full_nolegend.png').convert('RGB'); W, H = body.size
BH = 640; HW = 5000; SC = HW / W            # cartouche dessiné à 5000 px de large puis mis à l'échelle
hdr = Image.new('RGB', (HW, BH), (255, 255, 255)); d = ImageDraw.Draw(hdr)
import os
FO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts') + os.sep
fell = lambda z: ImageFont.truetype(FO + 'IMFellEnglish.ttf', z)
zb = lambda z: ImageFont.truetype(FO + 'ZillaSlab-Bold.ttf', z)
zi = lambda z: ImageFont.truetype(FO + 'ZillaSlab-Italic.ttf', z)
def lib(z):
    for f in ('/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf', 'arial.ttf', 'Arial.ttf', 'DejaVuSans.ttf'):
        try: return ImageFont.truetype(f, z)
        except OSError: pass
    return ImageFont.truetype(FO + 'ZillaSlab-Bold.ttf', z)
CFG = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 else {}
CART = CFG.get('cartouche', {})
d.text((40, 10), CART.get('titre', ''), font=fell(330), fill=(15, 15, 15))
d.text((50, 360), CART.get('sous_titre', ''), font=fell(96), fill=(25, 25, 25))
d.text((55, 520), CART.get('situation', 'Terrain'), font=lib(70), fill=(20, 20, 20))
def bar(x, y, length_m, label, ticks, col):
    L = length_m / mpp * SC
    d.text((x - 30, y), label, font=lib(52), fill=col, anchor='rm')
    d.line([x, y + 18, x + L, y + 18], fill=col, width=4)
    for i in range(ticks + 1):
        xx = x + L * i / ticks; d.line([xx, y + 18 - (26 if i in (0, ticks) else 16), xx, y + 18], fill=col, width=4)
bar(1450, 80, 1609.344, '1 mille', 8, (20, 20, 20))
bar(1450, 190, 914.4, '1 000 yards', 10, (20, 20, 20))
bar(1450, 300, 1000, '1 000 m', 10, (30, 50, 200))
# petite légende du terrain
lx, ly = 2700, 70
items = [('bois', 'tree'), ('prairie humide', 'meadow'), ('village et parcelles', 'vill'), ('route / chemin', 'road'), ('moulin à vent', 'mill')]
TH = json.load(open(sys.argv[1]+'_theme.json'))
for i, (lab, kind) in enumerate(items):
    y = ly + i * 92; x = lx
    if kind == 'tree':
        for k in range(5):
            cx = x + 20 + k * 22; d.ellipse([cx - 11, y + 8, cx + 11, y + 30], fill=tuple(TH['crown']))
    elif kind == 'meadow': d.rectangle([x, y + 4, x + 120, y + 34], fill=tuple(TH['meadow']))
    elif kind == 'vill':
        d.rectangle([x, y + 2, x + 120, y + 36], fill=tuple(TH['garden']), outline=(112, 110, 106), width=2)
        for k in range(4): d.rectangle([x + 6 + k * 29, y + 6, x + 26 + k * 29, y + 18], fill=tuple(TH['roof']), outline=(70, 60, 52), width=2)
    elif kind == 'road':
        d.line([x, y + 12, x + 120, y + 12], fill=(168, 160, 144), width=8); d.line([x, y + 12, x + 120, y + 12], fill=(214, 206, 188), width=5)
        d.line([x, y + 30, x + 120, y + 30], fill=(214, 206, 188), width=3)
    else:
        cx, cy = x + 60, y + 19; d.line([cx - 16, cy - 16, cx + 16, cy + 16], fill=(40, 38, 36), width=4); d.line([cx - 16, cy + 16, cx + 16, cy - 16], fill=(40, 38, 36), width=4)
    d.text((x + 150, y + 19), lab, font=zi(54), fill=(40, 40, 40), anchor='lm')
d.text((HW - 60, 560), CART.get('credit', "Carte originale — terrain reconstitué d'après une carte FMG.") + f" 1 px = {mpp:g} m. Lumière du nord-ouest.", font=zi(34), fill=(90, 90, 90), anchor='rm')
hh = int(round(BH / SC)); img = Image.new('RGB', (W, H + hh), (255, 255, 255))
img.paste(hdr.resize((W, hh), Image.LANCZOS), (0, 0)); img.paste(body, (0, hh))
img.save(sys.argv[2], quality=88, subsampling=0)

print(img.size)
