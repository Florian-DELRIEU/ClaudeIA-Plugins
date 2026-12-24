"""Fiche d'un véhicule (JSON, millimètres réels) : lecture, variantes, contrôle et dessin."""
import copy
import difflib
import json
import math
import os
import re
from xml.sax.saxutils import escape

import geometrie as geo
from camouflage import motif, resoudre
from dessin.base import NOIR, NOMS, Ctx, Erreur, G, L, O, P
from dessin.drapeau import emblem
from dessin.fiche_arme import points
from pieces import PIECES

TONS = {"caisse": "#6b7050", "metal": "#565b5f", "poly": "#363a3d", "clair": "#8b9095", "sombre": "#26292b", "chenille": "#56504a", "caoutchouc": "#35373a", "ombre": "#1f2122",
        "fer": "#4b4d50", "bronze": "#a57c3c", "verre": "#8fb0bd", "rouille": "#6f4c3b", "marquage": "#e6e3d8", "bois": "#80603f", "acier_nu": "#8d9296",
        "blindage": ["ton", "caisse", .42], "interieur": ["ton", "caisse", 1.5], "siege": "#76913f", "munition": "#d9a42c", "affut": "#6f777d", "moteur": "#7d858a", "chaud": "#b4382f",
        "ventilateur": "#d8a62f", "transmission": "#a3abb0", "carburant": "#a96f3c"}
OPS = {"p": 3, "l": 2, "n": 3, "t": 4, "v": 3, "s": 2, "e": 2, "marque": 5, "embleme": 5}
FORMES = {"rect": geo.rect, "cercle": geo.cercle, "poly": geo.arrondi, "anneau": geo.anneau}
CLES = "id nom type famille epoque nation longueur largeur hauteur couleurs groupes armes profil coupe face dessus specs texte variantes habillages mots notes estime".split()
SYSTEMES = {"equipage": ("Équipage", "#6d8a38"), "armement": ("Armement", "#5a636b"), "munitions": ("Munitions", "#cf9723"), "moteur": ("Moteur et refroidissement", "#b4382f"),
            "transmission": ("Transmission et conduite", "#8a9399"), "carburant": ("Carburant", "#a96f3c"), "structure": ("Structure et roulement", "#4a4d42")}
FAMILLES = ("chenille", "roues", "artillerie")
ICI = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- lecture
def trouver(ref, dossier="."):
    ex = os.path.join(ICI, "..", "exemples")
    for b in (dossier, ".", ex):
        for c in (os.path.join(b, ref), os.path.join(b, ref + ".json")):
            if os.path.isfile(c):
                return c
    raise Erreur(f"Fiche introuvable : {ref!r}. Exemples fournis : {', '.join(sorted(n[:-5] for n in os.listdir(ex) if n.endswith('.json')))}")


def superpose(f, sorte, nom):
    """Applique une variante (forme : groupes) ou un habillage (couleurs, nation)."""
    d = (f.get(sorte) or {}).get(nom)
    if d is None:
        raise Erreur(f"« {nom} » absent de {sorte}. Définis : {', '.join(f.get(sorte) or {}) or 'aucun'}")
    interdits = ("profil", "coupe", "face", "dessus") if sorte == "variantes" else ("profil", "coupe", "face", "dessus", "groupes", "longueur", "largeur", "hauteur")
    for k in interdits:
        if k in d:
            raise Erreur(f"{sorte} › {nom} : « {k} » ne se change pas ici" + (" ; une autre forme est une variante." if sorte == "habillages" else " ; utiliser des groupes de pièces."))
    q = {**f, **d, "couleurs": {**(f.get("couleurs") or {}), **(d.get("couleurs") or {})}}
    if d.get("specs"):
        q["specs"] = list({**dict(map(tuple, f.get("specs") or [])), **dict(map(tuple, d["specs"]))}.items())
    return q


def lire(ref, variante=None, habillage=None, dossier="."):
    chemin = trouver(ref, dossier)
    with open(chemin, encoding="utf-8") as q:
        try:
            f = json.load(q)
        except ValueError as e:
            raise Erreur(f"{chemin} : JSON invalide ({e})") from None
    if variante:
        f = superpose(f, "variantes", variante)
    if habillage:
        f = superpose(f, "habillages", habillage)
    graves = [m[1:].strip() for m in controle(f) if m.startswith("!")]
    if graves:
        raise Erreur(f"{chemin} : " + " ; ".join(graves))
    return f


