"""Camouflages : motifs dessinés à l'échelle du véhicule, sans répétition visible."""
import math
import random

from dessin.base import Erreur, lisse

CAMOS = {   # ID : (nom, mots-clés, description)
    "camo.taches.foret": ("Taches trois tons, forêt", "europe ete vert brun noir centre otan", {"camo": ["#5f6b45", "#6b533a", "#2e302b"], "style": "taches"}),
    "camo.taches.automne": ("Taches trois tons, automne", "sable vert brun 1943 1944 ambuscade", {"camo": ["#b59a63", "#5c6b3f", "#7a4a33"], "style": "taches"}),
    "camo.taches.steppe": ("Taches deux tons, steppe", "plaine sable vert", {"camo": ["#6d7247", "#b39c68"], "style": "taches"}),
    "camo.bandes.desert": ("Bandes obliques, désert", "sable afrique pierre", {"camo": ["#c9b080", "#8a6a45"], "style": "bandes"}),
    "camo.bandes.disruptif": ("Grandes bandes brisant la forme", "disruptif europe 1940 vert noir", {"camo": ["#78784f", "#2f3a30"], "style": "bandes"}),
    "camo.eclats.anguleux": ("Éclats anguleux", "geometrique suede suisse foret", {"camo": ["#56643f", "#2f3b2c", "#8a8a5c", "#26282a"], "style": "eclats"}),
    "camo.pixel.tempere": ("Pixels, zone tempérée", "numerique moderne vert", {"camo": ["#6f7752", "#4a5238", "#3a332b"], "style": "pixel"}),
    "camo.pixel.desert": ("Pixels, zone aride", "numerique moderne sable", {"camo": ["#c2ad84", "#a18a61", "#7d6b4e"], "style": "pixel"}),
    "camo.hiver.badigeon": ("Badigeon blanc usé", "neige hiver blanc chaux", {"camo": ["#dfe0da", "#7b8168"], "style": "badigeon"}),
    "camo.hiver.taches": ("Blanc à taches", "neige hiver blanc foret", {"camo": ["#e2e3de", "#5d6654", "#3a3d3a"], "style": "taches", "densite": .55}),
    "camo.peint.1917": ("Aplats cernés de noir", "premiere guerre mondiale 1917 1918 grande guerre ocre vert brun", {"camo": ["#a88b52", "#59693f", "#7b4f35"], "style": "aplats"}),
    "camo.urbain.blocs": ("Blocs gris, ville", "urbain gris berlin rectangle", {"camo": ["#8c8f8f", "#5b5145", "#d3d2cb"], "style": "blocs"}),
}


def resoudre(v):
    if isinstance(v, str) and v.startswith("camo."):
        if v not in CAMOS:
            raise Erreur(f"Camouflage inconnu : {v!r}. ID disponibles : {', '.join(CAMOS)}")
        return CAMOS[v][2]
    return v


def motif(ident, cols, m, W, H):
    """<pattern> de la taille du véhicule : W x H en millimètres, sol à y = 0."""
    r, st, t = random.Random(m.get("graine", 7)), m.get("style", "taches"), m.get("taille", 1)
    dens = m.get("densite", 1)
    s = f'<rect width="{W:.0f}" height="{H:.0f}" fill="{cols[0]}"/>'
    p = lambda d, c, x="": f'<path d="{d}" fill="{c}" {x}/>'

    def tache(cx, cy, R, etire=1.6, n=9):
        a0 = r.uniform(-.5, .5)
        q = []
        for i in range(n):
            a, k = i / n * math.tau, r.uniform(.55, 1.3)
            u, v = math.cos(a) * R * etire * k, math.sin(a) * R * k * .75
            q.append((cx + u * math.cos(a0) - v * math.sin(a0), cy + u * math.sin(a0) + v * math.cos(a0)))
        return lisse(q)

    def semis(pas):
        """Points répartis en quinconce, avec du hasard."""
        out, j = [], 0
        y = -pas / 2
        while y < H + pas:
            x = -pas + (j % 2) * pas / 2
            while x < W + pas:
                out.append((x + r.uniform(-.28, .28) * pas, y + r.uniform(-.28, .28) * pas))
                x += pas
            y += pas * .62
            j += 1
        return out
    if st in ("taches", "aplats"):
        pas = 1150 * t
        for i, (x, y) in enumerate(semis(pas / max(1, len(cols) - 1) ** .4)):
            c = cols[1 + (i * 7 + i // 3) % (len(cols) - 1)]
            R = pas * r.uniform(.26, .4) * dens ** .5
            s += p(tache(x, y, R), c, 'stroke="#1c1c1a" stroke-width="42"' if st == "aplats" else "")
    elif st == "bandes":
        x, i = -H, 0
        while x < W + H:
            l, pente = r.uniform(420, 760) * t, r.uniform(.45, .9) * H
            g = [(x + pente * (1 - k / 5) + r.uniform(-90, 90), H * k / 5) for k in range(6)]
            d = [(u + l * r.uniform(.75, 1.2), v) for u, v in g]
            s += p("M" + "L".join(f"{u:.0f},{v:.0f}" for u, v in g + d[::-1]) + "Z", cols[1 + i % (len(cols) - 1)])
            x += l + r.uniform(600, 950) * t
            i += 1
    elif st == "eclats":
        for i, (x, y) in enumerate(semis(850 * t)):
            n, a0 = r.choice((3, 4, 4, 5)), r.uniform(0, 6.28)
            q = [(x + math.cos(a0 + k * math.tau / n) * 640 * t * r.uniform(.6, 1.25), y + math.sin(a0 + k * math.tau / n) * 460 * t * r.uniform(.6, 1.25)) for k in range(n)]
            s += p("M" + "L".join(f"{u:.0f},{v:.0f}" for u, v in q) + "Z", cols[1 + i % (len(cols) - 1)])
    elif st == "blocs":
        for i, (x, y) in enumerate(semis(900 * t)):
            s += p(f"M{x:.0f},{y:.0f}h{r.uniform(450, 900) * t:.0f}v{r.uniform(350, 750) * t:.0f}h-{r.uniform(450, 900) * t:.0f}Z", cols[1 + i % (len(cols) - 1)])
    elif st == "pixel":
        c = 75 * t
        for i, (x, y) in enumerate(semis(760 * t)):
            d = set()
            for _ in range(46):
                d.add((round((x + r.gauss(0, 260 * t)) / c), round((y + r.gauss(0, 130 * t)) / c)))
            s += p("".join(f"M{a * c:.0f},{b * c:.0f}h{c * 2:.0f}v{c:.0f}h-{c * 2:.0f}z" for a, b in sorted(d)), cols[1 + i % (len(cols) - 1)])
    elif st == "badigeon":       # le blanc s'écaille : traces de la peinture du dessous
        for x, y in semis(640 * t):
            for _ in range(4):
                s += p(tache(x + r.uniform(-300, 300), y + r.uniform(-160, 160), r.uniform(14, 48) * t, r.uniform(1, 2.2), 8), cols[1])
    else:
        raise Erreur(f"Style de camouflage inconnu : {st!r}. Styles : taches, aplats, bandes, eclats, blocs, pixel, badigeon")
    return f'<pattern id="{ident}" width="{W:.0f}" height="{H:.0f}" patternUnits="userSpaceOnUse" x="{m.get("_x", 0):.0f}" y="{m.get("_y", 0):.0f}">{s}</pattern>'
