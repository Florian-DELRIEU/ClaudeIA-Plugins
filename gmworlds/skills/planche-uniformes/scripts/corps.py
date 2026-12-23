"""Corps, vestes, jambes, équipement, insignes. Repère : axe x=0, y=0 crâne, y=970 semelles, 1 unité = 1 px à l'échelle 1.
La gauche de l'image est la droite du soldat."""
import re
from dessin.base import *
from dessin.drapeau import emblem, cocarde, drapeau
from armes import arme, corps_arme, pend, ARMES, BOUCLE, ECHELLE, PRISES
from coiffes import COIFFES, FERMEES, coiffe
import elements as el


def xo(y):   # bord extérieur de la manche
    return 107 + 33 * ((y - 190) / 245) ** .8 if y > 190 else 107


# ---------------------------------------------------------------- tête
VISAGES = "moustache moustache_large barbe barbe_longue favoris bouc lunettes lunettes_protection masque_gaz foulard cagoule cicatrice bandeau_oeil lunettes_soleil masque_acier respirateur oeil_bionique".split()


def tete(ctx, s, nue):
    peau = ctx.c(PEAUX.get(s("peau", "claire"), s("peau", "claire")))
    ch = s("cheveux", "#3f342b")
    h = ctx.c(ch)
    g = P("M-23,118V170H23V118Z", peau) + L("M-22,143C-10,152 10,152 22,143", D, ctx.ton(PEAUX.get(s("peau", "claire"), s("peau", "claire")), .88))
    g += mir(O(38, 90, 7, peau, D + .6, 12))
    g += P("M-37,50V92C-37,118 -16,140 0,140C16,140 37,118 37,92V50C37,20 -37,20 -37,50Z", peau)
    if ch != "chauve" and h:
        g += mir(P("M37,50V86H29L28,62L22,50Z", h, D))
        if nue:
            g += P("M-38,72C-44,20 -22,4 2,6C26,4 44,20 38,72L31,66C30,48 22,40 8,42C-8,46 -22,40 -28,48L-31,66Z", h)
    v = s("visage", []) or []
    v = [v] if isinstance(v, (str, dict)) else v
    connus = VISAGES
    for f in v:
        o = Opt(f)
        c = ctx.c(o("couleur", ch)) if o.type not in ("foulard", "cagoule", "masque_gaz", "lunettes_protection", "lunettes_soleil", "bandeau_oeil", "masque_acier", "respirateur", "oeil_bionique") else None
        t = o.type
        if t == "moustache":
            g += P("M0,107C-9,101 -18,108 -27,106C-22,117 -8,118 0,112C8,118 22,117 27,106C18,108 9,101 0,107Z", c, D)
        elif t == "moustache_large":
            g += P("M0,106C-12,99 -24,110 -44,102C-36,120 -10,121 0,113C10,121 36,120 44,102C24,110 12,99 0,106Z", c, D)
        elif t in ("barbe", "barbe_longue"):
            b = 196 if t == "barbe_longue" else 152
            g += P(f"M-38,78L-36,104C-34,{b-22} -14,{b} 0,{b}C14,{b} 34,{b-22} 36,104L38,78L29,90C26,104 12,100 0,104C-12,100 -26,104 -29,90Z", c, D + .6) + L("M-9,115C-3,119 3,119 9,115", D)
        elif t == "favoris":
            g += mir(P("M38,66L37,104C34,116 27,122 24,120L28,66Z", c, D))
        elif t == "bouc":
            g += P("M-11,118C-4,114 4,114 11,118L7,146C3,152 -3,152 -7,146Z", c, D)
        elif t == "lunettes":
            g += mir(O(14, 87, 8, "#dfeaf2", D) + L("M22,86L36,83", D)) + L("M-6,86C-2,83 2,83 6,86", D)
        elif t == "lunettes_soleil":
            g += mir(P("M4,80H30L27,94C20,98 10,97 6,92Z", ctx.c(o("couleur", "noir")), D) + L("M30,82L37,82", D)) + L("M-5,82H5", D)
        elif t == "lunettes_protection":
            g += P("M-38,76H38V94H-38Z", ctx.c(o("couleur", "noir")), D) + P("M-28,74H28C32,82 30,94 26,100H6L0,95L-6,100H-26C-30,94 -32,82 -28,74Z", ctx.c(o("verre", "#a9c4cc")), D + .6) + L("M-20,80L-12,94", D, "#fff")
        elif t == "masque_gaz":
            k = ctx.c(o("couleur", "kaki_fonce"))
            g += P("M-37,62C-20,54 20,54 37,62L34,110C28,136 14,146 0,146C-14,146 -28,136 -34,110Z", k) + mir(O(16, 88, 11, "#b8cbd0", D + .8) + L("M12,92L19,83", F, "#fff")) + O(0, 128, 14, ctx.c("gris_fonce"), D + .6) + "".join(O(x, y, 1.8, NOIR, 0) for x, y in ((0, 128), (-6, 124), (6, 124), (-6, 132), (6, 132)))
        elif t == "foulard":
            g += P("M-38,92C-20,102 20,102 38,92L36,118C28,140 14,152 0,156C-14,152 -28,140 -36,118Z", ctx.c(o("couleur", "sable")), D + .6) + L("M-26,112C-10,122 10,122 26,112M-16,132C-6,137 6,137 16,132", F)
        elif t == "cagoule":
            g += P("M-40,40V96C-38,126 -26,140 -24,166H24C26,140 38,126 40,96V40ZM-28,76H28C32,84 30,92 26,96C10,92 -10,92 -26,96C-30,92 -32,84 -28,76Z", ctx.c(o("couleur", "noir")), D + .6, x='fill-rule="evenodd"')
        elif t == "cicatrice":
            g += L("M16,78L26,110M16,88L24,86M18,98L27,96", D, "#a5554a")
        elif t == "masque_acier":
            k = o("couleur", "acier")
            g += P("M-38,60C-20,52 20,52 38,60L35,112L20,140L0,148L-20,140L-35,112Z", ctx.c(k), D + 1) + L("M0,56V146M-34,104C-14,112 14,112 34,104", F, ctx.ton(k, .5)) + mir(P("M7,82L29,78L30,86L8,90Z", NOIR, F) + "".join(O(x, 124, 1.8, NOIR, 0) for x in (7, 14)) + O(31, 68, 2, NOIR, 0))
        elif t == "respirateur":
            k = o("couleur", "gris_fonce")
            g += L("M-37,84L-20,104M37,84L20,104", 5, ctx.c("cuir")) + P("M0,94C14,96 26,104 27,116C26,134 14,146 0,148C-14,146 -26,134 -27,116C-26,104 -14,96 0,94Z", ctx.c(k), D + .8)
            g += mir(O(26, 126, 12, ctx.c(o("filtres", "laiton")), D + .6) + O(26, 126, 6, "none", F)) + P("M-8,112H8L6,132H-6Z", ctx.c("noir"), D) + L("M-5,118H5M-5,124H5", F, "#8a8a8e")
        elif t == "oeil_bionique":
            g += P("M3,72L34,66L38,92L26,102L6,98Z", ctx.c(o("couleur", "acier")), D) + O(18, 86, 9, ctx.c("noir"), D) + O(18, 86, 4.5, ctx.c(o("lueur", "#e0402f")), 0) + "".join(O(x, y, 1.5, NOIR, 0) for x, y in ((9, 76), (31, 72), (30, 95)))
        elif t == "bandeau_oeil":
            g += L("M-37,70L37,88", D + 1.4) + O(16, 85, 10, ctx.c("noir"), D)
        else:
            raise Erreur(f"Élément de visage inconnu : {t!r}. Types : {', '.join(connus)}")
        o.verifie(ctx, "visage")
    return g


# ---------------------------------------------------------------- jambes
def _bottes(ctx, c, haut=704, tige=True):
    k = ctx.c(c)
    g = P("M15,956H88V968C74,973 52,973 42,969L40,963H32V972H15Z", ctx.ton(c, .55))
    if tige:
        g += P(f"M12,{haut}L70,{haut}C70,780 62,850 60,888C62,908 74,918 82,928C87,934 88,940 88,948V960H15C13,930 20,905 18,870C16,800 12,760 12,{haut}Z", k)
        g += L("M20,900C32,908 48,906 60,894", F, ctx.ton(c, 1.3 if ctx.plat(c) < "#40" else .6))
    else:
        g += P("M19,868H60C61,905 73,917 82,928C87,934 88,940 88,948V960H15C13,930 20,905 19,868Z", k) + L("M26,884L54,878M26,895L56,889M27,906L60,901M29,917L66,912", D, ctx.ton(c, 1.45))
    return g


def spec_ourlet(spec):
    return isinstance(spec, dict) and spec.get("ourlet")


