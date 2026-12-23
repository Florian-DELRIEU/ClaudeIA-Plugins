"""Coiffes. Axe x=0 ; bas de coiffe vers y=72 ; crâne ±37. Renvoie (svg_arrière, svg_avant, y_sommet)."""
from dessin.base import *
from dessin.drapeau import emblem, cocarde


def _insigne(ctx, o, x, y, r):
    s = ""
    if o("cocarde"):
        s += cocarde(ctx, o("cocarde"), x, y, r)
    if o("insigne"):
        s += emblem(ctx, o("insigne"), x, y, r * 1.35, 2)
    return s


def _plumet(ctx, o, x, y, defaut=None):
    p = o("plumet", defaut)
    if not p:
        return "", y
    p = p if isinstance(p, list) else [p, p]
    s = P(f"M{x-7},{y}C{x-13},{y-30} {x-9},{y-58} {x},{y-66}C{x+9},{y-58} {x+13},{y-30} {x+7},{y}Z", ctx.c(p[0]), D + .6)
    s += P(f"M{x-7},{y}C{x-10},{y-12} {x-11},{y-22} {x-11},{y-28}L{x},{y-23}L{x+11},{y-28}C{x+11},{y-22} {x+10},{y-12} {x+7},{y}Z", ctx.c(p[1]), D)
    return s, y - 66


def _visiere(ctx, c="noir", y=66, w=41, h=12):
    return P(f"M{-w},{y}C{-w+12},{y-5} {w-12},{y-5} {w},{y}C{w-6},{y+h} {-w+6},{y+h} {-w},{y}Z", ctx.c(c), D + .6)


def shako(ctx, o):
    c, g = o("couleur", "noir"), o("galon", "or")
    ev = o("evasement", 6)
    pl, top = _plumet(ctx, o, 0, 4)
    s = pl + P(f"M-42,68L{-42-ev},4C-20,-6 20,-6 {42+ev},4L42,68C20,60 -20,60 -42,68Z", ctx.c(c))
    s += P(f"M{-42-ev},4C-20,-6 20,-6 {42+ev},4L{41+ev},15C20,6 -20,6 {-41-ev},15Z", ctx.c(g), D)
    if o("cordon"):
        s += lis("M-45,24C-34,56 34,56 45,24", ctx.c(o("cordon")), 4) + P("M41,30L50,36L49,66L41,66Z", ctx.c(o("cordon")), D)
    if o("plaque"):
        s += emblem(ctx, o("plaque"), 0, 36, 19, 2)
    s += _visiere(ctx, o("visiere", "noir")) + _insigne(ctx, o, 0, 12, 9)
    return "", s, min(top, -4)


def bicorne(ctx, o):
    c = ctx.c(o("couleur", "noir"))
    x = o("galon")
    s = P("M-84,74C-66,66 -58,44 -46,20C-34,-4 34,-4 46,20C58,44 66,66 84,74C60,78 36,58 0,58C-36,58 -60,78 -84,74Z", c)
    if x:
        s += L("M-78,72C-62,64 -54,42 -43,22C-32,2 32,2 43,22C54,42 62,64 78,72", 3.4, ctx.c(x))
    s += O(-85, 73, 5, ctx.c(x or "argent")) + O(85, 73, 5, ctx.c(x or "argent"))
    pl, top = _plumet(ctx, o, 22, 20)
    if o("cocarde"):
        s += lis("M22,18L16,48", ctx.c(x or "or"), 3)
    return "", G(pl, "rotate(8 22 20)") + s + _insigne(ctx, o, 22, 22, 11), min(top, -2)


def tricorne(ctx, o):
    c, g = ctx.c(o("couleur", "noir")), o("galon", "blanc")
    s = P("M-34,40C-32,8 32,8 34,40Z", c) + P("M-78,40C-50,50 -22,30 0,24C22,30 50,50 78,40C68,60 40,74 0,74C-40,74 -68,60 -78,40Z", c)
    if g:
        s += L("M-73,43C-48,52 -22,35 0,29C22,35 48,52 73,43", 4, ctx.c(g))
    pl, top = _plumet(ctx, o, 38, 34)
    return "", G(pl, "rotate(14 38 34)") + s + _insigne(ctx, o, 34, 44, 9), min(top, 14)


def bonnet_poil(ctx, o):
    p = o("plumet")
    s = (P("M40,-20C62,-34 74,-6 64,22C60,38 50,44 46,36Z", ctx.c(p if not isinstance(p, list) else p[0]), D + .6)) if p else ""
    s += poil(0, 10, 48, 50, o("couleur", "noir"), ctx, 3, 34, .07)
    if o("plaque", True):
        s += P("M-33,68C-30,36 -16,30 0,28C16,30 30,36 33,68C14,60 -14,60 -33,68Z", ctx.c(o("couleur_plaque", "laiton")), D + .6)
        s += emblem(ctx, o("insigne", {"type": "eclat", "couleur": "or"}), 0, 46, 11, 1.6)
    if o("cordon"):
        s += lis("M-48,8C-20,24 24,24 48,0", ctx.c(o("cordon")), 4)
    return "", s, -40


def kepi(ctx, o):
    c = ctx.c(o("couleur", "bleu"))
    s = P("M-42,68L-36,18C-18,10 18,10 36,18L42,68C20,60 -20,60 -42,68Z", c)
    s += P("M-42,68L-40,46C-18,38 18,38 40,46L42,68C20,60 -20,60 -42,68Z", ctx.c(o("bandeau", o("couleur", "bleu"))), D)
    if o("galon"):
        g = ctx.c(o("galon"))
        s += L("M-40,46C-18,38 18,38 40,46M0,12V40", 3.4, g) + O(0, 16, 26, "none", 2.4, 4.5, g)
    pl, top = _plumet(ctx, o, 0, 14)
    s = pl + s + _visiere(ctx, o("visiere", "noir"))
    nu = P("M-44,50C-56,90 -56,130 -46,160H46C56,130 56,90 44,50Z", ctx.c(o("couvre_nuque")), D + .6) if o("couvre_nuque") else ""
    return nu, s + _insigne(ctx, o, 0, 32, 8), min(top, 11)


def _cloche(ctx, c, top=6, ev=56, bas=74):
    return P(f"M{-ev},{bas}C-46,{bas-10} -44,50 -42,40C-38,{top+6} -18,{top} 0,{top}C18,{top} 38,{top+6} 42,40C44,50 46,{bas-10} {ev},{bas}C34,{bas-12} -34,{bas-12} {-ev},{bas}Z", ctx.c(c))


def _dessous(ctx, y=70, w=50):
    return P(f"M{-w},{y+2}C-34,{y-12} 34,{y-12} {w},{y+2}C34,{y+9} -34,{y+9} {-w},{y+2}Z", ctx.c("#1c1c1e"), D)


def casque_pointe(ctx, o):
    m = ctx.c(o("garniture", "laiton"))
    s = P("M-7,2L-3,-34L0,-46L3,-34L7,2Z", m, D + .6) + O(0, 4, 15, m, D, 5) + _dessous(ctx, 68, 46)
    s += P("M-46,68C-46,24 -30,4 0,4C30,4 46,24 46,68C22,58 -22,58 -46,68Z", ctx.c(o("couleur", "noir")))
    s += L("M-46,68C-22,58 22,58 46,68", 5) + L("M-46,68C-22,58 22,58 46,68", 2, m)
    if o("plaque"):
        s += emblem(ctx, o("plaque"), 0, 36, 21, 2)
    return "", s + _insigne(ctx, o, 0, 36, 9), -46


def _coque(ctx, o, contour, evase, plis, c):
    """Casque d'acier : coque (camouflage ou filet possibles), bord évasé plus clair, liseré du bord roulé."""
    s = _toile(ctx, contour, c, o("filet"))
    if not isinstance(c, dict) and not o("filet"):
        s += P(evase, ctx.ton(c, 1.13), 0)
    return s + L(plis, D, ctx.ton(c, .5) if not isinstance(c, dict) else NOIR) + P(contour)


