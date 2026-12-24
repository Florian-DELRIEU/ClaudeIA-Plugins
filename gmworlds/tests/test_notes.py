"""gmw_notes : tri des notes par État et passage du HTML au texte."""
import importlib.util
import unittest
from unittest import mock

from _amorce import PLUGIN

spec = importlib.util.spec_from_file_location("gmw_notes", PLUGIN / "commun" / "scripts" / "gmw_notes.py")
gmw_notes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gmw_notes)


class Carte:
    def __init__(self, blocs):
        self.blocs = blocs

    def get(self, nom):
        return self.blocs.get(nom, [])


class Notes(unittest.TestCase):
    def test_html_en_texte(self):
        self.assertEqual(gmw_notes.texte_brut("<h3>Titre</h3><p>A&nbsp;<b>B</b></p>"), "Titre\nA B")

    def test_tri_par_etat(self):
        m = Carte({
            "states": [0, {"i": 1, "name": "Un", "note": "<p>u</p>"}, {"i": 2, "name": "Deux", "note": "<p>d</p>"}],
            "burgs": [0, {"i": 1, "name": "Ici", "state": 1, "culture": 1, "cell": 0, "note": "<p>i</p>"},
                      {"i": 2, "name": "Ailleurs", "state": 2, "culture": 2, "cell": 1, "note": "<p>a</p>"}],
            "religions": [0, {"i": 1, "name": "Foi", "note": "<p>f</p>"}, {"i": 2, "name": "Autre", "note": "<p>x</p>"}],
            "cell_religion": [1, 2],
            "markers": [{"i": 0, "name": "Ruine", "note": "<p>r</p>"}],
        })
        siennes, autres = gmw_notes.notes_de_l_etat(m, 1)
        self.assertEqual(sorted(n["name"] for n in siennes), ["Foi", "Ici", "Un"])
        self.assertEqual([n["name"] for n in autres], ["Ruine"])

    def test_voisins(self):
        m = Carte({"states": [0, {"i": 1, "name": "Un", "neighbors": [0, 2]}, {"i": 2, "name": "Deux"}]})
        self.assertEqual(gmw_notes.voisins(m, 1), ["2 Deux"])


if __name__ == "__main__":
    unittest.main()
