#!/usr/bin/env python3
"""Schémas de véhicules militaires : fiche JSON (millimètres réels) -> planche de profil, à l'échelle.
  vehicules.py fiche.json -o planche.png [--variante NOM] [--habillage NOM]   présentation (par défaut) : profil et détails
  vehicules.py fiche.json --vue detail|simple|silhouette -o a.png             le véhicule seul, fond transparent
  vehicules.py fiche.json --schema technique -o t.png                         vue technique : coupe légendée (ou --coupe)
  vehicules.py fiche.json --schema generale -o g.png                          vue générale : profil, face et dessus (ou --vues)
  vehicules.py --comparer a.json b.json … -o c.png [--vue silhouette]         tous à la même échelle, avec un soldat
  vehicules.py --chercher "roue de camion"                                    pièces, camouflages et véhicules de départ
  vehicules.py --index [roue|train|canon|equipement|camo|vehicule]            liste courte des ID
  vehicules.py --fiche equipement.phare                                       identité et réglages d'une pièce
  vehicules.py --apercu [filtre] -o a.png                                     images des pièces avec leur ID
  vehicules.py --verifier fiche.json …                                        contrôle sans dessiner"""
import argparse
import glob
import importlib
import json
import os
import re
import sys
import unicodedata

from camouflage import CAMOS
from dessin.base import NOIR, Ctx, Erreur, G, L, O
from dessin.rendu import ajuste, coupe, larg, png, svgdoc, texte
from fiche import ICI, SYSTEMES, Dessin, armes, controle, etendue, lire, superpose, trouver
from pieces import PIECES

W, PAPIER, GRIS, SOL = 2048, "#e9e6de", "#6a655c", "#8d8778"
UNIFORMES = os.path.join(ICI, "..", "..", "gm-planche-uniformes", "scripts")
MANNEQUIN = {"peau": "claire", "veste": {"type": "treillis", "couleur": "#a9adaf"}, "jambes": {"type": "treillis", "couleur": "#a9adaf", "chaussures": "rangers"}, "coiffe": {"type": "casque_rond", "couleur": "#8c9193"}, "equipement": ["ceinturon"]}


# ---------------------------------------------------------------- éléments de planche
def soldat(ctx, x, y, k):
    """Homme de 1,78 m, pieds en x, y, à k pixels par millimètre ; silhouette simple si le skill des uniformes manque."""
    if os.path.isfile(os.path.join(UNIFORMES, "corps.py")):
        if UNIFORMES not in sys.path:
            sys.path.append(UNIFORMES)
        svg, _ = importlib.import_module("corps").soldat(ctx, dict(MANNEQUIN))
        e = k / .545
        return G(svg, f"translate({x:.1f} {y - 976 * e:.1f}) scale({e:.4f})")
    return G(f'<circle cx="0" cy="-1650" r="125" fill="{GRIS}"/><path d="M-230,-1480H230V-800H150V0H20V-780H-20V0H-150V-800H-230Z" fill="{GRIS}"/>', f"translate({x:.1f} {y:.1f}) scale({k:.4f})")


def couper(t, taille, w):
    """Coupe un texte en gardant ensemble un nombre et son unité."""
    return coupe(re.sub(r"(\d) (?=(?:mm|cm|m|km|km/h|t|kg|ch|coups|missiles?|mitrailleuses?|canons?|hommes?)\b)", "\\1\u00a0", str(t)), taille, w)


