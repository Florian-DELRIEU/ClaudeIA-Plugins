"""Étape 2 : copie de fmg/, chemins et lecture seule de la carte (carte via GMW_CARTE_TEST)."""
import tempfile
import unittest
from pathlib import Path

from _amorce import LIB, PLUGIN

from gmw import chemins, io  # noqa: E402

FMG_AZGAARS = PLUGIN.parent / "azgaars" / "skills" / "azgaars-lire" / "scripts" / "fmg"


def fichiers(dossier: Path) -> dict[str, bytes]:
    return {p.relative_to(dossier).as_posix(): p.read_bytes() for p in dossier.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.name != "ORIGINE.md"}


class CopieFmg(unittest.TestCase):
    @unittest.skipUnless(FMG_AZGAARS.is_dir(), "plugin Azgaars absent à côté de gmworlds")
    def test_identique_octet_pour_octet(self):
        self.assertEqual(fichiers(LIB / "fmg"), fichiers(FMG_AZGAARS))


class Chemins(unittest.TestCase):
    def test_slug(self):
        self.assertEqual(chemins.slug("Mshiris"), "mshiris")
        self.assertEqual(chemins.slug("Ferévilia du Nord"), "ferevilia-du-nord")

    def test_moteur(self):
        m = chemins.Moteur.pour_carte("/x/Aganland/Aganland.map")
        self.assertEqual(m.etat(24, "Mshiris").as_posix(), "/x/Aganland/moteur/etats/24-mshiris.json")
        self.assertEqual(m.index.name, "index.json")

    def test_ressources(self):
        self.assertEqual(chemins.ressources(), PLUGIN / "commun")


class Fichiers(unittest.TestCase):
    def test_json_sans_bom(self):
        with tempfile.TemporaryDirectory() as d:
            p = io.ecrire_json(Path(d) / "a.json", {"nom": "Mshiris", "recettes": 140.28})
            brut = p.read_bytes()
            self.assertFalse(brut.startswith(b"\xef\xbb\xbf"))
            self.assertIn("Mshiris".encode(), brut)
            self.assertEqual(io.lire_json(p)["recettes"], 140.28)

    def test_csv_excel(self):
        with tempfile.TemporaryDirectory() as d:
            p = io.ecrire_csv(Path(d) / "t.csv", ["id", "etat"], [[24, "Mshiris"]])
            brut = p.read_bytes()
            self.assertTrue(brut.startswith(b"\xef\xbb\xbf"))
            self.assertIn(b"id;etat\r\n24;Mshiris\r\n", brut)
            self.assertEqual(io.lire_csv(p), [["id", "etat"], ["24", "Mshiris"]])
            with self.assertRaises(io.ErreurEcriture):
                io.ecrire_csv(Path(d) / "u.csv", ["a"], [["x;y"]])

    def test_refus_ecrire_une_carte(self):
        with tempfile.TemporaryDirectory() as d, self.assertRaises(io.ErreurEcriture):
            io.ecrire_json(Path(d) / "monde.map", {})


@unittest.skipUnless(chemins.carte_test(), "GMW_CARTE_TEST absente : test de carte sauté")
class CarteTest(unittest.TestCase):
    def test_lecture_seule_sans_question(self):
        carte = io.charger_carte(chemins.carte_test())
        self.assertFalse(carte.fmg.writable)
        self.assertTrue(carte.empreinte.startswith("sha256:"))
        self.assertTrue(len(carte.bloc("states")) > 1)
        for message in carte.avertissements:
            self.assertNotIn("confirm", message)
        with self.assertRaises(Exception):
            carte.fmg.save(Path(tempfile.gettempdir()) / "gmw-ne-doit-pas-exister.map")


if __name__ == "__main__":
    unittest.main()
