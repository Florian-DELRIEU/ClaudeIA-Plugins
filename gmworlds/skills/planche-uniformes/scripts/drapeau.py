"""Emblèmes et drapeaux. Un emblème est dessiné dans un cercle de rayon 1 centré sur 0,0."""
import math
from base import *


def _poly(pts):
    return "M" + "L".join(f"{x:.3f},{y:.3f}" for x, y in pts) + "Z"


def etoile(n=5, r=.42, rot=-90):
    return _poly([((1 if i % 2 == 0 else r) * math.cos(math.radians(rot + i * 180 / n)), (1 if i % 2 == 0 else r) * math.sin(math.radians(rot + i * 180 / n))) for i in range(2 * n)])


def _engrenage(n=10):
    p = []
    for i in range(n):
        for a, r in ((-.3, .78), (-.2, 1), (.2, 1), (.3, .78)):
            t = (i + a) * math.tau / n
            p.append((r * math.cos(t), r * math.sin(t)))
    return _poly(p) + "M.4,0A.4,.4 0 1 0 -.4,0A.4,.4 0 1 0 .4,0Z"


def _laurier():
    d = ""
    for s in (1, -1):
        for i in range(8):
            a = math.radians(82 - i * 20)
            x, y = s * .78 * math.cos(a), .78 * math.sin(a)
            for e in (.55, -.55):
                t = math.atan2(-math.cos(a), s * math.sin(a)) + e * s
                ux, uy = math.cos(t), math.sin(t)
                d += f"M{x:.3f},{y:.3f}Q{x+.14*ux-.09*uy:.3f},{y+.14*uy+.09*ux:.3f} {x+.3*ux:.3f},{y+.3*uy:.3f}Q{x+.14*ux+.09*uy:.3f},{y+.14*uy-.09*ux:.3f} {x:.3f},{y:.3f}Z"
    return d


def _aigle():
    # aigle héraldique stylisé, ailes déployées
    aile = "M.12,-.3L.3,-.62L.55,-.8L.98,-.78L.84,-.62L.98,-.5L.8,-.4L.9,-.24L.7,-.18L.76,0L.55,.02L.56,.2L.36,.14L.16,.2Z"
    m = "M-.12,-.3L-.3,-.62L-.55,-.8L-.98,-.78L-.84,-.62L-.98,-.5L-.8,-.4L-.9,-.24L-.7,-.18L-.76,0L-.55,.02L-.56,.2L-.36,.14L-.16,.2Z"
    corps = "M-.02,-.9C.16,-.92 .2,-.74 .12,-.6L.16,.2L.1,.4L.34,.92L.1,.78L0,.98L-.1,.78L-.34,.92L-.1,.4L-.16,.2L-.12,-.55L-.14,-.68L-.36,-.66L-.18,-.8Z"
    return aile + m + corps


def _couronne():
    return "M-.8,.55L-.95,-.35L-.45,.05L0,-.7L.45,.05L.95,-.35L.8,.55ZM-.8,.66H.8V.86H-.8Z"


def _tour():
    return "M-.62,.95V-.35H-.75V-.9H-.42V-.65H-.17V-.9H.17V-.65H.42V-.9H.75V-.35H.62V.95H.2V.5A.2,.2 0 0 0 -.2,.5V.95Z"


def _epees():
    e = "M-.07,-1L.03,-.86L.03,.42H.26V.55H.03V.86H-.17V.55H-.4V.42H-.17V-.86Z"
    return e


