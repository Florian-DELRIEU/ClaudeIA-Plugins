"""Skill gm-vehicules : exemples, variantes, camouflages, catalogue et erreurs (sortie SVG)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "gm-vehicules"
SCRIPT = SKILL / "scripts" / "vehicules.py"
EXEMPLES = sorted((SKILL / "exemples").glob("*.json"))


def lancer(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")


class Vehicules(unittest.TestCase):
    def ok(self, *args):
        r = lancer(*args)
        self.assertEqual((r.returncode, r.stderr), (0, ""), f"{args} {r.stdout}")
        return r.stdout

    def test_exemples_variantes_habillages(self):
        self.assertGreaterEqual(len(EXEMPLES), 9)
        self.ok("--verifier", *EXEMPLES)
        with tempfile.TemporaryDirectory() as t:
            self.ok("--comparer", *EXEMPLES, "-o", f"{t}/c.svg")
            for f in EXEMPLES:
                d = json.loads(f.read_text(encoding="utf-8"))
                self.assertTrue(any(k in json.dumps(d["profil"]) for k in ('"+l"', '"+v"', '"+n"')), f"{f.name} : aucun détail")
                self.ok(f, "-o", f"{t}/a.svg")
                for v in d.get("variantes", {}):
                    self.ok(f, "--variante", v, "--vue", "simple", "-o", f"{t}/a.svg")
                for h in d.get("habillages", {}):
                    self.ok(f, "--habillage", h, "--vue", "detail", "-o", f"{t}/a.svg")
                self.ok(f, "--vue", "silhouette", "-o", f"{t}/s.svg")

    def test_armement(self):
        vci = SKILL / "exemples" / "vci_8x8.json"
        with tempfile.TemporaryDirectory() as t:
            for variante, vus, absents in ((None, ["30 mm", "7,62 mm", "2 × 150 mm"], ["12,7 mm"]), ("Transport à mitrailleuse téléopérée", ["12,7 mm"], ["7,62 mm"]), ("Ambulance", ["aucun"], ["Cercles"])):
                self.ok(vci, *(["--variante", variante] if variante else []), "-o", f"{t}/a.svg")
                svg = (Path(t) / "a.svg").read_text(encoding="utf-8")
                for m in vus:
                    self.assertIn(m, svg)
                for m in absents:
                    self.assertNotIn(m, svg)
        for f in EXEMPLES:
            d = json.loads(f.read_text(encoding="utf-8"))
            if d["famille"] != "roues":
                self.assertTrue(d.get("armes"), f.name)

    def test_trois_vues(self):
        with tempfile.TemporaryDirectory() as t:
            for f in EXEMPLES:
                d = json.loads(f.read_text(encoding="utf-8"))
                for args in ([], *(["--variante", v] for v in d.get("variantes", {}))):
                    self.ok(f, "--vues", *args, "-o", f"{t}/a.svg")
                svg = (Path(t) / "a.svg").read_text(encoding="utf-8")
                for m in ("Profil", "Face", "Dessus", f"{d['largeur'] / 1000:.2f} m".replace(".", ",")):
                    self.assertTrue(m in svg, f"{f.name} : {m}")
            f = Path(t) / "f.json"
            for faux in ({**d, "largeur": 9000}, {**d, "profil": {"pieces": [{"symetrie": [["p", ["cercle", 0, 0, 5], "caisse"]]}]}}):
                f.write_text(json.dumps(faux), encoding="utf-8")
                self.assertNotEqual(lancer("--verifier", f).returncode, 0)
            f.write_text(json.dumps({k: v for k, v in d.items() if k != "dessus"}), encoding="utf-8")
            self.assertIn("dessus", lancer(f, "--vues", "-o", f"{t}/b.svg").stderr)

    def test_gabarit_de_la_methode(self):
        texte = (SKILL / "references" / "methode.md").read_text(encoding="utf-8")
        bloc = texte.split("```json\n", 1)[1].split("```", 1)[0]
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "gabarit.json"
            f.write_text(bloc, encoding="utf-8")
            self.ok("--verifier", f)
            self.ok(f, "-o", f"{t}/a.svg")

    def test_trois_schemas(self):
        char = SKILL / "exemples" / "char_moyen_1943.json"
        with tempfile.TemporaryDirectory() as t:
            for args, mot in (([], "Caractéristiques"), (["--schema", "presentation"], "Caractéristiques"), (["--schema", "generale"], "vue générale"), (["--schema", "technique"], "vue technique")):
                self.ok(char, *args, "-o", f"{t}/a.svg")
                self.assertTrue(mot in (Path(t) / "a.svg").read_text(encoding="utf-8"), args)

    def test_coupe(self):
        char = SKILL / "exemples" / "char_moyen_1943.json"
        d = json.loads(char.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as t:
            self.ok(char, "--coupe", "-o", f"{t}/a.svg")
            svg = (Path(t) / "a.svg").read_text(encoding="utf-8").replace("\u00a0", " ")
            for r in d["coupe"]["reperes"]:
                self.assertTrue(r[2].split(",")[0] in svg, r[2])
            self.assertIn("Équipage", svg)
            self.assertNotEqual(lancer(SKILL / "exemples" / "vci_8x8.json", "--coupe", "-o", f"{t}/b.svg").returncode, 0)
            f = Path(t) / "f.json"
            for coupe in ({"pieces": [{"du_profil": ["absent"]}]}, {**d["coupe"], "reperes": [[0, 0, "x", "cuisine", "haut"]]}, {"pieces": [{"id": "coupe.blindage", "epaisseurs": [10]}]}):
                f.write_text(json.dumps({**d, "coupe": coupe}), encoding="utf-8")
                self.assertIn("Erreur", lancer(f, "--coupe", "-o", f"{t}/a.svg").stderr)
            f.write_text(json.dumps({**d, "estime": True}), encoding="utf-8")
            self.ok(f, "-o", f"{t}/a.svg")
            self.assertIn("≈ 6,72 m", (Path(t) / "a.svg").read_text(encoding="utf-8"))

    def test_catalogue(self):
        with tempfile.TemporaryDirectory() as t:
            self.ok("--apercu", "-o", f"{t}/a.svg")
        ids = [l.split(" — ")[0] for l in self.ok("--index").splitlines()]
        self.assertEqual(len(ids), len(set(ids)))
        for i in ids:
            if not i.startswith("vehicule."):
                self.assertIn(i, self.ok("--fiche", i))
        attendus = {"roue de camion": "roue.pneu.route", "camouflage hiver": "camo.hiver.badigeon", "jerrican": "equipement.jerrican", "frein de bouche": "canon.char.frein",
                    "char léger": "vehicule.char-leger-1936", "camouflage 1917": "camo.peint.1917", "citerne": "equipement.citerne", "canon napoléonien": "canon.bouche.bronze"}
        for q, a in attendus.items():
            self.assertEqual(self.ok("--chercher", q).splitlines()[1].split(" — ")[0].strip(), a, q)
        self.assertIn("❌", self.ok("--chercher", "trébuchet"))

    def test_refus(self):
        base = json.loads(EXEMPLES[0].read_text(encoding="utf-8"))
        pieces = lambda *p: {**base, "groupes": [], "variantes": {}, "profil": {"pieces": list(p)}}
        faux = [{"id": "x"}, {**base, "famille": "avion"}, pieces({"id": "roue.inconnue"}), pieces({"id": "equipement.phare", "taille": 3}), pieces(["z", "M0,0"]),
                pieces(["p", "m0,0l5,5", "caisse"]), pieces(["p", ["rect", 0, -10, 10, 10], "couleur-absente"]), {**base, "groupes": ["absent"]}, {**base, "armes": [{"nom": "canon"}]}, {**base, "armes": [{"nom": "canon", "calibre": 75, "groupe": "absent"}]}]
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "f.json"
            for d in faux:
                f.write_text(json.dumps(d), encoding="utf-8")
                r = lancer(f, "-o", f"{t}/a.svg")
                self.assertNotEqual(r.returncode, 0, str(d)[:80])
                self.assertIn("Erreur", r.stderr)
            f.write_text(json.dumps({**base, "habillages": {"X": {"groupes": []}}}), encoding="utf-8")
            self.assertNotEqual(lancer(f, "--habillage", "X", "-o", f"{t}/a.svg").returncode, 0)
            f.write_text(json.dumps({**base, "longueur": 12000}), encoding="utf-8")
            self.assertIn("longueur", lancer("--verifier", f).stdout)


if __name__ == "__main__":
    unittest.main()
