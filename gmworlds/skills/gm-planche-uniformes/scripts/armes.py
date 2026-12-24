"""Armes. Repère horizontal : crosse à x=0, bouche vers +x, axe du canon y=0, dessous = +y.
Chaque fonction renvoie (svg, longueur, categorie)."""
from dessin.base import *
from dessin import fiche_arme
from dessin.drapeau import dimensions, emblem, drapeau as _drap


# ---------------------------------------------------------------- matière
# Style « planche d'arsenal » : silhouette cernée d'un trait net, lignes intérieures fines, aplats mats sans reflet,
# un ton par matière (acier, polymère, chargeur, bois) et de petites pièces mécaniques lisibles.
METAL, POLY, CLAIR, NOYER = "#535a60", "#363a3d", "#747a84", "#7d4726"
CERNE, TRAIT, FIL = 3.7, 1.5, 1.05


class Pieces:
    """Assemble une arme : toutes les silhouettes d'abord (cerne), puis les pièces au trait fin."""
    def __init__(self, ctx):
        self.ctx, self.fond, self.dessous, self.s = ctx, "", "", ""

    def sous(self, d, col, w=TRAIT):
        """Pièce fixée sous l'arme (pontet, levier) : le bois et la culasse passent toujours par-dessus."""
        self.fond += L(d, CERNE)
        self.dessous += P(d, self.ctx.c(col), w, x='fill-rule="evenodd"')
        return self

    def detente(self, x, y, h):
        """Queue de détente : creux vers la bouche (à droite), pointe ramenée en avant. Le doigt la tire vers la crosse."""
        d = f"M{x+1},{y-4}C{x-2.6},{y+h*.3:.1f} {x-3.4},{y+h*.62:.1f} {x+2.6},{y+h}"
        self.fond += L(d, 2.6)
        self.dessous += L(d, 2.4)
        return self

    def p(self, d, col, *lignes, w=TRAIT):
        """Pièce : tracé, couleur, puis lignes de détail. Un second contour dans d perce la pièce."""
        self.fond += L(d, CERNE)
        self.s += P(d, self.ctx.c(col), w, x='fill-rule="evenodd"') + (L("".join(lignes), FIL) if lignes else "")
        return self

    def l(self, d, w=FIL, col=NOIR):
        self.s += L(d, w, self.ctx.c(col))
        return self

    def n(self, d, col=NOIR, w=0):
        """Creux ou détail plein."""
        self.s += P(d, self.ctx.c(col), w)
        return self

    def tige(self, d, ep, col):
        """Tube ou fil suivant un tracé."""
        self.fond += L(d, ep + CERNE)
        self.s += L(d, ep + TRAIT) + L(d, ep - TRAIT * .5, self.ctx.c(col))
        return self

    def vis(self, *pts, r=2.1, col=CLAIR):
        self.s += "".join(O(x, y, r, self.ctx.c(col), FIL) for x, y in pts)
        return self

    def bois(self, col, *lignes):
        self.s += L("".join(lignes), 1.2, self.ctx.ton(col, .74))
        return self

    def pontet(self, x0, x1, y, col, prof=18, recul=5):
        """Pontet ouvert et détente."""
        prof += 1
        e, h = 2.1, y - 6                       # les montants remontent sous le bois ou la culasse
        d = f"M{x0},{h}H{x1}V{y+prof-4}L{x1-4},{y+prof}H{x0+recul+3}L{x0},{y+prof-7}Z"
        v = f"M{x0+e},{h}V{y+prof-8}L{x0+recul+4},{y+prof-e}H{x1-5}L{x1-e},{y+prof-5}V{h}Z"
        return self.sous(d + v, col).detente((x0 + x1) / 2, y, prof - 6)

    def poignee(self, x, y, col, h=44, pente=20, l=20, stries=5):
        """Poignée pistolet inclinée, striée."""
        b, q = x - pente, y + h
        d = f"M{x},{y}L{x-1},{y+8}L{b},{q-3}L{b+3},{q}L{b+l-3},{q+3}L{b+l+1},{q}L{x+l-1.6},{y+7}V{y}Z"
        r = [(.3 + .6 * i / max(1, stries - 1)) for i in range(stries)]
        return self.p(d, col, *(f"M{x-pente*k+3:.1f},{y+h*k:.1f}l{l-5},{(l-5)*.24:.1f}" for k in r))

    def rail(self, x0, x1, y, col):
        """Rail cranté (dessus à y)."""
        d = f"M{x0},{y+4}V{y+1.6}" + "".join(f"L{x},{y+1.6}V{y}H{x+4.4}V{y+1.6}" for x in range(int(x0) + 2, int(x1) - 5, 7)) + f"H{x1}V{y+4}Z"
        return self.p(d, col, w=1.2)

    def fentes(self, xs, y, l, h, col=NOIR):
        r = h / 2
        return self.n("".join(f"M{x+r},{y}H{x+l-r}A{r},{r} 0 0 1 {x+l-r},{y+h}H{x+r}A{r},{r} 0 0 1 {x+r},{y}Z" for x in xs), col, 1 if col != NOIR else 0)

    def chargeur(self, d, col, *nervures):
        return self.p(d, col, *nervures)

    def svg(self):
        return self.fond + self.dessous + self.s


def _baionnette(a, x, m="acier", n=128):
    """Baïonnette à douille : lame à gorge, garde, poignée."""
    a.p(f"M{x+18},4H{x+n-22}L{x+n},9L{x+n-20},13H{x+18}Z", "argent", f"M{x+24},8H{x+n-30}")
    a.p(f"M{x-20},4H{x+16}V14H{x-16}L{x-20},11Z", POLY).vis((x - 10, 9), (x + 6, 9), r=1.7)
    return a.p(f"M{x+14},-6H{x+19}V18L{x+17},20H{x+14}Z", m)


def _lunette(a, x, y, n=84):
    """Lunette de tir : tube, bagues, tourelles."""
    for q in (24, n - 34):
        a.p(f"M{x+q},{y+3}H{x+q+9}V{y+13}H{x+q-1}Z", METAL)
    a.p(f"M{x},{y-7}L{x+2},{y-8}H{x+16}L{x+24},{y-4}H{x+n-26}L{x+n-16},{y-9}H{x+n-1}L{x+n},{y-8}V{y+8}L{x+n-1},{y+9}H{x+n-16}L{x+n-26},{y+4}H{x+24}L{x+16},{y+8}H{x+2}L{x},{y+7}Z", POLY,
        f"M{x+5},{y-8}V{y+8}M{x+16},{y-8}V{y+8}M{x+24},{y-4}V{y+4}M{x+n-26},{y-4}V{y+4}M{x+n-16},{y-9}V{y+9}M{x+n-6},{y-9}V{y+9}")
    a.p(f"M{x+n/2-8},{y-4}V{y-10}H{x+n/2+4}V{y-4}Z", METAL, f"M{x+n/2-5},{y-10}V{y-5}M{x+n/2-2},{y-10}V{y-5}M{x+n/2+1},{y-10}V{y-5}").vis((x + n / 2 - 2, y), r=3.4, col=METAL)
    for q in (23, n - 35):
        a.p(f"M{x+q},{y-5.5}H{x+q+7}V{y+5.5}H{x+q}Z", METAL)
    return a.l(f"M{x+n-1.6},{y-6}V{y+6}", 1.8, "#7fb0bf")


# ---------------------------------------------------------------- armes à feu
def _crosse(talon, pointe, nez, creux, haut, bas, coin=None):
    """Crosse en bois, lignes droites (références de Florian) : busc droit, décroché court pour le pouce, poignée qui remonte vers la culasse.
    coin = angle net d'une demi-poignée ; sans lui, le dessous file droit jusqu'à la pointe. Renvoie (début, fin) du tracé."""
    (nx, ny), (cx, cy), (hx, hy), (bx, by) = nez, creux, haut, bas
    q = (cx - nx) * .42
    debut = f"M1,{talon}L9,{talon-1}L{nx},{ny}C{nx+q:.1f},{ny-.3:.1f} {cx-q:.1f},{cy+q*(cy-hy)/(hx-cx):.1f} {cx},{cy}L{hx},{hy}"
    if coin:
        kx, ky = coin
        u = (bx - kx) / 10
        fin = f"L{bx},{by}C{bx-3.5*u:.1f},{by} {kx+3.5*u:.1f},{ky-4*u:.1f} {kx+u:.1f},{ky-u:.1f}Q{kx},{ky} {kx-1.5*u:.1f},{ky}L{kx-4*u:.1f},{ky-.4*u:.1f}"
    else:
        fin = f"L{bx},{by}"
    return debut, fin + f"L{pointe[0]},{pointe[1]}L{pointe[0]-4},{pointe[1]-3}Z"


def _plaque(a, talon, pointe, col):
    """Plaque de couche et ses rainures."""
    x, y = pointe
    a.p(f"M1,{talon}L9,{talon-1}L{x+4},{y-1.5}L{x},{y}L{x-4},{y-3}Z", col, *(f"M{1+(x-4)*k:.1f},{talon+(y-talon)*k:.1f}h8.4" for k in (.22, .48, .74)))


def fusil(ctx, o):
    """Fusil à verrou, début XXe."""
    b, m = o("bois", NOYER), o("metal", METAL)
    e = 400 if o("carabine", False) else 478
    lame, a = o("baionnette", True), Pieces(ctx)
    if lame:
        _baionnette(a, e - 6, m)
    a.p(f"M{e-70},-4H{e-22}V-3.4H{e}V3.4H{e-22}V4H{e-70}Z", m, f"M{e-22},-3V3M{e-4},-3V3")
    a.p(f"M232,-7H{e-66}V3H232Z", b, f"M{e-74},-7V2").bois(b, f"M246,-3H{e-90}")
    c0, c1 = _crosse(26, (13, 73), (80, 16), (99, 21), (134, 5), (142, 31), (107, 43))
    a.p(f"{c0}L144,3H{e-60}V12L{e-66},17L228,26L200,31{c1}", b)
    a.bois(b, "M18,33L92,26", "M20,47L88,34", "M24,60L70,44", f"M230,19C270,17 300,15 {e-94},12")
    _plaque(a, 26, (13, 73), m)
    a.l(f"M236,12L{e-150},9.5Q{e-142},9.6 {e-150},13L238,16.5Q230,15 236,12Z", 1.2)            # rainure de prise
    a.p("M136,3V-4L142,-9H206L212,-6H236V3Z", m, "M142,-9V3M206,-9V3M212,-6V3M160,-3H200").fentes((166,), -7.4, 34, 3.2)
    a.p("M124,-4L128,-8H138V1H128L124,-1Z", m, "M130,-8V1M134,-8V1")
    a.tige("M157,-3L159,8L150,18", 4, m).vis((148, 20), r=5, col=m)
    a.p("M172,31H200V42L194,46H180L172,40Z", m, "M172,35H200").pontet(134, 170, 32, m, 15)
    a.vis((178, 24), (206, 20), r=1.9)
    for x, y, h in ((256, -8, 34), (e - 76, -8, 28)):
        a.p(f"M{x},{y}H{x+11}V{y+h}H{x}Z", m, f"M{x+3},{y}V{y+h}M{x+8},{y}V{y+h}")
    a.tige("M258,26V32H266V26", 1.8, m).tige("M54,57V63H63V54", 1.8, m)
    a.p(f"M{e-18},-3.4L{e-15},-13H{e-10}L{e-7},-3.4Z", m, f"M{e-12.5},-12V-4")
    a.p("M226,-6L231,-12H252L258,-7V-6Z", m, "M231,-9H252M236,-12V-9M241,-12V-9M246,-12V-9").vis((230, -8), r=1.4)
    if o("lunette", False):
        _lunette(a, 142, -24)
    return a.svg(), e + (120 if lame else 0), "longue"


