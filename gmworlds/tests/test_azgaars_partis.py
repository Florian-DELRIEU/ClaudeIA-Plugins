"""gmworlds 0.14.0 / Azgaars 1.14.0 : la note HTML d'Azgaars affiche partis et mouvements, sans chiffres,
et ne change pas quand les sections manquent (fiche 1.1)."""
import copy
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

from _amorce import PLUGIN

RACINE = PLUGIN.parent
SCRIPTS_NOTE = RACINE / "azgaars" / "skills" / "azgaars-note" / "scripts"
SCRIPT_LIRE = RACINE / "azgaars" / "skills" / "azgaars-lire" / "scripts" / "moteur_partis.py"
FICHE = PLUGIN / "tests" / "exemples" / "24-mshiris-complet.json"


def construire():
    if str(SCRIPTS_NOTE) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_NOTE))
    import notes_depuis_moteur
    return notes_depuis_moteur.construire


def texte(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


class NoteAvecPartis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fiche = json.loads(FICHE.read_text(encoding="utf-8"))
        cls.html = construire()(cls.fiche)

    def test_sections_presentes(self):
        self.assertIn("partis", self.fiche)
        self.assertIn("mouvements", self.fiche)
        self.assertIn("Régime des partis", self.html)
        self.assertIn("Mouvements politiques", self.html)
        corps = texte(self.html).replace("&#x27;", "'")
        for p in self.fiche["partis"]["partis"]:
            self.assertIn(p["nom"], corps)
        for m in self.fiche["mouvements"]["mouvements"]:
            self.assertIn(m["nom"], corps)

    def test_sans_soutien_chiffre(self):
        # Le tableau des mouvements ne montre ni le soutien en % ni le poids d'un parti.
        i = self.html.index("Mouvements politiques")
        self.assertNotRegex(texte(self.html[i:i + 4000]).split("Population")[0], r"\d+\s*%")

    def test_absence_sans_regression(self):
        fiche = copy.deepcopy(self.fiche)
        fiche.pop("partis")
        fiche.pop("mouvements")
        for g in fiche["scene"]["groupes"]:
            g.pop("approbation", None)
            g.pop("raison", None)
        html = construire()(fiche)
        self.assertNotIn("Régime des partis", html)
        self.assertNotIn("Mouvements politiques", html)
        self.assertNotIn("Approbation du pouvoir", html)
        self.assertIn("Scène politique", html)


class LireMoteur(unittest.TestCase):
    def test_script_lire(self):
        import tempfile
        with tempfile.TemporaryDirectory() as t:
            etats = Path(t) / "etats"
            etats.mkdir()
            (etats / "24-mshiris.json").write_text(FICHE.read_text(encoding="utf-8"), encoding="utf-8")
            r = subprocess.run([sys.executable, "-I", str(SCRIPT_LIRE), "--moteur", t, "Mshiris"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Partis :", r.stdout)
            self.assertIn("Mouvements :", r.stdout)
            r = subprocess.run([sys.executable, "-I", str(SCRIPT_LIRE), "--moteur", t, "Inconnu"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            r = subprocess.run([sys.executable, "-I", str(SCRIPT_LIRE), "--moteur", t + "/absent", "24"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
