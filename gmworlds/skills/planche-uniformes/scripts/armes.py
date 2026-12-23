"""Armes. Repère horizontal : crosse à x=0, bouche vers +x, axe du canon y=0, dessous = +y.
Chaque fonction renvoie (svg, longueur, categorie)."""
from dessin.base import *
from dessin.drapeau import dimensions, emblem, drapeau as _drap


def _baionnette(ctx, x, m, L_=128):
    return P(f"M{x-6},4L{x+22},4L{x+L_-26},5L{x+L_},11L{x+L_-34},14L{x+22},14L{x-6},14Z", m, D) + L(f"M{x+22},9.5L{x+L_-30},9.5", F, "#77797c") + P(f"M{x-8},-2h9v20h-9z", m, D)


def fusil(ctx, o):
    """Fusil à verrou, début XXe."""
    b, m = ctx.c(o("bois", "bois")), ctx.c(o("metal", "acier"))
    g = ctx.ton(o("bois", "bois"), .72)
    ca = o("carabine", False)
    e = 400 if ca else 478
    s = P("M0,16L4,58L12,60C46,50 74,36 104,30L118,31C126,31 132,28 140,26L250,22L%d,13L%d,1L172,0L150,3L132,-1C118,2 104,3 92,5Z" % (e - 60, e - 60), b)
    s += P("M0,16L4,58L12,60L7,15Z", m, D)
    s += P(f"M{e-62},-3H{e}V6H{e-62}Z", m, D) + P(f"M{e-66},-5h12v20h-12z", m, D) + P("M250,-3h10v27h-10z", m, D)
    s += P("M140,-6H214V6H140Z", m, D) + P("M150,20H196L192,33H156Z", m, D)
    s += L("M122,29C122,46 148,46 150,28", D) + L("M134,30L131,39", D)
    s += P("M146,-4L139,12L145,14L154,-3Z", m, D) + O(141, 16, 6, m)
    s += P(f"M{e-14},-3v-10h5v10z", m, D) + P("M222,-3l4,-7h14v7z", m, D)
    s += L("M20,48C50,40 76,28 100,23", F, g)
    if o("baionnette", True):
        s = _baionnette(ctx, e - 4, m) + s
    if o("lunette", False):
        s += P("M136,-26H150L156,-23H204L212,-27H228V-11H212L204,-15H156L150,-12H136Z", ctx.c("noir"), D) + P("M162,-15h7v9h-7zM196,-15h7v9h-7z", m, D)
    return s, e + (120 if o("baionnette", True) else 0), "longue"


def mousquet(ctx, o):
    """Mousquet à silex / à percussion."""
    b, m = ctx.c(o("bois", "bois")), ctx.c(o("metal", "acier"))
    g = ctx.c(o("garnitures", "laiton"))
    s = P("M-0,14L6,60L16,60C44,42 78,32 108,28L150,26L490,12V0L170,-1L140,1C122,4 110,2 96,4C60,8 30,12 0,14Z", b)
    s += P("M0,14L6,60L15,60L8,13Z", g, D) + P("M170,-5H530V3H170Z", m, D)
    for x in (300, 392, 474):
        s += P(f"M{x},-7h11v{24-(x-300)//28}h-11z", g, D)
    s += L("M124,27C124,46 152,46 154,25", D, NOIR) + L("M138,27L134,38", D)
    s += P("M132,6H186L180,18H140Z", m, D) + P("M150,8C142,-4 140,-14 148,-20L158,-18L154,-12L160,4Z", m, D) + P("M172,-4L180,-18L186,-17L182,-2Z", m, D)
    if o("baionnette", True):
        s = P("M516,5H546C552,5 552,12 560,12L676,8L556,18C546,18 544,14 540,12H516Z", m, D) + s
    return s, 530 + (130 if o("baionnette", True) else 0), "longue"