def mousquet(ctx, o):
    """Mousquet à silex / à percussion."""
    b, m, g = o("bois", NOYER), o("metal", "#6d747b"), o("garnitures", "laiton")
    a, lame = Pieces(ctx), o("baionnette", True)
    if lame:
        a.p("M536,9L560,14L676,5L680,7L562,20L534,16Z", "argent", "M566,16L660,8.6").p("M510,-6H538V8H510Z", m, "M514,-6V8M520,-2H532V2H520")
    a.p("M168,-5.6H530V3.4L168,6Z", m).tige("M250,16L506,10", 2.6, m)
    c0, c1 = _crosse(25, (13, 73), (82, 17), (100, 21), (146, 4), (134, 30))
    a.p(f"{c0}L172,0L498,2V8L494,12L160,28{c1}", b)
    a.bois(b, "M18,33L94,26", "M20,46L92,33", "M24,59L72,42", "M206,14C290,11 380,8 470,5", "M214,20C260,18 300,15 340,13")
    a.p("M1,25L9,24L17,71.5L13,73L9,70Z", g, "M9,24L30,22L28,25.5L10,28")
    for x, y1 in ((296, 19), (386, 14), (470, 10)):
        a.p(f"M{x},-6.6H{x+13}V{y1}H{x}Z", g, f"M{x+3},-6.6V{y1}M{x+10},-6.6V{y1}")
    a.tige("M298,18V25H307V18", 1.8, g).tige("M92,45V51H101V42", 1.8, g)
    a.p("M126,14L135,9.5L160,5L192,6L198,11L192,16L160,23L139,21.5L130,18Z", m, "M133,14L160,8.5L190,9M136,17.6L160,20L188,14").vis((140, 15), (184, 11), (166, 17), r=2)
    a.p("M149,15L148,3L151,-7L143,-16L146,-19L158,-17L160,-11L156,-5L156,5L159,15Z", m).p("M157,-17L168,-15L166,-10.6L158,-11.6Z", "gris").vis((153.5, 11), r=2.4)
    a.tige("M150,-18.5V-24", 2, m)
    a.p("M170,3L176,-6L183,-19H187L185,-6L189,3Z", m, "M174,-2H187").p("M174,2H196V7H174Z", m)
    a.pontet(114, 156, 31, g, 18, 6).p("M517,-5.6V-10H522V-5.6Z", m)
    return a.svg(), 530 + (130 if lame else 0), "longue"


def fusil_levier(ctx, o):
    """Fusil à levier de sous-garde, magasin tubulaire sous le canon."""
    b, m, g, a = o("bois", NOYER), o("metal", METAL), o("garnitures", METAL), Pieces(ctx)
    a.p("M212,5H408V13H212Z", m, "M402,5V13").p("M210,-5H440V4H210Z", m, "M216,-2H424M434,-5V4")
    a.p("M212,-1H304V18H218L212,15Z", b, "M218,2V18").bois(b, "M226,6C250,4 276,5 298,6", "M226,12C252,10 276,11 298,12")
    a.p("M302,-2H312V19H302Z", g, "M307,-2V19").p("M388,-7H397V15H388Z", g, "M392.5,-7V15").vis((392.5, 5), r=1.7)
    a.p("M422,-5L425,-14H430L433,-5Z", m).p("M232,-5L238,-10H256L262,-5Z", m, "M242,-10V-6M247,-10V-6M252,-10V-6")
    c0, c1 = _crosse(16, (14, 64), (78, 7), (95, 10), (128, -5), (128, 16))
    a.p(f"{c0}{c1}", b)
    a.bois(b, "M18,23L88,15", "M20,37L100,17", "M24,50L72,33")
    _plaque(a, 16, (14, 64), g)
    # levier : pontet sous la culasse, puis boucle pour les doigts, collée au-dessous de la poignée
    a.sous("M181,10V25L173,32H147C139,32 133,34.5 127,38L97,52.5C88,56.5 79,55.5 75.5,48.5C73,43 75,38 80,34L118,14Z"
           "M150,10H176V25L171,28H150Z"
           "M86,40.5L120,26C127,23.5 131,28 125,33.4L95,47.4C87,50.6 80,46 86,40.5Z", m).detente(163, 18, 9)
    a.p("M126,-6L112,-13L109,-20L116,-21L122,-14L132,-12L134,-6Z", m, "M110,-17L117,-18")
    a.p("M124,-7L132,-13H208L214,-8V18H142L124,14Z", g, "M124,-1H214M132,-13V-1M206,-13V18")
    a.p("M150,-10H198V-4H150Z", CLAIR, "M156,-10V-4M190,-10V-4", w=1.2).p("M176,5H192L197,9L192,13H176L172,9Z", CLAIR, "M176,9H193", w=1.2)
    a.vis((136, 10), (156, 12), (208.5, 12), (142, 3), r=1.9)
    if o("lunette", False):
        _lunette(a, 128, -27)
    return a.svg(), 440, "longue"


def fusil_barillet(ctx, o):
    """Carabine à barillet, bâti fermé."""
    b, m, g, a = o("bois", NOYER), o("metal", METAL), o("garnitures", "laiton"), Pieces(ctx)
    a.p("M226,-5H424V5H226Z", m, "M232,-2H410M416,-5V5").p("M236,5H356V10H236Z", m, "M350,5V10")
    a.p("M230,6H322L330,11V17L322,21H230Z", b, "M236,6V21").bois(b, "M244,11C268,9 294,10 320,11", "M244,16C268,14 294,15 320,16")
    a.p("M340,-7H350V12H340Z", m, "M345,-7V12").p("M408,-5L411,-14H417L420,-5Z", m)
    c0, c1 = _crosse(17, (14, 65), (80, 8), (98, 12), (136, -5), (136, 23))
    a.p(f"{c0}{c1}", b)
    a.bois(b, "M18,24L92,17", "M20,38L94,24", "M24,51L72,34", "M104,20L130,9")
    _plaque(a, 17, (14, 65), g)
    a.p("M134,-8L122,-14L118,-21L125,-23L131,-17L142,-15Z", m, "M119.5,-18L127,-20")
    a.pontet(142, 178, 30, g, 17)
    a.p("M130,-8L138,-15H232V24H208V31H144L130,24ZM152,-9H206V25H152Z", m, "M138,-15V-4L130,2M206,-12H232M212,-9V24")
    a.p("M154,-11H202L205,-7V23L202,27H154L151,23V-7Z", CLAIR, "M157,-11V27M200,-11V27")
    a.n("".join(f"M168,{y-h}H198V{y+h}H168L163,{y}Z" for y, h in ((-5, 2.4), (8, 4), (21, 2.4))), m, 1.2)
    a.vis((220, 2), (220, 17), (144, 24), (143, 4), r=1.9).p("M206,-15V-19H226V-15Z", m, w=1.2)
    if o("lunette", False):
        _lunette(a, 134, -30)
    return a.svg(), 424, "longue"


def fusil_semi(ctx, o):
    """Fusil semi-automatique à monture de bois. chargeur = droit | interne."""
    b, m, a = o("bois", NOYER), o("metal", METAL), Pieces(ctx)
    a.p("M330,-3.4H426V3.4H330Z", m).p("M424,-5H454L457,-3V3L454,5H424Z", m, "M429,-5V5").fentes((434,), -2, 17, 4)
    a.p("M352,6H388L392,8V12L388,14H352Z", m, "M382,6V14").p("M330,-7H362V16H330Z", m, "M336,-7V16M354,-7V16M336,4H354")
    a.p("M398,-6H414V6H398Z", m, "M402,-6V6").p("M401,-6L403,-20H410L411,-6Z", m, "M403,-15H410")
    a.p("M234,-9H332V3H234Z", b, "M326,-9V3").fentes(range(262, 318, 18), -6, 11, 3.4)
    if o("chargeur", "droit") == "interne":
        a.p("M176,24H210V32L204,36H182L176,33Z", m, "M176,28H210")
    else:
        a.p("M176,24L179,64L208,59L208,22Z", CLAIR, "M184,24L187,62M190,24L193,61M201,23L202,60")
    a.pontet(138, 174, 28, m, 17)
    c0, c1 = _crosse(24, (15, 72), (82, 14), (101, 19), (138, 3), (146, 28), (109, 41))
    a.p(f"{c0}L142,2H332V18L226,27H152{c1}", b)
    a.bois(b, "M18,31L94,24", "M20,45L90,32", "M24,58L72,42", "M222,20C260,17 294,14 322,11", "M226,11C258,9 292,8 322,7")
    _plaque(a, 24, (15, 72), m)
    a.tige("M56,56V63H66V53", 1.8, m)
    a.p("M134,3V-5L141,-11H230L236,-7V3Z", m, "M141,-11V3M230,-11V3M146,-7H180").p("M186,-8H222V0H186Z", POLY, w=1.2).p("M196,-6.6H221V-1.4H196Z", CLAIR, "M202,-6.6V-1.4", w=1)
    a.p("M190,0H262L270,3V7H250L244,4H190Z", m, "M196,2.4H258").p("M212,-4L224,-6V1H212Z", m, w=1.2)
    a.p("M140,-11V-19L145,-24H153L157,-17H166V-11Z", m, "M157,-17V-11").vis((149, -17), r=3).vis((150, 19), (216, 15), (142, -1), r=1.9)
    a.p("M250,-10H259V24H250Z", m, "M254.5,-10V24").tige("M251,24V31H259V23", 1.8, m)
    if o("lunette", False):
        _lunette(a, 142, -34)
    return a.svg(), 457, "longue"


def fusil_compact(ctx, o):
    """Fusil d'assaut compact : chargeur derrière la poignée."""
    c, g, m, a = o("couleur", "#7b7660"), o("garniture", POLY), METAL, Pieces(ctx)
    a.p("M280,-3.4H318V3.4H280Z", m).p("M310,-5.4H334L337,-3V3L334,5.4H310Z", m, "M314,-5.4V5.4").fentes((319,), -2.6, 13, 2).fentes((319,), 1, 13, 2)
    a.p("M70,18C71,42 76,64 85,84L110,76C103,57 101,40 101,18Z", CLAIR, "M78,18C79,42 84,62 93,81M84,18C85,40 90,60 99,79M94,18C95,38 98,56 105,77")
    a.poignee(140, 14, g, 44, 17, 19, 5)
    a.pontet(156, 200, 12, c, 20, 4)
    a.p("M198,-13H274L282,-6V8L274,14H204L198,9Z", g, "M204,8H276M270,-13V14").fentes(range(210, 264, 17), -8, 12, 4).l("".join(f"M{x},1V6" for x in range(208, 268, 6)))
    a.p("M2,-15L9,-20H212L220,-13V6L212,14H132L120,24H62L48,36H9L2,31Z", c, "M9,-14H62L70,-20M58,24L66,12H118L130,2H218M30,-14V2H58L66,12M14,28H44")
    a.p("M2,-15L-3,-13V29L2,31L9,36V-20Z", g, "".join(f"M-2,{y}H8" for y in range(-10, 30, 7)))
    a.p("M74,-11H112V-1H74Z", POLY, w=1.3).p("M79,-9.4H109V-2.6H79Z", CLAIR, "M97,-9.4V-2.6M101,-9.4V-2.6", w=1)
    a.p("M66,18H106V25H66Z", c, w=1.3).p("M150,-13H188L191,-11V-9H150Z", POLY, w=1.1).p("M176,-15H183V-8H176Z", m, w=1.2)
    a.vis((38, -7), (20, 20), (124, 14), (146, 8), (206, 8), (208, -6), (134, -6), r=1.9).vis((160, 5), r=2.8)
    a.rail(56, 210, -24.6, g)
    if o("optique", True):
        a.p("M118,-28L122,-40L128,-44H176L181,-40V-30L176,-28Z", g, "M128,-44V-28M170,-44V-28M134,-36H164").vis((149, -36), r=3.6, col=m).l("M179.4,-39V-31", 1.8, "#7fb0bf")
    else:
        a.p("M72,-25V-33L76,-36H84L88,-25Z", g).p("M192,-25L195,-36H201L204,-25Z", g)
    if o("poignee_avant", False):
        a.p("M228,14H248V20L245,24V44L242,48H234L231,44V24L228,20Z", g, "M231,28H245M231,34H245M231,40H245")
    return a.svg(), 337, "assaut"