def jambes(ctx, spec):
    o = Opt(spec, "culotte")
    t, c = o.type, o("couleur", "creme")
    k = kc = ctx.c(c)
    ps = o("chaussures", "bottes")
    pc = o("couleur_chaussures", "noir")
    fin = ctx.ton(c, .78)
    types = ["culotte", "pantalon", "treillis", "kilt", "sarouel", "chausses", "armure", "short"]
    pieds = ["bottes", "bottes_souples", "brodequins", "bandes_molletieres", "guetres", "guetres_courtes", "leggings_cuir", "souliers", "rangers", "sabatons", "sandales"]
    if t not in types:
        raise Erreur(f"Jambes inconnues : {t!r}. Types : {', '.join(types)}")
    if ps not in pieds:
        raise Erreur(f"Chaussures inconnues : {ps!r}. Types : {', '.join(pieds)}")
    g2 = o("couleur_guetres", "creme" if ps.startswith("guetres") else pc)

    def pied():
        if ps in ("bottes", "bottes_souples"):
            s = _bottes(ctx, pc)
            if ps == "bottes_souples":
                s += P("M11,700H71L70,726C50,734 30,734 12,726Z", ctx.c(o("revers_bottes", "cuir_clair")), D + .6)
            return s
        s = _bottes(ctx, pc, tige=False)
        k = ctx.c(o("couleur_bas") or g2) if t == "short" else kc        # sous un short : chaussettes
        jambe = "M13,700H70C70,780 62,850 60,886C44,894 30,894 19,886C18,820 13,760 13,700Z"
        if ps == "bandes_molletieres":
            s += P(jambe, ctx.c(g2)) + L("M14,722L69,744M69,762L15,786M16,800L66,822M65,838L18,858M18,868L61,876M70,712L40,732", D)
        elif ps == "guetres":
            s += P("M13,690H71C71,780 62,850 60,886C64,906 78,914 80,930L20,934C18,905 13,760 13,690Z", ctx.c(g2)) + "".join(O(62 - (y - 700) * .045, y, 2.6, ctx.c(o("boutons", "or")), F) for y in range(720, 900, 26)) + L("M52,692C52,790 46,850 45,930", F)
        elif ps == "guetres_courtes":
            s += P(jambe, k) + P("M16,838H64C62,862 60,876 60,890C64,904 74,912 76,924L20,930C18,905 18,870 16,838Z", ctx.c(g2)) + L("M56,846L60,850M54,866H60M54,886H62", D + 1, ctx.c("laiton"))
        elif ps == "leggings_cuir":
            s += P(jambe, ctx.c(o("couleur_guetres", pc))) + L("M14,724H69M17,850H63", D) + L("M60,730L56,846", F)
        elif ps == "souliers":
            s = P("M15,956H88V968C74,973 52,973 42,969L40,963H32V972H15Z", ctx.ton(pc, .55)) + P("M13,690H70C72,780 58,860 56,920H22C24,860 12,780 13,690Z", ctx.c(o("couleur_bas", "blanc"))) + P("M18,912C30,922 48,922 58,910C66,922 86,928 87,946V960H15C14,940 15,925 18,912Z", ctx.c(pc)) + P("M32,918H50V930H32Z", ctx.c(o("boutons", "or")), D)
        elif ps == "sandales":
            s = P("M15,956H88V966H15Z", ctx.c(pc)) + P("M16,690H68C70,790 58,850 56,900C62,920 84,930 85,956H17C14,930 22,900 20,870Z", ctx.c(PEAUX["claire"]) if not o("couleur_bas") else ctx.c(o("couleur_bas"))) + L("M18,820L58,850M58,820L19,850M20,900L74,930M56,890L24,936", 5, ctx.c(pc))
        elif ps == "sabatons":
            s = P("M13,690H70C70,780 62,850 60,888C62,908 90,926 96,958V968H15C13,930 20,905 18,870Z", ctx.c(pc)) + L("M20,884H60M22,900L64,896M22,914L74,910M20,930L86,926M20,945L92,942M41,694V880", D)
        elif ps == "brodequins":
            s += P(jambe, ctx.c(o("couleur_bas", c)))
        elif ps == "rangers":
            s += P(jambe, k)
            s += P("M17,820H64C62,850 60,870 60,890L20,892C18,870 18,850 17,820Z", ctx.c(pc)) + L("M26,832L56,826M26,844L56,838M26,856L56,850M26,868L56,862", D, ctx.ton(pc, 1.45))
        return s

    if t in ("culotte", "chausses", "armure", "sarouel"):
        cuisse = "M0,340H76C82,380 90,410 92,440C95,540 88,610 80,664C88,684 82,706 76,710L70,716C60,712 56,722 44,716C34,724 24,716 13,716C6,690 2,640 0,540Z"
        if t in ("chausses", "armure"):
            cuisse = "M0,340H76C80,380 86,410 88,440C90,540 82,620 74,716H12C8,690 2,640 0,540Z"
        if t == "sarouel":
            cuisse = "M0,340H76C82,380 88,410 92,440C112,560 116,650 100,712C92,738 70,732 62,744C46,736 30,744 14,732C2,700 0,640 0,560Z"
        s = pied() + P(cuisse, k)
        s += L({"sarouel": "M84,560C96,620 94,680 84,722M50,600C58,660 54,700 46,730M22,600C28,660 26,700 24,728"}.get(t, "M54,520C60,600 48,650 52,704"), F, fin)
        if o("bande"):
            s += L({"sarouel": "M96,480C110,580 112,660 94,718"}.get(t, "M88,470C91,550 84,620 76,668"), 7, ctx.c(o("bande")))
        if t == "armure":
            m = ctx.c(o("couleur_plaques", "acier"))
            s += P("M10,560C30,548 66,548 86,560C86,610 80,640 74,662H14C10,640 8,600 10,560Z", m) + L("M46,552V660", D) + P("M10,664C24,652 62,652 78,664C82,684 76,700 70,712H18C10,700 6,684 10,664Z", m) + P("M14,712H70C70,790 62,850 58,880H20C18,820 14,770 14,712Z", m) + L("M42,712V880", D)
    elif t == "treillis":
        s = _bottes(ctx, pc, tige=False) + (P("M17,820H64C62,850 60,870 60,890L20,892C18,870 18,850 17,820Z", ctx.c(pc)) if ps == "rangers" else "")
        s += P("M0,340H76C82,380 90,410 92,440C98,560 90,660 84,760C84,800 78,846 72,860C52,868 30,866 14,858C8,790 4,660 0,540Z", k) + L("M20,838C40,848 60,844 72,836M16,700C30,712 50,714 66,704M60,846L56,858M36,850L34,862", D)
        s += P("M54,575H92V650H56Z", k, D) + P("M52,570H94V592H54Z", k, D)
        if o("genouilleres"):
            s += P("M14,690C30,680 62,680 78,690C84,712 78,744 70,752H22C12,742 8,712 14,690Z", ctx.c(o("genouilleres"))) + L("M24,706H70M26,732H68", D)
    elif t == "short":                 # cuisses couvertes, genoux nus, chaussettes ou bandes au-dessous
        s = P("M10,600H86L76,712H12Z", ctx.c(PEAUX.get(o("peau", getattr(ctx, "peau_nom", "claire")), PEAUX["claire"]))) + pied() + P("M12,704H72V728H12Z", ctx.c(o("revers_bas", o("couleur_bas") or g2)), D)
        s += P("M0,340H76C82,380 90,410 92,440C96,510 98,570 98,628C70,642 34,642 6,632C4,600 0,570 0,540Z", k) + L("M50,520C54,560 54,600 52,634M8,620C34,630 70,630 97,616", F, fin)
    elif t == "kilt":
        s = P("M14,712H71L74,560H8Z", ctx.c(PEAUX.get(o("peau", "claire"), "claire"))) + pied() + P("M12,706H72V728H12Z", ctx.c(o("revers_bas", "rouge")), D)
    else:   # pantalon droit
        s = _bottes(ctx, pc, tige=False) if ps != "souliers" else pied()
        s += P("M0,340H76C82,380 90,410 92,440C96,580 88,700 80,920C60,932 34,932 18,922C12,800 4,660 0,540Z", k) + L("M50,520C56,680 48,800 50,922", F, fin)
        if o("bande"):
            s += L("M88,480C91,620 82,760 75,918", 8, ctx.c(o("bande")))
        if o("ourlet"):
            if o("ourlet") not in el.OURLETS:
                raise Erreur(f"ourlet : {o('ourlet')!r} inconnu. Valeurs : {', '.join(el.OURLETS)}")
            s += el.ourlet(ctx, o("ourlet"), k, c)
    if spec_ourlet(spec) and t != "pantalon":
        raise Erreur(f"Un bas de pantalon se choisit sur « pantalon », pas sur « {t} ».")
    if o("renforts"):       # empiècements de cuisse
        s += P("M50,512L88,520C89,580 84,630 79,656L54,664C45,620 45,560 50,512Z", ctx.c(o("renforts")), D)
    if o("jambieres"):      # plaques de tibia
        s += P("M18,722C32,712 54,712 68,722C68,780 63,842 59,878H21C17,820 15,770 18,722Z", ctx.c(o("jambieres")), D + 1) + L("M43,716V876M18,760H68M20,846H61", D)
    if o("genouilleres") and t != "treillis":
        s += L("M8,676L82,672M12,730L78,726", 6) + L("M8,676L82,672M12,730L78,726", 3, ctx.c("cuir")) + P("M44,650C66,650 78,668 78,696C78,730 64,752 44,752C24,752 12,730 12,696C12,668 24,650 44,650Z", ctx.c(o("genouilleres")), D + 1) + L("M22,684C34,676 54,676 68,684", F)
    s = mir(s)
    if t == "kilt":
        s += P("M-76,340H76L92,440L104,664C60,680 -60,680 -104,664Z", k) + L("M-60,560L-68,674M-32,560L-36,676M60,560L68,674M32,560L36,676M0,580V677", F, ctx.ton(c, .5))
        if o("sporran", True):
            s += P("M-20,520H20L24,584C10,598 -10,598 -24,584Z", ctx.c(o("couleur_sporran", "blanc")), D + .6) + P("M-22,516H22V532H-22Z", ctx.c("argent"), D) + "".join(P(f"M{x-4},545H{x+4}L{x+3},580H{x-3}Z", ctx.c("noir"), F) for x in (-10, 10))
    elif t != "kilt":
        s += L("M0,470V548", T)
    for q in ("genouilleres", "bande", "couleur_guetres"):
        o(q)
    o.verifie(ctx, "jambes")
    return s


# ---------------------------------------------------------------- vestes
MANCHE = "M22,152C40,166 76,172 104,184C112,188 116,198 118,212C124,280 134,360 140,432C130,440 114,440 98,437L92,436L74,350L70,236L60,190Z"


def _bandeau_manche(y0, y1, grow, fill, sw=D + .6):
    return P(f"M74,{y0-6}L{xo(y0)+grow:.0f},{y0}L{xo(y1)+grow:.0f},{y1}C{xo(y1)-12:.0f},{y1+7} 110,{y1+6} 74,{y1-2}Z", fill, sw)


def _col_droit(ctx, c, pas, patte=None):
    k = ctx.c(c)
    s = P("M-25,146C-12,160 12,160 25,146L28,164C14,182 4,184 0,188C-4,184 -14,182 -28,164Z", k)
    if pas:
        s += L("M-25,148C-12,161 -4,162 0,163C4,162 12,161 25,148", 2.6, ctx.c(pas)) + L("M0,162V186", 2.6, ctx.c(pas))
    else:
        s += L("M0,160V188", D)
    if patte:
        s += mir(P("M9,161L24,152L26,164L11,176Z", ctx.c(patte), D))
    return s


def _poche(ctx, c, x, y, w, h, bouton, soufflet=True, pas=None):
    k = ctx.c(c)
    s = P(f"M{x},{y+6}H{x+w}V{y+h}H{x}Z", k, D)
    if soufflet:
        s += L(f"M{x+w*.36},{y+16}V{y+h}M{x+w*.64},{y+16}V{y+h}", F)
    s += P(f"M{x-2},{y}H{x+w+2}V{y+13}L{x+w/2},{y+20}L{x-2},{y+13}Z", k, D)
    if pas:
        s += L(f"M{x-2},{y}H{x+w+2}V{y+13}L{x+w/2},{y+20}L{x-2},{y+13}Z", 2.2, ctx.c(pas))
    return s + (O(x + w / 2, y + 12, 2.7, ctx.c(bouton), F) if bouton else "")


VESTES = "habit justaucorps tunique vareuse capote blouson treillis dolman surcot gambison combinaison manteau_cuir bras_de_chemise veste_matelassee debardeur gymnasterka blouse_saut".split()