# ---------------------------------------------------------------- assemblage
def trace(d):
    """Tracé SVG, ou forme abrégée ["rect", x, y, l, h, rayon], ["cercle", x, y, r], ["poly", [[x, y]…], rayon]."""
    if isinstance(d, list):
        if d and isinstance(d[0], list):
            return "".join(map(trace, d))
        if not d or d[0] not in FORMES:
            raise Erreur(f"Forme inconnue : {d!r}. Formes : {', '.join(FORMES)}")
        return FORMES[d[0]](*d[1:])
    if re.search("[a-y]", d):
        raise Erreur(f"Tracé en minuscules refusé (M L H V C S Q Z seulement) : {d[:60]}")
    return d


def _transforme(op, g, ech):
    k, *a = op
    c = k.lstrip("+")
    if c in ("p", "l", "n", "t", "s", "e"):
        a[0] = geo.bouge(trace(a[0]), g)
        if c == "t":
            a[1] = a[1] * ech
        if isinstance(a[-1], dict):
            a[-1] = {q: geo.bouge(trace(v), g) if q in ("l", "+l") else v for q, v in a[-1].items()}
    elif c == "v":
        a[0], a[1] = [g(*p) for p in a[0]], a[1] * ech
    elif c in ("marque", "embleme"):
        a[0], a[1] = g(a[0], a[1])
        i = 3 if c == "marque" else 2
        a[i] = a[i] * ech
    return [k, *a]


def deplier(items, groupes, axe=None):
    """Pièces du catalogue, groupes, symétries et opérations -> liste d'opérations à plat. axe : fonction de symétrie de la vue."""
    for it in items:
        if isinstance(it, list):
            yield _transforme(it, lambda x, y: (x, y), 1)
        elif "groupe" in it:
            if groupes is None or it["groupe"] in groupes:
                yield from deplier(it["ops"], groupes, axe)
        elif "symetrie" in it:
            if not axe:
                raise Erreur("« symetrie » ne sert que dans les vues de face et de dessus")
            for op in list(deplier(it["symetrie"], groupes, axe)):
                yield op
                yield _transforme(op, axe, 1)
        elif "id" in it:
            c = PIECES.get(it["id"])
            if not c:
                pro = difflib.get_close_matches(str(it["id"]), PIECES, 3, .4)
                raise Erreur(f"Pièce inconnue : {it['id']!r}." + (f" Proche : {', '.join(pro)}" if pro else " Voir --index."))
            pose = {k: it.get(k, d) for k, d in (("x", 0), ("y", 0), ("angle", 0), ("miroir", False), ("echelle", 1))}
            r = {k: v for k, v in it.items() if k not in ("id", "note", *pose)}
            for k in r:
                if k not in c["reglages"]:
                    raise Erreur(f"{it['id']} : réglage inconnu « {k} ». Acceptés : {', '.join(c['reglages'])}, x, y, angle, miroir, echelle")
            try:
                ops = c["fn"](**{**{k: copy.deepcopy(v[0]) for k, v in c["reglages"].items()}, **r})
            except (ValueError, TypeError, ZeroDivisionError) as e:
                raise Erreur(f"{it['id']} : {e}") from None
            a = -math.radians(pose["angle"] + (it.get("site") or 0))
            m, e = (-1 if pose["miroir"] else 1), pose["echelle"]
            ca, sa = math.cos(a), math.sin(a)
            g = lambda x, y, p=pose: (p["x"] + (x * ca - y * sa) * e * m, p["y"] + (x * sa + y * ca) * e)
            for op in ops:
                yield _transforme(op, g, e)
        else:
            raise Erreur(f"Élément de « pieces » incompris : {str(it)[:80]}. Attendu : une opération [..], {{\"id\": …}} ou {{\"groupe\": …, \"ops\": […]}}")


def groupes_definis(items):
    out = []
    for it in items:
        if isinstance(it, dict) and "groupe" in it:
            out += [it["groupe"], *groupes_definis(it["ops"])]
    return out