def fusil_assaut(ctx, o):
    c, d = ctx.c(o("couleur", "noir")), ctx.c(o("garniture", o("couleur", "noir")))
    h = ctx.ton(o("couleur", "noir"), 1.22)
    s = P("M300,-4H392V4H300Z", c, D) + P("M388,-7h22v14h-22z", c, D) + P("M352,-2L348,-22H356L362,-2Z", c, D)
    s += P("M0,-8L4,36L14,38L60,20L96,16V-6H14Z", d) + L("M24,2H88", F, h)
    s += P("M94,-10H214V18H94Z", c) + P("M210,-9H314V13H210Z", d) + L("M226,2H300M226,7H300", F, h)
    s += P("M106,18L88,58L108,62L126,18Z", d, D) + L("M128,18C130,34 150,34 152,18M138,20L134,28", D)
    s += (P("M162,18L170,62C174,76 180,84 188,92L208,82C198,66 194,44 192,18Z", c, D) + L("M178,24L188,76", F, h)) if o("chargeur", "courbe") == "courbe" else P("M164,18L168,78H194L190,18Z", c, D)
    s += L("M108,6H150M160,-2H206V9H160Z", F, h)
    if o("optique", True):
        s += P("M132,-28H186V-14H178V-10H142V-14H132Z", c, D) + L("M182,-25V-17", D, ctx.c("#6fa6b8"))
    if o("lance_grenades", False):
        s += P("M222,13H300V32H222Z", c, D)
    if o("silencieux", False):
        s += P("M386,-10H456V10H386Z", c, D)
    return s, 410, "assaut"


def mitraillette(ctx, o):
    b, m = ctx.c(o("bois", "bois")), ctx.c(o("metal", "gris_fonce"))
    s = P("M0,8L4,46L14,48L74,26L150,22V4L70,2Z", b) + P("M96,-10H236V8H96Z", m) + P("M232,-8H312V6H232Z", m, D) + P("M308,-4H330V3H308Z", m, D)
    s += "".join(P(f"M{x},-4h9v6h-9z", NOIR, 0) for x in range(242, 302, 16)) + P("M318,-4V-16H325V-4Z", m, D)
    s += L("M112,22C112,38 134,38 136,22M124,23L121,31", D)
    s += (O(176, 30, 27, m, T) + O(176, 30, 9, "none", F)) if o("chargeur", "droit") == "tambour" else P("M164,8H186V86H164Z", m, D)
    return s, 330, "assaut"


def mitrailleuse(ctx, o):
    c, b = ctx.c(o("couleur", "gris_fonce")), ctx.c(o("bois", "bois"))
    s = P("M0,-6L2,40L16,40L84,14V-8Z", b) + P("M82,-14H214V14H82Z", c) + P("M210,-9H400V7H210Z", c) + P("M396,-4H452V3H396Z", c, D) + P("M448,-8h20v15h-20z", c, D)
    s += "".join(O(x, -1, 4.4, NOIR, 0) for x in range(228, 394, 20)) + P("M96,14L86,50L104,53L116,14Z", b, D) + L("M118,14C118,32 142,32 144,14", D)
    s += O(176, 34, 27, c, T) + O(176, 34, 15, "none", F) + P("M404,3L352,66L360,70L414,6Z", c, D) + P("M436,-4V-20H443V-4Z", c, D)
    return s, 468, "longue"


def fusil_energie(ctx, o):
    c, l, d = ctx.c(o("couleur", "gris_fonce")), ctx.c(o("lueur", "#59d0e0")), ctx.c(o("garniture", "noir"))
    s = P("M0,-14L6,40H30L64,18L104,20V-16H40Z", d) + P("M96,-20H262L282,-6V16H96Z", c) + P("M278,-12H398L410,-4V8L398,14H278Z", c)
    s += P("M112,-10H246V-3H112Z", l, D) + "".join(P(f"M{x},-7h12v15h-12z", l, D) for x in (296, 320, 344, 368)) + P("M110,18L96,60L118,64L132,18Z", d, D)
    s += P("M178,16H226L220,62H188Z", d, D) + L("M194,30H214M195,42H213", D, l) + L("M134,18C136,34 160,34 162,18", D) + P("M150,-20V-36H214V-20Z", d, D) + P("M406,-6h16v16h-16z", d, D)
    return s, 422, "assaut"


