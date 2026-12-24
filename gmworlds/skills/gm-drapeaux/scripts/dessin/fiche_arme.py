"""Arme décrite dans une fiche JSON, cotée en millimètres réels : un seul dessin, trois rendus
(détaillé, silhouette, version simplifiée portée par un soldat). Partagé par gm-armurerie et gm-planche-uniformes."""
import json
import os
import re
from xml.sax.saxutils import escape

from .base import NOIR, NOMS, Erreur, G, L, O, P

MM = .545          # unités « soldat » par millimètre (un soldat de 1,78 m = 970 unités)
TONS = {"metal": "#535a60", "poly": "#363a3d", "clair": "#747a84", "noyer": "#7d4726", "sombre": "#24282b"}
PORTS = ("longue", "assaut", "poing", "blanche", "outil", "hast")
OPS = {"p": 3, "l": 2, "n": 2, "h": 3, "t": 4, "v": 2, "bois": 3, "marque": 5}      # taille minimale de chaque opération
CLES = ("id nom type epoque port longueur baionnette hauteur prises lame couleurs groupes pieces annotations loupe loupe_titre specs texte "
        "porteur nation habillages notes").split()


# ---------------------------------------------------------------- lecture
def bibliotheques():
    """Dossiers concepts/armes du skill lore-perso, du plus sûr au plus lointain."""
    vus = [os.environ.get("ARMES_CONCEPTS")]
    ici = os.path.abspath(__file__)
    for _ in range(8):
        ici = os.path.dirname(ici)
        vus.append(os.path.join(ici, "lore-perso", "skills", "lore-perso", "concepts", "armes"))
    for racine in ("~/.claude/plugins", "~/.claude/skills"):
        for d, sous, _ in os.walk(os.path.expanduser(racine)):
            sous[:] = [s for s in sous if s not in ("node_modules", ".git", "__pycache__")]
            if os.path.basename(d) == "concepts" and "lore-perso" in d:
                vus.append(os.path.join(d, "armes"))
                sous[:] = []
    return [v for i, v in enumerate(vus) if v and os.path.isdir(v) and v not in vus[:i]]


def trouver(ref, dossier="."):
    """Chemin d'une fiche : fichier, dossier contenant arme.json, ou nom d'un concept de lore-perso."""
    for base in (dossier, "."):
        for c in (os.path.join(base, ref), os.path.join(base, ref + ".json"), os.path.join(base, ref, "arme.json")):
            if os.path.isfile(c):
                return c
    libs = bibliotheques()
    for b in libs:
        c = os.path.join(b, ref, "arme.json")
        if os.path.isfile(c):
            return c
    dispo = sorted({n for b in libs for n in os.listdir(b) if os.path.isfile(os.path.join(b, n, "arme.json"))})
    raise Erreur(f"Fiche d'arme introuvable : {ref!r}. " + (f"Concepts disponibles : {', '.join(dispo)}." if dispo else "Aucun dossier lore-perso/concepts/armes trouvé : donner le chemin du fichier."))


def lire(ref, dossier=".", habillage=None):
    """Charge une fiche ; un habillage (nom, nation, texte, couleurs, porteur…) se superpose sans modifier le modèle."""
    chemin = trouver(ref, dossier)
    with open(chemin, encoding="utf-8") as q:
        try:
            f = json.load(q)
        except ValueError as e:
            raise Erreur(f"{chemin} : JSON invalide ({e})") from None
    if habillage:
        h = habillage if isinstance(habillage, dict) else (f.get("habillages") or {}).get(habillage)
        if h is None:
            raise Erreur(f"Habillage inconnu : {habillage!r}. Définis : {', '.join(f.get('habillages') or {}) or 'aucun'}")
        for interdit in ("pieces", "longueur", "port"):
            if interdit in h:
                raise Erreur(f"Un habillage ne change pas « {interdit} » : créer une autre fiche.")
        f = {**f, **h, "couleurs": {**(f.get("couleurs") or {}), **(h.get("couleurs") or {})}}
    f["_chemin"] = chemin
    erreurs = [m for m in controle(f) if m.startswith("!")]
    if erreurs:
        raise Erreur(f"{chemin} : " + " ; ".join(e[1:].strip() for e in erreurs))
    return f


def noms_groupes(f):
    return [o["groupe"] for o in f["pieces"] if isinstance(o, dict)]


