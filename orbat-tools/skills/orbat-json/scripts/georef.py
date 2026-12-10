#!/usr/bin/env python3
"""
georef.py — géoréférencer une carte historique (image) pour placer des unités
sur le fond OSM d'orbat-mapper.app. Méthode : references/georef.md.

    python3 georef.py POINTS.json                      # rapport de qualité du calage
    python3 georef.py POINTS.json --convertir PIX.json # convertit des pixels en [lat, lon]

POINTS.json : {"points": [{"nom": "Pont est, culée sud", "px": [2088, 1998],
                            "ll": [48.464826, 10.284619]}, …]}
PIX.json    : {"Unité A": [1622, 2215], …}  ->  {"Unité A": [lat, lon], …} sur la sortie

Calage = similitude (échelle, rotation, translation ; l'axe y de l'image est
inversé) ajustée aux moindres carrés sur tous les points d'appui, puis
correction locale des résidus par pondération inverse au carré de la distance :
chaque point d'appui tombe exactement sur sa position réelle et les unités
voisines suivent sa correction. Une carte stylisée n'est pas à l'échelle
partout ; c'est cette correction locale qui garde une unité du bon côté d'une
rivière quand les ponts servent de points d'appui.

Bibliothèque : Georef(points) -> .px2ll(x, y), .rapport(), .loo() ;
ll2m / m2ll / distance_m. Bibliothèque standard seule.
"""
import argparse
import json
import math
import sys

R_TERRE = 6371008.8


def distance_m(a, b):
    """Distance (m) entre deux (lat, lon), formule de haversine."""
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_TERRE * math.asin(math.sqrt(h))


