#!/usr/bin/env python3
"""Planche d'uniformes : fiche JSON -> SVG + PNG.
  planche.py fiche.json [-o sortie.png]      produit la planche
  planche.py --liste [type]                  liste les pièces et leurs options
  planche.py --catalogue sortie.png          planche-contact des pièces"""
import json, os, sys
from dessin.base import *
from dessin.drapeau import drapeau, emblem, charger, dimensions, EMBLEMES, DOUBLES, FONDS
from dessin.fiche_arme import lire
from dessin.rendu import *
from armes import arme, depuis_fiche, ARMES, DESSOUS, DESSUS, ECHELLE
import corps
from coiffes import COIFFES, coiffe as dessine_coiffe

W = 2048


def fusionne(a, b):
    """Défauts de planche + soldat. Les dicts de même type se complètent ; un type différent remplace tout."""
    r = dict(a)
    for k, v in b.items():
        x = r.get(k)
        if isinstance(x, dict) and isinstance(v, dict) and v.get("type", x.get("type")) == x.get("type"):
            r[k] = {**x, **v}
        else:
            r[k] = v
    return r


CLES = "titre soustitre texte drapeau palette armes insignes_planche defauts modeles soldats par_rangee fond couleur_texte signature".split()


def armes_fiches(f, dossier):
    """Remplace partout {"fiche": …} par l'arme dessinée avec le skill armurerie."""
    conv = lambda v: [depuis_fiche(a, dossier) for a in v] if isinstance(v, list) else depuis_fiche(v, dossier)
    if f.get("armes"):
        nom = lambda a: {"nom": lire(a["fiche"], dossier, a.get("habillage"))["nom"], **a} if isinstance(a, dict) and "fiche" in a else a
        f["armes"] = conv([nom(a) for a in (f["armes"] if isinstance(f["armes"], list) else [f["armes"]])])
    bloc = lambda s: {**s, "arme": conv(s["arme"])} if isinstance(s, dict) and s.get("arme") else s
    f["defauts"] = bloc(f.get("defauts") or {})
    f["modeles"] = {k: bloc(v) for k, v in (f.get("modeles") or {}).items()}
    f["soldats"] = [bloc(s) for s in f.get("soldats") or []]


