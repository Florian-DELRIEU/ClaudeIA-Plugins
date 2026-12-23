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
                                   "pistolet", "sabre", "epee", "lance", "hallebarde", "baton", "etendard")}


def arme(ctx, spec, ou="arme"):
    o = spec if isinstance(spec, Opt) else Opt(spec)
    if o.type not in ARMES:
        raise Erreur(f"{ou} : arme inconnue {o.type!r}. Types : {', '.join(ARMES)}")
    return ARMES[o.type](ctx, o) + (o,)


# encombrement sous l'axe du canon, pour poser les légendes
DESSOUS = {"fusil_assaut": 94, "mitraillette": 88, "mitrailleuse": 72, "fusil_energie": 66, "pistolet": 68, "sabre": 40, "epee": 48,
           "lance": 54, "hallebarde": 42, "baton": 28, "etendard": 14}
