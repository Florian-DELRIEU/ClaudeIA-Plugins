#!/usr/bin/env python3
"""Fiche d'arme (JSON, cotes en millimètres) -> planche détaillée, silhouette, version simplifiée.
  armurerie.py arme.json -o planche.png [--habillage NOM]     planche complète
  armurerie.py arme.json --vue detail|simple|silhouette -o a.png   l'arme seule, fond transparent
  armurerie.py --comparer a.json b.json … -o silhouettes.png [--vue simple]   plusieurs armes à la même échelle
  armurerie.py --verifier arme.json …                          contrôle sans dessiner
  armurerie.py --concepts                                      armes conservées dans lore-perso"""
import argparse
import importlib
import json
import os
import sys

from dessin.base import *
from dessin.fiche_arme import MM, Dessin, bibliotheques, controle, etendue, lire, trouver
from dessin.rendu import *

W, PAPIER, GRIS = 2048, "#e9e6de", "#6a655c"
UNIFORMES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "gm-planche-uniformes")
MANNEQUIN = {"peau": "claire", "veste": {"type": "treillis", "couleur": "#a9adaf"}, "jambes": {"type": "treillis", "couleur": "#a9adaf", "chaussures": "rangers"}, "equipement": ["ceinturon"]}


def soldat(ctx, f, brut, dossier):
    """(svg, sommet, légende) du porteur, ou None si le skill gm-planche-uniformes n'est pas installé à côté."""
    scripts = os.path.join(UNIFORMES, "scripts")
    if not os.path.isfile(os.path.join(scripts, "corps.py")):
        return None
    if scripts not in sys.path:
        sys.path.append(scripts)
    corps, armes, pl = (importlib.import_module(m) for m in ("corps", "armes", "planche"))
    po = f.get("porteur") or {}
    sp, role = dict(MANNEQUIN), ""
    if po.get("uniforme"):
        ch = next((c for c in (os.path.join(dossier, po["uniforme"]), os.path.join(UNIFORMES, po["uniforme"])) if os.path.isfile(c)), None)
        if not ch:
            raise Erreur(f"porteur : planche d'uniformes introuvable : {po['uniforme']}")
        with open(ch, encoding="utf-8") as q:
            u = json.load(q)
        ctx.pal = {**ctx.pal, **(u.get("palette") or {}), "_drapeau": u.get("drapeau")}
        s = u["soldats"][po.get("soldat", 0)]
        sp = pl.fusionne(pl.fusionne(u.get("defauts") or {}, (u.get("modeles") or {}).get(s.get("modele"), {})), {k: v for k, v in s.items() if k != "modele"})
        role = s.get("role", "")
    a = {"fiche": f["_chemin"], **({"habillage": brut} if brut else {}), **{g: True for g in f.get("groupes") or []}}
    if po.get("porte"):
        a["porte"] = po["porte"]
    sp["arme"] = armes.depuis_fiche(a, dossier)
    svg, som = corps.soldat(ctx, sp)
    return svg, som, role


def etiquettes(ann, X, Y, yb, t=29):
    """Repères légendés, étalés sans chevauchement au-dessus et au-dessous de l'arme."""
    out = ""
    for cote in ("haut", "bas"):
        l = sorted((a for a in ann if a[3] == cote), key=lambda a: a[0])
        lg, xs = [larg(a[2], t) + 34 for a in l], [X(a[0]) for a in l]
        for _ in range(400):
            for i in range(len(l) - 1):
                m = (lg[i] + lg[i + 1]) / 2 - (xs[i + 1] - xs[i])
                if m > 0:
                    xs[i] -= m / 2
                    xs[i + 1] += m / 2
            xs = [min(max(x, 50 + g / 2), W - 50 - g / 2) for x, g in zip(xs, lg)]
        if sum(lg) > W - 100:
            print(f"⚠ trop de repères « {cote} » : ils se chevauchent, en passer de l'autre côté ou les raccourcir", file=sys.stderr)
        for a, x in zip(l, xs):
            x0, y0, y = X(a[0]), Y(a[1]), yb[cote == "bas"]
            d = f"M{x0:.0f},{y0:.0f}L{x:.0f},{y + (12 if cote == 'haut' else -32):.0f}"
            out += L(d, 4.6, PAPIER) + L(d, 1.8, "#3a3a3a") + O(x0, y0, 5, "#d9822b", 1.6) + texte(x, y, a[2], t)
    return out


