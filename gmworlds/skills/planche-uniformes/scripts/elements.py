"""Éléments interchangeables d'une veste : cols, manches, poignets, fermetures, poches, bas. Même repère que corps.py.
Une veste garde son dessin d'origine tant que la fiche ne demande pas un élément ; chaque élément remplace alors la partie correspondante."""
from dessin.base import *

COMPOSABLES = ("tunique", "vareuse", "treillis", "bras_de_chemise", "capote", "manteau_cuir", "blouson", "gymnasterka", "blouse_saut", "veste_matelassee")
A_MANCHES = COMPOSABLES + ("habit", "justaucorps", "dolman", "gambison", "combinaison")
COLS = ("droit", "rabattu", "ouvert", "haut", "pointes_longues", "fourrure", "roule", "rond", "marin", "grands_revers", "capuche")
MANCHES = ("droite", "ample", "raglan", "bouffante", "creves", "retroussee", "courte", "matelassee", "renfort", "poche")
POIGNETS = ("ourlet", "droit", "pointe", "patte", "deux_boutons", "chemise", "tricot", "sangle", "fourrure", "mousquetaire")
FERMETURES = ("boutons", "double", "cachee", "zip", "zip_biais", "patte_courte", "brandebourgs", "plastron", "lacage", "agrafes", "cote", "portefeuille")
POCHES = ("sans", "quatre", "poitrine", "hanches", "rabats", "rabats_hanches", "fentes", "zip", "cargo", "cartouches")
BAS = ("taille", "elastique", "hanches", "cuisse", "genou", "mollet", "jupe", "pans", "fendu", "chemise", "basques")
OURLETS = ("droit", "revers", "sous_pied", "resserre")
SANS_POIGNET = ("retroussee", "courte")
HAUT_FERMETURE = {"ouvert": 236, "grands_revers": 262, "capuche": 206, "marin": 264, "pointes_longues": 200, "rabattu": 196, "fourrure": 214}      # où commence la fermeture selon le col

CONTOUR = "M22,152C40,166 76,172 104,184C112,188 116,198 118,212C124,280 134,360 140,432C130,440 114,440 98,437L92,436L74,350L70,236L60,190Z"


def controle(t, nom, valeur, liste, types):
    if valeur is None:
        return
    if valeur not in liste:
        raise Erreur(f"{nom} : {valeur!r} inconnu. Valeurs : {', '.join(liste)}")
    if t not in types:
        raise Erreur(f"La veste « {t} » ne change pas de {nom}. Vestes possibles : {', '.join(types)}")


def bord(y):
    return 107 + 33 * ((y - 190) / 245) ** .8 if y > 190 else 107


def bande(y0, y1, grow, fill, sw=D + .6):
    return P(f"M74,{y0-6}L{bord(y0)+grow:.0f},{y0}L{bord(y1)+grow:.0f},{y1}C{bord(y1)-12:.0f},{y1+7} 110,{y1+6} 74,{y1-2}Z", fill, sw)


def boucles(pts, ctx, c):
    """Petites boucles de fourrure ou d'astrakan."""
    return L("".join(f"M{x-4},{y}q4,-5 8,0" for x, y in pts), F, ctx.ton(c, .6))