def veste(ctx, spec):
    """Renvoie (arrière, manches, torse)."""
    o = Opt(spec, "vareuse")
    t, c = o.type, o("couleur", "kaki_fonce")
    if t not in VESTES:
        raise Erreur(f"Veste inconnue : {t!r}. Types : {', '.join(VESTES)}")
    k, fonce = ctx.c(c), ctx.ton(c, .62)
    bt, pas = o("boutons", "or"), o("passepoil")
    b = ctx.c(bt)
    bouts = lambda x, ys, r=3.4: "".join(O(x, y, r, b, F) for y in ys)
    man = ctx.c(o("couleur_manches", c))
    m = P(MANCHE, man) + L("M104,214C110,280 118,350 122,404", F, ctx.ton(o("couleur_manches", c), .75))
    # éléments interchangeables : None = dessin d'origine de la veste
    ctx.manche = ctx.poignet = None
    fm, fp, ff, fb = o("manches"), o("poignets"), o("fermeture"), o("bas")
    np = o("poches", None) if t not in ("vareuse", "bras_de_chemise", "gymnasterka", "tunique", "capote", "manteau_cuir") else spec.get("poches") if isinstance(spec, dict) else None
    fq = np if isinstance(np, str) else None
    el.controle(t, "manches" if fm != "raglan" else "manches (raglan)", fm, el.MANCHES, el.A_MANCHES if fm != "raglan" else el.COMPOSABLES)
    el.controle(t, "poignets", fp, el.POIGNETS, el.A_MANCHES)
    el.controle(t, "fermeture", ff, el.FERMETURES, el.COMPOSABLES)
    el.controle(t, "poches", fq, el.POCHES, el.COMPOSABLES)
    el.controle(t, "bas", fb, el.BAS, el.COMPOSABLES)
    if fp and fm in el.SANS_POIGNET:
        raise Erreur(f"Manches « {fm} » : l'avant-bras est nu, pas de poignet possible.")
    B, faits = el.bas(ctx, fb, o, c, pas) if fb else None, set()

    def ferme(natif, colt, y1):
        """Fermeture demandée, sinon celle de la veste ; dessinée une seule fois."""
        if not ff:
            return natif
        if "f" in faits:
            return ""
        faits.add("f")
        return el.fermeture(ctx, ff, o, c, colt, B["yc"] if B else y1, pas)

    def poch(natif, y):
        if not fq:
            return natif
        if "p" in faits:
            return ""
        faits.add("p")
        return el.poches(ctx, fq, o, c, B["y"] if B else y, lambda *q: _poche(ctx, o("couleur_poches", c), *q, bt, pas=o("passepoil_poches", None)))
    sur_buste = ""
    if fm:
        m, sur_buste = el.manche(ctx, fm, o, o("couleur_manches", c))
    par = o("parements", None if t in ("blouson", "treillis", "combinaison", "bras_de_chemise", "gymnasterka", "blouse_saut") else c)
    if fm in el.SANS_POIGNET:
        par = None
    elif fp:
        m += el.poignet(ctx, fp, o, o("couleur_manches", c), par or c, pas)
        for q in ("pattes_parements", "fourrure"):
            o(q)
        par = None if fp in ("ourlet", "sangle") else par or c
    elif par:
        haut = o("hauteur_parements", 398)
        m += _bandeau_manche(haut, 434, 5, ctx.c(par))
        if pas:
            m += L(f"M80,{haut-4}L{xo(haut)+4:.0f},{haut+2}", 2.8, ctx.c(pas))
        if o("pattes_parements"):
            m += P(f"M108,{haut-6}H126V430H108Z", ctx.c(o("pattes_parements")), D) + bouts(117, (haut + 3, haut + 15, haut + 27), 2.4)
        if fm:                      # la manche a changé, le parement d'origine reste : noté pour le bras plié
            ctx.poignet = {"forme": "droit", "couleur": par, "bouton": b, "pas": pas}
    elif t in ("treillis", "combinaison", "blouson", "bras_de_chemise", "gymnasterka", "blouse_saut"):
        m += L("M96,418L139,422", D)
    if t in ("vareuse", "capote", "treillis", "blouson") and fm not in el.SANS_POIGNET and fm not in ("renfort", "matelassee"):
        m += L("M82,300C100,306 116,304 128,298", F)
    hanche = {"tunique": 484, "vareuse": 500, "treillis": 470, "bras_de_chemise": 440}.get(t, 0)
    HAUT = "M-24,152C-44,168 -74,172 -84,176L-80,240C-80,290 -76,320 -76,346"
    def torse(bas):          # contour du buste ; coutures d'épaule sans trait
        bas = B["d"] if B else bas
        d = f"M24,152C44,168 74,172 84,176L80,240C80,290 76,320 76,346{bas}L-76,346C-76,320 -80,290 -80,240L-84,176C-74,172 -44,168 -24,152C-10,164 10,164 24,152Z"
        cote = f"M80,232C80,290 76,320 76,346{bas}L-76,346C-76,320 -80,290 -80,232"
        return P(d, k, 0) + L(cote, T) + L("M84,178C74,173 44,168 24,152M-84,178C-74,173 -44,168 -24,152", T)
    arr = ""
    col, colt = o("couleur_col", c), None

    def col_ouvert(y=232):
        ch, cr = ctx.c(o("chemise", "kaki")), o("cravate", "noir")
        s = P(f"M-24,150L0,{y}L24,150C10,164 -10,164 -24,150Z", ch, D)
        if cr:
            s += P(f"M-7,172H7L5,184L8,{y-14}L0,{y-2}L-8,{y-14}L-5,184Z", ctx.c(cr), D)
        s += mir(P("M22,148L0,170L8,184L27,164Z", ch, D))
        rv = ctx.c(o("revers", c))
        s += mir(P(f"M26,146C36,154 42,166 46,184L34,192L42,202L0,{y+4}L22,176Z", rv, D + .6) + P("M24,146C34,154 42,166 46,184L34,192L20,176Z", ctx.c(col), D))
        if pas:
            s += mir(L(f"M46,184L34,192L42,202L2,{y+2}", 2.6, ctx.c(pas)))
        elif o("passepoil_col"):        # liseré du col seul
            s += mir(L("M26,146C36,154 42,166 46,184L34,192", 2.6, ctx.c(o("passepoil_col"))))
        if o("pattes_col"):
            s += mir(P("M27,158L37,170L34,181L24,168Z", ctx.c(o("pattes_col")), F))
        return s

    def poches(n, ybas):
        pc, pp = o("couleur_poches", c), o("passepoil_poches", None)
        s = mir(_poche(ctx, pc, 24, 236, 40, 52, bt, pas=pp)) if n >= 2 else ""
        return s + (mir(_poche(ctx, pc, 26, ybas, 50, 62, bt, pas=pp)) if n >= 4 else "")

    def boutonnage(y0, y1, n, dbl):
        ys = [y0 + (y1 - y0) * i / (n - 1) for i in range(n)]
        if dbl:
            return L(f"M34,196C44,260 34,320 30,{y1+20}", D) + "".join(bouts(x, ys) for x in (-26, 26))
        return L(f"M4,186V{y1+20}", D) + bouts(0, ys)

    if t == "veste_matelassee":
        s = torse("C80,400 88,430 92,474C40,486 -40,486 -92,474C-88,430 -80,400 -76,346")
        yq = B["y"] - 4 if B else 478
        colt = o("col", "droit")
        s += L(f"M0,186V{B['yc'] if B else 482}" + "".join(f"M{x},{196 if abs(x)<50 else 236}C{x},{330 if yq > 420 else 290} {x*1.02:.0f},{380 if yq > 420 else 330} {x*(1.2 if yq > 420 else 1.08):.0f},{yq}" for x in (-62, -42, -22, 22, 42, 62)), F, ctx.ton(c, .55)) + ferme(bouts(0, [q for q in (220, 268, 316, 392, 440) if q < yq - 20], 3.6), colt, 482) + poch("", 474)
        if not fm:
            m += L("M96,196C104,280 112,350 116,396M112,206C120,280 128,350 131,398", F, ctx.ton(c, .55))
    elif t == "debardeur":
        pe = getattr(ctx, "peau", PEAUX["claire"])
        m = P(MANCHE, ctx.c(pe)) + L("M98,290C108,296 118,294 126,288M108,214C100,236 98,250 100,262", F, ctx.ton(pe, .7))
        s = P(HAUT + "L76,346C76,320 80,290 80,240L84,176C74,172 44,168 24,152C10,164 -10,164 -24,152Z", ctx.c(pe), 0) + L("M84,178C74,173 44,168 24,152M-84,178C-74,173 -44,168 -24,152M80,232V260M-80,232V260", T) + L("M-20,176C-8,184 -4,182 0,180C4,182 8,184 20,176", F, ctx.ton(pe, .7))
        s += P("M-54,166L-36,161C-32,214 32,214 36,161L54,166C54,208 64,232 80,244C80,300 76,330 78,420C30,430 -30,430 -78,420C-76,330 -80,300 -80,244C-64,232 -54,208 -54,166Z", k) + L("M-40,300C-30,320 -34,350 -44,380M36,310C30,340 36,370 44,390", F, fonce)
        colt = None
    elif t == "habit":
        # basques taillées, gilet visible sous la taille
        g = ctx.c(o("gilet", "creme"))
        s = P("M-70,330H70L72,424C30,440 -30,440 -72,424Z", g) + L("M0,340V432", D) + bouts(6, (384, 408), 3)
        s += mir(P("M0,342L76,336C82,380 92,430 100,486L88,492C82,440 48,374 0,358Z", k) + L("M3,357C50,376 84,440 90,489", 3.4, ctx.c(o("passepoil_basques", pas or o("revers", c)))))
        if o("pattes_basques", True) and pas:
            s += mir(L("M48,366L46,388L56,382L64,392L68,370", D, ctx.c(pas)))
        s += torse("")
        rv = o("revers")
        if rv:
            forme = o("forme_revers", "plastron")
            if forme == "plastron":
                s += P("M-22,170C-44,190 -52,216 -48,244L-32,350H32L48,244C52,216 44,190 22,170Z", ctx.c(rv), D + .6)
                if pas:
                    s += L("M-22,172C-44,190 -52,216 -48,244L-32,348M32,348L48,244C52,216 44,190 22,172", 2.6, ctx.c(pas))
                s += mir(bouts(40, (214, 244)) + bouts(36, (274,)) + bouts(32, (302,)) + bouts(28, (328,))) + L("M0,186V350", D)
            else:   # ouverts sur gilet
                s += P("M-14,180L-18,350H18L14,180Z", g, D) + bouts(0, range(206, 350, 24), 2.8) + mir(P("M14,176C44,190 50,220 46,250L30,350H18Z", ctx.c(rv), D + .6) + bouts(34, (214, 246, 278, 310)))
        else:
            s += boutonnage(204, 334, 6, o("croise", False))
        s += L("M-76,346C-30,356 30,356 76,346", D) + mir(P("M20,150L8,162L0,158L0,150Z", ctx.c("blanc"), 0))
        colt = "droit"
    elif t == "justaucorps":
        g = ctx.c(o("gilet", "creme"))
        s = P("M-40,180H40L46,520C16,530 -16,530 -46,520Z", g) + L("M0,190V524", D) + bouts(5, range(214, 500, 26), 3)
        s += mir(P("M24,152C44,168 74,172 84,176L80,240C80,290 76,320 76,346C86,440 104,560 110,640C80,652 58,652 48,646C50,540 40,430 30,340C30,280 26,220 14,186Z", k, 0) + L("M80,232C80,290 76,320 76,346C86,440 104,560 110,640C80,652 58,652 48,646C50,540 40,430 30,340C30,280 26,220 14,186L24,152C44,168 74,172 84,178", T))
        rv = o("revers")
        s += mir(P("M16,182C30,184 52,190 52,206L42,340L31,344C31,280 26,220 14,186Z", ctx.c(rv), D + .6) if rv else "") + mir(bouts(42 if rv else 26, range(214, 340, 24), 3))
        if pas:
            s += mir(L("M34,350C42,440 53,540 51,644", 3, ctx.c(pas)))
        s += mir(P("M46,452L92,444L94,466L70,478L48,470Z", k, D) + bouts(70, (462,), 2.6))
        s += P("M-16,162C-6,170 6,170 16,162L12,200L0,212L-12,200Z", ctx.c(o("cravate", "blanc")), D)
        colt = "rabattu" if o("couleur_col") else None
        if not colt:
            s += mir(L("M24,152L14,184", D + .6))
    elif t in ("tunique", "vareuse", "treillis", "bras_de_chemise"):
        y = B["y"] if B else hanche
        yf = B["yc"] if B else y + 8            # bas du devant
        s = torse(f"C80,400 90,440 {96 if t!='bras_de_chemise' else 88},{y}C40,{y+12} -40,{y+12} -{96 if t!='bras_de_chemise' else 88},{y}C-90,440 -80,400 -76,346")
        dbl = o("croise", False)
        col_def = {"tunique": "droit", "vareuse": "ouvert", "treillis": "rabattu", "bras_de_chemise": "rabattu"}[t]
        colt = o("col", col_def)
        if t == "tunique":
            if o("plastron") and not ff:
                s += P("M-22,172C-46,190 -52,216 -46,250L-32,346H32L46,250C52,216 46,190 22,172Z", ctx.c(o("plastron")), D + .6) + mir(bouts(38, (212, 240, 268, 296, 322)))
            if o("patte"):
                s += P(f"M-8,190H9V{yf}H-8Z", ctx.c(o("patte")), D)
            s += ferme(L(f"M4,186V{yf}", D) + ("" if o("plastron") else mir(bouts(28, range(208, 350, 27))) if dbl else bouts(0, range(208, 350, 23))), colt, yf)
            if pas and (B or ff):
                s += "" if ff else L(f"M4,188V{yf-2}", 2.6, ctx.c(pas))
                s += "" if B else L(f"M-94,{y-3}C-40,{y+8} 40,{y+8} 94,{y-3}", 2.6, ctx.c(pas))
            elif pas:
                s += L(f"M4,188V{y+6}M-94,{y-3}C-40,{y+8} 40,{y+8} 94,{y-3}", 2.6, ctx.c(pas))
            if o("brandebourgs") and not ff:
                br = ctx.c(o("brandebourgs"))
                s += "".join(L(f"M-46,{q-4}L0,{q}L46,{q-4}", 7.5) + L(f"M-46,{q-4}L0,{q}L46,{q-4}", 4.4, br) for q in range(212, 345, 22)) + bouts(0, range(212, 345, 22), 3)
            n = o("poches", 0)
            s += poch(poches(0 if fq else min(n, 2) if y < 456 else n, 392), y)
        elif t == "vareuse":
            ouv = colt == "ouvert"
            if o("patte"):
                s += P(f"M-10,{234 if ouv else 190}H8V{yf}H-10Z", ctx.c(o("patte")), D)
            s += ferme((mir(bouts(24, (262, 300, 338))) + L(f"M6,232L10,{yf}", D)) if dbl else L(f"M2,{230 if ouv else 186}V{yf}", D) + bouts(-1, (246, 288, 328) if ouv else (212, 250, 288, 326)), colt, yf)
            if pas and not ff:
                s += L(f"M2,{232 if ouv else 188}V{yf-2}", 2.4, ctx.c(pas))
            n = o("poches", 4)
            s += poch(poches(0 if fq else min(n, 2) if y < 456 else n, 394), y) + ("" if B else L(f"M-93,{y-10}C-40,{y+2} 40,{y+2} 93,{y-10}", F, fonce))
        elif t == "treillis":
            s += ferme(L(f"M0,176V{yf}", D), colt, yf) + poch(mir(P("M20,232L66,222L70,284H22Z", k, D) + P("M18,226L68,214L70,236L20,246Z", k, D) + ("" if y < 460 else P("M30,398H80L84,452H32Z", k, D) + P("M28,392H80L82,410H28Z", k, D))), y)
            s += "" if ff else L(f"M8,190V{yf-4}", F, fonce)
        else:
            n = o("poches", 2)
            s += ferme(L(f"M0,176V{yf}", D) + bouts(0, range(204, 350, 28), 2.6), colt, yf) + poch(mir(_poche(ctx, c, 22, 230, 40, 46, bt, False)) if n and not fq else "", y)
            if o("bretelles"):
                s += mir(lis("M50,168C54,240 50,300 44,350", ctx.c(o("bretelles")), 9))
            if o("cravate"):
                s += P("M-7,174H7L5,186L9,300L0,314L-9,300L-5,186Z", ctx.c(o("cravate")), D)
    elif t in ("capote", "manteau_cuir"):
        y = B["y"] if B else o("longueur", 780)
        pans = o("pans_releves", False) and not B      # coins de devant boutonnés en arrière pour la marche
        s = torse(f"C84,430 100,560 104,{y}L62,{y+8}L0,520L-62,{y+8}L-104,{y}C-100,560 -84,430 -76,346" if pans else f"C84,430 100,620 104,{y}C40,{y+16} -40,{y+16} -104,{y}C-100,620 -84,430 -76,346")
        if pans:
            s += mir(P(f"M0,520L62,{y+8}L94,{y-150}Z", ctx.c(o("doublure", ctx.ton(c, .8))), D + .6) + O(84, y - 146, 4, b, F))
        dbl = o("croise", True)
        colt = o("col", "ouvert" if dbl else "rabattu")
        if B:                                # devant raccourci : la ligne s'arrête avec lui
            s += ferme(L(f"M{-14 if dbl else 0},190V{B['yc']}", D + .6) + "".join(bouts(x, [q for q in (252, 300, 392, 440) if q < B["yc"] - 14], 4) for x in ((-34, 30) if dbl else (8,))), colt, B["yc"])
        else:
            s += ferme(L("M0,190V520" if pans else f"M{-14 if dbl else 0},190C{-18 if dbl else 0},400 {-14 if dbl else 2},600 {-10 if dbl else 4},{y+10}", D + .6) + "".join(bouts(x, (252, 300, 392, 440), 4) for x in ((-34, 30) if dbl else (8,))), colt, 520 if pans else y + 10)
        if pas and not B:
            s += L(f"M-102,{y-6}C-40,{y+9} 40,{y+9} 102,{y-6}", 3, ctx.c(pas))
        if o("frise") and not B:
            s += L("".join(f"M{x},{y-14+int(12*(1-(x/104)**2))}v-20h14v13h-7" for x in range(-96, 90, 21)), 3, ctx.c(o("frise")))
        s += poch("" if y < 462 else mir(P("M34,414L88,406L90,428L36,438Z", k, D)), y) + ("" if pans or B else L(f"M-101,{y-11}C-40,{y+4} 40,{y+4} 101,{y-11}", F, fonce))
        if o("poches", 0) and not fq:
            s += poches(2, 0)
        arr = "" if B else P(f"M-90,{480 if pans else y-40}H90V{y+4}C40,{y-14} -40,{y-14} -90,{y+4}Z", fonce)
    elif t == "blouson":
        s = torse("L78,378C30,390 -30,390 -78,378L-76,346")
        colt = o("col", "rabattu")
        yf = B["yc"] if B else 354
        s += "" if B else P("M-77,350C-30,362 30,362 77,350L78,378C30,390 -30,390 -78,378Z", ctx.c(o("ceinture", c)), D + .6)
        z = o("zip", False)
        s += ferme(L(f"M2,188V{yf}", D), colt, yf) + poch(poches(2, 0), 384) + ("" if ff else bouts(0, (214, 250, 286, 322)) if not z else L(f"M2,190V{yf-2}", 3.4, ctx.c("argent")))
    elif t == "gymnasterka":             # chemise-vareuse enfilée par la tête, ceinturée
        s = torse("C82,390 92,430 98,478C40,492 -40,492 -98,478C-92,430 -82,390 -76,346")
        colt = o("col", "droit")
        s += ferme(P("M-9,186H9V300L0,308L-9,300Z", k, D) + bouts(0, (206, 238, 270), 2.8), colt, 488)
        n = o("poches", 2)
        s += poch(mir(P("M22,232H64V246L43,254L22,246Z", k, D) + bouts(43, (244,), 2.4)) if n and not fq else "", 478)
        s += "" if B else L("M-40,372C-46,410 -52,440 -58,476M34,372C40,410 44,440 48,478M-6,376L-8,484", F, fonce)
    elif t == "blouse_saut":             # blouse ample de parachutiste ou surtout de neige
        y = o("longueur", 566)
        s = torse(f"C86,400 100,470 104,{y}C74,{y+10} 44,{y+12} 6,{y+8}L0,{y-46}L-6,{y+8}C-44,{y+12} -74,{y+10} -104,{y}C-100,470 -86,400 -76,346")
        yz = B["yc"] if B else y - 46
        colt = o("col", "rabattu")
        s += ferme(L(f"M0,184V{yz}", 4.4) + L(f"M0,186V{yz-4}", 1.8, ctx.c("acier")), colt, yz)
        s += poch(mir(L("M24,236L56,264", 4.4) + L("M25,237L55,263", 1.6, ctx.c("acier")) + ("" if B and B["y"] < 462 else P("M32,424L86,418L90,436L62,446L34,440Z", k, D) + bouts(62, (436,), 2.4))), y)
        s += "" if B else L(f"M-100,{y-10}C-60,{y} -30,{y+2} -8,{y-2}M100,{y-10}C60,{y} 30,{y+2} 8,{y-2}", F, fonce)
    elif t == "dolman":
        s = torse("C40,366 12,376 0,392C-12,376 -40,366 -76,346")
        br = ctx.c(o("brandebourgs", "or"))
        for i, y in enumerate(range(196, 358, 15)):
            w = 58 - i * 2.4
            s += L(f"M{-w},{y-5}C{-w/2},{y+1} {w/2},{y+1} {w},{y-5}", 6) + L(f"M{-w},{y-5}C{-w/2},{y+1} {w/2},{y+1} {w},{y-5}", 3.2, br) + "".join(O(q * w, y - 5, 3.4, br, F) for q in (-1, 1)) + O(0, y, 3.4, b, F)
        m += "" if fm or fp else L("M96,392C108,352 118,352 124,392M100,384C108,366 116,366 120,386", 3.2, br)
        colt = "droit"
    elif t == "gambison":
        s = torse("C80,420 92,480 96,560C40,572 -40,572 -96,560C-92,480 -80,420 -76,346")
        s += L("M0,180V566" + "".join(f"M{x},{200 if abs(x)>30 else 186}L{x*1.22:.0f},566" for x in (-60, -40, -20, 20, 40, 60)), F, ctx.ton(c, .5)) + bouts(0, range(206, 350, 26), 3)
        m += "" if fm else "".join(L(f"M84,{y}L{xo(y):.0f},{y+6}", F, ctx.ton(c, .5)) for y in range(230, 396, 22))
        colt = "droit"
    elif t == "surcot":
        mail = o("mailles", "acier")
        mk = ctx.c({"mailles": mail} if mail else c)
        m = P(MANCHE, mk) + _bandeau_manche(396, 434, 4, ctx.c(o("parements", "cuir")))
        arr = P("M-84,440H84L88,600C40,612 -40,612 -88,600Z", mk)
        s = P("M34,164L76,190L72,250C74,300 72,330 74,346C84,440 96,560 100,650C70,664 30,664 6,656L0,470L-6,656C-30,664 -70,664 -100,650C-96,560 -84,440 -74,346C-72,330 -74,300 -72,250L-76,190L-34,164C-14,182 14,182 34,164Z", k)
        s = P("M24,150C44,168 74,172 84,176L80,250H-80L-84,176C-74,172 -44,168 -24,150Z", mk, 0) + s
        cm = o("couleur2")
        if cm:
            s += P("M0,178C14,180 26,174 34,164L76,190L72,250C74,300 72,330 74,346C84,440 96,560 100,650C70,664 30,664 6,656L0,470Z", ctx.c(cm))
        if pas:
            s += L("M-98,646C-70,658 -32,658 -9,651M98,646C70,658 32,658 9,651", 5, ctx.c(pas))
        if o("embleme"):
            s += emblem(ctx, o("embleme"), 0, 252, 40, 2)
        s += P("M-26,140C-10,156 10,156 26,140L36,166C14,184 -14,184 -36,166Z", mk)
    else:   # combinaison (SF)
        s = torse("C82,400 88,430 90,470C40,482 -40,482 -90,470C-88,430 -82,400 -76,346") + L("M0,184V478M-60,200C-40,240 -40,300 -52,346M60,200C40,240 40,300 52,346M-74,430C-40,420 40,420 74,430", D)
        an = o("anneaux")
        if an:               # joints rigides d'une tenue pressurisée
            m += _bandeau_manche(284, 306, 5, ctx.c(an)) + _bandeau_manche(404, 432, 6, ctx.c(an))
            s += P("M-80,336C-30,350 30,350 80,336L82,360C30,374 -30,374 -82,360Z", ctx.c(an), D + .6) + L("M-46,180L-30,250V330M46,180L30,250V330", 6) + L("M-46,180L-30,250V330M46,180L30,250V330", 3, ctx.c(an))
        colt = "droit"
    if colt == "droit":
        s += _col_droit(ctx, col, o("passepoil_col", pas), o("pattes_col"))
    elif colt == "ouvert":
        s += col_ouvert()
    elif colt == "rabattu":
        s += P("M-22,150L0,190L22,150C10,162 -10,162 -22,150Z", ctx.c(o("chemise", c)), D)
        s += mir(P("M23,145C32,152 38,162 42,176L22,194L0,172L20,156Z", ctx.c(col), D + .6))
        if o("pattes_col"):
            s += mir(P("M27,160L36,172L24,184L14,172Z", ctx.c(o("pattes_col")), D))
        if pas:
            s += mir(L("M42,176L22,194L1,173", 2.4, ctx.c(pas)))
        elif o("passepoil_col"):
            s += mir(L("M42,176L22,194L1,173", 2.4, ctx.c(o("passepoil_col"))))
    elif colt is not None:
        s += el.col(ctx, colt, o, c, col, pas)
    if B:
        s = B["avant"] + (s + B["dessus"])
        arr = arr + B["arriere"]
    s += sur_buste
    for q in "passepoil pattes_col couleur_col doublure parements".split():
        o(q)
    peau_nue = t == "debardeur"
    nu = getattr(ctx, "peau", PEAUX["claire"])
    if t == "combinaison" and not par:
        par = o("anneaux")
    ctx.bras = (ctx.c(nu) if peau_nue else mk if t == "surcot" else man, None if peau_nue or not par else ctx.c(par), ctx.c(pas) if pas and par else None,
                ctx.ton(nu if peau_nue else o("couleur_manches", c), .75))
    o.verifie(ctx, "veste")
    return arr, m, s


