"""Texte mesuré, document SVG et export PNG."""
import functools
import os
import shutil
import subprocess
import sys

from .base import *

POLICE = "Roboto, 'Noto Sans', 'DejaVu Sans', 'Liberation Sans', Arial, sans-serif"


@functools.lru_cache(None)
def _fonte(t):
    try:
        from PIL import ImageFont
    except ImportError:      # sans Pillow : largeurs estimées
        return None
    f = "DejaVuSans-Bold.ttf"
    if shutil.which("fc-match"):
        for nom in ("Roboto", "Noto Sans", "DejaVu Sans", "Liberation Sans", "Arial"):
            r = subprocess.run(["fc-match", "-f", "%{family}|%{file}", nom + ":bold"], capture_output=True, text=True).stdout
            if nom.lower() in r.split("|")[0].lower():
                f = r.split("|")[1]
                break
    try:
        q = ImageFont.truetype(f, t)
    except OSError:
        return None
    try:
        q.set_variation_by_name("Bold")
    except Exception:
        pass
    return q


def larg(txt, t):
    f = _fonte(100)
    return (f.getlength(txt) if f else len(txt) * 58) * t / 100 * 1.02


def coupe(txt, t, w):
    lignes = []
    txt = re.sub(r"« +", "«\u00a0", re.sub(r" +([»;:!?])", "\u00a0\\1", str(txt)))   # espaces insécables
    for par in txt.split("\n"):
        cur = ""
        for m in par.split(" "):
            if cur and larg(cur + " " + m, t) > w:
                lignes.append(cur)
                cur = m
            else:
                cur = (cur + " " + m).strip()
        lignes.append(cur)
    return lignes


def ajuste(txt, w, h, tmax, tmin, inter=1.16):
    """Plus grande taille telle que le texte tienne dans w x h."""
    for t in range(tmax, tmin - 1, -1):
        l = coupe(txt, t, w)
        if len(l) * t * inter <= h and all(larg(x, t) <= w for x in l):
            return t, l
    return tmin, coupe(txt, tmin, w)


def texte(x, y, s, t, a="middle", c=NOIR):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{t}" text-anchor="{a}" fill="{c}" class="t">{escape(s)}</text>'


def svgdoc(ctx, s, w, h, fond="#fff"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<style>.t{{font-family:{POLICE};font-weight:700}}</style><defs>{"".join(ctx.defs)}</defs>'
            f'<rect width="{w}" height="{h}" fill="{fond}"/><g stroke-linejoin="round" stroke-linecap="round">{s}</g></svg>')


def png(svg, dest):
    """SVG -> PNG : rsvg-convert, sinon cairosvg, sinon Chrome."""
    src = os.path.splitext(dest)[0] + ".svg"
    open(src, "w", encoding="utf-8").write(svg)
    if dest.endswith(".svg"):
        return src
    if shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "--unlimited", src, "-o", dest], check=True)
        return dest
    try:
        import cairosvg
        cairosvg.svg2png(url=src, write_to=dest)
        return dest
    except ImportError:
        pass
    for b in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        if shutil.which(b):
            w, h = re.search(r'width="(\d+)" height="(\d+)"', svg).groups()
            subprocess.run([b, "--headless", "--no-sandbox", "--hide-scrollbars", f"--window-size={w},{h}", f"--screenshot={os.path.abspath(dest)}", "file://" + os.path.abspath(src)], check=True, capture_output=True)
            return dest
    sys.exit(f"SVG écrit ({src}) mais aucun convertisseur PNG. Installer : pip install cairosvg")