def fusil_assaut(ctx, o):
    """Fusil d'assaut. couleur = carcasse et garnitures ; garniture = crosse, poignée et garde-main."""
    raw = o("couleur", None)
    c, g, m = raw or METAL, o("garniture", raw or POLY), METAL
    a = Pieces(ctx)
    if o("silencieux", False):
        a.p("M382,-9H452L456,-6V6L452,9H382Z", POLY, "M392,-9V9M396,-9V9M444,-9V9")
    a.p("M306,-3.4H350V-2.6H392V2.6H350V3.4H306Z", m, "M350,-3V3")
    if not o("silencieux", False):
        a.p("M386,-4.6H410V4.6H386Z", m, "M390,-4.6V4.6").fentes((394,), -2, 14, 1.8).fentes((394,), 1.4, 14, 1.8)
    a.p("M322,-6L329,-27L331,-30H336L338,-27V-6H342V6H318V-6ZM329,-8L333,-22V-8Z", m, "M318,0H342M326,-6V6").vis((323, 3), (338, 3), r=1.4)
    a.p("M322,6H336V12H326Z", m)
    if o("lance_grenades", False):
        a.p("M222,16H300V34H222Z", m, "M232,16V34M292,16V34M296,16V34M236,21H288M236,29H288").p("M226,34L216,56L230,59L240,34Z", POLY, "M224,42L236,44M221,49L233,52")
    a.p("M216,-12L222,-14H300L310,-9V8L302,13H222L216,10Z", g, "M222,-14V13M222,0H310M302,-13V13")
    a.fentes(range(230, 292, 16), -9.5, 11, 3.6).l("".join(f"M{x},4V11" for x in range(230, 300, 6)))
    a.p("M2,-10L36,-10L46,-8H98V12L76,13L15,41L8,42Z", g, "M12,-9L18,40M46,-8L52,-4H98M26,28L72,7H92").p("M2,-10L10,-10L16,41L8,42Z", POLY, "M4,-2H11M5,8H12M6,18H13M7,28H14")
    a.p("M96,-10H106V14H96Z", m, "M101,-10V14").tige("M40,29V36H50V25", 1.8, m)
    a.poignee(113, 14, g, 46, 20, 19)
    a.pontet(128, 160, 16, m, 17)
    if o("chargeur", "courbe") == "courbe":
        a.p("M163,20C164,48 170,74 181,99L207,89C198,66 195,42 195,18Z", CLAIR, "M171,20C172,48 178,72 190,95M176,20C177,46 183,70 195,93M187,19C188,44 192,66 202,90M178,92L204,82")
    else:
        a.p("M163,20L167,74L196,66L194,18Z", CLAIR, "M171,20L174,72M177,20L180,70M188,19L190,68")
    a.p("M106,2H200V20L160,25V16H124L106,12Z", c, "M160,2V20M164,8L196,6V16L164,20Z", "M106,6H154").vis((113, 9), (127, 11), (152, 11), (142, 6), r=1.9)
    a.p("M104,-10L110,-15H212L220,-10V4H104Z", c, "M104,-5H156M212,-15V4M112,-10H152M200,-10V4")
    a.p("M158,-10H198V-1H158Z", POLY, w=1.3).p("M162,-8.6H195V-2.6H162Z", CLAIR, "M182,-8.6V-2.6M186,-8.6V-2.6", w=1).p("M150,-3L158,-1H200V2H150Z", c, w=1.2)
    a.vis((206, -5), (108, 0), r=1.9).p("M128,1L146,3V6.4L128,5Z", POLY, w=1.1).vis((129, 3), r=2.6)
    if o("optique", True):
        a.rail(112, 212, -19, c)
        a.p("M130,-36L134,-39H176L181,-36V-24L177,-21H134L130,-24Z", POLY, "M138,-39V-21M172,-39V-21M138,-30H172").p("M136,-21H174V-17H136Z", m, w=1.2)
        a.p("M148,-39V-44H160V-39Z", m, "M151,-44V-39M154,-44V-39M157,-44V-39").vis((154, -30), r=4.2, col=m).l("M179.4,-35V-25", 1.8, "#7fb0bf")
    else:
        a.p("M112,-15V-23L116,-28H126L130,-20H150V-15Z", c, "M130,-20V-15").vis((120, -21), r=3.6)
    return a.svg(), 456 if o("silencieux", False) else 410, "assaut"


def mitraillette(ctx, o):
    b, m, a = o("bois", NOYER), o("metal", METAL), Pieces(ctx)
    a.p("M308,-3.4H328V3.4H308Z", m).p("M228,-9H310V9H228Z", m, "M236,-9V9M304,-9V9")
    a.n("".join(f"M{x},{y-2.4}h7a2.4,2.4 0 0 1 0,4.8h-7a2.4,2.4 0 0 1 0,-4.8Z" for x in range(242, 300, 14) for y in (-3.6, 4)))
    a.p("M302,-9L306,-19H310L314,-9Z", m, "M308,-18V-9")
    c0, c1 = _crosse(18, (13, 62), (62, 11), (78, 15), (103, 6), (110, 26), (85, 36))
    a.p(f"{c0}H156V26{c1}", b)
    a.bois(b, "M18,25L72,19", "M20,38L72,27", "M23,51L58,37", "M112,18H150")
    _plaque(a, 18, (13, 62), m)
    a.tige("M44,49V56H53V45", 1.8, m)
    if o("chargeur", "droit") == "tambour":
        # vu de côté, un tambour montre sa tranche : son axe est parallèle au canon
        a.p("M155,36H160V45H155Z", m).p("M196,35H203V46H196Z", m, "M200,35V46")
        a.p("M160,14H194V66H160Z", CLAIR, "M166,14V66M188,14V66M167,55H187M167,60H187").p("M157,18L159,16H163V65H159L157,63Z", CLAIR).p("M191,16H196L198,18V63L196,65H191Z", CLAIR)
        a.p("M181,28H200V33H181Z", m, w=1.2).vis((185.5, 30.5), r=1.5)
    else:
        a.p("M164,14L167,86L187,84L188,14Z", CLAIR, "M170,14L173,85M176,14L179,85M167,78L187,76")
    a.p("M158,9H196V20L190,24H162L158,20Z", m, "M162,9V22M190,9V22").pontet(108, 140, 26, m, 15)
    a.p("M100,-6L104,-10H228L232,-8V9H100Z", m, "M100,4H232M222,-10V9M126,-7H142").p("M148,-7H198V0H148Z", POLY, w=1.3).p("M172,-6H196V-1H172Z", CLAIR, "M178,-6V-1M182,-6V-1", w=1)
    a.tige("M166,-3.5V-13", 2.6, m).p("M160,-16H173V-12H160Z", m).vis((105, 6.6), (150, 7), (204, 7), (227, 7), r=1.9)
    a.p("M108,-10V-17L112,-20H119L122,-10Z", m, "M115.5,-19V-11").p("M108,8H128L132,12H108Z", m, w=1.2)
    return a.svg(), 330, "assaut"


def mitrailleuse(ctx, o):
    """Mitrailleuse polyvalente sur bipied, alimentée par caisse. caisse = couleur de la caisse à munitions."""
    c, b, a = o("couleur", METAL), o("bois", POLY), Pieces(ctx)
    for x, dx in ((408, 34), (416, 16)):
        a.p(f"M{x-4},8L{x-dx-6},62L{x-dx+4},65L{x+6},10Z", c)
        a.vis(*((x + 1 - (dx + 1) * k, 9 + 54 * k) for k in (.2, .34, .48, .62, .76)), r=1.5, col=NOIR)
        a.p(f"M{x-dx-12},64L{x-dx-8},61L{x-dx+9},65L{x-dx+12},70L{x-dx-10},69Z", c)
    a.p("M318,-5H438V5H318Z", c, "M330,-5V5M334,-5V5M396,-5V5").p("M436,-6.4H462L468,-4V4L462,6.4H436Z", c, "M440,-6V6").fentes((444,), -2.4, 18, 4.6)
    a.p("M322,7H396V15H322Z", c, "M330,7V15M388,7V15").p("M404,-8H424V10H404Z", c, "M409,-8V10M419,-8V10").vis((414, 4), r=2.6)
    a.p("M406,-8L412,-28H419L422,-8ZM412,-11L415,-23L418,-11Z", c)
    for x in (344, 370):
        a.p(f"M{x},-7H{x+9}V17H{x}Z", c, f"M{x+4.5},-7V17")
    a.p("M206,-14H322V-5H206Z", c, "".join(f"M{x},-13V-7" for x in range(214, 318, 8))).p("M206,-6H322V18L314,21H206Z", POLY, "M212,-6V20M316,-6V20", "".join(f"M{x},-1V15" for x in range(219, 314, 5)))
    a.p("M1,-14L30,-10L46,-6H88V15L62,17L20,43L6,45Z", b, *(f"M14,{-6+q*7}L{84-q*4},{-3+q*4}" for q in range(6))).p("M1,-14L9,-13L14,44L6,45Z", c, "M3,-4H10M4,8H11M5,20H12M6,32H13")
    a.poignee(104, 15, POLY, 46, 17, 19, 6).pontet(119, 152, 16, c, 17)
    a.p("M164,18H214V66L210,70H168L164,66Z", o("caisse", "#3f5442"), "M164,36H214M172,42H206V62H172ZM184,18V24H194V18").p("M174,14H206V20H174Z", c)
    a.p("M86,-12L92,-16H208V18H90L86,14Z", c, "M86,-4H160M86,10H208M160,-16V10M200,-16V18M96,3H152").fentes((104,), -11, 48, 3.6)
    a.p("M164,-8H196V6H164Z", CLAIR, "M164,-3H196M170,-8V6M176,-8V6M182,-8V6M188,-8V6", w=1.2)
    a.p("M94,-16L104,-24H196L206,-20V-16Z", c, "M104,-20H198M120,-24V-16M184,-24V-16").p("M122,-24V-31L128,-34H138L141,-24Z", c).vis((131, -28), r=2.8)
    a.tige("M206,-14L214,-38", 3, c).p("M170,-44L176,-42L182,-44L188,-42L194,-44L200,-42L206,-44H220V-36H170Z", POLY)
    a.vis((92, 4), (94, 14), (124, 14), (156, 14), (204, 14), (206, -10), r=2)
    return a.svg(), 468, "longue"


def pistolet_mitrailleur(ctx, o):
    """Pistolet-mitrailleur des années 1920 à 1950, formes génériques. modele : pliant, tambour, bois ou tube."""
    m, b, q, a = o("metal", METAL), o("bois", NOYER), o("modele", "pliant"), Pieces(ctx)
    if q == "pliant":            # crosse en fil d'acier, long chargeur droit
        a.p("M300,-4H352V4H300Z", m, "M340,-4V4").p("M344,-4L347,-15H351L354,-4Z", m).p("M286,-7H306V7H286Z", m, "M292,-7V7M299,-7V7")
        a.tige("M18,-2H128M18,8L128,6", 3.4, m).p("M8,-10L20,-8V16L10,34H4Z", m, "M12,-6V20")
        a.poignee(124, 12, b, 44, 12, 19, 5).pontet(140, 172, 13, m, 16)
        a.p("M196,10H214L210,98H192Z", CLAIR, "M201,16L198,92M208,16L204,92").p("M190,6H218V26H190Z", m, "M195,8V24M213,8V24")
        a.p("M122,-9H286V9H222L214,14H128L122,8Z", m, "M122,3H284M176,-9V3M232,-9V9").p("M224,8H262V14H224Z", b).p("M184,-6H214V-1H184Z", NOIR, w=1).p("M158,-9V-16H172L176,-9Z", m)
        a.vis((132, 7), (180, 9), (246, -3), r=1.9)
        return a.svg(), 354, "assaut"
    c0, c1 = _crosse(18, (13, 62), (62, 11), (78, 15), (103, 6), (110, 26), (85, 36))
    if q == "tube":              # tout métal, crosse en tube, chargeur sur le flanc opposé
        a.p("M306,-4H326V4H306Z", m).p("M222,-8H310V8H222Z", m, "M230,-8V8").n("".join(f"M{x},{y-2.6}h9v5.2h-9Z" for x in range(238, 302, 16) for y in (-3, 4)))
        a.tige("M18,-4H112M18,40L96,10", 5, m).p("M8,-10H18L20,48H12Z", m, "M12,-2L15,40")
        a.pontet(118, 150, 10, m, 18).p("M104,6L118,8L108,40L94,36Z", m, "M101,20L112,24")
        a.p("M96,-9H226V9H96Z", m, "M96,4H224M104,-9V9M214,-9V9").p("M186,-13H216V13H186Z", CLAIR, "M192,-13V13M210,-13V13").p("M132,-4H180V1H132Z", NOIR, w=1).tige("M160,-2V-12", 3, m)
        a.p("M212,-8L214,-17H218L221,-8Z", m).vis((110, -4), (201, 0), r=2.4)
        return a.svg(), 328, "assaut"
    if q == "bois":              # monture de bois, canon à ailettes, court chargeur droit
        a.p("M320,-5H344V5H320Z", m, "M326,-5V5M338,-5V5").p("M232,-5H322V5H232Z", m).p("".join(f"M{x},-8h4v16h-4Z" for x in range(238, 300, 8)), m, w=1.1).p("M330,-5L334,-17H338L341,-5Z", m)
        a.p(f"{c0}H122V24{c1}", b)
        a.bois(b, "M18,25L72,19", "M20,38L72,27", "M23,51L58,37")
        a.p("M236,8H296L292,20H284L280,15H268L264,20H252L248,15H240Z", b)
        a.p("M190,12H212V72H190Z", CLAIR, "M196,16V70M206,16V70").poignee(130, 14, b, 40, 14, 18, 5).pontet(142, 176, 15, m, 15)
        a.p("M108,-11H226L234,-6V8L226,15H112L106,8Z", m, "M108,3H230M184,-11V15").p("M160,-8H192V-2H160Z", NOIR, w=1).p("M150,-11V-18H162V-11Z", m).p("M112,-11L114,-20H126L128,-11Z", m)
        a.vis((116, 8), (180, 10), (222, 9), r=2)
        return a.svg(), 344, "assaut"
    if q != "tambour":
        raise Erreur(f"Modèle de pistolet-mitrailleur inconnu : {q!r}. Modèles : pliant, tambour, bois, tube")
    a.p("M212,-9H322L330,-3V8H212Z", m, "M218,-9V8").n("".join(f"M{x+2},-5h12l-2,6h-12Z" for x in range(226, 312, 19)))       # manchon ajouré, bouche en biseau
    a.p("M306,-9L309,-20H313L317,-9Z", m)
    a.p(f"{c0}H206V24H150{c1}", b)
    a.bois(b, "M18,25L72,19", "M20,38L72,27", "M23,51L58,37", "M112,19H200")
    _plaque(a, 18, (13, 62), m)
    a.p("M176,12H212V74H176Z", CLAIR, "M182,12V74M206,12V74M183,60H205M183,66H205").p("M172,17L175,14H179V73H175L172,70Z", CLAIR).p("M209,14H214L217,17V70L214,73H209Z", CLAIR)
    a.pontet(118, 152, 24, m, 15).p("M100,-6L104,-11H214V10H100Z", m, "M100,4H212M150,-11V4").p("M160,-8H192V-2H160Z", NOIR, w=1).p("M128,-11V-18H142L146,-11Z", m).p("M166,8H222V20H166Z", m, "M172,8V20M216,8V20")
    a.vis((106, 7), (156, 7), (220, 3), r=1.9)
    return a.svg(), 330, "assaut"


