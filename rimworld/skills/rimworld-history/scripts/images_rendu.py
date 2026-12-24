#!/usr/bin/env python3
"""Images du mod Progress Renderer : sélection par seed, frise recadrée sur la colonie.

  images_rendu.py DOSSIER_IMAGES --sauvegarde S.rws --lister
  images_rendu.py DOSSIER_IMAGES --sauvegarde S.rws --out DIR [--zone X,Z,R] [--depuis A-Q-JJ] [--jusqua A-Q-JJ]
"""
import argparse, os, re, sys
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = 20000 * 20000
NOM = re.compile(r"^rimworld-(?P<seed>.+)-(?P<a>\d{4})-(?P<q>\d)-(?P<j>\d\d)-(?P<h>\d\d)-"
                 r"(?P<tuile>\d+),(?P<couche>\d+)(?:-alt(?P<alt>\d+))?\.(?:jpe?g|png)$", re.I)
QUADRUMS = {"1": "avrimai", "2": "juilloût", "3": "septobre", "4": "décembary"}


def lire_sauvegarde(chemin):
    """Seed, et pour chaque carte : tuile, taille, zone rendue, bâtiments du joueur."""
    try:
        from lxml import etree
        racine = etree.parse(chemin, etree.XMLParser(huge_tree=True)).getroot()
    except ImportError:
        racine = ET.parse(chemin).getroot()
    g = racine.find("game")
    seed = g.findtext("world/info/seedString")
    objets = {"WorldObject_" + (o.findtext("ID") or ""): (o.findtext("tile"), o.findtext("faction"))
              for o in g.findall("world/worldObjects/worldObjects/li")}
    cartes = {}
    for m in g.findall("maps/li"):
        tuile, faction = objets.get(m.findtext("mapInfo/parent"), (None, None))
        if not tuile:
            continue
        taille = [int(v) for v in m.findtext("mapInfo/size").strip("() ").split(",")]
        zone, ancienne = None, None
        for c in m.iter("li"):
            if (c.get("Class") or "").endswith("MapComponent_RenderManager"):
                v = [c.findtext(k) for k in ("rsTargetStartX", "rsTargetStartZ", "rsTargetEndX", "rsTargetEndZ")]
                if all(v):
                    zone = [int(x) for x in v]
                v = [c.findtext(k) for k in ("rsOldStartX", "rsOldStartZ", "rsOldEndX", "rsOldEndZ")]
                if all(v):
                    ancienne = [int(x) for x in v]
        bats = []
        for t in m.findall("things/thing"):
            cls = t.get("Class") or ""
            if cls.startswith("Building") and t.findtext("faction") == faction and t.findtext("pos"):
                x, _, z = (int(v) for v in t.findtext("pos").strip("() ").split(","))
                bats.append((x, z))
        cartes[tuile.split(",")[0]] = {"taille": (taille[0], taille[2]),
                                       "zones": [z for z in (zone, ancienne, [0, 0, taille[0], taille[2]]) if z], "bats": bats}
    return seed, cartes


def lister(dossier, seed):
    """Une image par date et par tuile ; en cas de -altN, la plus haute (la dernière rendue)."""
    vues = {}
    for racine, _, fichiers in os.walk(dossier):
        for f in fichiers:
            m = NOM.match(f)
            if not m or m["seed"] != seed:
                continue
            cle = (m["a"], m["q"], m["j"], m["h"], m["tuile"], m["couche"])
            alt = int(m["alt"] or 0)
            if cle not in vues or alt > vues[cle][0]:
                vues[cle] = (alt, os.path.join(racine, f))
    return [(k, v[1]) for k, v in sorted(vues.items())]