# ---------------------------------------------------------------- équipement : (z, svg) ; z<0 derrière le corps
def _boucle(ctx, x, y, style, c):
    k = ctx.c(c)
    if style == "ouverte":
        return P(f"M{x-15},{y-13}H{x+15}V{y+13}H{x-15}ZM{x-9},{y-7}V{y+7}H{x+9}V{y-7}Z", k, D, x='fill-rule="evenodd"')
    if style == "ronde":
        return O(x, y, 13, k, D) + emblem(ctx, {"type": "etoile", "couleur": ctx.ton(c, .5)}, x, y, 7)
    return P(f"M{x-18},{y-13}H{x+18}V{y+13}H{x-18}Z", k, D) + L(f"M{x-13},{y-8}H{x+13}V{y+8}H{x-13}ZM{x-8},{y}H{x+8}", F, ctx.ton(c, .55))


def _cart(ctx, c, x, y, w=40, h=56, rot=5):
    k = ctx.c(c)
    return G(P(f"M0,4H{w}L{w-2},{h}H2Z", k) + P(f"M-3,0H{w+3}V{h*.46}C{w*.7},{h*.6} {w*.3},{h*.6} -3,{h*.46}Z", k, D + .6) + P(f"M{w/2-3.5},{h*.36}h7v{h*.3}h-7z", ctx.ton(c, 1.35), D), f"translate({x} {y}) rotate({rot})")


