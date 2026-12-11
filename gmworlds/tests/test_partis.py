"""gmworlds 0.12.0 : partis et mouvements (schémas 1.2), niveaux d'influence, somme des poids « environ 100 »,
données de profil (régimes › partis, mouvements)."""
import unittest

from _amorce import PLUGIN

from gmw import dependances, profils, regles  # noqa: E402
from test_verif import BaseVerif  # noqa: E402

EPOQUES = ["antiquite", "moyen-age", "age-moderne", "ere-industrielle", "guerres-mondiales", "contemporain", "espace"]
PILES = [[e] for e in EPOQUES] + [["ere-industrielle", "genres/fantasy"], ["espace", "univers/warhammer-40k"]]
MODES = {"interdits", "unique", "factions-tolerees", "restreint", "libre"}


def groupes(poids):
    return [{"id": f"g{i}", "nom": f"Groupe {i}", "type": "ideologique" if i == 0 else "milieu", "orientation": "…",
             "poids": p, "tendance": "→", "position": "pouvoir" if i == 0 else "opposition"}
            for i, p in enumerate(poids)]


class Niveaux(unittest.TestCase):
    def test_seuils(self):
        r = regles.charger()
        attendu = {0: "infime", 0.5: "infime", 0.99: "infime", 1: "marginal", 4: "marginal", 5: "influent",
                   19: "influent", 20: "puissant", 39: "puissant", 40: "dominant", 80: "dominant"}
        for poids, niveau in attendu.items():
            self.assertEqual(regles.niveau_du_poids(poids, r), niveau, poids)

    def test_fourchettes(self):
        r = regles.charger()
        self.assertEqual(regles.fourchette_du_niveau("influent", r), (5.0, 20.0))
        self.assertEqual(regles.fourchette_du_niveau("dominant", r), (40.0, None))
        self.assertIsNone(regles.fourchette_du_niveau("inconnu", r))

    def test_tolerance_un_point_par_infime_au_plus_cinq(self):
        r = regles.charger()
        self.assertEqual(regles.tolerance_somme(groupes([60, 40]), r), 0.5)
        self.assertEqual(regles.tolerance_somme(groupes([60, 38, 0.5, 0.5]), r), 2.5)
        self.assertEqual(regles.tolerance_somme(groupes([50, 30] + [0.5] * 8), r), 5)

    def test_les_infimes_ne_comptent_pas(self):
        r = regles.charger()
        self.assertEqual(len(regles.groupes_comptes(groupes([60, 30, 8, 0.5, 0.5]), r)), 3)

    def test_mouvements_par_taille(self):
        r = regles.charger()
        self.assertEqual((regles.richesse(100_000, r)["mouvementsMin"], regles.richesse(100_000, r)["mouvementsMax"]), (1, 2))
        self.assertEqual(regles.richesse(7_128_830, r)["mouvementsMax"], 6)

    def test_approbations_sans_chiffres(self):
        r = regles.charger()
        liste = r["scene"]["approbations"]["liste"]
        self.assertEqual([a["id"] for a in liste],
                         ["radical", "hostile", "mecontent", "neutre", "satisfait", "favorable", "loyal"])
        self.assertFalse(any(isinstance(v, (int, float)) for a in liste for v in a.values()))


class Verificateur(BaseVerif):
    def scene(self, poids):
        return lambda f: f["scene"].__setitem__("groupes", groupes(poids))

    def test_somme_a_100_et_infimes_tolerees(self):
        self.assertNotIn("V05", self.changer(self.scene([60, 30, 10])).regles())
        self.assertNotIn("V05", self.changer(self.scene([60, 30, 10, 0.5, 0.5, 0.5])).regles())     # 101,5 : 3 infimes
        self.assertIn("V05", self.changer(self.scene([60, 30, 12])).regles("erreur"))             # 102 sans infime

    def test_somme_hors_plage(self):
        self.assertIn("V05", self.changer(self.scene([60, 30, 10] + [0.5] * 12)).regles("erreur"))   # 106 > 100 + 5

    def test_niveau_et_poids_se_verifient(self):
        def f(fiche):
            fiche["scene"]["groupes"] = groupes([60, 30, 10])
            fiche["scene"]["groupes"][2]["niveau"] = "puissant"
        r = self.changer(f)
        self.assertTrue(any("niveau puissant" in c.message for c in r.erreurs if c.regle == "V05"))

        def g(fiche):
            fiche["scene"]["groupes"] = groupes([60, 30, 10])
            fiche["scene"]["groupes"][2]["niveau"] = "influent"
        self.assertNotIn("V05", self.changer(g).regles())

    def test_V16_les_infimes_ne_comptent_pas(self):
        poids = [20, 15, 15, 12, 12, 10, 8, 5.5] + [0.5] * 5          # 8 groupes + 5 infimes = 100
        r = self.changer(self.scene(poids))
        self.assertNotIn("V05", r.regles())
        self.assertNotIn("V16", r.regles())

    def test_schema_partis_et_mouvements(self):
        def f(fiche):
            fiche["scene"]["groupes"] = groupes([60, 30, 10])
            fiche["scene"]["groupes"][1].update(approbation="mecontent", raison="Le suffrage reste censitaire.", niveau="puissant")
            meta = {"source": "jugement", "generation": 1}
            fiche["partis"] = {"meta": meta, "modePartis": "restreint", "electionsAns": 5, "partis": [
                {"id": "union", "nom": "Union", "forme": "parti", "groupes": ["g0", "g2"], "position": "pouvoir"}]}
            fiche["mouvements"] = {"meta": meta, "mouvements": [
                {"id": "republicain", "nom": "Cercles", "type": "republicain", "categorie": "ideologique",
                 "orientation": "…", "demandes": [{"domaine": "suffrage", "option": "universel"}], "soutien": 12,
                 "radicalisme": "agitateur", "tendance": "↑", "position": "toleree",
                 "pressions": [{"groupe": "g1", "effet": "renforce", "intensite": 3, "pourquoi": "…"}]}]}
        r = self.changer(f)
        self.assertNotIn("V01", r.regles(), r.texte())

    def test_schema_refuse_les_valeurs_inconnues(self):
        def f(fiche):
            fiche["scene"]["groupes"] = groupes([60, 30, 10])
            fiche["scene"]["groupes"][1]["approbation"] = 3            # un chiffre à la place d'un nom
        self.assertIn("V01", self.changer(f).regles("erreur"))

        def g(fiche):
            fiche["partis"] = {"meta": {"source": "jugement", "generation": 1}, "modePartis": "multipartisme", "partis": []}
        self.assertIn("V01", self.changer(g).regles("erreur"))

        def h(fiche):
            fiche["mouvements"] = {"meta": {"source": "jugement", "generation": 1}, "mouvements": [
                {"nom": "X", "type": "x", "categorie": "ideologique", "orientation": "…", "soutien": 5,
                 "radicalisme": "violent", "tendance": "→"}]}
        self.assertIn("V01", self.changer(h).regles("erreur"))