def mitrailleuse_legere(ctx, o):
    """Fusil-mitrailleur de 1914 à 1945, formes génériques. modele : bande, dessus, plateau, manchon ou boite."""
    m, b, q, a = o("metal", METAL), o("bois", NOYER), o("modele", "bande"), Pieces(ctx)
    if q not in ("bande", "dessus", "plateau", "manchon", "boite"):
        raise Erreur(f"Modèle de mitrailleuse légère inconnu : {q!r}. Modèles : bande, dessus, plateau, manchon, boite")
    x0 = {"manchon": 404, "plateau": 396}.get(q, 408)
    for dx in (34, 14):                        # bipied
        a.p(f"M{x0-4},8L{x0-dx-5},64L{x0-dx+3},66L{x0+5},10Z", m).p(f"M{x0-dx-10},63H{x0-dx+9}V69H{x0-dx-10}Z", m)
    c0, c1 = _crosse(8, (4, 56), (54, 8), (72, 12), (96, 5), (104, 26), (78, 34))
    a.p(f"{c0}H126V24{c1}", b)
    a.bois(b, "M10,22L64,16", "M12,34L62,25", "M14,46L48,34")
    _plaque(a, 8, (4, 56), m)
    a.poignee(112, 14, b, 42, 12, 19, 5).pontet(126, 158, 15, m, 16)
    if q == "manchon":                         # refroidie à l'eau : gros cylindre lisse
        a.p("M414,-5H448L454,-8V8L448,5H414Z", m, "M440,-5V5").p("M222,-20H408L416,-14V14L408,20H222Z", m, "M230,-20V20M400,-20V20").p("M392,-20V-28H402V-20Z", m).p("M380,-20L384,-34H388L392,-20Z", m)
        a.p("M168,14H214V60H168Z", o("caisse", "#3f5442"), "M174,20H208V54H174Z")
    elif q == "plateau":                       # large radiateur, chargeur circulaire vu par la tranche
        a.p("M410,-6H440V6H410Z", m, "M416,-6V6").p("M214,-16H400L412,-10V10L400,16H214Z", m, "M222,-16V16M392,-16V16M226,-8H390M226,8H390")
    else:
        a.p("M392,-5H446V5H392Z", m).p("M440,-5L444,-8H462V8H444L440,5Z", m, "M450,-8V8")
        if q in ("bande", "boite"):
            a.p("M214,-13H396V11H214Z", m, "M220,-13V11M390,-13V11").fentes(tuple(range(228, 380, 26)), -6, 18, 8)
        else:
            a.p("M214,-8H396V7H214Z", m, "M260,-8V7M330,-8V7").p("M230,12H396V20H230Z", m, "M250,12V20").tige("M300,-8V-26H334", 6, b)
    if q in ("bande", "plateau", "boite", "dessus"):
        a.p("M424,-6L427,-20H431L434,-6Z", m)
    if q == "bande":
        a.p("M176,14L172,60H180L186,14Z", "#b08d3e", "M174,24H184M173,34H183M173,44H182M172,53H181", w=1.2)
    elif q == "boite":
        a.p("M174,14H206L203,72H171Z", CLAIR, "M181,18L178,68M198,18L195,68").p("M226,11H330V24H226Z", b, "M240,17H318")
    a.p("M100,-12L106,-16H218V16H104L100,10Z", m, "M100,-2H216M160,-16V-2M204,-16V16").p("M172,-11H200V-5H172Z", NOIR, w=1)
    if q == "bande":
        a.p("M150,-16L156,-24H210L216,-16Z", m, "M158,-20H208")
    if q == "dessus":
        a.p("M170,-14C168,-44 178,-74 196,-92L216,-84C202,-66 194,-42 196,-14Z", CLAIR, "M178,-18C177,-44 186,-68 202,-88M188,-18C187,-42 196,-66 210,-86")
    if q == "plateau":
        a.p("M132,-30H232V-17H132Z", m, "M138,-30V-17M226,-30V-17M138,-24H226").p("M174,-36H190V-30H174Z", CLAIR).p("M172,-17H192V-13H172Z", m)
    a.p("M116,-16L119,-30H124L127,-16Z", m).vis((108, 5), (152, 8), (210, 8), r=2.2)
    return a.svg(), 462, "longue"


def lance_roquettes(ctx, o):
    """Arme antichar à roquette ou charge creuse, formes génériques. modele : jetable (tube fin, grosse tête) ou tube."""
    c, a = o("couleur", "#8f8458"), Pieces(ctx)
    if o("modele", "jetable") == "jetable":
        a.p("M8,-7H330V7H8Z", c, "M16,-7V7M322,-7V7M60,-7V7")
        a.p("M326,-9H340L356,-24H392C416,-22 432,-10 438,0C432,10 416,22 392,24H356L340,9H326Z", c, "M356,-24V24M392,-24V24")
        a.p("M216,-7V-22H232V-7Z", c, "M220,-18H228").p("M196,-7L200,-12H214V-7Z", METAL).p("M2,-9H10V9H2Z", c)
        return a.svg(), 438, "longue"
    a.p("M6,-13H470V13H6Z", c, "M26,-13V13M452,-13V13M236,-13V13M246,-13V13").p("M0,-17H14V17H0Z", c).p("M462,-16H476V16H462Z", c)
    a.poignee(196, 13, NOYER, 42, 8, 18, 5).pontet(212, 240, 14, METAL, 16)
    a.p("M92,13H164L150,52H132L122,30H100Z", NOYER, "M108,20H150M134,44H148").p("M270,13H290L286,52H272Z", NOYER, "M275,24H286M276,36H285").p("M330,-13L333,-28H338L342,-13Z", METAL).p("M206,-13L209,-24H214L217,-13Z", METAL)
    return a.svg(), 476, "longue"


def _lueur(a, d, l, coeur=None):
    """Partie lumineuse : couleur vive, cœur clair."""
    a.n(d, l, 1.3)
    return a.l(coeur, 1.6, a.ctx.ton(l, 1.65)) if coeur else a


def fusil_energie(ctx, o):
    """Fusil à énergie moderne : coque à pans coupés, bobines, cellule transparente."""
    c, l, g, a = o("couleur", "#667084"), o("lueur", "#59d0e0"), o("garniture", POLY), Pieces(ctx)
    a.p("M384,-5H408V5H384Z", POLY).p("M402,-9H418L422,-6V-3H410V3H422V6L418,9H402Z", g, "M406,-9V9")
    a.p("M276,-17H380L388,-11V8L378,15H276Z", c, "M276,-10H388M276,10H384")
    for x in range(286, 372, 22):
        a.p(f"M{x},-14H{x+15}V13H{x}Z", POLY, w=1.3)
        _lueur(a, f"M{x+3.5},-10H{x+11.5}V9H{x+3.5}Z", l, f"M{x+7.5},-7V6")
    a.p("M2,-16L44,-14L58,-20H100V14H74L64,20L48,36L12,41L4,38ZM22,2L56,-4H82V4L58,8L40,24L24,28Z", c, "M58,-20L62,-14H100").p("M2,-18H9L15,40L5,42Z", g, "M4,-8H11M5,4H12M6,16H13M7,28H14")
    a.p("M92,-22H104V16H92Z", g).poignee(116, 16, g, 46, 20, 20, 5).pontet(132, 168, 17, c, 18)
    a.p("M176,16H226L222,60L217,64H187L182,60Z", g, "M182,20L187,64M220,20L215,62")
    _lueur(a, "M192,27H211V35H192Z", l, "M195,31H208")
    _lueur(a, "M193,41H210V49H193Z", l, "M196,45H207")
    a.p("M100,-20L108,-25H262L280,-15V9L268,18H232L226,24H172V18H106L100,12Z", c, "M100,6H280M172,6V24M232,6V18M108,-25V-15H262M262,-25V-15L280,-9")
    a.p("M118,-11H246L250,-7V-2L246,2H118Z", POLY, w=1.3)
    _lueur(a, "M122,-8H243L246,-5V-3L243,-1H122Z", l, "M127,-4.6H238")
    a.p("M178,9H222V16H178Z", g, w=1.2).vis((106, 0), (106, -14), (256, 2), (274, 2), (160, 11), (240, 12), r=2).l("M112,10H126M112,13H120")
    a.p("M126,5L142,6V9.4L126,9Z", POLY, w=1.1).vis((127, 7), r=2.4)
    a.rail(116, 262, -29, g)
    a.p("M140,-34L146,-43H206L214,-39V-32L208,-29H140Z", g, "M146,-43V-29M200,-43V-29M150,-36H196").vis((173, -36), r=3.4, col=c).l("M212,-38V-33", 2.4, l)
    a.p("M352,-17V-31L355,-34H360L363,-17Z", g, "M357,-33V-18")
    return a.svg(), 422, "assaut"


