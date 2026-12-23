"""Outils communs : couleurs, options contrôlées, primitives SVG."""
import colorsys, difflib, math, random, re
from xml.sax.saxutils import escape

NOIR = "#0d0d0d"
T, D, F = 4.6, 2.6, 1.7          # épaisseurs : contour, détail, fin
PEAUX = {"tres_claire": "#ffe3c4", "claire": "#ffd0a6", "halee": "#f0b88c",
         "mate": "#d79a6a", "brune": "#a86f47", "foncee": "#74492f"}
NOMS = {"noir": "#26262a", "blanc": "#ececec", "gris": "#a5a5a5", "gris_fonce": "#56565a", "or": "#cfa52c",
        "argent": "#c3c7cc", "acier": "#9aa0a6", "laiton": "#b8944f", "cuir": "#5d4130", "cuir_clair": "#8d6a48",
        "bois": "#6b4a35", "rouge": "#a3222b", "bordeaux": "#6e2b33", "bleu": "#2a4a86", "bleu_nuit": "#232f4d",
        "bleu_horizon": "#8ba0b5", "vert": "#2e6b3c", "vert_fonce": "#2f4a3b", "kaki": "#8d8562", "kaki_fonce": "#5b5643",
        "olive": "#5e6140", "feldgrau": "#5d675c", "brun": "#6a5440", "sable": "#c0a87c", "jaune": "#e0b22e",
        "orange": "#d2702a", "violet": "#5c3a75", "rose": "#c9788a", "creme": "#dcd6c4", "toile": "#a79a7c"}


class Erreur(Exception):
    pass


class Ctx:
    """Palette, motifs et avertissements d'une planche."""
    def __init__(self, palette=None):
        self.pal = dict(NOMS)
        self.pal.update(palette or {})
        self.defs, self.cache, self.warn, self.n = [], {}, [], 0

    def uid(self):
        self.n += 1
        return f"i{self.n}"

    def c(self, v, _d=0):
        """Couleur -> valeur de fill. Accepte #hex, nom de palette ou motif {camo|rayures|tartan|mailles}."""
        if v is None:
            return "none"
        if isinstance(v, dict):
            return self.motif(v)
        if v in self.pal and _d < 5:
            return self.c(self.pal[v], _d + 1)
        if isinstance(v, str) and (v.startswith(("#", "url(")) or v == "none"):
            return v
        near = difflib.get_close_matches(str(v), self.pal, 3)
        raise Erreur(f"Couleur inconnue : {v!r}. " + (f"Proche : {', '.join(near)}" if near else "Utiliser #rrggbb ou un nom de palette."))

    def plat(self, v):
        """Couleur unie représentative (pour dériver ombres et détails)."""
        for _ in range(6):
            if isinstance(v, dict):
                for k in ("camo", "rayures", "tartan", "mailles"):
                    if k in v:
                        v = v[k][0] if isinstance(v[k], list) else v[k]
                        break
                else:
                    raise Erreur(f"Motif inconnu : {v}")
            elif v in self.pal:
                v = self.pal[v]
            else:
                break
        return self.c(v)

    def ton(self, v, f):
        """f<1 assombrit, f>1 éclaircit."""
        h = self.plat(v).lstrip("#")
        if len(h) == 3:
            h = "".join(x * 2 for x in h)
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        hh, l, s = colorsys.rgb_to_hls(r, g, b)
        if f < 1 and l > .6:
            s *= .5          # les tons clairs assombris virent sinon à l'orange
        l = l * f if f <= 1 else l + (1 - l) * (f - 1)
        return "#%02x%02x%02x" % tuple(round(x * 255) for x in colorsys.hls_to_rgb(hh, max(0, min(1, l)), s))

    def motif(self, m):
        key = repr(sorted(m.items(), key=str))
        if key in self.cache:
            return self.cache[key]
        i, r = self.uid(), random.Random(m.get("graine", 7))
        if "camo" in m:
            cols, t, W = [self.plat(x) for x in m["camo"]], m.get("taille", 1), 170
            s = f'<rect width="{W}" height="{W}" fill="{cols[0]}"/>'
            for k, col in enumerate(cols[1:] * 2):
                for _ in range(5):
                    cx, cy, R = r.uniform(0, W), r.uniform(0, W), r.uniform(15, 27) * (1 if k < len(cols) - 1 else .6)
                    if m.get("style") == "eclats":
                        n, a0 = r.choice((3, 4, 4, 5)), r.uniform(0, 6.28)
                        d = "M" + "L".join(f"{cx+math.cos(a0+q*6.283/n)*R*r.uniform(.7,1.7):.1f},{cy+math.sin(a0+q*6.283/n)*R*r.uniform(.6,1.2):.1f}" for q in range(n)) + "Z"
                    elif m.get("style") == "pixel":
                        d = "".join(f"M{round((cx+r.gauss(0,R*.7))/7)*7},{round((cy+r.gauss(0,R*.45))/7)*7}h14v7h-14z" for _ in range(14))
                    else:
                        pts = [(cx + math.cos(a / 9 * 6.283) * R * r.uniform(.55, 1.5), cy + math.sin(a / 9 * 6.283) * R * r.uniform(.4, .95)) for a in range(9)]
                        d = lisse(pts)
                    for dx in (-W, 0, W):
                        for dy in (-W, 0, W):
                            s += f'<path d="{d}" fill="{col}" transform="translate({dx} {dy})"/>'
            p = f'<pattern id="{i}" width="{W}" height="{W}" patternUnits="userSpaceOnUse" patternTransform="scale({t})">{s}</pattern>'
        elif "rayures" in m:
            cols, l = [self.plat(x) for x in m["rayures"]], m.get("largeur", 12)
            s = "".join(f'<rect x="{k*l}" width="{l+.3}" height="10" fill="{c}"/>' for k, c in enumerate(cols))
            p = f'<pattern id="{i}" width="{l*len(cols)}" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate({m.get("angle", 0)})">{s}</pattern>'
        elif "tartan" in m:
            c = [self.plat(x) for x in m["tartan"]]
            c += [c[-1]] * (3 - len(c))
            s = (f'<rect width="36" height="36" fill="{c[0]}"/><g fill="{c[1]}" opacity=".6"><rect width="14" height="36"/><rect width="36" height="14"/></g>'
                 f'<g fill="{c[2]}"><rect x="24" width="2.4" height="36"/><rect y="24" width="36" height="2.4"/></g>')
            p = f'<pattern id="{i}" width="36" height="36" patternUnits="userSpaceOnUse">{s}</pattern>'
        elif "mailles" in m:
            c = m["mailles"]
            s = f'<rect width="9" height="8" fill="{self.plat(c)}"/><path d="M0,3a2.2,2.2 0 0 0 4.5,0a2.2,2.2 0 0 0 4.5,0M-2.2,7a2.2,2.2 0 0 0 4.5,0a2.2,2.2 0 0 0 4.5,0a2.2,2.2 0 0 0 4.5,0" fill="none" stroke="{self.ton(c,.5)}" stroke-width="1.2"/>'
            p = f'<pattern id="{i}" width="9" height="8" patternUnits="userSpaceOnUse">{s}</pattern>'
        else:
            raise Erreur(f"Motif inconnu : {m}. Types : camo, rayures, tartan, mailles.")
        self.defs.append(p)
        self.cache[key] = f"url(#{i})"
        return self.cache[key]