def _jugulaire(ctx, c, y=70, large=4):
    return L(f"M-37,{y}C-37,108 -22,138 0,142C22,138 37,108 37,{y}", large + 3) + L(f"M-37,{y}C-37,108 -22,138 0,142C22,138 37,108 37,{y}", large, ctx.c(c))


def casque_crete(ctx, o):
    """Casque à cimier (type Adrian) : bombe ronde, visière rapportée, cimier étroit sur le dessus."""
    c = o("couleur", "bleu_horizon")
    s = (_jugulaire(ctx, "cuir", 70, 2.4) if o("jugulaire", True) else "") + P("M-44,70C-30,62 30,62 44,70L36,80C20,72 -20,72 -36,80Z", "#1c1c1e", 0)
    s += P("M-43,60C-46,24 -26,9 0,9C26,9 46,24 43,60Z", ctx.c(c))
    s += P("M-59,77C-51,71 -46,64 -43,55C-22,47 22,47 43,55C46,64 51,71 59,77C49,78 41,75 34,71C18,64 -18,64 -34,71C-41,75 -49,78 -59,77Z", ctx.ton(c, 1.1) if not isinstance(c, dict) else ctx.c(c), D + 1)
    s += L("M-55,75C-46,74 -40,70 -34,67C-18,60 18,60 34,67C40,70 46,74 55,75", F, ctx.ton(c, .55))
    s += P("M-14,28C-13,14 -10,8 -7,7H7C10,8 13,14 14,28C8,24 -8,24 -14,28Z", ctx.ton(c, .92), D) + P("M-6,25C-7,14 -7,7 -6,3C-5,-1 5,-1 6,3C7,7 7,14 6,25C4,28 -4,28 -6,25Z", ctx.ton(c, 1.1), D + .4) + mir(O(26, 25, 1.8, ctx.ton(c, .6), F))
    return "", s + _insigne(ctx, o, 0, 42, 11), 0


def casque_plat(ctx, o):
    """Casque plat à large bord (type Brodie) : bombe basse, bord presque horizontal."""
    c = o("couleur", "kaki")
    s = _jugulaire(ctx, "cuir", 68, 3) + P("M-46,70C-30,64 30,64 46,70L36,84C20,75 -20,75 -36,84Z", "#1c1c1e", 0)
    contour = "M-69,70C-59,67 -51,62 -48,53C-45,29 -26,18 0,18C26,18 45,29 48,53C51,62 59,67 69,70C50,77 26,73 0,73C-26,73 -50,77 -69,70Z"
    evase = "M-69,70C-59,67 -51,62 -48,54C-28,60 28,60 48,54C51,62 59,67 69,70C50,77 26,73 0,73C-26,73 -50,77 -69,70Z"
    s += _coque(ctx, o, contour, evase, "M-48,55C-28,61 28,61 48,55", c) + L("M-62,70C-48,73 -26,70 0,70C26,70 48,73 62,70", F, ctx.ton(c, .5) if not isinstance(c, dict) else NOIR)
    return "", s + _insigne(ctx, o, 0, 37, 9), 18


def casque_acier(ctx, o):
    """Casque enveloppant à visière et couvre-nuque évasés. modele = 1916 (haut, ergots latéraux) ou 1935 (plus court, bord roulé)."""
    c, vieux = o("couleur", "feldgrau"), str(o("modele", "1935")) == "1916"
    b, w, t = (5, 3, -2) if vieux else (0, 0, 3)
    s = L("M-37,84C-36,112 -22,138 0,142C22,138 36,112 37,84", 6.4) + L("M-37,84C-36,112 -22,138 0,142C22,138 36,112 37,84", 3.4, ctx.c("cuir" if vieux else "noir"))
    s += P(f"M-38,70C-20,62 20,62 38,70L38,100L33,{84+b}C22,{75+b} -22,{75+b} -33,{84+b}L-38,100Z", "#1c1c1e", 0)          # ombre sous la visière
    contour = (f"M{-58-w},{102+b}C{-57-w},{90+b} -51,80 -49,66C-48,58 -48,50 -47,42C-44,{t+11} -25,{t} 0,{t}C25,{t} 44,{t+11} 47,42C48,50 48,58 49,66C51,80 {57+w},{90+b} {58+w},{102+b}"
               f"C{52+w},{106+b} {45+w},{104+b} 39,{99+b}C39,{90+b} 38,{81+b} 32,{75+b}C20,{68+b} -20,{68+b} -32,{75+b}C-38,{81+b} -39,{90+b} -39,{99+b}C{-45-w},{104+b} {-52-w},{106+b} {-58-w},{102+b}Z")
    evase = (f"M-49,66C-44,62 -38,60 -32,59C-12,55 12,55 32,59C38,60 44,62 49,66C51,80 {57+w},{90+b} {58+w},{102+b}C{52+w},{106+b} {45+w},{104+b} 39,{99+b}C39,{90+b} 38,{81+b} 32,{75+b}"
             f"C20,{68+b} -20,{68+b} -32,{75+b}C-38,{81+b} -39,{90+b} -39,{99+b}C{-45-w},{104+b} {-52-w},{106+b} {-58-w},{102+b}C{-57-w},{90+b} -51,80 -49,66Z")
    if vieux:
        s += mir(P("M44,31L54,33C57,35 57,41 54,43L45,43Z", ctx.c(c) if not isinstance(c, dict) else ctx.c(c["camo"][0]), D + 1) + O(54.5, 38, 2, NOIR, 0, 4))
    s += _coque(ctx, o, contour, evase, "M-49,66C-44,62 -38,60 -32,59C-12,55 12,55 32,59C38,60 44,62 49,66", c)
    f = ctx.ton(c, .5) if not isinstance(c, dict) else NOIR
    s += L(f"M{-54-w},{100+b}C-48,{101+b} -44,{99+b} -42.5,{96+b}C-42,{86+b} -40,{77+b} -33,{71+b}C-20,{64.5+b} 20,{64.5+b} 33,{71+b}C40,{77+b} 42,{86+b} 42.5,{96+b}C44,{99+b} 48,{101+b} {54+w},{100+b}", F, f)
    if not vieux:
        s += mir(O(38, 36, 3.6, ctx.c(c) if not isinstance(c, dict) else ctx.c(c["camo"][0]), F + .4) + O(38, 36, 1.4, NOIR, 0) + O(33, 51, 1.8, f, 0))
    else:
        s += mir(O(47, 88, 2, f, 0))
    if o("bande"):
        s += L("M-46,52C-24,45 24,45 46,52", 8, ctx.c(o("bande")))
    return "", s + _insigne(ctx, o, 0, 32, 9), t


def casque_rond(ctx, o):
    """Pot de fer (type M1) : dôme rond, petite visière au centre, bord relevé sur les côtés ; filet, bande, jugulaire de toile."""
    c = o("couleur", "olive")
    s = (_jugulaire(ctx, o("couleur_jugulaire", "toile"), 70, 4) + P("M-41,92H-31V104H-41Z", ctx.c("laiton"), D) if o("jugulaire", True) else "") + P("M-42,68C-24,60 24,60 42,68L36,82C20,74 -20,74 -36,82Z", "#1c1c1e", 0)
    contour = "M-54,76C-50,70 -48,62 -48,51C-47,19 -28,3 0,3C28,3 47,19 48,51C48,62 50,70 54,76C44,75 36,70 28,69C18,69 12,75 0,75C-12,75 -18,69 -28,69C-36,70 -44,75 -54,76Z"
    evase = "M-54,76C-50,70 -49,66 -48,61C-32,56 -16,60 0,61C16,60 32,56 48,61C49,66 50,70 54,76C44,75 36,70 28,69C18,69 12,75 0,75C-12,75 -18,69 -28,69C-36,70 -44,75 -54,76Z"
    s += _coque(ctx, o, contour, evase, "M-48,61C-32,56 -16,60 0,61C16,60 32,56 48,61", c)
    s += L("M-50,73C-42,72 -36,67 -28,66C-17,66 -11,72 0,72C11,72 17,66 28,66C36,67 42,72 50,73", F, ctx.ton(c, .5) if not isinstance(c, dict) else NOIR)
    if o("bande"):
        s += L("M-48,55C-24,49 24,49 48,55", 7, ctx.c(o("bande")))
    return "", s + _insigne(ctx, o, 0, 34, 9), 3