def etiquettes(ann, X, Y, yb, t=27):
    """Repères légendés, sur deux lignes au besoin, étalés sans chevauchement."""
    out = ""
    for cote in ("haut", "bas"):
        l = sorted((a for a in ann if a[3] == cote), key=lambda a: a[0])
        if not l:
            continue
        libre = sum(larg(a[2], t) + 34 for a in l) < W - 300        # tout tient sur une ligne
        lignes = [couper(a[2], t, W if libre else max(230, (W - 120) / len(l) - 34)) for a in l]
        lg, xs = [max(larg(q, t) for q in m) + 34 for m in lignes], [X(a[0]) for a in l]
        for _ in range(600):
            for i in range(len(l) - 1):
                m = (lg[i] + lg[i + 1]) / 2 - (xs[i + 1] - xs[i])
                if m > 0:
                    xs[i] -= m / 2
                    xs[i + 1] += m / 2
            xs = [min(max(x, 46 + g / 2), W - 46 - g / 2) for x, g in zip(xs, lg)]
        if sum(lg) > W - 92:
            print(f"⚠ trop de repères « {cote} » : en passer de l'autre côté ou les raccourcir", file=sys.stderr)
        n = max(map(len, lignes))
        for a, x, m in zip(l, xs, lignes):
            x0, y0 = X(a[0]), Y(a[1])
            base = yb[0] + (n - len(m)) * t * 1.15 if cote == "haut" else yb[1]
            y1 = yb[0] + (n - 1) * t * 1.15 + 11 if cote == "haut" else yb[1] - t - 2
            d = f"M{x0:.0f},{y0:.0f}L{x:.0f},{y1:.0f}"
            out += L(d, 5, PAPIER) + L(d, 1.7, "#3a3a3a") + O(round(x0), round(y0), 5, "#d9822b", 1.6)
            out += "".join(texte(x, base + j * t * 1.15, q, t) for j, q in enumerate(m))
    return out


def sol(x0, x1, y):
    hach = "".join(f"M{x:.0f},{y + 1:.0f}l-9,10" for x in range(int(x0) + 14, int(x1), 26))
    return L(f"M{x0:.0f},{y:.1f}H{x1:.0f}", 3, SOL) + L(hach, 1.6, SOL)


def metres(v):
    return f"{v / 1000:.2f} m".replace(".", ",")


def mm(v):
    return f"{v:g} mm".replace(".", ",")


def pastille(x, y, n, r=17):
    return O(round(x), round(y), r, "#d9822b", 2.6) + texte(x, y + r * .5, str(n), round(r * 1.4), c="#fff")


def approx(f):
    """« ≈ » devant les mesures d'un véhicule relevé sur une image (clé « estime »)."""
    return "≈ " if f.get("estime") else ""


