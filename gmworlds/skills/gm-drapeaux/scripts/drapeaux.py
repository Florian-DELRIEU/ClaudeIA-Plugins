#!/usr/bin/env python3
"""Drapeaux fictifs : fiche JSON -> SVG + PNG.
  drapeaux.py nation.json [-o "Nation.png"] [--largeur 1800]     le drapeau seul, sans cadre ni texte
  drapeaux.py nation.json --variante "Marine de guerre" [-o …]   une variante seule
  drapeaux.py nation.json --tous dossier/                        chaque drapeau dans son fichier
  drapeaux.py nation.json --planche "Planche.png"                tous les drapeaux légendés sur une page
  drapeaux.py --liste                                            fonds, formes, options, emblèmes, couleurs
  drapeaux.py --catalogue catalogue.png                          aperçu dessiné des fonds et des emblèmes"""
import argparse
import json
import os
import re
import sys

from dessin.base import *
from dessin.drapeau import (DISPOSITIONS, DOUBLES, EMBLEMES, FONDS, FORMES, _resout, dimensions, drapeau, emblem, ratio, variante)
from dessin.rendu import *

W = 2048
RATIO = "2:3"
CLES = "nom texte palette drapeau legende variantes drapeaux fond".split()


def entrees(f):
    """[(nom, drapeau aux couleurs résolues, légende)] : principal, variantes, puis collection."""
    pal, r = f.get("palette") or {}, []
    if f.get("drapeau"):
        r.append((f.get("nom", "Drapeau"), _resout(variante(f), pal), f.get("legende", "")))
        for n, v in (f.get("variantes") or {}).items():
            r.append((n, _resout(variante(f, n), pal), v.get("legende", "")))
    for e in f.get("drapeaux") or []:
        if not isinstance(e.get("drapeau"), dict):
            raise Erreur(f"Collection : l'entrée {e.get('nom')!r} n'a pas de « drapeau ».")
        r.append((e.get("nom", "Sans nom"), _resout(e["drapeau"], {**pal, **(e.get("palette") or {})}), e.get("legende", "")))
    if not r:
        raise Erreur("Fiche sans drapeau : il faut « drapeau » ou « drapeaux ».")
    return [(n, {"ratio": RATIO, **d}, l) for n, d, l in r]


def proches(ctx, nom, d):
    """Signale deux couleurs voisines trop semblables pour être lues de loin."""
    cs = d.get("couleurs") or []
    t = d.get("type", "bandes")
    paires = list(zip(cs, cs[1:])) if t.startswith("bandes") else [(a, b) for i, a in enumerate(cs[:3]) for b in cs[i + 1:3]]
    for a, b in paires:
        x, y = ([int(ctx.plat(c)[i:i + 2], 16) for i in (1, 3, 5)] if len(ctx.plat(c)) == 7 else None for c in (a, b))
        if x and y and a != b and sum((p - q) ** 2 for p, q in zip(x, y)) ** .5 < 70:
            ctx.warn.append(f"{nom} : {a} et {b} se touchent et se ressemblent, le motif sera peu lisible de loin.")


def alertes(ctx):
    for w in dict.fromkeys(ctx.warn):
        print("⚠", w, file=sys.stderr)


def seul(d, nom, dest, largeur):
    """Drapeau nu : l'image a exactement sa forme, fond transparent."""
    ctx = Ctx()
    w, h = largeur, round(largeur / ratio(d))
    proches(ctx, nom, d)
    s = drapeau(ctx, {"contour": 0, **d}, w, h)
    alertes(ctx)
    return png(svgdoc(ctx, s, w, h, "none"), dest)