# ---------------------------------------------------------------- cols
def col(ctx, nom, o, c, cc, pas):
    """Cols ajoutés à ceux d'origine (droit, rabattu, ouvert). cc = couleur du col."""
    k = ctx.c(cc)
    if nom == "haut":
        s = P("M-28,132C-14,147 14,147 28,132L31,164C15,183 4,186 0,190C-4,186 -15,183 -31,164Z", k)
        s += L("M0,146V189", D) + (L("M-28,134C-13,149 13,149 28,134", 2.6, ctx.c(pas)) if pas else "")
        if o("pattes_col"):
            s += mir(P("M9,152L27,142L29,164L11,177Z", ctx.c(o("pattes_col")), D))
        return s
    if nom == "pointes_longues":
        s = P("M-22,150L0,190L22,150C10,162 -10,162 -22,150Z", ctx.c(o("chemise", c)), D)
        s += mir(P("M23,144C35,151 42,163 47,180L29,226L0,172L20,156Z", k, D + .6))
        return s + (mir(L("M47,180L29,226L1,173", 2.4, ctx.c(pas))) if pas else "")
    if nom == "fourrure":
        q = o("fourrure", "brun")
        s = P("M-22,150L0,206L22,150C10,162 -10,162 -22,150Z", ctx.c(o("chemise", c)), D)
        s += mir(P("M22,142C46,146 66,162 70,184C62,206 38,220 14,224L0,204L19,158Z", ctx.c(q), T))
        return s + mir(boucles(((34, 158), (50, 168), (32, 176), (56, 184), (40, 194), (22, 196), (24, 212), (46, 206)), ctx, q))
    if nom == "roule":
        s = P("M-28,136C-12,150 12,150 28,136L31,168C14,186 -14,186 -31,168Z", k)
        return s + L("M-29,152C-12,167 12,167 29,152" + "".join(f"M{x},{168-abs(x)*.42:.0f}V{180-abs(x)*.36:.0f}" for x in range(-22, 23, 9)), F, ctx.ton(cc, .6))
    if nom == "rond":
        nu = getattr(ctx, "peau", PEAUX["claire"])
        return P("M-25,146C-20,176 20,176 25,146Z", ctx.c(nu), 0) + P("M-26,147C-18,174 18,174 26,147L33,153C22,188 -22,188 -33,153Z", k, D + .6)
    if nom == "marin":
        ray = ctx.c(o("rayures", "blanc"))
        s = P("M-24,150L0,250L24,150C10,164 -10,164 -24,150Z", ctx.c(o("chemise", "blanc")), D) + L("M-17,180H17M-13,196H13M-9,212H9M-6,226H6", 3.4, ctx.c(o("rayures_maillot", "bleu")))
        return s + mir(P("M22,146L64,168C64,186 60,202 56,212L4,268L0,246L12,190Z", k, D + .6) + L("M58,172C58,186 55,198 51,208L5,258M52,170C52,184 49,195 46,203L8,246", 1.8, ray))
    if nom == "grands_revers":     # large col et revers couvrant la poitrine
        ch, cr = ctx.c(o("chemise", "kaki")), o("cravate", "noir")
        pc = pas or o("passepoil_col")
        s = P("M-24,150L0,232L24,150C10,164 -10,164 -24,150Z", ch, D) + (P("M-7,172H7L5,184L8,214L0,226L-8,214L-5,184Z", ctx.c(cr), D) if cr else "") + mir(P("M22,148L0,170L8,184L27,164Z", ch, D))
        s += mir(P("M27,146C44,156 58,172 66,196L46,204L58,216L0,262L-2,240L18,190Z", ctx.c(o("revers", c)), D + .6) + P("M24,145C44,150 64,164 74,186L66,206L46,204L20,178Z", k, D + .6))
        if pc:
            s += mir(L("M46,204L66,206L74,186C64,166 46,152 30,147", 2.6, ctx.c(pc)))
        return s + (mir(P("M40,166L62,180L58,196L38,180Z", ctx.c(o("pattes_col")), F)) if o("pattes_col") else "")
    if nom == "capuche":           # capuche rabattue autour du cou, cordon
        s = P("M-22,150L0,200L22,150C10,162 -10,162 -22,150Z", ctx.c(o("chemise", c)), D)
        s += mir(P("M20,142C44,138 70,150 80,172C70,190 42,204 10,210L0,196L18,160Z", k, T) + L("M28,150C48,152 62,160 68,172C56,184 36,192 14,198", D, ctx.ton(cc, .6)))
        return s + mir(L("M9,204C10,220 8,232 12,246", 4.4) + L("M9,204C10,220 8,232 12,246", 2, ctx.c("toile")))
    raise Erreur(f"Col inconnu : {nom!r}. Types : {', '.join(COLS)}")