def equip(ctx, spec):
    o = Opt(spec)
    t = o.type
    c = lambda d="cuir", q="couleur": ctx.c(o(q, d))
    R = lambda z, s: [(z, s)]
    if t == "ceinturon":
        s = P("M-79,342C-30,354 30,354 79,342L80,364C30,376 -30,376 -80,364Z", c(), D + .6) + _boucle(ctx, 0, 361, o("boucle", "plaque"), o("couleur_boucle", "argent"))
        r = R(30, s)
    elif t == "buffleteries":
        w = o("largeur", 21)
        s = P(ruban([(58, 164), (-68, 346)], w), c("blanc"), D + .6) + P(ruban([(-58, 164), (68, 346)], w), c("blanc"), D + .6)
        if o("plaque"):
            s += emblem(ctx, o("plaque"), 0, 250, 13, 2)
        r = R(20, s)
        if o("gibernes", True):
            r += R(5, mir(P("M70,352L98,348L104,398L76,404Z", ctx.c(o("couleur_gibernes", "noir")))))
    elif t == "bandouliere":
        a, b = ((-58, 164), (70, 346)) if o("sens", "droite") == "gauche" else ((58, 164), (-70, 346))
        s = P(ruban([a, b], o("largeur", 11)), c(), D + .6)
        if o("cartouches", False):
            (x1, y1), (x2, y2) = a, b
            s = P(ruban([a, b], 24), c(), D + .6)
            an = math.degrees(math.atan2(y2 - y1, x2 - x1))
            for i in range(1, 8):
                x, y = x1 + (x2 - x1) * i / 8, y1 + (y2 - y1) * i / 8
                s += G(P("M-11,-10H11V11H-11Z", c(), D) + P("M-12,-13H12V0H-12Z", c(), D) + O(0, -4, 1.8, ctx.c("laiton"), F), f"translate({x:.0f} {y:.0f}) rotate({an:.0f})")
        r = R(21, s)
        if o("sacoche"):
            x = 1 if b[0] > 0 else -1
            r += R(6, G(_cart(ctx, o("sacoche"), 62, 356, 46, 66, -4), f"scale({x} 1)"))
    elif t == "bretelles":
        r = R(22, mir(P("M50,166L62,168C66,240 60,300 58,350L46,350C48,300 54,240 50,166Z", c(), D + .6) + P("M48,196H65V206H48Z", ctx.c("laiton"), F)))
    elif t == "cartouchieres":
        n = o("nombre", 1)
        s = mir("".join(_cart(ctx, o("couleur", "cuir"), 22 + i * 18, 340 - i, 16, 68, 3) for i in range(3))) if o("style", "simple") == "longue" else mir(_cart(ctx, o("couleur", "cuir"), 28, 344)) if n == 1 else mir("".join(_cart(ctx, o("couleur", "cuir"), 21 + i * 20, 346 - i, 17, 36, 2) for i in range(n)))
        r = R(32, s)
    elif t == "giberne_ventrale":
        r = R(32, P("M-34,344H34L36,392C12,402 -12,402 -36,392Z", c("noir")) + P("M-36,340H36V372C12,382 -12,382 -36,372Z", c("noir"), D) + (emblem(ctx, o("plaque"), 0, 361, 12, 1.6) if o("plaque") else ""))
    elif t == "etui_pistolet":
        x = o("cote", "gauche")
        r = R(33, G(P("M52,352H84L90,372L82,424C76,432 66,432 62,424L52,384Z", c()) + P("M50,348H86L88,376C74,388 60,384 50,374Z", c(), D) + O(68, 374, 3, ctx.c("laiton"), F), "" if x == "gauche" else "scale(-1 1)"))
    elif t == "gourde":
        r = R(7, G(P("M74,372C66,372 64,440 74,446H104C114,440 112,372 104,372Z", c("kaki")) + P("M82,360H96V374H82Z", ctx.c("gris_fonce"), D) + L("M66,404H111M89,374V446", D + 1, ctx.c("cuir")), "scale(-1 1)" if o("cote", "droite") == "droite" else ""))
    elif t == "boite_masque":            # étui cylindrique de masque à gaz
        k = o("couleur", "feldgrau")
        r = R(6, G(P("M72,366L104,360L116,442L84,450Z", ctx.c(k)) + P("M70,360L103,354L106,370L73,377Z", ctx.c(k), D + .6) + L("M80,380L90,446M90,378L100,444M100,376L108,440", F, ctx.ton(k, .55)) + L("M86,358V350", 5, ctx.c("cuir")), "scale(-1 1)" if o("cote", "droite") == "droite" else "")) + (R(20, L("M-54,166C-30,220 20,300 74,350" if o("cote", "droite") != "droite" else "M54,166C30,220 -20,300 -74,350", 8) + L("M-54,166C-30,220 20,300 74,350" if o("cote", "droite") != "droite" else "M54,166C30,220 -20,300 -74,350", 5, ctx.c(o("sangle", "toile")))) if o("sangle") else [])
    elif t == "jumelles":
        r = R(33, L("M-26,160L-13,238M26,160L13,238", 3.4, ctx.c("cuir")) + mir(P("M4,234H21L25,272H3Z", c("noir")) + P("M6,226H18V236H6Z", c("noir"), D) + L("M4,264H24", F, "#8a8a8f")) + P("M-6,240H6V256H-6Z", ctx.c("gris_fonce"), D))
    elif t == "sac":
        k = c("cuir")
        s = P("M-88,176V136C-60,122 60,122 88,136V176L80,340H-80Z", k)
        if o("rouleau"):
            q = ctx.c(o("rouleau"))
            s += P("M-104,140C-106,118 -92,114 -80,120H80C92,114 106,118 104,140C106,158 92,164 80,158H-80C-92,164 -106,158 -104,140Z", q) + mir(P("M66,117H76V161H66Z", ctx.c("cuir"), D) + O(97, 139, 4, "none", F, 13))
        r = R(-10, s)
        if o("bretelles", True):
            r += R(19, mir(P("M58,166L70,170C74,210 78,232 84,250L74,254C66,230 60,200 58,166Z", ctx.c(o("couleur_bretelles", "cuir")), D)))
    elif t == "couverture":
        k = c("gris")
        r = R(18, P("M62,150C92,164 88,196 74,214C30,260 -20,310 -56,372L-92,350C-60,280 -10,220 40,168Z", k) + L("M66,172C24,230 -30,290 -72,356", F, ctx.ton(o("couleur", "gris"), .6)) + P("M-18,268L-42,240L-34,232L-10,260Z", ctx.c("cuir"), D) + P("M-60,380L-96,358L-90,346L-52,368Z", ctx.c("cuir"), D))
    elif t == "echarpe":   # portée en travers
        k = c("rouge")
        r = R(23, P("M34,158L62,168C20,230 -30,300 -72,352L-80,322C-40,270 4,210 34,158Z", k, D + .6) + L("M46,166C8,226 -36,284 -74,336", F if not o("lisere") else 5, ctx.c(o("lisere")) if o("lisere") else ctx.ton(o("couleur", "rouge"), .6)))
    elif t == "ceinture_etoffe":
        k = c("rouge")
        s = P("M-80,328C-30,344 30,344 80,328L82,362C30,378 -30,378 -82,362Z", k) + L("M-78,342C-30,356 30,356 78,342", F, ctx.ton(o("couleur", "rouge"), .6))
        if o("pan", True):
            s += P("M52,362L76,358L84,434L66,452L50,436Z", k, D + .6) + L("M52,434L66,448L82,432", D + .6, ctx.c(o("frange", "or")))
        r = R(29, s)
    elif t == "cuirasse":
        m, g = c("acier"), ctx.c(o("garniture", "laiton"))
        s = P("M-46,170C-30,196 30,196 46,170L66,178C62,214 70,232 82,240C88,290 82,326 76,342C30,358 -30,358 -76,342C-82,326 -88,290 -82,240C-70,232 -62,214 -66,178Z", m)
        s += L("M0,192V350", F, ctx.ton(o("couleur", "acier"), .6)) + L("M-74,338C-30,352 30,352 74,338M-78,242C-66,232 -58,214 -62,181M78,242C66,232 58,214 62,181", 3.4, g) + mir(lis("M54,168L44,206", g, 8) + O(43, 210, 5, g))
        if o("embleme"):
            s += emblem(ctx, o("embleme"), 0, 236, 20, 1.6)
        r = R(12, s)
    elif t == "gilet_pare_balles":
        k = c("olive")
        s = P("M-54,170H-30C-24,192 24,192 30,170H54C54,206 62,226 80,238L78,352C30,362 -30,362 -78,352L-80,238C-62,226 -54,206 -54,170Z", k)
        s += "".join(L(f"M-{w},{y}H{w}", F, ctx.ton(o("couleur", "olive"), .55)) for y, w in ((214, 44), (228, 48), (242, 70)))
        for i in range(o("chargeurs", 3)):
            n = o("chargeurs", 3)
            x = -n * 24 / 2 + i * 24
            s += P(f"M{x+1},268H{x+23}V332H{x+1}Z", k, D) + P(f"M{x},262H{x+24}V284H{x}Z", k, D)
        s += mir(P("M46,268H72V320H46Z", k, D) + P("M44,262H74V280H44Z", k, D))
        if o("ecusson"):
            s += G(drapeau(ctx, dict(o("ecusson") if isinstance(o("ecusson"), dict) else ctx.pal.get("_drapeau", {"type": "uni", "couleurs": ["gris"]}), contour=6), 100, 60), "translate(-48 206) scale(.34)")
        if o("texte"):
            s += P("M-34,238H34V256H-34Z", ctx.c("noir"), F) + f'<text x="0" y="252" text-anchor="middle" font-size="15" font-weight="700" fill="#fff" class="t">{escape(str(o("texte")))}</text>'
        if o("radio", False):
            s += P("M50,196H68V244H50Z", ctx.c("noir"), D) + L("M64,196L72,120", 3)
        r = R(25, s)
    elif t == "armure":   # plastron, spalières, avant-bras
        m, g = c("acier"), ctx.c(o("garniture", "laiton"))
        r = R(12, P("M-44,172C-30,200 30,200 44,172L70,182C66,214 74,230 84,240C88,290 80,320 70,342H-70C-80,320 -88,290 -84,240C-74,230 -66,214 -70,182Z", m) + L("M0,196V340M-62,316C-30,330 30,330 62,316", D) + P("M-72,340H72L92,410C70,424 40,424 24,412L0,398L-24,412C-40,424 -70,424 -92,410Z", m) + L("M-78,362H78M-86,386H86", D)
              + L("M-44,173C-30,201 30,201 44,173", 3.4, g) + (emblem(ctx, o("embleme"), 0, 256, 28, 2) if o("embleme") else ""))
        r += R(14, mir(P("M52,166C84,152 122,170 130,204C132,226 128,240 122,248C104,232 84,230 72,236C70,206 64,184 52,166Z", m) + L("M62,178C92,172 116,190 126,222", 3.4, g) + L("M70,206C92,200 112,210 124,234", D)))
        r += R(4, "".join(G(q, t) for q in [P("M84,322L128,318L139,424L100,428Z", m) + P("M80,286C92,278 116,276 128,284L130,316C116,326 94,326 84,320Z", m) + L("M112,328L118,424", D)] for c_, t in ((1, ""), (-1, "scale(-1 1)")) if c_ not in getattr(ctx, "plies", ())))
    elif t == "epaulieres":   # grosses épaulières SF
        m, g = c("gris_fonce"), ctx.c(o("garniture", "laiton"))
        s = mir(P("M50,158C92,140 142,160 146,212C146,236 138,248 134,252C112,234 84,232 66,240C74,210 66,176 50,158Z", m, T) + L("M66,234C86,226 114,228 135,245", 5, g))
        if o("embleme"):
            s += emblem(ctx, o("embleme"), -104, 200, 17, 1.6) + emblem(ctx, o("embleme"), 104, 200, 17, 1.6)
        r = R(16, s)
    elif t == "cape":
        k = c("rouge")
        y = o("longueur", 860)
        r = R(-20, P(f"M-60,150C-130,170 -150,400 -156,{y}C-60,{y+22} 60,{y+22} 156,{y}C150,400 130,170 60,150Z", k) + L(f"M-120,320L-128,{y-10}M120,320L128,{y-10}M-60,560L-62,{y+4}M60,560L62,{y+4}", D, ctx.ton(o("couleur", "rouge"), .55)))
        r += R(24, P("M-26,150C-60,158 -92,170 -108,186C-70,214 -30,214 0,204C30,214 70,214 108,186C92,170 60,158 26,150C10,168 -10,168 -26,150Z", ctx.c(o("col", o("couleur", "rouge")))) + O(0, 194, 7, ctx.c(o("agrafe", "or"))))
    elif t == "pelisse":   # veste de hussard sur l'épaule
        k = c("bleu")
        r = R(17, P("M46,158C90,160 134,180 146,220C156,300 156,370 150,420C130,430 112,428 104,422C96,340 88,260 46,190Z", k) + L("M60,172C104,230 116,330 122,420", 6, ctx.c(o("fourrure", "gris_fonce"))) + "".join(L(f"M{84+i*4},{214+i*26}L{138+i*2},{206+i*26}", 3, ctx.c(o("brandebourgs", "or"))) for i in range(7)))
    elif t == "plastron_tranchee":   # plastron lourd à lames articulées
        k = o("couleur", "acier")
        m, g = ctx.c(k), ctx.c(o("bord", ctx.ton(k, 1.35)))
        s = "".join(P(f"M{-w},{y}H{w}L{w-5},{y+34}L0,{y+44}L{-w+5},{y+34}Z", m, D + 1.2) + L(f"M{-w+7},{y+30}L0,{y+39}L{w-7},{y+30}", F, g) for y, w in ((432, 52), (404, 60), (376, 68), (348, 74)))
        s += P("M-40,168C-28,188 28,188 40,168L62,176C62,208 70,226 82,236C86,280 84,320 80,346L0,366L-80,346C-84,320 -86,280 -82,236C-70,226 -62,208 -62,176Z", m) + L("M0,186V364", D) + L("M-40,170C-28,190 28,190 40,170M-73,340L0,358L73,340", 2.6, g)
        s += mir(P("M48,158L64,162L62,198L46,194Z", ctx.c("cuir"), D) + O(55, 190, 3, ctx.c("laiton"), F))
        if o("embleme"):
            s += emblem(ctx, o("embleme"), 0, 266, 24, 1.8)
        r = R(12, s)
    elif t == "carapace":            # armure légère segmentée
        k = o("couleur", "gris_fonce")
        m, g = ctx.c(k), ctx.c(o("garniture", "laiton"))
        s = mir(P("M3,196L44,176L66,184C64,212 70,230 80,240L78,284L40,300L3,292Z", m) + P("M3,298L38,306L76,292L74,316L36,328L3,322Z", m, D + 1) + P("M3,328L36,334L72,322L70,342L3,350Z", m, D + 1) + L("M10,204L42,188", F, ctx.ton(k, 1.4)))
        s += P("M-42,170C-28,204 28,204 42,170L48,182C32,222 -32,222 -48,182Z", g, D + .6)
        if o("embleme"):
            s += emblem(ctx, o("embleme"), 0, 250, 20, 1.8)
        r = R(12, s) + R(16, mir(P("M62,162C92,160 122,176 128,206L124,250L92,244L88,214C84,194 74,176 62,162Z", m) + L("M90,226L126,232", D) + L("M66,164C94,164 120,180 125,206", 2.8, g)))
    elif t == "boitier_respirateur":
        k = o("couleur", "kaki")
        s = L("M-26,170L-30,254M26,170L30,254", 4, ctx.c("cuir"))
        if o("tuyau", True):
            s += L("M0,138C0,176 16,196 6,246", 16) + L("M0,138C0,176 16,196 6,246", 11, ctx.c("#6b6b6e")) + L("M-5,152L6,149M-3,164L9,160M1,176L13,172M4,188L16,187M5,200L17,201M4,213L15,215M2,226L13,228", F)
        r = R(31, s + P("M-36,246H36V320H-36Z", ctx.c(k)) + P("M-38,242H38V268H-38Z", ctx.c(k), D + .6) + P("M-6,260H6V280H-6Z", ctx.c("cuir"), D) + (emblem(ctx, o("embleme"), 0, 298, 11, 1.4) if o("embleme") else ""))
    elif t == "reservoirs":          # bouteilles dorsales (lance-flammes, oxygène)
        k = o("couleur", "olive")
        s = mir(P("M44,120C44,96 96,96 96,120V330H44Z", ctx.c(k)) + L("M46,132H94M46,150H94", D) + P("M62,86H78V102H62Z", ctx.c("laiton"), D)) + L("M-70,88C-60,66 60,66 70,88", 7) + L("M-70,88C-60,66 60,66 70,88", 3.6, ctx.c("laiton"))
        r = R(-12, s) + (R(27, L("M92,128C154,136 164,260 138,372", 9) + L("M92,128C154,136 164,260 138,372", 5, ctx.c("#4a4a4d"))) if o("tuyau", True) else [])
    elif t == "radio_dorsale":
        k, x = o("couleur", "olive"), 1 if o("cote", "gauche") == "gauche" else -1
        s = G(L("M74,104V-56", 6) + L("M74,104V-56", 2.6, ctx.c("gris")) + O(74, -58, 4, ctx.c("rouge")), f"scale({x} 1)") + P("M-84,104H84V330H-84Z", ctx.c(k)) + L("M-84,126H84", D) + mir(P("M52,109H76V121H52Z", ctx.c("noir"), D))
        ctx.sommet = min(getattr(ctx, "sommet", 99), -62)
        r = R(-11, s) + R(27, G(L("M80,150C96,180 70,190 82,214", 4) + P("M72,206H92V246H72Z", ctx.c("noir"), D) + L("M77,214H87M77,220H87", F, "#999"), f"scale({x} 1)"))
    elif t == "grenades":
        k = o("couleur", "olive")
        if o("style", "ronde") == "manche":
            s = "".join(P(f"M{x-4},314H{x+4}V398H{x-4}Z", ctx.c("bois"), D) + P(f"M{x-10},286H{x+10}V316H{x-10}Z", ctx.c(k), D + .6) for x in ((-60, -42) if o("nombre", 2) > 1 else (-52,)))
            r = R(29, s)
        else:
            r = R(31, mir(P("M50,262H60V272H50Z", ctx.c("gris"), D) + O(55, 284, 11, ctx.c(k), D + .6, 13) + L("M45,280H65M45,288H65M55,272V297", F) + L("M60,264C70,268 70,280 66,290", D)))
    elif t == "tablier":             # médecin, sapeur, forgeron
        k, y = o("couleur", "blanc"), o("longueur", 470)
        s = P(f"M-46,178C-28,200 28,200 46,178L60,250C74,262 78,300 78,346L88,{y}C40,{y+12} -40,{y+12} -88,{y}L-78,346C-78,300 -74,262 -60,250Z", ctx.c(k)) + L(f"M-40,366L-46,{y-6}M36,370L44,{y-10}", F, ctx.ton(k, .7)) + mir(L("M44,180L34,156", 5, ctx.c(k)))
        r = R(11, s + (emblem(ctx, o("embleme"), 0, 268, 34, 2) if o("embleme") else ""))
    elif t == "tabard":              # pan d'étoffe tombant du ceinturon
        k, y = o("couleur", "bordeaux"), o("longueur", 620)
        s = P(f"M-32,352H32L38,{y-26}L0,{y}L-38,{y-26}Z", ctx.c(k), D + 1.2) + (L(f"M-33,{y-34}L0,{y-11}L33,{y-34}", 4, ctx.c(o("lisere"))) if o("lisere") else "")
        r = R(28, s + (emblem(ctx, o("embleme"), 0, 352 + (y - 352) * .52, 25, 1.6) if o("embleme") else ""))
    elif t == "harnais_saut":        # parachute ou propulseur dorsal
        k = o("couleur", "kaki")
        w = ctx.c(o("sangles", "toile"))
        r = R(-12, mir(P("M60,116L104,104L122,128L112,214L70,220Z", ctx.c(k)) + P("M98,102L116,96L128,112L118,124Z", ctx.c("gris_fonce"), D)) + P("M-74,128H74V300H-74Z", ctx.c(k)))
        r += R(22, mir(P("M44,164L58,168C66,220 40,262 16,276L10,264C34,250 50,214 44,164Z", w, D) + P("M10,270L20,264C36,290 54,320 66,348L52,350C38,320 22,292 10,270Z", w, D)) + O(0, 270, 17, ctx.c("acier"), D + .6) + O(0, 270, 8, ctx.c(o("bouton", "rouge")), D))
    elif t == "gilet_sauvetage":         # brassière gonflable d'aviateur ou de marin, à boudins
        k = o("couleur", "jaune")
        s = "".join(P(f"M{x},{y}C{x+16},{y-7} {x+26},{y-7} {x+38-i*.6:.0f},{y}V{y+27}C{x+26},{y+34} {x+14},{y+34} {x},{y+27}Z", ctx.c(k)) for i, y in enumerate(range(204, 332, 30)) for x in (14,))
        r = R(26, P("M-34,152C-14,176 14,176 34,152L52,164C48,196 30,204 14,206H-14C-30,204 -48,196 -52,164Z", ctx.c(k)) + mir(s) + L("M-9,214V330M9,214V330", F, ctx.ton(k, .55)) + L("M-12,250H12M-12,300H12", 6) + L("M-12,250H12M-12,300H12", 3, ctx.c("toile")))
    elif t == "bras_mecanique":
        k, x = o("couleur", "acier"), 1 if o("cote", "droite") == "gauche" else -1
        m, n = ctx.c(k), ctx.c("gris_fonce")
        s = P("M72,184C96,176 114,186 121,212L145,440L141,484C126,494 108,494 98,482L90,436L74,350Z", ctx.c("noir")) + P("M80,196L112,190L124,280L86,286Z", m) + L("M96,200L102,276", D) + L("M88,290L128,400M124,286L104,404", 9) + L("M88,290L128,400M124,286L104,404", 5, n) + O(106, 292, 17, n) + O(106, 292, 7, m, D)
        s += P("M92,318L128,314L142,424L100,430Z", m) + L("M108,322L118,424M96,350L132,346", D) + P("M100,426H142V440H100Z", n, D) + P("M102,440H140L142,470L134,488L128,468L122,490L115,470L108,486L102,466Z", m, D + 1)
        r = R(6, G(s, f"scale({x} 1)"))
    elif t == "bouclier":            # bouclier d'assaut tenu au bras droit
        k = o("couleur", "gris_fonce")
        s = P("M-164,250L-150,232H-72L-58,250V690L-74,712H-148L-164,690Z", ctx.c(k)) + P("M-142,268H-80V290H-142Z", ctx.c("noir"), D) + L("M-152,252V692M-70,252V692", F, ctx.ton(k, .5)) + "".join(O(x, y, 2.6, ctx.c("acier"), F) for x in (-157, -65) for y in (300, 420, 540, 660))
        r = R(40, s + (emblem(ctx, o("embleme"), -111, 440, 34, 2) if o("embleme") else ""))
    else:
        raise Erreur(f"Équipement inconnu : {t!r}. Types : {', '.join(EQUIP)}")
    o.verifie(ctx, "équipement")
    return r


