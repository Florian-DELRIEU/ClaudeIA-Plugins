"""Étape 16 : descriptions de skills < 1 024 caractères (gmworlds, Azgaars), frontières, ordre de lecture de la banque."""
import re
import tempfile
import unittest
from pathlib import Path

from _amorce import PLUGIN

from gmw import banque, chemins  # noqa: E402

LIMITE = 1024
DEPOT = PLUGIN.parent


def description(skill_md: Path) -> str:
    m = re.search(r"^description:\s*(.+?)(?=^\w[\w-]*:|^---)", skill_md.read_text(encoding="utf-8"), re.S | re.M)
    return m.group(1).strip() if m else ""


class Descriptions(unittest.TestCase):
    def test_toutes_les_descriptions_sous_la_limite(self):
        fichiers = sorted(DEPOT.glob("*/skills/*/SKILL.md"))
        self.assertGreater(len(fichiers), 10)
        for f in fichiers:
            d = description(f)
            self.assertTrue(d, f"{f}: pas de description")
            self.assertLess(len(d), LIMITE, f"{f.parent.name}: {len(d)} caractères")

    def test_gmworlds_dit_qui_fait_quoi(self):
        d = description(PLUGIN / "skills" / "gmworlds-moteur" / "SKILL.md")
        for mot in ("Azgaars", "jdr:gm-worlds"):
            self.assertIn(mot, d)


class Frontieres(unittest.TestCase):
    def test_frontieres_et_banque_documentees_et_recopiees(self):
        ref = PLUGIN / "commun" / "references"
        texte = (ref / "frontieres.md").read_text(encoding="utf-8")
        for mot in ("gmworlds", "jdr:gm-worlds", "azgaars-economie", "gmworlds-economie", "Décrire et décider", "Modifier la carte", "Tirer un événement"):
            self.assertIn(mot, texte)
        self.assertIn("docs/", (ref / "banque.md").read_text(encoding="utf-8"))
        copie = PLUGIN / "skills" / "gmworlds-moteur" / "references"
        for nom in ("frontieres.md", "banque.md"):
            self.assertEqual((ref / nom).read_bytes(), (copie / nom).read_bytes())


class OrdreBanque(unittest.TestCase):
    def test_moteur_banque_avant_docs_sans_rien_supprimer(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            carte = base / "monde.map"
            carte.write_bytes(b"")
            (base / "docs").mkdir()
            (base / "docs" / "relations.csv").write_text("docs", encoding="utf-8")
            self.assertEqual(banque.dossier_banque(carte=carte), base / "docs")          # repli
            (base / "moteur" / "banque").mkdir(parents=True)
            (base / "moteur" / "banque" / "relations.csv").write_text("moteur", encoding="utf-8")
            self.assertEqual(banque.dossier_banque(carte=carte), base / "moteur" / "banque")   # bascule
            self.assertEqual((base / "docs" / "relations.csv").read_text(encoding="utf-8"), "docs")   # docs/ intact

    def test_matrices_generees_lues_dans_tableaux(self):
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            carte = base / "monde.map"
            carte.write_bytes(b"")
            (base / "moteur" / "tableaux").mkdir(parents=True)
            (base / "moteur" / "tableaux" / "relations.csv").write_text("genere", encoding="utf-8")
            self.assertEqual(banque.dossier_banque(carte=carte), base / "moteur" / "tableaux")   # matrices seules
            (base / "moteur" / "banque").mkdir()
            (base / "moteur" / "banque" / "personnages.md").write_text("p", encoding="utf-8")
            dossier = banque.dossier_banque(carte=carte)
            self.assertEqual(dossier, base / "moteur" / "banque")
            self.assertEqual(banque.fichier(dossier, "relations.csv"), base / "moteur" / "tableaux" / "relations.csv")
            (base / "docs").mkdir()
            (base / "docs" / "relations.csv").write_text("docs", encoding="utf-8")
            self.assertEqual(banque.dossier_banque(carte=carte), base / "docs")   # banque de Florian avant le généré


if __name__ == "__main__":
    unittest.main()
