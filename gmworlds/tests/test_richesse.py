"""gmworlds 0.11.0 : repères de richesse (V16, V17), qui décide les lois (V18), organes connus (V11),
profils plus variés (organes législatifs décrits pour chaque régime)."""
import json
import subprocess
import sys
import unittest

from _amorce import PLUGIN

from gmw import profils, regles  # noqa: E402
from test_verif import BaseVerif, SCRIPTS  # noqa: E402

PROFILS = PLUGIN / "commun" / "profils"


class Reperes(unittest.TestCase):
    def test_palier_selon_la_population(self):
        r = regles.charger()
        self.assertEqual(regles.richesse(100_000, r)["groupesMin"], 5)
        self.assertEqual(regles.richesse(376_833, r)["palier"], "État moyen")
        geant = regles.richesse(7_128_830, r)
        self.assertEqual((geant["groupesMin"], geant["groupesMax"], geant["atoutsMin"]), (12, 16, 7))

    def test_ajustement_du_profil(self):
        resolu = profils.resoudre(["ere-industrielle"])
        r = regles.charger({"regles": resolu["regles"]})
        self.assertEqual(regles.richesse(2_714_407, r)["groupesMin"], 11)
        r = regles.charger({"regles": profils.resoudre(["moyen-age"])["regles"]})
        self.assertEqual(regles.richesse(2_714_407, r)["groupesMin"], 9)

    def test_sans_cle_richesse_aucun_repere(self):
        self.assertEqual(regles.richesse(1_000_000, {"puissance": {}}), {})


class ReglesRichesse(BaseVerif):
    def test_V16_trop_peu_de_groupes(self):
        r = self.monde.verifier()
        self.assertIn("V16", r.regles("avertissement"))          # l'exemple n'a que 2 groupes
        self.assertNotIn("V16", r.regles("erreur"))

    def test_V16_fourchette_respectee(self):
        def f(fiche):
            fiche["scene"]["groupes"] = [
                {"id": "bourgeoisie", "nom": f"Groupe {i}", "type": "ideologique" if i == 0 else "milieu",
                 "orientation": "…", "poids": 100 / 8 if i else 100 - 7 * 100 / 8, "tendance": "→",
                 "position": "pouvoir" if i == 0 else "opposition"} for i in range(8)]
        r = self.changer(f)
        self.assertNotIn("V16", r.regles())

    def test_V17_atouts_et_fragilites(self):
        r = self.changer(lambda f: f["synthese"].update(atouts=["Un seul."], fragilites=["a", "b", "c", "d"]))
        messages = [c.message for c in r.avertissements if c.regle == "V17"]
        self.assertEqual(len(messages), 1)
        self.assertIn("atout", messages[0])

    def test_V18_qui_decide_les_lois(self):
        r = self.changer(lambda f: f["politique"].__setitem__("legislatif", {"organe": "Diète"}))
        self.assertIn("V18", r.regles("avertissement"))
        r = self.changer(lambda f: f["politique"]["legislatif"].__setitem__("role", "Vote les lois."))
        self.assertNotIn("V18", r.regles())

    def test_V11_organe_inconnu(self):
        profil = json.loads(self.monde.m.profil.read_text(encoding="utf-8"))
        profil["legislatifs"] = [{"id": "parlement-censitaire", "nom": "Parlement censitaire"}]
        self.monde.m.profil.write_text(json.dumps(profil, ensure_ascii=False), encoding="utf-8")
        r = self.changer(lambda f: f["politique"].__setitem__(
            "organes", [{"id": "chambre-des-lanternes", "nom": "Chambre", "nature": "…", "role": "…"}]))
        self.assertTrue(any("organe" in c.message for c in r.avertissements if c.regle == "V11"))

    def test_schema_1_1_et_fiche_1_0(self):
        def f(fiche):
            fiche["format"] = "gmworlds-etat/1.1"
            fiche["politique"]["organes"] = [{"nom": "Résidence", "nature": "…", "role": "…"}]
            fiche["politique"]["glossaire"] = [{"terme": "Cens", "definition": "…"}]
        r = self.changer(f)
        self.assertNotIn("V01", r.regles())
        r = self.changer(lambda fiche: fiche.__setitem__("format", "gmworlds-etat/1.0"))
        r = self.changer(lambda fiche: [fiche["politique"].pop(k) for k in ("organes", "glossaire")])
        self.assertNotIn("V01", r.regles())          # une fiche 1.0 reste valide

    def test_script_reperes(self):
        sortie = subprocess.run([sys.executable, str(SCRIPTS / "gmw_section.py"), str(self.monde.m.dossier), "24",
                                 "scene", "--reperes"], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(sortie.returncode, 0, sortie.stdout + sortie.stderr)
        self.assertEqual(json.loads(sortie.stdout)["palier"], "État moyen")


class VarieteDesProfils(unittest.TestCase):
    def test_chaque_organe_cite_est_decrit(self):
        for chemin in PROFILS.glob("*/*/profil.json"):
            d = json.loads(chemin.read_text(encoding="utf-8"))
            decrits = {l["id"] for l in d.get("legislatifs", [])}
            for leg in d.get("legislatifs", []):
                for champ in ("nature", "composition", "designation", "role"):
                    self.assertTrue(leg.get(champ), f"{chemin} › {leg['id']} : {champ}")
            cites = {x for r in d.get("regimes", []) for x in r.get("legislatifs", [])}
            self.assertEqual(cites - decrits, set(), str(chemin))

    def test_variete_minimale(self):
        for nom in ("ere-industrielle", "age-moderne", "antiquite", "moyen-age", "guerres-mondiales",
                    "contemporain", "espace", "warhammer-40k"):
            r = profils.resoudre([nom])
            self.assertGreaterEqual(len(r["regimes"]), 9, nom)
            self.assertGreaterEqual(len(r["lois"]), 9, nom)
            self.assertGreaterEqual(len(r["groupes"]), 13, nom)
            self.assertTrue(r.get("glossaire"), nom)
        fantasy = profils.resoudre(["moyen-age", "genres/fantasy"])
        self.assertGreaterEqual(len(fantasy["regimes"]), 17)


if __name__ == "__main__":
    unittest.main()
