"""Skills drapeaux, armurerie et planche-uniformes : fiches, variantes, reprise d'un drapeau (sortie SVG, sans convertisseur PNG)."""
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
ARMURERIE = PLUGIN / "skills" / "armurerie"
CONCEPTS = PLUGIN.parent / "lore-perso" / "skills" / "lore-perso" / "concepts" / "armes"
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
        longues = ("fusil", "mousquet", "fusil_levier", "fusil_barillet", "fusil_semi", "fusil_compact", "fusil_assaut", "fusil_laser", "fusil_energie", "fusil_pompe", "mitraillette", "mitrailleuse", "lance_grenades", "lance_flammes")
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

    def test_armes_blanches(self):
        lames = ("sabre", "epee", "glaive", "rapiere", "sabre_abordage", "machette", "couteau", "poignard_tranchee", "hache", "masse", "epee_chaine", "lame_energie")
        soldats = [{"arme": {"type": a, "porte": p, "orne": k}} for a in lames for p in ("main", "fourreau", "dos", "sol", "canne", "garde") for k in (False, True)]
        soldats += [{"arme": {"type": a, "porte": p}, "equipement": e} for a in ("epee", "sabre", "couteau") for p in ("pommeau", "main") for e in ([], ["bouclier"], [{"type": "bras_mecanique"}, "armure"])]
        soldats.append({"arme": ["sabre", "pistolet"]})
        soldats += [{"arme": {"type": a, "porte": p}} for a in ("pelle", "massue") for p in ("main", "fourreau")] + [{"arme": {"type": a, "orne": True}} for a in ("lance", "hallebarde")]
        soldats.append({"arme": {"type": "sabre", "droit": True}})
        with tempfile.TemporaryDirectory() as t:
            fiche = Path(t) / "f.json"
            fiche.write_text(json.dumps({"soldats": soldats}), encoding="utf-8")
            r = lancer(UNIFORMES / "scripts" / "planche.py", fiche, "-o", f"{t}/u.svg")
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            self.assertNotIn("rotate(0.0)", (Path(t) / "u.svg").read_text(encoding="utf-8"))

    def test_orne_garde_la_silhouette(self):
        code = ("import sys;sys.path.insert(0,sys.argv[1]);from dessin.base import *;import armes;"
                "r=[];\nfor n in ('sabre','epee','glaive','rapiere','sabre_abordage','machette','couteau','poignard_tranchee','hache','masse','epee_chaine','lame_energie','lance','hallebarde'):"
                "\n  v=[]\n  for k in (False,True):\n    c=Ctx();_,l,_,_=armes.arme(c,{'type':n,'orne':k});v.append((l,c.lame))\n  assert v[0]==v[1],n")
        r = subprocess.run([sys.executable, "-c", code, str(UNIFORMES / "scripts")], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_casques_modeles(self):
        camo = {"camo": ["olive", "kaki", "feldgrau"], "style": "taches"}
        c = [{"type": "casque_acier", "modele": m, "couleur": k} for m in ("1916", "1935") for k in ("feldgrau", camo)] + [{"type": "casque_bol", "modele": m, "plumes": "noir"} for m in ("sovietique", "italien", "japonais")]
        c += [{"type": t, "couleur": k, **f} for t in ("casque_rond", "casque_plat", "casque_para", "casque_crete") for k in ("olive", camo) for f in ({}, {} if t == "casque_crete" else {"filet": "noir"})]
        c += [{"type": "chapka", "rabattue": True}, {"type": "papakha", "haute": True, "fond": "rouge"}, {"type": "casquette_souple", "couvre_nuque": "sable"}]
        with tempfile.TemporaryDirectory() as t:
            fiche = Path(t) / "f.json"
            fiche.write_text(json.dumps({"soldats": [{"coiffe": x} for x in c]}), encoding="utf-8")
            r = lancer(UNIFORMES / "scripts" / "planche.py", fiche, "-o", f"{t}/u.svg")
            self.assertEqual((r.returncode, r.stderr), (0, ""))

    def test_armurerie(self):
        script = ARMURERIE / "scripts" / "armurerie.py"
        fiches = sorted((ARMURERIE / "exemples").glob("*.json")) + sorted(CONCEPTS.glob("*/arme.json"))
        self.assertGreaterEqual(len(fiches), 2)
        r = lancer(script, "--verifier", *fiches)
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        with tempfile.TemporaryDirectory() as t:
            r = lancer(script, "--comparer", *fiches, "-o", f"{t}/c.svg")
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            for f in fiches:
                d = json.loads(f.read_text(encoding="utf-8"))
                for args in ([], ["--vue", "detail"], ["--vue", "simple"], ["--vue", "silhouette"], *(["--habillage", h] for h in d.get("habillages", {}))):
                    r = lancer(script, f, *args, "-o", f"{t}/a.svg")
                    self.assertEqual((r.returncode, r.stderr), (0, ""), f"{f} {args}")
            # une fiche portée dans une planche, dans toutes les positions, sans déborder sur la palette de la planche
            ports = {"longue": ("pied", "bretelle", "dos", "patrouille", "port_haut", "main"), "assaut": ("bretelle", "dos", "patrouille", "port_haut", "main"),
                     "poing": ("main",), "blanche": ("pommeau", "sol", "canne", "garde", "dos", "fourreau")}
            soldats = [{"arme": {"fiche": str(f), "porte": p}} for f in fiches for p in ports[json.loads(f.read_text(encoding="utf-8"))["port"]]]
            q = Path(t) / "f.json"
            q.write_text(json.dumps({"palette": {"fer": "#ff00ff"}, "armes": [{"fiche": str(f)} for f in fiches], "soldats": soldats}), encoding="utf-8")
            r = lancer(UNIFORMES / "scripts" / "planche.py", q, "-o", f"{t}/u.svg")
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            self.assertNotIn("#ff00ff", (Path(t) / "u.svg").read_text(encoding="utf-8"))
            for faux in ({"id": "x"}, {**json.loads(fiches[0].read_text(encoding="utf-8")), "pieces": [["z", "M0,0"]]}):
                q.write_text(json.dumps(faux), encoding="utf-8")
                self.assertNotEqual(lancer(script, q, "-o", f"{t}/a.svg").returncode, 0)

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