# ---------------------------------------------------------------- manches (bras pendant) et style du bras plié
def manche(ctx, nom, o, coul):
    """(bras pendant, dessin posé sur le buste). coul = couleur des manches. Remplit ctx.manche pour les bras pliés."""
    k, pli, nu = ctx.c(coul), ctx.ton(coul, .75), getattr(ctx, "peau", PEAUX["claire"])
    base = P(CONTOUR, k) + L("M104,214C110,280 118,350 122,404", F, pli)
    ep, dessus = "", ""
    if nom == "ample":
        m = P("M22,152C40,166 76,172 106,184C120,191 127,206 131,236C140,300 154,356 154,402C153,422 146,432 140,434C130,440 110,440 97,436C87,430 80,416 79,400L72,350L70,236L60,190Z", k)
        m += L("M112,214C122,290 134,350 138,404M96,392C104,402 106,414 106,428M120,390C124,404 124,416 122,430M140,394C140,408 138,418 135,428", F, pli)
    elif nom in ("retroussee", "courte"):
        y = 300 if nom == "retroussee" else 262
        m = P(CONTOUR, ctx.c(nu)) + L("M98,326C108,332 118,330 126,324", F, ctx.ton(nu, .7))
        if getattr(ctx, "mains_nues", False):           # peau continue du bras à la main
            m += P("M102,426L137,427L136,444L103,444Z", ctx.c(nu), 0)
        x = bord(y)
        m += P(f"M22,152C40,166 76,172 104,184C112,188 116,198 118,212L{x+3:.0f},{y}L72,{y+4}L70,236L60,190Z", k)
        m += bande(y - 4, y + 22, 6, ctx.c(o("doublure", coul))) + L(f"M74,{y+8}L{x+8:.0f},{y+12}", F, pli) if nom == "retroussee" else L(f"M72,{y-4}L{x+2:.0f},{y-9}", F, pli)
    elif nom in ("bouffante", "creves"):
        ep = P("M60,186C78,164 114,166 134,192C150,220 144,264 124,282C104,292 84,286 71,270L70,236Z", k)
        if nom == "creves":
            q = ctx.c(o("couleur_creves", "or"))
            ep += "".join(P(f"M{x},{y0}C{x+w+5},{(y0+y1)//2-14} {x+w+5},{(y0+y1)//2+14} {x+dx},{y1}C{x-6},{(y0+y1)//2+10} {x-6},{(y0+y1)//2-14} {x},{y0}Z", q, D) for x, y0, y1, w, dx in ((92, 186, 276, 2, 2), (110, 188, 278, 3, 1), (128, 200, 266, 3, -4)))
        else:
            ep += L("M88,190C92,214 92,244 88,272M106,184C114,212 114,248 108,280M124,196C132,218 131,244 124,268", F, pli)
        m = base + ep
    else:
        m = base
        if nom == "matelassee":
            m += "".join(L(f"M76,{y}L{bord(y):.0f},{y+7}", F, ctx.ton(coul, .55)) for y in range(222, 396, 24))
        elif nom == "renfort":
            m += P("M78,292C96,300 114,298 127,288L133,350C118,360 96,362 80,356Z", ctx.c(o("couleur_renforts", "cuir")), D)
        elif nom == "poche":
            ep = P("M88,214L118,209L125,264L92,270Z", k, D) + P("M85,210L119,204L121,222L88,229Z", k, D) + O(104, 218, 2.4, ctx.c(o("boutons", "or")), F)
            m += ep
        elif nom == "raglan":
            dessus = mir(P("M24,152C44,168 74,172 84,176L80,244C68,218 44,190 24,152Z", k, 0) + L("M24,152C44,190 66,214 80,242", D) + L("M84,178C74,173 44,168 24,152", T))
    ctx.manche = {"forme": nom, "epaule": ep, "nu": nu, "renfort": o("couleur_renforts", "cuir") if nom == "renfort" else None, "doublure": o("doublure", coul) if nom == "retroussee" else None}
    return m, dessus