def fusil_laser(ctx, o):
    """Fusil laser robuste : cellule d'énergie, manchon à ailettes. canon = court | normal | long."""
    b, c, l, a = o("bois", NOYER), o("metal", METAL), o("lueur", "#e0573a"), Pieces(ctx)
    n = {"court": 34, "normal": 92, "long": 206}.get(o("canon", "normal"))
    if n is None:
        raise Erreur("fusil_laser : canon = court, normal ou long.")
    e = L_ = 298 + n
    if o("baionnette", False):
        _baionnette(a, e - 16, "acier", 112)
        L_ += 96
    a.p(f"M262,-4H{e-14}V4H262Z", c)
    for x in range(274, 274 + min(n, 90) - 18, 8):       # ailettes de refroidissement
        a.p(f"M{x},-10H{x+4}V10H{x}Z", c, w=1.3)
    a.p(f"M{e-26},-7H{e-20}V-10H{e-5}L{e},-6V6L{e-5},10H{e-20}V7H{e-26}Z", c, f"M{e-20},-7V7M{e-14},-10V10").fentes((e - 12,), -5, 9, 3).fentes((e - 12,), 2, 9, 3).l(f"M{e},-5V5", 2.4, l)
    a.p("M2,-9L10,-10L42,-10L54,-7H92V14L52,19L15,40L8,41Z", b).bois(b, "M18,-2C40,-5 64,-1 86,0", "M18,10C36,5 58,7 86,8", "M20,26C30,19 40,14 52,12")
    a.p("M2,-9L10,-10L16,39L8,41Z", c, "M4,-1H11M5,9H12M6,19H13M7,29H14").tige("M34,29V36H44V24", 1.8, c)
    a.poignee(104, 15, b, 42, 18, 19, 5).pontet(120, 154, 17, c, 17)
    a.p("M159,16H194L190,55L186,59H166L162,55Z", c, "M163,46H191M165,18L168,58M188,18L185,58")
    _lueur(a, "M170,25H183V34H170Z", l, "M173,29.5H180")
    a.p("M204,-12H258L267,-8V9L258,15H204Z", b, "M210,-12V15M260,-11V14").bois(b, "M214,9C230,7 246,8 256,9").fentes(range(216, 254, 13), -6, 9, 5)
    a.p("M86,-12L92,-18H200L210,-12V16H92L86,12Z", c, "M86,9H210M92,-18V16M202,-17V16M96,-4H144M96,2H144")
    a.p("M150,-13H198V5H150Z", POLY, w=1.3)
    for x in (155, 165.5, 176, 186.5):
        _lueur(a, f"M{x},-10H{x+6}V2H{x}Z", l, f"M{x+3},-7V-1")
    a.l("M98,-13H138M98,-10H126").vis((97, 12.4), (144, 12.4), (196, 12.4), (206, -7), (206, 5), (89, -3), r=1.9)
    a.p("M126,4L142,5V8L126,7.6Z", POLY, w=1.1).vis((127, 6), r=2.4)
    a.p("M94,-18V-24L98,-28H106L110,-18Z", c, "M102,-27V-19").p("M192,-18L196,-29H200L205,-15Z", c).tige("M206,16V24H238V16", 2.4, c)
    if o("lunette", o("canon", "normal") == "long"):
        _lunette(a, 110, -32)
    return a.svg(), L_, "assaut"


def lance_flammes(ctx, o):
    c, k, a = o("couleur", METAL), o("garniture", "laiton"), Pieces(ctx)
    a.tige("M10,2C2,26 -8,46 -34,56", 6.5, "#45484b").l("M5,17L-2,14M2,26L-5,22M-3,35L-10,30M-10,44L-16,38M-19,51L-23,44M-28,56L-30,49")
    if o("flamme", True):
        a.p("M382,-7L394,-15L402,-12L412,-22L411,-13L434,-12L424,-4L430,1L418,3L422,9L404,9L394,13L382,7Z", "orange").n("M384,-3L396,-8L412,-9L406,-3L412,0L400,4L390,6L384,4Z", "#f3d35a")
    a.p("M184,-6H326V6H184Z", c, "M196,-6V6M200,-6V6M312,-6V6")
    a.p("M318,-10H352L384,-20V20L352,10H318Z", c, "M324,-10V10M352,-10V10M360,-12V12M377,-18V18").fentes((329, 340), -6, 7, 12)
    a.p("M190,-19H296L300,-16V-10H190Z", k, "M198,-19V-10M202,-19V-10M286,-19V-10M290,-19V-10").tige("M300,-14L320,-15L336,-19", 3, k).p("M334,-23H346V-15H334Z", c, "M338,-23V-15")
    for x in (214, 262):
        a.p(f"M{x},-20H{x+8}V8H{x}Z", c, f"M{x+4},-20V8")
    a.p("M2,-6H74V8H2Z", c, "M10,-6V8M14,-6V8M66,-6V8").p("M-4,-9H8V11H-4Z", k, "M0,-9V11M4,-9V11")
    a.poignee(80, 14, o("poignee", POLY), 42, 16, 18, 5).pontet(95, 128, 15, c, 17)
    a.p("M216,6H234V14L237,20L234,26L237,32L234,38L237,44L233,50H217L213,44L216,38L213,32L216,26L213,20L216,14Z", POLY, "M216,14H234M216,26H234M216,38H234")
    a.p("M60,-10L66,-17H180L190,-10V10L182,16H66L60,11Z", c, "M60,8H190M80,-17V16M170,-17V16M174,-17V16M86,-12H108M86,-8H100")
    a.s += O(130, -3, 10.5, "#e8e2d0", 1.8)
    a.l("M130,-3L136,-9", 1.6, "#a3222b").l("M123,-3h2M130,-10v2M137,-3h-2M125,-8l1.4,1.4").vis((130, -3), r=1.4).vis((70, -5), (70, 3), (180, 2), (155, 2), (155, -8), r=2)
    a.p("M146,-17V-22H140V-26H160V-22H154V-17Z", k, "M146,-26V-22M150,-26V-22M154,-26V-22")
    return a.svg(), 400, "assaut"


def fusil_pompe(ctx, o):
    b, m, a = o("bois", NOYER), o("metal", METAL), Pieces(ctx)
    a.p("M150,4H344V15H150Z", m, "M336,4V15M340,4V15").p("M150,-9H380V2H150Z", m, "M376,-9V2M192,-6H372").p("M326,-11H336V17H326Z", m, "M331,-11V17")
    c0, c1 = _crosse(16, (13, 61), (62, 8), (79, 12.5), (104, 1), (112, 17.6), (85, 33))
    a.p(f"{c0}H120V17.6{c1}", b)
    a.bois(b, "M18,23L74,17", "M20,36L72,25", "M23,49L58,35")
    _plaque(a, 16, (13, 61), POLY)
    a.p("M216,1L222,-2H302L308,2V17L302,22H222L216,18Z", b, "".join(f"M{x},3V17" for x in range(226, 302, 6)), "M222,-2V22M302,-2V22")
    a.pontet(112, 146, 18, m, 17).p("M98,3L108,-8L118,-12H188L194,-9V18H112L100,11Z", m, "M100,8L112,12H194M118,-12L112,-3V12M188,-12V18")
    a.p("M130,-8H174V2H130Z", POLY, w=1.3).p("M136,-5.4H172V0H136Z", "#a83a32", "M162,-5.4V0", w=1).n("M162,-5.4H172V0H162Z", "laiton", 1)
    a.vis((118, 14.6), (152, 14.6), (184, 14.6), (182, -2), r=1.8).p("M366,-9L368,-14H373L375,-9Z", "laiton", w=1.2).tige("M36,51V58H46V46", 1.8, m)
    return a.svg(), 380, "longue" if o("epaule", False) else "assaut"


def lance_grenades(ctx, o):
    c, b, a = o("couleur", METAL), o("bois", POLY), Pieces(ctx)
    a.p("M212,-15H326V12H212Z", c, "M222,-15V12M226,-15V12M226,-6H318M226,4H318M318,-15V12").p("M320,-18H338L342,-14V11L338,15H320Z", c, "M326,-18V15M334,-18V15")
    a.p("M2,-12L34,-11L46,-8H98V13H72L54,18L15,39L8,40Z", b, "M12,-11L18,38M46,-8L52,-3H96M24,26L56,11H90").p("M2,-12L10,-12L16,39L8,40Z", POLY, "M4,-3H11M5,7H12M6,17H13M7,27H14")
    a.poignee(104, 14, POLY, 42, 17, 18, 5).pontet(119, 145, 16, c, 17)
    a.p("M246,12H268V18L265,22V44L268,48H246L249,44V22L246,18Z", POLY, "M249,26H265M249,31H265M249,36H265M249,41H265")
    a.p("M92,-12L98,-17H152V18H98L92,13Z", c, "M92,8H152M104,-17V8M108,-10H140M108,-4H132").vis((98, 13), (124, 13), (146, 13), (98, 0), r=2)
    a.p("M150,-28L155,-33H214L219,-28V30L214,35H155L150,30Z", CLAIR, "M157,-33V35M212,-33V35")
    a.n("".join(f"M161,{y-h}H201L208,{y}L201,{y+h}H161Z" for y, h in ((-23, 4.6), (1, 8), (25, 4.6))), c, 1.3).l("M161,-12H208M161,14H208")
    a.p("M147,-36H222V-31.4H147Z", c, w=1.3).p("M147,33H222V37H147Z", c, w=1.3).p("M226,-15L230,-34H238L246,-15ZM233,-18L235,-29L240,-18Z", c)
    a.rail(156, 212, -40, c)
    return a.svg(), 342, "assaut"


def pistolet(ctx, o):
    c, b, a = o("couleur", METAL), o("crosse", NOYER), Pieces(ctx)
    a.p("M12,8L10,20L-2,60L1,65L26,70L31,66L44,20L48,13V6Z", c, "M0,58L31,64").p("M16,16L4,54L27,59L39,18Z", b, "".join(f"M{15-q*2.4:.1f},{22+q*7}L{36-q*2.2:.1f},{27+q*7}" for q in range(5))).vis((26, 23), (15, 50), r=1.8)
    a.pontet(44, 76, 12, c, 18).p("M36,2H116L121,5V11L116,14H36Z", c, "M80,2V14M84,8H116")
    a.p("M6,-10L10,-13H124L129,-10V2L126,4H8L6,2Z", c, "M12,-13V4", "".join(f"M{x},-10V1" for x in range(15, 34, 3)), "M100,-13V4M104,-8H126")
    a.p("M64,-10H92V-3H64Z", CLAIR, "M70,-10V-3M88,-10V-3", w=1.2).p("M129,-7H132V1H129Z", POLY, w=1.2)
    a.p("M114,-13L116,-18H121L123,-13Z", c, w=1.3).p("M12,-13V-17H21L22,-13Z", c, w=1.3).p("M6,-4L-2,-9L-4,-15L2,-16L8,-10Z", c, w=1.4)
    a.p("M36,4L54,5V8L36,8Z", c, w=1).vis((38, 6), (72, 8), r=1.8)
    return a.svg(), 132, "poing"


def pistolet_laser(ctx, o):
    c, l, b, a = o("couleur", METAL), o("lueur", "#e0573a"), o("crosse", NOYER), Pieces(ctx)
    a.p("M13,8L10,22L-3,58L0,63L26,68L31,64L43,22L48,14V6Z", b, "".join(f"M{10-q*2.5:.1f},{24+q*7}L{37-q*2.2:.1f},{30+q*7}" for q in range(5))).p("M-4,59L31,66L29,72L-4,65Z", c)
    a.pontet(44, 78, 11, c, 18).p("M96,-5H130V5H96Z", c)
    for x in (103, 111, 119):
        a.p(f"M{x},-10H{x+4}V10H{x}Z", c, w=1.3)
    a.p("M126,-9H140L144,-6V6L140,9H126Z", c, "M131,-9V9").l("M144,-4V4", 2.6, l)
    a.p("M2,-13L8,-18H90L102,-10V8L96,12H10L2,8Z", c, "M2,5H102M90,-18V5", "".join(f"M{x},-14V2" for x in range(10, 30, 4)))
    a.p("M38,-13H88V1H38Z", POLY, w=1.3)
    _lueur(a, "M42,-10H84V-2H42Z", l, "M46,-6H80")
    a.p("M84,-18L87,-24H92L96,-14Z", c, w=1.3).p("M10,-18V-23H18L20,-18Z", c, w=1.3).vis((34, 8), (70, 8), (94, 0), (94, -9), r=1.8)
    return a.svg(), 145, "poing"


# ---------------------------------------------------------------- armes blanches
# Lames biseautées : plat, tranchant clair, gorge foncée. « orne: true » = arme de chef ou de légende : MÊME lame, mêmes proportions,
# même silhouette que la version classique ; seules les finitions changent (garde dorée, gravure, poignée filigranée, petite gemme).
LAME_, DORE, LACET = "#bcc2c8", "#c09a48", "#8d6a48"