def fusil_laser(ctx, o):
    """Fusil laser robuste : cellule d'énergie, manchon à ailettes. canon = court | normal | long."""
    b, c, l = ctx.c(o("bois", "bois")), ctx.c(o("metal", "gris_fonce")), ctx.c(o("lueur", "#e0573a"))
    cl = ctx.ton(o("metal", "gris_fonce"), 1.3)
    n = {"court": 34, "normal": 92, "long": 206}.get(o("canon", "normal"))
    if n is None:
        raise Erreur("fusil_laser : canon = court, normal ou long.")
    s = P("M0,-8L3,40L16,42L40,22L92,18V-6L30,-10Z", b) + P("M0,-8L3,40L11,41L8,-9Z", c, D)
    s += P(f"M268,-6H{282+n}V6H268Z", c, D) + P(f"M{278+n},-10h20v20h-20z", c, D) + L(f"M{298+n},-6V6", 3, l)
    s += "".join(P(f"M{x},-12h7v24h-7z", c, D) for x in range(276, 276 + min(n, 90) - 20, 14))
    s += P("M88,-15H206L212,-8V18H88Z", c) + P("M204,-11H272V15H204Z", b) + L("M214,-3H262M214,5H262", F)
    s += P("M100,18L86,56L105,60L120,18Z", b, D) + L("M120,18C122,34 144,34 146,18M131,20L128,29", D)
    s += P("M154,18H190L186,58H160Z", c, D) + P("M161,28H184V35H161Z", l, F) + L("M100,-6H140M100,1H140", F, cl) + P("M152,-8H196V8H152Z", ctx.c("noir"), F) + "".join(P(f"M{x},-5h4v10h-4z", l, 0) for x in (157, 166, 175, 184))
    s += P("M96,-15V-24H104V-15ZM196,-15V-22H203V-15Z", c, D)
    if o("lunette", o("canon", "normal") == "long"):
        s += P("M112,-36H124L130,-33H176L182,-37H194V-21H182L176,-25H130L124,-22H112Z", ctx.c("noir"), D) + P("M136,-25h6v10h-6zM166,-25h6v10h-6z", c, D)
    L_ = 298 + n
    if o("baionnette", False):
        s = _baionnette(ctx, L_ - 16, ctx.c("acier"), 112) + s
        L_ += 96
    return s, L_, "assaut"


def lance_flammes(ctx, o):
    c, k = ctx.c(o("couleur", "gris_fonce")), ctx.c(o("garniture", "laiton"))
    s = P("M0,-8H70V8H0Z", c, D) + P("M60,-14H190V14H60Z", c) + P("M186,-7H330V7H186Z", c, D) + P("M318,-13H372L384,-20V20L372,13H318Z", c) + "".join(O(x, 0, 3, NOIR, 0) for x in (332, 346, 360))
    s += P("M196,-20H300V-9H196Z", k, D) + P("M296,-18H330L340,-10L330,-8H296Z", k, D) + P("M74,14L62,50L80,54L94,14Z", ctx.c("cuir"), D) + P("M214,7H232V48H214Z", ctx.c("cuir"), D)
    s += L("M94,14C96,32 118,32 120,14", D) + L("M8,8C6,40 -10,54 -34,60", 9) + L("M8,8C6,40 -10,54 -34,60", 5, ctx.c("#4a4a4d"))
    if o("flamme", True):
        s += P("M384,-8C404,-16 410,-4 432,-10C420,0 424,6 406,8C398,12 390,8 384,8Z", ctx.c("orange"), D) + P("M385,-3C396,-7 402,0 414,-2C404,3 396,6 385,4Z", ctx.c("#f3d35a"), 0)
    return s, 400, "assaut"


def fusil_pompe(ctx, o):
    b, m = ctx.c(o("bois", "bois")), ctx.c(o("metal", "gris_fonce"))
    s = P("M0,2L4,46L14,48C50,34 76,24 104,20L104,-2L70,-4Z", b) + P("M160,-9H380V0H160Z", m, D) + P("M160,2H344V13H160Z", m, D) + P("M94,-11H190V17H94Z", m) + P("M224,-1H304V19H224Z", b, D + .6)
    return s + L("M234,2V16M244,2V16M254,2V16M264,2V16M274,2V16M284,2V16M294,2V16", F) + L("M116,17C118,34 142,34 144,17M129,18L126,28", D) + P("M126,-6H166V6H126Z", ctx.c("noir"), F) + P("M370,-9V-15H376V-9Z", m, D), 380, "longue" if o("epaule", False) else "assaut"


def lance_grenades(ctx, o):
    c = ctx.c(o("couleur", "gris_fonce"))
    s = P("M0,-8L4,36L16,38L60,16H96V-8Z", ctx.c(o("bois", "bois"))) + P("M90,-14H146V16H90Z", c) + P("M214,-16H330V12H214Z", c) + P("M322,-20H342V16H322Z", c, D)
    s += P("M142,-34H218V34H142Z", c) + L("M144,-20H216M144,-6H216M144,8H216M144,21H216", D) + P("M100,16L88,54L106,57L120,16Z", ctx.c("noir"), D) + P("M250,12H268V48H250Z", ctx.c("noir"), D) + L("M120,16C122,32 140,32 141,18", D)
    return s + P("M232,-16V-26H242V-16Z", c, D), 342, "assaut"