def poignet(ctx, nom, o, c, par, pas):
    """Poignet du bras pendant ; note le style pour le bras plié. c = couleur de la manche, par = couleur du parement."""
    k, bt = ctx.c(par), ctx.c(o("boutons", "or"))
    ctx.poignet = {"forme": nom, "couleur": par, "bouton": bt, "pas": pas}
    lis_ = lambda y, g=4: L(f"M80,{y-4}L{bord(y)+g:.0f},{y+2}", 2.8, ctx.c(pas)) if pas else ""
    if nom == "ourlet":
        return L("M96,418L139,422", D)
    if nom == "droit":
        return bande(398, 434, 5, k) + lis_(398)
    if nom == "pointe":
        s = P("M74,400L98,398L116,366L133,396L145,399L146,434C132,441 110,440 74,432Z", k, D + .6)
        return s + (L("M78,399L98,398L116,366L133,396L144,399", 2.8, ctx.c(pas)) if pas else "")
    if nom == "patte":
        return bande(402, 434, 5, k) + lis_(402) + P("M106,380H127V430H106Z", ctx.c(o("pattes_parements", c)), D) + "".join(O(116.5, y, 2.6, bt, F) for y in (388, 404, 420))
    if nom == "deux_boutons":
        return bande(396, 434, 5, k) + lis_(396) + O(108, 420, 3, bt, F) + O(126, 421, 3, bt, F)
    if nom == "chemise":
        return bande(414, 435, 1, k) + O(124, 426, 2.6, bt, F)
    if nom == "tricot":
        return bande(408, 435, -2, k) + L("".join(f"M{x},{408+(x-84)*.06:.0f}l3,26" for x in range(94, 138, 7)), F, ctx.ton(par, .6))
    if nom == "sangle":
        return L("M94,428L140,431", F) + P("M88,402L139,404L141,417L90,415Z", k, D) + P("M116,400H130V420H116Z", "none", D, "none") + L("M116,401H129V419H116Z", 2.6, ctx.c("acier"))
    if nom == "fourrure":
        q = o("fourrure", "brun")
        ctx.poignet["couleur"] = q
        return bande(394, 437, 9, ctx.c(q), T) + boucles(((94, 408), (112, 406), (130, 410), (102, 420), (122, 422), (142, 422), (96, 432), (114, 434), (134, 434)), ctx, q)
    # mousquetaire : grand parement retourné du XVIIIe siècle
    return bande(362, 424, 15, k) + lis_(362, 14) + "".join(O(x, 384 + (x - 90) * .06, 3, bt, F) for x in (92, 110, 128, 146)) + L("M96,430L139,434", D)


