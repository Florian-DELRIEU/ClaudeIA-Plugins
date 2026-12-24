"""Skills gm-drapeaux, gm-armurerie et gm-planche-uniformes : fiches, variantes, reprise d'un drapeau (sortie SVG, sans convertisseur PNG)."""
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

DRAPEAUX = PLUGIN / "skills" / "gm-drapeaux"
UNIFORMES = PLUGIN / "skills" / "gm-planche-uniformes"
ARMURERIE = PLUGIN / "skills" / "gm-armurerie"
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

    def test_sens_des_detentes(self):
        """Creux vers la bouche (à droite) : le milieu de la détente est plus à gauche que ses deux bouts."""
        source = (UNIFORMES / "scripts" / "armes.py").read_text(encoding="utf-8")
        self.assertNotRegex(source, r"def pontet[\s\S]{0,900}self\.l\(")
        for f in [ARMURERIE / "exemples" / "pistolet_automatique.json", *sorted(CONCEPTS.glob("*/arme.json"))]:
            ops = [o for o in json.loads(f.read_text(encoding="utf-8"))["pieces"] if isinstance(o, list)]
            x = [float(p.split(",")[0]) for p in re.findall(r"[-\d.]+,[-\d.]+", ops[[o[0] for o in ops[:4]].index("t") + (2 if f.parent.name == "corbeau" else 1)][1])]
            self.assertLess(min(x[1:-1]), min(x[0], x[-1]), f)

    def test_catalogue_des_id(self):
        script = UNIFORMES / "scripts" / "planche.py"
        r = lancer(script, "--verifier")
        self.assertEqual((r.returncode, r.stderr), (0, ""), r.stdout)
        cherche = {"armée allemande années 1940": "tenue.allemagne.fantassin-1943", "tankiste allemand": "tenue.allemagne.tankiste-1940", "armée française 1914": "tenue.france.fantassin-1914", "tankiste américain": "tenue.etats-unis.tankiste-1944", "sten": "arme.pistolet-mitrailleur.a-tube", "bonnet de marin": "coiffe.drap.bonnet-marin", "infanterie allemande neige": "tenue.allemagne.fantassin-hiver-1943", "casque français 14-18": "casque.acier.francais-1915", "Wehrmacht": "tenue.allemagne.fantassin-1940",
                   "col ouvert": "col.ouvert.revers", "pantalon à revers": "bas.pantalon.a-revers", "manches retroussées": "manche.retroussee.coude", "manteau fourrure": "col.fourrure.large", "bottes de parachutiste": "chaussure.botte.lacee", "chevalier XIIIe siècle": "tenue.medieval.chevalier-1350",
                   "képi": "coiffe.visiere.kepi", "chapeau de cow-boy": "coiffe.feutre.chapeau-large-bord", "para britannique 1944": "tenue.royaume-uni.parachutiste-1944",
                   "uniforme américain vietnam": "casque.acier.americain-1941"}
        for q, attendu in cherche.items():
            l = [x.split(" — ")[0].strip() for x in lancer(script, "--chercher", q).stdout.splitlines() if " — " in x]
            self.assertEqual(l[0], attendu, q)
            self.assertLessEqual(len(l), 16, q)
        self.assertIn("❌", lancer(script, "--chercher", "kimono").stdout)
        self.assertIn("🟡", lancer(script, "--chercher", "fantassin polonais hiver").stdout)

    def test_id_dans_une_planche(self):
        script = UNIFORMES / "scripts" / "planche.py"
        tenues = json.loads((UNIFORMES / "catalogue" / "tenues.json").read_text(encoding="utf-8"))["tenues"]
        pieces = json.loads((UNIFORMES / "catalogue" / "pieces.json").read_text(encoding="utf-8"))["pieces"]
        place = {"coiffe": "coiffe", "veste": "veste", "jambes": "jambes", "arme": "arme"}
        liste = {"equipement": "equipement", "insigne": "insignes", "visage": "visage"}
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "f.json"

            def dessine(soldats):
                f.write_text(json.dumps({"soldats": soldats}), encoding="utf-8")
                r = lancer(script, f, "-o", f"{t}/u.svg")
                return r, (Path(t) / "u.svg").read_text(encoding="utf-8") if r.returncode == 0 else ""

            r, _ = dessine([{"tenue": x["id"]} for x in tenues])
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            r, _ = dessine([{place[k]: p["id"]} if k in place else {liste[k]: [p["id"]]} for p in pieces for k in [p["piece"].split(":")[0]] if k != "option"])
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            _, a = dessine([{"coiffe": "casque_crete", "veste": {"type": "vareuse", "col": "rabattu"}}])      # anciens noms et ID : même dessin
            _, b = dessine([{"coiffe": "casque.acier.francais-1915", "veste": {"id": "veste.vareuse.quatre-poches", "col": "col.rabattu.simple"}}])
            self.assertEqual(a, b)
            for faux in ({"veste": {"id": "veste.tunique.dolman", "col": "col.ouvert.revers"}}, {"jambes": {"id": "pantalon.droit.simple", "chaussures": "chaussure.guetre.haute"}},
                         {"veste": "casque.fer.heaume"}, {"coiffe": "casque.acier.inconnu"}, {"tenue": "casque.fer.heaume"}):
                self.assertNotEqual(dessine([faux])[0].returncode, 0, faux)

    def test_elements_de_veste(self):
        """Chaque élément se dessine sur chaque pièce de sa liste « avec », bras pendants et pliés."""
        script = UNIFORMES / "scripts" / "planche.py"
        pieces = json.loads((UNIFORMES / "catalogue" / "pieces.json").read_text(encoding="utf-8"))["pieces"]
        ids = {p["piece"]: p["id"] for p in pieces if not p.get("reglages")}
        soldats = []
        for p in pieces:
            if p["piece"].startswith("option:"):
                place, cle = p["piece"][7:].split("=")[0].split(".")
                for t in p["avec"]:
                    s = {place: {"id": ids[f"{place}:{t}"], cle: p["id"]}}
                    if p["piece"].endswith(("fermeture=plastron", "fermeture=cote", "fermeture=patte_courte")):
                        s[place]["col"] = "col.droit.ferme"          # col fermé obligatoire
                    if p["id"].startswith("poche.") and t in ("blouson", "bras_de_chemise"):
                        s[place]["bas"] = "bas.veste.hanches"
                    soldats += [s] + ([{**s, "arme": {"type": "fusil", "porte": "patrouille"}}] if cle in ("manches", "poignets") else [])
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "f.json"

            def dessine(l):
                f.write_text(json.dumps({"soldats": l}), encoding="utf-8")
                return lancer(script, f, "-o", f"{t}/u.svg")

            r = dessine(soldats)
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            for v in ({"manches": "manche.courte.simple", "poignets": "poignet.parement.droit"}, {"bas": "bas.veste.taille", "poches": "poche.plaquee.quatre"},
                      {"col": "col.ouvert.revers", "fermeture": "fermeture.ornee.plastron"}, {"id": "veste.tunique.dolman", "bas": "bas.veste.genou"}, {"poches": "col.droit.ferme"}):
                r = dessine([{"veste": v}])
                self.assertNotEqual(r.returncode, 0, v)
                self.assertNotIn("Traceback", r.stderr, v)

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
