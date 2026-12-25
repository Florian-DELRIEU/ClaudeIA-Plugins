"""fmg_atlas : trajets hors route sur une petite carte fabriquée (aucune carte de Florian dans le dépôt public)."""
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "azgaars-geographie" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import fmg_atlas  # noqa: E402

#: Une case = 10 pixels ; # terre, ~ océan, o lac. Deux îles séparées par une mer d'une case de large.
PLAN = ["~~~~~~~~~~~~",
        "~########~#~",
        "~###oo###~#~",
        "~###oo###~#~",
        "~########~#~",
        "~~~~~~~~~~~~"]


class Carte:
    """Juste ce que lit `construire`. Villes : A et B, voisines mais reliées par une route qui fait tout le tour ;
    C de l'autre côté du lac ; D sur l'autre île ; l'État 3 tient le sud."""
    header = {"width": 120, "height": 60}

    def __init__(self):
        largeur = len(PLAN[0])
        numero = {"~": 1, "#": 2, "o": 4}
        ile = lambda x, y: 3 if PLAN[y][x] == "#" and x > 9 else numero[PLAN[y][x]]  # noqa: E731
        cases = [(x, y) for y in range(len(PLAN)) for x in range(largeur)]
        case = lambda x, y: y * largeur + x  # noqa: E731
        self.villes = {"A": (1, 1, 1), "B": (3, 1, 2), "C": (6, 2, 2), "D": (10, 1, 2), "E": (3, 3, 1)}
        burgs = [0] + [{"i": n, "name": nom, "cell": case(x, y), "x": x * 10 + 5, "y": y * 10 + 5, "state": s, "population": 1,
                        "feature": 3 if x > 9 else 2, "port": 0}
                       for n, (nom, (x, y, s)) in enumerate(self.villes.items(), 1)]
        tour = [(1, 1), (1, 4), (8, 4), (8, 1), (6, 2), (3, 1)]
        etats = [{"i": 0}] + [{"i": i, "name": n, "capital": c, "pole": [10 * i, 10], "neighbors": []}
                              for i, n, c in ((1, "Un", 1), (2, "Deux", 2), (3, "Trois", 0))]
        self.d = {
            "states": etats, "burgs": burgs, "provinces": [], "cell_province": [], "cell_biome": [0] * len(cases),
            "cell_state": [3 if y == 4 else 1 if x < 3 else 2 for x, y in cases],
            "settings": {"units": {"distance": {"scale": 1, "unit": "km"}}, "biomes": [{"name": "Savanna"}]},
            "features": [0, {"i": 1, "type": "ocean"}, {"i": 2, "type": "island", "cells": 60}, {"i": 3, "type": "island", "cells": 4}],
            "routes": [{"i": 1, "group": "roads", "feature": 2, "points": [[x * 10 + 5, y * 10 + 5, case(x, y)] for x, y in tour]}],
            "grid": {"cellsX": largeur, "spacing": 10, "points": [[x * 10 + 5, y * 10 + 5] for x, y in cases],
                     "features": [0, {"type": "ocean"}, {"type": "island"}, {"type": "island"}, {"type": "lake"}]},
            "grid_f": [ile(x, y) for x, y in cases], "grid_temp": [10] * len(cases)}

    def get(self, nom):
        return self.d[nom]


class HorsRoute(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.donnees = fmg_atlas.construire(Carte())
        cls.atlas = fmg_atlas.Atlas(cls.donnees)

    def trajet(self, a, b, atlas=None):
        atlas = atlas or self.atlas
        return atlas.trajet(atlas.lieu(a), atlas.lieu(b))

    def test_detour_evite_et_plus_lent(self):
        route, hors = self.trajet("A", "B")
        self.assertIn("par terre", route)
        self.assertTrue(hors.startswith("hors route, estimé : 20 km"), hors)
        self.assertIn("armée 2 j", hors)                          # 20 km comptent double : 40 / 24
        self.assertNotIn("sans route", hors)                      # tout le trajet est hors route

    def test_ni_lac_ni_mer(self):
        a, b = self.atlas.lieu("E"), self.atlas.lieu("C")
        self.assertIsNone(self.atlas._ligne_droite(a, b))         # le lac est entre les deux
        couts, avant = self.atlas.chemins_mixtes(a["cellule"], b["cellule"])
        for c in self.atlas._trace(avant, b["cellule"]):
            x, y = self.atlas.noeuds[c][:2]
            self.assertEqual(PLAN[int(y // 10)][int(x // 10)], "#")
        self.assertEqual(self.trajet("A", "D"), [])               # autre île : rien, même à une case près

    def test_route_directe_suffit(self):
        self.assertEqual(len(self.trajet("C", "B")), 1)

    def test_fiche_d_etat(self):
        self.assertIn("hors route, estimé", self.atlas.resume(1))

    def test_ancien_atlas_encore_lisible(self):
        ancien = {k: v for k, v in self.donnees.items() if k != "terre"} | {"format": "azgaars-atlas/1.0"}
        self.assertEqual(len(self.trajet("A", "B", fmg_atlas.Atlas(ancien))), 1)


if __name__ == "__main__":
    unittest.main()