# ---------------------------------------------------------------- fermetures
def fermeture(ctx, nom, o, c, colt, y1, pas):
    """Dessin entre le col et y1 (bas du devant)."""
    b, k = ctx.c(o("boutons", "or")), ctx.c(c)
    y0 = HAUT_FERMETURE.get(colt, 190)
    if y0 > 230 and nom in ("plastron", "cote", "patte_courte"):
        raise Erreur(f"Fermeture « {nom} » : elle monte jusqu'au cou et demande un col fermé (droit, rabattu, haut, roulé…), pas « {colt} ».")
    btn = lambda x, y, r=3.4: O(x, y, r, b, F)
    pas_ = 28
    haut = list(range(y0 + 18, 342, pas_))                            # au-dessus de la ceinture
    suite = [y for y in (392, 440, 492) if y < y1 - 24]               # manteaux
    ligne = L(f"M4,{y0-4}V{y1}", D) + (L(f"M4,{y0-2}V{y1-2}", 2.4, ctx.c(pas)) if pas else "")
    if nom == "boutons":
        return ligne + "".join(btn(0, y) for y in haut + suite)
    if nom == "double":
        g = L(f"M30,{y0+2}C38,260 32,330 28,{min(y1, 380)}V{y1}", D)
        return g + "".join(btn(x, y) for y in haut + suite for x in (-27, 25))
    if nom == "cachee":
        return ligne + L(f"M17,{y0+8}V{y1-4}", F, ctx.ton(c, .62)) + (btn(9, y0 + 8, 2.8) if y0 < 230 else "")
    zip_ = lambda d: L(d, 5) + L(d, 2.2, ctx.c(o("couleur_zip", "acier")))
    if nom == "zip":
        return zip_(f"M0,{y0-2}V{y1-4}") + P(f"M-3,{y0+8}H3V{y0+20}H-3Z", ctx.c("acier"), F)
    if nom == "zip_biais":
        x = 30 if y0 < 230 else 12
        return zip_(f"M{x},{y0+2}L40,270V{y1-4}") + P("M37,276H43V290H37Z", ctx.c("acier"), F)
    if nom == "patte_courte":
        return P(f"M-9,{y0-4}H9V300L0,308L-9,300Z", k, D) + "".join(btn(0, y, 2.8) for y in range(y0 + 16, 292, 30))
    if nom == "brandebourgs":
        br = ctx.c(o("brandebourgs", "or"))
        ys = range(max(212, y0 + 14), 345, 22)
        return ligne + "".join(L(f"M-46,{q-4}L0,{q}L46,{q-4}", 7.5) + L(f"M-46,{q-4}L0,{q}L46,{q-4}", 4.4, br) + O(-47, q - 4, 3.6, br, F) + O(47, q - 4, 3.6, br, F) for q in ys) + "".join(btn(0, q, 3) for q in ys)
    if nom == "plastron":
        q = o("plastron", None) or o("parements", None) or ctx.ton(c, .75)
        s = P("M-22,172C-46,190 -52,216 -46,250L-32,346H32L46,250C52,216 46,190 22,172Z", ctx.c(q), D + .6)
        if pas:
            s += L("M-22,173C-46,190 -52,216 -46,250L-32,344M32,344L46,250C52,216 46,190 22,173", 2.4, ctx.c(pas))
        return s + mir("".join(btn(38 if y < 300 else 33, y) for y in (212, 240, 268, 296, 322))) + (L(f"M4,346V{y1}", D) if y1 > 352 else "")
    if nom == "lacage":
        ys = list(range(y0 + 10, 336, 17))
        z = "".join(f"M-9,{y}L9,{y+14}M9,{y}L-9,{y+14}" for y in ys)
        return P(f"M-7,{y0-2}H7V{ys[-1]+22}H-7Z", ctx.c(o("chemise", "creme")), D) + L(z, 4.6) + L(z, 2.4, ctx.c(o("couleur_lacet", "cuir_clair"))) + (L(f"M0,{ys[-1]+22}V{y1}", D) if y1 > 362 else "")
    if nom == "agrafes":
        m = ctx.c(o("couleur_agrafes", "argent"))
        return ligne + "".join(P(f"M-16,{y-4}H-3V{y+4}H-16ZM5,{y-4}H18V{y+4}H5Z", m, D) + L(f"M-4,{y}H7", 2.6) for y in haut + suite)
    if nom == "portefeuille":        # pan croisé presque jusqu'au flanc, boutons cachés (équipages de blindés)
        h = {"grands_revers": 262, "ouvert": 236}.get(colt, y0)
        d = f"M0,{h}C-24,{h+18} -40,{h+34} -44,{h+58}V{y1-2}"
        return L(d, D + .6) + (L(d, 2.2, ctx.c(pas)) if pas else "") + L(f"M-36,{h+60}V{y1-6}", F, ctx.ton(c, .62)) + "".join(btn(x, y, 3) for x, y in ((40, 236), (46, 262), (50, 290)) if colt in ("grands_revers", "ouvert"))
    # cote : boutonnée sur le côté, à la cosaque
    d = f"M20,168C34,186 42,206 43,232V{y1}"
    return L(d, D) + (L(d, 2.4, ctx.c(pas)) if pas else "") + "".join(btn(x, y, 3) for x, y in ((28, 184), (37, 208), (37, 236), (37, 266), (37, 296), (37, 326)))


# ---------------------------------------------------------------- poches
BASSES = ("quatre", "hanches", "rabats", "rabats_hanches", "fentes", "cargo")