def plat(ops, groupes=None):
    """Opérations à plat ; groupes = None pour tout prendre."""
    for op in ops:
        if isinstance(op, dict):
            if groupes is None or op["groupe"] in groupes:
                yield from plat(op["ops"], groupes)
        else:
            yield op


def points(d):
    """Points d'un tracé SVG en commandes absolues M L H V C S Q Z (les autres sont ignorées)."""
    x = y = 0.0
    for c, a in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        v = [float(n) for n in re.findall(r"-?(?:\d+\.?\d*|\.\d+)", a)]
        if c == "H":
            for x in v:
                yield x, y
        elif c == "V":
            for y in v:
                yield x, y
        elif c in "MLCSQ":
            for i in range(0, len(v) - 1, 2):
                x, y = v[i], v[i + 1]
                yield x, y


def etendue(f, groupes=()):
    """(x0, x1, y0, y1) des pièces et des tubes, en millimètres."""
    X, Y = [], []
    for k, *a in plat(f["pieces"], groupes):
        if k.lstrip("+") not in ("p", "t"):
            continue
        n, dx, dy = (a[-1].get("r") if isinstance(a[-1], dict) else None) or (1, 0, 0)
        m = a[1] / 2 if k.lstrip("+") == "t" else 0
        for x, y in points(a[0]):
            for i in (0, n - 1):
                X += [x + i * dx - m, x + i * dx + m]
                Y += [y + i * dy - m, y + i * dy + m]
    return min(X), max(X), min(Y), max(Y)


def controle(f):
    """Messages de contrôle ; ceux qui commencent par « ! » empêchent le dessin."""
    m = [f"! clé obligatoire absente : {k}" for k in ("id", "nom", "port", "longueur", "pieces") if not f.get(k)]
    if m:
        return m
    if f["port"] not in PORTS:
        m.append(f"! port inconnu : {f['port']!r}. Ports : {', '.join(PORTS)}")
    for k in f:
        if k not in CLES and not k.startswith("_"):
            m.append(f"clé ignorée : {k} (acceptées : {', '.join(CLES)})")
    for i, op in enumerate(plat(f["pieces"])):
        k = str(op[0]).lstrip("+") if op else ""
        if k not in OPS:
            m.append(f"! pièce {i + 1} : opération inconnue {op[0] if op else op!r}. Opérations : {', '.join(OPS)}")
        elif len(op) < OPS[k]:
            m.append(f"! pièce {i + 1} : « {op[0]} » attend au moins {OPS[k] - 1} valeur(s)")
        elif k in ("p", "t", "n", "l", "h", "bois") and k in "pt" and re.search("[a-z]", op[1]):
            m.append(f"pièce {i + 1} : tracé en commandes relatives (minuscules), dimensions non contrôlées")
    if any(x.startswith("!") for x in m):
        return m
    inconnus = set(f.get("groupes") or []) - set(noms_groupes(f))
    if inconnus:
        m.append(f"! groupe(s) demandé(s) mais absent(s) des pièces : {', '.join(sorted(inconnus))}")
    x0, x1, _, _ = etendue(f)
    if x0 < -8 or abs(x1 - f["longueur"]) > 12:
        m.append(f"dimensions : le dessin va de {x0:.0f} à {x1:.0f} mm pour une longueur annoncée de {f['longueur']} mm")
    if f["port"] in ("longue", "assaut") and len(f.get("prises") or ()) != 4:
        m.append("! prises : [x poignée, y poignée, x fût, y fût] obligatoire pour une arme longue ou d'assaut")
    if f["port"] == "blanche" and not f.get("lame"):
        m.append("lame absente : pas de fourreau possible (lame : {trace, garde})")
    if not any(str(o[0]).startswith("+") for o in plat(f["pieces"])):
        m.append("aucun détail marqué « + » : la version du soldat sera aussi chargée que la grande vue")
    return m


