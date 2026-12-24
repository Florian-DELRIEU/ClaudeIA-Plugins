"""Emblèmes et drapeaux. Un emblème est dessiné dans un cercle de rayon 1 centré sur 0,0."""
import json
import math
import os

from .base import *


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


def _rond(cx, cy, r):
    return f"M{cx+r:.3f},{cy:.3f}A{r},{r} 0 1 0 {cx-r:.3f},{cy:.3f}A{r},{r} 0 1 0 {cx+r:.3f},{cy:.3f}Z"


def _roue(n=8):
    d = _rond(0, 0, 1) + _rond(0, 0, .8) + _rond(0, 0, .2)
    for i in range(n):
        a = i * math.tau / n
        ux, uy, w = math.cos(a), math.sin(a), .05
        d += _poly([(ux * .19 - uy * w, uy * .19 + ux * w), (ux * .81 - uy * w, uy * .81 + ux * w), (ux * .81 + uy * w, uy * .81 - ux * w), (ux * .19 + uy * w, uy * .19 - ux * w)])
    return d


def _epi():
    d = "M-.045,-.3H.045V1H-.045Z" + "M0,-1C.16,-.8 .16,-.6 0,-.42C-.16,-.6 -.16,-.8 0,-1Z"
    for y in (-.5, -.22, .06, .34):
        for q in (1, -1):
            d += f"M{q*.06:.2f},{y+.3:.2f}C{q*.1:.2f},{y+.02:.2f} {q*.26:.2f},{y-.14:.2f} {q*.44:.2f},{y-.2:.2f}C{q*.46:.2f},{y+.04:.2f} {q*.32:.2f},{y+.24:.2f} {q*.06:.2f},{y+.3:.2f}Z"
    return d


def _feuille():
    m = [(0, -1), (.17, -.62), (.36, -.72), (.3, -.24), (.56, -.5), (.62, -.32), (.96, -.36), (.84, -.04), (.98, .08), (.5, .42), (.56, .58), (.06, .5), (.07, 1)]
    return _poly(m + [(-x, y) for x, y in reversed(m[1:])])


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
    "roue": _roue, "epi": _epi, "feuille": _feuille,
    "arbre": lambda: "M-.1,.95V.42C-.5,.56 -.86,.34 -.8,0C-.98,-.3 -.74,-.62 -.44,-.62C-.34,-1 .34,-1 .44,-.62C.74,-.62 .98,-.3 .8,0C.86,.34 .5,.56 .1,.42V.95Z",
    "cle": lambda: _rond(0, -.62, .36) + _rond(0, -.62, .18) + "M-.08,-.28H.08V1H-.08ZM.08,.52H.42V.66H.08ZM.08,.78H.34V.92H.08Z",
    "navire": lambda: "M-.95,.42H.95C.86,.72 .7,.88 .5,.9H-.5C-.7,.88 -.86,.72 -.95,.42ZM-.04,-1H.04V.42H-.04ZM.1,-.88C.5,-.6 .72,-.2 .74,.28H.1ZM-.1,-.66C-.4,-.44 -.6,-.12 -.64,.28H-.1Z",
    "marteau": lambda: "M-.09,-.36H.09V1H-.09ZM-.56,-.9H.4L.62,-.72V-.52L.4,-.36H-.56Z",
    "crane": lambda: "M-.34,.44C-.7,.34 -.82,.06 -.78,-.26C-.72,-.74 -.36,-.95 0,-.95C.36,-.95 .72,-.74 .78,-.26C.82,.06 .7,.34 .34,.44V.8H-.34Z" + _rond(-.32, -.12, .2) + _rond(.32, -.12, .2) + "M0,.1L.1,.32H-.1ZM-.14,.52H-.08V.8H-.14ZM.08,.52H.14V.8H.08Z",
    "ailes": lambda: "".join(f"M{q*.1:.2f},.1L{q*.16:.2f},-.42L{q*.98:.2f},-.62L{q*.9:.2f},-.36L{q*.8:.2f},-.36L{q*.74:.2f},-.1L{q*.62:.2f},-.12L{q*.54:.2f},.12L{q*.42:.2f},.08L{q*.34:.2f},.34L{q*.1:.2f},.42Z" for q in (1, -1)),
    "oeil": lambda: "M-1,0C-.55,-.6 .55,-.6 1,0C.55,.6 -.55,.6 -1,0ZM.42,0A.42,.42 0 1 0 -.42,0A.42,.42 0 1 0 .42,0Z" + _rond(0, 0, .2),
    "sablier": lambda: "M-.6,-1H.6V-.82H-.6ZM-.6,.82H.6V1H-.6ZM-.46,-.72H.46C.46,-.3 .12,-.16 .08,0C.12,.16 .46,.3 .46,.72H-.46C-.46,.3 -.12,.16 -.08,0C-.12,-.16 -.46,-.3 -.46,-.72Z",
    "cloche": lambda: "M-.14,-.8V-1H.14V-.8C.5,-.7 .56,-.36 .58,0C.6,.34 .7,.46 .86,.56V.7H-.86V.56C-.7,.46 -.6,.34 -.58,0C-.56,-.36 -.5,-.7 -.14,-.8ZM-.2,.78H.2C.2,1.05 -.2,1.05 -.2,.78Z",
    "chevron": lambda: "M0,-.5L1,.35V.8L0,-.05L-1,.8V.35Z",
}
DOUBLES = {"epees_croisees": "epee", "cles_croisees": "cle", "marteaux_croises": "marteau"}
DISPOSITIONS = ["cercle", "arc", "ligne", "colonne"]