def poches(ctx, nom, o, c, y, plaquee):
    """y = bas de la veste ; plaquee(x, y, l, h) dessine une poche plaquée à soufflet."""
    if nom == "sans":
        return ""
    if nom in BASSES and y < 462:
        raise Erreur(f"Poches « {nom} » : la veste s'arrête trop haut pour des poches de hanche. Choisir un bas plus long, ou des poches de poitrine.")
    k, bt = ctx.c(o("couleur_poches", c)), ctx.c(o("boutons", "or"))
    rabat = lambda x, yy, l: P(f"M{x},{yy}H{x+l}V{yy+14}L{x+l/2},{yy+22}L{x},{yy+14}Z", k, D) + O(x + l / 2, yy + 13, 2.7, bt, F)
    if nom == "quatre":
        return mir(plaquee(24, 236, 40, 52) + plaquee(26, 394, 50, 62))
    if nom == "poitrine":
        return mir(plaquee(24, 236, 40, 52))
    if nom == "hanches":
        return mir(plaquee(24, 390, 56, 66))
    if nom == "rabats":
        return mir(rabat(24, 240, 42) + rabat(28, 400, 50))
    if nom == "rabats_hanches":
        return mir(P("M34,414L88,406L90,428L36,438Z", k, D))
    if nom == "fentes":
        return mir(P("M44,436L74,392L82,398L52,442Z", k, D))
    if nom == "zip":
        return mir(L("M24,236L58,266", 5) + L("M25,237L57,265", 2, ctx.c("acier")) + O(60, 268, 3.4, ctx.c("acier"), F))
    if nom == "cargo":
        return mir(P("M20,232L66,222L70,284H22Z", k, D) + P("M18,226L68,214L70,236L20,246Z", k, D) + P("M30,398H80L84,452H32Z", k, D) + P("M28,392H80L82,410H28Z", k, D))
    # cartouches : tubes de poitrine à la cosaque
    q = ctx.c(o("couleur_cartouches", "argent"))
    return mir(P("M20,250L70,238L72,268L22,280Z", k, D) + "".join(P(f"M{x},{y0}h7v32h-7Z", ctx.c("cuir"), F) + P(f"M{x},{y0-6}h7v9h-7Z", q, F) for x, y0 in ((23, 244), (32.5, 242), (42, 240), (51.5, 238), (61, 236))))


# ---------------------------------------------------------------- bas de veste
def bas(ctx, nom, o, c, pas):
    """Coupe du bas. Dictionnaire : d (contour du buste sous la taille), y (ourlet), yc (bas du devant), avant (sous le buste), dessus, arriere."""
    k, fonce = ctx.c(c), ctx.ton(c, .62)
    droite = lambda y, w: f"C{76+.2*(w-76):.0f},{346+.36*(y-346):.0f} {76+.7*(w-76):.0f},{346+.62*(y-346):.0f} {w},{y}"
    gauche = lambda y, w: f"C-{76+.7*(w-76):.0f},{346+.62*(y-346):.0f} -{76+.2*(w-76):.0f},{346+.36*(y-346):.0f} -76,346"
    r = {"avant": "", "dessus": "", "arriere": ""}
    if nom == "taille":
        r.update(d="L78,378C30,390 -30,390 -78,378L-76,346", y=384, yc=354)
        r["dessus"] = P("M-77,350C-30,362 30,362 77,350L78,378C30,390 -30,390 -78,378Z", ctx.c(o("ceinture", c)), D + .6)
        return r
    if nom == "elastique":
        r.update(d="C92,366 94,384 84,396C40,410 -40,410 -84,396C-94,384 -92,366 -76,346", y=400, yc=384)
        r["dessus"] = P("M-88,384C-40,398 40,398 88,384L82,404C40,418 -40,418 -82,404Z", ctx.c(o("ceinture", ctx.ton(c, .8))), D + .6) + L("".join(f"M{x},{397-abs(x)*.09:.0f}v12" for x in range(-70, 71, 10)) + "M-60,362C-56,372 -56,380 -60,388M60,362C56,372 56,380 60,388M-30,366C-28,376 -28,384 -30,392M30,366C28,376 28,384 30,392", F, fonce)
        return r
    if nom == "chemise":
        r.update(d="C80,390 86,420 88,444C84,476 44,498 0,498C-44,498 -84,476 -88,444C-86,420 -80,390 -76,346", y=470, yc=497)
        r["dessus"] = L("M84,450C78,474 42,491 0,491C-42,491 -78,474 -84,450", F, fonce)
        return r
    if nom == "basques":
        r.update(d="C40,356 12,358 0,360C-12,358 -40,356 -76,346", y=360, yc=358)
        g = ctx.c(o("gilet", "creme"))
        r["avant"] = P("M-70,330H70L72,410C30,424 -30,424 -72,410Z", g) + L("M0,340V419", D) + "".join(O(6, y, 3, ctx.c(o("boutons", "or")), F) for y in (382, 404)) + mir(P("M0,342L76,336C86,400 100,470 108,560L84,568C82,470 56,384 0,358Z", k) + (L("M3,357C56,384 80,470 87,565", 3.4, ctx.c(pas)) if pas else ""))
        return r
    if nom == "jupe":
        y = o("longueur", 570)
        r.update(d=f"C96,400 116,480 124,{y}C60,{y+18} -60,{y+18} -124,{y}C-116,480 -96,400 -76,346", y=y, yc=y + 12)
        r["dessus"] = L("".join(f"M{x},352C{x*1.15:.0f},420 {x*1.45:.0f},500 {x*1.62:.0f},{y+12-abs(x)*.14:.0f}" for x in (-60, -40, -20, 20, 40, 60)), F, fonce)
        r["arriere"] = P(f"M-104,{y-40}H104V{y+4}C40,{y-14} -40,{y-14} -104,{y+4}Z", fonce)
        return r
    if nom == "pans":
        y = o("longueur", 740)
        r.update(d=f"{droite(y, 104)}L62,{y+8}L0,520L-62,{y+8}L-104,{y}{gauche(y, 104)}", y=y, yc=520)
        r["dessus"] = mir(P(f"M0,520L62,{y+8}L94,{y-150}Z", ctx.c(o("doublure", ctx.ton(c, .8))), D + .6) + O(84, y - 146, 4, ctx.c(o("boutons", "or")), F))
        r["arriere"] = P(f"M-90,480H90V{y+4}C40,{y-14} -40,{y-14} -90,{y+4}Z", fonce)
        return r
    if nom == "fendu":
        y = o("longueur", 660)
        r.update(d=f"{droite(y, 110)}C80,{y+9} 50,{y+10} 22,{y+8}C18,560 8,480 0,430C-8,480 -18,560 -22,{y+8}C-50,{y+10} -80,{y+9} -110,{y}{gauche(y, 110)}", y=y, yc=430)
        r["arriere"] = P(f"M-96,430H96V{y+4}C40,{y-14} -40,{y-14} -96,{y+4}Z", fonce)
        r["dessus"] = mir(L(f"M107,{y-10}C78,{y} 50,{y+1} 22,{y-2}", F, fonce))
        return r
    y0, w = {"hanches": (500, 96), "cuisse": (600, 102), "genou": (700, 106), "mollet": (790, 108)}[nom]
    y = o("longueur", y0)
    r.update(d=f"{droite(y, w)}C40,{y+14} -40,{y+14} -{w},{y}{gauche(y, w)}", y=y, yc=y + 9)
    r["dessus"] = L(f"M-{w-3},{y-10}C-40,{y+3} 40,{y+3} {w-3},{y-10}", F, fonce) + (L(f"M-{w-2},{y-3}C-40,{y+9} 40,{y+9} {w-2},{y-3}", 2.8, ctx.c(pas)) if pas else "")
    if y > 540:
        r["arriere"] = P(f"M-90,{y-40}H90V{y+4}C40,{y-14} -40,{y-14} -90,{y+4}Z", fonce)
    return r