def pistolet_laser(ctx, o):
    c, l = ctx.c(o("couleur", "gris_fonce")), ctx.c(o("lueur", "#e0573a"))
    s = P("M12,8L0,58L28,62L44,10Z", ctx.c(o("crosse", "bois"))) + P("M4,-14H96L104,-6V10H4Z", c) + P("M100,-6H136V6H100Z", c, D) + "".join(P(f"M{x},-10h6v20h-6z", c, D) for x in (106, 117)) + P("M132,-8h11v16h-11z", c, D)
    return s + P("M46,-7H86V0H46Z", l, F) + L("M44,10C46,30 68,30 70,10M56,11L53,21", D) + L("M12,-9V4M18,-9V4", F), 143, "poing"


def pelle(ctx, o):
    m = ctx.c(o("metal", "acier"))
    return P("M0,-6H210V6H0Z", ctx.c(o("bois", "bois")), D) + P("M-8,-24H8V24H-8Z", ctx.c(o("bois", "bois")), D) + P("M196,-8H236V8H196Z", m, D) + P("M228,-40H290C318,-34 340,-14 346,0C340,14 318,34 290,40H228Z", m) + L("M240,0H316", D, ctx.ton(o("metal", "acier"), .6)), 346, "outil"


def massue(ctx, o):
    m = ctx.c(o("metal", "acier"))
    s = P("M0,-7L200,-12V12L0,7Z", ctx.c(o("bois", "bois")), D) + L("M10,-7V7M20,-7V7M30,-8V8M40,-8V8", D, ctx.c("cuir")) + "".join(P(f"M{x},{q*14}L{x+7},{q*31}L{x+14},{q*14}Z", m, D) for x in (204, 226, 248) for q in (1, -1))
    return s + P("M196,-16H270C282,-10 282,10 270,16H196Z", m) + P("M274,-6L296,0L274,6Z", m, D), 296, "outil"


def pistolet(ctx, o):
    c, b = ctx.c(o("couleur", "gris_fonce")), ctx.c(o("crosse", "bois"))
    return P("M14,8L0,62L28,66L42,14Z", b) + P("M6,-10H128V10H6Z", c) + L("M42,12C44,32 66,32 68,12M56,12L53,22", D) + L("M14,-6V4M20,-6V4M26,-6V4", F) + P("M118,-10V-15H124V-10Z", c, D), 128, "poing"


def sabre(ctx, o):
    m, g = ctx.c(o("lame", "argent")), ctx.c(o("garde", "or"))
    k = 0 if o("droit", False) else 1
    s = P(f"M58,-6C200,{-6-16*k} 320,{-6-8*k} 452,{-1+26*k}C330,{6+4*k} 200,{6-4*k} 58,6Z", m) + L(f"M70,-1C200,{-1-12*k} 300,{-1-7*k} 396,{1+9*k}", F, "#7d8186")
    s += P("M2,-7H56V7H2Z", ctx.c(o("poignee", "noir")), D) + L("M14,-6L18,6M26,-6L30,6M38,-6L42,6", F, g)
    s += L("M4,6C10,34 46,34 56,8", 8) + L("M4,6C10,34 46,34 56,8", 4, g) + P("M52,-14H61V14H52Z", g, D) + O(2, 0, 7, g)
    return s, 452, "blanche"


def epee(ctx, o):
    m, g = ctx.c(o("lame", "argent")), ctx.c(o("garde", "or"))
    return P("M70,-11L430,-8L462,0L430,8L70,11Z", m) + L("M80,0H400", D, "#83878c") + P("M10,-7H66V7H10Z", ctx.c(o("poignee", "cuir")), D) + P("M62,-46H74V46H62Z", g, D) + O(4, 0, 12, g), 462, "blanche"


def _hampe(ctx, o, n):
    return P(f"M0,-4.5H{n}V4.5H0Z", ctx.c(o("bois", "bois")), D) + P("M0,-5.5H26V5.5H0Z", ctx.c("acier"), D)


def lance(ctx, o):
    s = _hampe(ctx, o, 960) + P("M950,-7H972L980,-12L1040,0L980,12L972,7H950Z", ctx.c(o("metal", "acier")), D)
    f = o("flamme")
    if f:
        a, b = (f + f)[:2] if isinstance(f, list) else (f, f)
        s += P("M940,6V48L820,52L846,27L820,6Z", ctx.c(a), D) + P("M940,27V48L820,52L846,27Z", ctx.c(b), D)
    return s, 1040, "hast"


def hallebarde(ctx, o):
    m = ctx.c(o("metal", "acier"))
    return _hampe(ctx, o, 920) + P("M880,-5C872,-34 880,-52 868,-62C900,-60 926,-46 930,-5Z", m) + P("M886,5L896,40L912,5Z", m, D) + P("M914,-8L930,-8L1036,0L930,8L914,8Z", m, D) + P("M874,-7H934V7H874Z", m, D), 1036, "hast"