def casque_moderne(ctx, o):
    c, a = o("couleur", "olive"), ctx.c(o("accessoires", "gris_fonce"))
    s = L("M-40,80C-38,116 -22,138 0,143C22,138 38,116 40,80", 6) + L("M-40,80C-38,116 -22,138 0,143C22,138 38,116 40,80", 3, a)
    s += P("M-50,92C-54,60 -52,34 -38,18C-22,2 22,2 38,18C52,34 54,60 50,92L38,90C38,76 34,66 26,64C10,60 -10,60 -26,64C-34,66 -38,76 -38,90Z", ctx.c(c))
    s += P("M-52,56L-44,50L-38,60L-42,72L-52,72Z", a, D) + P("M52,56L44,50L38,60L42,72L52,72Z", a, D)
    if o("support", True):
        s += P("M-11,14H11L9,40H-9Z", a, D) + P("M-5,20H5V30H-5Z", ctx.c("noir"), F)
    top = 6
    if o("jumelles_nuit"):
        s += P("M-8,14V-2H8V14Z", a, D) + P("M-25,-20H-3V4H-25ZM3,-20H25V4H3Z", ctx.c("noir"), D) + O(-14, -20, 9, ctx.c("#4d8a66"), D, 4) + O(14, -20, 9, ctx.c("#4d8a66"), D, 4)
        top = -24
    return "", s + _insigne(ctx, o, 0, 44, 8), top


def casque_cimier(ctx, o):
    """Casque de cavalerie à cimier et brosse / crinière."""
    m = o("couleur", "acier")
    s = poil(0, -28, 40, 27, o("crin", "noir"), ctx, 5, 24, .1)
    s += P("M-43,68C-46,30 -30,6 0,6C30,6 46,30 43,68C20,60 -20,60 -43,68Z", ctx.c(m))
    s += P("M-9,34L-15,-26C-6,-32 6,-32 15,-26L9,34Z", ctx.c(o("cimier", "laiton")), D + .6)
    s += P("M-43,68L-44,48C-20,38 20,38 44,48L43,68C20,60 -20,60 -43,68Z", ctx.c(o("turban", "laiton")), D) + _visiere(ctx, o("visiere", "noir"))
    s += _insigne(ctx, o, 0, 50, 8)
    b = P("M-38,30C-62,70 -56,150 -44,176L44,176C56,150 62,70 38,30Z", ctx.c(o("criniere")), D + .6) if o("criniere") else ""
    return b, s, -58


def casquette(ctx, o):
    c = o("couleur", "kaki_fonce")
    h = o("hauteur", 0)
    b = ctx.c(o("bandeau", c))
    s = P(f"M-42,66L-40,44L-62,26C-50,12 -30,{4-h} 0,{2-h}C30,{4-h} 50,12 62,26L40,44L42,66Z", ctx.c(c))
    s += P("M-42,68L-40,42C-18,34 18,34 40,42L42,68C20,60 -20,60 -42,68Z", b, D)
    if o("passepoil"):
        s += L(f"M-60,27C-49,14 -30,{6-h} 0,{4-h}C30,{6-h} 49,14 60,27M-40,42C-18,34 18,34 40,42", 3, ctx.c(o("passepoil")))
    s += _visiere(ctx, o("visiere", "noir"), 66, 42, 13)
    if o("cordon"):
        s += lis("M-40,65C-18,57 18,57 40,65", ctx.c(o("cordon")), 3)
    return "", s + _insigne(ctx, o, 0, 50, 7.5) + (emblem(ctx, o("insigne_haut"), 0, 24, 11, 1.6) if o("insigne_haut") else ""), 2 - h


def casquette_souple(ctx, o):
    c = o("couleur", "feldgrau")
    s = P("M-41,67L-40,24C-24,12 24,12 40,24L41,67C20,60 -20,60 -41,67Z", ctx.c(c)) + L("M-40,46C-28,50 -14,40 0,40C14,40 28,50 40,46M-20,24C-8,28 8,28 20,24", D)
    if o("passepoil"):
        s += L("M-39,25C-24,14 24,14 39,25", 3, ctx.c(o("passepoil")))
    s += O(-7, 52, 2, ctx.c("argent"), F) + O(7, 52, 2, ctx.c("argent"), F) + _visiere(ctx, o("visiere", c))
    return "", s + _insigne(ctx, o, 0, 32, 7), 15


def calot(ctx, o):
    c = o("couleur", "olive")
    s = P("M-41,58C-34,22 -14,8 4,10C22,8 38,30 41,58C20,50 -20,50 -41,58Z", ctx.c(c)) + P("M-41,60C-36,40 -14,30 2,36C18,28 36,38 41,60C20,52 -20,52 -41,60Z", ctx.c(o("revers", c)), D)
    if o("passepoil"):
        s += L("M-39,53C-34,40 -14,31 2,37C18,29 34,38 39,53", 3, ctx.c(o("passepoil")))
    if o("pompon"):
        s += O(2, 8, 8, ctx.c(o("pompon")))
    return "", s + _insigne(ctx, o, 18, 44, 6.5), 0 if o("pompon") else 9


def beret(ctx, o):
    c = o("couleur", "noir")
    s = P("M-42,62C-46,40 -40,14 0,10C40,6 64,28 66,56C66,70 54,74 44,62C20,52 -20,52 -42,62Z", ctx.c(c)) + P("M-41,64C-20,54 20,54 43,64L42,58C20,46 -20,46 -42,57Z", ctx.c(o("bandeau", "noir")), D) + L("M44,40C52,44 56,50 56,58", F, ctx.ton(c, .5))
    if o("pompon"):
        s += O(4, 8, 9, ctx.c(o("pompon")))
    return "", s + _insigne(ctx, o, -20, 36, 9), 0 if o("pompon") else 9


def _laine(ctx, pts, c, graine=7):
    """Pièce de laine bouclée ou de peluche : contour festonné, boucles irrégulières."""
    t = f"M{pts[0][0]},{pts[0][1]}" + "".join(f"A7.4,7.4 0 0 1 {x},{v}" for x, v in pts[1:] + pts[:1]) + "Z"
    i = ctx.uid()
    ctx.defs.append(f'<clipPath id="{i}"><path d="{t}"/></clipPath>')
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    r, fonce, clair = random.Random(graine), "", ""
    for k, v in enumerate(range(int(min(ys)) - 2, int(max(ys)) + 6, 8)):
        for x in range(int(min(xs)) - 8, int(max(xs)) + 8, 12):
            q, a, b, z = r.uniform(2.6, 4.2), x + (k % 2) * 6 + r.uniform(-2.2, 2.2), v + r.uniform(-1.8, 1.8), r.choice((1, -1))
            fonce += f"M{a:.1f},{b:.1f}a{q:.1f},{q*.85:.1f} 0 1 {int(z>0)} {z*q*1.5:.1f},{q*.7:.1f}"
            clair += f"M{a+z*1.4:.1f},{b-q*.3:.1f}l{z*2.4:.1f},-1.2" if r.random() < .55 else ""
    return P(t, ctx.c(c)) + G(L(fonce, 1.6, ctx.ton(c, .66)) + L(clair, 1.5, ctx.ton(c, 1.4)), "", f'clip-path="url(#{i})"') + P(t)