class Domaines(unittest.TestCase):
    def test_partis_apres_scene_avant_personnages(self):
        ids = [d["id"] for d in dependances.a_refaire("scene.groupes")]
        self.assertEqual(ids, ["partis", "personnages", "synthese"])

    def test_regime_refait_partis_apres_scene(self):
        ids = [d["id"] for d in dependances.a_refaire("politique.regime")]
        self.assertLess(ids.index("scene"), ids.index("partis"))
        self.assertLess(ids.index("partis"), ids.index("personnages"))

    def test_une_loi_refait_partis(self):
        self.assertIn("partis", [d["id"] for d in dependances.a_refaire("politique.lois")])


class DonneesDeProfil(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.resolus = {tuple(p): profils.resoudre(p) for p in PILES}

    def test_chaque_regime_a_ses_partis(self):
        for pile, resolu in self.resolus.items():
            for regime in resolu["regimes"]:
                with self.subTest(pile=pile, regime=regime["id"]):
                    p = regime["partis"]
                    self.assertTrue(p["modes"] and set(p["modes"]) <= MODES)
                    self.assertIn(p["defaut"], p["modes"])
                    self.assertIn("elections", p)
                    if p["modes"] == ["interdits"]:
                        self.assertEqual(p.get("max"), 0)
                    if p["modes"] == ["unique"]:
                        self.assertEqual(p.get("max"), 1)
                    if p["elections"] is not None:
                        self.assertGreaterEqual(p["elections"], 1)

    def test_antiquite_et_moyen_age_seulement_des_factions(self):
        for pile in (("antiquite",), ("moyen-age",)):
            for regime in self.resolus[pile]["regimes"]:
                self.assertFalse({"restreint", "libre"} & set(regime["partis"]["modes"]), regime["id"])

    def test_vocabulaire_des_partis(self):
        for pile, resolu in self.resolus.items():
            self.assertTrue(resolu["partis"]["formes"], pile)
        self.assertIn("conseil de maisons", self.resolus[("ere-industrielle", "genres/fantasy")]["partis"]["formes"])

    def test_types_de_mouvements_sont_coherents(self):
        seuils = regles.charger()["mouvements"]["seuils"]
        for pile, resolu in self.resolus.items():
            groupes_ = {g["id"] for g in resolu["groupes"]}
            lois = {l["domaine"]: {o["id"] for o in l["options"]} for l in resolu["lois"]}
            ids = [m["id"] for m in resolu["mouvements"]]
            self.assertEqual(len(ids), len(set(ids)), pile)
            self.assertGreaterEqual(len(ids), 4, pile)
            for m in resolu["mouvements"]:
                with self.subTest(pile=pile, mouvement=m["id"]):
                    self.assertIn(m["categorie"], seuils)
                    if m.get("groupeAssocie"):
                        self.assertIn(m["groupeAssocie"], groupes_)
                    self.assertTrue(m["veut"] and m["refuse"])
                    for loi in m["veut"] + m["refuse"]:
                        self.assertIn(loi["domaine"], lois)
                        self.assertIn(loi["option"], lois[loi["domaine"]])
                    self.assertFalse({(l["domaine"], l["option"]) for l in m["veut"]} &
                                     {(l["domaine"], l["option"]) for l in m["refuse"]})
                    self.assertTrue(m["radicalisation"])


if __name__ == "__main__":
    unittest.main()