def emblem(ctx, spec, cx, cy, r, sw=0):
    """Dessine un emblème : nom, dictionnaire d'options, ou liste d'emblèmes superposés."""
    if isinstance(spec, list):
        return "".join(emblem(ctx, e, cx, cy, r, sw) for e in spec)
    o = Opt(spec)
    col, taille = ctx.c(o("couleur", "or")), o("taille", 1)
    k = r * taille
    cx, cy = cx + r * o("dx", 0), cy + r * o("dy", 0)
    rot, lw = o("rotation", 0), o("contour", sw)
    dispo, n, ray, oriente = o("disposition"), o("nombre", 5), o("rayon", .3), o("oriente", False)
    champ, charge, bord, chemin = o("champ"), o("charge"), o("bord"), o("chemin")
    if o.type not in DOUBLES and not chemin and o.type not in EMBLEMES:
        near = difflib.get_close_matches(str(o.type), [*EMBLEMES, *DOUBLES], 3)
        raise Erreur(f"Emblème inconnu : {o.type!r}. Proche : {near or [*EMBLEMES, *DOUBLES]}")
    o.verifie(ctx, "emblème")
    if dispo:
        # le même emblème répété ; rayon = demi-étendue, dans l'unité de « taille »
        if dispo not in DISPOSITIONS:
            raise Erreur(f"Disposition inconnue : {dispo!r}. Types : {', '.join(DISPOSITIONS)}")
        base = {q: v for q, v in o.d.items() if q not in ("disposition", "nombre", "rayon", "oriente", "dx", "dy")}
        s = ""
        for i in range(n):
            u = i / (n - 1) * 2 - 1 if n > 1 else 0
            ang = {"cercle": i * 360 / n, "arc": u * 60}.get(dispo, 0)
            x, y = {"ligne": (u * ray, 0), "colonne": (0, u * ray)}.get(dispo, (ray * math.sin(math.radians(ang)), -ray * math.cos(math.radians(ang))))
            s += emblem(ctx, {**base, "rotation": rot + (ang if oriente else 0)}, cx + r * x, cy + r * y, r, sw)
        return s
    a = f'fill="{col}" fill-rule="evenodd"' + (f' stroke="{NOIR}" stroke-width="{lw/k:.4f}" stroke-linejoin="round"' if lw else "")
    if o.type in DOUBLES:
        d = EMBLEMES[DOUBLES[o.type]]()
        s = "".join(f'<path d="{d}" transform="rotate({q})" {a}/>' for q in (-45, 45))
    else:
        d = chemin or EMBLEMES[o.type]()
        s = f'<path d="{d}" {a}/>'
        if champ:          # fond de drapeau découpé à la forme de l'emblème (armoiries)
            i, q = ctx.uid(), Opt(champ, "uni")
            ctx.defs.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
            s += f'<g clip-path="url(#{i})"><g transform="translate(-1 -1) scale(.01)">{_fond(ctx, q, 200, 200)}</g></g>'
            q.verifie(ctx, "champ")
            if lw:
                s += f'<path d="{d}" fill="none" stroke="{NOIR}" stroke-width="{lw/k:.4f}" stroke-linejoin="round"/>'
        if bord:
            s = f'<path d="{d}" fill="none" stroke="{ctx.c(bord)}" stroke-width=".2" stroke-linejoin="round"/>' + s
    if charge:
        s += emblem(ctx, charge, 0, -.06 if o.type == "ecu" else 0, .58)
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
    if t == "gironne":
        n, s = o("nombre", 8), R(0, 0, W, H, c(0))
        for i in range(n):
            a, b = i * math.tau / n - math.pi / 2, (i + 1) * math.tau / n - math.pi / 2
            s += f'<path d="M{W/2},{H/2}L{W/2+W*2*math.cos(a):.1f},{H/2+W*2*math.sin(a):.1f}L{W/2+W*2*math.cos(b):.1f},{H/2+W*2*math.sin(b):.1f}Z" fill="{c(i)}"/>'
        return s
    if t == "damier":
        n = o("nombre", 4)          # cases en hauteur
        m = max(1, round(n * W / H))
        return "".join(R(W * i / m, H * j / n, W / m + .5, H / n + .5, c(i + j)) for j in range(n) for i in range(m))
    raise Erreur(f"Fond de drapeau inconnu : {t!r}. Types : {', '.join(FONDS)}")


FONDS = ["uni", "bandes", "bandes_verticales", "croix", "croix_nordique", "sautoir", "ecartele", "diagonale", "rayons", "gironne", "damier"]
FORMES = ["rectangle", "queue", "pennon", "flamme", "dentele"]


