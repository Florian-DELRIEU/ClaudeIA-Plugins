"""Étape 7 : étalon — notes en 4 couches lues pour comparaison, jamais importées (D10)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _amorce import PLUGIN

from gmw import chemins, etalon  # noqa: E402

SCRIPTS = PLUGIN / "commun" / "scripts"
H3 = '<h3 style="background-color:#1f3a5f;color:#ffffff">{}</h3>'
NOTE = (
    '<div style="border:1px solid #888888"><table><tbody>'
    '<tr><td>Régime</td><td>République des lanternes</td></tr>'
    '<tr><td>Rang de puissance</td><td><span>Puissance mineure</span> <strong>n° 3 sur 4</strong> · indice 12,5</td></tr>'
    '<tr><td>Statut</td><td><span>En guerre</span> · État indépendant</td></tr>'
    '</tbody></table></div>'
    + H3.format("Gouvernement et lois") +
    '<table><tbody><tr><td>Domaine</td><td>Régime en vigueur</td><td>Conséquence concrète</td></tr>'
    '<tr><td>Suffrage</td><td>Censitaire</td><td>Les riches votent</td></tr></tbody></table>'
    + H3.format("Scène politique") +
    '<table><tbody><tr><td>Groupe</td><td>Orientation</td><td>Poids politique</td><td>Tendance</td><td>Position</td></tr>'
    '<tr><td>Allumeurs</td><td>Plus de lanternes</td><td>70 %<br><span>  </span></td><td>↑-</td>'
    '<td><span style="color:#2e7d32;font-weight:bold">●</span> Au pouvoir</td></tr>'
    '<tr><td>Obscurantistes<br><span><em>Idéologique</em></span></td><td>Éteindre</td><td>30 %</td><td>→</td>'
    '<td><span style="color:#c0392b;font-weight:bold">●</span> Opposition réprimée</td></tr></tbody></table>'
    + H3.format("Section inventée") + "<p>Rien.</p>"
)


class LectureNote(unittest.TestCase):
    def test_note_fabriquee(self):
        r = etalon.lire_note(NOTE, "Test")
        f = r["fiche"]
        self.assertEqual(f["politique"]["regime"], "République des lanternes")
        self.assertEqual(f["politique"]["lois"], [{"domaine": "Suffrage", "regime": "Censitaire", "consequence": "Les riches votent"}])
        self.assertEqual(f["synthese"]["puissance"], {"categorie": "Puissance mineure", "rang": 3, "sur": 4, "indice": 12.5})
        self.assertEqual(f["synthese"]["statut"], "en-guerre")
        g = f["scene"]["groupes"]
        self.assertEqual([(x["nom"], x["poids"], x["position"], x["type"]) for x in g],
                         [("Allumeurs", 70, "pouvoir", "milieu"), ("Obscurantistes", 30, "reprimee", "ideologique")])
        self.assertEqual(g[0]["tendance"], "↑−")              # tiret de la note normalisé en U+2212

    def test_section_non_reconnue_signalee_jamais_devinee(self):
        r = etalon.lire_note(NOTE, "Test")
        self.assertEqual(r["nonReconnues"], ["Section inventée"])
        self.assertTrue(any("Section inventée" in a for a in r["avertissements"]))
        self.assertNotIn("Rien.", str(r["fiche"]))

    def test_nombres_francais(self):
        self.assertEqual(etalon.nombre_fr("−16,5 · 23e"), -16.5)
        self.assertEqual(etalon.nombre_fr("3 013 hommes"), 3013)
        self.assertEqual(etalon.pourcentage("63 %"), 0.63)

    def test_note_vide(self):
        self.assertEqual(etalon.lire_note("", "X")["fiche"], {})


@unittest.skipUnless(chemins.carte_test(), "GMW_CARTE_TEST absente : test de carte sauté")
class EtalonAganland(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from gmw import io
        cls.carte = io.charger_carte(chemins.carte_test())
        cls.etalon = etalon.lire_carte(cls.carte)

    def test_vingt_trois_sur_vingt_trois(self):
        self.assertEqual(self.etalon["bilan"], {"etats": 23, "notes": 23, "lues": 23, "nonReconnues": 0})

    def test_forme_comparable_aux_fiches(self):
        for e in self.etalon["etats"]:
            with self.subTest(e["nom"]):
                f = e["fiche"]
                self.assertTrue(f["politique"]["regime"])
                self.assertTrue(f["politique"]["lois"])
                groupes = f["scene"]["groupes"]
                self.assertEqual(round(sum(g["poids"] for g in groupes)), 100)
                for g in groupes:
                    self.assertIn(g["position"], ("pouvoir", "opposition", "reprimee", "toleree"))
                    self.assertIn(g["type"], ("milieu", "ideologique"))
                    self.assertIsNotNone(g["tendance"])
                self.assertEqual(e["avertissements"], [])

    def test_mshiris(self):
        m = next(e for e in self.etalon["etats"] if e["id"] == 24)["fiche"]
        self.assertEqual(m["politique"]["regime"], "Grand-duché de la foi d'Afin")
        self.assertEqual(m["scene"]["groupes"][0]["nom"], "Cour du grand-duc")
        self.assertEqual(m["finances"]["recettes"], 140.3)
        self.assertEqual(m["forces"]["effectif"], 3013)

    def test_jamais_dans_moteur(self):
        with tempfile.TemporaryDirectory() as d:
            cible = Path(d) / "moteur" / "etalon.json"
            r = subprocess.run([sys.executable, str(SCRIPTS / "gmw_etalon.py"), str(chemins.carte_test()),
                                "--sortie", str(cible)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 1)
            self.assertFalse(cible.exists())


if __name__ == "__main__":
    unittest.main()