def planche(f, brut=None, dossier="."):
    ctx, gr = Ctx(), f.get("groupes") or []
    lg = f["longueur"] + (f.get("baionnette", 0) if "baionnette" in gr else 0)
    e = etendue(f, gr)
    y0, y1 = f.get("hauteur") or (e[2] - 6, e[3] + 6)
    k = min(1880 / lg, 470 / (y1 - y0))
    vue = lambda det, px, noir=False: Dessin(ctx, f, det, px, noir).joue(gr).svg()
    tt, tl = ajuste(f["nom"], W - 120, 100, 92, 40)
    s = texte(W / 2, 112, tl[0], tt)
    sous = "  ·  ".join(str(f[c]) for c in ("nation", "epoque") if f.get(c)) or f.get("type", "")
    s += texte(W / 2, 168, sous, 38, c="#4b4b4b")
    # --- grande vue
    top, h = 204, (y1 - y0) * k + 270
    s += f'<rect x="28" y="{top}" width="{W-56}" height="{h:.0f}" rx="10" fill="{PAPIER}" stroke="{NOIR}" stroke-width="3"/>'
    ox, oy = (W - lg * k) / 2, top + 125 - y0 * k
    s += G(vue(True, k), f"translate({ox:.1f} {oy:.1f}) scale({k:.4f})")
    s += etiquettes(f.get("annotations") or [], lambda x: ox + x * k, lambda y: oy + y * k, (top + 48, top + h - 62))
    regle = 100 if k * 100 < 420 else 50
    s += L(f"M60,{top+h-28:.0f}h{regle*k:.1f}m0,-8v16M60,{top+h-36:.0f}v16", 3) + texte(60 + regle * k + 14, top + h - 19, f"{regle // 10} cm", 26, "start")
    s += texte(W - 60, top + h - 19, f"Longueur : {f['longueur']/1000:.2f} m".replace(".", ","), 26, "end")
    b, bas = top + h + 28, 0
    # --- détail agrandi
    if f.get("loupe"):
        lx, ly, lr = f["loupe"]
        R, cx, cy, i = 292, 340, b + 356, ctx.uid()
        z = R / lr
        ctx.defs.append(f'<clipPath id="{i}"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>')
        tt, tl = ajuste(f.get("loupe_titre", "Détail"), 620, 44, 34, 18)
        s += texte(cx, b + 40, tl[0], tt) + O(cx, cy, R, PAPIER, 0) + G(G(vue(True, z), f"translate({cx-lx*z:.1f} {cy-ly*z:.1f}) scale({z:.3f})"), "", f'clip-path="url(#{i})"') + O(cx, cy, R, "none", 5)
        bas = cy + R + 20
    # --- caractéristiques et texte
    x, y = 690 if f.get("loupe") else 60, b + 40
    if f.get("specs"):
        s += texte(x, y, "Caractéristiques", 34, "start")
        for a, v in f["specs"]:
            for j, l in enumerate(coupe(v, 28, 470)):
                y += 46 if not j else 34
                s += (texte(x, y, a, 28, "start", GRIS) if not j else "") + texte(x + 236, y, l, 28, "start")
        y += 36
    for l in coupe(f["texte"], 27, 700) if f.get("texte") else []:
        y += 34
        s += texte(x, y, l, 27, "start", "#2f2f2f")
    # --- silhouette et version simplifiée
    y = max(y + 80, b + 560)
    ks = min(700 / (lg * MM), 1.5, 300 / ((y1 - y0) * MM))
    s += texte(x, y, "Silhouette et version simplifiée", 30, "start")
    s += G(vue(False, MM, True), f"translate({x} {y+48-y0*MM*ks*.62:.0f}) scale({MM*ks*.62:.4f})")
    y += 48 + (y1 - y0) * MM * ks * .62 + 26
    s += G(vue(False, MM), f"translate({x} {y-y0*MM*ks:.0f}) scale({MM*ks:.4f})")
    H = max(b + 860, bas, y + (y1 - y0) * MM * ks + 40)
    # --- porteur
    q = soldat(ctx, f, brut, dossier)
    if q:
        svg, som, role = q
        ech = (H - b - 80) / (980 - min(som, 0))
        s += G(svg, f"translate(1735 {b+30-min(som,0)*ech:.0f}) scale({ech:.3f})") + texte(1735, H - 14, role, 32)
    else:
        print("⚠ skill gm-planche-uniformes absent : planche sans soldat", file=sys.stderr)
    for w in dict.fromkeys(ctx.warn):
        print("⚠", w, file=sys.stderr)
    return svgdoc(ctx, s, W, int(H + 24))


