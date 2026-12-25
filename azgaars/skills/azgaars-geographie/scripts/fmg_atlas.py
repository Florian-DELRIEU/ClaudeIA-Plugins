#!/usr/bin/env python3
"""Atlas d'une carte FMG : où sont les États, qui touche qui, combien de temps pour aller de l'un à l'autre.

Usage :
    python fmg_atlas.py CARTE.map atlas [--out DOSSIER] [--allure armee=20]   écrit atlas.json et une fiche par État
    python fmg_atlas.py SOURCE    etat 22                                     affiche la fiche d'un État
    python fmg_atlas.py SOURCE    trajet "Ala" "Tseia"                        trajets entre deux villes ou États
    python fmg_atlas.py CARTE.map verifier [--out DOSSIER]                    l'atlas correspond-il encore à la carte ?

SOURCE : la carte, ou un `atlas.json` déjà écrit. Dossier par défaut : `atlas/` à côté de la carte.
La carte n'est jamais modifiée. Le même script sert à toutes les cartes : rien n'est propre à un monde.

- frontières : `states[].neighbors`, calculé par FMG ;
- positions : villes (`burgs`) et centres (`pole`) ; les cellules n'ont pas de coordonnées dans le fichier ;
- à terre : plus court chemin sur les routes et chemins de la carte, donc avec les États traversés ;
- hors route : cases de terre de la grille, combinées aux routes, deux fois plus lentes ; toujours « estimé », et
  donné seulement s'il fait gagner du temps. Jamais à travers la mer ni un lac ;
- en mer : plus court chemin sur les cases d'océan de la grille, hors mers gelées, d'un port de mer à l'autre.
  Les `searoutes` de FMG ne servent pas : elles relient les ports voisins et imposent d'énormes détours.

Limites : durées approximatives ; carte plane (pas de tour du monde) ; les petits détroits sont supposés navigables.
Codes de sortie : 0 bon · 1 lecture ou écriture impossible, atlas périmé · 2 État ou lieu introuvable ou ambigu.
"""
from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

from _common import bootstrap

bootstrap()

from fmg.mapfile import FmgMap, MapError  # noqa: E402

FORMAT = "azgaars-atlas/1.1"
#: Encore lisible, sans trajet hors route.
FORMATS_LUS = (FORMAT, "azgaars-atlas/1.0")
#: Hors route, une distance compte double : on avance deux fois moins vite. Convention du plugin.
LENTEUR_HORS_ROUTE = 2
#: Un trajet hors route n'est donné que s'il prend au plus cette part du temps par les routes.
GAIN_HORS_ROUTE = 0.9
#: Décalage des numéros de cases de terre, pour ne pas les confondre avec les cellules des routes.
CASE_TERRE = 10 ** 9

#: Kilomètres par jour, d'après les transports par défaut de FMG (à pied chargé, cheval de relais, voilier).
ALLURES = {"armee": 24, "courrier": 120, "navire": 240}
UNITES_KM = {"km": 1.0, "mi": 1.609, "lg": 4.828, "vr": 1.067, "nmi": 1.852, "nlg": 5.556}
DIRECTIONS = ["est", "nord-est", "nord", "nord-ouest", "ouest", "sud-ouest", "sud", "sud-est"]
BIOMES = {"Hot desert": "désert chaud", "Cold desert": "désert froid", "Savanna": "savane", "Grassland": "prairie",
          "Tropical seasonal forest": "forêt tropicale sèche", "Temperate deciduous forest": "forêt tempérée",
          "Tropical rainforest": "forêt équatoriale", "Temperate rainforest": "forêt tempérée humide",
          "Taiga": "taïga", "Tundra": "toundra", "Glacier": "glaces", "Wetland": "marais"}
#: Une terre de moins de cellules que cela est un îlot : pas comptée comme grande terre.
GRANDE_TERRE = 50
#: Température sous laquelle FMG ne trace plus de route en mer.
MER_GELEE = -4