def armes(f):
    """Armes des groupes affichés, dans l'ordre de la fiche."""
    return [a for a in f.get("armes") or [] if not a.get("groupe") or a["groupe"] in (f.get("groupes") or [])]


def reprises(items, profil, groupes):
    """Remplace {"du_profil": ["train.chenille", …]} par les pièces du profil dont l'ID commence ainsi."""
    def plates(l):
        for i in l:
            if isinstance(i, dict) and "groupe" in i:
                if groupes is None or i["groupe"] in groupes:
                    yield from plates(i["ops"])
            elif isinstance(i, dict) and "id" in i:
                yield i
    out = []
    for i in items:
        if isinstance(i, dict) and "du_profil" in i:
            pris = [p for p in plates(profil) if p["id"].startswith(tuple(i["du_profil"]))]
            if not pris:
                raise Erreur(f"du_profil : aucune pièce du profil ne commence par {', '.join(i['du_profil'])}")
            out += pris
        else:
            out.append(i)
    return out


def operations(f, tout=False, vue="profil"):
    g = None if tout else (f.get("groupes") or [])
    axe = {"face": lambda x, y: (-x, y), "dessus": lambda x, y: (x, -y)}.get(vue)
    return list(deplier(reprises(f[vue]["pieces"], f["profil"]["pieces"], g), g, axe))


def etendue(ops):
    """(x0, x1, y0, y1) ; les antennes et traits fins ne comptent pas."""
    X, Y = [], []
    for k, *a in ops:
        if k in ("p", "t"):
            m = a[1] / 2 if k == "t" else 0
            for x, y in points(a[0]):
                X += [x - m, x + m]
                Y += [y - m, y + m]
    return (min(X), max(X), min(Y), max(Y)) if X else (-400, 1100, -400, 300)      # marquages seuls


# ---------------------------------------------------------------- contrôle
def controle(f):
    """Messages ; ceux qui commencent par « ! » empêchent le dessin."""
    m = [f"! clé obligatoire absente : {k}" for k in ("id", "nom", "famille", "longueur", "hauteur", "profil") if not f.get(k)]
    if not m and not (isinstance(f["profil"], dict) and f["profil"].get("pieces")):
        m.append("! profil.pieces absent ou vide")
    if m:
        return m
    if f["famille"] not in FAMILLES:
        m.append(f"! famille inconnue : {f['famille']!r}. Familles : {', '.join(FAMILLES)}")
    m += [f"clé ignorée : {k} (acceptées : {', '.join(CLES)})" for k in f if k not in CLES and not k.startswith("_")]
    try:
        toutes, ops = operations(f, True), operations(f)
    except (Erreur, ValueError) as e:
        return m + [f"! {e}"]
    for v in ("face", "dessus"):
        if f.get(v):
            try:
                toutes += operations(f, True, v)
                b = etendue(operations(f, vue=v))
            except (Erreur, ValueError, KeyError) as e:
                return m + [f"! vue de {v} : {e}"]
            mesures = [("largeur", b[1] - b[0]), ("hauteur", -b[2])] if v == "face" else [("largeur", b[3] - b[2]), ("longueur", b[1] - b[0])]
            m += [f"vue de {v} : {n} dessinée {d:.0f} mm, la fiche annonce {f.get(n)}" for n, d in mesures if abs(d - (f.get(n) or 0)) > (f.get(n) or 0) * .03 + 25]
    if f.get("coupe"):
        try:
            toutes += operations(f, True, "coupe")
        except (Erreur, ValueError, KeyError) as e:
            return m + [f"! coupe : {e}"]
        m += [f"! coupe : repère {i + 1} : [x, y, texte, système, haut ou bas] attendu, système parmi {', '.join(SYSTEMES)}" for i, r in enumerate(f["coupe"].get("reperes") or []) if len(r) != 5 or r[3] not in SYSTEMES or r[4] not in ("haut", "bas")]
    for i, op in enumerate(toutes):
        k = str(op[0]).lstrip("+")
        if k not in OPS:
            m.append(f"! opération inconnue {op[0]!r}. Opérations : {', '.join(OPS)}")
        elif len(op) < OPS[k]:
            m.append(f"! opération {i + 1} : « {op[0]} » attend au moins {OPS[k] - 1} valeur(s)")
    if any(x.startswith("!") for x in m):
        return m
    connus = set(groupes_definis(f["profil"]["pieces"]))
    for ou, l in [("groupes", f.get("groupes") or [])] + [(f"variante « {n} »", v.get("groupes") or []) for n, v in (f.get("variantes") or {}).items()]:
        if set(l) - connus:
            m.append(f"! {ou} : groupe(s) absent(s) des pièces : {', '.join(sorted(set(l) - connus))}")
    for i, a in enumerate(f.get("armes") or []):
        if not a.get("nom") or not isinstance(a.get("calibre"), (int, float)) or a["calibre"] <= 0:
            m.append(f"! arme {i + 1} : « nom » et « calibre » (en mm, supérieur à 0) obligatoires")
        if a.get("groupe") and a["groupe"] not in connus:
            m.append(f"! arme {i + 1} : groupe absent des pièces : {a['groupe']}")
        m += [f"arme {i + 1} : clé ignorée : {k}" for k in a if k not in ("nom", "calibre", "nombre", "place", "munition", "reperes", "groupe")]
    x0, x1, y0, y1 = etendue(ops)
    if abs(x1 - x0 - f["longueur"]) > f["longueur"] * .02 + 20:
        m.append(f"longueur : le dessin fait {x1 - x0:.0f} mm, la fiche annonce {f['longueur']}")
    if abs(-y0 - f["hauteur"]) > f["hauteur"] * .03 + 20:
        m.append(f"hauteur : le dessin fait {-y0:.0f} mm, la fiche annonce {f['hauteur']}")
    if abs(y1) > 25:
        m.append(f"sol : le point le plus bas est à {-y1:.0f} mm du sol, il devrait être à 0")
    return m