def seule(f, mode, largeur=1800):
    """L'arme seule sur fond transparent."""
    ctx, gr = Ctx(), f.get("groupes") or []
    x0, x1, y0, y1 = etendue(f, gr)
    k = (largeur - 40) / (x1 - x0)
    px = k if mode == "detail" else MM
    s = Dessin(ctx, f, mode == "detail", px, mode == "silhouette").joue(gr).svg()
    return svgdoc(ctx, G(s, f"translate({20-x0*k:.1f} {20-y0*k:.1f}) scale({k:.4f})"), largeur, round((y1 - y0) * k + 40), "none")


def comparer(fiches, mode):
    """Armes à la même échelle, une par ligne : juger les silhouettes et les tailles."""
    ctx, s, y = Ctx(), "", 40
    e = [etendue(f, f.get("groupes") or []) for f in fiches]
    k = 1500 / max(v[1] - v[0] for v in e)
    for f, (x0, x1, y0, y1) in zip(fiches, e):
        h = (y1 - y0) * k
        d = Dessin(ctx, f, mode == "detail", k if mode == "detail" else MM, mode == "silhouette").joue(f.get("groupes") or []).svg()
        s += G(d, f"translate({500-x0*k:.1f} {y-y0*k:.1f}) scale({k:.4f})")
        t, l = ajuste(f["nom"], 430, 150, 36, 20)
        for j, m in enumerate(l):
            s += texte(30, y + h / 2 + (j - len(l) / 2 + .8) * t * 1.16, m, t, "start")
        y += max(h, len(l) * t * 1.16) + 60
    return svgdoc(ctx, s, W, round(y))


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("fiches", nargs="*")
    p.add_argument("-o", "--sortie")
    p.add_argument("--habillage")
    p.add_argument("--vue", choices=("detail", "simple", "silhouette"))
    for q in ("--comparer", "--verifier", "--concepts"):
        p.add_argument(q, action="store_true")
    a = p.parse_args(argv)
    if a.concepts:
        for lib in bibliotheques()[:1]:
            print(lib)
            for n in sorted(os.listdir(lib)):
                if os.path.isfile(os.path.join(lib, n, "arme.json")):
                    f = lire(os.path.join(lib, n, "arme.json"))
                    print(f"  {n} : {f['nom']} ({f.get('type', '?')}, {f.get('epoque', '?')}) habillages : {', '.join(f.get('habillages') or {}) or '—'}")
            return 0
        print("Aucune bibliothèque lore-perso/concepts/armes trouvée.")
        return 1
    if not a.fiches:
        p.error("donner au moins une fiche")
    if a.verifier:
        code = 0
        for r in a.fiches:
            with open(trouver(r), encoding="utf-8") as q:
                m = controle(json.load(q))
            print(f"{r} : " + ("OK" if not m else "\n  " + "\n  ".join(m)))
            code |= bool(m)
        return code
    f = [lire(r, habillage=a.habillage) for r in a.fiches]
    for q in f:
        for m in controle(q):
            print(f"⚠ {q['id']} : {m}", file=sys.stderr)
    dest = a.sortie or f"{f[0]['id']}.png"
    if a.comparer:
        svg = comparer(f, a.vue or "silhouette")
    elif a.vue:
        svg = seule(f[0], a.vue)
    else:
        svg = planche(f[0], a.habillage, os.path.dirname(f[0]["_chemin"]) or ".")
    print(png(svg, dest))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Erreur as e:
        sys.exit(f"Erreur : {e}")