def chapka(ctx, o):
    """Bonnet à oreillettes relevées : calotte de drap, rabat frontal et côtés en peluche. rabattue = oreillettes baissées."""
    c, f = o("couleur", "olive"), o("fourrure", "gris_fonce")
    s = P("M-40,48C-42,14 -26,1 0,1C26,1 42,14 40,48Z", ctx.c(c)) + L("M0,1V24M-22,6C-27,14 -30,24 -31,34M22,6C27,14 30,24 31,34", F, ctx.ton(c, .55))
    if o("rabattue", False):
        g = _laine(ctx, [(-50, 118), (-53, 106), (-53, 94), (-52, 82), (-50, 70), (-48, 58), (-46, 46), (-38, 40), (-32, 50), (-33, 62), (-35, 74), (-35, 86), (-34, 98), (-34, 110), (-40, 120)], f, 3)
    else:
        g = _laine(ctx, [(-43, 70), (-49, 61), (-51, 50), (-51, 39), (-49, 28), (-43, 20), (-35, 24), (-31, 34), (-31, 46), (-33, 58), (-35, 68)], f, 3)
    s += g + G(g, "scale(-1 1)")
    if not o("rabattue", False):
        s += L("M-40,20C-22,-2 22,-2 40,20", 5) + L("M-40,20C-22,-2 22,-2 40,20", 2.4, ctx.ton(c, 1.15))
    s += _laine(ctx, [(-34, 66), (-37, 56), (-37, 45), (-35, 34), (-28, 27), (-17, 25), (-6, 24), (6, 24), (17, 25), (28, 27), (35, 34), (37, 45), (37, 56), (34, 66), (23, 68), (12, 67), (0, 66), (-12, 67), (-23, 68)], f, 5)
    return "", s + _insigne(ctx, o, 0, 46, 9), 1


def papakha(ctx, o):
    """Bonnet cylindrique d'astrakan, enfoncé jusqu'au front ; fond = calotte de drap ; haute = version cosaque."""
    c, h = o("couleur", "noir"), 26 if o("haute", False) else 0
    y = 4 - h
    # contour festonné : la laine bouclée déborde un peu du cylindre
    g, d = [(-45, 66), (-47, 54), (-47, 42), (-46, 30), (-44, 18)], [(44, 18), (46, 30), (47, 42), (47, 54), (45, 66)]
    if h:
        g, d = g + [(-42, 6), (-40, -6)], [(40, -6), (42, 6)] + d
    haut = [(-38, y + 4), (-26, y), (-13, y - 2), (0, y - 3), (13, y - 2), (26, y), (38, y + 4)]
    bas = [(33, 65.5), (20, 64), (7, 63), (-7, 63), (-20, 64), (-33, 65.5)]
    s = P(f"M-37,{y+8}C-34,{y-12} -16,{y-17} 0,{y-17}C16,{y-17} 34,{y-12} 37,{y+8}Z", ctx.c(o("fond", ctx.ton(c, .8)))) + L(f"M0,{y-17}V{y}M-22,{y-13}L-17,{y}M22,{y-13}L17,{y}", F, ctx.ton(o("fond", c), .55))
    s += _laine(ctx, g + haut + d + bas, c)
    return "", s + _insigne(ctx, o, 0, 36, 8.5), y - 17


def fez(ctx, o):
    c = o("couleur", "rouge")
    s = P("M-40,60L-31,8C-14,2 14,2 31,8L40,60C20,52 -20,52 -40,60Z", ctx.c(c)) + O(0, 7, 31, ctx.ton(c, .85), D, 4)
    if o("gland", "noir"):
        g = ctx.c(o("gland", "noir"))
        s += L("M0,6C24,2 40,8 42,28", 5) + L("M0,6C24,2 40,8 42,28", 2.4, g) + P("M37,26H47L49,54H35Z", g, D)
    return "", s + _insigne(ctx, o, 0, 34, 9), 2


def turban(ctx, o):
    c = o("couleur", "sable")
    s = P("M-46,62C-60,30 -34,-2 0,-2C34,-2 60,30 46,62C22,50 -22,50 -46,62Z", ctx.c(c)) + L("M-50,42C-30,30 6,22 26,2M-44,58C-18,34 22,30 42,16M50,42C32,32 14,24 -8,16M46,56C34,44 22,38 10,33", D)
    q = P("M34,10C44,-14 56,-14 60,4L44,22Z", ctx.c(c), D) if o("pan", False) else ""
    return "", q + s + _insigne(ctx, o, 0, 26, 9), -4


def chapeau(ctx, o):
    """Chapeau à large bord ; bord_releve=true pour un côté relevé."""
    c = o("couleur", "sable")
    r = o("bord_releve", False)
    s = P("M-36,56C-38,14 -26,2 0,8C26,2 38,14 36,56Z", ctx.c(c)) + P("M-37,56L-37,42C-14,34 14,34 37,42L37,56C14,50 -14,50 -37,56Z", ctx.c(o("ruban", "cuir")), D)
    if r:
        s += P("M-82,62C-50,46 20,44 40,58C54,54 50,14 58,0C74,20 70,60 44,72C10,64 -40,66 -82,62Z", ctx.c(c))
    else:
        s += P("M-80,62C-50,46 50,46 80,62C50,76 24,62 0,62C-24,62 -50,76 -80,62Z", ctx.c(c))
    pl, top = _plumet(ctx, o, -34, 40)
    return "", G(pl, "rotate(-16 -34 40)") + s + _insigne(ctx, o, 58 if r else 0, 34 if r else 45, 8), min(top, 2)


def casque_colonial(ctx, o):
    c = o("couleur", "creme")
    s = O(0, 5, 6, ctx.c(c)) + P("M-68,76C-46,64 -44,50 -42,38C-36,14 -20,8 0,8C20,8 36,14 42,38C44,50 46,64 68,76C34,66 -34,66 -68,76Z", ctx.c(c)) + P("M-43,46C-20,36 20,36 43,46L45,56C20,46 -20,46 -45,56Z", ctx.c(o("ruban", c)), D) + L("M0,10V38", F, ctx.ton(c, .6))
    return "", s + _insigne(ctx, o, 0, 44, 9), -2


def bob(ctx, o):
    c = o("couleur", "olive")
    return "", P("M-36,52C-38,20 -28,10 0,10C28,10 38,20 36,52Z", ctx.c(c)) + L("M-36,44C-14,36 14,36 36,44", D) + P("M-58,72C-50,54 -36,46 0,46C36,46 50,54 58,72C34,62 -34,62 -58,72Z", ctx.c(c)) + _insigne(ctx, o, 0, 30, 8), 10


def morion(ctx, o):
    m = o("couleur", "acier")
    s = P("M-8,40C-10,0 -6,-22 0,-24C6,-22 10,0 8,40Z", ctx.c(m), D) + P("M-41,60C-42,18 -22,4 0,4C22,4 42,18 41,60Z", ctx.c(m)) + P("M-5,46C-7,4 -4,-22 0,-24C4,-22 7,4 5,46Z", ctx.c(o("garniture", "laiton")), D)
    s += P("M-74,46C-56,66 -30,56 0,56C30,56 56,66 74,46C62,78 30,76 0,74C-30,76 -62,78 -74,46Z", ctx.c(m)) + "".join(O(x, 62, 2, ctx.c("laiton"), F) for x in (-36, -18, 0, 18, 36))
    pl, top = _plumet(ctx, o, 38, 40)
    return "", G(pl, "rotate(20 38 40)") + s + _insigne(ctx, o, -20, 38, 9), min(top, -24)


def chapel_fer(ctx, o):
    m = ctx.c(o("couleur", "acier"))
    return "", P("M-40,58C-42,16 -20,4 0,4C20,4 42,16 40,58Z", m) + L("M0,5V50", D) + P("M-64,72C-44,50 -30,48 0,48C30,48 44,50 64,72C36,64 -36,64 -64,72Z", m) + "".join(O(x, 55, 2, ctx.c("laiton"), F) for x in (-32, -16, 0, 16, 32)) + _insigne(ctx, o, 0, 30, 9), 4


def heaume(ctx, o):
    m = ctx.c(o("couleur", "acier"))
    g = ctx.c(o("garniture", "laiton"))
    s = P("M-43,146L-46,28C-30,4 30,4 46,28L43,146C24,164 -24,164 -43,146Z", m) + P("M-7,12H7V158H-7Z", g, D) + P("M-45,78H45V92H-45Z", g, D) + P("M-36,82H-9V88H-36ZM9,82H36V88H9Z", NOIR, 0)
    s += "".join(O(x * k, y, 2.4, NOIR, 0) for k in (1, -1) for x in (16, 26) for y in (108, 120, 132))
    pl, top = _plumet(ctx, o, 0, 12)
    return "", pl + s, min(top, 8)


