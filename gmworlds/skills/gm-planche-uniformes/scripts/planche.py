#!/usr/bin/env python3
"""Planche d'uniformes : fiche JSON -> SVG + PNG.
  planche.py fiche.json [-o sortie.png]      produit la planche
  planche.py --chercher "demande"            tenues et pièces qui correspondent (pays, époque, mots)
  planche.py --fiche ID                      fiche d'identité d'une pièce ou d'une tenue, avec ses réglages
  planche.py --apercu "demande" -o a.png     images des résultats, avec l'ID sous chacun (ou des ID, ou un emplacement)
  planche.py --index [emplacement]           tous les ID, en liste courte
  planche.py --liste [type]                  noms internes et réglages (pour coder une pièce)
  planche.py --catalogue sortie.png          aperçu de tout le catalogue
  planche.py --verifier                      contrôle du catalogue (doublons, fiches incomplètes)"""
import json, os, sys
from dessin.base import *
from dessin.drapeau import drapeau, emblem, charger, dimensions, EMBLEMES, DOUBLES, FONDS
from dessin.fiche_arme import lire
from dessin.rendu import *
from armes import arme, depuis_fiche, ARMES, DESSOUS, DESSUS, ECHELLE
import catalogue as cata
import corps
import elements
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
    """Remplace partout {"fiche": …} par l'arme dessinée avec le skill gm-armurerie."""
    conv = lambda v: [depuis_fiche(a, dossier) for a in v] if isinstance(v, list) else depuis_fiche(v, dossier)
    if f.get("armes"):
        nom = lambda a: {"nom": lire(a["fiche"], dossier, a.get("habillage"))["nom"], **a} if isinstance(a, dict) and "fiche" in a else a
        f["armes"] = conv([nom(a) for a in (f["armes"] if isinstance(f["armes"], list) else [f["armes"]])])
    if f.get("armes"):
        f["armes"] = [cata._piece("arme", a) for a in f["armes"]]

    def bloc(s):
        s = cata.bloc(s, fusionne)
        return {**s, "arme": conv(s["arme"])} if isinstance(s, dict) and s.get("arme") else s
    f["defauts"] = bloc(f.get("defauts") or {})
    f["modeles"] = {k: bloc(v) for k, v in (f.get("modeles") or {}).items()}
    f["soldats"] = [bloc(s) for s in f.get("soldats") or []]


def planche(f, dossier="."):
    f = dict(f)
    f["drapeau"], pal = charger(f.get("drapeau"), dossier)      # fiche du skill gm-drapeaux, ou drapeau décrit sur place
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
    for i, s in enumerate(sol):
        cata.assemblage(s, s.get("role") or f"soldat {i + 1}")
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
    """Noms internes et réglages réels de chaque pièce."""
    grp = {"coiffe": COIFFES, "veste": corps.VESTES, "jambes": JAMBES, "equipement": corps.EQUIP, "insignes": corps.INSIGNES, "arme": ARMES}
    for g, noms in grp.items():
        if filtre and filtre != g:
            continue
        print(f"\n[{g}]")
        for nm in noms:
            print(f"  {nm}: " + (", ".join(f"{k}={json.dumps(v, ensure_ascii=False, default=str)}" if v is not None else k for k, v in options(g, nm).items() if k != "type") or "—"))
    if not filtre:
        print("\n[emblemes]\n  " + ", ".join([*EMBLEMES, *DOUBLES]) + "\n[drapeau.type]\n  " + ", ".join(FONDS) + "\n[couleurs]\n  " + ", ".join(NOMS) + "\n[peau]\n  " + ", ".join(PEAUX))


JAMBES = ["culotte", "pantalon", "treillis", "kilt", "sarouel", "chausses", "armure", "short"]
PIEDS = ["bottes", "bottes_souples", "brodequins", "bandes_molletieres", "guetres", "guetres_courtes", "leggings_cuir", "souliers", "rangers", "sabatons", "sandales"]