class Lame(Pieces):
    """Pièces d'une arme blanche : teintes de lame dérivées, poignée lacée, gemme, gravure."""
    def __init__(self, ctx, o, garde=METAL, poignee="cuir"):
        super().__init__(ctx)
        self.orne = bool(o("orne", False))
        self.col = o("lame", LAME_)
        self.vif, self.ombre, self.creux = (ctx.ton(self.col, f) for f in (1.58, .86, .73))
        self.g = o("garde", DORE if self.orne else garde)
        self.m = o("poignee", "noir" if self.orne else poignee)
        self.lacet = self.g if self.orne else LACET
        self.gem = o("gemme", "rouge") if self.orne else None

    def lame(self, d, tranchant="", gorge="", ombre="", arete="", garde=60, angle=83):
        """d = contour ; il sert aussi à tailler le fourreau. garde = abscisse où finit la garde."""
        self.ctx.lame = (d, garde, angle)
        self.p(d, self.col)
        for q, c in ((ombre, self.ombre), (tranchant, self.vif), (gorge, self.creux)):
            if q:
                self.n(q, c, .9)
        return self.l(arete, .9) if arete else self

    def lacer(self, x0, x1, y0, y1, pas=5, pente=4):
        return self.l("".join(f"M{x},{y0}L{x+pente},{y1}" for x in range(x0, x1, pas)), 1.4, self.lacet)

    def gemme(self, x, y, r=4.4):
        self.s += O(x, y, r, self.ctx.c(self.gem), FIL) + L(f"M{x-r*.45:.1f},{y-r*.15:.1f}L{x-r*.05:.1f},{y-r*.5:.1f}", 1.1, "#ffffff")
        return self

    def rinceau(self, x0, x1, y, h=1.7, pas=16):
        """Gravure dorée ondulante qui suit la lame : y(x) = ligne médiane."""
        d, q = f"M{x0},{y(x0):.1f}", 1
        for x in range(x0, x1, pas):
            m, n, q = x + pas / 2, x + pas, -q
            d += f"Q{m},{y(m)+q*h*2:.1f} {n},{y(n):.1f}"
        return self.l(d, 1.3, DORE).n("".join(f"M{x-1.8},{y(x):.1f}l1.8,-1.8l1.8,1.8l-1.8,1.8Z" for x in (x1 + 5,)), DORE, .6)

    def pendant(self, x, y, f):
        """Élément suspendu (gland, plumes), dessiné vers le bas depuis (0,0). « rotate(0.0) » est réglé selon le port par pend()."""
        b = Pieces(self.ctx)
        f(b)
        self.fond += G(b.svg(), f"translate({x} {y}) rotate(0.0)")
        return self

    def frise(self, x0, x1, y, h=2.6, pas=11):
        """Gravure dorée : losanges et points alternés."""
        d = "".join(f"M{x-h*1.3:.1f},{y}L{x},{y-h}L{x+h*1.3:.1f},{y}L{x},{y+h}Z" for x in range(x0, x1, pas * 2))
        return self.n(d, DORE, .7).l("".join(f"M{x-2},{y}H{x+2}" for x in range(x0 + pas, x1, pas * 2)), 1.6, DORE)


def sabre(ctx, o):
    """Sabre à branche. droit = lame droite."""
    a = Lame(ctx, o, "laiton")
    g = a.g
    if o("droit", False):
        a.lame("M56,-6.5L420,-4.5L458,5L420,7L56,7Z", "M56,7L420,7L458,5L420,2.6L56,2.4Z", "M70,-3.4L380,-2.4V.6L70,1Z")
        if a.orne:
            a.rinceau(76, 176, lambda x: -1.2)
    else:
        a.lame("M56,-6C190,2 330,-4 440,-34L460,-42C432,-14 330,16 200,14C150,13 100,9 56,6Z",
               "M56,6C100,9 150,13 200,14C330,16 432,-14 460,-42C428,-19 328,10.5 200,9C150,8 100,4.5 56,2Z", "M70,-2.6C190,5 310,1 392,-16C310,5.5 190,8.4 70,1Z", angle=80)
        if a.orne:
            a.rinceau(78, 190, lambda x: -.9 + (x - 70) * .042 - max(0, x - 140) ** 2 * .00012)
    if a.orne:
        a.pendant(1, 6, lambda b: b.tige("M0,0C-2,9 2,15 0,24", 1.6, a.gem).p("M-4,24H4L6,38H-6Z", a.gem, "M-2,28V38M2,28V38"))
    a.tige("M53,12C54,34 42,43 26,39C12,35 5,24 5,8", 4.2, g)
    a.p("M8,-7L20,-8.5L54,-6V7.5L20,8.5L8,8Z", a.m).lacer(14, 50, -8, 8, 6)
    a.p("M8,-9.5L20,-10.5L54,-8V-4.5L20,-6.5L8,-5Z", g).p("M0,-9L10,-10V10L2,10L-4,3V-3Z", g, "M5,-9.5V10")
    a.p("M52,-14L58,-13V14L52,16Z", g).p("M52,-14L48,-21L53,-23L58,-13Z", g)
    if a.orne:
        a.p("M58,-5L70,-3.4L74,1L70,5.4L58,5.4Z", g, w=1.2).l("M31,41.4L33,36M24,39.6L27,34.6M38,40.6L38.6,35", 1.1).gemme(0, 0, 2.8)
    return a.svg(), 462, "blanche"


def epee(ctx, o):
    a = Lame(ctx, o, "#7b828a")
    g = a.g
    a.lame("M66,-9.5L404,-6.4L460,0L404,6.4L66,9.5Z", "M66,-9.5L404,-6.4L460,0H66Z", "M68,-2.6L330,-1.8L338,0L330,1.8L68,2.6Z", "M66,9.5L404,6.4L460,0H66Z", "M338,0H456", 70)
    if a.orne:
        a.frise(92, 230, 0, 1.9, 9).p("M66,-9.6H76L82,0L76,9.6H66Z", g, "M70,-6H74L78,0L74,6H70", w=1.2)
        for q in (1, -1):        # quillons effilés à boule
            a.p(f"M57,{q*7}L59,{q*40}L56,{q*45}L60,{q*51}H65L69,{q*45}L66,{q*40}L69,{q*7}Z", g, f"M63,{q*13}V{q*37}M59.4,{q*40}H65.8")
    else:
        a.p("M56,-7L58,-40L53,-48L62,-51L70,-46L68,-36V36L70,46L62,51L53,48L58,40L56,7Z", g, "M62,-34V34")
    a.p("M12,-6L36,-7.5L58,-6V6L36,7.5L12,6Z", a.m).lacer(16, 54, -7, 7)
    if a.orne:
        a.p("M33,-8.2H38V8.2H33Z", g, w=1.2).p("M55,-9H71V9H55Z", g).gemme(63, 0, 3.6)
    a.p("M12,-8L5,-13H-5L-12,-6V6L-5,13H5L12,8Z", g)
    a.s += O(0, 0, 7.5, "none", FIL)
    return (a.gemme(0, 0, 3.6) if a.orne else a.vis((0, 0), r=3.6, col=g)).svg(), 464, "blanche"


def glaive(ctx, o):
    a = Lame(ctx, o, "laiton", "creme")
    g = a.g
    a.lame("M74,-13L120,-11L200,-14L262,-15L322,0L262,15L200,14L120,11L74,13Z", "M74,-13L120,-11L200,-14L262,-15L322,0H74Z", "", "M74,13L120,11L200,14L262,15L322,0H74Z", "M74,0H320", 78)
    if a.orne:
        a.n("M84,-3H196L204,0L196,3H84Z", a.creux, .9).frise(94, 196, 0, 1.9, 9).p("M74,-7H82L87,0L82,7H74Z", g, w=1.2)
    a.p("M60,-24L74,-22V22L60,24L56,14V-14Z", g, "M64,-20V20" if not a.orne else "M61,-19L69,-17.6V17.6L61,19M61,-12L69,-9M61,12L69,9")
    a.p("M14,-7L22,-10L31,-7L40,-10L49,-7L58,-9V9L49,7L40,10L31,7L22,10L14,7Z", a.m, "M22,-10V10M31,-7V7M40,-10V10M49,-7V7")
    if a.orne:
        a.p("M29,-8H33V8H29Z", g, w=1.1).p("M47,-8H51V8H47Z", g, w=1.1)
    a.p("M16,-9L8,-15L-6,-15L-14,-6V6L-6,15L8,15L16,9Z", g, "M-6,-15V15M8,-15V15")
    return (a.gemme(1, 0, 3.8) if a.orne else a).svg(), 324, "blanche"


def rapiere(ctx, o):
    a = Lame(ctx, o, "#8c939b", "noir")
    g = a.g
    a.lacet = g if a.orne else "#b9bec4"
    a.lame("M70,-4.5L430,-2L470,0L430,2L70,4.5Z", "", "", "M70,4.5L430,2L470,0H70Z", "M70,0H460", 86)
    a.tige("M72,18C58,40 26,40 4,8", 3, g)
    if a.orne:
        a.tige("M60,-12C62,-28 58,-38 50,-40C45,-40 44,-34 48,-33", 3, g).tige("M60,12C62,28 66,38 74,40C79,40 80,34 76,33", 3, g)
        a.p("M82,-5H98L103,0L98,5H82Z", g, w=1.2).l("M87,0H98", 1)
    else:
        a.tige("M58,-38C56,-20 60,20 58,38", 4, g).vis((58, -40), (58, 40), r=4, col=g)
    a.p("M60,-24L74,-20C86,-10 86,10 74,20L60,24C66,10 66,-10 60,-24Z", g, "M68,-18C78,-8 78,8 68,18").fentes((70,), -12, 7, 3).fentes((74,), -1.5, 7, 3).fentes((70,), 9, 7, 3)
    a.p("M12,-5.5L34,-7L62,-5.5V5.5L34,7L12,5.5Z", a.m).lacer(15, 58, -6, 6)
    a.p("M12,-6L6,-10H-4L-10,-4V4L-4,10H6L12,6Z", g, "M1,-10V10" if not a.orne else "")
    return (a.gemme(0, 0, 3.4) if a.orne else a).svg(), 472, "blanche"


def sabre_abordage(ctx, o):
    a = Lame(ctx, o, METAL, NOYER)
    g = a.g
    a.lame("M58,-8C160,-4 250,-8 330,-28L352,-32C346,-6 320,16 272,20C200,25 120,18 58,11Z",
           "M58,11C120,18 200,25 272,20C320,16 346,-6 352,-32C334,-6 310,8 270,12.5C200,18 120,11 58,4.5Z", "M70,-4C160,1 240,-3 306,-16C240,3 160,6 70,1Z", garde=64, angle=77)
    if a.orne:
        a.rinceau(82, 206, lambda x: -1.3 + (x - 70) * .018).p("M58,-8.6L70,-7L76,1L70,9.6L58,11Z", g, "M62,-4.6L68,-3.8L71.6,1L68,6L62,7", w=1.2)
    a.p("M50,-15L60,-14V16C60,38 40,50 18,42C4,36 -4,22 -2,9H6C6,20 12,28 22,30C36,33 46,24 48,12Z", g, "M53,10C52,30 38,40 20,35")
    if a.orne:
        a.l("M3,16L-1,18M7,24L2,28M14,30L10,36M22,33L20,40M32,33L34,40M41,28L46,34M47,20L54,24", 1.1)
    else:
        a.vis((30, 38), (12, 30), r=2)
    a.p("M8,-8L28,-6.5L50,-8V9L28,7.5L8,9Z", a.m, "" if a.orne else "M18,-7V8M28,-6.5V7.5M38,-7V8").p("M8,-10L-2,-9L-7,-2V5L-2,11H8Z", g)
    if a.orne:
        a.lacer(12, 46, -7, 8, 6).gemme(0, 1, 3.2)
    return a.svg(), 354, "blanche"


def machette(ctx, o):
    a = Lame(ctx, o, METAL, "creme" if o("orne", False) and "poignee" not in o.d else POLY)
    a.m = o("poignee", "creme" if a.orne else POLY)
    a.col = o("lame", METAL)
    a.lame("M70,-9L210,-13L300,-16L326,-4C326,14 306,26 280,26L200,15L70,9Z", "M70,9L200,15L280,26C306,26 326,14 326,-4L320,-7C318,8 302,18 280,18L200,8L70,3Z", arete="M84,-5L206,-8.6L290,-11", garde=72)
    d = "M0,-9L16,-7L40,-9L72,-10V10L40,9L20,8L8,16L-2,13Z"
    if a.orne:          # corne, viroles dorées, frise gravée
        a.rinceau(92, 268, lambda x: 0 if x < 200 else (x - 200) * .02)
        a.p(d, a.m, "M10,-2L26,-3M12,4L28,3M38,-2H50M36,4H52").p("M60,-11.4H73V11.4H60Z", a.g, "M64,-11V11M69,-11V11").p("M28,-9H32V9H28Z", a.g, w=1.1)
        a.pendant(1, 9, lambda b: b.tige("M0,0C-5,6 -5,14 0,20C4,14 4,6 0,0", 1.5, LACET).p("M-3,19H3V27H-3Z", a.g))
        a.gemme(66.5, 0, 2.6)
    else:
        a.p(d, a.m, "M22,-7V8M30,-8V8M38,-9V9M46,-9V9M54,-9V9").vis((12, 2), (62, 0), r=2.6).tige("M-1,10C-14,18 -14,30 -4,34", 1.8, LACET)
    return a.svg(), 328, "blanche"


