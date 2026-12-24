"""Catalogue des pièces de véhicules. Chaque pièce est une fonction qui rend des opérations de dessin (voir references/fiche.md).
Repère d'une pièce : son point d'accroche est en 0,0 (indiqué dans sa description), y vers le bas, en millimètres."""
import math

from geometrie import *

PIECES = {}


def piece(ident, nom, texte, mots="", epoque="", /, **reglages):
    """Enregistre une pièce : identité + réglages (valeur par défaut, sens)."""
    def deco(fn):
        PIECES[ident] = {"id": ident, "nom": nom, "texte": texte, "mots": mots, "epoque": epoque, "reglages": reglages, "fn": fn}
        return fn
    return deco


def boulons(pts, r, col="clair"):
    return ["+n", "".join(cercle(x, y, r) for x, y in pts), col]


# ================================================================ roues
@piece("roue.rayons.bois", "Roue à rayons de bois", "Accroche : moyeu. Cercle de fer, jantes et rayons en bois.", "canon artillerie chariot affut caisson", "1700-1930",
       r=(700, "rayon"), n=(14, "nombre de rayons"), jante=(90, "épaisseur de la jante"), couleur=("bois", "bois peint ou nu"), fer=("fer", "cercle et moyeu"))
def _(r, n, jante, couleur, fer):
    o = [["p", anneau(0, 0, r, r - 26), fer], ["p", anneau(0, 0, r - 24, r - jante - 24), couleur]]
    ri = r - jante - 20
    for i in range(n):
        a = (i + .5) * math.tau / n
        c, s = math.cos(a), math.sin(a)
        q = [(r * .15, -30), (ri * .55, -23), (ri, -20), (ri, 20), (ri * .55, 23), (r * .15, 30)]
        o.append(["p", poly([(u * c - v * s, u * s + v * c) for u, v in q]), couleur])
    o += [["+l", "".join(poly([(math.cos(a) * (r - 24), math.sin(a) * (r - 24)), (math.cos(a) * ri, math.sin(a) * ri)], False) for a in (i * math.tau / (n // 2) for i in range(n // 2)))]]
    o += [["p", cercle(0, 0, r * .2), couleur], ["p", cercle(0, 0, r * .135), fer], boulons(couronne(0, 0, r * .168, 7, 0), 9), ["p", cercle(0, 0, r * .07), "clair"], ["+l", poly([(-r * .045, 0), (r * .045, 0)], False)]]
    return o


def _pneu(r, jante, caoutchouc, profond, n):
    """Flanc et sculptures d'un pneu ; profond = hauteur des crampons."""
    p = []
    for i in range(n):
        for q, k in ((0, 0), (.08, profond), (.55, profond), (.63, 0)):
            a = (i + q) * math.tau / n
            p.append(((r - profond + k) * math.cos(a), (r - profond + k) * math.sin(a)))
    lat = "".join(poly([((r - profond) * math.cos(a), (r - profond) * math.sin(a)), ((r - profond - r * .07) * math.cos(a + .02), (r - profond - r * .07) * math.sin(a + .02))], False) for a in ((i + .3) * math.tau / n for i in range(n)))
    fl = (r + jante) / 2
    return [["p", poly(p), caoutchouc], ["+l", lat], ["+l", cercle(0, 0, r * .9)], ["n", anneau(0, 0, fl + r * .05, fl + r * .025), "sombre"]]


@piece("roue.pneu.route", "Roue de camion", "Accroche : moyeu. Pneu à sculptures fines, jante à trous.", "camion voiture jeep remorque logistique pneu", "1920-",
       r=(520, "rayon"), jante=(290, "rayon de la jante"), trous=(6, "trous de la jante"), couleur=("caisse", "jante"), caoutchouc=("caoutchouc", "pneu"))
def _(r, jante, trous, couleur, caoutchouc):
    return _pneu(r, jante, caoutchouc, r * .025, 44) + [
        ["p", cercle(0, 0, jante), couleur], ["n", cercle(0, 0, jante * .84), ["ton", couleur, .72]],
        ["n", "".join(cercle(x, y, jante * .13) for x, y in couronne(0, 0, jante * .62, trous, 0, .3)), "sombre"],
        ["p", cercle(0, 0, jante * .40), couleur], boulons(couronne(0, 0, jante * .3, 8, 0), jante * .045), ["p", cercle(0, 0, jante * .17), couleur]]


@piece("roue.pneu.tout-terrain", "Roue tout-terrain à crampons", "Accroche : moyeu. Gros crampons visibles, jante pleine.", "camion jeep automitrailleuse boue crampon 4x4 6x6", "1935-",
       r=(520, "rayon"), jante=(290, "rayon de la jante"), couleur=("caisse", "jante"), caoutchouc=("caoutchouc", "pneu"))
def _(r, jante, couleur, caoutchouc):
    return _pneu(r, jante, caoutchouc, r * .055, 26) + [
        ["p", cercle(0, 0, jante), couleur], ["n", cercle(0, 0, jante * .8), ["ton", couleur, .74]], ["p", cercle(0, 0, jante * .55), couleur],
        boulons(couronne(0, 0, jante * .43, 10, 0), jante * .045), ["p", cercle(0, 0, jante * .24), ["ton", couleur, .85]], ["+l", cercle(0, 0, jante * .12)]]


@piece("roue.pneu.blindee", "Roue de blindé", "Accroche : moyeu. Pneu increvable, moyeu épais à réducteur, gonflage central.", "vci transport automitrailleuse 8x8 roulage a plat", "1965-",
       r=(560, "rayon"), jante=(300, "rayon de la jante"), couleur=("caisse", "jante"), caoutchouc=("caoutchouc", "pneu"))
def _(r, jante, couleur, caoutchouc):
    return _pneu(r, jante, caoutchouc, r * .05, 30) + [
        ["p", cercle(0, 0, jante), couleur], ["+l", cercle(0, 0, jante * .9)], boulons(couronne(0, 0, jante * .8, 16, 0), jante * .035),
        ["n", cercle(0, 0, jante * .68), ["ton", couleur, .6]], ["p", cercle(0, 0, jante * .5), couleur], boulons(couronne(0, 0, jante * .4, 8, 0, .2), jante * .05),
        ["p", cercle(0, 0, jante * .25), ["ton", couleur, .85]], ["+t", f"M0,0L{f(jante * .55)},{f(-jante * .5)}", jante * .06, "sombre"]]


@piece("roue.disque.bandage-plein", "Roue à bandage plein", "Accroche : moyeu. Disque d'acier et caoutchouc plein.", "canon remorque avant-train camion ancien", "1905-1945",
       r=(500, "rayon"), couleur=("caisse", "disque"), trous=(8, "trous"), caoutchouc=("caoutchouc", "bandage"))
def _(r, couleur, trous, caoutchouc):
    return [["p", cercle(0, 0, r), caoutchouc], ["p", cercle(0, 0, r * .87), couleur], ["+l", cercle(0, 0, r * .8)],
            ["n", "".join(cercle(x, y, r * .1) for x, y in couronne(0, 0, r * .56, trous, 0, .2)), "sombre"],
            ["p", cercle(0, 0, r * .27), couleur], boulons(couronne(0, 0, r * .21, 8, 0), r * .025), ["p", cercle(0, 0, r * .1), "clair"]]


# ================================================================ galets, barbotins, poulies
def _galet(style, x, y, r, col, gomme):
    """Une roue de train de chenille, centrée en x, y."""
    c = lambda k: cercle(x, y, r * k)
    b = lambda k, n, q: boulons(couronne(x, y, r * k, n, 0, .2), r * q)
    if style == "ajoure":          # grandes roues à trous
        return [["p", c(1), gomme], ["p", c(.87), col], ["+l", c(.8)], ["n", "".join(cercle(u, v, r * .115) for u, v in couronne(x, y, r * .56, 8, 0, .2)), "sombre"], ["p", c(.3), col], b(.23, 6, .03), ["p", c(.13), ["ton", col, .8]]]
    if style == "acier":           # sans bandage de caoutchouc
        return [["p", c(1), "chenille"], ["p", c(.9), col], ["n", c(.72), ["ton", col, .75]], ["p", c(.42), col], b(.33, 6, .045), ["p", c(.16), "clair"]]
    if style == "rayons":          # voile à branches
        o = [["p", c(1), gomme], ["p", c(.86), col], ["n", "".join(secteur(x, y, r * .36, r * .7, a + 12, a + 48) for a in range(0, 360, 60)), "sombre"]]
        return o + [["p", c(.3), col], b(.22, 6, .035), ["p", c(.12), "clair"]]
    if style == "double":          # char moderne : voile creux, moyeu à capot
        return [["p", c(1), gomme], ["p", c(.86), col], ["+l", c(.79)], ["n", c(.68), ["ton", col, .72]], ["p", c(.44), col], b(.36, 10, .03), ["p", c(.22), ["ton", col, 1.12]], ["+l", c(.12)]]
    if style == "embouti":         # nervures
        n = [(math.cos(a * math.tau / 10), math.sin(a * math.tau / 10)) for a in range(10)]
        return [["p", c(1), gomme], ["p", c(.86), col], ["l", "".join(poly([(x + r * .34 * u, y + r * .34 * v), (x + r * .76 * u, y + r * .76 * v)], False) for u, v in n)], ["p", c(.32), col], b(.24, 6, .035), ["p", c(.13), "clair"]]
    raise ValueError(f"galet inconnu : {style!r} (ajoure, acier, rayons, double, embouti)")


def _barbotin(x, y, r, col):
    return [["p", dentee(x, y, r * .93, r * .16, 13), "chenille"], ["p", cercle(x, y, r * .8), col], ["n", "".join(cercle(u, v, r * .1) for u, v in couronne(x, y, r * .56, 7, 0)), "sombre"],
            ["p", cercle(x, y, r * .34), col], boulons(couronne(x, y, r * .25, 8, 0), r * .035), ["p", cercle(x, y, r * .12), "clair"]]


def _poulie(x, y, r, col):
    return [["p", cercle(x, y, r), "chenille"], ["p", cercle(x, y, r * .86), col], ["n", "".join(secteur(x, y, r * .34, r * .68, a + 10, a + 50) for a in range(0, 360, 60)), "sombre"],
            ["p", cercle(x, y, r * .26), col], ["p", cercle(x, y, r * .11), "clair"]]


def _train(ar, av, galets, rouleaux, guides, moteur, galet, fleche, pas, epais, crampon, couleur, gomme, fond, entrelace):
    n, x0, x1, r = galets
    yg = -(epais + crampon) - r
    xs = [x0 + (x1 - x0) * i / max(1, n - 1) for i in range(n)]
    cercles = [tuple(ar), tuple(av), (x0, yg, r), (x1, yg, r)] + [tuple(g) for g in guides]
    env = enveloppe(cercles)
    rl = []
    if rouleaux:
        k, u0, u1, rr = rouleaux
        for i in range(k):
            x = u0 + (u1 - u0) * i / max(1, k - 1)
            haut = [a[1] + (b[1] - a[1]) * (x - a[0]) / ((b[0] - a[0]) or 1) for a, b in zip(env, env[1:] + env[:1]) if min(a[0], b[0]) <= x <= max(a[0], b[0])]
            rl.append((x, min(haut) + rr, rr))
    appuis = [ar[0], av[0]] + [g[0] for g in rl]
    ce = Ceinture(env, appuis, fleche)
    m = max(8, round(ce.long / pas))
    q = ce.long / m
    ext, inte = [], []
    for i in range(m):
        s = i * q
        ext += [ce.pt(s + q * u, h) for u, h in ((.04, epais * .8), (.08, epais), (.18, epais), (.20, epais + crampon), (.44, epais + crampon), (.46, epais), (.92, epais), (.96, epais * .8))]
        inte += [ce.pt(s + q * u) for u in (0, .5)]
    joints = "".join(poly([ce.pt(i * q), ce.pt(i * q, epais * .85)], False) for i in range(m))
    axes = "".join(cercle(*ce.pt(i * q, epais * .45), epais * .17) for i in range(m))
    dents = "".join(poly([ce.pt(s + q * .3), ce.pt(s + q * .4, -epais * .6), ce.pt(s + q * .6, -epais * .6), ce.pt(s + q * .7)]) for s in (i * q for i in range(m)))
    o = [["n", poly(inte), fond]] if fond else []
    o += [["+n", dents, "chenille"], ["p", poly(ext) + poly(inte), "chenille"], ["+l", joints], ["+n", axes, "sombre"]]
    o += [z for x, y, rr in rl for z in ([["p", cercle(x, y, rr), gomme], ["p", cercle(x, y, rr * .7), couleur], ["p", cercle(x, y, rr * .28), "clair"]])]
    for rouepos, (x, y, rr) in (("ar", ar), ("av", av)):
        o += (_barbotin if moteur == rouepos else _poulie)(x, y, rr, couleur)
    if entrelace:
        ordre = xs[1::2] + xs[::2]
    else:
        ordre = xs
    for x in ordre:
        o += _galet(galet, x, yg, r, couleur, gomme)
    return o


TRAIN = dict(ar=([400, -650, 280], "roue arrière [x, y du centre, rayon]"), av=([4600, -650, 280], "roue avant [x, y, rayon]"), galets=([5, 1000, 4000, 380], "[nombre, x du premier, x du dernier, rayon]"),
             rouleaux=(None, "rouleaux porteurs [nombre, x premier, x dernier, rayon]"), guides=([], "autres points de passage [[x, y, rayon]]"), moteur=("ar", "côté du barbotin (roue motrice) : ar ou av"),
             galet=("ajoure", "ajoure, acier, rayons, double, embouti"), fleche=(60, "détente du brin supérieur"), pas=(150, "pas des patins"), epais=(55, "épaisseur"), crampon=(22, "relief des crampons"),
             couleur=("caisse", "roues"), gomme=("caoutchouc", "bandage"), fond=("ombre", "ombre derrière les roues, null pour aucune"), entrelace=(False, "galets sur deux rangs qui se recouvrent"))


piece("train.barbotin", "Barbotin seul", "Accroche : moyeu. Roue dentée motrice, pour la redessiner devant une coupe.", "roue motrice chenille", "1916-", r=(300, "rayon"), couleur=("caisse", "disque"))(lambda r, couleur: _barbotin(0, 0, r, couleur))
piece("train.poulie", "Poulie de tension seule", "Accroche : moyeu.", "chenille", "1916-", r=(270, "rayon"), couleur=("caisse", "disque"))(lambda r, couleur: _poulie(0, 0, r, couleur))


def _avec(**k):
    return {**TRAIN, **{c: (v, TRAIN[c][1]) for c, v in k.items()}}


MOTS = "chenille char blinde roulement"
piece("train.chenille.grands-galets", "Train à grands galets", "Accroche : sol, x = 0 du véhicule. Le brin supérieur repose sur les galets, sans rouleaux.", MOTS + " vitesse", "1930-1960", **_avec(fleche=70))(_train)
piece("train.chenille.rouleaux", "Train à petits galets et rouleaux", "Accroche : sol. Petits galets, brin supérieur porté par des rouleaux.", MOTS + " leger moyen", "1925-1955",
      **_avec(galets=[6, 1000, 4000, 230], rouleaux=[3, 1400, 3600, 90], galet="embouti", moteur="av", fleche=45, pas=110, epais=42, crampon=16))(_train)
piece("train.chenille.entrelace", "Train à galets entrelacés", "Accroche : sol. Grandes roues sur deux rangs qui se recouvrent.", MOTS + " lourd", "1938-1950", **_avec(galets=[8, 900, 4100, 400], galet="embouti", moteur="av", entrelace=True, fleche=50))(_train)
piece("train.chenille.moderne", "Train moderne à barres de torsion", "Accroche : sol. Galets doubles caoutchoutés, rouleaux, patins à tampons.", MOTS + " principal combat mbt vci", "1960-",
      **_avec(galets=[7, 1100, 5300, 330], rouleaux=[3, 1600, 4800, 80], galet="double", fleche=35, pas=155, epais=60, crampon=10))(_train)
piece("train.chenille.enveloppant", "Chenille enveloppante", "Accroche : sol. Chenille faisant tout le tour de la caisse ; régler son tracé avec « guides ».", MOTS + " losange tranchee 1917", "1916-1935",
      **_avec(galets=[2, 2200, 4200, 120], fond=None, galet="acier", fleche=0, pas=200, epais=50, crampon=26))(_train)


# ================================================================ bouches à feu
def _tube(L, d0, d1, col, manchon=0):
    """Tube tronconique le long de x, éventuel manchon de renfort à la base."""
    o = [["p", poly([(0, -d0 / 2), (L, -d1 / 2), (L, d1 / 2), (0, d0 / 2)]), col]]
    if manchon:
        e = d0 * .13
        o.append(["p", poly([(0, -d0 / 2 - e), (manchon, -d0 / 2 - e * .6), (manchon, d0 / 2 + e * .6), (0, d0 / 2 + e)]), col])
    return o


def _bouche(x, d):
    return ["n", rect(x - 6, -d * .5, 10, d), "sombre"]


BASE = dict(longueur=(3000, "de l'accroche à la bouche"), calibre=(75, "calibre en mm"), couleur=("caisse", "peinture"), site=(0, "angle vers le haut, en degrés"))


@piece("canon.char.lisse", "Canon simple", "Accroche : sortie du masque. Tube conique nu, léger bourrelet de bouche.", "char tourelle tube", "1916-1945", **BASE, manchon=(0, "longueur du manchon de base"))
def _(longueur, calibre, couleur, site, manchon):
    d = calibre
    return _tube(longueur, d * 2, d * 1.5, couleur, manchon) + [["p", rect(longueur - d * .9, -d * .88, d * .9, d * 1.76, 6), couleur]]


@piece("canon.char.frein", "Canon à frein de bouche", "Accroche : sortie du masque. Frein à deux chambres qui dévie les gaz et réduit le recul.", "char tourelle antichar long chasseur", "1941-", **BASE, manchon=(0, "longueur du manchon de base"))
def _(longueur, calibre, couleur, site, manchon):
    d, L = calibre, longueur
    a = L - d * 4.6
    o = _tube(a + d * .3, d * 2.05, d * 1.5, couleur, manchon)
    o += [["p", poly([(a, -d * .85), (a + d * .5, -d * 1.02), (a + d * .5, d * 1.02), (a, d * .85)]), couleur]]
    o += [["p", rect(a + d * .5, -d * .78, d * 4, d * 1.56), ["ton", couleur, .8]]]
    for u in (.95, 2.75):
        o.append(["n", rect(a + d * u, -d * .55, d * 1.05, d * 1.1, d * .2), "sombre"])
    for u in (2.1, 3.9):
        o.append(["p", poly([(a + d * u, -d * 1.05), (a + d * (u + .55), -d * 1.18), (a + d * (u + .55), d * 1.18), (a + d * u, d * 1.05)]), couleur])
    return o


@piece("canon.char.moderne", "Canon à évacuateur et manchon thermique", "Accroche : sortie du masque. L'évacuateur (renflement) chasse les fumées, le manchon évite que le soleil déforme le tube.", "char combat principal mbt lisse 120 125", "1955-",
       **BASE, evacuateur=(.55, "position de l'évacuateur, de 0 à 1"), sangles=(6, "colliers du manchon"))
def _(longueur, calibre, couleur, site, evacuateur, sangles):
    d, L = calibre, longueur
    e = L * evacuateur
    o = _tube(L, d * 1.75, d * 1.42, couleur)
    o += [["p", rect(L * i / (sangles + 1) - d * .14, -d * .93 + i * d * .02, d * .28, d * 1.86 - i * d * .04), couleur] for i in range(1, sangles + 1) if abs(L * i / (sangles + 1) - e) > d * 3]
    o += [["p", arrondi([(e - d * 2.6, -d * .85), (e - d * 1.9, -d * 1.25), (e + d * 1.9, -d * 1.25), (e + d * 2.6, -d * .85), (e + d * 2.6, d * .85), (e + d * 1.9, d * 1.25), (e - d * 1.9, d * 1.25), (e - d * 2.6, d * .85)], d * .3), couleur]]
    o += [["p", rect(L - d * .7, -d * .85, d * .7, d * 1.7, 8), couleur], ["p", rect(L - d * .55, -d * 1.12, d * .4, d * .32), couleur]]
    return o


@piece("canon.automatique.petit-calibre", "Canon automatique de 20 à 40 mm", "Accroche : sortie du masque. Tube fin, manchon de base, cache-flammes ajouré.", "vci automitrailleuse tourelle rafale 25 30", "1935-", **{**BASE, "longueur": (2100, "de l'accroche à la bouche"), "calibre": (30, "calibre en mm")})
def _(longueur, calibre, couleur, site):
    d, L = calibre, longueur
    return _tube(L - d * 6, d * 2.7, d * 2, couleur) + [
        ["p", rect(0, -d * 2, L * .3, d * 4, 10), couleur], ["+l", "".join(f"M{f(L * .04 * i)},{f(-d * 1.4)}V{f(d * 1.4)}" for i in range(1, 7))],
        ["p", rect(L * .3, -d * 1.6, d * 2, d * 3.2), ["ton", couleur, .85]],
        ["p", rect(L - d * 7, -d * 1.5, d * 7, d * 3, 8), "metal"], ["n", "".join(rect(L - d * (6.2 - 2 * i), -d * .7, d * 1.2, d * 1.4, 8) for i in range(3)), "sombre"]]


@piece("canon.bouche.bronze", "Bouche à feu lisse en bronze", "Accroche : tourillons (axes de pointage). Moulures, bouton de culasse, lumière.", "artillerie campagne 19e siecle napoleonien chargement bouche obusier", "1700-1870",
       longueur=(2000, "longueur totale"), calibre=(120, "calibre en mm"), couleur=("bronze", "bronze ou fonte"), site=(0, "angle vers le haut"), anses=(True, "anses de levage"), dessus=(False, "true : tube vu de dessus, lumière au milieu, tourillons sur les côtés"))
def _(longueur, calibre, couleur, site, anses, dessus):
    d = calibre
    L = longueur
    a, b = -L * .42, L * .58 - d * .1          # culasse, bouche
    r0, r1 = d * 1.28, d * .84
    m = a + L * .30
    haut = [(a, -r0), (m, -r0 * .93), (m, -r0 * .86), (a + L * .46, -r0 * .82), (a + L * .46, -r0 * .77), (b - d * 1.1, -r1), (b - d * .35, -r1 * 1.34), (b, -r1 * 1.28)]
    o = [["p", cercle(a - d * .95, 0, d * .38), couleur], ["p", rect(a - d * .7, -d * .24, d * .5, d * .48), couleur],
         ["p", poly([(a - d * .3, -r0 * .55), (a, -r0), (a, r0), (a - d * .3, r0 * .55)]), couleur]]
    if dessus:
        o.append(["p", rect(-d * .5, -d * 2.1, d, d * 4.2, d * .12), couleur])
    if anses:
        for u in (.0,):
            o.append(["t", f"M{f(-L * .07)},{f(-r0 * .7)}C{f(-L * .06)},{f(-r0 * 1.42)} {f(L * .06)},{f(-r0 * 1.42)} {f(L * .07)},{f(-r0 * .7)}", d * .24, couleur])
    o.append(["p", poly(haut + [(x, -y) for x, y in haut[::-1]]), couleur])
    for x, r in ((a + d * .16, r0 * 1.06), (m, r0 * 1.0), (a + L * .46, r0 * .89), (b - d * 1.25, r1 * 1.07), (b - d * .08, r1 * 1.36)):
        o.append(["p", rect(x - d * .14, -r, d * .28, 2 * r, d * .08), couleur])
    if dessus:
        return o + [["n", cercle(a + d * .75, 0, d * .1), "sombre"]]
    o += [["+l", f"M{f(m + 40)},{f(-r0 * .4)}H{f(a + L * .44)}"], ["+n", cercle(a + d * .75, -r0 * .82, d * .1), "sombre"],
          ["p", cercle(0, d * .12, d * .5), couleur], ["+l", cercle(0, d * .12, d * .34)]]
    return o


@piece("mitrailleuse.char", "Mitrailleuse de caisse ou coaxiale", "Accroche : rotule. Court tube sortant du blindage.", "char coaxiale caisse", "1916-", longueur=(420, "longueur visible"), rotule=(110, "rayon de la rotule, 0 pour aucune"), couleur=("caisse", "rotule"), site=(0, "angle"))
def _(longueur, rotule, couleur, site):
    o = [["p", rect(0, -26, longueur * .6, 52, 6), "metal"], ["p", rect(longueur * .55, -13, longueur * .45, 26), "metal"], ["+n", "".join(cercle(longueur * (.12 + .1 * i), 0, 9) for i in range(5)), "sombre"]]
    return o + ([["p", cercle(0, 0, rotule), couleur], ["+l", cercle(0, 0, rotule * .7)]] if rotule else [])


@piece("mitrailleuse.affut-toit", "Mitrailleuse lourde de toit", "Accroche : pied de l'affût. Arme, boîte à munitions et support.", "12,7 tourelleau commandant antiaerienne", "1935-", site=(0, "angle"), longueur=(1500, "longueur de l'arme"))
def _(site, longueur):
    L = longueur
    return [["p", poly([(-45, 0), (45, 0), (25, -230), (-25, -230)]), "metal"], ["p", rect(-L * .3, -330, L * .42, 110, 8), "metal"], ["p", rect(L * .12, -312, L * .2, 66, 6), "metal"], ["p", rect(L * .32, -294, L * .38, 30), "metal"], ["p", rect(L * .66, -300, 70, 42, 6), "metal"],
            ["p", rect(-L * .36, -310, L * .08, 24), "metal"], ["p", rect(-L * .37, -350, 36, 100, 8), "poly"], ["p", rect(-90, -250, 190, 150, 8), "kaki_fonce"], ["+l", "M-70,-222H80"], ["+n", "".join(cercle(L * (.15 + .035 * i), -279, 10) for i in range(5)), "sombre"], ["+p", rect(L * .64, -350, 14, 60), "metal"]]


@piece("missile.rampe.double", "Rampe de missiles antichars", "Accroche : fixation arrière. Deux tubes superposés.", "vci antichar lanceur tourelle", "1965-", longueur=(1250, "longueur"), couleur=("caisse", "peinture"), site=(0, "angle"), tubes=(2, "nombre de tubes visibles"))
def _(longueur, couleur, site, tubes):
    L = longueur
    o = []
    for i in range(tubes):
        y = -190 * i
        o += [["p", rect(0, y - 90, L, 180, 14), couleur], ["p", rect(L - 90, y - 100, 90, 200, 10), couleur], ["p", rect(0, y - 100, 70, 200, 10), couleur], ["+l", f"M{f(L * .33)},{y - 88}V{y + 88}M{f(L * .62)},{y - 88}V{y + 88}"]]
    return o


# ================================================================ équipements
@piece("equipement.phare", "Phare", "Accroche : centre de la fixation arrière, éclaire vers l'avant.", "feu eclairage lampe", "1905-", r=(95, "rayon"), couleur=("caisse", "corps"))
def _(r, couleur):
    return [["p", arrondi([(0, -r * .55), (r * .9, -r), (r * .9, r), (0, r * .55)], r * .2), couleur], ["p", rect(r * .9, -r * 1.05, r * .28, r * 2.1, 6), "verre"]]


@piece("equipement.phare-protege", "Phare sous grille", "Accroche : bas de la grille.", "feu eclairage arceau", "1940-", r=(85, "rayon"), couleur=("caisse", "corps"))
def _(r, couleur):
    return [["p", arrondi([(20, -r * 1.7), (r, -r * 2.1), (r, -r * .3), (20, -r * .6)], 12), couleur], ["p", rect(r, -r * 2.15, 24, r * 1.9, 5), "verre"], ["t", f"M-10,0V{f(-r * 2.6)}L{f(r * 1.7)},{f(-r * 2.4)}L{f(r * 1.9)},0", 16, couleur], ["t", f"M-10,{f(-r * 1.3)}H{f(r * 1.8)}", 12, couleur]]


@piece("equipement.antenne", "Antenne radio", "Accroche : pied. Brin souple qui penche vers l'arrière.", "radio fouet", "1930-", h=(1500, "hauteur"))
def _(h):
    return [["l", f"M0,-60Q-8,{f(-h * .6)} {f(-h * .1)},{f(-h)}", 11, "sombre"], ["p", rect(-32, -110, 64, 110, 10), "metal"]]


@piece("equipement.crochet", "Crochet de remorquage", "Accroche : plaque, crochet vers l'avant (miroir pour l'arrière).", "remorque attache", "1900-", couleur=("metal", "acier"))
def _(couleur):
    return [["p", rect(-10, -90, 40, 180, 6), couleur], ["t", "M30,-20H100C170,-20 170,75 100,75H78", 38, couleur]]


@piece("equipement.manille", "Manille", "Accroche : œil de levage. Anneau de remorquage en U.", "remorque attache levage", "1930-", couleur=("metal", "acier"))
def _(couleur):
    return [["t", "M0,0C-10,130 110,130 100,0", 30, couleur], ["p", rect(-30, -26, 160, 48, 10), couleur]]


@piece("equipement.outils", "Pelle de bord", "Accroche : gauche. Pelle sanglée à plat contre la caisse.", "pelle pioche masse", "1914-", longueur=(1250, "longueur"))
def _(longueur):
    L = longueur
    return [["p", rect(L * .24, -22, L * .72, 34, 12), "bois"], ["p", arrondi([(0, -75), (L * .2, -85), (L * .26, -30), (L * .26, 20), (L * .2, 75), (0, 65)], 30), "metal"], ["+l", f"M{f(L * .05)},-5H{f(L * .24)}"],
            ["p", rect(L * .42, -44, 40, 78, 4), "sombre"], ["p", rect(L * .8, -44, 40, 78, 4), "sombre"]]


@piece("equipement.cable", "Câble de remorquage", "Accroche : gauche. Câble d'acier avec boucles.", "remorque filin", "1930-", longueur=(2400, "longueur"), fleche=(60, "creux"))
def _(longueur, fleche):
    L = longueur
    return [["t", f"M60,0Q{f(L / 2)},{f(fleche * 2)} {f(L - 60)},0", 30, "metal"], ["p", anneau(20, 0, 62, 30), "metal"], ["p", anneau(L - 20, 0, 62, 30), "metal"], ["+l", "".join(f"M{f(x)},{f(fleche * 4 * t * (1 - t) - 12)}L{f(x + 22)},{f(fleche * 4 * t * (1 - t) + 12)}" for x, t in ((60 + (L - 120) * i / 40, i / 40) for i in range(2, 40)))]]


@piece("equipement.jerrican", "Jerrican", "Accroche : bas gauche. Bidon de 20 litres.", "bidon carburant eau essence", "1937-", couleur=("kaki_fonce", "peinture"))
def _(couleur):
    return [["p", arrondi([(0, 0), (0, -400), (60, -455), (345, -455), (345, 0)], 34), couleur], ["l", "M60,-60L285,-360M285,-60L60,-360"], ["t", "M120,-450V-492H270V-450", 20, couleur], ["p", rect(20, -500, 70, 56, 10), "metal"]]


@piece("equipement.coffre", "Coffre de rangement", "Accroche : bas gauche. Couvercle, deux fermoirs.", "caisse boite rangement", "1925-", w=(900, "largeur"), h=(320, "hauteur"), couleur=("caisse", "peinture"))
def _(w, h, couleur):
    return [["p", rect(0, -h, w, h, 14), couleur, {"l": f"M8,{f(-h * .74)}H{f(w - 8)}"}], *[["+p", rect(w * u - 22, -h * .84, 44, h * .26, 5), "metal"] for u in (.22, .78)]]


@piece("equipement.rouleau", "Rouleau de bâche", "Accroche : milieu du bas. Toile roulée et sanglée, vue de bout ou de côté.", "bache toile paquetage couverture", "1900-", w=(800, "longueur, ou 0 pour la vue de bout"), r=(110, "rayon"), couleur=("toile", "toile"))
def _(w, r, couleur):
    if not w:
        return [["p", cercle(0, -r, r), couleur], ["+l", cercle(0, -r, r * .66) + cercle(0, -r, r * .33)]]
    return [["p", arrondi([(-w / 2, -2 * r), (w / 2, -2 * r), (w / 2, 0), (-w / 2, 0)], r * .6), couleur], ["+l", f"M{f(-w * .45)},{f(-r * .7)}H{f(w * .1)}M{f(-w * .1)},{f(-r * 1.3)}H{f(w * .44)}"], *[["n", rect(w * u - 18, -2 * r, 36, 2 * r, 4), "cuir"] for u in (-.28, .28)]]


@piece("equipement.echappement", "Pot d'échappement", "Accroche : bout avant. Silencieux horizontal, sortie vers l'arrière.", "moteur silencieux", "1910-", longueur=(900, "longueur"), r=(90, "rayon"), couleur=("rouille", "tôle"))
def _(longueur, r, couleur):
    L = longueur
    return [["t", f"M{f(-L + 30)},0H{f(-L - 200)}Q{f(-L - 270)},0 {f(-L - 290)},60", r * .75, couleur], ["p", rect(-L, -r, L, 2 * r, r * .5), couleur], ["+l", f"M{f(-L * .8)},{f(-r)}V{f(r)}M{f(-L * .2)},{f(-r)}V{f(r)}"], ["t", f"M-20,0H160", r * .7, couleur]]


@piece("equipement.fumigenes", "Lance-pots fumigènes", "Accroche : bas de la platine. Tubes orientés vers le haut et l'avant.", "fumee grenade tourelle", "1942-", n=(4, "nombre de tubes"), couleur=("caisse", "peinture"))
def _(n, couleur):
    o = [["p", rect(-30, -90, n * 105 + 40, 110, 10), couleur]]
    for i in range(n):
        o += [["p", poly([(i * 105, -40), (i * 105 + 75, -20), (i * 105 + 165, -235), (i * 105 + 85, -265)]), "sombre"], ["p", poly([(i * 105 + 78, -250), (i * 105 + 172, -218), (i * 105 + 160, -185), (i * 105 + 66, -218)]), "metal"]]
    return o


@piece("equipement.periscope", "Épiscope", "Accroche : base. Bloc de vision à miroirs, vitre vers l'avant.", "vision optique periscope", "1938-", couleur=("caisse", "capot"), w=(150, "largeur"))
def _(couleur, w):
    return [["p", poly([(0, 0), (0, -70), (w * .5, -115), (w, -115), (w, 0)]), couleur], ["n", rect(w - 34, -98, 34, 62), "verre"]]


@piece("equipement.viseur", "Viseur stabilisé", "Accroche : base. Tête d'observation blindée avec vitre, jour et nuit.", "optique thermique tireur commandant", "1975-", w=(420, "largeur"), h=(330, "hauteur"), couleur=("caisse", "capot"))
def _(w, h, couleur):
    return [["p", arrondi([(0, 0), (30, -h), (w - 40, -h), (w, -h * .8), (w, 0)], 24), couleur], ["n", arrondi([(w * .56, -h * .82), (w - 26, -h * .74), (w - 26, -h * .28), (w * .56, -h * .28)], 12), "verre"], ["+l", f"M{f(w * .14)},{f(-h * .5)}H{f(w * .46)}"]]


@piece("equipement.tourelleau", "Tourelleau de commandant", "Accroche : milieu de la base. Fentes de vision, trappe.", "coupole capot vision", "1935-", w=(760, "largeur"), h=(260, "hauteur"), couleur=("caisse", "peinture"), fentes=(3, "fentes visibles"))
def _(w, h, couleur, fentes):
    q = w / 2
    o = [["p", arrondi([(-q * .82, -h), (q * .82, -h), (q * .8, -h - 55), (-q * .8, -h - 55)], 16), couleur], ["p", poly([(-q, 0), (-q * .9, -h), (q * .9, -h), (q, 0)]), couleur]]
    pas = 1.5 * w / 2 / max(1, fentes)
    for i in range(fentes):
        x = -q * .75 + pas * (i + .5)
        o.append(["n", rect(x - pas * .32, -h * .68, pas * .64, h * .28, 10), "verre"])
    return o


@piece("equipement.trappe", "Trappe ouverte ou fermée", "Accroche : charnière au ras du toit.", "ecoutille panneau", "1916-", w=(560, "longueur"), ouverte=(False, "true : relevée à la verticale"), couleur=("caisse", "peinture"))
def _(w, ouverte, couleur):
    return [["p", rect(-30, -w, 60, w, 12), couleur], ["p", cercle(0, 0, 34), "metal"]] if ouverte else [["p", arrondi([(0, 0), (20, -58), (w - 20, -58), (w, 0)], 14), couleur], ["+p", rect(w * .4, -92, w * .2, 36, 8), "metal"]]


@piece("equipement.marchepied", "Marchepied à barreaux", "Accroche : haut gauche. Échelle courte.", "echelle echelon cabine", "1915-", w=(360, "largeur"), n=(2, "barreaux"), pas=(230, "écart"), couleur=("metal", "acier"))
def _(w, n, pas, couleur):
    return [["t", f"M0,0V{n * pas}H{w}V0", 26, couleur], *[["t", f"M0,{i * pas}H{w}", 24, couleur] for i in range(1, n)]]


@piece("equipement.main-courante", "Main courante", "Accroche : gauche. Barre de maintien soudée.", "poignee barre infanterie", "1935-", w=(600, "longueur"), h=(70, "saillie"), couleur=("caisse", "peinture"))
def _(w, h, couleur):
    return [["t", f"M0,{h}V0H{w}V{h}", 24, couleur]]


@piece("equipement.grille", "Grille d'aération", "Accroche : coin haut gauche. Volets du moteur.", "volet moteur radiateur persienne", "1916-", w=(700, "largeur"), h=(320, "hauteur"), n=(7, "lames"), couleur=("caisse", "peinture"))
def _(w, h, n, couleur):
    return [["p", rect(0, 0, w, h, 10), couleur], ["n", "".join(rect(35, 28 + i * (h - 56) / n, w - 70, (h - 56) / n * .55, 4) for i in range(n)), "sombre"]]


@piece("equipement.bache", "Bâche à arceaux", "Accroche : bas gauche du plateau. Toile tendue sur arceaux.", "camion toile capote ridelle", "1910-", w=(3200, "longueur"), h=(1500, "hauteur"), arceaux=(5, "nombre d'arceaux"), couleur=("toile", "toile"))
def _(w, h, arceaux, couleur):
    d = f"M0,0L20,{f(-h + 60)}Q24,{f(-h)} 90,{f(-h)}"
    q = (w - 180) / max(1, arceaux - 1)
    for i in range(arceaux - 1):
        x = 90 + i * q
        d += f"Q{f(x + q / 2)},{f(-h + 45)} {f(x + q)},{f(-h)}"
    d += f"Q{f(w - 24)},{f(-h)} {f(w - 20)},{f(-h + 60)}L{f(w)},0Z"
    plis = "".join(f"M{f(90 + i * q)},{f(-h + 10)}V-20" for i in range(arceaux))
    fins = "".join(f"M{f(90 + (i + .5) * q)},{f(-h + 50)}Q{f(90 + (i + .5) * q + 40)},{f(-h * .5)} {f(90 + (i + .5) * q)},{f(-h * .16)}" for i in range(arceaux - 1))
    cordes = "".join(f"M{f(60 + i * 200)},-10L{f(160 + i * 200)},-120L{f(260 + i * 200)},-10" for i in range(int((w - 260) / 200)))
    return [["p", d, couleur, {"l": plis, "+l": fins}], ["+l", cordes, 9, "creme"]]


@piece("equipement.ridelle", "Plateau à ridelles", "Accroche : bas gauche. Côté de plateau en planches ou en tôle nervurée.", "camion benne plateau planche", "1910-", w=(3200, "longueur"), h=(520, "hauteur"), planches=(3, "planches ; 0 pour de la tôle nervurée"), couleur=("caisse", "peinture"))
def _(w, h, planches, couleur):
    n = max(3, round(w / 620))
    l = "".join(f"M4,{f(-h * i / planches)}H{f(w - 4)}" for i in range(1, planches))
    if not planches:
        l = "".join(f"M{f(w * (i + .25) / n)},{f(-h + 60)}V-60M{f(w * (i + .75) / n)},{f(-h + 60)}V-60" for i in range(n))
    return [["p", rect(0, -h, w, h), couleur, {"l": l}], *[["p", rect(w * i / n - (0 if not i else 60 if i == n else 30), -h - 14, 60, h + 40, 4), couleur] for i in range(n + 1)], boulons([(w * i / n + (30 if not i else -30 if i == n else 0), -h * q) for i in range(n + 1) for q in (.2, .8)], 11)]


@piece("equipement.citerne", "Citerne", "Accroche : bas gauche. Réservoir cylindrique couché, trou d'homme, passerelle.", "camion carburant eau essence logistique", "1920-", w=(3300, "longueur"), h=(1350, "hauteur"), couleur=("caisse", "peinture"))
def _(w, h, couleur):
    return [["p", rect(w * .42, -h - 150, 460, 170, 20), couleur], ["p", rect(w * .4, -h - 185, 590, 46, 10), couleur], ["t", f"M{f(w * .1)},{f(-h + 10)}V{f(-h - 210)}H{f(w * .9)}V{f(-h + 10)}", 24, "metal"],
            ["p", arrondi([(0, 0), (0, -h), (w, -h), (w, 0)], h * .3), couleur, {"l": f"M{f(w * .33)},{f(-h)}V0M{f(w * .67)},{f(-h)}V0"}], ["+l", f"M{f(h * .2)},{f(-h * .5)}H{f(w - h * .2)}"],
            ["p", rect(w * .04, -h * .28, w * .14, h * .2, 10), "metal"], ["+n", cercle(w * .08, -h * .18, 45) + cercle(w * .14, -h * .18, 45), "sombre"]]


@piece("equipement.blocs-reactifs", "Blindage réactif en briques", "Accroche : coin haut gauche. Rangées de blocs qui détruisent les charges creuses.", "era surblindage brique tuile", "1980-", nx=(6, "colonnes"), ny=(2, "rangées"), w=(300, "largeur d'un bloc"), h=(230, "hauteur"), couleur=("caisse", "peinture"))
def _(nx, ny, w, h, couleur):
    return [["p", rect(i * w, j * h, w - 14, h - 14, 14), couleur] for j in range(ny) for i in range(nx)] + [boulons([(i * w + u * w, j * h + h * .5) for j in range(ny) for i in range(nx) for u in (.16, .8)], 12)]


@piece("equipement.grille-antiroquette", "Grille anti-roquettes", "Accroche : coin haut gauche. Barreaux espacés devant la caisse.", "cage slat rpg surblindage", "2000-", w=(1500, "largeur"), h=(700, "hauteur"), n=(9, "barreaux"), couleur=("caisse", "peinture"))
def _(w, h, n, couleur):
    return [["t", f"M{f(w * u)},0V{h}", 30, couleur] for u in (0, .33, .67, 1)] + [["t", f"M0,{f(h * i / (n - 1))}H{w}", 24, couleur] for i in range(n)]


@piece("detail.rivets", "Ligne de rivets ou de boulons", "Accroche : 0,0 du véhicule. Suit une ligne de points à intervalle régulier.", "boulon assemblage tole", "1850-1945", points=([[0, 0], [1000, 0]], "ligne suivie [[x, y], …]"), pas=(110, "écart"), r=(13, "rayon"), couleur=("caisse", "teinte"))
def _(points, pas, r, couleur):
    p = []
    for (a, b), (c, d) in zip(points, points[1:]):
        n = max(1, round(math.hypot(c - a, d - b) / pas))
        p += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n + 1)]
    return [["+n", "".join(cercle(x, y, r) for x, y in dict.fromkeys(p)), ["ton", couleur, 1.15]]]


@piece("detail.soudure", "Cordon de soudure", "Accroche : 0,0 du véhicule. Ligne d'assemblage de deux plaques.", "plaque assemblage", "1935-", points=([[0, 0], [1000, 0]], "ligne suivie"))
def _(points):
    return [["+l", poly(points, False)]]


# ================================================================ marquages
@piece("marquage.numero", "Numéro ou inscription", "Accroche : milieu de la base du texte.", "chiffre lettre immatriculation nom", "", texte=("12", "texte"), h=(320, "hauteur"), couleur=("marquage", "peinture"))
def _(texte, h, couleur):
    return [["marque", 0, 0, texte, h, couleur]]


@piece("marquage.insigne", "Insigne national", "Accroche : centre. Emblème du skill gm-drapeaux, sur fond facultatif.", "embleme cocarde nation etoile croix", "", embleme=("etoile", "nom d'emblème ou {type, chemin}"), r=(200, "rayon"), couleur=("marquage", "emblème"), fond=(None, "couleur du disque"))
def _(embleme, r, couleur, fond):
    return ([["n", cercle(0, 0, r * 1.25), fond]] if fond else []) + [["embleme", 0, 0, r, embleme, couleur]]


@piece("marquage.bandes", "Bandes de reconnaissance", "Accroche : coin haut gauche. Bandes verticales alternées.", "rayure identification", "", w=(300, "largeur"), h=(500, "hauteur"), couleurs=(["marquage", "rouge", "marquage"], "de gauche à droite"))
def _(w, h, couleurs):
    q = w / len(couleurs)
    return [["n", rect(i * q, 0, q, h), c] for i, c in enumerate(couleurs)]


# ================================================================ vue en coupe
def rentre(pts, ep):
    """Contour intérieur : chaque côté est reculé de son épaisseur (ep : une valeur, ou une par côté)."""
    n = len(pts)
    ep = ep if isinstance(ep, list) else [ep] * n
    if len(ep) != n:
        raise ValueError(f"epaisseurs : {len(ep)} valeurs pour {n} côtés")
    s = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) > 0 else -1
    dr = []
    for (a, b), (c, d), e in zip(pts, pts[1:] + pts[:1], ep):
        q = math.hypot(c - a, d - b) or 1
        u, v = (c - a) / q, (d - b) / q
        dr.append((a - v * e * s, b + u * e * s, u, v))
    out = []
    for i in range(n):
        (x0, y0, u0, v0), (x1, y1, u1, v1) = dr[i - 1], dr[i]
        k = u0 * v1 - v0 * u1
        t = ((x1 - x0) * v1 - (y1 - y0) * u1) / k if abs(k) > .02 else 0
        out.append((x0 + u0 * t, y0 + v0 * t) if abs(k) > .02 else (x1, y1))
    return out


@piece("coupe.blindage", "Caisse coupée", "Accroche : 0,0 du véhicule. Contour extérieur de la caisse et de la tourelle réunies ; les parois coupées sont pleines, l'intérieur est clair.", "coupe interieur paroi blindage", "",
       points=([[0, -400], [0, -1500], [3000, -1500], [3000, -400]], "contour extérieur [[x, y], …]"), epaisseurs=(60, "épaisseur dessinée, ou une valeur par côté"), couleur=("blindage", "paroi coupée"), fond=("interieur", "intérieur"))
def _(points, epaisseurs, couleur, fond):
    return [["p", poly(points), couleur], ["n", poly(rentre([tuple(p) for p in points], epaisseurs)), fond]]


@piece("interieur.siege", "Siège d'équipage", "Accroche : sous l'assise, au milieu. Regarde vers l'avant.", "equipage fauteuil conducteur tireur chef", "1916-", dossier=(True, "avec dossier"), pied=(250, "hauteur du pied ; négatif : siège suspendu, longueur de la tige"), couleur=("siege", "garniture"))
def _(dossier, pied, couleur):
    o = [["p", rect(-35, 0, 70, pied, 6), "metal"], ["p", rect(-150, pied - 40, 300, 40, 8), "metal"]] if pied > 0 else [["t", f"M-230,20V{f(pied)}", 44, "metal"], ["t", "M-230,10H-60", 40, "metal"]] if pied else []
    o += [["p", rect(-210, -30, 430, 50, 12), "metal"], ["p", arrondi([(-200, -120), (215, -130), (225, -30), (-205, -30)], 40), couleur]]
    return o + ([["p", arrondi([(-270, -640), (-190, -650), (-150, -110), (-215, -90)], 40), couleur]] if dossier else [])


def _obus(x, y, d, L, corps, pointe):
    """Cartouche debout, base en x, y."""
    r, h = d / 2, L * .62
    return [["p", poly([(x - r * 1.1, y), (x - r * 1.1, y - h * .82), (x - r * .92, y - h), (x + r * .92, y - h), (x + r * 1.1, y - h * .82), (x + r * 1.1, y)]), "laiton"], ["+l", f"M{f(x - r * 1.1)},{f(y - 22)}H{f(x + r * 1.1)}"],
            ["p", f"M{f(x - r * .88)},{f(y - h)}V{f(y - L * .8)}Q{f(x - r * .7)},{f(y - L * .93)} {f(x)},{f(y - L)}Q{f(x + r * .7)},{f(y - L * .93)} {f(x + r * .88)},{f(y - L * .8)}V{f(y - h)}Z", corps], ["n", rect(x - r * .88, y - L * .78, r * 1.76, L * .045), pointe]]


@piece("interieur.obus", "Rangée d'obus", "Accroche : base, à gauche. Cartouches debout ; angle -90 pour les coucher vers l'avant.", "munitions ratelier cartouche soute", "1890-", n=(6, "nombre visible"), calibre=(75, "calibre"), longueur=(650, "longueur d'une cartouche"), pas=(None, "écart ; par défaut 1,4 × calibre"), casier=(True, "rebord de casier"), corps=("munition", "couleur de l'obus"), pointe=("rouge", "bague de couleur"))
def _(n, calibre, longueur, pas, casier, corps, pointe):
    q = pas or calibre * 1.4
    o = [z for i in range(n) for z in _obus(q * (i + .5), 0, calibre, longueur, corps, pointe)]
    return o + ([["p", rect(-20, -longueur * .2, q * n + 40, longueur * .2 + 20, 8), "metal"]] if casier else [])


@piece("interieur.culasse", "Culasse et frein de recul", "Accroche : là où le tube entre dans le masque, sur l'axe. S'étend vers l'arrière.", "canon affut berceau recul", "1916-", calibre=(75, "calibre"), longueur=(900, "longueur intérieure"), site=(0, "angle vers le haut"), couleur=("affut", "peinture"))
def _(calibre, longueur, site, couleur):
    d, L = calibre, longueur
    return [["t", f"M{f(-L * .95)},{f(-d * 1.3)}H{f(-L * .45)}M{f(-L * .95)},{f(d * 1.3)}H{f(-L * .45)}M{f(-L * .95)},{f(-d * 1.3)}Q{f(-L * 1.12)},0 {f(-L * .95)},{f(d * 1.3)}", d * .28, "metal"],
            ["p", rect(-L * .5, -d * 1.05, L * .5, d * 2.1, 8), couleur], ["p", rect(-L * .5, d * 1.05, L * .52, d * .7, d * .3), "clair"], ["p", rect(-L * .72, -d * 1.5, L * .28, d * 3, 14), couleur],
            ["n", rect(-L * .66, -d * .62, L * .15, d * 1.24, 8), "clair"], ["p", cercle(-L * .16, 0, d * .75), couleur], ["+l", cercle(-L * .16, 0, d * .45)]]


@piece("interieur.moteur", "Moteur en ligne ou en V", "Accroche : bas gauche du bloc. Collecteur d'échappement rouge vers l'arrière.", "moteur diesel essence cylindre v12", "1916-", w=(1000, "longueur"), h=(820, "hauteur"), cylindres=(6, "cylindres visibles"), couleur=("moteur", "bloc"), collecteur=("chaud", "échappement"))
def _(w, h, cylindres, couleur, collecteur):
    q = w / cylindres
    o = [["p", arrondi([(w * .06, 0), (0, -h * .34), (w, -h * .34), (w * .94, 0)], 40), ["ton", couleur, .82]], ["p", rect(0, -h * .72, w, h * .4, 14), couleur]]
    o += [["p", rect(q * i + q * .1, -h * .9, q * .8, h * .22, 12), ["ton", couleur, 1.25]] for i in range(cylindres)] + [["p", rect(-15, -h, w + 30, h * .12, 22), ["ton", couleur, .8]]]
    o += [["t", f"M{f(q * (i + .5))},{f(-h * .62)}V{f(-h * .5)}", q * .3, collecteur] for i in range(cylindres)] + [["t", f"M{f(w - q * .3)},{f(-h * .48)}H-60", h * .1, collecteur]]
    return o + [boulons([(q * (i + .5), -h * .37) for i in range(cylindres)], 13), ["p", cercle(w * .8, -h * .17, h * .1), "metal"]]


@piece("interieur.ventilateur", "Volant et ventilateur", "Accroche : axe. Roue vue par la tranche.", "refroidissement embrayage volant", "1916-", r=(380, "rayon"), e=(110, "épaisseur"), couleur=("ventilateur", "roue"))
def _(r, e, couleur):
    return [["p", rect(-e / 2, -r, e, 2 * r, 20), couleur], ["+l", "".join(f"M{f(-e * .4)},{f(-r + r * .2 * i + 20)}L{f(e * .4)},{f(-r + r * .2 * i + 80)}" for i in range(10))], ["p", rect(-e * .8, -r * .22, e * 1.6, r * .44, 12), "metal"]]


@piece("interieur.boite", "Boîte de vitesses", "Accroche : centre. Carter nervuré.", "transmission differentiel pont", "1916-", w=(480, "longueur"), h=(520, "hauteur"), couleur=("transmission", "carter"))
def _(w, h, couleur):
    return [["p", arrondi([(-w * .5, -h * .36), (-w * .34, -h * .5), (w * .5, -h * .5), (w * .5, h * .5), (-w * .34, h * .5), (-w * .5, h * .36)], 24), couleur, {"l": "".join(f"M{f(w * u)},{f(-h * .5)}V{f(h * .5)}" for u in (-.2, 0, .2, .38)), "+l": f"M{f(-w * .5)},{f(-h * .18)}H{f(w * .5)}M{f(-w * .5)},{f(h * .18)}H{f(w * .5)}"}],
            boulons([(w * .45, h * v) for v in (-.42, -.2, .2, .42)], 12)]


@piece("interieur.arbre", "Arbre de transmission", "Accroche : extrémité gauche, sur l'axe. Tube et deux cardans.", "cardan transmission", "1916-", longueur=(2000, "longueur"), d=(90, "diamètre"), site=(0, "angle"))
def _(longueur, d, site):
    L = longueur
    return [["p", rect(0, -d / 2, L, d), "clair"], *[z for x in (d * .9, L - d * .9) for z in (["p", rect(x - d * .9, -d * .85, d * 1.8, d * 1.7, d * .5), "metal"], ["p", cercle(x, 0, d * .38), "clair"])]]


@piece("interieur.commandes", "Leviers et pédales", "Accroche : plancher, au pied des leviers.", "conduite conducteur levier direction pedale", "1916-", h=(560, "hauteur"))
def _(h):
    return [["t", f"M0,0L{f(-h * .22)},{f(-h)}", 30, "clair"], ["t", f"M90,0L{f(90 - h * .2)},{f(-h * .92)}", 30, "clair"], ["p", cercle(-h * .22, -h, 34), "poly"], ["p", cercle(90 - h * .2, -h * .92, 34), "poly"], ["p", rect(-70, -40, 240, 50, 8), "metal"],
            ["t", f"M330,0L{f(400)},{f(-h * .42)}", 28, "metal"], ["p", poly([(355, -h * .5), (400, -h * .53), (470, -h * .34), (425, -h * .31)]), "metal"]]


@piece("interieur.volant", "Volant de pointage", "Accroche : axe.", "tireur manivelle tourelle", "1916-", r=(110, "rayon"))
def _(r):
    return [["n", anneau(0, 0, r, r * .78), "clair"], ["l", f"M{f(-r * .8)},0H{f(r * .8)}M0,{f(-r * .8)}V{f(r * .8)}", 18, "clair"], ["p", cercle(0, 0, r * .25), "metal"], ["p", cercle(r * .6, -r * .6, 26), "poly"]]


@piece("interieur.radio", "Poste de radio", "Accroche : bas gauche.", "transmissions antenne", "1930-", w=(420, "largeur"), h=(280, "hauteur"))
def _(w, h):
    return [["p", rect(0, -h, w, h, 10), "poly"], ["n", rect(w * .08, -h * .88, w * .36, h * .3, 6), "verre"], ["+n", "".join(cercle(w * u, -h * .3, h * .1) for u in (.16, .38, .62, .84)), "clair"], ["+l", f"M{f(w * .54)},{f(-h * .84)}H{f(w * .92)}M{f(w * .54)},{f(-h * .72)}H{f(w * .92)}M{f(w * .54)},{f(-h * .6)}H{f(w * .92)}", 0, "clair"]]


@piece("interieur.reservoir", "Réservoir de carburant", "Accroche : bas gauche.", "essence gazole", "1916-", w=(600, "largeur"), h=(420, "hauteur"), couleur=("carburant", "tôle"))
def _(w, h, couleur):
    return [["p", rect(w * .62, -h - 45, w * .2, 60, 10), "metal"], ["p", rect(0, -h, w, h, 40), couleur, {"l": f"M{f(w * .33)},{f(-h)}V0M{f(w * .67)},{f(-h)}V0"}]]


@piece("interieur.radiateur", "Radiateur", "Accroche : bas gauche.", "refroidissement eau", "1916-", w=(160, "largeur"), h=(700, "hauteur"))
def _(w, h):
    n = max(4, int(h / 55))
    return [["p", rect(0, -h, w, h, 14), "metal"], ["l", "".join(f"M20,{f(-h + h * (i + 1) / (n + 1))}H{f(w - 20)}" for i in range(n)), 0]]


@piece("interieur.batterie", "Batteries", "Accroche : bas gauche.", "electricite accumulateur", "1920-", n=(2, "nombre"))
def _(n):
    return [z for i in range(n) for z in (["p", rect(i * 270, -210, 255, 210, 10), "poly"], ["p", rect(i * 270 + 35, -245, 45, 40, 5), "rouge"], ["p", rect(i * 270 + 175, -245, 45, 40, 5), "clair"])]


@piece("interieur.lunette", "Lunette de tir", "Accroche : oculaire, vers l'avant.", "tireur viseur optique", "1916-", longueur=(700, "longueur"), site=(0, "angle"))
def _(longueur, site):
    return [["p", rect(0, -26, longueur, 52, 8), "poly"], ["p", rect(-60, -42, 90, 84, 14), "sombre"], ["p", rect(longueur * .5, -36, 70, 72, 6), "metal"]]


# ================================================================ vues de face et de dessus
@piece("vue.face.chenille", "Chenille vue de face", "Vue de face. Accroche : sol, milieu de la chenille.", "avant largeur patin", "1916-", w=(500, "largeur"), h=(1000, "hauteur"), pas=(150, "pas des patins"))
def _(w, h, pas):
    n = max(3, round(h / (pas * .8)))
    y = [-h + h * i / n for i in range(n + 1)]
    return [["p", rect(-w / 2, -h, w, h, 60), "chenille"], ["l", "".join(f"M{f(-w / 2 + 12)},{f(v)}H{f(w / 2 - 12)}" for v in y[1:-1]), 0],
            ["+n", "".join(rect(s * w * .27 - w * .15, v + h / n * .22, w * .3, h / n * .5, 6) for v in y[:-1] for s in (-1, 1)), ["ton", "chenille", 1.15]]]


@piece("vue.dessus.chenille", "Chenille vue de dessus", "Vue de dessus. Accroche : extrémité arrière, milieu de la chenille.", "largeur patin", "1916-", longueur=(5000, "longueur"), w=(500, "largeur"), pas=(150, "pas des patins"))
def _(longueur, w, pas):
    n = round(longueur / pas)
    x = [longueur * i / n for i in range(n + 1)]
    return [["p", rect(0, -w / 2, longueur, w, 40), "chenille"], ["l", "".join(f"M{f(v)},{f(-w / 2 + 12)}V{f(w / 2 - 12)}" for v in x[1:-1]), 0]]


def _bande(L, w, n):
    """Bande de roulement d'un pneu : longueur selon x, crampons en chevrons."""
    q = L / n
    return "".join(poly([(q * (i + .15), s * w * .46), (q * (i + .5), s * w * .46), (q * (i + .8), s * w * .06), (q * (i + .45), s * w * .06)]) for i in range(n) for s in (-1, 1))


@piece("vue.face.pneu", "Pneu vu de face", "Vue de face. Accroche : sol, milieu du pneu.", "roue camion blinde avant", "1920-", r=(520, "rayon"), w=(300, "largeur"), caoutchouc=("caoutchouc", "gomme"))
def _(r, w, caoutchouc):
    return [["p", rect(-w / 2, -2 * r, w, 2 * r, w * .28), caoutchouc], ["+n", bouge(_bande(2 * r * .96, w, 9), lambda x, y: (y, x - 2 * r * .98)), ["ton", caoutchouc, 1.2]]]


@piece("vue.dessus.pneu", "Pneu vu de dessus", "Vue de dessus. Accroche : moyeu.", "roue camion blinde", "1920-", r=(520, "rayon"), w=(300, "largeur"), caoutchouc=("caoutchouc", "gomme"))
def _(r, w, caoutchouc):
    return [["p", rect(-r, -w / 2, 2 * r, w, w * .28), caoutchouc], ["+n", bouge(_bande(2 * r * .96, w, 9), lambda x, y: (x - r * .96, y)), ["ton", caoutchouc, 1.2]]]


@piece("vue.face.roue-bois", "Roue à rayons vue de face", "Vue de face. Accroche : sol, milieu de la jante. Le moyeu dépasse des deux côtés.", "canon affut artillerie", "1700-1930", r=(700, "rayon"), e=(90, "épaisseur de la jante"), moyeu=(400, "longueur du moyeu"), couleur=("bois", "bois"), fer=("fer", "cercle et moyeu"))
def _(r, e, moyeu, couleur, fer):
    m = moyeu / 2
    return [["p", poly([(-m, -r - 60), (-e * .7, -r - 110), (e * .7, -r - 110), (m, -r - 60), (m, -r + 60), (e * .7, -r + 110), (-e * .7, -r + 110), (-m, -r + 60)]), couleur], ["p", rect(m - 40, -r - 66, 40, 132, 8), fer], ["p", rect(-m, -r - 66, 40, 132, 8), fer],
            ["p", rect(-e / 2, -2 * r, e, 2 * r, 22), fer], ["+l", f"M{f(-e * .28)},{f(-2 * r + 30)}V-30M{f(e * .28)},{f(-2 * r + 30)}V-30"]]


@piece("vue.dessus.roue-bois", "Roue à rayons vue de dessus", "Vue de dessus. Accroche : moyeu.", "canon affut artillerie", "1700-1930", r=(700, "rayon"), e=(90, "épaisseur de la jante"), moyeu=(400, "longueur du moyeu"), couleur=("bois", "bois"), fer=("fer", "cercle et moyeu"))
def _(r, e, moyeu, couleur, fer):
    m = moyeu / 2
    return [["p", poly([(-60, -m), (-110, -e * .7), (-110, e * .7), (-60, m), (60, m), (110, e * .7), (110, -e * .7), (60, -m)]), couleur], ["p", rect(-66, m - 40, 132, 40, 8), fer], ["p", rect(-66, -m, 132, 40, 8), fer],
            ["p", rect(-r, -e / 2, 2 * r, e, 22), fer], ["+l", f"M{f(-r + 30)},{f(-e * .28)}H{f(r - 30)}M{f(-r + 30)},{f(e * .28)}H{f(r - 30)}"]]


@piece("vue.face.bouche", "Canon vu de face", "Vue de face. Accroche : centre de la bouche.", "tube ame mitrailleuse", "", calibre=(75, "calibre"), epaisseur=(.42, "épaisseur du tube, en part du calibre"), collerette=(0, "rayon du masque ou de la rotule derrière le tube"), frein=(False, "frein de bouche"), couleur=("caisse", "tube"))
def _(calibre, epaisseur, collerette, frein, couleur):
    d = calibre
    r = d * (.5 + epaisseur)
    o = [["p", cercle(0, 0, collerette), couleur]] if collerette else []
    o += [["p", rect(-r * 1.55, -r * .8, r * 3.1, r * 1.6, r * .3), couleur]] if frein else []
    return o + [["p", cercle(0, 0, r), couleur], ["n", cercle(0, 0, d / 2), "sombre"]]


@piece("vue.face.phare", "Phare vu de face", "Vue de face. Accroche : centre.", "feu eclairage", "1905-", r=(90, "rayon"), grille=(False, "grille de protection"), couleur=("caisse", "corps"))
def _(r, grille, couleur):
    o = [["p", cercle(0, 0, r), couleur], ["n", cercle(0, 0, r * .78), "verre"]]
    return o + ([["t", f"M{f(-r * 1.3)},{f(r * 1.2)}V{f(-r * 1.3)}H{f(r * 1.3)}V{f(r * 1.2)}M{f(-r * 1.3)},0H{f(r * 1.3)}M0,{f(-r * 1.3)}V{f(r * 1.2)}", 18, couleur]] if grille else [])


@piece("vue.dessus.tourelleau", "Tourelleau vu de dessus", "Vue de dessus. Accroche : centre.", "coupole chef episcope", "1935-", r=(350, "rayon"), episcopes=(6, "blocs de vision"), couleur=("caisse", "peinture"))
def _(r, episcopes, couleur):
    o = [["p", cercle(0, 0, r), couleur]]
    for i in range(episcopes):
        a = i * math.tau / episcopes
        c, s = math.cos(a), math.sin(a)
        o.append(["n", poly([(u * c - v * s, u * s + v * c) for u, v in ((r * .74, -r * .16), (r * .93, -r * .16), (r * .93, r * .16), (r * .74, r * .16))]), "verre"])
    return o + [["p", cercle(0, 0, r * .62), couleur], ["+l", f"M0,{f(-r * .6)}V{f(r * .6)}"], ["+p", rect(r * .12, -r * .1, r * .24, r * .2, 6), "metal"]]


@piece("vue.dessus.trappe", "Trappe vue de dessus", "Vue de dessus. Accroche : centre.", "ecoutille panneau", "1916-", r=(260, "rayon, ou demi-longueur"), h=(0, "demi-largeur : trappe rectangulaire ; 0 : ronde"), couleur=("caisse", "peinture"))
def _(r, h, couleur):
    o = [["p", rect(-r, -h, 2 * r, 2 * h, 40), couleur]] if h else [["p", cercle(0, 0, r), couleur], ["+l", cercle(0, 0, r * .84)]]
    b = h or r
    return o + [["p", rect(-r - 20, -b * .55, 60, b * .3, 8), "metal"], ["p", rect(-r - 20, b * .25, 60, b * .3, 8), "metal"], ["+p", rect(r * .3, -b * .12, r * .34, b * .24, 8), "metal"]]


@piece("vue.dessus.antenne", "Pied d'antenne vu de dessus", "Vue de dessus. Accroche : centre.", "radio", "1930-", r=(50, "rayon"))
def _(r):
    return [["p", cercle(0, 0, r), "metal"], ["n", cercle(0, 0, r * .3), "sombre"]]