class Georef:
    """points : [((px, py), (lat, lon)), …] ou [{"px": [x, y], "ll": [lat, lon], "nom": …}]."""

    def __init__(self, points, puissance=2):
        pts = []
        for p in points:
            if isinstance(p, dict):
                pts.append((tuple(p["px"]), tuple(p["ll"]), p.get("nom", "")))
            else:
                pts.append((tuple(p[0]), tuple(p[1]), p[2] if len(p) > 2 else ""))
        if len(pts) < 2:
            raise ValueError("au moins deux points d'appui")
        self.points = pts
        self.puissance = puissance
        lat0 = sum(ll[0] for _, ll, _ in pts) / len(pts)
        lon0 = sum(ll[1] for _, ll, _ in pts) / len(pts)
        self.lat0, self.lon0 = lat0, lon0
        self.kx = R_TERRE * math.pi / 180 * math.cos(math.radians(lat0))
        self.ky = R_TERRE * math.pi / 180
        self.a, self.b, self.tx, self.ty = self._fit(pts)
        self.res = []
        for (px, py), ll, _ in pts:
            X, Y = self.ll2m(*ll)
            x, y = self._sim(px, py)
            self.res.append((px, py, X - x, Y - y))

    # --- repère métrique local -------------------------------------------------
    def ll2m(self, lat, lon):
        return ((lon - self.lon0) * self.kx, (lat - self.lat0) * self.ky)

    def m2ll(self, x, y):
        return (self.lat0 + y / self.ky, self.lon0 + x / self.kx)

    # --- similitude ------------------------------------------------------------
    def _fit(self, pts):
        """X + iY = c·(u + iv) + t, v = -py ; c = a + ib par moindres carrés."""
        us = [px for (px, _), _, _ in pts]
        vs = [-py for (_, py), _, _ in pts]
        XY = [self.ll2m(*ll) for _, ll, _ in pts]
        mu, mv = sum(us) / len(us), sum(vs) / len(vs)
        mX, mY = sum(x for x, _ in XY) / len(XY), sum(y for _, y in XY) / len(XY)
        S = num_a = num_b = 0.0
        for u, v, (X, Y) in zip(us, vs, XY):
            u, v, X, Y = u - mu, v - mv, X - mX, Y - mY
            S += u * u + v * v
            num_a += u * X + v * Y
            num_b += u * Y - v * X
        if S == 0:
            raise ValueError("points d'appui confondus sur l'image")
        a, b = num_a / S, num_b / S
        return a, b, mX - (a * mu - b * mv), mY - (b * mu + a * mv)

    def _sim(self, px, py):
        u, v = px, -py
        return self.a * u - self.b * v + self.tx, self.b * u + self.a * v + self.ty

    @property
    def echelle(self):
        """Mètres par pixel de la similitude."""
        return math.hypot(self.a, self.b)

    @property
    def rotation(self):
        """Rotation de la carte (degrés, sens trigonométrique)."""
        return math.degrees(math.atan2(self.b, self.a))

    def px2ll(self, px, py, corriger=True):
        """Pixel de l'image -> (lat, lon), avec correction locale des résidus."""
        x, y = self._sim(px, py)
        if not corriger:
            return self.m2ll(x, y)
        w = dx = dy = 0.0
        for qx, qy, rx, ry in self.res:
            d2 = (px - qx) ** 2 + (py - qy) ** 2
            if d2 < 1e-9:
                return self.m2ll(x + rx, y + ry)
            k = 1.0 / d2 ** (self.puissance / 2)
            w += k
            dx += k * rx
            dy += k * ry
        return self.m2ll(x + dx / w, y + dy / w)

    # --- qualité ----------------------------------------------------------------
    def residus(self):
        """[(nom, écart en m de la similitude seule)] : ce que la carte a de déformé."""
        return [(nom, distance_m(self.px2ll(*px, corriger=False), ll)) for px, ll, nom in self.points]

    def loo(self):
        """Validation croisée : chaque point retiré puis prédit par les autres -> [(nom, m)]."""
        if len(self.points) < 3:
            return []
        out = []
        for i, (px, ll, nom) in enumerate(self.points):
            g = Georef([(p[0], p[1], p[2]) for j, p in enumerate(self.points) if j != i], self.puissance)
            out.append((nom, distance_m(g.px2ll(*px), ll)))
        return out

    def alignement(self):
        """Rapport des axes de dispersion des points (0 = alignés, 1 = bien répartis)."""
        us = [px for (px, _), _, _ in self.points]
        vs = [py for (_, py), _, _ in self.points]
        mu, mv = sum(us) / len(us), sum(vs) / len(vs)
        sxx = sum((u - mu) ** 2 for u in us)
        syy = sum((v - mv) ** 2 for v in vs)
        sxy = sum((u - mu) * (v - mv) for u, v in zip(us, vs))
        tr, det = sxx + syy, sxx * syy - sxy * sxy
        disc = math.sqrt(max(tr * tr / 4 - det, 0))
        l1, l2 = tr / 2 + disc, tr / 2 - disc
        return math.sqrt(max(l2, 0) / l1) if l1 > 0 else 0.0

    def rapport(self):
        lignes = [f"Points d'appui : {len(self.points)}",
                  f"Échelle : {self.echelle:.2f} m/px — rotation : {self.rotation:.1f}°",
                  f"Répartition des points (0 = alignés, 1 = bien répartis) : {self.alignement():.2f}"]
        if self.alignement() < 0.15:
            lignes.append("  ⚠️  points presque alignés : l'écart perpendiculaire à leur ligne n'est pas "
                          "contrôlé — ajouter un point d'appui hors de cet axe (georef.md)")
        lignes.append("Résidus de la similitude seule (déformation de la carte), corrigés localement :")
        for nom, d in self.residus():
            lignes.append(f"  {nom or '?':40s} {d:7.0f} m")
        loo = self.loo()
        if loo:
            lignes.append("Validation croisée (point retiré, prédit par les autres) :")
            for nom, d in loo:
                lignes.append(f"  {nom or '?':40s} {d:7.0f} m")
            lignes.append(f"  → incertitude typique entre points d'appui : {max(d for _, d in loo):.0f} m au pire")
        return "\n".join(lignes)


def main():
    ap = argparse.ArgumentParser(description="Géoréférencement d'une carte historique (similitude + correction locale).")
    ap.add_argument("points", help="JSON des points d'appui {\"points\": [{nom, px, ll}]}")
    ap.add_argument("--convertir", help="JSON {nom: [px, py]} à convertir en {nom: [lat, lon]}")
    ap.add_argument("--sortie", help="fichier de sortie de la conversion (défaut : stdout)")
    args = ap.parse_args()
    with open(args.points, encoding="utf-8") as f:
        g = Georef(json.load(f)["points"])
    print(g.rapport(), file=sys.stderr if args.convertir else sys.stdout)
    if args.convertir:
        with open(args.convertir, encoding="utf-8") as f:
            pix = json.load(f)
        out = {k: [round(c, 6) for c in g.px2ll(*v)] for k, v in pix.items()}
        txt = json.dumps(out, ensure_ascii=False, indent=1)
        if args.sortie:
            with open(args.sortie, "w", encoding="utf-8") as f:
                f.write(txt)
        else:
            print(txt)


if __name__ == "__main__":
    main()