# ---------------------------------------------------------------- dessin
class Dessin:
    """Exécute les pièces d'une fiche. Une opération préfixée « + » n'existe que dans la vue détaillée.
    px = pixels par millimètre à l'affichage : les traits gardent la même épaisseur à l'écran."""
    def __init__(self, ctx, f, detail, px=1, noir=False, couleurs=None):
        self.ctx, self.f, self.det, self.noir = ctx, f, detail, noir
        self.cerne, self.trait, self.fil = (v / px for v in ((8, 2.3, 1.35) if detail else (4.6, 1.5, 1.05)))
        self.fond = self.s = ""
        # palette propre à l'arme : la fiche ne dépend ni de la planche ni d'une autre arme
        self.pal = {**NOMS, **TONS, **(f.get("couleurs") or {}), **{k: ctx.c(v) for k, v in (couleurs or {}).items()}}

    def _rep(self, svg, r):
        return "".join(G(svg, f"translate({i * r[1]} {i * r[2]})") for i in range(r[0])) if r else svg

    def _relief(self, d, col):
        """Biseau automatique sur la forme exacte de la pièce : liseré clair en haut, ombre en bas."""
        c, i, haut, bas = self.ctx, self.ctx.uid(), 2.2, 4
        c.defs.append(f'<clipPath id="{i}"><path d="{d}" clip-rule="evenodd"/></clipPath>'
                      f'<clipPath id="{i}b"><path d="{d}" clip-rule="evenodd" transform="translate(0 {-bas})"/></clipPath>')
        t = lambda q, dy: f'<path d="{d}" fill="{q}" fill-rule="evenodd" transform="translate(0 {dy})"/>'
        return G(t(c.ton(col, 1.17), 0) + t(c.ton(col, .74), haut) + G(t(c.c(col), haut), "", f'clip-path="url(#{i}b)"'), "", f'clip-path="url(#{i})"')

    def joue(self, groupes=()):
        garde, self.ctx.pal = self.ctx.pal, self.pal
        try:
            for op in plat(self.f["pieces"], groupes):
                self._op(*op)
        finally:
            self.ctx.pal = garde
        return self

    def _op(self, k, *a):
        if k[0] == "+":
            if not self.det:
                return
            k = k[1:]
        o = a.pop() if isinstance((a := list(a))[-1], dict) else {}
        c, r, x = self.ctx, o.get("r"), 'fill-rule="evenodd"'
        val = lambda i, defaut: a[i] if len(a) > i else defaut
        if k == "p":                    # pièce : tracé, couleur ; un second contour dans le tracé la perce
            self.fond += self._rep(L(a[0], self.cerne), r)
            s = (self._relief(a[0], a[1]) if self.det else P(a[0], c.c(a[1]), 0, x=x)) + L(a[0], self.trait)
            if o.get("l"):
                s += L(o["l"], self.fil)
            if o.get("+l") and self.det:
                s += L(o["+l"], self.fil * .85)
            self.s += self._rep(s, r)
        elif k == "l":                  # trait : tracé, épaisseur (0 = fil), couleur
            self.s += self._rep(L(a[0], val(1, 0) or self.fil, c.c(val(2, NOIR))), r)
        elif k == "n":                  # creux ou aplat posé sur une pièce
            self.s += self._rep(P(a[0], c.c(val(1, "sombre")), self.fil * (1 if self.det else .6), x=x), r)
        elif k == "h":                  # partie lumineuse : tracé, couleur, cœur clair
            self.s += self._rep(P(a[0], c.c(a[1]), self.fil) + (L(a[2], self.trait * 1.3, c.ton(a[1], 1.65)) if len(a) > 2 else ""), r)
        elif k == "t":                  # tube : tracé, diamètre, couleur
            self.fond += self._rep(L(a[0], a[1] + self.cerne), r)
            self.s += self._rep(L(a[0], a[1] + self.trait) + L(a[0], a[1] - self.trait, c.c(a[2]))
                                + (L(a[0], max(.8, a[1] * .22), c.ton(a[2], 1.3)) if self.det else ""), r)
        elif k == "v":                  # vis : points, rayon, couleur
            q = val(1, 5)
            for u, v in a[0]:
                self.s += O(u, v, q, c.c(val(2, "clair")), self.fil)
                if self.det:
                    self.s += L(f"M{u - q * .6:.1f},{v + q * .35:.1f}L{u + q * .6:.1f},{v - q * .35:.1f}", self.fil)
        elif k == "bois":               # veines : tracé, couleur du bois
            self.s += L(a[0], self.fil, c.ton(a[1], .72))
        elif k == "marque":             # texte gravé : x, y, texte, hauteur, couleur
            self.s += f'<text x="{a[0]}" y="{a[1]}" font-size="{a[3]}" class="t" text-anchor="middle" fill="{c.c(val(4, NOIR))}">{escape(str(a[2]))}</text>'

    def svg(self):
        z = self.fond + self.s
        return re.sub(r'(fill|stroke)="(?!none|evenodd)[^"]*"', rf'\1="{NOIR}"', z) if self.noir else z