EQUIP = ("ceinturon buffleteries bandouliere bretelles cartouchieres giberne_ventrale etui_pistolet gourde sac couverture echarpe "
         "ceinture_etoffe cuirasse gilet_pare_balles armure epaulieres cape pelisse "
         "boite_masque jumelles plastron_tranchee carapace boitier_respirateur reservoirs radio_dorsale grenades tablier tabard harnais_saut gilet_sauvetage bras_mecanique bouclier").split()
INSIGNES = "epaulettes contre_epaulettes pattes_epaule brassard ecusson galons_manche medailles croix_cou aiguillettes hausse_col ruban_boutonniere chiffre_col plaques_identite".split()


def insigne(ctx, spec):
    o = Opt(spec)
    t = o.type
    c = lambda d="or", q="couleur": ctx.c(o(q, d))
    if t == "epaulettes":
        fr = c()
        s = P("M44,161L92,174L97,184L90,190L40,170Z", ctx.c(o("corps", o("couleur", "or"))), D) + P("M88,170C104,170 120,180 124,196L132,238L124,232L120,241L112,232L107,240L100,230L94,236L88,206C84,194 84,180 88,170Z", fr, D + .6) + L("M92,196C104,192 114,194 124,202M98,204L102,228M107,203L112,229M116,206L122,230", F)
        z, s = 26, mir(s)
    elif t in ("contre_epaulettes", "pattes_epaule"):
        s = P("M42,158L102,176L105,185L98,191L38,170Z", c("bordeaux"), D + .6)
        if o("bord"):
            s += L("M43,160L101,177", 2.4, ctx.c(o("bord")))
        if o("extremite"):
            s += P("M94,174L102,176L105,185L98,191L89,188Z", ctx.c(o("extremite")), D)
        for i in range(o("etoiles", 0)):
            s += emblem(ctx, {"type": "etoile", "couleur": o("couleur_etoiles", "or")}, 56 + i * 14, 169 + i * 4, 5.5, .8)
        for i in range(o("barres", 0)):
            s += L(f"M{80-i*9},{172-i*2.8}L{76-i*9},{183-i*2.8}", 3.6, ctx.c(o("couleur_etoiles", "or")))
        z, s = 26, mir(s)
    elif t in ("brassard", "ecusson"):
        cote = o("cote", "droite" if t == "brassard" else "gauche")
        if t == "brassard":
            s = P("M82,270L125,266L130,318L87,322Z", c("blanc"), D + .6)
            if o("bord"):
                s += L("M85,276L124,272M88,316L128,312", 5, ctx.c(o("bord")))
            cy, cx, r = 294, 107, 15
        else:
            s, cy, cx, r = "", 262, 106, 13
            f = o("forme", "ecu")
            if f != "aucune":
                s = P({"ecu": "M90,240H122V266C122,280 112,286 106,290C100,286 90,280 90,266Z", "rond": "M122,262A16,18 0 1 0 90,262A16,18 0 1 0 122,262Z",
                       "rectangle": "M88,246H123V278H88Z", "losange": "M106,238L125,262L106,286L87,262Z"}.get(f) or "", c("rouge"), D)
        s += emblem(ctx, dict({"type": "croix", "couleur": "rouge"} if t == "brassard" else {"type": "etoile"}, **(o("embleme") if isinstance(o("embleme"), dict) else {"type": o("embleme")} if o("embleme") else {})), cx, cy, r, 1.2) if o("embleme", "oui") != "aucun" and not o("texte") else ""
        if o("texte"):
            tx = f'<text x="0" y="6" text-anchor="middle" font-size="17" font-weight="700" fill="{ctx.c(o("couleur_texte", "noir"))}" class="t">{escape(str(o("texte")))}</text>'
            s += G(tx, f"translate({cx} {cy}) scale({-1 if cote == 'droite' else 1} 1)")
        z, s = 15, (mir(s) if cote == "deux" else G(s, "scale(-1 1)" if cote == "droite" else ""))
    elif t == "galons_manche":
        n, y0 = o("nombre", 2), o("hauteur", 300)
        f = o("forme", "chevron")
        s = ""
        for i in range(n):
            y = y0 + i * 12
            s += lis(f"M88,{y+4}L108,{y+(16 if f=='chevron' else -10)}L{xo(y)-3:.0f},{y}" if f != "barre" else f"M84,{y}L{xo(y)-2:.0f},{y+4}", c(), 4.4)
        z, s = 15, mir(s)
    elif t == "medailles":
        cs, y = o("couleurs", ["rouge", "bleu", "vert"]), o("hauteur", 222)
        s = "".join(P(f"M{24+i*13},{y}h12v13h-12z", ctx.c(q), F) + (O(30 + i * 13, y + 20, 5.2, c(), F) if o("pendantes", True) else "") for i, q in enumerate(cs))
        z = 24
    elif t == "croix_cou":
        z, s = 28, L("M-12,164L0,192L12,164", D + 1, ctx.c(o("ruban", "rouge"))) + emblem(ctx, o("embleme", {"type": "croix_pattee", "couleur": "or"}), 0, 201, 11, 1.6)
    elif t == "aiguillettes":
        z, s = 27, lis("M-86,182C-70,250 -30,262 -6,226", c(), 4.4) + lis("M-86,182C-84,272 -34,292 -4,238", c(), 4.4) + lis("M-88,186C-100,220 -96,250 -86,262", c(), 3.4)
    elif t == "hausse_col":
        z, s = 28, P("M-40,166C-34,210 34,210 40,166C22,192 -22,192 -40,166Z", c("argent"), D + .6) + (emblem(ctx, o("embleme"), 0, 193, 8, 1) if o("embleme") else "")
    elif t == "ruban_boutonniere":
        z, s = 24, P("M4,240L26,258L22,264L2,250Z", c("rouge"), D)
    elif t == "plaques_identite":
        z, s = 13, L("M-18,168C-14,214 -4,232 2,240M18,168C16,214 8,232 4,240", 2.4, ctx.c("gris")) + P("M-6,238H8V260H-6Z", c("argent"), D) + P("M2,242H16V264H2Z", c("argent"), D)
    elif t == "chiffre_col":
        z, s = 28, "".join(f'<text x="{x}" y="173" text-anchor="middle" font-size="13" font-weight="700" fill="{c()}" class="t">{escape(str(o("texte", "1")))}</text>' for x in (-15, 15))
    else:
        raise Erreur(f"Insigne inconnu : {t!r}. Types : {', '.join(INSIGNES)}")
    o.verifie(ctx, "insigne")
    return [(z, s)]