def zone_colonie(bats):
    """Carré autour des bâtiments, sans les quelques constructions isolées."""
    if not bats:
        return None
    def bornes(vals):
        v = sorted(vals)
        return v[int(len(v) * 0.08)], v[int(len(v) * 0.92)]
    x0, x1 = bornes([b[0] for b in bats])
    z0, z1 = bornes([b[1] for b in bats])
    return ((x0 + x1) // 2, (z0 + z1) // 2, max(20, max(x1 - x0, z1 - z0) // 2 + 8))


def police():
    for nom in ("DejaVuSans.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(nom, 16)
        except OSError:
            pass
    return None


def recadrer(chemin, carte, zone, cote):
    im = Image.open(chemin).convert("RGB")
    # La zone photographiée peut changer en cours de partie : prendre celle dont les proportions collent à l'image.
    def ecart(c):
        return abs((c[2] - c[0]) / (c[3] - c[1]) - im.width / im.height)
    sx0, sz0, sx1, sz1 = min(carte["zones"], key=lambda c: round(ecart(c), 2))
    ex, ez = im.width / (sx1 - sx0), im.height / (sz1 - sz0)
    x, z, r = zone
    # Le z du jeu monte vers le nord, le y de l'image descend.
    boite = (max(0, int((x - r - sx0) * ex)), max(0, int((sz1 - z - r) * ez)),
             min(im.width, int((x + r - sx0) * ex)), min(im.height, int((sz1 - z + r) * ez)))
    if boite[2] <= boite[0] or boite[3] <= boite[1]:
        return None
    im = im.crop(boite)
    im.thumbnail((cote, cote), Image.LANCZOS)
    histo = im.convert("L").histogram()
    cumul, haut = 0, 255
    for niveau, n in enumerate(histo):
        cumul += n
        if cumul >= 0.99 * im.width * im.height:
            haut = max(niveau, 1)
            break
    gain = min(4.0, max(1.0, 220 / haut))
    return im.point(lambda v: min(255, int(v * gain)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dossier")
    p.add_argument("--sauvegarde", required=True)
    p.add_argument("--lister", action="store_true")
    p.add_argument("--out")
    p.add_argument("--zone", help="X,Z,R en cases (même format que comparer_cartes.py)")
    p.add_argument("--depuis")
    p.add_argument("--jusqua")
    a = p.parse_args()
    seed, cartes = lire_sauvegarde(a.sauvegarde)
    images = lister(a.dossier, seed)
    borne = lambda s: tuple(x.zfill(n) for x, n in zip(s.split("-"), (4, 1, 2)))
    images = [(k, f) for k, f in images
              if (not a.depuis or k[:3] >= borne(a.depuis)) and (not a.jusqua or k[:3] <= borne(a.jusqua))]
    print(f"seed « {seed} » : {len(images)} image(s)")
    for k, f in images:
        print(f"  {int(k[2])} {QUADRUMS[k[1]]} {k[0]}, {int(k[3])} h  tuile {k[4]},{k[5]}"
              f"{'' if k[4] in cartes else '  (carte absente de cette sauvegarde)'}  {os.path.basename(f)}")
    if a.lister:
        return
    if not a.out:
        sys.exit("--out manquant")
    os.makedirs(a.out, exist_ok=True)
    for tuile, carte in cartes.items():
        lot = [(k, f) for k, f in images if k[4] == tuile]
        zone = tuple(int(v) for v in a.zone.split(",")) if a.zone else zone_colonie(carte["bats"])
        if not lot or not zone:
            continue
        cote, col = 500, 3
        planche = Image.new("RGB", (col * cote, ((len(lot) + col - 1) // col) * (cote + 28)), "black")
        d = ImageDraw.Draw(planche)
        n = 0
        for k, f in lot:
            vignette = recadrer(f, carte, zone, cote)
            if vignette is None:
                continue
            px, py = (n % col) * cote, (n // col) * (cote + 28)
            planche.paste(vignette.resize((cote, cote)), (px, py + 28))
            d.text((px + 8, py + 8), f"{int(k[2])} {QUADRUMS[k[1]]} {k[0]} - {int(k[3])} h", fill="white", font=police())
            n += 1
        chemin = os.path.join(a.out, f"frise_{seed}_{tuile}.jpg".replace(" ", "_"))
        planche.save(chemin, quality=88)
        print(f"frise : {chemin} ({n} images, zone {zone})")


if __name__ == "__main__":
    main()