ELEMENTS = {"col": elements.COLS, "manches": elements.MANCHES, "poignets": elements.POIGNETS, "fermeture": elements.FERMETURES, "poches": elements.POCHES, "bas": elements.BAS}
CADRES = {"col": (20, 250, 1), "manches": (140, 350, .77), "poignets": (330, 160, 1.5), "fermeture": (136, 380, .74), "poches": (136, 380, .74), "bas": (136, 720, .4)}     # haut, hauteur et échelle de la vignette


def connus():
    """Ce que le code sait dessiner, pour vérifier que chaque pièce a sa fiche."""
    return {"coiffe": COIFFES, "veste": corps.VESTES, "jambes": JAMBES, "equipement": corps.EQUIP, "insigne": corps.INSIGNES, "arme": ARMES, "visage": corps.VISAGES,
            "option": [f"veste.{k}={v}" for k, l in ELEMENTS.items() for v in l] + [f"jambes.chaussures={c}" for c in PIEDS] + [f"jambes.ourlet={c}" for c in elements.OURLETS]}


def vignette(ctx, c):
    """Dessin d'une fiche dans une case : (svg, largeur, hauteur)."""
    corp = lambda sp: G(corps.soldat(ctx, {"coiffe": None, "gants": "blanc", **sp})[0], "translate(125 8) scale(.6)")
    if "soldat" in c:
        s = cata.bloc({"tenue": c["id"]}, fusionne)
        svg, top = corps.soldat(ctx, {k: v for k, v in s.items() if k != "role"})
        return G(svg, f"translate(125 {78 + max(0, -top - 100) * .3:.0f}) scale(.6)"), 250, 670
    place, _, t = c["piece"].partition(":")
    r = {"type": t, **(c.get("reglages") or {})}
    if place in ("coiffe", "visage"):
        a = b = ""
        if place == "coiffe":
            a, b, _ = COIFFES[t](ctx, Opt({"crin": "noir", **({"plumet": "blanc"} if t in ("shako", "bonnet_poil", "bicorne") else {}), **r}))
        i = ctx.uid()
        ctx.defs.append(f'<clipPath id="{i}"><rect x="-122" y="-110" width="244" height="296"/></clipPath>')
        return G(G(a + corps.tete(ctx, Opt({"type": None, "visage": [r] if place == "visage" else []}), place == "visage") + b, "", f'clip-path="url(#{i})"'), "translate(125 92) scale(1.02)"), 250, 290
    if place == "arme":
        v, l = ARMES[t](ctx, Opt(r))[:2]
        z = min(.82, 470 / l)
        return G(v, f"translate({250-l*z/2:.0f} 62) scale({z:.3f})"), 500, 165
    if place == "option":
        cle, _, v = t.partition("=")
        q = cle.split(".")[1]
        i = ctx.uid()
        if q in CADRES:
            y, h, z = CADRES[q]
            l = 246 / z
            x0 = 118 - l / 2 if q == "poignets" else -l / 2
            ctx.defs.append(f'<clipPath id="{i}"><rect x="{x0:.0f}" y="{y}" width="{l:.0f}" height="{h}"/></clipPath>')
            porte = {"col": {"type": "vareuse"}, "poignets": {"type": "vareuse", "parements": "vert_fonce", "poches": "sans"}, "fermeture": {"type": "tunique", "plastron": "bordeaux"} if v == "plastron" else {"type": "tunique"}, "manches": {"type": "tunique"}, "bas": {"type": "tunique"}}.get(q, {"type": "vareuse"})
            sp = {"veste": {**porte, "couleur": "kaki", q: v}, "jambes": {"type": "pantalon", "couleur": "gris"}}
            return G(G(corps.soldat(ctx, sp)[0], "", f'clip-path="url(#{i})"'), f"translate({125-(x0+l/2)*z:.0f} {(290-h*z)/2-y*z:.0f}) scale({z})"), 250, 290
        if q == "ourlet":
            ctx.defs.append(f'<clipPath id="{i}"><rect x="-140" y="690" width="280" height="290"/></clipPath>')
            return G(G(corps.jambes(ctx, {"type": "pantalon", "couleur": "gris", "chaussures": "brodequins", "ourlet": v}), "", f'clip-path="url(#{i})"'), "translate(125 -585) scale(.89)"), 250, 290
        ctx.defs.append(f'<clipPath id="{i}"><rect x="-140" y="450" width="280" height="540"/></clipPath>')
        return G(G(corps.jambes(ctx, {"type": "culotte", "couleur": "gris", "chaussures": v, "couleur_chaussures": "cuir"}), "", f'clip-path="url(#{i})"'), "translate(125 -362) scale(.85)"), 250, 480
    if place == "veste":
        return corp({"veste": {**r, "couleur": "vert_fonce", "revers": "bordeaux"} if t in ("habit", "justaucorps") else {**r, "couleur": "kaki"}, "jambes": {"type": "culotte"}}), 250, 610
    if place == "jambes":
        return corp({"veste": {"type": "tunique", "couleur": "bleu"}, "jambes": {**r, "couleur": {"tartan": ["vert_fonce", "bleu_nuit", "jaune"]} if t == "kilt" else "gris", "chaussures": "sabatons" if t == "armure" else "brodequins" if t == "short" else "bottes"}}), 250, 610
    if place == "insigne":
        return corp({"veste": {"type": "tunique", "couleur": "gris"}, "jambes": {"couleur": "gris"}, "insignes": [r]}), 250, 610
    return corp({"veste": {"type": "tunique", "couleur": "bleu_horizon"}, "jambes": {"couleur": "bleu_horizon"}, "equipement": [{**r, **({"rouleau": "gris"} if t == "sac" else {})}]}), 250, 610