def ratio(spec):
    """« 2:3 » (hauteur:longueur, usage vexillologique) -> longueur/hauteur, ou None."""
    v = spec.get("ratio") if isinstance(spec, dict) else None
    if v is None:
        return None
    try:
        a, b = (float(x) for x in str(v).split(":"))
        q = b / a
    except (ValueError, ZeroDivisionError):
        raise Erreur(f"Ratio invalide : {v!r}. Écrire « hauteur:longueur », par exemple « 2:3 ».") from None
    if not .4 <= q <= 6:
        raise Erreur(f"Ratio hors limites : {v!r} (la longueur doit valoir de 0,4 à 6 fois la hauteur).")
    return q


def dimensions(spec, W, H):
    """Taille du drapeau dans une boîte W x H. Sans ratio, il la remplit."""
    q = ratio(spec)
    return (W, H) if q is None else (min(W, H * q), min(H, W / q))


def _forme(ctx, o, W, H):
    t = o("forme", "rectangle")
    pts = {"queue": [(0, 0), (W, 0), (W - H * .38, H / 2), (W, H), (0, H)], "pennon": [(0, 0), (W, H / 2), (0, H)],
           "flamme": [(0, 0), (W, H * .3), (W - H * .3, H / 2), (W, H * .7), (0, H)]}
    if t == "dentele":
        n = 6
        pts[t] = [(0, 0), (W, 0)] + [p for i in range(n) for p in ((W - H * .1, H * (i + .5) / n), (W, H * (i + 1) / n))] + [(0, H)]
    if t in pts:
        return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts[t]) + "Z"
    if t != "rectangle":
        raise Erreur(f"Forme de drapeau inconnue : {t!r}. Types : {', '.join(FORMES)}")
    return None


def drapeau(ctx, spec, W, H):
    """Drapeau dessiné dans W x H (l'appelant fixe la taille : voir dimensions())."""
    o = Opt(spec, "bandes")
    i = ctx.uid()
    ratio(o.d), o("ratio")
    s = _fond(ctx, o, W, H)
    g = o("guindant")
    if g:            # bande verticale côté hampe
        q = Opt({"couleur": g} if isinstance(g, str) else g)
        s += f'<rect width="{W*q("largeur", .3):.2f}" height="{H}" fill="{ctx.c(q("couleur"))}"/>'
        q.verifie(ctx, "guindant")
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
    ep, d = o("contour", 3), _forme(ctx, o, W, H)
    o.verifie(ctx, "drapeau")
    zone = f'<path d="{d}"' if d else f'<rect width="{W}" height="{H}"'
    ctx.defs.append(f'<clipPath id="{i}">{zone}/></clipPath>')
    trait = f'{zone} fill="none" stroke="{NOIR}" stroke-width="{ep}" stroke-linejoin="miter"/>' if ep else ""
    return f'<g clip-path="url(#{i})">{s}</g>{trait}'


CLES_COULEUR = ("couleur", "couleurs", "triangle", "bordure", "guindant", "bord", "camo", "rayures", "tartan", "mailles")


def _resout(v, pal, coul=False):
    """Remplace les noms de la palette locale par leur valeur."""
    if isinstance(v, dict):
        return {k: _resout(x, pal, k in CLES_COULEUR) for k, x in v.items()}
    if isinstance(v, list):
        return [_resout(x, pal, coul) for x in v]
    n = 0
    while coul and isinstance(v, str) and v in pal and n < 5:
        v, n = pal[v], n + 1
    return v


def charger(src, dossier="."):
    """Drapeau d'une fiche : dictionnaire tel quel, ou « nation.json[#variante] » écrit pour le skill gm-drapeaux.
    Renvoie (drapeau aux couleurs résolues, palette du fichier)."""
    if not isinstance(src, str):
        return src, {}
    nom, _, var = src.partition("#")
    ch = next((p for p in (os.path.join(dossier, nom), nom) if os.path.isfile(p)), None)
    if not ch:
        raise Erreur(f"Fichier de drapeau introuvable : {nom!r} (cherché dans {os.path.abspath(dossier)}).")
    with open(ch, encoding="utf-8-sig") as fh:
        f = json.load(fh)
    pal = f.get("palette") or {}
    return _resout(variante(f, var or None), pal), pal


def variante(f, nom=None):
    """Drapeau principal d'une fiche, ou l'une de ses variantes (différences appliquées au principal)."""
    if not isinstance(f.get("drapeau"), dict):
        raise Erreur("La fiche n'a pas de clé « drapeau ».")
    if not nom:
        return f["drapeau"]
    vs = f.get("variantes") or {}
    if nom not in vs:
        raise Erreur(f"Variante inconnue : {nom!r}. Définies : {list(vs)}")
    v = {k: x for k, x in vs[nom].items() if k != "legende"}
    return {k: x for k, x in {**f["drapeau"], **v}.items() if x is not None}


def cocarde(ctx, cols, cx, cy, r):
    s = ""
    for i, c in enumerate(cols):
        s += O(cx, cy, r * (1 - i / len(cols)), ctx.c(c), D if i == 0 else 0)
    return s