def casque_ferme(ctx, o):
    """Casque intégral de science-fiction, visière lumineuse."""
    c, d, v = o("couleur", "gris_fonce"), ctx.c(o("garniture", "noir")), ctx.c(o("visiere", "#e0a531"))
    s = P("M-46,92C-52,40 -36,2 0,2C36,2 52,40 46,92L34,136C20,152 -20,152 -34,136Z", ctx.c(c)) + P("M-38,60C-20,52 20,52 38,60L34,92C20,86 -20,86 -34,92Z", v) + L("M-26,66C-12,62 0,61 10,62", D, "#fff")
    s += P("M-18,104H18L12,144H-12Z", d, D) + L("M-9,114H9M-8,123H8M-7,132H7", F, ctx.ton(c, 1.4)) + P("M-52,70H-42V104H-52ZM52,70H42V104H52Z", d, D) + L("M0,4V50M-28,16L-22,52M28,16L22,52", F)
    top = 2
    if o("crete"):
        s = poil(0, 0, 12, 30, o("crete"), ctx, 4, 16, .12) + s
        top = -32
    if o("antenne", False):
        s = L("M47,72L58,-10", 5) + L("M47,72L58,-10", 2, d) + s
        top = min(top, -14)
    return "", s + _insigne(ctx, o, 0, 32, 10), top


def capuche(ctx, o):
    c = o("couleur", "gris_fonce")
    b = P("M-44,150C-64,90 -52,4 0,0C52,4 64,90 44,150Z", ctx.c(c))
    s = P("M-52,160C-62,80 -48,2 0,0C48,2 62,80 52,160L30,150C42,110 40,50 0,42C-40,50 -42,110 -30,150Z", ctx.c(c)) + L("M-44,60C-40,40 -24,24 0,22C24,24 40,40 44,60", F, ctx.ton(c, .5))
    return b, s, 0


def casque_joues(ctx, o):
    """Casque lourd ouvert : nasal court, protège-joues, oreillette et lampe."""
    c, g = o("couleur", "olive"), ctx.c(o("garniture", "gris_fonce"))
    s = P("M-46,84C-52,40 -40,2 0,2C40,2 52,40 46,84L40,118L27,126L30,84C22,70 -22,70 -30,84L-27,126L-40,118Z", ctx.c(c))
    s += P("M-47,56C-24,44 24,44 47,56L46,68C24,58 10,60 6,64L0,80L-6,64C-10,60 -24,58 -46,68Z", g, D) + L("M-9,4C-11,18 -11,32 -9,46M9,4C11,18 11,32 9,46", F, ctx.ton(c, .55))
    s += mir(P("M41,70H54V98H43Z", g, D)) + "".join(O(q * 36, 108, 1.8, NOIR, 0) for q in (1, -1))
    if o("lampe", True):
        s += P("M44,34H60V48H44Z", g, D) + P("M56,32H63V50H56Z", ctx.c("#e8d48a"), D)
    return "", s + _insigne(ctx, o, 0, 30, 10), 0


def casque_scaphandre(ctx, o):
    """Casque pressurisé à grande visière."""
    c, g = o("couleur", "gris"), ctx.c(o("garniture", "gris_fonce"))
    s = P("M-56,150V74C-56,20 -34,-6 0,-6C34,-6 56,20 56,74V150C36,166 -36,166 -56,150Z", ctx.c(c))
    s += P("M-41,64C-38,34 38,34 41,64L38,112C24,128 -24,128 -38,112Z", g, D + .6) + P("M-34,66C-30,44 30,44 34,66L31,106C20,118 -20,118 -31,106Z", ctx.c(o("visiere", "#7fb3bd")), D)
    s += L("M-24,66C-16,58 -4,56 6,57M-26,78L-24,92", D + .6, "#fff") + mir(P("M52,72H64V116H52Z", g, D)) + L("M-54,142C-34,156 34,156 54,142", D)
    if o("lampe", True):
        s += P("M-13,2H13V18H-13Z", g, D) + P("M-9,5H9V14H-9Z", ctx.c("#e8d48a"), F)
    return "", s + _insigne(ctx, o, 0, 30, 7), -8


def bandana(ctx, o):
    c = o("couleur", "rouge")
    s = P("M36,50L62,58L56,68L70,82L52,84L36,62Z", ctx.c(c), D) if o("noeud", True) else ""
    s += P("M-39,66C-46,20 -24,5 2,6C26,5 46,20 39,66C20,54 -20,54 -39,66Z", ctx.c(c)) + L("M-38,56C-18,44 18,44 38,56M-22,16C-10,26 14,28 28,18", F, ctx.ton(c, .55))
    return "", s + _insigne(ctx, o, 0, 36, 9), 4


def chech(ctx, o):
    """Étoffe enroulée autour de la tête et du cou ; voile = bas du visage couvert."""
    c = o("couleur", "sable")
    b = P("M-42,60C-62,110 -58,150 -46,176H46C58,150 62,110 42,60Z", ctx.c(c))
    s = P("M-47,66C-58,26 -32,0 2,0C36,0 58,26 47,66C24,50 -24,50 -47,66Z", ctx.c(c)) + L("M-50,48C-24,32 14,26 34,8M-46,60C-16,38 24,38 48,30M-36,16C-10,24 26,40 48,56", D)
    if o("voile", True):
        s += P("M-46,82C-22,100 22,100 46,82C52,120 46,152 34,172C14,184 -14,184 -34,172C-46,152 -52,120 -46,82Z", ctx.c(c)) + L("M-42,104C-16,118 18,120 44,102M-40,126C-14,142 14,142 42,122M-32,150C-10,162 12,162 34,148", D)
    else:
        s += P("M-48,120C-30,150 30,150 48,120C54,150 48,168 36,178C14,190 -14,190 -36,178C-48,168 -54,150 -48,120Z", ctx.c(c)) + L("M-44,146C-16,166 18,166 44,144", D)
    return b, s + _insigne(ctx, o, 0, 26, 9), -2


def mitre(ctx, o):
    """Haute coiffe de grenadier à plaque frontale."""
    c, g = o("couleur", "bordeaux"), ctx.c(o("plaque", "laiton"))
    s = O(0, -56, 8, ctx.c(o("pompon", "or"))) + P("M-42,68C-44,20 -26,-30 0,-54C26,-30 44,20 42,68C20,58 -20,58 -42,68Z", ctx.c(c))
    s += P("M-36,66C-36,24 -20,-14 0,-34C20,-14 36,24 36,66C16,56 -16,56 -36,66Z", g, D + .6) + L("M-29,58C-28,26 -16,-4 0,-20C16,-4 28,26 29,58", F, ctx.ton(o("plaque", "laiton"), .55))
    s += emblem(ctx, o("embleme", {"type": "flamme", "couleur": ctx.ton(o("plaque", "laiton"), .4)}), 0, 24, 15)
    s += P("M-43,70C-20,58 20,58 43,70L42,56C20,46 -20,46 -42,56Z", ctx.c(o("bandeau", c)), D)
    return "", s + _insigne(ctx, o, 0, 24, 9), -64


def _lentille(ctx, x, y, r, cerc, verre):
    return O(x, y, r, cerc, D + .8) + O(x, y, r * .66, verre, D) + L(f"M{x-r*.34:.1f},{y+r*.1:.1f}L{x+r*.05:.1f},{y-r*.36:.1f}", D, "#fff")


def _rivets(ctx, pts):
    return "".join(O(x * q, y, 2.1, ctx.c("laiton"), F) for x, y in pts for q in ((1, -1) if x else (1,)))