def catalogue(dest, fiches=None):
    """Planche d'aperçu : une case par fiche, nom courant puis ID dessous."""
    ctx, s, y = Ctx(), "", 0
    places = json.load(open(os.path.join(cata.DOSSIER, "emplacements.json"), encoding="utf-8"))["emplacements"]
    tout = fiches is None
    compte = [sum(500 if c["id"].startswith("arme.") else 250 for c in fiches or () if c["id"].split(".")[0] == e) for e in places]
    large = W if tout else min(W, max(1000, *compte))
    fiches = [*cata.pieces(), *cata.tenues()] if tout else fiches
    for e, d in places.items():
        l = [vignette(ctx, c) + (c,) for c in fiches if c["id"].split(".")[0] == e]
        if not l:
            continue
        s += texte(30, y + 54, d["nom"], 44, "start")
        y += 84
        cw, ch = l[0][1], l[0][2]
        k = large // cw
        for n, (svg, _, _, c) in enumerate(l):
            x, yy = (large - k * cw) / 2 + cw * (n % k), y + (ch + 84) * (n // k)
            t, ls = ajuste(c["nom"], cw - 16, 50, 23, 16)
            a, b, q = c["id"].split(".")
            s += G(svg, f"translate({x:.0f} {yy:.0f})") + "".join(texte(x + cw / 2, yy + ch + 20 + j * t * 1.1, m, t) for j, m in enumerate(ls[:2]))
            un = c["id"] if cw > 300 else None
            for j, m in enumerate([un] if un else [f"{a}.{b}.", q]):
                s += texte(x + cw / 2, yy + ch + (66 if un else 62 + j * 18), m, min(17, int(17 * (cw - 10) / max(1, larg(m, 17)))), c="#8a4b14")
        y += (ch + 84) * -(-len(l) // k) + 24
    if tout:
        s += texte(30, y + 54, "Emblèmes", 44, "start")
        y += 80
        for n, nm in enumerate([*EMBLEMES, *DOUBLES]):
            s += emblem(ctx, {"type": nm, "couleur": "bordeaux"}, 120 + 200 * (n % 10), y + 76 + 190 * (n // 10), 62) + texte(120 + 200 * (n % 10), y + 176 + 190 * (n // 10), nm, 23)
        y += 190 * -(-(len(EMBLEMES) + len(DOUBLES)) // 10) + 10
    ctx.warn.clear()
    return png(svgdoc(ctx, s, large, round(y + 20)), dest)


def une_fiche(i):
    """Fiche d'identité lisible, avec les réglages réellement acceptés."""
    c = cata.fiche(i)
    out = [f"{c['id']}\n  Nom : {c['nom']}\n  Description : {c['description']}\n  Pays : {', '.join(c['pays']) or 'tous'}\n  Époque : {cata.quand(c)}\n  Mots-clés : {', '.join(c['mots']) or '—'}"]
    if "soldat" in c:
        return out[0] + "\n  Recette : " + json.dumps(c["soldat"], ensure_ascii=False)
    place, _, t = c["piece"].partition(":")
    if place == "option":
        ok = [q["id"] for q in cata.pieces() if q["piece"].partition(":")[2] in c.get("avec", ()) and q["piece"].startswith(t.split(".")[0] + ":")]
        return out[0] + f"\n  S'écrit : \"{t.split('=')[0].split('.')[1]}\": \"{i}\"\n  Va avec : {', '.join(ok)}" + (f"\n  Réglages propres : {', '.join(propres(t, c['avec'][0]))}" if propres(t, c["avec"][0]) else "")
    if place == "visage":
        return out[0] + "\n  Réglages : couleur"
    o = options({"insigne": "insignes"}.get(place, place), t)
    return out[0] + "\n  Réglages : " + (", ".join(f"{k}={json.dumps(v, ensure_ascii=False, default=str)}" if v is not None else k for k, v in {**o, **(c.get("reglages") or {})}.items() if k != "type") or "—")


def propres(t, porteur):
    """Réglages qu'un élément ajoute à la pièce qui le porte (couleur de fourrure, longueur…)."""
    place, _, r = t.partition(".")
    cle, _, v = r.partition("=")
    if cle == "chaussures":
        return []
    vus, orig, base = {}, Opt.verifie, options(place, porteur)
    Opt.verifie = lambda self, c, ou: vus.update(self.vu)
    try:
        {"veste": corps.veste, "jambes": corps.jambes}[place](Ctx(), {"type": porteur, cle: v})
    finally:
        Opt.verifie = orig
    return [k for k in vus if k not in base and k != "type"]


def options(groupe, t):
    """Réglages lus par une pièce, relevés en la dessinant."""
    ctx = Ctx()
    if groupe in ("coiffe", "arme"):
        o = Opt(t)
        (dessine_coiffe if groupe == "coiffe" else ARMES[t])(ctx, o)
        return o.vu
    vus, orig = {}, Opt.verifie
    Opt.verifie = lambda self, c, ou: vus.setdefault(self.type, self.vu)
    try:
        {"veste": corps.veste, "jambes": corps.jambes, "equipement": corps.equip, "insignes": corps.insigne}[groupe](ctx, {"type": t})
    finally:
        Opt.verifie = orig
    return vus[t]


def main(a):
    if not a or a[0] in ("-h", "--help"):
        return print(__doc__)
    try:
        if a[0] == "--liste":
            return liste(a[1] if len(a) > 1 else None)
        if a[0] in ("--chercher", "--fiche", "--apercu") and len(a) < 2:
            sys.exit(f"✗ {a[0]} attend une demande ou un ID.")
        if a[0] == "--chercher":
            return print(cata.rapport(" ".join(a[1:])))
        if a[0] == "--fiche":
            return print("\n".join(une_fiche(i) for i in a[1:]))
        if a[0] == "--index":
            return print(cata.index(a[1] if len(a) > 1 else None))
        if a[0] == "--verifier":
            m = cata.verifier(connus())
            print("\n".join(m) if m else f"Catalogue correct : {len(cata.pieces())} pièces, {len(cata.tenues())} tenues.")
            return sys.exit(1) if m else None
        if a[0] == "--apercu":
            dest = a[a.index("-o") + 1] if "-o" in a else "apercu.png"
            q = [x for x in a[1:a.index("-o") if "-o" in a else None]]
            if len(q) == 1 and q[0] in cata._json("emplacements")["emplacements"]:
                l = [c for c in [*cata.pieces(), *cata.tenues()] if c["id"].startswith(q[0] + ".")]
            elif all(cata.est_id(x) for x in q):
                l = [cata.fiche(x) for x in q]
            else:
                _, t, p, h = cata.chercher(" ".join(q))
                l = t + p or h
            if not l:
                sys.exit("✗ Rien ne correspond.")
            return print(catalogue(dest, l))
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