EMBLEMES = {
    "soleil": lambda: etoile(20, .55), "soleil_12": lambda: etoile(12, .6), "etoile": etoile, "etoile_4": lambda: etoile(4, .3),
    "etoile_6": lambda: etoile(6, .577), "etoile_8": lambda: etoile(8, .5), "eclat": lambda: etoile(16, .72),
    "croissant": lambda: "M.45,-.85A.95,.95 0 1 0 .45,.85A.74,.74 0 1 1 .45,-.85Z",
    "croix": lambda: "M-.3,-1H.3V-.3H1V.3H.3V1H-.3V.3H-1V-.3H-.3Z",
    "croix_pattee": lambda: "M-.45,-1H.45L.14,-.14L1,-.45V.45L.14,.14L.45,1H-.45L-.14,.14L-1,.45V-.45L-.14,-.14Z",
    "disque": lambda: "M1,0A1,1 0 1 0 -1,0A1,1 0 1 0 1,0Z",
    "anneau": lambda: "M1,0A1,1 0 1 0 -1,0A1,1 0 1 0 1,0ZM.7,0A.7,.7 0 1 1 -.7,0A.7,.7 0 1 1 .7,0Z",
    "losange": lambda: "M0,-1L.7,0L0,1L-.7,0Z", "triangle": lambda: "M0,-.9L.95,.75H-.95Z",
    "ecu": lambda: "M-.8,-.95H.8V.05C.8,.55 .4,.85 0,1C-.4,.85 -.8,.55 -.8,.05Z",
    "engrenage": _engrenage, "laurier": _laurier, "aigle": _aigle, "couronne": _couronne, "tour": _tour,
    "ancre": lambda: "M-.09,-.5H-.4V-.66H-.09V-.7A.17,.17 0 1 1 .09,-.7V-.66H.4V-.5H.09V.62C.4,.56 .6,.36 .64,.14L.48,.2L.72,-.14L.94,.2L.8,.18C.74,.6 .4,.88 0,.95C-.4,.88 -.74,.6 -.8,.18L-.94,.2L-.72,-.14L-.48,.2L-.64,.14C-.6,.36 -.4,.56 -.09,.62Z",
    "montagne": lambda: "M-1,.7L-.4,-.35L-.18,-.02L.2,-.8L1,.7Z",
    "sapin": lambda: "M0,-1L.38,-.42H.2L.56,.1H.32L.72,.62H.12V.95H-.12V.62H-.72L-.32,.1H-.56L-.2,-.42H-.38Z",
    "flamme": lambda: "M.05,-1C.1,-.55 .62,-.3 .6,.3C.58,.75 .3,.95 0,.95C-.32,.95 -.6,.72 -.58,.3C-.57,.02 -.4,-.12 -.34,-.4C-.18,-.3 -.14,-.16 -.14,-.04C.04,-.3 .1,-.6 .05,-1Z",
    "eclair": lambda: "M.25,-1L-.5,.12H-.08L-.3,1L.52,-.2H.08L.42,-1Z",
    "epee": _epees, "fleur": lambda: "M0,-1C.3,-.6 .28,-.3 .12,0H.2C.3,-.42 .72,-.5 .78,-.12C.8,.12 .58,.2 .46,.06C.42,.22 .3,.26 .2,.24V.4H.14L.26,.8L0,.98L-.26,.8L-.14,.4H-.2V.24C-.3,.26 -.42,.22 -.46,.06C-.58,.2 -.8,.12 -.78,-.12C-.72,-.5 -.3,-.42 -.2,0H-.12C-.28,-.3 -.3,-.6 0,-1Z",
    "chevron": lambda: "M0,-.5L1,.35V.8L0,-.05L-1,.8V.35Z",
}
DOUBLES = {"epees_croisees": "epee"}


def emblem(ctx, spec, cx, cy, r, sw=0):
    """Dessine un emblème (nom, dict {type,couleur,taille,rotation,contour,chemin} ou liste d'emblèmes superposés)."""
    if isinstance(spec, list):
        return "".join(emblem(ctx, e, cx, cy, r, sw) for e in spec)
    o = Opt(spec)
    col, k = ctx.c(o("couleur", "or")), r * o("taille", 1)
    cx, cy = cx + r * o("dx", 0), cy + r * o("dy", 0)
    rot = o("rotation", 0)
    lw = o("contour", sw)
    a = f'fill="{col}" fill-rule="evenodd"' + (f' stroke="{NOIR}" stroke-width="{lw/k:.4f}" stroke-linejoin="round"' if lw else "")
    chemin = o("chemin")
    if o.type in DOUBLES:
        d = EMBLEMES[DOUBLES[o.type]]()
        s = "".join(f'<path d="{d}" transform="rotate({q})" {a}/>' for q in (-45, 45))
    else:
        if not chemin and o.type not in EMBLEMES:
            near = difflib.get_close_matches(str(o.type), EMBLEMES, 3)
            raise Erreur(f"Emblème inconnu : {o.type!r}. Proche : {near or list(EMBLEMES)}")
        s = f'<path d="{chemin or EMBLEMES[o.type]()}" {a}/>'
    o.verifie(ctx, "emblème")
    return f'<g transform="translate({cx:.2f} {cy:.2f}) rotate({rot}) scale({k:.3f})">{s}</g>'


