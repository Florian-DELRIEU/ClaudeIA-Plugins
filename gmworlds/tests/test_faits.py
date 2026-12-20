"""Étape 4 : faits calculés depuis la carte, rangs, indice de puissance, parts (carte via GMW_CARTE_TEST)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _amorce import PLUGIN

from gmw import chemins, regles, schema  # noqa: E402

SCRIPTS = PLUGIN / "commun" / "scripts"


class Regles(unittest.TestCase):
    def setUp(self):
        self.r = regles.charger()

    def test_categories(self):
        self.assertEqual(regles.categorie(100, self.r), "Grande puissance")
        self.assertEqual(regles.categorie(40, self.r), "Grande puissance")
        self.assertEqual(regles.categorie(36, self.r), "Puissance majeure")
        self.assertEqual(regles.categorie(16.8, self.r), "Puissance régionale")
        self.assertEqual(regles.categorie(14.6, self.r), "Puissance mineure")
        self.assertEqual(regles.categorie(0, self.r), "Puissance mineure")

    def test_rangs_ex_aequo_et_absents(self):
        self.assertEqual(regles.rangs({1: 10, 2: 30, 3: 10, 4: None}), {1: 2, 2: 1, 3: 2})

    def test_indice_rapporte_au_premier(self):
        c = {1: {"population": 100, "puissanceMilitaire": 50, "recettes": 10, "industrie": 1},
             2: {"population": 50, "puissanceMilitaire": 50, "recettes": 0, "industrie": 0.5}}
        i = regles.indices_puissance(c, self.r)
        self.assertEqual(i[1], 100)
        self.assertAlmostEqual(i[2], (0.5 + 1 + 0 + 0.5) / 4 * 100)

    def test_classes_de_parts(self):
        self.assertEqual(regles.classe_part(1.0, True, self.r), "unanime")
        self.assertEqual(regles.classe_part(0.6, True, self.r), "dominante")
        self.assertEqual(regles.classe_part(0.4, True, self.r), "relative")
        self.assertEqual(regles.classe_part(0.02, False, self.r), "minorite")
        self.assertEqual(regles.classe_part(0.01, False, self.r), "trace")

    def test_surcharge_par_un_profil(self):
        r = regles.charger({"format": "gmworlds-profil/1.0", "regles": {"parts": {"minorite": 0.1}}})
        self.assertEqual(r["parts"]["minorite"], 0.1)
        self.assertEqual(r["parts"]["unanime"], 0.995)            # le reste ne change pas
        self.assertEqual(regles.charger({"format": "gmworlds-profil/1.0", "id": "x"}), self.r)

    def test_categories_dans_l_echelle_du_socle(self):
        import json
        socle = json.loads((PLUGIN / "commun" / "profils" / "socle" / "profil.json").read_text(encoding="utf-8"))
        for c in self.r["puissance"]["categories"]:
            self.assertIn(c["nom"], socle["echelles"]["puissance"])

    def test_egalite_a_l_arrondi(self):
        self.assertTrue(regles.egal(22.3, 22.31, "montant", self.r))
        self.assertTrue(regles.egal(0.63, 0.6276, "fraction", self.r))
        self.assertFalse(regles.egal(0.64, 0.6276, "fraction", self.r))
        self.assertTrue(regles.egal(7.8, 7.7564, "indice", self.r))
        self.assertFalse(regles.egal(7.7, 7.7564, "indice", self.r))
        self.assertFalse(regles.egal(19, 18, "entier", self.r))


@unittest.skipUnless(chemins.carte_test(), "GMW_CARTE_TEST absente : test de carte sauté")
class FaitsAganland(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from gmw import faits, io
        cls.carte = io.charger_carte(chemins.carte_test())
        cls.faits = faits.calculer(cls.carte)
        cls.par_id = faits.par_id(cls.faits)

    def test_schema(self):
        r = schema.valider(self.faits, "faits.json", "faits")
        self.assertTrue(r.valide, r.texte())

    def test_vingt_trois_etats_identifies_par_numero(self):
        self.assertEqual(len(self.faits["etats"]), 23)
        self.assertNotIn(21, self.par_id)
        self.assertNotIn(0, self.par_id)

    def test_criteres_mshiris(self):
        m = self.par_id[24]
        self.assertEqual(m["nom"], "Mshiris")
        self.assertEqual(m["finances"]["recettes"], 140.28)
        self.assertEqual(m["finances"]["rangRecettes"], 16)
        self.assertEqual(m["finances"]["solde"], -16.51)
        self.assertEqual(m["finances"]["rangSolde"], 23)
        self.assertEqual(m["forces"]["effectif"], 3013)
        self.assertEqual(m["forces"]["regiments"], 4)
        self.assertEqual(round(m["forces"]["partDepenses"], 2), 0.63)
        self.assertEqual(m["puissance"]["indice"], 7.8)          # 7,7 dans la note (carte plus ancienne)
        self.assertEqual(m["puissance"]["categorie"], "Puissance mineure")
        self.assertEqual(m["statut"], "en-guerre")
        self.assertEqual([c["classe"] for c in m["cultures"]], ["unanime"])

    def test_premier_du_monde_vaut_100(self):
        premier = min(self.faits["etats"], key=lambda e: e["puissance"]["rang"])
        self.assertEqual((premier["nom"], premier["puissance"]["indice"]), ("Ferevilia", 100.0))

    def test_parts_et_classes(self):
        for e in self.faits["etats"]:
            for liste in ("cultures", "religions"):
                self.assertAlmostEqual(sum(c["part"] for c in e[liste]), 1, places=2)
                self.assertIn(e[liste][0]["classe"], ("unanime", "dominante", "relative"))

    def test_categories_egales_a_celles_des_23_notes(self):
        """Les seuils de regles.json sont déduits des 23 notes : même catégorie pour chaque État."""
        from gmw import etalon
        notes = {e["id"]: e["fiche"]["synthese"]["puissance"]["categorie"] for e in etalon.lire_carte(self.carte)["etats"]}
        for i, f in self.par_id.items():
            with self.subTest(f["nom"]):
                self.assertEqual(f["puissance"]["categorie"], notes[i])

    def test_avertissement_de_version_une_seule_fois(self):
        # « plus récente » ou « plus ancienne » que la bibliothèque, selon la carte de test ; jamais deux fois
        versions = [a for a in self.faits["avertissements"] if a.startswith("Carte en version")]
        supportee = self.carte.fmg.version_status == "supported"
        self.assertEqual(len(versions), 0 if supportee else 1)

    def test_script_ecrit_faits_json_sans_toucher_la_carte(self):
        avant = self.carte.empreinte
        with tempfile.TemporaryDirectory() as d:
            sortie = subprocess.run([sys.executable, str(SCRIPTS / "gmw_faits.py"), str(chemins.carte_test()),
                                     "--moteur", d], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(sortie.returncode, 0, sortie.stdout + sortie.stderr)
            self.assertTrue(schema.valider_fichier(Path(d) / "faits.json", "faits").valide)
        from gmw import io
        self.assertEqual(io.empreinte_fichier(chemins.carte_test()), avant)


if __name__ == "__main__":
    unittest.main()