# ---------------------------------------------------------------- bras pliés
def avant_bras(ctx, q, d, man):
    """Avant-bras plié selon la manche et le poignet choisis. q(t, l) = point à la fraction t du coude à la main, l unités de côté."""
    st, pg = getattr(ctx, "manche", None) or {}, getattr(ctx, "poignet", None)
    poly = lambda *p: "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in p) + "Z"
    u, fin = 1 / d, max(.55, 1 - 13 / d)
    trait = lambda t, w: "M{:.1f},{:.1f}L{:.1f},{:.1f}".format(*q(t, w), *q(t, -w))
    f, nu = st.get("forme"), ctx.c(st.get("nu", PEAUX["claire"]))
    cx, cy = q(0, 0)
    if f in SANS_POIGNET:
        s = O(cx, cy, 19, nu, T) + P(poly(q(0, 19), q(fin, 13), q(fin, -13), q(0, -19)), nu) + f'<circle cx="{cx}" cy="{cy}" r="16.7" fill="{nu}"/>'
        if f == "retroussee":
            r = ctx.c(st["doublure"])
            s = O(cx, cy, 21, man, T) + P(poly(q(0, 19), q(fin, 13), q(fin, -13), q(0, -19)), nu) + P(poly(q(0, 21), q(8 * u, 21), q(8 * u, -21), q(0, -21)), man, 0) + f'<circle cx="{cx}" cy="{cy}" r="18.7" fill="{man}"/>' + P(poly(q(8 * u, 23), q(30 * u, 22), q(30 * u, -22), q(8 * u, -23)), r, D + .6) + L(trait(19 * u, 20), F)
        return s
    g, m = (25, 23) if f == "ample" else (21, 16)
    s = O(cx, cy, g, man, T) + P(poly(q(0, g), q(fin - (10 * u if f == "ample" else 0), m), q(fin, 14 if f == "ample" else m), q(fin, -14 if f == "ample" else -m), q(fin - (10 * u if f == "ample" else 0), -m), q(0, -g)), man) + f'<circle cx="{cx}" cy="{cy}" r="{g-2.3}" fill="{man}"/>'
    if f == "matelassee":
        s += L("".join(trait(i * u, 17) for i in range(18, int(d) - 30, 20)), F)
    if st.get("renfort"):
        s += O(cx, cy, 14, ctx.c(st["renfort"]), D)
    if not pg:
        return s
    k, n = ctx.c(pg["couleur"]), pg["forme"]
    lg, w = {"ourlet": (0, 0), "droit": (24, 20), "patte": (24, 20), "deux_boutons": (28, 20), "chemise": (16, 17), "tricot": (20, 15), "sangle": (0, 0), "fourrure": (32, 24), "mousquetaire": (46, 26), "pointe": (22, 20)}[n]
    if n == "ourlet":
        return s + L(trait(fin - 9 * u, 15), D)
    if n == "sangle":
        return s + P(poly(q(fin - 22 * u, 18), q(fin - 11 * u, 17), q(fin - 11 * u, -17), q(fin - 22 * u, -18)), k, D)
    a = fin - lg * u
    if n == "pointe":
        s += P(poly(q(a, w), q(a - 20 * u, 0), q(a, -w), q(fin, -w + 1), q(fin, w - 1)), k, D + .6)
    else:
        s += P(poly(q(a, w), q(fin, w - 1), q(fin, 1 - w), q(a, -w)), k, D + .6)
    if pg["pas"] and n in ("droit", "patte", "deux_boutons", "mousquetaire"):
        s += L(trait(a, w - 1), 2.8, ctx.c(pg["pas"]))
    bt = lambda t, l: O(*(round(v, 1) for v in q(t, l)), 2.6, pg["bouton"], F)
    if n == "tricot":
        s += L("".join("M{:.1f},{:.1f}L{:.1f},{:.1f}".format(*q(a, l), *q(fin, l)) for l in range(-10, 11, 5)), F)
    elif n in ("deux_boutons", "patte"):
        s += bt(fin - 12 * u, 8) + bt(fin - 12 * u, -8)
    elif n == "chemise":
        s += bt(fin - 8 * u, 6)
    elif n == "mousquetaire":
        s += "".join(bt(a + 14 * u, l) for l in (-16, -5, 6, 17))
    elif n == "fourrure":
        s += boucles([tuple(round(v) for v in q(a + i * u, l)) for i, l in ((8, -12), (8, 6), (20, -4), (20, 14), (26, -14))], ctx, pg["couleur"])
    return s