def _fond(ctx, o, W, H):
    t, cs = o.type, [ctx.c(c) for c in o("couleurs", ["blanc", "rouge"])]
    R = lambda x, y, w, h, c: f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>'
    def bandes(vert):
        pr = o("proportions") or [1] * len(cs)
        s, p, tot = "", 0, sum(pr)
        for c, q in zip(cs, pr):
            s += R(W * p / tot, 0, W * q / tot + .5, H, c) if vert else R(0, H * p / tot, W, H * q / tot + .5, c)
            p += q
        return s
    c = lambda i: cs[i % len(cs)]
    if t == "uni":
        return R(0, 0, W, H, c(0))
    if t in ("bandes", "bandes_verticales"):
        return bandes(t != "bandes")
    if t in ("croix", "croix_nordique"):
        e, x = o("epaisseur", .2) * H, W * (.5 if t == "croix" else .36)
        s = R(0, 0, W, H, c(0))
        for col, k in ((c(1), 1), (c(2), .5)) if len(cs) > 2 else ((c(1), 1),):
            s += R(x - e * k / 2, 0, e * k, H, col) + R(0, H / 2 - e * k / 2, W, e * k, col)
        return s
    if t == "sautoir":
        e = o("epaisseur", .2) * H
        return R(0, 0, W, H, c(0)) + "".join(f'<path d="M0,0L{W},{H}M{W},0L0,{H}" stroke="{col}" stroke-width="{e*k}"/>' for col, k in ([(c(1), 1)] + ([(c(2), .5)] if len(cs) > 2 else [])))
    if t == "ecartele":
        q = cs if len(cs) >= 4 else [c(0), c(1), c(1), c(0)]
        return "".join(R(W / 2 * (i % 2), H / 2 * (i // 2), W / 2 + .5, H / 2 + .5, q[i]) for i in range(4))
    if t == "diagonale":
        return R(0, 0, W, H, c(0)) + f'<path d="M0,{H}L{W},0V{H}Z" fill="{c(1)}"/>' + (f'<path d="M0,{H}L{W},0" stroke="{c(2)}" stroke-width="{H*o("epaisseur",.2)}"/>' if len(cs) > 2 else "")
    if t == "rayons":
        n, s = o("nombre", 16), R(0, 0, W, H, c(0))
        for i in range(0, n):
            a, b = (i - .25) * math.tau / n, (i + .25) * math.tau / n
            s += f'<path d="M{W/2},{H/2}L{W/2+W*2*math.cos(a):.1f},{H/2+W*2*math.sin(a):.1f}L{W/2+W*2*math.cos(b):.1f},{H/2+W*2*math.sin(b):.1f}Z" fill="{c(1)}"/>'
        return s
    raise Erreur(f"Fond de drapeau inconnu : {t!r}. Types : {', '.join(FONDS)}")


FONDS = ["uni", "bandes", "bandes_verticales", "croix", "croix_nordique", "sautoir", "ecartele", "diagonale", "rayons"]


def drapeau(ctx, spec, W, H):
    o = Opt(spec, "bandes")
    i = ctx.uid()
    s = _fond(ctx, o, W, H)
    if o("triangle"):
        s += f'<path d="M0,0L{W*.36:.1f},{H/2}L0,{H}Z" fill="{ctx.c(o("triangle"))}"/>'
    ca = o("canton")
    if ca:
        q = Opt(ca, "uni")
        w, h = W * q("largeur", .4), H * q("hauteur", .5)
        s += _fond(ctx, q, w, h)
        if q("emblemes"):
            s += emblem(ctx, q("emblemes"), w / 2, h / 2, h * .36)
        q.verifie(ctx, "canton")
    b = o("bordure")
    if b:
        e = H * .07
        s += f'<rect x="{e/2}" y="{e/2}" width="{W-e}" height="{H-e}" fill="none" stroke="{ctx.c(b)}" stroke-width="{e}" stroke-linejoin="miter"/>'
    for e in o("emblemes", []) or []:
        e = {"type": e} if isinstance(e, str) else dict(e)
        x, y = e.pop("x", .5), e.pop("y", .5)
        e.setdefault("taille", .3)
        s += emblem(ctx, e, W * x, H * y, H)
    ep = o("contour", 3)
    o.verifie(ctx, "drapeau")
    ctx.defs.append(f'<clipPath id="{i}"><rect width="{W}" height="{H}"/></clipPath>')
    return f'<g clip-path="url(#{i})">{s}</g><rect width="{W}" height="{H}" fill="none" stroke="{NOIR}" stroke-width="{ep}" stroke-linejoin="miter"/>'


def cocarde(ctx, cols, cx, cy, r):
    s = ""
    for i, c in enumerate(cols):
        s += O(cx, cy, r * (1 - i / len(cols)), ctx.c(c), D if i == 0 else 0)
    return s