def vide_meurtriere(ctx, o):
    """Heaume de vide : fente lumineuse, front blindé, bas du visage à ouïes."""
    c, g, v = o("couleur", "gris"), ctx.c(o("garniture", "gris_fonce")), ctx.c(o("visiere", "#e0a531"))
    s = P("M-40,144H40L52,176H-52Z", g, D + 1) + L("M-46,160H46", D)
    s += P("M-44,96C-50,40 -36,2 0,2C36,2 50,40 44,96L34,138L16,152H-16L-34,138Z", ctx.c(c))
    s += P("M-46,74L-40,34C-22,24 22,24 40,34L46,74L10,68L0,76L-10,68Z", g, D + .8) + P("M-38,80L-9,74L0,82L9,74L38,80L37,92C20,88 8,88 0,94C-8,88 -20,88 -37,92Z", v, D + .6)
    s += L("M-24,102V136M-14,102V144M-4,104V148M4,104V148M14,102V144M24,102V136", 3.4) + P("M-5,2H5V28H-5Z", g, D) + _rivets(ctx, [(34, 46), (37, 60), (22, 38)])
    return "", s + _insigne(ctx, o, 0, 50, 12), 0


def vide_hublots(ctx, o):
    """Casque de scaphandrier : deux hublots cerclés, tuyaux, collerette boulonnée."""
    c, g = o("couleur", "gris"), ctx.c(o("garniture", "laiton"))
    b = "".join(L(f"M{q*34},120C{q*70},126 {q*74},170 {q*66},214", 15) + L(f"M{q*34},120C{q*70},126 {q*74},170 {q*66},214", 10, ctx.c("#6b6b6e")) for q in (1, -1))
    s = P("M-34,118H34V160H-34Z", ctx.c("gris_fonce"), D) + P("M-46,84C-50,28 -30,0 0,0C30,0 50,28 46,84L40,132C24,150 -24,150 -40,132Z", ctx.c(c)) + L("M0,0V58M-30,16C-22,30 -20,44 -20,58M30,16C22,30 20,44 20,58", F, ctx.ton(c, .55))
    s += P("M-46,64C-20,54 20,54 46,64V76C20,66 -20,66 -46,76Z", g, D) + mir(_lentille(ctx, 19, 88, 17, g, ctx.c(o("visiere", "#8fc0b0"))))
    s += P("M-22,110H22L18,144H-18Z", ctx.c("gris_fonce"), D + .8) + O(0, 127, 10, g, D) + L("M-6,122H6M-7,127H7M-6,132H6", F) + mir(O(33, 120, 8, g, D))
    s += P("M-50,146C-24,160 24,160 50,146L56,170C26,186 -26,186 -56,170Z", g, D + 1) + _rivets(ctx, [(0, 172), (20, 170), (40, 164), (30, 70), (12, 66)])
    return b, s + _insigne(ctx, o, 0, 34, 11), -2


def vide_ogive(ctx, o):
    """Casque-cathédrale : silhouette en ogive, visière en vitrail."""
    c, g, v = o("couleur", "gris"), ctx.c(o("garniture", "laiton")), ctx.c(o("visiere", "#e0a531"))
    s = P("M-42,146H42L54,176H-54Z", g, D + 1) + P("M-46,148V72C-46,30 -20,2 0,-20C20,2 46,30 46,72V148C24,162 -24,162 -46,148Z", ctx.c(c)) + P("M-5,-14H5V34H-5Z", g, D) + O(0, -22, 5, g, D)
    s += P("M-34,136V80C-34,56 -16,40 0,26C16,40 34,56 34,80V136C16,144 -16,144 -34,136Z", g, D + 1) + P("M-27,130V82C-27,64 -12,50 0,40C12,50 27,64 27,82V130C12,136 -12,136 -27,130Z", v, D)
    res = "M-9,50V132M9,50V132M-26,110H26M-26,86C-26,78 -18,74 -18,66C-18,74 -9,78 -9,86M-9,80C-9,70 0,66 0,54C0,66 9,70 9,80M26,86C26,78 18,74 18,66C18,74 9,78 9,86"
    s += L(res, 6) + L(res, 2.8, g) + P("M-34,136V80C-34,56 -16,40 0,26C16,40 34,56 34,80V136C16,144 -16,144 -34,136ZM-27,130C-12,136 12,136 27,130V82C27,64 12,50 0,40C-12,50 -27,64 -27,82Z", g, D, x='fill-rule="evenodd"')
    s += L("M-22,120L-14,96", D, "#fff") + mir(P("M46,84H56V128H46Z", ctx.c("gris_fonce"), D))
    return "", s + _insigne(ctx, o, 0, 24, 7), -28


def vide_combat(ctx, o):
    """Casque de fantassin rendu étanche : visière bandeau, masque respiratoire, lampe."""
    c, g, v = o("couleur", "gris"), ctx.c(o("garniture", "gris_fonce")), ctx.c(o("visiere", "#e0a531"))
    b = "".join(L(f"M{q*22},128C{q*64},136 {q*70},168 {q*62},206", 13) + L(f"M{q*22},128C{q*64},136 {q*70},168 {q*62},206", 8, ctx.c("#6b6b6e")) for q in (1, -1))
    s = P("M-36,142H36L46,174H-46Z", g, D + 1) + P("M-47,66H47V104H-47Z", g, D) + P("M-38,60H38V112C36,136 20,150 0,152C-20,150 -36,136 -38,112Z", g)
    s += P("M-39,72C-18,66 18,66 39,72V98C18,94 -18,94 -39,98Z", v, D + .8) + L("M-30,78L-32,90M-22,76L-25,91", D, "#fff") + P("M-24,106H24L20,140L10,150H-10L-20,140Z", ctx.c(c), D + .8) + P("M-11,112H11V140H-11Z", ctx.c("noir"), D) + L("M-8,118H8M-8,124H8M-8,130H8M-8,136H8", F, "#9a9a9e") + mir(O(25, 128, 9, ctx.c("laiton"), D + .4) + O(25, 128, 4, "none", F))
    s += P("M-54,92C-56,72 -52,60 -50,46C-46,14 -24,0 0,0C24,0 46,14 50,46C52,60 56,72 54,92L42,88L40,68C20,60 -20,60 -40,68L-42,88Z", ctx.c(c)) + L("M-49,52C-24,42 24,42 49,52M0,2V40", F, ctx.ton(c, .5)) + _rivets(ctx, [(47, 76), (40, 30)])
    if o("lampe", True):
        s += P("M40,20H58V38H40Z", g, D) + P("M54,18H62V40H54Z", ctx.c("#e8d48a"), D)
    return b, s + _insigne(ctx, o, 0, 30, 11), -2


def vide_grille(ctx, o):
    """Cloche d'abordage : hublot unique barré, corps riveté, collerette haute."""
    c, g = o("couleur", "gris"), ctx.c(o("garniture", "gris_fonce"))
    s = P("M-50,156V70C-50,24 -30,-4 0,-4C30,-4 50,24 50,70V156C28,170 -28,170 -50,156Z", ctx.c(c)) + P("M-6,-10C-3,-14 3,-14 6,-10L8,40H-8Z", g, D)
    s += O(0, 88, 38, g, D + 1.2) + O(0, 88, 29, ctx.c(o("visiere", "#e0a531")), D) + L("M-20,78L-10,66", D + .8, "#fff")
    s += L("M-11,60V116M11,60V116M-29,88H29", 7) + L("M-11,60V116M11,60V116M-29,88H29", 3.4, g)
    s += "".join(O(33.5 * math.cos(a * math.pi / 4 + .39), 88 + 33.5 * math.sin(a * math.pi / 4 + .39), 2.4, ctx.c("laiton"), F) for a in range(8)) + mir(P("M48,72H62V112H48Z", g, D) + L("M52,80H58M52,88H58M52,96H58M52,104H58", F, "#aaa"))
    s += P("M-54,142C-26,158 26,158 54,142L58,172C28,188 -28,188 -58,172Z", g, D + 1) + _rivets(ctx, [(0, 170), (22, 168), (43, 161)])
    return "", s + _insigne(ctx, o, 0, 30, 10), -14