def couteau(ctx, o):
    a = Lame(ctx, o, METAL, POLY)
    a.col = o("lame", LAME_ if a.orne else METAL)
    a.lame("M76,-9L186,-9L214,-4L232,6C216,11 200,11 188,11H76Z", "M76,11H188C200,11 216,11 232,6C214,7 200,4 188,4H76Z", garde=78)
    if a.orne:
        a.rinceau(90, 184, lambda x: -2.6).p("M76,-9H84L89,0L84,11H76Z", a.g, w=1.2)
    else:
        a.l("M92,-8.6l4,4l4,-4l4,4l4,-4l4,4l4,-4l4,4l4,-4l4,4l4,-4l4,4l4,-4", 1.4).fentes((106,), -2, 66, 3.4)
    a.p("M70,-18H77V18H70L66,13V-13Z", a.g)
    a.p("M8,-9L24,-7.5L48,-8.5L68,-7.5V9L56,8L44,10L32,8L20,10L8,9Z", a.m, "" if a.orne else "M16,-8V9M24,-7.5V9M32,-8V8M40,-8V9M48,-8V9M56,-8V8")
    if a.orne:
        a.lacer(12, 64, -8, 9)
    a.p("M8,-10H-4L-8,-5V5L-4,10H8Z", a.g)
    return (a.gemme(0, 0, 3) if a.orne else a.vis((73, -13), (73, 13), r=1.8).vis((-1, 0), r=2.4)).svg(), 234, "blanche"


def poignard_tranchee(ctx, o):
    """Poignard à garde en poing américain."""
    a = Lame(ctx, o, METAL, NOYER)
    a.lame("M84,-8.5L196,-7L236,1L196,8L84,8.5Z", "M84,-8.5L196,-7L236,1H84Z", "M90,-1.4H160L166,1L160,3.4H90Z", "M84,8.5L196,8L236,1H84Z", "M166,1H234", 88)
    a.p("M4,6H84V16L78,34L70,30L62,37L54,31L46,38L38,31L30,37L22,30L12,33L4,20ZM12,10H76V15L70,25H18L12,18Z", a.g)
    a.p("M4,-9L24,-7.5L44,-9.5L64,-7.5L82,-9V8L64,10L44,8.5L24,10L4,8Z", a.m, "M14,-8V9M24,-7.5V10M34,-8V9M44,-9.5V8.5M54,-8V9M64,-7.5V10M74,-8V9")
    if a.orne:
        a.frise(100, 160, 1, 1.8, 9).p("M42,-9.6H46V8.8H42Z", a.g, w=1.1).l("M22,27.5V29M30,28V33M38,27.5V29M46,28V34M54,27.5V29M62,28V33", 1.1)
    else:
        a.vis((20, 0), (66, 0), r=2.4)
    a.p("M80,-15H88V14H80Z", a.g).p("M4,-10H-4L-12,-3V3L-4,10H4Z", a.g)
    return (a.gemme(-3, 0, 3) if a.orne else a).svg(), 238, "blanche"


def hache(ctx, o):
    a = Lame(ctx, o, METAL)
    b, t = o("bois", "#4a3026" if a.orne else NOYER), o("tete", METAL)
    a.p("M0,-6L10,-8L60,-5.5L372,-6V6L60,6.5L10,9L0,7Z", b).bois(b, "M70,-2C150,-4 230,0 290,-2", "M90,3C160,1 220,4 290,2").p("M14,-7.5L70,-6V7L14,9Z", a.m).lacer(18, 66, -8, 9, 6)
    a.p("M312,6L306,24C304,40 296,52 284,62C312,72 352,70 376,56C364,46 358,36 356,22L354,6Z", t).n("M284,62C312,72 352,70 376,56L369,50C348,60 316,62 293,54Z", a.vif, 1.2)
    a.p("M314,-6L322,-20L336,-46L345,-20L352,-6Z", t).n("M336,-46L345,-20L352,-6H336Z", a.ombre, .9)
    if a.orne:          # filet et entrelacs gravés, sans toucher au fer
        a.l("M317,13L312,27C310,38 305,46 299,52C320,58 344,57 362,49C354,42 351,33 350,24L348,13Z", 1.3, a.g)
        a.n("M331,25l5.5,8l-5.5,8l-5.5,-8Z", a.g, .8).l("M319,33H323M339,33H343M331,17V21M331,45V49", 1.4, a.g)
    else:
        a.l("M316,14L312,34M348,14L351,34")
    a.p("M308,-10H358V10H308Z", a.g, "M313,-10V10M353,-10V10" if a.orne else "").p("M284,-4H308V4H284L278,0Z", a.g).vis((294, 0), r=1.8).p("M358,-8H376L382,0L376,8H358Z", a.g)
    if a.orne:
        a.gemme(333, 0, 4).p("M70,-7H76V7.6H70Z", a.g, w=1.2).p("M0,-7.4L10,-9V10L0,8Z", a.g)
    else:
        a.vis((320, 0), (346, 0), r=2.6)
    return a.svg(), 382, "outil"


def masse(ctx, o):
    """Masse à ailettes."""
    a = Lame(ctx, o, METAL)
    t = o("tete", CLAIR)
    a.p("M0,-5.5H292V5.5H0Z", METAL, "M80,-2H226").p("M10,-7.5H72V7.5H10Z", a.m).lacer(14, 70, -7, 7, 6)
    if a.orne:          # spirale dorée sur la hampe
        a.l("".join(f"M{x},5L{x+9},-5" for x in range(88, 214, 14)), 1.8, a.g)
    a.p("M72,-12H79V12H72Z", a.g).p("M10,-9L2,-12L-9,-5V5L2,12L10,9Z", a.g)
    a.p("M232,-8L244,-10L262,-34L276,-30L292,-10L302,-6V6L292,10L276,30L262,34L244,10L232,8Z", t, "M244,-10H292M244,10H292").n("M244,10L262,34L276,30L292,10Z", METAL, 1.2)
    a.p("M240,-4.5L254,-9L288,-8L300,0L288,8L254,9L240,4.5Z", a.vif, "M240,0H300").p("M300,-6L322,0L300,6Z", t)
    if a.orne:
        a.l("M252,-13L264,-28L273,-25.6L284,-13M252,13L264,28L273,25.6L284,13", 1.4, a.g).p("M228,-9H236V9H228Z", a.g, w=1.2).gemme(1, 0, 3)
    return a.p("M222,-10H233V10H222Z", a.g).svg(), 322, "outil"


def epee_chaine(ctx, o):
    """Épée à chaîne dentée motorisée. couleur = plaque centrale."""
    a = Lame(ctx, o, METAL, POLY)
    c, d = o("couleur", "#2f4a5c" if a.orne else "#7a3a34"), a.vif if a.orne else CLAIR
    for x in range(140, 372, 15):
        for q, y in ((-1, -20), (1, 22)):
            a.p(f"M{x},{y}L{x+4},{y+q*11}L{x+12},{y+q*6}L{x+13},{y}Z", d, w=1.2)
    for x, y in ((384, -14), (393, 0), (384, 15)):
        a.p(f"M{x},{y-6}L{x+13},{y}L{x},{y+6}Z", d, w=1.2)
    a.p("M122,-22H372L390,-8V10L372,24H122Z", METAL, "M130,-16H368L383,-5V7L368,18H130", "".join(f"M{x},-22V-16M{x},18V24" for x in range(138, 372, 15)))
    if a.orne:
        a.p("M128,-12.4H341L355,.4V1.6L341,14.4H128Z", a.g, w=1.2).p("M130,-9.4H340L350,1L340,11.4H130Z", c, w=1.1).frise(156, 336, 1, 3, 13)
    else:
        a.p("M130,-10H340L352,0V2L340,12H130Z", c, "M130,1H346")
        a.vis((146, -4), (146, 7), (332, -4), (332, 7), (238, 1), r=2.6).fentes(range(162, 226, 16), -1, 10, 4).fentes(range(252, 316, 16), -1, 10, 4)
    ctx.lame = (None, 132, 84)          # portée à nu, sans fourreau
    a.p("M66,-20L78,-30H124L130,-24V26H80L66,16Z", METAL, "M78,-30V26" + ("" if a.orne else "M84,-22H120M84,-16H120M84,-10H112"))
    if a.orne:          # liseré et disque dorés sur le boîtier
        a.l("M84,-24H121L124,-21V20H86L84,18Z", 1.6, a.g).vis((104, -2), r=11, col=a.g).gemme(104, -2, 5).l("M96,14H112M96,-17H112", 1.4, a.g)
    else:
        a.vis((104, 8), r=9, col=CLAIR).vis((104, 8), r=3).vis((86, 20), (122, 20), r=2)
    a.p("M4,-9L66,-10V11L4,10Z", a.m, "".join(f"M{x},-9V10" for x in range(14, 64, 8))).p("M4,-12H-8L-12,-6V7L-8,13H4Z", a.g).p("M84,-30V-37H112V-30Z", c, "M92,-37V-30M98,-37V-30M104,-37V-30")
    return a.tige("M-8,8C-18,26 26,46 72,28", 3, a.g).svg(), 408, "outil"


def lame_energie(ctx, o):
    a = Lame(ctx, o, "#667084", POLY)
    c, l = o("couleur", "#3f4757" if a.orne else "#667084"), o("lueur", "#59d0e0")
    d = "M92,-13H372L424,4L404,16H92Z"
    a.lame(d, garde=98)
    a.p(d, c, "M92,-7H366L392,2").n("M92,16H404L424,4L396,7H92Z", l, 1.3).l("M96,11.6H400", 1.8, ctx.ton(l, 1.7)).fentes((112, 134, 156), -3, 16, 4, l)
    if a.orne:
        a.l("M100,-10H368", 1.5, a.g).frise(192, 352, -1, 2.6, 11).p("M98,-13H104V7H98Z", a.g, w=1.1)
    else:
        a.l("M196,-1H330M196,3H300")
    a.p("M66,-20H92L98,-12V18L90,26H66L60,18V-14Z", a.g if a.orne else POLY, "M72,-20V26").n("M78,-10H88V14H78Z", l, 1.3).l("M83,-6V10", 1.8, ctx.ton(l, 1.7))
    a.p("M6,-8L60,-9V10L6,9Z", a.m, "" if a.orne else "".join(f"M{x},-8V9" for x in range(14, 58, 7)))
    if a.orne:
        a.lacer(12, 56, -8, 9, 6)
    return a.p("M6,-11H-6L-10,-5V6L-6,12H6Z", a.g).vis((-2, 0), r=2.8, col=l).tige("M64,22C50,34 18,34 0,12", 3, a.g).svg(), 426, "blanche"


def pelle(ctx, o):
    m, b, a = o("metal", CLAIR), o("bois", NOYER), Pieces(ctx)
    a.p("M4,-6.5H206V6.5H4Z", b).bois(b, "M20,-1.5C70,-3 130,1 190,-1").p("M-8,-24H8V24H-8Z", b, "M-3,-24V24").vis((0, 0), r=2.2)
    a.p("M224,-34L232,-42H288L322,-28L350,0L322,28L288,42H232L224,34L230,14V-14Z", m).n("M288,42L322,28L350,0L322,-28L288,-42L292,-35L317,-22L339,0L317,22L292,35Z", ctx.ton(m, 1.6), .9)
    a.l("M244,-32H282M244,32H282M250,-14L300,-10M250,14L300,10")
    return a.p("M190,-9H226L262,-7L280,0L262,7L226,9H190Z", METAL, "M196,-9V9").vis((206, 0), (222, 0), r=2.2).svg(), 350, "outil"