# ---------------------------------------------------------------- dessin
class Dessin:
    """Exécute les opérations. « + » : seulement en grande vue. px = pixels par millimètre à l'écran."""
    def __init__(self, ctx, f, detail, px, noir=False, vue="profil"):
        self.ctx, self.f, self.det, self.noir, self.px, self.nom = ctx, f, detail, noir, px, ctx.uid()
        self.cerne, self.trait, self.fil = (v / px for v in ((7.5, 2.1, 1.15) if detail else (4.4, 1.25, .8)))
        self.vue, self.ops = vue, operations(f, vue=vue)
        self.boite = etendue(self.ops)
        self.pal = {**NOMS, **TONS, **{k: resoudre(v) for k, v in (f.get("couleurs") or {}).items()}}
        self.fond = self.s = ""

    def _base(self, v, n=0):
        """Couleur unie représentative."""
        v = resoudre(v)
        if n > 8:
            raise Erreur(f"Couleur définie par elle-même : {v!r}")
        if isinstance(v, list) and v[0] == "ton":
            return self.ctx.ton(self._base(v[1], n + 1), v[2])
        if isinstance(v, dict):
            return self._base(v["camo"][0], n + 1) if "camo" in v else self.ctx.plat(v)
        return self._base(self.pal[v], n + 1) if v in self.pal else self.ctx.c(v)

    def coul(self, v):
        v = resoudre(v)
        for _ in range(8):
            if isinstance(v, str) and v in self.pal:
                v = resoudre(self.pal[v])
        if isinstance(v, list) and v[0] == "ton" and self.vue != "coupe":      # nuance d'un camouflage : chaque couleur est nuancée
            m = resoudre(v[1])
            for _ in range(8):
                if isinstance(m, str) and m in self.pal:
                    m = resoudre(self.pal[m])
            if isinstance(m, dict) and "camo" in m:
                v = {**m, "camo": [["ton", q, v[2]] for q in m["camo"]]}
        if isinstance(v, dict) and "camo" in v:
            cle = ("veh", self.nom, json.dumps(v, sort_keys=True))
            if cle not in self.ctx.cache:
                i, (x0, x1, y0, y1) = self.ctx.uid(), self.boite
                self.ctx.defs.append(motif(i, [self._base(c) for c in v["camo"]], {**v, "_x": x0 - 50, "_y": y0 - 50}, x1 - x0 + 100, y1 - y0 + 100))
                self.ctx.cache[cle] = f"url(#{i})"
            return self.ctx.cache[cle]
        return self._base(v)

    def _relief(self, d, col):
        """Biseau : liseré clair en haut, ombre en bas, valable aussi sur un camouflage."""
        Y = [y for _, y in points(d)]
        ep = max(Y) - min(Y)
        haut, bas = min(2.6 / self.px, ep * .12), min(6 / self.px, ep * .2)
        c, i, q = self.ctx, self.ctx.uid(), self.coul(col)
        clip = lambda n, dy: f'<clipPath id="{i}{n}"><path d="{d}" clip-rule="evenodd" transform="translate(0 {dy:.1f})"/></clipPath>'
        c.defs.append(clip("a", 0) + clip("b", haut) + clip("c", -bas))
        pl = f'<path d="{d}" fill="{q}" fill-rule="evenodd"/>'
        voile = lambda t, o: f'<path d="{d}" fill="{t}" fill-opacity="{o}" fill-rule="evenodd"/>'
        fond = G(pl, "", f'clip-path="url(#{i}c)"')
        ombre = G(pl + voile("#000", .27) + fond, "", f'clip-path="url(#{i}b)"')
        return G(pl + voile("#fff", .24) + ombre, "", f'clip-path="url(#{i}a)"')

    def joue(self):
        for op in self.ops:
            if op[0][0] != "+" or self.det:
                self._op(op[0].lstrip("+"), *op[1:])
        return self

    def _op(self, k, *a):
        a, x = list(a), 'fill-rule="evenodd"'
        o = a.pop() if isinstance(a[-1], dict) and k == "p" and len(a) > 2 else {}
        val = lambda i, d: a[i] if len(a) > i else d
        if k == "p":                    # pièce pleine : tracé, couleur, {"l": lignes, "+l": lignes fines}
            self.fond += L(a[0], self.cerne)
            self.s += (self._relief(a[0], a[1]) if self.det else P(a[0], self.coul(a[1]), 0, x=x)) + L(a[0], self.trait)
            if o.get("l"):
                self.s += L(o["l"], self.fil)
            if o.get("+l") and self.det:
                self.s += L(o["+l"], self.fil * .85)
        elif k == "l":                  # trait : tracé, épaisseur (0 = fil), couleur
            self.s += L(a[0], val(1, 0) or self.fil, self.coul(val(2, NOIR)))
        elif k == "n":                  # creux ou aplat posé
            self.s += P(a[0], self.coul(a[1]), self.fil * (1 if self.det else .6), x=x)
        elif k in "se":                 # voile d'ombre ou d'éclairage : tracé, force 0 à 1
            self.s += "" if self.noir else f'<path d="{a[0]}" fill="{"#000" if k == "s" else "#fff"}" fill-opacity="{val(1, .2)}"/>'
        elif k == "t":                  # tube : tracé, diamètre, couleur
            self.fond += L(a[0], a[1] + self.cerne)
            self.s += L(a[0], a[1] + self.trait) + L(a[0], max(a[1] - self.trait, a[1] * .3), self.coul(a[2]))
            if self.det and a[1] * self.px > 5:
                self.s += L(a[0], a[1] * .2, self.ctx.ton(self._base(a[2]), 1.3))
        elif k == "v":                  # vis : points, rayon, couleur
            for u, v in a[0]:
                self.s += O(u, v, a[1], self.coul(val(2, "clair")), self.fil)
        elif k == "marque":             # x, y, texte, hauteur, couleur
            self.s += f'<text x="{a[0]:.0f}" y="{a[1]:.0f}" font-size="{a[3] * 1.38:.0f}" class="t" text-anchor="middle" fill="{self.coul(val(4, "marquage"))}">{escape(str(a[2]))}</text>'
        elif k == "embleme":            # x, y, rayon, emblème, couleur
            e = {"type": a[3]} if isinstance(a[3], str) else dict(a[3])
            self.s += emblem(self.ctx, {**e, "couleur": self._base(val(4, "marquage"))}, a[0], a[1], a[2])

    def svg(self):
        z = self.fond + self.s
        return re.sub(r'(fill|stroke)="(?!none|evenodd)[^"]*"', rf'\1="{NOIR}"', z) if self.noir else z