def planche(f, dest):
    ctx, es, out, M = Ctx(f.get("palette")), entrees(f), [], 40
    y = 30
    if f.get("nom"):
        t, ls = ajuste(str(f["nom"]).upper(), W - 2 * M, 130, 104, 40, 1.05)
        for l in ls:
            out.append(texte(W / 2, y + t * .85, l, t))
            y += t * 1.05
        y += 14
        out.append(f'<path d="M{M},{y:.0f}H{W-M}" stroke="{NOIR}" stroke-width="12"/>')
        y += 34
    if f.get("drapeau") and (f.get("texte") or len(es) > 1):       # le principal en grand, son histoire à côté
        _, d, leg = es.pop(0)
        proches(ctx, f.get("nom", "Drapeau"), d)
        w, h = dimensions(d, 1080, 680)
        cote = bool(f.get("texte") or leg)
        x = M if cote else (W - w) / 2
        out.append(G(drapeau(ctx, d, w, h), f"translate({x:.1f} {y:.1f})"))
        if cote:
            xt = M + w + 50
            t, ls = ajuste("\n".join(q for q in (f.get("texte"), leg) if q), W - M - xt, h, 50, 24)
            yy = y + max(0, (h - len(ls) * t * 1.16) / 2) + t * .85
            for i, l in enumerate(ls):
                out.append(texte((xt + W - M) / 2, yy + i * t * 1.16, l, t))
            h = max(h, len(ls) * t * 1.16)
        y += h + 50
    elif f.get("texte"):
        t, ls = ajuste(f["texte"], W - 2 * M - 80, 170, 42, 24)
        for i, l in enumerate(ls):
            out.append(texte(W / 2, y + t * (.85 + i * 1.16), l, t))
        y += len(ls) * t * 1.16 + 34
    n = len(es)
    col = n if n <= 3 else 2 if n == 4 else 3 if n <= 9 else 4 if n <= 20 else 5
    cw = (W - 2 * M) / max(col, 1)
    bw, bh = min(cw * .88, 760), min(cw * .88, 760) * 2 / 3
    for r in range(0, n, max(col, 1)):
        rang, bas = es[r:r + col], 0
        x0 = M + (W - 2 * M - cw * len(rang)) / 2
        for i, (nom, d, leg) in enumerate(rang):
            proches(ctx, nom, d)
            w, h = dimensions(d, bw, bh)
            cx = x0 + cw * (i + .5)
            out.append(G(drapeau(ctx, d, w, h), f"translate({cx-w/2:.1f} {y+(bh-h)/2:.1f})"))
            tn, ln = ajuste(nom, bw, 90, 42, 22)
            yy = y + bh + 14 + tn * .85
            for l in ln:
                out.append(texte(cx, yy, l, tn))
                yy += tn * 1.1
            if leg:
                tl, ll = ajuste(leg, bw, 130, 28, 19)
                yy += 2
                for l in ll:
                    out.append(texte(cx, yy, l, tl, c="#555555"))
                    yy += tl * 1.16
            bas = max(bas, yy)
        y = bas + 24
    alertes(ctx)
    return png(svgdoc(ctx, "".join(out), W, round(y + 6), ctx.c(f.get("fond", "#ffffff"))), dest)