def haut_bras(ctx, haut, man):
    """Haut du bras plié : manche courte, épaule bouffante ou poche."""
    st = getattr(ctx, "manche", None) or {}
    if st.get("forme") == "courte":
        i, nu = ctx.uid(), ctx.c(st["nu"])
        ctx.defs.append(f'<clipPath id="{i}"><rect x="0" y="100" width="220" height="162"/></clipPath>')
        return haut.replace(f'fill="{man}"', f'fill="{nu}"') + G(haut, "", f'clip-path="url(#{i})"') + L("M72,262H126", T)
    return haut + st.get("epaule", "")


# ---------------------------------------------------------------- bas de pantalon
def ourlet(ctx, nom, k, c):
    if nom == "revers":
        return P("M14,896H85L82,922C60,934 32,934 16,924Z", k, D + .6)
    if nom == "sous_pied":
        return L("M22,920L30,966M78,918L58,968", 5) + L("M22,920L30,966M78,918L58,968", 2.6, ctx.ton(c, 1.5 if ctx.plat(c) < "#70" else .8))
    if nom == "resserre":
        return P("M13,872C30,884 66,884 84,872L78,914C58,926 34,926 19,916Z", k, D + .6) + L("M30,882L32,918M46,884V921M62,882L60,918", F, ctx.ton(c, .62))
    return ""