def baton(ctx, o):
    s = _hampe(ctx, o, 960) + emblem(ctx, {"type": "disque", "couleur": o("couleur", "or")}, 985, 0, 26, D)
    e = o("embleme", "etoile")
    return s + G(emblem(ctx, {"type": e, "couleur": o("couleur_embleme", "rouge")}, 0, 0, 17), "translate(985 0) rotate(90)"), 1012, "hast"


def etendard(ctx, o):
    """Porte-drapeau : reprend le drapeau de la planche si « drapeau » est absent."""
    d = o("drapeau") or ctx.pal.get("_drapeau") or {"type": "bandes", "couleurs": ["blanc", "rouge"]}
    # étoffe flottant vers l'intérieur, donc vue de revers (guindant contre la hampe) ; soldat() la place derrière la tête
    w, h = dimensions(d, 232, 150)
    ctx.etoffe = G(_drap(ctx, dict(d, contour=5), w, h), "translate(1086 -4) rotate(90) scale(-1 1)")
    s = _hampe(ctx, o, 1094) + P("M1090,-6L1104,-11L1140,0L1104,11L1090,6Z", ctx.c("or"), D)
    return s, 1140, "hast"


ARMES = {k: globals()[k] for k in ("fusil", "mousquet", "fusil_assaut", "mitraillette", "mitrailleuse", "fusil_energie",
                                   "fusil_laser", "lance_flammes", "fusil_pompe", "lance_grenades", "pistolet", "pistolet_laser", "sabre", "epee", "lance", "hallebarde", "baton", "etendard", "pelle", "massue")}


def arme(ctx, spec, ou="arme"):
    o = spec if isinstance(spec, Opt) else Opt(spec)
    if o.type not in ARMES:
        raise Erreur(f"{ou} : arme inconnue {o.type!r}. Types : {', '.join(ARMES)}")
    svg, n, cat = ARMES[o.type](ctx, o)
    k = ECHELLE.get(o.type, 1)
    return (G(svg, f"scale({k})") if k != 1 else svg), n * k, cat, o


# Taille réelle : un soldat fait 970 unités pour environ 1,78 m, soit 545 unités par mètre.
# Fusil 1,10 m sans baïonnette, fusil d'assaut 0,85 m, fusil à pompe 0,90 m, mitrailleuse 1,10 m, sabre 0,95 m…
ECHELLE = {"fusil": 1.15, "mousquet": 1.18, "fusil_assaut": 1.13, "fusil_laser": 1.16, "fusil_energie": 1.12, "fusil_pompe": 1.28, "mitraillette": 1.28,
           "mitrailleuse": 1.25, "lance_grenades": 1.22, "lance_flammes": 1.14, "pistolet": 1.1, "pistolet_laser": 1.1, "sabre": 1.12, "epee": 1.12,
           "pelle": 1.08, "massue": 1.12}
# prises de main (poignée : distance et retrait sous l'axe ; fût : idem), avant mise à l'échelle
PRISES = {"fusil": (118, 14, 290, 8), "mousquet": (138, 14, 300, 6), "fusil_assaut": (112, 32, 262, 6), "fusil_laser": (106, 32, 238, 6), "fusil_energie": (116, 32, 334, 4),
          "fusil_pompe": (112, 10, 264, 10), "mitraillette": (92, 14, 214, 6), "mitrailleuse": (104, 28, 268, 4), "lance_grenades": (106, 32, 259, 26), "lance_flammes": (80, 30, 223, 26)}
LAME = {"fusil": 120, "mousquet": 130, "fusil_laser": 96}      # part de la baïonnette dans la longueur


def corps_arme(o, n):
    """Longueur sans la baïonnette : c'est elle qui dit où la main peut saisir l'arme."""
    return n - (LAME[o.type] * ECHELLE[o.type] if o.type in LAME and o("baionnette", o.type != "fusil_laser") else 0)


# encombrement sous l'axe du canon, pour poser les légendes
DESSOUS = {"fusil_assaut": 94, "mitraillette": 88, "mitrailleuse": 72, "fusil_energie": 66, "fusil_laser": 62, "lance_flammes": 62, "fusil_pompe": 50, "lance_grenades": 60, "pelle": 42, "massue": 34, "pistolet_laser": 64, "pistolet": 68, "sabre": 40, "epee": 48,
           "lance": 54, "hallebarde": 42, "baton": 28, "etendard": 14}