# ---------------------------------------------------------------- poses : bras pliés
def bras_plie(ctx, bras, E, H, tenue=True):
    """Bras (côté x>0) coude E, main H. Renvoie (haut du bras, avant-bras). tenue = False pour un bras d'armure ou mécanique."""
    man, par, pas, pli = bras
    (ex, ey), (hx, hy) = E, H
    haut = P(f"M22,152C40,166 76,172 104,184C114,188 119,200 121,214L{ex+20},{ey-6}C{ex+22},{ey+16} {ex-4},{ey+26} {ex-20},{ey+10}L70,262L60,190Z", man) + L(f"M106,214L{ex+4},{ey-14}", F, pli)
    d = math.hypot(hx - ex, hy - ey) or 1
    ux, uy = (hx - ex) / d, (hy - ey) / d
    nx, ny = -uy, ux
    q = lambda t, w: (ex + ux * d * t + nx * w, ey + uy * d * t + ny * w)
    poly = lambda *p: "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in p) + "Z"
    fin = max(.55, 1 - 13 / d)
    if tenue and (ctx.manche or ctx.poignet):
        if not ctx.poignet and par:
            ctx.poignet = {"forme": "droit", "couleur": par, "bouton": par, "pas": pas}
        return el.haut_bras(ctx, haut, man), el.avant_bras(ctx, q, d, man)
    av = O(ex, ey, 21, man, T) + P(poly(q(0, 21), q(fin, 16), q(fin, -16), q(0, -21)), man) + f'<circle cx="{ex}" cy="{ey}" r="18.7" fill="{man}"/>'
    if par:
        av += P(poly(q(fin - 24 / d, 20), q(fin, 19), q(fin, -19), q(fin - 24 / d, -20)), par, D + .6)
        if pas:
            a, b = q(fin - 24 / d, 19), q(fin - 24 / d, -19)
            av += L(f"M{a[0]:.1f},{a[1]:.1f}L{b[0]:.1f},{b[1]:.1f}", 2.8, pas)
    return haut, av


def poing(ctx, x, y, ang, col, plat):
    """Main refermée sur une arme d'axe « ang » (degrés)."""
    return G(P("M-17,-15C-12,-21 12,-21 17,-15C20,-4 20,8 16,17C8,22 -8,22 -16,17C-20,8 -20,-4 -17,-15Z", col) + L("M-7,-17V18M3,-18V19M11,-17V18", F, ctx.ton(plat, .6)), f"translate({x:.1f} {y:.1f}) rotate({ang:.0f})")


def _sur(p, ang, t, dy=0):
    a = math.radians(ang)
    return p[0] + math.cos(a) * t - math.sin(a) * dy, p[1] + math.sin(a) * t + math.cos(a) * dy


PORTS = ("pied", "bretelle", "dos", "patrouille", "port_haut", "main")
PORTS_LAME = ("pommeau", "sol", "canne", "garde", "dos", "fourreau", "main")
MIN_SOL = 440              # en dessous, la main n'atteint pas le pommeau d'une arme posée au sol


def posture(o, n, p, une_main):
    """Posture d'une arme blanche. « main » choisit selon l'arme : grande épée au sol, sabre en appui, hache et arme courte en garde."""
    if p == "main":
        p = "sol" if o.type in ("epee", "epee_chaine", "lame_energie") else "canne" if o.type in ("sabre", "rapiere") else "garde"
    if p == "sol" and une_main:
        p = "canne"
    return "garde" if p in ("sol", "canne") and n < MIN_SOL else p


def port_lame(ctx, pose, svg, o, n, une_main):
    """Arme blanche tenue. Renvoie (devant, bras pliés {côté: (coude, main)}, poings, sommet)."""
    ke, choc = ECHELLE.get(o.type, 1), o.type in BOUCLE        # arme de choc : manche long, poids au bout
    if pose == "sol":            # pointe entre les pieds, deux mains sur le pommeau
        y = max(966 - n, 392)
        e = 322 + max(0, y - 440) * .35
        return G(pend(svg, -90), f"translate(0 {y:.1f}) rotate(90) scale(1 -1)"), {1: ((122, e), (15, y - 2)), -1: ((122, e), (15, y + 7))}, [(-1, -7, y + 8, 90), (1, 6, y - 5, 90)], 99
    if pose == "canne":          # pointe au sol sur le côté, une main sur le pommeau
        y = max(966 - n, 372)
        return G(pend(svg, -92), f"translate(146 {y:.1f}) rotate(88) scale(1 -1)"), {1: ((136, 318 + max(0, y - 400) * .3), (142, y - 4))}, [(1, 146, y - 2, 88)], 99
    # en garde : arme relevée vers l'épaule ; deux mains si le manche le permet
    deux = not une_main and (choc or o.type in ("epee", "epee_chaine", "lame_energie"))
    an = -62 if deux else -70
    c, q = math.cos(math.radians(an)), math.sin(math.radians(an))
    H = (18, 372) if deux else (58, 378)
    t = (44 if choc else 50 if deux else 32) * ke
    autre = (H[0] + c * (104 if choc else -26), H[1] + q * (104 if choc else -26))
    g, d = (autre, H) if choc else (H, autre)                  # main gauche (côté 1), main droite
    dessin = G(pend(svg, -an), f"translate({H[0]-c*t:.1f} {H[1]-q*t:.1f}) rotate({an})")
    if not deux:
        return dessin, {1: ((132, 322), H)}, [(1, *H, an)], H[1] - n * .9
    return dessin, {1: ((128, 326), g), -1: ((124, 330), (-d[0], d[1]))}, [(-1, *d, an), (1, *g, an)], H[1] - n * .85