def slug(texte: str) -> str:
    texte = unicodedata.normalize("NFKD", texte.replace("œ", "oe").replace("æ", "ae")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", texte.lower()).strip("-")


# --- Construction de l'atlas (données) -------------------------------------------------------------

def _vivants(liste):
    return [e for e in liste if isinstance(e, dict) and e.get("i") and not e.get("removed")]


def _empreinte(m, etats, villes) -> str:
    """Change si la géographie change (frontières, villes, routes, échelle), pas pour une note ou un régiment."""
    brut = [m.get("cell_state"), m.get("cell_province"), m.get("settings")["units"]["distance"],
            [(e["i"], e["name"], e.get("capital")) for e in etats],
            [(v["i"], v["name"], v["cell"], v.get("state"), v.get("port")) for v in villes],
            [(p["i"], p.get("name"), p.get("state")) for p in _vivants(m.get("provinces"))],
            [(r["i"], r["group"], len(r["points"])) for r in m.get("routes")]]
    return "sha256:" + hashlib.sha256(json.dumps(brut, default=list).encode()).hexdigest()


def construire(m) -> dict:
    """Données de l'atlas, prêtes pour le JSON. `m` : carte chargée."""
    etats, villes = _vivants(m.get("states")), _vivants(m.get("burgs"))
    reglages = m.get("settings")
    distance = reglages["units"]["distance"]
    cellule_etat, biomes, cellule_biome = m.get("cell_state"), reglages.get("biomes") or [], m.get("cell_biome")
    traits = {f["i"]: f for f in m.get("features") if isinstance(f, dict)}
    par_id = {v["i"]: v for v in villes}
    coord = (reglages.get("geography") or {}).get("coordinates") or {}
    hauteur, largeur = float(m.header["height"]), float(m.header["width"])

    # réseau à terre : cellule → (x, y, terre) ; arêtes (a, b)
    noeuds: dict[int, list] = {}
    aretes: set[tuple[int, int]] = set()
    for r in m.get("routes"):
        if r["group"] == "searoutes":
            continue
        points = [p for p in r.get("points") or [] if len(p) >= 3]
        for x, y, c in points:
            noeuds.setdefault(c, [x, y, r.get("feature")])
        for a, b in zip(points, points[1:]):
            if a[2] != b[2]:
                aretes.add((min(a[2], b[2]), max(a[2], b[2])))
    for v in villes:
        noeuds.setdefault(v["cell"], [v["x"], v["y"], None])[2] = v.get("feature")
    _relier(noeuds, aretes)

    grille = m.get("grid")
    traits_grille = grille["features"]
    oceans = {i for i, f in enumerate(traits_grille) if isinstance(f, dict) and f.get("type") == "ocean"}
    mer = {str(i): grille["points"][i] for i, (f, t) in enumerate(zip(m.get("grid_f"), m.get("grid_temp")))
           if f in oceans and t >= MER_GELEE}
    terre = _hors_route(grille, m.get("grid_f"), noeuds, cellule_etat)

    provinces = {}
    for p in _vivants(m.get("provinces")):
        chef = par_id.get(p.get("burg"))
        centre = p.get("pole") or (chef and [chef["x"], chef["y"]])
        if centre:
            provinces.setdefault(p.get("state"), []).append(
                {"nom": p.get("fullName") or p["name"], "chefLieu": chef["name"] if chef else None, "centre": centre,
                 "port": any(par_id[b].get("port") for b in p.get("burgs") or [] if b in par_id)})

    sortie = []
    vivants = {e["i"] for e in etats}
    for e in etats:
        capitale = par_id.get(e.get("capital"))
        siennes = [v for v in villes if v.get("state") == e["i"]]
        if capitale is None:
            capitale = max(siennes, key=lambda v: v.get("population") or 0, default=None)
        compte: dict[int, int] = {}
        for c, s in enumerate(cellule_etat):
            if s == e["i"]:
                compte[cellule_biome[c]] = compte.get(cellule_biome[c], 0) + 1
        total = sum(compte.values()) or 1
        terres: dict[int, int] = {}
        for v in siennes:
            terres[v["feature"]] = terres.get(v["feature"], 0) + 1
        sortie.append({
            "id": e["i"], "nom": e["name"], "capitale": capitale["i"] if capitale else None,
            "centre": e.get("pole") or (capitale and [capitale["x"], capitale["y"]]),
            "voisins": [n for n in e.get("neighbors") or [] if n in vivants],
            "biomes": [[_nom_biome(biomes, b), round(n / total, 2)] for b, n in sorted(compte.items(), key=lambda t: -t[1])
                       if n / total >= 0.15],
            "terres": sorted(terres.items(), key=lambda t: -t[1]), "provinces": provinces.get(e["i"], [])})
    return {
        "format": FORMAT, "empreinte": _empreinte(m, etats, villes),
        "monde": {"nom": (reglages.get("lore") or {}).get("name") or "", "largeur": largeur, "hauteur": hauteur,
                  "echelle": distance.get("scale") or 1, "unite": distance.get("unit") or "km",
                  "latN": coord.get("latN"), "latT": coord.get("latT")},
        "traits": {str(i): {"nom": f.get("name") or f"n° {i}", "type": f["type"], "cellules": f.get("cells") or 0}
                   for i, f in traits.items()},
        "etats": sortie,
        "villes": [{"id": v["i"], "nom": v["name"], "etat": v.get("state") or 0, "x": v["x"], "y": v["y"],
                    "cellule": v["cell"], "terre": v.get("feature"), "eau": v.get("port") or 0,
                    "population": v.get("population") or 0} for v in villes],
        "noeuds": {str(c): [x, y, cellule_etat[c]] for c, (x, y, _) in noeuds.items()},
        "aretes": sorted(aretes), "mer": {"colonnes": grille["cellsX"], "pas": grille["spacing"], "cases": mer},
        "terre": terre}


def _voisines(i: int, cases, colonnes: int) -> list[int]:
    """Cases voisines (8 directions) ; pas de diagonale entre deux cases absentes, qui se touchent."""
    sortie = []
    for dx, dy in ((1, 0), (0, 1), (1, 1), (-1, 1), (-1, 0), (0, -1), (-1, -1), (1, -1)):
        j = i + dx + dy * colonnes
        if j in cases and 0 <= i % colonnes + dx < colonnes and not (
                dx and dy and i + dx not in cases and i + dy * colonnes not in cases):
            sortie.append(j)
    return sortie


def _case(x: float, y: float, colonnes: int, pas: float) -> int:
    """Case de la grille qui contient ce point (chaque point de FMG reste dans son carré)."""
    return int(y // pas) * colonnes + min(int(x // pas), colonnes - 1)


def _hors_route(grille, grid_f, noeuds, cellule_etat) -> dict:
    """Cases de terre et accès depuis le réseau. Le fichier ne donne pas l'État d'une case : c'est celui du point de
    route ou de la ville le plus proche en marchant (donc une estimation)."""
    iles = {i for i, f in enumerate(grille["features"]) if isinstance(f, dict) and f.get("type") == "island"}
    colonnes, points, pas = grille["cellsX"], grille["points"], grille["spacing"]
    cases = {i: points[i] for i, f in enumerate(grid_f) if f in iles}
    chez = {c: _case(x, y, colonnes, pas) for c, (x, y, t) in noeuds.items() if t is not None}
    # une terre n'a pas le même numéro dans la grille et sur la carte : celle dont le plus de points tombent dessus
    voix: dict[int, dict[int, int]] = {}
    for c, i in chez.items():
        if i in cases:
            compte = voix.setdefault(grid_f[i], {})
            compte[noeuds[c][2]] = compte.get(noeuds[c][2], 0) + 1
    terre_de = {ile: max(compte, key=compte.get) for ile, compte in voix.items()}
    acces = []
    for c, i in sorted(chez.items()):
        autour = [i] if i in cases else _voisines(i, cases, colonnes)      # point de côte : la case voisine de sa terre
        autour = [j for j in autour if terre_de.get(grid_f[j]) == noeuds[c][2]]
        if autour:
            acces.append([c, min(autour, key=lambda j: math.dist(cases[j], noeuds[c][:2]))])
    etat = {}
    for c, i in acces:
        etat.setdefault(i, cellule_etat[c])
    file = list(etat)
    for i in file:                                   # la liste s'allonge pendant le parcours
        for j in _voisines(i, cases, colonnes):
            if j not in etat:
                etat[j] = etat[i]
                file.append(j)
    return {"colonnes": colonnes, "pas": pas, "acces": acces,
            "cases": {str(i): [*cases[i], e] for i, e in sorted(etat.items())}}


def _nom_biome(biomes, i: int) -> str:
    b = biomes[i] if i < len(biomes) else {}
    nom = b.get("name") if isinstance(b, dict) else str(b)
    return BIOMES.get(nom, nom or f"biome {i}")


def _morceaux(cellules, voisins) -> list[set[int]]:
    """Composantes connexes, la plus grande d'abord."""
    restants, morceaux = set(cellules), []
    while restants:
        pile, morceau = [restants.pop()], set()
        while pile:
            c = pile.pop()
            morceau.add(c)
            for v in voisins(c):
                if v in restants:
                    restants.discard(v)
                    pile.append(v)
        morceaux.append(morceau)
    return sorted(morceaux, key=len, reverse=True)


def _raccords(cellules, voisins, position) -> list[tuple[int, int]]:
    """Lignes droites les plus courtes qui rattachent les morceaux isolés au plus grand."""
    morceaux, sortie = _morceaux(cellules, voisins), []
    principal = set(morceaux[0]) if morceaux else set()
    for morceau in morceaux[1:]:
        sortie.append(min(((a, b) for a in morceau for b in principal),
                          key=lambda t: math.dist(position(t[0]), position(t[1]))))
        principal |= morceau
    return sortie


def _relier(noeuds, aretes) -> None:
    """Rattache, sur une même terre, les morceaux du réseau que FMG laisse isolés (une ville sans chemin…) :
    un sentier que la carte ne dessine pas."""
    voisins: dict[int, list[int]] = {}
    for a, b in aretes:
        voisins.setdefault(a, []).append(b)
        voisins.setdefault(b, []).append(a)
    par_terre: dict[int, list[int]] = {}
    for c, (_, _, terre) in noeuds.items():
        if terre is not None:
            par_terre.setdefault(terre, []).append(c)
    for cellules in par_terre.values():
        for a, b in _raccords(cellules, lambda c: voisins.get(c, []), lambda c: noeuds[c][:2]):
            aretes.add((min(a, b), max(a, b)))


# --- Calculs et texte ------------------------------------------------------------------------------

class Atlas:
    def __init__(self, donnees: dict, allures: dict | None = None):
        if donnees.get("format") not in FORMATS_LUS:
            raise ValueError(f"atlas de format inconnu ({donnees.get('format')}) : le refaire.")
        self.d = donnees
        self.allures = {**ALLURES, **(allures or {})}
        self.etats = {e["id"]: e for e in donnees["etats"]}
        self.villes = {v["id"]: v for v in donnees["villes"]}
        self.monde = donnees["monde"]
        self.noeuds = {int(c): n for c, n in donnees["noeuds"].items()}
        self.ville_de = {v["cellule"]: v["nom"] for v in donnees["villes"]}
        self.liens: dict[int, list] = {}
        for a, b in donnees["aretes"]:
            self._lier(a, b, False)
        self._terre()
        self._mer()

    def _lier(self, a: int, b: int, mer: bool) -> None:
        d = self.distance(self.noeuds[a], self.noeuds[b])
        self.liens.setdefault(a, []).append((b, d, mer))
        self.liens.setdefault(b, []).append((a, d, mer))

    def _terre(self) -> None:
        """Réseau mixte : routes, et cases de terre où une distance compte `LENTEUR_HORS_ROUTE` fois."""
        terre = self.d.get("terre") or {"cases": {}, "acces": [], "colonnes": 1}
        cases = {int(i): c for i, c in terre["cases"].items()}
        self.cases_terre = cases
        self.mixte = {c: [(v, d) for v, d, _ in liens] for c, liens in self.liens.items()}
        if not cases:
            return
        for i, c in cases.items():
            self.noeuds[CASE_TERRE + i] = c
        paires = [(CASE_TERRE + i, CASE_TERRE + j) for i in cases for j in _voisines(i, cases, terre["colonnes"]) if i < j]
        for a, b in paires + [(c, CASE_TERRE + i) for c, i in terre["acces"]]:
            d = self.distance(self.noeuds[a], self.noeuds[b]) * LENTEUR_HORS_ROUTE
            self.mixte.setdefault(a, []).append((b, d))
            self.mixte.setdefault(b, []).append((a, d))

    def _ligne_droite(self, a: dict, b: dict) -> list[int] | None:
        """Cases traversées en ligne droite entre deux villes d'une même terre ; None si la ligne passe sur l'eau.
        Une ville de côte touche forcément la mer : la demi-case autour des deux villes n'est pas contrôlée."""
        if not self.cases_terre or a["terre"] != b["terre"]:
            return None
        pas, colonnes = self.d["terre"]["pas"], self.d["terre"]["colonnes"]
        longueur = math.dist((a["x"], a["y"]), (b["x"], b["y"]))
        n, cases = max(1, math.ceil(longueur / (pas / 4))), []
        for k in range(n + 1):
            if min(k, n - k) * longueur / n < pas / 2:
                continue
            i = _case(a["x"] + (b["x"] - a["x"]) * k / n, a["y"] + (b["y"] - a["y"]) * k / n, colonnes, pas)
            if i not in self.cases_terre:
                return None
            cases.append(CASE_TERRE + i)
        return cases

    def hors_route(self, a: dict, b: dict, par_route: float | None, reseau=None) -> str | None:
        """Trajet qui quitte les routes, s'il fait gagner du temps ; None sinon. Une estimation, toujours dite."""
        couts, avant = reseau or self.chemins_mixtes(a["cellule"], b["cellule"])
        droit = self.distance((a["x"], a["y"]), (b["x"], b["y"]))
        equivalent = couts.get(b["cellule"], math.inf)
        limite = math.inf if par_route is None else par_route * GAIN_HORS_ROUTE
        trace = self._ligne_droite(a, b) if droit * LENTEUR_HORS_ROUTE < min(equivalent, limite) else None
        if trace is not None:
            equivalent, total, dehors = droit * LENTEUR_HORS_ROUTE, droit, droit
        elif equivalent < math.inf and equivalent <= limite:
            trace = self._trace(avant, b["cellule"])
            etapes = [(self.distance(self.noeuds[x], self.noeuds[y]), max(x, y) >= CASE_TERRE) for x, y in zip(trace, trace[1:])]
            total, dehors = sum(d for d, _ in etapes), sum(d for d, hors in etapes if hors)
            if not dehors:
                return None
        else:
            return None
        via = self.traverses(trace, {a["etat"], b["etat"]})
        part = "" if total - dehors < 1 else f" dont {self._nombre(dehors)} sans route"
        return (f"hors route, estimé : {self._nombre(total)}{part}" + (f" via {', '.join(via)} (déduit)" if via else "")
                + self._durees(equivalent, (("armée", "armee"), ("courrier", "courrier"))))

    def chemins_mixtes(self, depart: int, arrivee: int | None = None):
        """(coûts, prédécesseurs) sur le réseau mixte ; un coût est une distance équivalente par la route."""
        couts, avant, tas = {depart: 0.0}, {}, [(0.0, depart)]
        while tas:
            cout, c = heapq.heappop(tas)
            if c == arrivee:
                break
            if cout > couts[c]:
                continue
            for v, d in self.mixte.get(c, []):
                if cout + d < couts.get(v, math.inf):
                    couts[v], avant[v] = cout + d, c
                    heapq.heappush(tas, (cout + d, v))
        return couts, avant

    def _mer(self) -> None:
        """Cases d'océan : nœuds négatifs, reliés à leurs 8 voisines ; chaque port de mer rejoint la plus proche."""
        n, cases = self.d["mer"]["colonnes"], {int(i): p for i, p in self.d["mer"]["cases"].items()}
        for i, p in cases.items():
            self.noeuds[-i - 1] = [*p, 0]
        for i in cases:
            for dx, dy in ((1, 0), (0, 1), (1, 1), (-1, 1)):
                j = i + dx + dy * n
                if j not in cases or not 0 <= i % n + dx < n:
                    continue
                # pas de diagonale entre deux terres qui se touchent
                if dx and dy and i + dx not in cases and i + dy * n not in cases:
                    continue
                self._lier(-i - 1, -j - 1, True)
        # un même océan : un détroit plus étroit qu'une case reste navigable ; une mer séparée ne l'est pas
        for a, b in _raccords([-i - 1 for i in cases], lambda c: [v for v, _, m in self.liens.get(c, []) if m],
                              lambda c: self.noeuds[c][:2]):
            if self.distance(self.noeuds[a], self.noeuds[b]) <= 3 * self.d["mer"]["pas"] * self.monde["echelle"]:
                self._lier(a, b, True)
        self.ports = {}
        for v in self.villes.values():
            if self._en_mer(v) and cases:
                case = min(cases, key=lambda i: math.dist(cases[i], (v["x"], v["y"])))
                self._lier(v["cellule"], -case - 1, True)
                self.ports.setdefault(v["etat"], []).append(v)

    # mesures : dans l'unité de la carte
    def distance(self, p, q) -> float:
        return math.dist(p[:2], q[:2]) * self.monde["echelle"]

    @staticmethod
    def direction(p, q) -> str:
        """Où est q, vu de p ? L'axe vertical de la carte descend."""
        angle = math.degrees(math.atan2(p[1] - q[1], q[0] - p[0])) % 360
        return DIRECTIONS[round(angle / 45) % 8]

    def _nombre(self, v: float) -> str:
        pas = 10 if v < 1000 else 50
        return f"{max(pas, round(v / pas) * pas):,}".replace(",", " ") + f" {self.monde['unite']}"

    def _duree(self, distance: float, mode: str) -> str | None:
        km = UNITES_KM.get(self.monde["unite"])
        if km is None:
            return None
        jours = distance * km / self.allures[mode]
        return "moins d'1 j" if jours < 1 else f"{round(jours)} j" if jours < 60 else f"{round(jours / 30)} mois"

    def chemins(self, departs: list[int], mer: bool, permis: set[int] | None = None, arrivee: int | None = None):
        """(coûts, prédécesseurs) des plus courts chemins depuis plusieurs nœuds.

        `mer=False` : à terre seulement. `mer=True`, `permis=None` : en mer seulement. `mer=True` avec `permis` :
        mer, et terre chez ces États seulement.
        """
        couts, avant, tas = {d: 0.0 for d in departs}, {}, [(0.0, d) for d in departs]
        heapq.heapify(tas)
        while tas:
            cout, c = heapq.heappop(tas)
            if c == arrivee:
                break
            if cout > couts[c]:
                continue
            for v, d, par_mer in self.liens.get(c, []):
                if par_mer != mer and (not mer or permis is None or self.noeuds[v][2] not in permis):
                    continue
                if cout + d < couts.get(v, math.inf):
                    couts[v], avant[v] = cout + d, c
                    heapq.heappush(tas, (cout + d, v))
        return couts, avant

    @staticmethod
    def _trace(avant: dict, c: int) -> list[int]:
        trace = [c]
        while c in avant:
            c = avant[c]
            trace.append(c)
        return trace[::-1]

    def traverses(self, trace: list[int], sauf: set[int]) -> list[str]:
        """États traversés, dans l'ordre, sans ceux du départ et de l'arrivée."""
        noms = []
        for c in trace:
            e = self.noeuds[c][2]
            nom = self.etats[e]["nom"] if e in self.etats else "terres sans État"
            if e not in sauf and nom not in noms:
                noms.append(nom)
        return noms

    def _durees(self, d: float, modes) -> str:
        textes = [f"{nom} {t}" for nom, mode in modes if (t := self._duree(d, mode))]
        return f" ({', '.join(textes)})" if textes else ""

    def par_terre(self, a: dict, b: dict, couts=None, avant=None) -> tuple[float, str] | None:
        if couts is None:
            couts, avant = self.chemins([a["cellule"]], mer=False, arrivee=b["cellule"])
        if b["cellule"] not in couts:
            return None
        d, via = couts[b["cellule"]], self.traverses(self._trace(avant, b["cellule"]), {a["etat"], b["etat"]})
        return d, (f"par terre {self._nombre(d)}" + (f" via {', '.join(via)}" if via else "")
                   + self._durees(d, (("armée", "armee"), ("courrier", "courrier"))))

    def trajet(self, a: dict, b: dict) -> list[str]:
        """Trajets entre deux villes : à terre, puis par mer (à terre seulement chez les deux États concernés)."""
        terre = self.par_terre(a, b)
        textes = [terre[1]] if terre else []
        if (hors := self.hors_route(a, b, terre[0] if terre else None)):
            textes.append(hors)
        couts, avant = self.chemins([a["cellule"]], mer=True, permis={a["etat"], b["etat"]}, arrivee=b["cellule"])
        if b["cellule"] in couts:
            trace = self._trace(avant, b["cellule"])
            en_mer = [i for i, c in enumerate(trace) if c < 0]
            if en_mer:
                debut, fin = en_mer[0] - 1, en_mer[-1] + 1
                d = lambda i, j: sum(self.distance(self.noeuds[x], self.noeuds[y])  # noqa: E731
                                     for x, y in zip(trace[i:j], trace[i + 1:j + 1]))
                approche = d(0, debut) + d(fin, len(trace) - 1)
                textes.append(f"par mer {self._nombre(d(debut, fin))} de {self.ville_de[trace[debut]]} à "
                              f"{self.ville_de[trace[fin]]}" + self._durees(d(debut, fin), (("navire", "navire"),))
                              + (f", plus {self._nombre(approche)} à terre" if approche >= 1 else ""))
        return textes

    def region(self, p) -> str:
        colonne = min(2, int(3 * p[0] / self.monde["largeur"]))
        ligne = min(2, int(3 * p[1] / self.monde["hauteur"]))
        return (["nord", "", "sud"][ligne] + ("-" if ligne != 1 and colonne != 1 else "")
                + ["ouest", "", "est"][colonne]) or "centre"

    def terre(self, i) -> str:
        t = self.d["traits"].get(str(i)) or {"nom": "?", "cellules": 0}
        return t["nom"] if t["cellules"] >= GRANDE_TERRE else f"îlot de {t['nom']}"

    def contact(self, a: int, b: int) -> str:
        """Les deux villes les plus proches de part et d'autre d'une frontière."""
        paires = [(self.distance((u["x"], u["y"]), (v["x"], v["y"])), u["nom"], v["nom"])
                  for u in self.villes.values() if u["etat"] == a for v in self.villes.values() if v["etat"] == b]
        if not paires:
            return ""
        km, u, v = min(paires)
        return f"villes les plus proches : {u} (chez nous) et {v} (chez eux), {self._nombre(km)}"

    def resume(self, ident: int) -> str:
        """Géographie vue d'un État, en Markdown, prête pour son dossier."""
        e = self.etats[ident]
        cap = self.villes.get(e["capitale"])
        if cap is None:
            return f"# Géographie\n- {e['nom']} n'a aucune ville : position non calculée.\n"
        ici, siennes = (cap["x"], cap["y"]), [v for v in self.villes.values() if v["etat"] == ident]
        ports = sorted((v for v in siennes if self._en_mer(v)), key=lambda v: -v["population"])
        grandes = [t["nom"] for t in sorted(self.d["traits"].values(), key=lambda t: -t["cellules"])
                   if t["type"] == "island" and t["cellules"] >= GRANDE_TERRE]
        lignes = ["# Géographie",
                  "> Distances entre capitales ; par mer, entre les deux ports les plus proches. Durées sans halte ni saison : "
                  "une armée réelle met souvent plus.",
                  f"- **Monde** : {self._nombre(self.monde['largeur'] * self.monde['echelle'])} d'ouest en est ; "
                  f"grandes terres : {', '.join(grandes) or 'aucune'}."]
        lat = ""
        if self.monde.get("latT"):
            degre = self.monde["latN"] - cap["y"] / self.monde["hauteur"] * self.monde["latT"]
            lat = f", latitude {abs(degre):.0f}° {'nord' if degre >= 0 else 'sud'}"
        lignes.append(f"- **Position** : {self.terre(cap['terre'])}, {self.region(ici)} du monde{lat} ; capitale {cap['nom']}"
                      + (" (port de mer)." if self._en_mer(cap) else " (dans les terres)."))
        ailleurs = [f"{n} ville(s) sur {self.terre(t)}" for t, n in e["terres"] if t != cap["terre"]]
        if ailleurs:
            lignes.append(f"- **Outre-mer** : {' ; '.join(ailleurs)}.")
        lignes.append("- **Accès à la mer** : " + (f"{len(ports)} port(s), dont {', '.join(v['nom'] for v in ports[:4])}."
                                                   if ports else "aucun port de mer."))
        if e["biomes"]:
            lignes.append("- **Milieux** : " + ", ".join(f"{n} ({p:.0%})" for n, p in e["biomes"]) + ".")

        cadres = {"Voisins (frontière terrestre)": [], "Même terre, sans frontière commune": [], "Au-delà des mers": []}
        terre, mixte = self.chemins([cap["cellule"]], mer=False), self.chemins_mixtes(cap["cellule"])
        mer = self.chemins([v["cellule"] for v in self.ports.get(ident, [])], mer=True)
        for autre in self.etats.values():
            la = self.villes.get(autre["capitale"])
            if autre["id"] == ident or la is None:
                continue
            voisin = autre["id"] in e["voisins"]
            titre = list(cadres)[0 if voisin else 1 if la["terre"] == cap["terre"] else 2]
            km = self.distance(ici, (la["x"], la["y"]))
            texte = (f"- **{autre['nom']}** : {self.direction(e['centre'], autre['centre'])}, "
                     f"{self._nombre(km)} à vol d'oiseau")
            a_terre = self.par_terre(cap, la, *terre)
            if a_terre:
                texte += f" ; {a_terre[1]}"
            if (hors := self.hors_route(cap, la, a_terre[0] if a_terre else None, mixte)):
                texte += f" ; {hors}"
            havres = [v for v in self.ports.get(autre["id"], []) if v["cellule"] in mer[0]]
            if havres:
                v = min(havres, key=lambda v: mer[0][v["cellule"]])
                d = mer[0][v["cellule"]]
                depart = self.ville_de[self._trace(mer[1], v["cellule"])[0]]
                texte += f" ; par mer {self._nombre(d)}, de {depart} à {v['nom']}" + self._durees(d, (("navire", "navire"),))
            elif not self.ports.get(autre["id"]):
                texte += " ; sans port de mer"
            if voisin and (c := self.contact(ident, autre["id"])):
                texte += f" ; {c}"
            cadres[titre].append((km, texte + "."))
        for titre, liste in cadres.items():
            if liste:
                lignes += ["", f"## {titre}", *(t for _, t in sorted(liste))]

        meme = [x for x in self.etats.values() if x["id"] != ident and x["voisins"]
                and (self.villes.get(x["capitale"]) or {}).get("terre") == cap["terre"]]
        if meme:
            lignes += ["", "## Qui touche qui, sur la même terre",
                       *(f"- {x['nom']} : {', '.join(self.etats[n]['nom'] for n in x['voisins'])}" for x in meme)]
        if e["provinces"]:
            lignes += ["", "## Nos provinces, depuis la capitale"]
            for p in sorted(e["provinces"], key=lambda p: self.distance(ici, p["centre"])):
                km = self.distance(ici, p["centre"])
                ou = "autour de la capitale" if p["chefLieu"] == cap["nom"] else f"{self.direction(ici, p['centre'])}, {self._nombre(km)}"
                lignes.append(f"- {p['nom']}" + (f" ({p['chefLieu']})" if p["chefLieu"] and p["chefLieu"] not in p["nom"] else "") + f" : {ou}"
                              + (", port" if p["port"] else ""))
        return "\n".join(lignes) + "\n"

    def _en_mer(self, ville: dict) -> bool:
        return (self.d["traits"].get(str(ville["eau"])) or {}).get("type") == "ocean"

    def lieu(self, nom: str) -> dict:
        """Ville portant ce nom, ou capitale de l'État de ce nom (prioritaire)."""
        exact = [e for e in self.etats.values() if slug(e["nom"]) == slug(nom)]
        if exact and exact[0]["capitale"] in self.villes:
            return self.villes[exact[0]["capitale"]]
        villes = [v for v in self.villes.values() if slug(v["nom"]) == slug(nom)]
        if len(villes) == 1:
            return villes[0]
        etat = lambda v: self.etats[v["etat"]]["nom"] if v["etat"] in self.etats else "sans État"  # noqa: E731
        raise LookupError(f"lieu « {nom} » " + ("ambigu : " + ", ".join(f"{v['nom']} ({etat(v)})" for v in villes)
                                                if villes else "introuvable (ville ou État attendu)."))

    def etat(self, ident: str) -> dict:
        for e in self.etats.values():
            if str(e["id"]) == str(ident) or slug(e["nom"]) == slug(str(ident)):
                return e
        raise LookupError(f"État « {ident} » introuvable : " + ", ".join(f"{i} {e['nom']}" for i, e in self.etats.items()))


# --- Commandes -------------------------------------------------------------------------------------

def charger_carte(chemin: Path) -> FmgMap:
    m = FmgMap.load(chemin)
    if not m.readable:
        raise MapError(m.read_only_reason or "carte illisible.")
    return m


def ouvrir(source: Path, allures: dict) -> Atlas:
    if source.suffix == ".json":
        donnees = json.loads(source.read_text(encoding="utf-8"))
        return Atlas(donnees, {**donnees.get("allures", {}), **allures})
    return Atlas(construire(charger_carte(source)), allures)


def ecrire(atlas: Atlas, dossier: Path) -> list[Path]:
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "atlas.json").write_text(json.dumps({**atlas.d, "allures": atlas.allures}, ensure_ascii=False,
                                                   separators=(",", ":")), encoding="utf-8")
    fichiers = []
    for e in atlas.etats.values():
        fichiers.append(dossier / f"{e['id']}-{slug(e['nom'])}.md")
        fichiers[-1].write_text(atlas.resume(e["id"]), encoding="utf-8")
    return fichiers


def lire_allures(valeurs: list[str]) -> dict:
    sortie = {}
    for v in valeurs:
        nom, _, nombre = v.partition("=")
        if nom not in ALLURES or not re.fullmatch(r"\d+(\.\d+)?", nombre) or float(nombre) <= 0:
            raise ValueError(f"allure « {v} » : attendu {', '.join(ALLURES)} = kilomètres par jour (ex. armee=20).")
        sortie[nom] = float(nombre)
    return sortie


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("source", type=Path, help="carte .map, ou atlas.json")
    p.add_argument("commande", choices=("atlas", "etat", "trajet", "verifier"))
    p.add_argument("noms", nargs="*", help="État (etat), ou départ et arrivée (trajet)")
    p.add_argument("--out", type=Path, help="dossier de l'atlas (défaut : atlas/ à côté de la carte)")
    p.add_argument("--allure", action="append", default=[], metavar="MODE=KM", help="armee, courrier ou navire, en km par jour")
    a = p.parse_args(argv)
    attendus = {"etat": 1, "trajet": 2}.get(a.commande, 0)
    if len(a.noms) != attendus:
        p.error(f"{a.commande} attend {attendus} nom(s).")
    if a.commande in ("atlas", "verifier") and a.source.suffix == ".json":
        p.error(f"{a.commande} attend la carte .map.")
    dossier = a.out or a.source.parent / "atlas"
    try:
        if a.commande == "verifier":
            if not (dossier / "atlas.json").is_file():
                print(f"Aucun atlas dans {dossier}.")
                return 1
            ancien = json.loads((dossier / "atlas.json").read_text(encoding="utf-8"))
            bon = ancien["empreinte"] == construire(charger_carte(a.source))["empreinte"]
            if bon and ancien.get("format") != FORMAT:
                print("Atlas juste, mais d'un ancien format, sans trajets hors route. Relancer « atlas » pour les ajouter.")
                return 1
            print("Atlas à jour." if bon else "Atlas périmé : frontières, villes ou routes ont changé. Relancer « atlas ».")
            return 0 if bon else 1
        atlas = ouvrir(a.source, lire_allures(a.allure))
        if a.commande == "atlas":
            fichiers = ecrire(atlas, dossier)
            print(f"{len(fichiers)} fiches et atlas.json écrits dans {dossier}")
            restes = sorted(f.name for f in dossier.glob("*.md") if re.match(r"\d+-", f.name) and f not in fichiers)
            if restes:
                print("Fiches d'États disparus ou renommés, à supprimer à la main : " + ", ".join(restes))
        elif a.commande == "etat":
            print(atlas.resume(atlas.etat(a.noms[0])["id"]), end="")
        else:
            x, y = (atlas.lieu(n) for n in a.noms)
            print(f"{x['nom']} → {y['nom']} : {atlas.direction((x['x'], x['y']), (y['x'], y['y']))}, "
                  f"{atlas._nombre(atlas.distance((x['x'], x['y']), (y['x'], y['y'])))} à vol d'oiseau")
            print("\n".join(f"- {t}" for t in atlas.trajet(x, y)) or "- aucun trajet connu")
    except LookupError as e:
        print(f"ERREUR : {e.args[0]}", file=sys.stderr)
        return 2
    except (OSError, ValueError, MapError) as e:
        print(f"ERREUR : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
