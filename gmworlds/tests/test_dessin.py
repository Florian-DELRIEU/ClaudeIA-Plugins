"""Skills drapeaux et planche-uniformes : fiches, variantes, reprise d'un drapeau (sortie SVG, sans convertisseur PNG)."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN / "commun"))
from dessin.base import Ctx, Erreur  # noqa: E402
from dessin.drapeau import DOUBLES, EMBLEMES, FONDS, FORMES, charger, dimensions, drapeau, variante  # noqa: E402

DRAPEAUX = PLUGIN / "skills" / "drapeaux"
UNIFORMES = PLUGIN / "skills" / "planche-uniformes"
NATION = DRAPEAUX / "exemples" / "nation_et_variantes.json"


def lancer(script, *args):
    return subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True, encoding="utf-8")


class Drapeaux(unittest.TestCase):
    def test_toutes_les_pieces(self):
        for t in FONDS:
            for forme in FORMES:
                ctx = Ctx()
                self.assertIn("clip-path", drapeau(ctx, {"type": t, "forme": forme, "couleurs": ["bleu", "blanc", "or"]}, 300, 200))
                self.assertEqual(ctx.warn, [])
        for e in [*EMBLEMES, *DOUBLES]:
            drapeau(Ctx(), {"emblemes": [e]}, 300, 200)

    def test_ratio(self):
        self.assertEqual(dimensions({"ratio": "1:2"}, 400, 400), (400, 200))
        self.assertEqual(dimensions({}, 930, 500), (930, 500))
        for faux in ("2/3", "0:3", "1:50"):
            with self.assertRaises(Erreur):
                dimensions({"ratio": faux}, 400, 400)

    def test_variante_et_palette(self):
        d, pal = charger(f"{NATION.name}#Étendard royal", str(NATION.parent))
        self.assertEqual(d["couleurs"], [pal["nuit"]])
        self.assertNotIn("proportions", d)
        self.assertNotIn("legende", d)
        with self.assertRaises(Erreur):
            variante(json.loads(NATION.read_text(encoding="utf-8")), "Absente")
        with self.assertRaises(Erreur):
            charger("absent.json", str(NATION.parent))

    def test_exemples(self):
        with tempfile.TemporaryDirectory() as t:
            for f in sorted((DRAPEAUX / "exemples").glob("*.json")):
                for args in (["-o", f"{t}/a.svg"], ["--planche", f"{t}/p.svg"]):
                    r = lancer(DRAPEAUX / "scripts" / "drapeaux.py", f, *args)
                    self.assertEqual((r.returncode, r.stderr), (0, ""), f.name)
            for f in sorted((UNIFORMES / "exemples").glob("*.json")):
                r = lancer(UNIFORMES / "scripts" / "planche.py", f, "-o", f"{t}/u.svg")
                self.assertEqual((r.returncode, r.stderr), (0, ""), f.name)

    def test_catalogue_des_pieces(self):
        with tempfile.TemporaryDirectory() as t:
            for script in (UNIFORMES / "scripts" / "planche.py", DRAPEAUX / "scripts" / "drapeaux.py"):
                for args in (["--liste"], ["--catalogue", f"{t}/c.svg"]):
                    r = lancer(script, *args)
                    self.assertEqual((r.returncode, r.stderr), (0, ""), f"{script.name} {args[0]}")

    def test_ports_d_arme(self):
        longues = ("fusil", "mousquet", "fusil_assaut", "fusil_laser", "fusil_energie", "fusil_pompe", "mitraillette", "mitrailleuse", "lance_grenades", "lance_flammes")
        ports = ("pied", "bretelle", "dos", "patrouille", "port_haut", "poitrine", "main")
        charge = [{"type": "bras_mecanique"}, "armure", "sac"]
        with tempfile.TemporaryDirectory() as t:
            fiche = Path(t) / "f.json"
            soldats = [{"arme": {"type": a, "porte": p}, "equipement": charge if i % 2 else []} for a in longues for i, p in enumerate(ports)]
            fiche.write_text(json.dumps({"soldats": soldats}), encoding="utf-8")
            r = lancer(UNIFORMES / "scripts" / "planche.py", fiche, "-o", f"{t}/u.svg")
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            fiche.write_text(json.dumps({"soldats": [{"arme": {"type": "sabre", "porte": "bretelle"}}]}), encoding="utf-8")
            r = lancer(UNIFORMES / "scripts" / "planche.py", fiche, "-o", f"{t}/u.svg")
            self.assertNotEqual(r.returncode, 0)

    def test_uniformes_reprennent_le_drapeau(self):
        with tempfile.TemporaryDirectory() as t:
            fiche = Path(t) / "f.json"
            fiche.write_text(json.dumps({"titre": "T", "drapeau": f"{NATION}#Pavillon de guerre",
                                         "soldats": [{"veste": {"couleur": "aurore"}, "arme": "etendard"}]}), encoding="utf-8")
            r = lancer(UNIFORMES / "scripts" / "planche.py", fiche, "-o", f"{t}/u.svg")
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            svg = (Path(t) / "u.svg").read_text(encoding="utf-8")
            self.assertTrue(re.search("#d9822b", svg))


if __name__ == "__main__":
    unittest.main()