def bande_armes(l, y, pre=""):
    """Une carte par arme : cercle au diamètre du calibre, même échelle sur toutes les planches."""
    n, par = len(l), min(len(l), 3)
    s, lc, h = texte(60, y, "Armement", 32, "start"), (W - 120 - 24 * (max(par, 2) - 1)) / max(par, 2), 158
    s += texte(W - 60, y, "Cercles : calibres à la même échelle", 22, "end", GRIS)
    for i, a in enumerate(l):
        x, yc, R = 60 + (i % 3) * (lc + 24), y + 24 + (i // 3) * (h + 20), a["calibre"] * .45
        s += f'<rect x="{x:.0f}" y="{yc}" width="{lc:.0f}" height="{h}" rx="10" fill="{PAPIER}" stroke="{NOIR}" stroke-width="2.4"/>'
        s += pastille(x + 32, yc + 32, i + 1) + O(round(x + 118), yc + h // 2, R, "#3b3f43", 2) + (O(round(x + 118), yc + h // 2, R * .72, "none", 1.4, st="#8b9095") if R > 12 else "")
        tx, w = x + 208, lc - 224
        s += texte(tx, yc + 46, (f"{a['nombre']} × " if a.get("nombre", 1) > 1 else "") + pre + mm(a["calibre"]), 36, "start")
        for j, (c, coul) in enumerate(((a["nom"], NOIR), (a.get("place"), GRIS), (a.get("munition"), GRIS))):
            if c:
                t, q = ajuste(c, w, 30, 25 if not j else 21, 13)
                s += texte(tx, yc + 80 + j * 30, q[0], t, "start", coul)
    return s, y + 24 + ((n - 1) // 3 + 1) * (h + 20) + 36


def cotes(x0, x1, y0, y1, long, haut, pre=""):
    """Lignes de cote : longueur sous le sol, hauteur à droite."""
    y, x = y1 + 42, x1 + 40
    s = L(f"M{x0:.0f},{y1 + 14:.0f}V{y + 10:.0f}M{x1:.0f},{y1 + 14:.0f}V{y + 10:.0f}M{x0:.0f},{y:.0f}H{x1:.0f}M{x0 + 12:.0f},{y - 6:.0f}L{x0:.0f},{y:.0f}L{x0 + 12:.0f},{y + 6:.0f}M{x1 - 12:.0f},{y - 6:.0f}L{x1:.0f},{y:.0f}L{x1 - 12:.0f},{y + 6:.0f}", 1.8, GRIS)
    m, g = (x0 + x1) / 2, larg(pre + metres(long), 26) / 2 + 12
    s += f'<rect x="{m - g:.0f}" y="{y - 16:.0f}" width="{2 * g:.0f}" height="32" fill="{PAPIER}"/>' + texte(m, y + 9, pre + metres(long), 26, c=GRIS)
    s += L(f"M{x - 10:.0f},{y0:.0f}H{x + 10:.0f}M{x:.0f},{y0:.0f}V{y1:.0f}M{x - 6:.0f},{y0 + 12:.0f}L{x:.0f},{y0:.0f}L{x + 6:.0f},{y0 + 12:.0f}M{x - 6:.0f},{y1 - 12:.0f}L{x:.0f},{y1:.0f}L{x + 6:.0f},{y1 - 12:.0f}", 1.8, GRIS)
    m = (y0 + y1) / 2
    return s + G(f'<rect x="{-g:.0f}" y="-16" width="{2 * g:.0f}" height="32" fill="{PAPIER}"/>' + texte(0, 9, pre + metres(haut), 26, c=GRIS), f"translate({x:.0f} {m:.0f}) rotate(-90)")


# ---------------------------------------------------------------- planche
def planche(f, origine=None):
    ctx, prof = Ctx(), f["profil"]
    e = etendue(Dessin(ctx, f, True, 1).ops)
    lg, ht = e[1] - e[0], -e[2]
    k = min(1720 / lg, 640 / ht)
    actifs = f.get("groupes") or []
    ann = [a for a in prof.get("annotations") or [] if len(a) < 5 or a[4] in actifs]
    tt, tl = ajuste(f["nom"], W - 120, 100, 88, 40)
    s = texte(W / 2, 108, tl[0], tt)
    s += texte(W / 2, 164, "  ·  ".join(str(f[c]) for c in ("type", "nation", "epoque") if f.get(c)), 36, c="#4b4b4b")
    # --- grande vue
    top = 200
    ys = top + 165 + ht * k
    h = ys - top + 175
    s += f'<rect x="28" y="{top}" width="{W - 56}" height="{h:.0f}" rx="10" fill="{PAPIER}" stroke="{NOIR}" stroke-width="3"/>'
    ox = W / 2 - 22 - (e[0] + e[1]) / 2 * k
    s += sol(70, W - 70, ys) + G(Dessin(ctx, f, True, k).joue().svg(), f"translate({ox:.1f} {ys:.1f}) scale({k:.5f})")
    s += etiquettes(ann, lambda x: ox + x * k, lambda y: ys + y * k, (top + 46, top + h - 52))
    s += cotes(ox + e[0] * k, ox + e[1] * k, ys + e[2] * k, ys, f["longueur"], f["hauteur"], approx(f))
    tir = armes(f)
    s += "".join(pastille(ox + x * k, ys + y * k, i + 1) for i, a in enumerate(tir) for x, y in a.get("reperes") or [])
    b = top + h + 50
    if tir:
        t, b = bande_armes(tir, b, approx(f))
        s += t
    # --- détail agrandi
    bas = b
    if prof.get("loupe"):
        lx, ly, lr = prof["loupe"]
        R, cx, cy, i = 262, 316, b + 318, ctx.uid()
        z = R / lr
        ctx.defs.append(f'<clipPath id="{i}"><circle cx="{cx}" cy="{cy:.0f}" r="{R}"/></clipPath>')
        tt, tl = ajuste(prof.get("loupe_titre", "Détail"), 580, 44, 32, 18)
        s += texte(cx, b + 30, tl[0], tt) + O(cx, round(cy), R, PAPIER, 0) + G(G(Dessin(ctx, f, True, z).joue().svg(), f"translate({cx - lx * z:.1f} {cy - ly * z:.1f}) scale({z:.4f})"), "", f'clip-path="url(#{i})"') + O(cx, round(cy), R, "none", 5)
        bas = cy + R + 10
    # --- caractéristiques et texte
    x, y = (650 if prof.get("loupe") else 60), b + 30
    if f.get("specs"):
        s += texte(x, y, "Caractéristiques", 32, "start")
        for a, v in f["specs"]:
            for j, l in enumerate(couper(v, 26, 460)):
                y += 43 if not j else 32
                s += (texte(x, y, a, 26, "start", GRIS) if not j else "") + texte(x + 215, y, l, 26, "start")
        y += 26
    for l in couper(f["texte"], 25, 680) if f.get("texte") else []:
        y += 33
        s += texte(x, y, l, 25, "start", "#2f2f2f")
    bas = max(bas, y)
    # --- à l'échelle d'un homme
    x0, x1 = 1400, W - 40
    ke = min((x1 - x0 - 130) / lg, 300 / max(ht, 1800), .16)
    yb = b + 70 + max(ht, 1800) * ke
    s += texte(x0, b + 30, "À l'échelle d'un homme", 32, "start") + sol(x0, x1, yb)
    s += soldat(ctx, x0 + 45, yb, ke) + G(Dessin(ctx, f, False, ke).joue().svg(), f"translate({x0 + 105 - e[0] * ke:.1f} {yb:.1f}) scale({ke:.5f})")
    yb += 60 + ht * ke
    s += G(Dessin(ctx, f, False, ke, True).joue().svg(), f"translate({x0 + 105 - e[0] * ke:.1f} {yb:.1f}) scale({ke:.5f})") + texte(x0, yb + 40, "Silhouette", 24, "start", GRIS)
    y = max(bas, yb + 40) + 40
    # --- variantes et camouflages
    src = origine or f
    vign = [(n, v.get("nom", n), superpose(src, "variantes", n)) for n, v in (src.get("variantes") or {}).items()]
    vign += [(n, ", ".join(q for q in (n, v.get("nation")) if q), superpose(src, "habillages", n)) for n, v in (src.get("habillages") or {}).items()]
    if vign:
        cols = min(4, len(vign)) if len(vign) != 5 else 3
        cw = (W - 80) / max(cols, 3)
        s += texte(60, y + 26, "Variantes et camouflages", 32, "start")
        y += 85
        boites = [etendue(Dessin(ctx, q, False, 1).ops) for *_, q in vign]
        kv = min(min((cw - 50) / (q[1] - q[0]) for q in boites), 260 / max(-q[2] for q in boites))
        for i in range(0, len(vign), cols):
            hr = max(-q[2] for q in boites[i:i + cols]) * kv
            dec = (W - cw * len(vign[i:i + cols])) / 2
            for j, ((_, nom, q), bo) in enumerate(zip(vign[i:i + cols], boites[i:i + cols])):
                cx = dec + cw * (j + .5)
                s += G(Dessin(ctx, q, True, kv * 1.7).joue().svg(), f"translate({cx - (bo[0] + bo[1]) / 2 * kv:.1f} {y + hr:.1f}) scale({kv:.5f})")
                t, l = ajuste(nom, cw - 30, 66, 25, 17)
                s += "".join(texte(cx, y + hr + 40 + m * t * 1.16, r, t) for m, r in enumerate(l))
            y += hr + 100
    return svgdoc(ctx, s, W, round(y + 20))


def planche_coupe(f):
    """Vue en coupe : intérieur simplifié, pastilles numérotées, légende rangée par système."""
    if not f.get("coupe"):
        raise Erreur(f"{f['id']} : pas de vue en coupe dans la fiche (clé « coupe », voir references/coupe.md)")
    ctx, c = Ctx(), f["coupe"]
    e = etendue(Dessin(ctx, f, True, 1, vue="coupe").ops)
    k = min(1800 / (e[1] - e[0]), 720 / -e[2])
    s = texte(W / 2, 108, ajuste(f["nom"], W - 120, 100, 88, 40)[1][0], ajuste(f["nom"], W - 120, 100, 88, 40)[0])
    s += texte(W / 2, 164, "  ·  ".join(["vue technique"] + [str(f[q]) for q in ("nation", "epoque") if f.get(q)]), 36, c="#4b4b4b")
    top, R = 200, 25
    ys = top + 150 + -e[2] * k
    h, ox = ys - top + 130, W / 2 - (e[0] + e[1]) / 2 * k
    s += f'<rect x="28" y="{top}" width="{W - 56}" height="{h:.0f}" rx="10" fill="{PAPIER}" stroke="{NOIR}" stroke-width="3"/>' + sol(70, W - 70, ys)
    s += G(Dessin(ctx, f, True, k, vue="coupe").joue().svg(), f"translate({ox:.1f} {ys:.1f}) scale({k:.5f})")
    # pastilles : en haut de gauche à droite, puis en bas de droite à gauche
    rep = c.get("reperes") or []
    haut, bas = (sorted((r for r in rep if r[4] == q), key=lambda r: r[0]) for q in ("haut", "bas"))
    ordre, pos = haut + bas[::-1], {}
    for l, y in ((haut, top + 48), (bas, top + h - 48)):
        xs, m = [ox + r[0] * k for r in l], 2 * R + 26
        for _ in range(500):
            for i in range(len(l) - 1):
                d = m - (xs[i + 1] - xs[i])
                if d > 0:
                    xs[i] -= d / 2
                    xs[i + 1] += d / 2
            xs = [min(max(x, 80), W - 80) for x in xs]
        pos.update({id(r): (x, y) for r, x in zip(l, xs)})
    traits = ronds = ""
    for n, r in enumerate(ordre, 1):
        x, y = pos[id(r)]
        d = f"M{x:.0f},{y:.0f}L{ox + r[0] * k:.0f},{ys + r[1] * k:.0f}"
        traits += L(d, 5.4, PAPIER) + L(d, 2.2, "#1c1c1c") + O(round(ox + r[0] * k), round(ys + r[1] * k), 5, "#1c1c1c", 1.6, st=PAPIER)
        ronds += O(round(x), y, R, SYSTEMES[r[3]][1], 3) + texte(x, y + 10, str(n), 28, c="#fff")
    s += traits + ronds
    # légende en trois colonnes équilibrées, un bloc par système
    blocs = [(SYSTEMES[q][0], SYSTEMES[q][1], [(n, r[2]) for n, r in enumerate(ordre, 1) if r[3] == q]) for q in SYSTEMES if any(r[3] == q for r in ordre)]
    y0, lc, cols = top + h + 52, (W - 120) / 3, [0, 0, 0]
    for nom, col, l in sorted(blocs, key=lambda b: -len(b[2])):
        lignes = [couper(t, 24, lc - 90) for _, t in l]
        i = cols.index(min(cols))
        x, y = 60 + i * lc, y0 + cols[i]
        s += texte(x, y, nom, 28, "start", col)
        for (n, _), li in zip(l, lignes):
            y += 42
            s += O(round(x + 17), round(y - 9), 16, col, 2) + texte(x + 17, y - 2, str(n), 19, c="#fff")
            for j, t in enumerate(li):
                y += 30 if j else 0
                s += texte(x + 46, y, t, 24, "start")
        cols[i] = y - y0 + 66
    y = y0 + max(cols)
    if c.get("texte"):
        for t in couper(c["texte"], 24, W - 120):
            s += texte(60, y, t, 24, "start", GRIS)
            y += 32
    return svgdoc(ctx, s, W, round(y + 6))


def cote_verticale(x, y0, y1, t):
    """Cote verticale isolée."""
    g, m = larg(t, 26) / 2 + 12, (y0 + y1) / 2
    s = L(f"M{x - 10:.0f},{y0:.0f}h20M{x - 10:.0f},{y1:.0f}h20M{x:.0f},{y0:.0f}V{y1:.0f}M{x - 6:.0f},{y0 + 12:.0f}L{x:.0f},{y0:.0f}l6,12M{x - 6:.0f},{y1 - 12:.0f}L{x:.0f},{y1:.0f}l6,-12", 1.8, GRIS)
    return s + G(f'<rect x="{-g:.0f}" y="-16" width="{2 * g:.0f}" height="32" fill="{PAPIER}"/>' + texte(0, 9, t, 26, c=GRIS), f"translate({x:.0f} {m:.0f}) rotate(-90)")


def trois_vues(f):
    """Profil, face et dessus alignés, à la même échelle : les traits de rappel relient les mêmes points."""
    manque = [v for v in ("face", "dessus") if not f.get(v)]
    if manque:
        raise Erreur(f"{f['id']} : vue(s) absente(s) de la fiche : {', '.join(manque)} (voir references/vues.md)")
    ctx, pre = Ctx(), approx(f)
    b = {v: etendue(Dessin(ctx, f, True, 1, vue=v).ops) for v in ("profil", "face", "dessus")}
    lg, lf, ht, ld = b["profil"][1] - b["profil"][0], b["face"][1] - b["face"][0], max(-b["profil"][2], -b["face"][2]), b["dessus"][3] - b["dessus"][2]
    k = min((W - 440) / (lg + lf), 1150 / (ht + ld))
    tt, tl = ajuste(f["nom"], W - 120, 100, 88, 40)
    s = texte(W / 2, 108, tl[0], tt) + texte(W / 2, 164, "  ·  ".join(["vue générale"] + [str(f[q]) for q in ("nation", "epoque") if f.get(q)]), 36, c="#4b4b4b")
    top, libre = 200, W - 56 - (lg + lf) * k
    xp, xf = 28 + libre * .3, W - 28 - libre * .3 - lf * k            # bords gauches du profil et de la face
    ys = top + 115 + ht * k
    yd = ys + 170 + ld * k / 2
    h = yd + ld * k / 2 + 70 - top
    s += f'<rect x="28" y="{top}" width="{W - 56}" height="{h:.0f}" rx="10" fill="{PAPIER}" stroke="{NOIR}" stroke-width="3"/>'
    pose = {"profil": (xp - b["profil"][0] * k, ys), "face": (xf - b["face"][0] * k, ys), "dessus": (xp - b["profil"][0] * k, yd)}
    for v, nom, x in (("profil", "Profil", xp), ("face", "Face", xf), ("dessus", "Dessus", xp)):
        s += texte(x + (12 if v == "dessus" else 0), top + 48 if v != "dessus" else yd - ld * k / 2 - 26, nom, 30, "start", GRIS)
    # traits de rappel entre le profil et le dessus
    s += "".join(L(f"M{x:.0f},{ys + 60:.0f}V{yd:.0f}", 1.4, "#b9b3a5", 'stroke-dasharray="7 7"') for x in (xp, xp + lg * k))
    s += sol(xp - 40, xp + lg * k + 40, ys) + sol(xf - 40, xf + lf * k + 40, ys)
    for v, (x, y) in pose.items():
        s += G(Dessin(ctx, f, True, k, vue=v).joue().svg(), f"translate({x:.1f} {y:.1f}) scale({k:.5f})")

    def horizontale(x0, x1, y, t):
        m, g = (x0 + x1) / 2, larg(t, 26) / 2 + 12
        d = L(f"M{x0:.0f},{y - 10:.0f}v20M{x1:.0f},{y - 10:.0f}v20M{x0:.0f},{y:.0f}H{x1:.0f}M{x0 + 12:.0f},{y - 6:.0f}L{x0:.0f},{y:.0f}l12,6M{x1 - 12:.0f},{y - 6:.0f}L{x1:.0f},{y:.0f}l-12,6", 1.8, GRIS)
        return d + f'<rect x="{m - g:.0f}" y="{y - 16:.0f}" width="{2 * g:.0f}" height="32" fill="{PAPIER}"/>' + texte(m, y + 9, t, 26, c=GRIS)
    s += horizontale(xp, xp + lg * k, ys + 42, pre + metres(f["longueur"])) + horizontale(xf, xf + lf * k, ys + 42, pre + metres(f["largeur"]))
    s += cote_verticale((xp + lg * k + xf) / 2, ys - f["hauteur"] * k, ys, pre + metres(f["hauteur"]))
    s += cote_verticale(xp + lg * k + 44, yd - ld * k / 2, yd + ld * k / 2, pre + metres(f["largeur"]))
    # un homme à la même échelle, sous la vue de face
    yh = min(yd + ld * k / 2, ys + 150 + 1800 * k)
    s += sol(xf - 40, xf + lf * k + 40, yh) + soldat(ctx, xf + lf * k / 2, yh, k) + texte(xf + lf * k / 2 + 330 * k + 16, yh - 850 * k, "1,78 m", 24, "start", GRIS)
    return svgdoc(ctx, s, W, round(top + h + 30))


def seul(f, mode, largeur=1900):
    ctx = Ctx()
    x0, x1, y0, y1 = etendue(Dessin(ctx, f, False, 1).ops)
    k = (largeur - 60) / (x1 - x0)
    d = Dessin(ctx, f, mode == "detail", k if mode == "detail" else .3, mode == "silhouette").joue().svg()
    return svgdoc(ctx, G(d, f"translate({30 - x0 * k:.1f} {30 - y0 * k:.1f}) scale({k:.5f})"), largeur, round((y1 - y0) * k + 60), "none")


def comparer(fiches, mode, titre=None):
    """Véhicules à la même échelle, rangés sur plusieurs lignes, un soldat par ligne."""
    ctx = Ctx()
    e = [etendue(Dessin(ctx, f, False, 1).ops) for f in fiches]
    k = min(.135 if len(fiches) < 4 else .092, (W - 330) / max(q[1] - q[0] for q in e))
    rangs, cur, x = [], [], 0
    for f, q in zip(fiches, e):
        w = max((q[1] - q[0]) * k, 280) + 60
        if cur and x + w > W - 230:
            rangs.append(cur)
            cur, x = [], 0
        cur.append((f, q, w))
        x += w
    rangs.append(cur)
    s, y = (texte(W / 2, 80, titre, 58), 120) if titre else ("", 30)
    for r in rangs:
        h = max(max(-q[2] for _, q, _ in r), 1850) * k
        x = 170 + (W - 230 - sum(w for *_, w in r)) / 2
        s += sol(50, W - 50, y + h) + soldat(ctx, 110, y + h, k)
        for f, q, w in r:
            cx = x + w / 2
            s += G(Dessin(ctx, f, mode == "detail", k, mode == "silhouette").joue().svg(), f"translate({cx - (q[0] + q[1]) / 2 * k:.1f} {y + h:.1f}) scale({k:.5f})")
            t, l = ajuste(f["nom"], w - 20, 64, 27, 17)
            s += "".join(texte(cx, y + h + 46 + j * t * 1.15, m, t) for j, m in enumerate(l))
            s += texte(cx, y + h + 50 + len(l) * t * 1.15, " · ".join(q for q in (f.get("epoque"), approx(f) + metres(f["longueur"]), approx(f) + mm(armes(f)[0]["calibre"]) if armes(f) else "") if q), 22, c=GRIS)
            x += w
        y += h + 165
    s += L(f"M60,{y - 20:.0f}v16M60,{y - 12:.0f}h{1000 * k:.1f}m0,-8v16", 3) + texte(74 + 1000 * k, y - 3, "1 m", 24, "start")
    return svgdoc(ctx, s, W, round(y + 25))


# ---------------------------------------------------------------- catalogue
SYN = {"tank": "char", "camouflage": "camo", "pneus": "pneu", "chenilles": "chenille", "obusier": "canon", "mitrailleuses": "mitrailleuse", "ifv": "vci", "mbt": "char", "neige": "hiver", "sahara": "desert", "bidon": "jerrican", "tube": "canon"}
VIDES = set("de du des le la les un une a au aux pour et en avec d l the vers sur dans".split())


def mots(t):
    t = unicodedata.normalize("NFD", str(t).lower())
    t = re.sub(r"[^a-z0-9]+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn"))
    return [SYN.get(m, m[:-1] if len(m) > 3 and m[-1] in "sx" else m) for m in t.split() if m not in VIDES]


def catalogue():
    out = [(i, p["nom"], p["texte"], p["mots"], p["epoque"]) for i, p in PIECES.items()]
    out += [(i, n, "Camouflage : à donner comme valeur d'une couleur.", m + " camo camouflage peinture", "") for i, (n, m, _) in CAMOS.items()]
    for c in sorted(glob.glob(os.path.join(ICI, "..", "exemples", "*.json"))):
        with open(c, encoding="utf-8") as q:
            f = json.load(q)
        out.append(("vehicule." + f["id"], f["nom"], f"Fiche complète de départ : exemples/{os.path.basename(c)}", " ".join([f.get("type", ""), f.get("mots", ""), "vehicule"]), f.get("epoque", "")))
    return out


def chercher(q, maxi=10):
    voulu = mots(q)
    notes = []
    for c in catalogue():
        cle, autre = set(mots(c[0]) + mots(c[1])), set(mots(c[2]) + mots(c[3]) + mots(c[4]))
        n = sum(3 if m in cle else 2 if m in set(mots(c[3])) else 1 if m in autre else 0 for m in voulu)
        if n:
            notes.append((-(sum(m in cle | autre for m in voulu)), -n, c))
    notes.sort(key=lambda z: (z[0], z[1], z[2][0]))
    if not notes:
        return f"❌ rien pour « {q} » : dessiner la forme dans la fiche, ou créer une pièce."
    tout = -notes[0][0] == len(voulu)
    s = ("✅" if tout else "🟡 approchant") + f" pour « {q} » :"
    return s + "".join(f"\n  {c[0]} — {c[1]}" + (f" ({c[4]})" if c[4] else "") + f". {c[2]}" for *_, c in notes[:maxi])


def identite(i):
    if i in CAMOS:
        n, m, d = CAMOS[i]
        return f"{i} — {n}\n  mots-clés : {m}\n  équivaut à : {json.dumps(d, ensure_ascii=False)}"
    if i not in PIECES:
        raise Erreur(f"ID inconnu : {i!r}. Essayer --chercher.")
    p = PIECES[i]
    return f"{i} — {p['nom']}" + (f" ({p['epoque']})" if p["epoque"] else "") + f"\n  {p['texte']}\n  réglages :" + "".join(f"\n    {k} = {json.dumps(v[0], ensure_ascii=False)}  {v[1]}" for k, v in p["reglages"].items()) + "\n  toujours possibles : x, y, angle, miroir, echelle"


def apercu(filtre):
    """Planche-contact des pièces (et camouflages) avec leur ID."""
    ctx, s, col, y = Ctx(), "", 4, 30
    cw = W / col
    ids = [c[0] for c in catalogue() if not c[0].startswith("vehicule.") and (not filtre or filtre in c[0] or set(mots(filtre)) <= set(mots(" ".join(c[:4]))))]
    if not ids:
        raise Erreur(f"Aucune pièce pour {filtre!r}")
    for n, i in enumerate(ids):
        q = {"pieces": [["p", ["poly", [[0, -300], [500, -1100], [3300, -1100], [4000, -500], [4000, 0], [0, 0]], 60], i]]} if i in CAMOS else {"pieces": [{"id": i}]}
        d = Dessin(ctx, {"profil": q}, True, 1)
        x0, x1, y0, y1 = etendue([["t", *o[1:]] if o[0] == "l" and len(o) > 2 else o for o in d.ops])
        k = min((cw - 60) / (x1 - x0), 240 / (y1 - y0), .9)
        x, yy = cw * (n % col + .5), y + 300 * (n // col)
        s += G(Dessin(ctx, {"profil": q}, True, k).joue().svg(), f"translate({x - (x0 + x1) / 2 * k:.1f} {yy + 125 - (y0 + y1) / 2 * k:.1f}) scale({k:.4f})")
        t, l = ajuste(i, cw - 20, 24, 21, 12)
        s += texte(x, yy + 274, l[0], t)
    return svgdoc(ctx, s, W, 300 * ((len(ids) - 1) // col + 1) + 50)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("fiches", nargs="*")
    p.add_argument("-o", "--sortie")
    p.add_argument("--variante")
    p.add_argument("--habillage")
    p.add_argument("--titre")
    p.add_argument("--vue", choices=("detail", "simple", "silhouette"))
    for q in ("--comparer", "--verifier", "--coupe", "--vues"):
        p.add_argument(q, action="store_true")
    p.add_argument("--schema", choices=("presentation", "generale", "technique"), default="presentation")
    p.add_argument("--chercher")
    p.add_argument("--fiche")
    p.add_argument("--index", nargs="?", const="")
    p.add_argument("--apercu", nargs="?", const="")
    a = p.parse_args(argv)
    a.coupe, a.vues = a.coupe or a.schema == "technique", a.vues or a.schema == "generale"
    if a.chercher:
        print(chercher(a.chercher))
    elif a.fiche:
        print(identite(a.fiche))
    elif a.index is not None:
        print("\n".join(f"{c[0]} — {c[1]}" for c in catalogue() if c[0].startswith(a.index)))
    elif a.apercu is not None:
        print(png(apercu(a.apercu), a.sortie or "apercu.png"))
    elif not a.fiches:
        p.error("donner au moins une fiche")
    elif a.verifier:
        code = 0
        for r in a.fiches:
            with open(trouver(r), encoding="utf-8") as q:
                m = controle(json.load(q))
            print(f"{r} : " + ("OK" if not m else "\n  " + "\n  ".join(m)))
            code |= bool(m)
        return code
    else:
        fs = [lire(r, a.variante, a.habillage) for r in a.fiches]
        for f in fs:
            for m in controle(f):
                print(f"⚠ {f['id']} : {m}", file=sys.stderr)
        svg = comparer(fs, a.vue or "detail", a.titre) if a.comparer else planche_coupe(fs[0]) if a.coupe else trois_vues(fs[0]) if a.vues else seul(fs[0], a.vue) if a.vue else planche(fs[0], lire(a.fiches[0]))
        print(png(svg, a.sortie or f"{fs[0]['id']}.png"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Erreur as e:
        sys.exit(f"Erreur : {e}")