def vide_mortuaire(ctx, o):
    """Capuche pressurisée et masque d'acier mortuaire."""
    c, m, v = o("couleur", "gris"), o("masque", "acier"), ctx.c(o("visiere", "#d24a36"))
    b = P("M-52,170C-66,90 -52,2 0,-4C52,2 66,90 52,170Z", ctx.c(c))
    s = P("M-50,166C-62,84 -48,0 0,-4C48,0 62,84 50,166C28,180 -28,180 -50,166Z", ctx.c(c)) + L("M-44,30C-20,16 20,16 44,30M-53,104C-46,112 -40,114 -36,114M53,104C46,112 40,114 36,114M-46,150C-38,146 -34,144 -28,146M46,150C38,146 34,144 28,146", D, ctx.ton(c, .5))
    s += P("M0,26C26,26 40,48 39,78C38,96 32,104 28,112L26,142C14,152 -14,152 -26,142L-28,112C-32,104 -38,96 -39,78C-40,48 -26,26 0,26Z", ctx.c(m), D + 1.4)
    s += mir(P("M6,76C14,66 30,66 33,78C33,92 20,96 11,92C6,88 5,82 6,76Z", ctx.c("noir"), D) + O(20, 81, 6.5, v, D) + L("M10,58C18,52 28,54 34,62", D, ctx.ton(m, .5)))
    s += P("M0,92L7,106H-7Z", ctx.c("noir"), D) + P("M-20,116H20V138H-20Z", ctx.c("gris_fonce"), D) + L("M-13,117V137M-6.5,117V137M0,117V137M6.5,117V137M13,117V137", D, ctx.ton(m, 1.2)) + mir(O(33, 130, 9, ctx.c("laiton"), D + .4) + O(33, 130, 4, "none", F))
    return b, s + _insigne(ctx, o, 0, 44, 9), -6


def _plumes_coq(ctx, c, x=-44, y=40):
    """Panache de plumes de coq retombant sur le côté (bersaglier)."""
    f = lambda d, t: P(d, ctx.ton(c, t), D)
    s = f(f"M{x+6},{y-14}C{x-22},{y-46} {x-52},{y-26} {x-50},{y+16}C{x-48},{y+40} {x-34},{y+56} {x-20},{y+58}C{x-26},{y+34} {x-14},{y+18} {x+8},{y+10}Z", 1)
    s += f(f"M{x+4},{y-8}C{x-14},{y-30} {x-38},{y-16} {x-38},{y+12}C{x-38},{y+26} {x-32},{y+36} {x-24},{y+42}C{x-26},{y+18} {x-10},{y+8} {x+6},{y+6}Z", 1.35)
    return s + L(f"M{x-2},{y-10}C{x-24},{y-20} {x-42},{y-4} {x-42},{y+24}M{x},{y-2}C{x-18},{y-6} {x-30},{y+8} {x-29},{y+34}", F, ctx.ton(c, 2)) + O(x + 4, y, 7, ctx.c("laiton"), D)


def _toile(ctx, d, c, filet):
    """Calotte de casque : aplat ou camouflage, filet facultatif découpé à la forme."""
    s = P(d, ctx.c(c))
    if filet:
        i = ctx.uid()
        ctx.defs.append(f'<clipPath id="{i}"><path d="{d}"/></clipPath>')
        s += G(L("".join(f"M{x},0L{x+80},80M{x+80},0L{x},80" for x in range(-120, 50, 15)), F, ctx.c(filet)), "", f'clip-path="url(#{i})"') + P(d)
    return s


def casque_para(ctx, o):
    """Casque de parachutiste : coque lisse presque sans bord, jugulaire en Y."""
    c = o("couleur", "feldgrau")
    y = "M-44,74L-36,104L-13,139M44,74L36,104L13,139M-33,66L-36,104M33,66L36,104"
    s = L(y, 7) + L(y, 3.8, ctx.c("cuir")) + P("M-16,134C-8,131 8,131 16,134L13,146C6,150 -6,150 -13,146Z", ctx.c("cuir"), D) + mir(O(36, 104, 3, ctx.c("acier"), F)) + P("M-42,68C-24,60 24,60 42,68L36,80C20,72 -20,72 -36,80Z", "#1c1c1e", 0)
    contour = "M-50,82C-49,74 -49,64 -49,50C-48,19 -28,3 0,3C28,3 48,19 49,50C49,64 49,74 50,82C44,82 39,78 34,73C20,67 -20,67 -34,73C-39,78 -44,82 -50,82Z"
    evase = "M-50,82C-49,76 -49,70 -49,64C-28,57 28,57 49,64C49,70 49,76 50,82C44,82 39,78 34,73C20,67 -20,67 -34,73C-39,78 -44,82 -50,82Z"
    s += _coque(ctx, o, contour, evase, "M-49,64C-28,57 28,57 49,64", c)
    f = ctx.ton(c, .5) if not isinstance(c, dict) else NOIR
    return "", s + mir(O(40, 38, 3.4, f, F) + O(24, 51, 2.2, f, 0)) + _insigne(ctx, o, 0, 32, 9), 3


def casque_bol(ctx, o):
    """Casque bol des années 30-40. modele = sovietique (visière, rivets bas), italien (côtés descendants, évents), japonais (bord étroit régulier). plumes = panache."""
    c, m = o("couleur", "olive"), o("modele", "sovietique")
    formes = {
        "sovietique": ("M-59,81C-53,74 -49,65 -48,50C-47,19 -28,4 0,4C28,4 47,19 48,50C49,65 53,74 59,81C49,81 41,75 32,72C20,71 12,77 0,77C-12,77 -20,71 -32,72C-41,75 -49,81 -59,81Z", "M-48,61C-28,54 28,54 48,61", "M-55,79C-47,77 -40,72 -32,69C-20,68 -12,74 0,74C12,74 20,68 32,69C40,72 47,77 55,79"),
        "italien": ("M-56,92C-52,82 -49,68 -47,50C-45,15 -26,0 0,0C26,0 45,15 47,50C49,68 52,82 56,92C49,93 43,89 38,82C28,70 -28,70 -38,82C-43,89 -49,93 -56,92Z", "M-48,66C-28,57 28,57 48,66", "M-52,90C-46,89 -43,85 -39,79C-28,67 28,67 39,79C43,85 46,89 52,90"),
        "japonais": ("M-57,79C-51,73 -48,64 -47,50C-46,18 -27,3 0,3C27,3 46,18 47,50C48,64 51,73 57,79C38,71 -38,71 -57,79Z", "M-47,62C-26,55 26,55 47,62", "M-52,75C-34,68 34,68 52,75")}
    if m not in formes:
        raise Erreur(f"casque_bol : modele = {', '.join(formes)}.")
    contour, pli, liser = formes[m]
    s = (_jugulaire(ctx, "cuir" if m == "italien" else "toile", 72, 3.4) if o("jugulaire", True) else "") + P("M-42,70C-24,62 24,62 42,70L36,86C20,77 -20,77 -36,86Z", "#1c1c1e", 0)
    x, y = re.match(r"M(-?[\d.]+),([\d.]+)", pli).groups()
    bas = contour[contour.index(" 59,81C" if m == "sovietique" else " 56,92C" if m == "italien" else " 57,79C") + 1:]
    s += _coque(ctx, o, contour, pli + "L" + bas[:-1] + "Z", pli, c)
    f = ctx.ton(c, .5) if not isinstance(c, dict) else NOIR
    s += L(liser, F, f)
    s += mir(O(15, 50, 2.1, f, 0) + O(39, 54, 2.1, f, 0)) if m == "sovietique" else mir(O(40, 38, 3.2, f, F)) if m == "italien" else ""
    if o("plumes"):
        s += _plumes_coq(ctx, o("plumes"))
    return "", s + _insigne(ctx, o, 0, 34, 9), 4 if m == "sovietique" else 0 if m == "italien" else 3


def rogatywka(ctx, o):
    """Casquette à fond carré, coins saillants."""
    c = o("couleur", "olive")
    s = P("M-41,66L-41,44L-60,22L0,2L60,22L41,44L41,66C20,60 -20,60 -41,66Z", ctx.c(c)) + P("M-60,22L0,2L60,22L0,38Z", ctx.ton(c, 1.12), D) + L("M0,38V44", D)
    s += P("M-41,68L-41,46C-18,38 18,38 41,46L41,68C20,60 -20,60 -41,68Z", ctx.c(o("bandeau", c)), D)
    if o("passepoil"):
        s += L("M-60,22L0,2L60,22L0,38Z", 2.8, ctx.c(o("passepoil")))
    return "", s + _visiere(ctx, o("visiere", "cuir"), 66, 42, 13) + L("M-39,64C-18,57 18,57 39,64", 3, ctx.c("cuir")) + _insigne(ctx, o, 0, 49, 7), 2


