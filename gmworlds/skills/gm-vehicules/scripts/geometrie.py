"""Tracés en millimètres : formes simples, transformations, ceinture de chenille."""
import math
import re


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if abs(v) > .04 else "0"


def poly(pts, ferme=True):
    return "M" + "L".join(f"{f(x)},{f(y)}" for x, y in pts) + ("Z" if ferme else "")


def rect(x, y, w, h, r=0):
    """Rectangle, x,y = coin haut gauche ; r = rayon des angles."""
    return arrondi([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], r)


def arrondi(pts, r=0):
    """Polygone aux angles adoucis."""
    if not r:
        return poly(pts)
    d, n = "", len(pts)
    for i, (x, y) in enumerate(pts):
        s = []
        for a, b in (pts[i - 1], pts[(i + 1) % n]):
            q = math.hypot(a - x, b - y) or 1
            k = min(r, q / 2) / q
            s.append((x + (a - x) * k, y + (b - y) * k))
        d += f"{'L' if d else 'M'}{f(s[0][0])},{f(s[0][1])}Q{f(x)},{f(y)} {f(s[1][0])},{f(s[1][1])}"
    return d + "Z"


def cercle(cx, cy, r):
    k = r * .5523
    p = [(cx + r, cy), (cx + r, cy + k), (cx + k, cy + r), (cx, cy + r), (cx - k, cy + r), (cx - r, cy + k), (cx - r, cy),
         (cx - r, cy - k), (cx - k, cy - r), (cx, cy - r), (cx + k, cy - r), (cx + r, cy - k), (cx + r, cy)]
    p = [f"{f(x)},{f(y)}" for x, y in p]
    return "M" + p[0] + "".join("C" + " ".join(p[i:i + 3]) for i in range(1, 13, 3)) + "Z"


def anneau(cx, cy, r, q):
    return cercle(cx, cy, r) + cercle(cx, cy, q)


def secteur(cx, cy, r0, r1, a0, a1, n=6):
    """Portion d'anneau entre deux angles (degrés)."""
    a = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return poly([(cx + r1 * math.cos(t), cy + r1 * math.sin(t)) for t in a] + [(cx + r0 * math.cos(t), cy + r0 * math.sin(t)) for t in a[::-1]])


def couronne(cx, cy, r, n, rayon, a0=0):
    """Centres de n trous ou boulons sur un cercle."""
    return [(cx + r * math.cos(a0 + i * math.tau / n), cy + r * math.sin(a0 + i * math.tau / n)) for i in range(n)]


def dentee(cx, cy, r, h, n):
    """Roue dentée : n dents de hauteur h au-delà du rayon r."""
    p = []
    for i in range(n):
        for q, k in ((-.30, 0), (-.13, h), (.13, h), (.30, 0)):
            a = (i + q) * math.tau / n
            p.append((cx + (r + k) * math.cos(a), cy + (r + k) * math.sin(a)))
    return poly(p)


def bouge(d, g):
    """Applique g(x, y) à un tracé absolu M L H V C S Q Z."""
    out, x, y = "", 0.0, 0.0
    for c, a in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        v = [float(n) for n in re.findall(r"-?(?:\d+\.?\d*|\.\d+)", a)]
        if c in "Zz":
            out += "Z"
            continue
        if c == "H":
            v, c = [q for t in v for q in (t, y)], "L"
        elif c == "V":
            v, c = [q for t in v for q in (x, t)], "L"
        elif c not in "MLCSQ":
            raise ValueError(f"commande SVG « {c} » refusée : utiliser M L H V C S Q Z en majuscules")
        p = []
        for i in range(0, len(v) - 1, 2):
            x, y = v[i], v[i + 1]
            u, w = g(x, y)
            p.append(f"{f(u)},{f(w)}")
        out += c + " ".join(p)
    return out


# ---------------------------------------------------------------- chenille
def enveloppe(cercles):
    """Enveloppe convexe d'une suite de roues (x, y, r), points serrés, sens horaire à l'écran."""
    p = sorted({(round(x + r * math.cos(a * math.tau / 180), 2), round(y + r * math.sin(a * math.tau / 180), 2)) for x, y, r in cercles for a in range(180)})

    def demi(q):
        h = []
        for c in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (c[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (c[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(c)
        return h[:-1]
    return demi(p) + demi(p[::-1])


class Ceinture:
    """Courbe fermée parcourue par la longueur, avec sa normale vers l'extérieur."""
    def __init__(self, pts, appuis=(), fleche=0):
        q = []
        for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
            n = max(1, int(math.hypot(c - a, d - b) / 20))
            q += [(a + (c - a) * i / n, b + (d - b) * i / n) for i in range(n)]
        if fleche and len(appuis) > 1:            # brin supérieur détendu entre deux appuis
            ap, milieu = sorted(appuis), (min(y for _, y in q) + max(y for _, y in q)) / 2
            for i, (x, y) in enumerate(q):
                if y < milieu:
                    for u, v in zip(ap, ap[1:]):
                        if u < x < v:
                            t = (x - u) / (v - u)
                            q[i] = (x, y + fleche * 4 * t * (1 - t) * min(1, (v - u) / 1500))
        self.p, self.s = q + q[:1], [0]
        for (a, b), (c, d) in zip(self.p, self.p[1:]):
            self.s.append(self.s[-1] + math.hypot(c - a, d - b))
        self.long = self.s[-1]
        cx, cy = sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q)
        aire = sum(a * d - c * b for (a, b), (c, d) in zip(self.p, self.p[1:]))
        self.sens = 1 if aire > 0 else -1

    def _pt(self, s):
        s %= self.long
        lo, hi = 0, len(self.s) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            lo, hi = (m, hi) if self.s[m] <= s else (lo, m)
        t = (s - self.s[lo]) / ((self.s[hi] - self.s[lo]) or 1)
        (a, b), (c, d) = self.p[lo], self.p[hi]
        return a + (c - a) * t, b + (d - b) * t

    def pt(self, s, h=0):
        """Point à la distance s, décalé de h vers l'extérieur."""
        x, y = self._pt(s)
        (a, b), (c, d) = self._pt(s - 25), self._pt(s + 25)
        q = math.hypot(c - a, d - b) or 1
        return x + (d - b) / q * h * self.sens, y - (c - a) / q * h * self.sens