def liste():
    ctx, o, q = Ctx(), Opt({"type": "bandes"}), {}
    orig = Opt.verifie
    Opt.verifie = lambda self, c, ou: q.setdefault(ou, {}).update(self.vu)
    for t in FONDS:
        drapeau(ctx, {"type": t, "canton": {"emblemes": "etoile"}, "guindant": "or", "emblemes": [{"type": "ecu", "champ": "uni"}]}, 300, 200)
    Opt.verifie = orig
    print("[fonds] " + ", ".join(FONDS) + "\n[formes] " + ", ".join(FORMES) + "\n[dispositions d'emblème] " + ", ".join(DISPOSITIONS))
    for ou, vu in q.items():
        ex = {"x": .5, "y": .5} if ou == "emblème" else {}
        print(f"[options : {ou}] " + ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" if v is not None else k for k, v in {**vu, **ex}.items() if k != "type"))
    print("[emblèmes] " + ", ".join([*EMBLEMES, *DOUBLES]) + "\n[couleurs] " + ", ".join(NOMS))


def catalogue(dest):
    ctx, out, y = Ctx(), [], 0

    def grille(titre, items, col, ch, dessin):
        nonlocal y
        out.append(texte(30, y + 56, titre, 44, "start"))
        y += 84
        cw = (W - 40) / col
        for i, nm in enumerate(items):
            x, yy = 20 + cw * (i % col), y + ch * (i // col)
            out.append(dessin(nm, x + cw / 2, yy) + texte(x + cw / 2, yy + ch - 16, nm, 25))
        y += ch * -(-len(items) // col) + 10
    c3 = ["bleu", "creme", "bordeaux"]
    pose = lambda d, w=300, h=200: lambda nm, cx, yy: G(drapeau(ctx, d(nm), w, h), f"translate({cx-w/2:.1f} {yy})")
    grille("Fonds", FONDS, 6, 262, pose(lambda t: {"type": t, "couleurs": c3[:2] if t in ("ecartele", "damier", "gironne", "rayons", "uni") else c3}))
    grille("Formes", FORMES, 6, 262, pose(lambda t: {"type": "bandes", "couleurs": c3, "forme": t}))
    comp = {"triangle": {"triangle": "or"}, "guindant": {"guindant": "or"}, "bordure": {"bordure": "or"}, "canton": {"canton": {"couleurs": ["or"], "emblemes": {"type": "etoile", "couleur": "bleu"}}},
            "disposition cercle": {"emblemes": [{"type": "etoile", "disposition": "cercle", "nombre": 9, "taille": .08}]},
            "disposition arc": {"emblemes": [{"type": "etoile", "disposition": "arc", "nombre": 5, "taille": .08}]},
            "disposition ligne": {"emblemes": [{"type": "etoile", "disposition": "ligne", "nombre": 4, "taille": .1, "rayon": .45}]},
            "écu, champ, charge": {"emblemes": [{"type": "ecu", "bord": "or", "champ": {"type": "ecartele", "couleurs": ["rouge", "creme"]}, "charge": "tour"}]}}
    grille("Compléments", comp, 6, 262, pose(lambda t: {"type": "bandes", "couleurs": ["bleu", "bordeaux"], **comp[t]}))
    grille("Emblèmes", [*EMBLEMES, *DOUBLES], 10, 200, lambda nm, cx, yy: emblem(ctx, {"type": nm, "couleur": "bordeaux"}, cx, yy + 78, 66))
    return png(svgdoc(ctx, "".join(out), W, round(y + 10)), dest)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("fiche", nargs="?")
    a.add_argument("-o", dest="sortie")
    a.add_argument("--largeur", type=int, default=1800)
    a.add_argument("--variante")
    a.add_argument("--tous", metavar="DOSSIER")
    a.add_argument("--planche", metavar="PNG")
    a.add_argument("--liste", action="store_true")
    a.add_argument("--catalogue", metavar="PNG")
    p = a.parse_args()
    try:
        if p.liste:
            return liste()
        if p.catalogue:
            return print(catalogue(p.catalogue))
        if not p.fiche:
            return a.print_help()
        if not 100 <= p.largeur <= 8000:
            raise Erreur("--largeur : de 100 à 8000 pixels.")
        with open(p.fiche, encoding="utf-8-sig") as fh:
            f = json.load(fh)
        for k in f:
            if k not in CLES and not k.startswith("_"):
                print(f"⚠ clé de fiche ignorée : {k} (acceptées : {', '.join(CLES)})", file=sys.stderr)
        es = entrees(f)
        base = os.path.splitext(p.fiche)[0]
        if p.tous:
            os.makedirs(p.tous, exist_ok=True)
            pris = set()
            for nom, d, _ in es:
                n = n0 = re.sub(r"[^\w .-]+", "", nom.replace("'", " ").replace("’", " ")).strip() or "Drapeau"
                k = 2
                while n.lower() in pris:
                    n, k = f"{n0} {k}", k + 1
                pris.add(n.lower())
                print(seul(d, nom, os.path.join(p.tous, n + ".png"), p.largeur))
        if p.planche:
            print(planche(f, p.planche))
        if p.variante or not (p.tous or p.planche):
            ch = next((e for e in es if e[0] == p.variante), None) if p.variante else es[0]
            if not ch:
                raise Erreur(f"Variante inconnue : {p.variante!r}. Définies : {[e[0] for e in es[1:]]}")
            print(seul(ch[1], ch[0], p.sortie or base + (" " + p.variante if p.variante else "") + ".png", p.largeur))
    except Erreur as e:
        sys.exit(f"✗ {e}")
    except (json.JSONDecodeError, OSError) as e:
        sys.exit(f"✗ {p.fiche} : {e}")


if __name__ == "__main__":
    main()