def port_long(ctx, pose, svg, o, n, sangle):
    """Arme longue ou d'assaut. Renvoie (derrière, sangle, devant, bras pliés {côté: (coude, main)}, poings [(côté, x, y, angle)], sommet)."""
    lg = corps_arme(o, n)
    tenu = lambda P0, an, sc=1: G(svg, f"translate({P0[0]:.1f} {P0[1]:.1f}) rotate({an}) scale({sc})")
    bride = lambda d: L(d, 9) + L(d, 5.4, sangle)
    if pose == "bretelle":       # à l'épaule, la main sur la sangle
        return tenu((112, 560), -91), bride("M66,160C58,200 60,236 74,262"), "", {1: ((130, 322), (64, 226))}, [(1, 62, 222, 100)], 560 - n
    if pose == "dos":            # en travers du dos, bras libres
        a = math.radians(-61)
        P0 = (-24 - math.cos(a) * lg * .48, 324 - math.sin(a) * lg * .48)
        return tenu(P0, -61, .96), bride("M52,164L-70,338"), "", {}, [], P0[1] - n * .85
    ke = ECHELLE.get(o.type, 1)
    g1, d1, g2, d2 = (q * ke for q in PRISES.get(o.type, (110, 14, 260, 6)))
    haut = pose == "port_haut"
    an = (-66 if haut else 64) if lg > 500 else (-58 if haut else 56)
    P0 = (-92, 446) if haut else (-100, 188)
    h1, h2 = _sur(P0, an, g1, d1), _sur(P0, an, g2, d2)
    return "", "", tenu(P0, an), {-1: ((128, 330), (-h1[0], h1[1])), 1: ((130, 326), h2)}, [(-1, *h1, an), (1, *h2, an)], 446 - n * .92 if haut else 99


# ---------------------------------------------------------------- assemblage
def soldat(ctx, spec):
    """Renvoie (svg, y_sommet). Le sommet sert à poser le nom d'unité au-dessus."""
    s = Opt(spec)
    ctx.sommet = 99
    ctx.peau = PEAUX.get(s("peau", "claire"), s("peau", "claire"))
    s.vu.update(role=None, unite=None, type=None)
    ctx.mains_nues = not spec.get("gants")
    ctx.peau_nom = spec.get("peau") or "claire"
    ou = spec.get("role") or spec.get("unite") or "soldat"
    top = 4
    co = s("coiffe")
    c_arr = c_av = ""
    ctype = None
    if co and co != "aucune":
        q = Opt(co)
        ctype = q.type
        if ctype not in COIFFES:
            raise Erreur(f"{ou} : coiffe inconnue {ctype!r}. Proche : {difflib.get_close_matches(str(ctype), COIFFES, 3) or list(COIFFES)}")
        c_arr, c_av, top = coiffe(ctx, q)
        q.verifie(ctx, f"{ou} / coiffe")
    v_arr, manches, torse = veste(ctx, s("veste", "vareuse"))
    jb = jambes(ctx, s("jambes", "culotte"))
    couches, equips = [], [Opt(e) for e in s("equipement", []) or []]
    metal = {}                       # bras mécanique : {côté: couleur}
    for e in equips:
        if e.type == "bras_mecanique":
            metal[1 if e.d.get("cote", "droite") == "gauche" else -1] = e.d.get("couleur", "acier")
    plaque = next((e.d.get("couleur", "acier") for e in equips if e.type == "armure"), None)
    bouclier = any(e.type == "bouclier" for e in equips)
    peau = PEAUX.get(s("peau", "claire"), s("peau", "claire"))
    gant = s("gants")
    mc = ctx.c(gant or peau)
    main = P("M100,428C100,452 104,474 114,480C124,482 136,476 139,462C141,450 140,440 139,430Z", mc) + L("M112,462V476M122,464V479", F, ctx.ton(gant or peau, .6))
    crisp = ""
    if gant and s("crispins", False):
        crisp = P("M88,384L146,380L141,436L100,438Z", mc)
    # armes
    av, dedans = "", ""
    arr = ""
    liste = s("arme") or []
    liste = liste if isinstance(liste, list) else [liste]
    prise, plies, poings, brides = False, {}, [], ""
    for a in liste:
        a = {"type": a} if isinstance(a, str) else dict(a)
        if a.get("type") in ("fusil", "mousquet") and a.get("porte") in ("bretelle", "dos", "patrouille", "port_haut", "poitrine"):
            a.setdefault("baionnette", False)       # baïonnette au canon seulement si la fiche le dit
        svg, n, cat, o = arme(ctx, a, f"{ou} / arme")
        defaut = {"longue": "main", "hast": "main", "assaut": "patrouille", "blanche": "fourreau", "poing": "main", "outil": "main"}[cat]
        p = {"poitrine": "patrouille"}.get(o("porte", defaut), o("porte", defaut))
        longue = cat in ("longue", "assaut")
        lame = cat in ("blanche", "outil")
        if lame:
            autres = len(liste) > 1 or 1 in plies          # l'autre arme occupe déjà la main
            if p == "fourreau" and "porte" not in a and not autres and ctx.lame and cat == "blanche":
                p = "pommeau"
            p = posture(o, n, p, bouclier)
        if lame and p in ("sol", "canne", "garde"):
            a3, pl, po, som = port_lame(ctx, p, svg, o, n, bouclier)
            av, top = av + a3, min(top, som)
            plies.update(pl)
            poings += po
            o.verifie(ctx, f"{ou} / arme")
            continue
        if lame and p == "pommeau":            # à la ceinture, main posée sur le pommeau
            if not ctx.lame:
                raise Erreur(f"{ou} : le port « pommeau » demande une lame, pas « {o.type} » (essayer « garde », « dos » ou « fourreau »).")
            plies[1] = ((156, 304), (94, 338))
            poings.append((1, 88, 338, 83))
            p = "fourreau"
        if lame and p == "dos":                # en travers du dos, poignée au-dessus de l'épaule
            ke, gaine, tt = ECHELLE.get(o.type, 1), "", o.type in BOUCLE
            if ctx.lame and ctx.lame[0]:
                sc = ctx.c(o("fourreau", "noir" if o("orne", False) else "gris_fonce"))
                gaine = G(P(ctx.lame[0], sc, 9.5) + P(ctx.lame[0], sc, 6, sc), f"scale({ke})")
            pose = f"translate({126-n*.5:.0f} {34+n*.866:.0f}) rotate(-60)" if tt else "translate(118 74) rotate(118)"
            arr += G(pend(svg, 60 if tt else -118) + gaine, pose)
            brides += L("M66,160L-72,338", 9) + L("M66,160L-72,338", 5.4, ctx.c(o("sangle", "cuir")))
            top = min(top, 30)
            o.verifie(ctx, f"{ou} / arme")
            continue
        if p in ("bretelle", "patrouille", "port_haut") and not longue:
            raise Erreur(f"{ou} : le port « {p} » demande une arme longue, pas « {o.type} ».")
        if bouclier and p in ("patrouille", "port_haut"):
            ctx.warn.append(f"{ou} : le bouclier occupe une main, l'arme passe d'une main (« main »).")
            p = "main"
        if p == "pied":
            p = "main"
        if longue and p in ("bretelle", "dos", "patrouille", "port_haut"):
            a1, a2, a3, pl, po, som = port_long(ctx, p, svg, o, n, ctx.c(o("sangle", "cuir")))
            arr, brides, av, top = arr + a1, brides + a2, av + a3, min(top, som)
            plies.update(pl)
            poings += po
            o.verifie(ctx, f"{ou} / arme")
            continue
        if p == "main" and cat in ("longue", "assaut"):
            if corps_arme(o, n) < 495:         # arme courte : portée canon vers le bas, main sur la poignée
                av += G(svg, f"translate(118 {456-(PRISES[o.type][0] if o.type.startswith('fiche:') else 100)*ECHELLE.get(o.type, 1):.0f}) rotate(90) scale(1 -1)")
            else:
                av += G(svg, "translate(118 966) rotate(-90)")
                top = min(top, 966 - n)
            prise = True
        elif p == "main" and cat == "hast":
            av += G(svg, "translate(128 968) rotate(-90)")
            if o.type == "etendard":
                arr += G(ctx.etoffe, "translate(128 968) rotate(-90)")
            prise = True
            top = min(top, 968 - n)
        elif p == "main":
            av += G(svg, "translate(112 446) rotate(90) scale(1 -1)")
            prise = True
        elif p == "dos":
            arr += G(pend(svg, 68), "translate(-96 520) rotate(-68) scale(.92)")
            top = min(top, 40)
        elif p == "fourreau":
            ke = ECHELLE.get(o.type, 1)
            if ctx.lame:                       # fourreau taillé sur le contour de la lame, garde devant la tunique
                d, xg, an = ctx.lame
                svg = pend(svg, an - 180)
                bout = d and max(float(v) for v in re.findall(r"(-?[\d.]+),-?[\d.]+", d))
                sc, bc, i = ctx.c(o("fourreau", "noir" if o("orne", False) else "gris_fonce")), ctx.c("laiton"), ctx.uid()
                gaine = lambda c: P(d, c, 9.5) + P(d, c, 6, c)
                ctx.defs.append(f'<clipPath id="{i}g"><rect x="-60" y="-110" width="{xg*ke+60:.0f}" height="220"/></clipPath>')
                if d:
                    ctx.defs.append(f'<clipPath id="{i}b"><path d="M{bout-44:.0f},-120H{bout+40:.0f}V120H{bout-44:.0f}ZM{xg-6:.0f},-120H{xg+18:.0f}V120H{xg-6:.0f}Z"/></clipPath>')
                pose = f"translate(86 344) rotate({an}) scale(.95 -.95)"
                arr += G(svg + (G(gaine(sc) + G(gaine(bc), "", f'clip-path="url(#{i}b)"'), f"scale({ke})") if d else ""), pose)
                av += G(G(svg, "", f'clip-path="url(#{i}g)"'), pose)
            else:                              # hache, masse… passée à la ceinture, tête en haut
                av += G(svg, f"translate(98 {354+BOUCLE.get(o.type, 200)*ke*.9:.0f}) rotate(-90) scale(.9)") + P("M88,346H108V362H88Z", ctx.c("cuir"), D)
        else:
            raise Erreur(f"{ou} : port d'arme inconnu {p!r}. Types : {', '.join(PORTS_LAME if lame else PORTS)}")
        o.verifie(ctx, f"{ou} / arme")
    if prise:
        av += P("M100,440C104,434 134,432 141,438C144,450 142,464 137,472C126,478 108,476 102,468C98,458 98,448 100,440Z", mc) + L("M104,450H138M103,460H139", F, ctx.ton(gant or peau, .6))
    # chaque bras : pendant (dessin d'origine) ou plié sur l'arme
    mains = bras = avbras = mains_arme = ""
    for c in (1, -1):
        t = "" if c == 1 else "scale(-1 1)"
        if c in plies:
            b = ctx.bras
            if c in metal:
                b = (ctx.c(metal[c]), ctx.c("gris_fonce"), None, ctx.ton(metal[c], .5))
            elif plaque:
                b = (ctx.c(plaque), ctx.c("gris_fonce"), None, ctx.ton(plaque, .5))
            h, a = bras_plie(ctx, b, *plies[c], b is ctx.bras)
            bras += G(h, t)
            avbras += G(a + (O(plies[c][0][0], plies[c][0][1], 9, ctx.c("gris_fonce"), D) if c in metal else ""), t)
        else:
            mains += G(main, t)
            bras += G(manches, t) + (G(crisp, t) if crisp else "")
    for c, x, y, an in poings:
        q = metal.get(c, gant or peau)
        mains_arme += poing(ctx, x, y, an, ctx.c(q), q)
    ctx.plies = set(plies)
    for e in equips:
        if e.type == "bras_mecanique" and (1 if e.d.get("cote", "droite") == "gauche" else -1) in plies:
            continue                 # déjà dessiné plié
        couches += equip(ctx, e.d)
    for e in s("insignes", []) or []:
        couches += insigne(ctx, e)
    couches = [(z, i, x) for i, (z, x) in enumerate(couches)]
    couches.sort(key=lambda q: (q[0], q[1]))
    derriere = "".join(x for z, _, x in couches if z < 0)
    # z 0-9 : entre manches et torse ; >=10 : devant
    milieu = "".join(x for z, _, x in couches if 0 <= z < 10)
    devant = "".join(x for z, _, x in couches if z >= 10)
    te = tete(ctx, s, not ctype)
    g = derriere + arr + c_arr + v_arr + jb + mains + bras + te + milieu + torse + devant + brides + avbras + av + mains_arme + c_av
    s.verifie(ctx, ou)
    return g, min(top, 4, ctx.sommet)