def planche(f, dossier="."):
    f = dict(f)
    f["drapeau"], pal = charger(f.get("drapeau"), dossier)      # fiche du skill drapeaux, ou drapeau décrit sur place
    f["palette"] = {**pal, **(f.get("palette") or {})}
    armes_fiches(f, dossier)
    for k in f:
        if k not in CLES and not k.startswith("_"):
            print(f"⚠ clé de planche ignorée : {k} (acceptées : {', '.join(CLES)})", file=sys.stderr)
    ctx = Ctx(f.get("palette"))
    ctx.pal["_drapeau"] = f.get("drapeau")
    if not f.get("drapeau"):
        ctx.pal.pop("_drapeau")
    enc = ctx.c(f.get("couleur_texte", NOIR))
    M, out = 24, []
    # --- en-tête : drapeau à gauche, titre et texte à droite
    fw, fh = dimensions(f["drapeau"], 930, 500) if f.get("drapeau") else (930, 500)
    y0 = 24
    if f.get("drapeau"):
        out.append(G(drapeau(ctx, f["drapeau"], fw, fh), f"translate({M} {y0})"))
        xt = M + fw + 44
    else:
        xt = M + 20
    lt = W - M - xt
    tt, lignes = ajuste(f.get("titre", ""), lt - 6, 190, 116, 44, 1.02)
    y = y0 + tt * .8
    for l in lignes:
        out.append(texte(xt + lt / 2, y, l, tt))
        y += tt * 1.02
    y = y - tt * 1.02 + tt * .26
    if f.get("soustitre"):
        ts, ls = ajuste(f["soustitre"], lt - 10, 50, 42, 20)
        out.append(texte(xt + lt / 2, y + ts * .85, ls[0], ts))
        y += ts * 1.25
    cadre = y + 8
    bas = y0 + fh + 24 if f.get("drapeau") else y0
    th = max(bas + 40 - cadre - 40, 220)
    if f.get("texte"):
        tx, ls = ajuste(f["texte"], lt - 56, th, 58, 27)
        h = len(ls) * tx * 1.16
        th = th if f.get("drapeau") else h
        yy = cadre + 22 + max(0, (th - h) / 2) + tx * .85
        for i, l in enumerate(ls):
            out.append(texte(xt + lt / 2, yy + i * tx * 1.16, l, tx))
        fin = cadre + 44 + max(th, h)
    else:
        fin = max(bas, cadre + 20)
    tr = f'fill="none" stroke="{enc}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"'
    if f.get("drapeau"):
        out.append(f'<path d="M{M+4},{bas}H{xt-10}" {tr}/>')
    if f.get("texte") or f.get("drapeau"):
        out.append(f'<path d="M{W-M-6},{cadre:.0f}H{xt-10}V{fin:.0f}H{W-M-6}" {tr}/>')
    haut = max(bas, 0)
    # --- armes et insignes détaillés
    pan = f.get("armes", [])
    pan = pan if isinstance(pan, list) else [pan]
    yb = bas + 20 if f.get("drapeau") else fin + 20
    lib = (xt - 40) if f.get("drapeau") else W - 2 * M
    if pan:
        n = len(pan)
        large = lib if n == 1 else W - 2 * M
        if n > 1:
            yb = max(yb, fin + 24)
        cw = large / n
        hb = 0
        pan = [{"type": a} if isinstance(a, str) else a for a in pan]
        # même échelle pour toutes : les proportions entre armes restent justes
        mes = [arme(ctx, {k: v for k, v in a.items() if k not in ("nom", "porte", "sangle", "fourreau")}) for a in pan]
        ech = min(1.5, *(cw * .86 / m[1] for m in mes))
        axe = 22 + max(41.4, *(DESSUS.get(m[3].type, 0) * ECHELLE.get(m[3].type, 1) for m in mes)) * ech            # place pour lunette et chien au-dessus du canon
        sous = max(DESSOUS.get(m[3].type, 62) * ECHELLE.get(m[3].type, 1) for m in mes) * ech
        for i, a in enumerate(pan):
            a = {"type": a} if isinstance(a, str) else dict(a)
            nom = a.pop("nom", "")
            for q in ("porte", "sangle", "fourreau"):
                a.pop(q, None)
            svg, lg, cat, o = arme(ctx, a)
            cx = M + cw * (i + .5)
            out.append(G(svg, f"translate({cx-lg*ech/2:.0f} {yb+axe:.0f}) scale({ech:.3f})"))
            o.verifie(ctx, "armes")
            tn, ln = ajuste(nom, cw * .92, 80, 38, 20)
            for j, l in enumerate(ln):
                out.append(texte(cx, yb + axe + 10 + sous + tn * (j + .8), l, tn))
            hb = max(hb, axe + 10 + sous + tn * 1.1 * len(ln) + 12)
        haut = yb + hb
    ins = f.get("insignes_planche") or []
    if ins:
        xx0 = xt if (pan and len(pan) == 1 and f.get("drapeau")) else M
        ww = W - M - xx0
        yi = max(fin + 26, haut + 10 if xx0 == M else 0)
        cw = ww / len(ins)
        for i, e in enumerate(ins):
            e = dict(e)
            nom, fd = e.pop("nom", ""), e.pop("fond", None)
            cx = xx0 + cw * (i + .5)
            if fd:
                out.append(emblem(ctx, {"type": e.pop("forme", "ecu"), "couleur": fd}, cx, yi + 50, 50, 4.6))
            out.append(emblem(ctx, e, cx, yi + 47, 29 if fd else 46, 3))
            tn, ln = ajuste(nom, cw * .92, 60, 30, 16)
            for j, l in enumerate(ln):
                out.append(texte(cx, yi + 112 + tn * (j + .8), l, tn))
        haut = max(haut, yi + 180)
    haut = max(haut, fin if not pan else haut)
    # --- soldats
    sol = [fusionne(fusionne(f.get("defauts", {}), f.get("modeles", {}).get(s["modele"], {}) if s.get("modele") else {}), {k: v for k, v in s.items() if k != "modele"}) for s in f.get("soldats", [])]
    for s in f.get("soldats", []):
        if s.get("modele") and s["modele"] not in f.get("modeles", {}):
            raise Erreur(f"Modèle inconnu : {s['modele']!r}. Définis : {list(f.get('modeles', {}))}")
    n = len(sol)
    par = f.get("par_rangee") or (n if n <= 7 else -(-n // 2) if n <= 14 else 7)
    peaux = ["claire", "halee", "tres_claire", "mate", "claire", "tres_claire", "halee"]
    y = haut + 16
    for r in range(0, n, max(par, 1)):
        rang = sol[r:r + par]
        cw = (W - 2 * M) / len(rang)
        ech = min(1.0, cw / 322) if len(rang) >= 6 else min(1.12, cw / 330)
        dess = []
        for i, s in enumerate(rang):
            s.setdefault("peau", peaux[(r + i) % 7])
            svg, top = corps.soldat(ctx, s)
            nom = s.get("unite", "")
            tn, ln = ajuste(nom, cw * .93, 210, 39, 22)
            dess.append((s, svg, top, tn, ln))
        # chaque nom est posé juste au-dessus de sa coiffe
        ht = max(-top * ech + 26 + len(ln) * tn * 1.1 for _, _, top, tn, ln in dess)
        base = y + ht
        for i, (s, svg, top, tn, ln) in enumerate(dess):
            cx = M + cw * (i + .5)
            out.append(G(svg, f"translate({cx:.1f} {base:.1f}) scale({ech:.3f})", 'stroke-linejoin="round" stroke-linecap="round"'))
            for j, l in enumerate(ln):
                out.append(texte(cx, base + top * ech - 20 - (len(ln) - 1 - j) * tn * 1.1, l, tn))
        rl = [ajuste(str(s.get("role", "")).upper(), cw * .94, 100, 46, 22, 1.05) for s in rang]
        tr_ = min(t for t, _ in rl)
        nl = 1
        for i, s in enumerate(rang):
            ls = coupe(str(s.get("role", "")).upper(), tr_, cw * .94)
            nl = max(nl, len(ls))
            for j, l in enumerate(ls):
                out.append(texte(M + cw * (i + .5), base + 982 * ech + tr_ * (.95 + j * 1.05), l, tr_))
        y = base + 982 * ech + tr_ * 1.05 * nl + 44
    if f.get("signature"):
        out.append(texte(W - M, y, f["signature"], 26, "end", "#666"))
        y += 24
    H = round(y)
    if ctx.warn:
        for w in dict.fromkeys(ctx.warn):
            print("⚠", w, file=sys.stderr)
    return svgdoc(ctx, "".join(out), W, H, ctx.c(f.get("fond", "#ffffff"))).replace(f'fill="{NOIR}" class="t"', f'fill="{enc}" class="t"')


def liste(filtre=None):
    """Options réelles de chaque pièce, relevées en la dessinant."""
    ctx = Ctx()
    def ligne(nom, vu):
        print(f"  {nom}: " + (", ".join(f"{k}={json.dumps(v, ensure_ascii=False, default=str)}" if v is not None else k for k, v in vu.items() if k != "type") or "—"))
    vus = {}
    orig = Opt.verifie
    def espion(self, c, ou):
        vus[self.type] = self.vu
    Opt.verifie = espion
    grp = {"coiffe": COIFFES, "veste": corps.VESTES, "jambes": ["culotte", "pantalon", "treillis", "kilt", "sarouel", "chausses", "armure"],
           "equipement": corps.EQUIP, "insignes": corps.INSIGNES, "arme": ARMES}
    for g, noms in grp.items():
        if filtre and filtre != g:
            continue
        print(f"\n[{g}]")
        for nm in noms:
            if g in ("coiffe", "arme"):
                o = Opt(nm); (dessine_coiffe if g == "coiffe" else ARMES[nm])(ctx, o); vu = o.vu
            else:
                {"veste": corps.veste, "jambes": corps.jambes, "equipement": corps.equip, "insignes": corps.insigne}[g](ctx, {"type": nm}); vu = vus[nm]
            ligne(nm, vu)
    Opt.verifie = orig
    if not filtre:
        print("\n[emblemes]\n  " + ", ".join([*EMBLEMES, *DOUBLES]) + "\n[drapeau.type]\n  " + ", ".join(FONDS) + "\n[couleurs]\n  " + ", ".join(NOMS) + "\n[peau]\n  " + ", ".join(PEAUX))


def catalogue(dest):
    ctx, s, y = Ctx(), "", 0
    def titre(t):
        nonlocal s, y
        s += texte(30, y + 54, t, 44, "start"); y += 80
    def grille(items, cw, ch, dessin):
        nonlocal s, y
        k = int((W - 40) // cw)
        for i, nm in enumerate(items):
            x, yy = 20 + cw * (i % k), y + ch * (i // k)
            s += dessin(nm, x, yy) + texte(x + cw / 2, yy + ch - 14, nm, 23)
        y += ch * -(-len(items) // k) + 10
    demo = {"cocarde": ["bleu", "blanc", "rouge"], "plumet": "blanc"}
    def coiffe(nm, x, yy):
        a, b, _ = COIFFES[nm](ctx, Opt({"type": nm, "crin": "noir", **demo}))
        return G(a + corps.tete(ctx, Opt({"type": None}), False) + b, f"translate({x+126} {yy+92}) scale(1.02)")
    titre("Coiffes"); grille(COIFFES, 251, 310, coiffe)
    base = {"coiffe": None, "gants": "blanc"}
    def corp(sp):
        return lambda nm, x, yy: G(corps.soldat(ctx, {**base, **sp(nm)})[0], f"translate({x+111} {yy+8}) scale(.6)")
    titre("Vestes"); grille(corps.VESTES, 222, 645, corp(lambda n: {"veste": {"type": n, "couleur": "vert_fonce", "revers": "bordeaux"} if n in ("habit", "justaucorps") else {"type": n, "couleur": "kaki"}, "jambes": {"type": "culotte"}}))
    titre("Jambes"); J = ["culotte", "pantalon", "treillis", "kilt", "sarouel", "chausses", "armure"]
    grille(J, 222, 645, corp(lambda n: {"veste": {"type": "tunique", "couleur": "bleu"}, "jambes": {"type": n, "couleur": {"tartan": ["vert_fonce", "bleu_nuit", "jaune"]} if n == "kilt" else "gris", "chaussures": "sabatons" if n == "armure" else "bottes"}}))
    titre("Chaussures"); grille(["bottes", "bottes_souples", "brodequins", "bandes_molletieres", "guetres", "guetres_courtes", "leggings_cuir", "souliers", "rangers", "sabatons", "sandales"], 251, 500,
        lambda n, x, yy: G('<g clip-path="url(#pied)">' + corps.jambes(ctx, {"type": "culotte", "couleur": "gris", "chaussures": n, "couleur_chaussures": "cuir"}) + "</g>", f"translate({x+125} {yy-450*.85+20}) scale(.85)"))
    ctx.defs.append('<clipPath id="pied"><rect x="-140" y="450" width="280" height="540"/></clipPath>')
    titre("Équipement"); grille(corps.EQUIP, 222, 645, corp(lambda n: {"veste": {"type": "tunique", "couleur": "bleu_horizon"}, "jambes": {"couleur": "bleu_horizon"}, "equipement": [{"type": n, **({"rouleau": "gris"} if n == "sac" else {})}]}))
    titre("Insignes"); grille(corps.INSIGNES, 222, 645, corp(lambda n: {"veste": {"type": "tunique", "couleur": "gris"}, "jambes": {"couleur": "gris"}, "insignes": [n]}))
    def arme_seule(n, x, yy):
        v, l = ARMES[n](ctx, Opt(n))[:2]
        z = min(.82, 470 / l)
        return G(v, f"translate({x+250-l*z/2:.0f} {yy+62}) scale({z:.3f})")
    titre("Armes"); grille(ARMES, 500, 205, arme_seule)
    titre("Emblèmes"); grille([*EMBLEMES, *DOUBLES], 200, 190, lambda n, x, yy: emblem(ctx, {"type": n, "couleur": "bordeaux"}, x + 100, yy + 76, 62))
    ctx.warn.clear()
    return png(svgdoc(ctx, s, W, y + 20), dest)


def main(a):
    if not a or a[0] in ("-h", "--help"):
        return print(__doc__)
    try:
        if a[0] == "--liste":
            return liste(a[1] if len(a) > 1 else None)
        if a[0] == "--catalogue":
            return print(catalogue(a[1] if len(a) > 1 else "catalogue.png"))
        f = json.load(open(a[0], encoding="utf-8-sig"))
        dest = a[a.index("-o") + 1] if "-o" in a else os.path.splitext(a[0])[0] + ".png"
        print(png(planche(f, os.path.dirname(os.path.abspath(a[0]))), dest))
    except Erreur as e:
        sys.exit(f"✗ {e}")
    except json.JSONDecodeError as e:
        sys.exit(f"✗ Fiche JSON invalide : {e}")


if __name__ == "__main__":
    main(sys.argv[1:])