def kabalak(ctx, o):
    """Coiffe de toile enroulée sur armature (armée ottomane)."""
    c = o("couleur", "kaki")
    s = P("M-56,72C-50,58 -44,50 -42,38C-36,14 -16,-4 0,-6C16,-4 36,14 42,38C44,50 50,58 56,72C34,62 -34,62 -56,72Z", ctx.c(c))
    s += P("M-46,58C-46,44 -36,30 -20,24L38,34C46,44 48,52 46,60C20,48 -20,48 -46,58Z", ctx.ton(c, 1.1), D) + L("M-44,50C-20,40 10,38 40,46M-38,38C-18,28 -2,18 6,-4M28,12C16,20 4,30 -10,36M-20,8C-8,14 10,22 30,30", F, ctx.ton(c, .55))
    return "", s + _insigne(ctx, o, 0, 42, 8), -6


def casque_tankiste(ctx, o):
    """Bonnet d'équipage de char, boudins rembourrés et écouteurs."""
    c = o("couleur", "noir")
    s = P("M-44,60C-52,74 -52,112 -40,128C-32,132 -28,124 -30,112L-32,70Z", ctx.c(c)) + P("M44,60C52,74 52,112 40,128C32,132 28,124 30,112L32,70Z", ctx.c(c)) + mir(O(43, 92, 11, ctx.ton(c, 1.25), D, 16)) + L("M-34,126C-22,142 22,142 34,126", 6) + L("M-34,126C-22,142 22,142 34,126", 3, ctx.ton(c, 1.4))
    s += P("M-45,68C-48,26 -30,6 0,6C30,6 48,26 45,68C24,56 -24,56 -45,68Z", ctx.c(c))
    s += "".join(P(f"M{x-6},{y1}C{x*.8-7:.0f},{y0+10} {x*.6-6:.0f},{y0} {x*.55:.0f},{y0-3}C{x*.6+7:.0f},{y0} {x*.8+7:.0f},{y0+10} {x+6},{y1}Z", ctx.ton(c, 1.3), D) for x, y0, y1 in ((-30, 10, 56), (0, 3, 52), (30, 10, 56)))
    return "", s + P("M-42,68C-20,54 20,54 42,68L41,60C20,46 -20,46 -41,60Z", ctx.ton(c, 1.15), D) + _insigne(ctx, o, 0, 54, 7), 0


def bonnet_marin(ctx, o):
    """Bonnet rond de marin : plateau d'étoffe, bandeau à ruban, deux rubans dans la nuque."""
    c = o("couleur", "bleu_nuit")
    b = o("bandeau", "noir")
    a = ""
    if o("rubans", True):
        a = P("M24,58C40,84 46,112 44,146L54,142L58,150C62,112 56,82 42,56Z", ctx.c(b), D + .6) + P("M18,58C30,86 32,116 28,150L38,146L44,154C48,114 44,84 34,56Z", ctx.c(b), D + .6)
    s = P("M-60,38C-62,22 -36,12 0,12C36,12 62,22 60,38C58,48 44,52 40,54H-40C-44,52 -58,48 -60,38Z", ctx.c(c)) + L("M-58,36C-40,46 40,46 58,36", F, ctx.ton(c, .62))
    s += P("M-41,48C-22,42 22,42 41,48L42,66C22,58 -22,58 -42,66Z", ctx.c(b)) 
    if o("inscription", True):
        s += L("M-24,55C-10,52 10,52 24,55", 2.6, ctx.c(o("couleur_inscription", "or")))
    if o("liseres"):
        s += L("M-41,50C-22,44 22,44 41,50M-42,64C-22,56 22,56 42,64", 2, ctx.c(o("liseres")))
    if o("pompon"):
        s += O(0, 11, 9, ctx.c(o("pompon")))
    return a, s + _insigne(ctx, o, 0, 30, 7), 0 if o("pompon") else 10


def casque_vol(ctx, o):
    """Serre-tête de cuir : aviateur ; modele « char » ajoute les bourrelets rigides des équipages de blindés."""
    c, m = o("couleur", "cuir"), o("modele", "vol")
    k, f = ctx.c(c), ctx.ton(c, .6)
    s = P("M-46,112C-50,70 -48,14 0,12C48,14 50,70 46,112C44,126 36,132 32,126C38,104 36,84 32,70C16,60 -16,60 -32,70C-36,84 -38,104 -32,126C-36,132 -44,126 -46,112Z", k)
    if m == "char":            # coque de fibre ajourée, oreillettes souples
        s += P("M-49,62C-50,20 -28,4 0,4C28,4 50,20 49,62C26,52 -26,52 -49,62Z", k) + P("M-49,62C-26,52 26,52 49,62V72C26,62 -26,62 -49,72Z", ctx.ton(c, .8), D) + L("M0,4V54M-24,9C-28,24 -28,40 -27,55M24,9C28,24 28,40 27,55", D, f)
        s += "".join(O(x, y, 2.6, ctx.c("noir"), 0) for x, y in ((-12, 24), (12, 24), (-13, 38), (13, 38), (-38, 34), (38, 34)))
    else:
        s += L("M0,13V62M-26,20C-34,36 -36,52 -35,66M26,20C34,36 36,52 35,66", F, f) + mir(O(42, 96, 11, k, D + .6, 14) + O(42, 96, 5, ctx.ton(c, .7), F, 7))
    s += L("M-33,124C-20,148 20,148 33,124", 6) + L("M-33,124C-20,148 20,148 33,124", 3, ctx.ton(c, .8))
    return "", s + _insigne(ctx, o, 0, 40, 8), 4 if m == "char" else 11


def coiffe(ctx, o):
    """Coiffe + options communes à toutes : lunettes relevées sur le front."""
    a, b, top = COIFFES[o.type](ctx, o)
    if o.type != "kepi" and o("couvre_nuque"):
        n = o("couvre_nuque")
        a += P("M-44,52C-58,90 -60,130 -54,166C-40,172 -26,168 -20,160H20C26,168 40,172 54,166C60,130 58,90 44,52Z", ctx.c(n), D + .6) + L("M-46,80C-50,110 -50,140 -46,164M46,80C50,110 50,140 46,164", F, ctx.ton(n, .6))
    lu, y = o("lunettes"), o("hauteur_lunettes", 44)
    if lu:
        b += P(f"M-46,{y+4}C-20,{y-6} 20,{y-6} 46,{y+4}V{y+12}C20,{y+2} -20,{y+2} -46,{y+12}Z", ctx.c("cuir"), D)
        b += mir(P(f"M2,{y-6}C10,{y-12} 26,{y-10} 30,{y-3}C32,{y+7} 24,{y+13} 14,{y+12}C6,{y+11} 2,{y+4} 2,{y-6}Z", ctx.c(lu), D + .4) + P(f"M7,{y-3}C12,{y-7} 22,{y-6} 25,{y-1}C26,{y+5} 21,{y+8} 14,{y+7}C9,{y+6} 7,{y+2} 7,{y-3}Z", ctx.c("#8fa9ae"), F))
    return a, b, top


FERMEES = ("heaume", "casque_ferme", "casque_scaphandre", "vide_meurtriere", "vide_hublots", "vide_ogive", "vide_combat", "vide_grille", "vide_mortuaire")          # cachent entièrement le visage
COIFFES = {k: globals()[k] for k in (
    "shako bicorne tricorne bonnet_poil kepi casque_pointe casque_crete casque_plat casque_acier casque_rond casque_moderne casque_cimier "
    "casquette casquette_souple calot beret chapka papakha fez turban chapeau casque_colonial bob morion chapel_fer heaume casque_ferme capuche casque_joues casque_scaphandre bandana chech mitre vide_meurtriere vide_hublots vide_ogive vide_combat vide_grille vide_mortuaire "
    "casque_para casque_bol casque_tankiste rogatywka kabalak bonnet_marin casque_vol").split()}