def massue(ctx, o):
    """Gourdin clouté de tranchée."""
    m, b, a = o("metal", METAL), o("bois", NOYER), Pieces(ctx)
    for x in (204, 228, 252):
        for q in (1, -1):
            a.p(f"M{x},{q*13}L{x+8},{q*33}L{x+16},{q*13}Z", CLAIR).n(f"M{x+8},{q*33}L{x+16},{q*13}H{x+8}Z", METAL, .8)
    a.p("M2,-9L12,-8L60,-7L204,-13V13L60,7L12,8L2,9L-3,3V-3Z", b).bois(b, "M70,-2C110,-5 150,-2 190,-5", "M80,4C120,3 160,6 190,5").p("M12,-8.4L64,-7.4V7.4L12,8.4Z", "cuir")
    a.l("".join(f"M{x},-8L{x+4},8" for x in range(17, 60, 6)), 1.4, LACET).p("M272,-7L300,0L272,7Z", CLAIR, "M272,0H296")
    return a.p("M194,-17H266L274,-10V10L266,17H194Z", m, "M200,-17V17M222,-17V17M246,-17V17M262,-17V17").vis((211, -8), (211, 8), (234, -8), (234, 8), (254, -8), (254, 8), r=2.2).svg(), 300, "outil"


# ---------------------------------------------------------------- armes d'hast
def _hampe(ctx, o, n, a=None):
    b, a = o("bois", NOYER), a or Pieces(ctx)
    a.p(f"M4,-4.6H{n}V4.6H4Z", b).bois(b, *(f"M{x},{y}C{x+30},{y-1.5} {x+60},{y+1.5} {x+90},{y}" for x, y in zip(range(40, n - 90, 130), (0, 1, -1, 0, 1, -1, 0, 1))))
    return a.p("M26,-6.4H4L-4,-2V2L4,6.4H26Z", METAL, "M20,-6.4V6.4")


def lance(ctx, o):
    a = Lame(ctx, o)
    _hampe(ctx, o, 956, a)
    f = o("flamme")
    if f:
        x, y = (f + f)[:2] if isinstance(f, list) else (f, f)
        a.s += P("M940,4C938,20 942,34 938,50C900,46 860,56 818,52C828,44 838,36 846,27C862,24 900,30 940,27Z", ctx.c(y), D) + P("M940,4V27C900,30 862,24 846,27C838,18 828,10 818,5C860,9 900,0 940,4Z", ctx.c(x), D)
    a.p("M964,-5L980,-13L1000,-10L1044,0L1000,10L980,13L964,5Z", a.col).n("M964,-5L980,-13L1000,-10L1044,0H964Z", a.vif, .9).l("M964,0H1040", .9)
    if a.orne:
        a.frise(980, 1012, 0, 2.2, 8)
    a.p("M934,-7H968V7H934Z", a.g, "M940,-7V7" + ("M944,-7L950,7M950,-7L956,7M962,-7V7" if a.orne else ""))
    return (a if a.orne else a.vis((952, 0), r=2.2)).svg(), 1044, "hast"


def hallebarde(ctx, o):
    a = Lame(ctx, o)
    t = o("tete", METAL)
    _hampe(ctx, o, 920, a)
    a.p("M884,-6L880,-22L862,-30C856,-46 858,-62 866,-76C888,-74 912,-62 926,-44L920,-26L914,-6Z", t, "" if a.orne else "M888,-12L886,-26M908,-12L910,-26")
    a.n("M862,-30C856,-46 858,-62 866,-76C888,-74 912,-62 926,-44L919,-42C906,-56 888,-65 871,-67C866,-56 865,-44 869,-27Z", a.vif, 1.1)
    if a.orne:
        a.l("M889,-10L886,-24L874,-31C871,-41 872,-50 876,-60C891,-57 904,-49 912,-38L913,-28L909,-10M884,-46C892,-52 900,-44 894,-38S884,-30 890,-24", 1.3, a.g)
    a.p("M886,6L890,24L898,46L906,24L912,6Z", t).n("M898,46L906,24L912,6H898Z", a.ombre, .9)
    a.p("M932,-7L952,-9L1040,0L952,9L932,7Z", a.col).n("M932,-7L952,-9L1040,0H932Z", a.vif, .9).l("M932,0H1036", .9)
    a.p("M866,-8H938V8H866Z", a.g, "M874,-8V8M930,-8V8").vis((882, 0), (922, 0), r=2.4)
    return (a.gemme(902, 0, 3.8) if a.orne else a.vis((902, 0), r=2.4)).svg(), 1040, "hast"


def baton(ctx, o):
    s = _hampe(ctx, o, 960).svg() + emblem(ctx, {"type": "disque", "couleur": o("couleur", "or")}, 985, 0, 26, D)
    e = o("embleme", "etoile")
    return s + G(emblem(ctx, {"type": e, "couleur": o("couleur_embleme", "rouge")}, 0, 0, 17), "translate(985 0) rotate(90)"), 1012, "hast"


def etendard(ctx, o):
    """Porte-drapeau : reprend le drapeau de la planche si « drapeau » est absent."""
    d = o("drapeau") or ctx.pal.get("_drapeau") or {"type": "bandes", "couleurs": ["blanc", "rouge"]}
    # étoffe flottant vers l'intérieur, donc vue de revers (guindant contre la hampe) ; soldat() la place derrière la tête
    w, h = dimensions(d, 232, 150)
    ctx.etoffe = G(_drap(ctx, dict(d, contour=5), w, h), "translate(1086 -4) rotate(90) scale(-1 1)")
    s = _hampe(ctx, o, 1094).svg() + P("M1090,-6L1104,-11L1140,0L1104,11L1090,6Z", ctx.c("or"), D)
    return s, 1140, "hast"


ARMES = {k: globals()[k] for k in (
    "fusil", "mousquet", "fusil_levier", "fusil_barillet", "fusil_semi", "fusil_assaut", "fusil_compact", "mitraillette", "mitrailleuse", "pistolet_mitrailleur", "mitrailleuse_legere", "lance_roquettes", "fusil_energie",
    "fusil_laser", "lance_flammes", "fusil_pompe", "lance_grenades", "pistolet", "pistolet_laser",
    "sabre", "epee", "glaive", "rapiere", "sabre_abordage", "machette", "couteau", "poignard_tranchee", "hache", "masse", "massue", "epee_chaine", "lame_energie",
    "pelle", "lance", "hallebarde", "baton", "etendard")}


# hampe passée dans la boucle de ceinture, juste sous la tête (abscisse avant mise à l'échelle)
BOUCLE = {"hache": 280, "masse": 208, "massue": 184, "pelle": 180}


def pend(svg, angle):
    """Remet à la verticale les éléments suspendus d'une arme inclinée."""
    return svg.replace("rotate(0.0)", f"rotate({angle})")


def arme(ctx, spec, ou="arme"):
    o = spec if isinstance(spec, Opt) else Opt(spec)
    if o.type not in ARMES:
        raise Erreur(f"{ou} : arme inconnue {o.type!r}. Types : {', '.join(ARMES)}")
    ctx.lame = None
    svg, n, cat = ARMES[o.type](ctx, o)
    k = ECHELLE.get(o.type, 1)
    return (G(svg, f"scale({k})") if k != 1 else svg), n * k, cat, o


# Taille réelle : un soldat fait 970 unités pour environ 1,78 m, soit 545 unités par mètre.
# Fusil 1,10 m sans baïonnette, fusil d'assaut 0,85 m, fusil à pompe 0,90 m, mitrailleuse 1,10 m, sabre 0,95 m…
ECHELLE = {"pistolet_mitrailleur": 1.3, "mitrailleuse_legere": 1.32, "lance_roquettes": 1.3, "fusil": 1.15, "fusil_levier": 1.2, "fusil_barillet": 1.2, "fusil_semi": 1.2, "fusil_compact": 1.2, "mousquet": 1.18, "fusil_assaut": 1.13, "fusil_laser": 1.16, "fusil_energie": 1.12, "fusil_pompe": 1.28, "mitraillette": 1.28,
           "mitrailleuse": 1.25, "lance_grenades": 1.22, "lance_flammes": 1.14, "pistolet": 1.1, "pistolet_laser": 1.1, "sabre": 1.12, "epee": 1.12,
           "pelle": 1.08, "massue": 1.12, "glaive": 1.1, "rapiere": 1.24, "sabre_abordage": 1.15, "machette": 1.05, "couteau": .88, "poignard_tranchee": .92,
           "hache": 1.1, "masse": 1.12, "epee_chaine": 1.15, "lame_energie": 1.15}
# prises de main (poignée : distance et retrait sous l'axe ; fût : idem), avant mise à l'échelle
PRISES = {"pistolet_mitrailleur": (112, 28, 206, 30), "mitrailleuse_legere": (108, 28, 268, 8), "lance_roquettes": (150, 8, 262, 8), "fusil": (113, 26, 290, 8), "fusil_levier": (104, 15, 262, 8), "fusil_barillet": (108, 20, 282, 12), "fusil_semi": (112, 28, 290, 8), "fusil_compact": (144, 32, 240, 2),
           "mousquet": (112, 26, 300, 6), "fusil_assaut": (112, 32, 262, 6), "fusil_laser": (106, 32, 238, 6), "fusil_energie": (116, 32, 334, 4),
          "fusil_pompe": (93, 24, 264, 10), "mitraillette": (94, 27, 214, 6), "mitrailleuse": (104, 28, 268, 4), "lance_grenades": (106, 32, 259, 26), "lance_flammes": (80, 30, 223, 26)}
LAME = {"fusil": 120, "mousquet": 130, "fusil_laser": 96}      # part de la baïonnette dans la longueur


def corps_arme(o, n):
    """Longueur sans la baïonnette : c'est elle qui dit où la main peut saisir l'arme."""
    return n - (LAME[o.type] * ECHELLE[o.type] if o.type in LAME and o("baionnette", o.type != "fusil_laser") else 0)


# encombrement sous l'axe du canon, pour poser les légendes
DESSOUS = {"pistolet_mitrailleur": 100, "mitrailleuse_legere": 74, "lance_roquettes": 60, "fusil": 74, "mousquet": 74, "fusil_levier": 66, "fusil_barillet": 67, "fusil_semi": 73, "fusil_compact": 86, "fusil_assaut": 100, "mitraillette": 88, "mitrailleuse": 74, "fusil_energie": 66, "fusil_laser": 62, "lance_flammes": 62, "fusil_pompe": 62, "lance_grenades": 62, "pelle": 42, "massue": 36, "hache": 84, "masse": 50, "epee_chaine": 58, "lame_energie": 58, "glaive": 38, "rapiere": 50, "sabre_abordage": 48, "machette": 60, "couteau": 26, "poignard_tranchee": 52, "pistolet_laser": 73, "pistolet": 71, "sabre": 60, "epee": 64,
           "lance": 54, "hallebarde": 42, "baton": 28, "etendard": 14}


# ---------------------------------------------------------------- armes décrites par une fiche (skill gm-armurerie)
DESSUS = {"mitrailleuse_legere": 96}                 # encombrement au-dessus de l'axe, quand il dépasse celui des armes du catalogue


def depuis_fiche(spec, dossier="."):
    """{"fiche": "corbeau", "habillage": …, "porte": …} -> {"type": …} : inscrit l'arme de la fiche au catalogue."""
    if not isinstance(spec, dict) or "fiche" not in spec:
        return spec
    spec = dict(spec)
    ref, hab = spec.pop("fiche"), spec.pop("habillage", None)
    f = fiche_arme.lire(ref, dossier, hab)
    nom, groupes = f"fiche:{f['id']}" + (f":{hab if isinstance(hab, str) else 'local'}" if hab else ""), fiche_arme.noms_groupes(f)

    def dessine(ctx, o):
        actifs = [g for g in groupes if o(g, False)]
        if f.get("lame"):
            ctx.lame = (f["lame"]["trace"], f["lame"]["garde"], f["lame"].get("angle", 83))
        d = fiche_arme.Dessin(ctx, f, False, fiche_arme.MM, couleurs=o("couleurs", None)).joue(actifs)
        return d.svg(), f["longueur"] + (f.get("baionnette", 0) if "baionnette" in actifs else 0), f["port"]

    ARMES[nom], ECHELLE[nom] = dessine, fiche_arme.MM           # la fiche est cotée en millimètres
    _, _, y0, y1 = fiche_arme.etendue(f)
    DESSOUS[nom], DESSUS[nom] = max(y1, 40) + 14, -y0 + 10
    if f.get("prises"):
        PRISES[nom] = tuple(f["prises"])
    if f.get("baionnette") and "baionnette" in groupes:
        LAME[nom] = f["baionnette"]
        spec.setdefault("baionnette", False)
    return {**spec, "type": nom}