class Opt:
    """Dictionnaire d'options qui note les clés lues, pour signaler les fautes de frappe."""
    def __init__(self, d, defaut_type=None):
        self.d = {"type": d} if isinstance(d, str) else dict(d or {})
        if defaut_type and "type" not in self.d:
            self.d["type"] = defaut_type
        self.vu = {"type": None}

    def __call__(self, k, defaut=None):
        self.vu.setdefault(k, defaut)
        v = self.d.get(k)
        return defaut if v is None and k not in self.d else v

    @property
    def type(self):
        return self.d.get("type")

    def verifie(self, ctx, ou):
        for k in self.d:
            if k not in self.vu and not k.startswith("_"):
                ctx.warn.append(f"{ou} ({self.type}) : option « {k} » ignorée. Options acceptées : {', '.join(x for x in self.vu if x != 'type')}")


def lisse(pts):
    """Courbe fermée passant près des points (Catmull-Rom)."""
    n = len(pts)
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        d += "C%.1f,%.1f %.1f,%.1f %.1f,%.1f" % (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                                               p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    return d + "Z"


def P(d, fill="none", sw=T, st=NOIR, x=""):
    s = f' stroke="{st}" stroke-width="{sw}"' if sw else ""
    return f'<path d="{d}" fill="{fill}"{s} {x}/>'


def L(d, sw=D, st=NOIR, x=""):
    return P(d, "none", sw, st, x)


def O(cx, cy, r, fill="none", sw=D, ry=None, st=NOIR):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{ry or r}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>'


def G(s, t="", x=""):
    return f'<g transform="{t}" {x}>{s}</g>' if t else f"<g {x}>{s}</g>"


def mir(s):
    """Pièce + son symétrique par rapport à l'axe du corps."""
    return s + G(s, "scale(-1 1)")


def lis(d, col, w):
    """Galon : trait coloré liseré de noir."""
    return L(d, w + 3.4) + L(d, w, col)


def poil(cx, cy, rx, ry, col, ctx, graine=1, n=26, amp=.13, sw=T):
    """Masse de fourrure ou de plumes à bord dentelé."""
    r, pts = random.Random(graine), []
    for i in range(n * 2):
        a = i / (n * 2) * math.tau
        k = 1 + (amp if i % 2 else -amp * .35) * r.uniform(.6, 1.2)
        pts.append((cx + math.cos(a) * rx * k, cy + math.sin(a) * ry * k))
    s = P("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z", ctx.c(col), sw)
    t = ""
    for _ in range(int(n * .8)):
        a, q = r.uniform(0, math.tau), r.uniform(.15, .75)
        x, y = cx + math.cos(a) * rx * q, cy + math.sin(a) * ry * q
        t += f"M{x-4:.1f},{y-2:.1f}l4,5l4,-5"
    return s + L(t, F, ctx.ton(col, .62))


def ruban(pts, w):
    """Bande droite de largeur w entre deux points (polygone)."""
    (x1, y1), (x2, y2) = pts
    a = math.atan2(y2 - y1, x2 - x1)
    dx, dy = -math.sin(a) * w / 2, math.cos(a) * w / 2
    return f"M{x1+dx:.1f},{y1+dy:.1f}L{x2+dx:.1f},{y2+dy:.1f}L{x2-dx:.1f},{y2-dy:.1f}L{x1-dx:.1f},{y1-dy:.1f}Z"
