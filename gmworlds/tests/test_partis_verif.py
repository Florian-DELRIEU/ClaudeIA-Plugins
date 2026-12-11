"""gmworlds 0.13.0 : vérificateur V19 à V25, inertie de partis et mouvements, tableaux partis.csv et mouvements.csv,
domaine rattaché à gmworlds-partis."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from _amorce import PLUGIN

from gmw import chemins, io, moteur, profils, tableaux  # noqa: E402
from test_verif import BaseVerif, EXEMPLES  # noqa: E402

COMPLET = json.loads((EXEMPLES / "24-mshiris-complet.json").read_text(encoding="utf-8"))


def mouvement(**champs):
    base = {"id": "republicain", "nom": "Cercles républicains", "type": "republicain", "categorie": "ideologique",
            "orientation": "Le suffrage universel.", "demandes": [{"domaine": "suffrage", "option": "universel"}],
            "soutien": 9, "radicalisme": "agitateur", "tendance": "↑"}
    base.update(champs)
    return base


class Base(BaseVerif):
    """Monde de test : la fiche complète de Mshiris (partis et mouvements compris), abîmée par chaque test."""

    def setUp(self):
        super().setUp()
        io.ecrire_json(self.monde.m.profil, profils.resoudre(["ere-industrielle"]))      # profil complet (lois, mouvements)
        self.monde.fiche = copy.deepcopy(COMPLET)
        self.monde.fiche["diplomatie"]["relations"] = [{"etat": 5, "nom": "Ferevilia", "statutFMG": "Enemy"}]
        self.monde.fiche["societe"] = {"meta": {"source": "carte", "generation": 1}, "cultures": [
            {"id": 6, "nom": "Yoruba", "part": 0.9, "statut": "Dominante"}, {"id": 7, "nom": "Norse", "part": 0.1, "statut": "Minorité"}]}
        self.monde.ecrire_fiche()

    def codes(self, f, niveau=None):
        return self.changer(f).regles(niveau)

    def messages(self, f, code):
        return [c.message for c in self.changer(f).constats if c.regle == code]

    def mouvements(self, *liste):
        return lambda f: f["mouvements"].__setitem__("mouvements", [m for m in liste])


class TestV19(Base):
    def test_fiche_complete_sans_erreur_de_partis(self):
        r = self.monde.verifier()
        self.assertFalse([c for c in r.constats if c.regle in {"V19", "V20", "V21", "V22"}], r.texte())

    def test_groupe_dans_deux_partis(self):
        self.assertIn("V19", self.codes(lambda f: f["partis"]["partis"][1]["groupes"].append("armee"), "erreur"))

    def test_groupe_inexistant(self):
        self.assertIn("V19", self.codes(lambda f: f["partis"]["partis"][1]["groupes"].append("fantomes"), "erreur"))

    def test_niveau_du_parti_suit_la_somme_des_poids(self):
        def f(fiche):
            fiche["partis"]["partis"][1]["niveau"] = "dominant"          # 13 + 12 = 25 : puissant
        self.assertTrue(any("niveau" in m for m in self.messages(f, "V19")))

    def test_ids_en_double(self):
        self.assertIn("V19", self.codes(lambda f: f["partis"]["partis"][1].__setitem__("id", "union-conservatrice"), "erreur"))


class TestV20(Base):
    def test_mode_hors_du_regime(self):
        def f(fiche):
            fiche["partis"]["modePartis"] = "interdits"
            fiche["partis"]["partis"] = []
        self.assertTrue(any("admet" in m for m in self.messages(f, "V20")))      # monarchie constitutionnelle : restreint, libre

    def test_interdits_sans_parti(self):
        def f(fiche):
            fiche["politique"]["regimeId"] = "monarchie-absolue"
            fiche["partis"]["modePartis"] = "interdits"
        self.assertTrue(any("interdits" in m for m in self.messages(f, "V20")))   # deux partis visibles

    def test_interdits_avec_parti_clandestin_accepte(self):
        def f(fiche):
            fiche["politique"]["regimeId"] = "monarchie-absolue"
            fiche["partis"]["modePartis"] = "interdits"
            fiche["partis"]["partis"] = [dict(fiche["partis"]["partis"][1], position="reprimee")]
            fiche["scene"]["groupes"][3]["position"] = "reprimee"
            fiche["scene"]["groupes"][4]["position"] = "reprimee"
        self.assertNotIn("V20", self.codes(f))

    def test_parti_unique(self):
        def f(fiche):
            fiche["partis"]["modePartis"] = "unique"
            fiche["politique"]["regimeId"] = "monarchie-absolue"
        self.assertTrue(any("unique" in m for m in self.messages(f, "V20")))       # absolue n'admet pas unique + 2 partis

    def test_plafond(self):
        def f(fiche):
            fiche["partis"]["partis"] = [{"id": f"p{i}", "nom": f"P{i}", "forme": "parti", "groupes": [g["id"]],
                                          "position": g["position"]} for i, g in enumerate(fiche["scene"]["groupes"])]
            fiche["politique"]["regimeId"] = "monarchie-absolue"
            fiche["partis"]["modePartis"] = "factions-tolerees"          # max 3, 6 partis
        self.assertTrue(any("au plus" in m for m in self.messages(f, "V20")))


class TestV21(Base):
    def test_parti_a_cheval_sur_le_pouvoir(self):
        self.assertIn("V21", self.codes(lambda f: f["partis"]["partis"][1]["groupes"].append("armee") or
                                        f["partis"]["partis"][0]["groupes"].remove("armee"), "erreur"))

    def test_position_du_parti_contredit_ses_groupes(self):
        self.assertIn("V21", self.codes(lambda f: f["partis"]["partis"][1].__setitem__("position", "pouvoir"), "erreur"))

    def test_opposition_et_toleree_sont_du_meme_cote(self):
        def f(fiche):
            fiche["partis"]["partis"][1]["groupes"] = ["paysannerie", "clerge"]
            fiche["partis"]["partis"][0]["groupes"] = ["proprietaires-terriens", "armee"]
        self.assertNotIn("V21", self.codes(f))


class TestV22(Base):
    def test_type_inconnu(self):
        self.assertIn("V22", self.codes(self.mouvements(mouvement(type="regime-republique"), mouvement(id="b", nom="B", soutien=12)), "erreur"))

    def test_categorie_differente_du_type(self):
        self.assertTrue(any("catégorie" in m for m in self.messages(self.mouvements(mouvement(categorie="culturel", soutien=30), mouvement(id="b", nom="B")), "V22")))

    def test_soutien_sous_le_seuil_de_maintien(self):
        self.assertTrue(any("seuil de maintien" in m for m in self.messages(self.mouvements(mouvement(soutien=2), mouvement(id="b", nom="B")), "V22")))
        self.assertFalse(any("seuil de maintien" in m for m in self.messages(self.mouvements(mouvement(soutien=2.5), mouvement(id="b", nom="B")), "V22")))

    def test_demande_pseudo_domaine(self):
        faux = mouvement(demandes=[{"domaine": "regime", "option": "republique"}])
        self.assertTrue(any("pas un pseudo-domaine" in m for m in self.messages(self.mouvements(faux, mouvement(id="b", nom="B")), "V22")))

    def test_option_inconnue(self):
        faux = mouvement(demandes=[{"domaine": "suffrage", "option": "tirage-au-sort-galactique"}])
        self.assertIn("V22", self.codes(self.mouvements(faux, mouvement(id="b", nom="B")), "erreur"))

    def test_pression_sur_groupe_absent(self):
        faux = mouvement(pressions=[{"groupe": "pirates", "effet": "renforce", "intensite": 1}])
        self.assertTrue(any("absent de la scène" in m for m in self.messages(self.mouvements(faux, mouvement(id="b", nom="B")), "V22")))

    def test_fiche_conforme(self):
        self.assertNotIn("V22", self.codes(self.mouvements(mouvement(), mouvement(id="b", nom="B", soutien=7))))


class TestV23V24(Base):
    def test_emeutier_absent_de_la_synthese(self):
        r = self.codes(self.mouvements(mouvement(radicalisme="emeutier"), mouvement(id="b", nom="B")), "avertissement")
        self.assertIn("V23", r)

    def test_emeutier_mentionne_dans_la_synthese(self):
        def f(fiche):
            fiche["mouvements"]["mouvements"] = [mouvement(radicalisme="emeutier"), mouvement(id="b", nom="B")]
            fiche["synthese"]["fragilites"].append("Les Cercles républicains descendent dans la rue.")
        self.assertFalse(any("non mentionné" in m for m in self.messages(f, "V23")))

    def test_agitateur_n_a_pas_besoin_de_la_synthese(self):
        self.assertFalse(any("non mentionné" in m for m in self.messages(self.mouvements(mouvement(), mouvement(id="b", nom="B")), "V23")))

    def test_demandes_deja_la_loi(self):
        deja = mouvement(demandes=[{"domaine": "suffrage", "option": "censitaire"}], radicalisme="passif")
        self.assertTrue(any("déjà la loi" in m for m in self.messages(self.mouvements(deja, mouvement(id="b", nom="B")), "V23")))

    def test_radicalisme_eleve_sans_ecart(self):
        deja = mouvement(id="legitimistes", nom="Légitimistes", type="legitimistes",
                         demandes=[{"domaine": "suffrage", "option": "censitaire"}], radicalisme="protestataire")
        self.assertIn("V24", self.codes(self.mouvements(deja, mouvement(id="b", nom="B")), "avertissement"))

    def test_radicalisme_eleve_avec_ecart(self):
        elevé = mouvement(radicalisme="protestataire")                    # suffrage universel demandé, censitaire en vigueur
        self.assertNotIn("V24", self.codes(self.mouvements(elevé, mouvement(id="b", nom="B"))))

    def test_aucun_avertissement_ni_erreur_sur_la_fiche_complete(self):
        r = self.monde.verifier()
        self.assertFalse([c for c in r.constats if c.regle in {"V19", "V20", "V21", "V22", "V23", "V24", "V25"}], r.texte())


class TestV25(Base):
    def test_radical_au_pouvoir_absent_de_la_synthese(self):
        def f(fiche):
            fiche["scene"]["groupes"][0].update(approbation="radical", raison="Défaite en guerre.")      # propriétaires, au pouvoir
        self.assertTrue(any("radical" in m for m in self.messages(f, "V25")))

    def test_radical_au_pouvoir_mentionne(self):
        def f(fiche):
            fiche["scene"]["groupes"][0].update(approbation="radical", raison="Défaite en guerre.")
            fiche["synthese"]["fragilites"].append("La Cour et grands propriétaires, humiliés, menacent de rompre avec le cabinet.")
        self.assertNotIn("V25", self.codes(f))

    def test_loyal_alors_que_son_mouvement_conteste_une_loi(self):
        def f(fiche):
            fiche["scene"]["groupes"].append({"id": "intellectuels", "nom": "Intellectuels", "type": "milieu", "orientation": "…",
                                              "poids": 0.5, "tendance": "→", "position": "opposition",
                                              "approbation": "loyal", "raison": "Fidèles au trône."})
            fiche["scene"]["groupes"][0]["poids"] = 27.5
        self.assertTrue(any("loyal" in m for m in self.messages(f, "V25")))

    def test_pas_d_approbation_pas_de_V25(self):
        self.assertNotIn("V25", self.monde.verifier().regles())


class TestV16Mouvements(Base):
    def test_nombre_de_mouvements(self):
        self.assertTrue(any("mouvement(s)" in m for m in self.messages(self.mouvements(mouvement()), "V16")))
        self.assertFalse(any("mouvement(s)" in m for m in self.messages(self.mouvements(mouvement(), mouvement(id="b", nom="B", soutien=7)), "V16")))


class Inertie(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.m = chemins.Moteur(Path(self.tmp.name) / "moteur")
        io.ecrire_json(self.m.index, {"format": moteur.FORMAT_INDEX, "generation": 2, "mode": "actualisation",
                                      "carte": {}, "profils": [], "etats": [], "autres": {}})
        self.ancienne = copy.deepcopy(COMPLET)

    def garder(self, modifier, sections=("partis", "mouvements")):
        fiche = copy.deepcopy(COMPLET)
        modifier(fiche)
        return moteur.garder_structure(self.m, fiche, self.ancienne, list(sections))

    def test_les_groupes_d_un_parti_bougent_librement(self):
        fiche, messages = self.garder(lambda f: f["partis"]["partis"][0].__setitem__("plateforme", "Une autre ligne."))
        self.assertEqual(messages, [])
        self.assertEqual(fiche["partis"]["partis"][0]["plateforme"], "Une autre ligne.")

    def test_parti_retire_va_dans_les_propositions(self):
        fiche, messages = self.garder(lambda f: f["partis"].__setitem__("partis", f["partis"]["partis"][:1]))
        self.assertEqual(len(fiche["partis"]["partis"]), 2)                  # section gardée
        self.assertTrue(messages and "partis" in messages[0])
        self.assertEqual(moteur.lire_propositions(self.m)[0]["champ"], "partis.partis")

    def test_mode_des_partis_change(self):
        fiche, messages = self.garder(lambda f: f["partis"].__setitem__("modePartis", "libre"))
        self.assertEqual(fiche["partis"]["modePartis"], "restreint")
        self.assertTrue(messages)

    def test_soutien_glissement_limite(self):
        fiche, messages = self.garder(lambda f: f["mouvements"]["mouvements"][0].__setitem__("soutien", 13))   # +4
        self.assertEqual((messages, fiche["mouvements"]["mouvements"][0]["soutien"]), ([], 13))
        fiche, messages = self.garder(lambda f: f["mouvements"]["mouvements"][0].__setitem__("soutien", 15))   # +6
        self.assertTrue(messages)
        self.assertEqual(fiche["mouvements"]["mouvements"][0]["soutien"], 9)

    def test_radicalisme_d_un_palier(self):
        fiche, messages = self.garder(lambda f: f["mouvements"]["mouvements"][0].__setitem__("radicalisme", "protestataire"))
        self.assertEqual(messages, [])
        fiche, messages = self.garder(lambda f: f["mouvements"]["mouvements"][0].__setitem__("radicalisme", "emeutier"))
        self.assertTrue(messages)

    def test_mouvement_ajoute(self):
        fiche, messages = self.garder(lambda f: f["mouvements"]["mouvements"].append(mouvement(id="b", nom="B", soutien=7)))
        self.assertTrue(messages)

    def test_creation_sans_inertie(self):
        io.ecrire_json(self.m.index, {"format": moteur.FORMAT_INDEX, "generation": 1, "mode": "creation",
                                      "carte": {}, "profils": [], "etats": [], "autres": {}})
        fiche, messages = self.garder(lambda f: f["partis"].__setitem__("modePartis", "libre"))
        self.assertEqual(messages, [])


class Tableaux(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.m = chemins.Moteur(Path(self.tmp.name) / "moteur")
        io.ecrire_json(self.m.etat(24, "Mshiris"), COMPLET)

    def test_partis_et_mouvements(self):
        tableaux.ecrire(self.m)
        partis = io.lire_csv(self.m.tableaux / "partis.csv")
        self.assertEqual(partis[0], tableaux.COLONNES_FACULTATIVES["partis.csv"])
        ligne = dict(zip(partis[0], partis[1]))
        self.assertEqual((ligne["id"], ligne["poids"], ligne["niveau"]), ("union-conservatrice", "50", "dominant"))
        self.assertEqual(ligne["groupes"], "proprietaires-terriens, armee")
        mouvements = io.lire_csv(self.m.tableaux / "mouvements.csv")
        ligne = dict(zip(mouvements[0], mouvements[1]))
        self.assertEqual((ligne["soutien"], ligne["radicalisme"], ligne["groupes_vises"]), ("9", "agitateur", "bourgeoisie"))
        self.assertEqual(tableaux.ecarts(self.m), [])

    def test_ecart_detecte(self):
        tableaux.ecrire(self.m)
        (self.m.tableaux / "partis.csv").write_bytes(b"x")
        self.assertEqual(tableaux.ecarts(self.m), ["tableaux/partis.csv"])

    def test_sans_les_sections_pas_de_csv(self):
        fiche = {k: v for k, v in COMPLET.items() if k not in ("partis", "mouvements")}
        io.ecrire_json(self.m.etat(24, "Mshiris"), fiche)
        tableaux.ecrire(self.m)
        self.assertFalse((self.m.tableaux / "partis.csv").exists())
        self.assertFalse((self.m.tableaux / "mouvements.csv").exists())


class Rattachement(unittest.TestCase):
    def test_domaine_partis_au_skill_partis(self):
        domaines = json.loads((PLUGIN / "commun" / "domaines.json").read_text(encoding="utf-8"))["domaines"]
        self.assertEqual(next(x for x in domaines if x["id"] == "partis")["skill"], "gmworlds-partis")
        self.assertEqual(next(x for x in domaines if x["id"] == "scene")["skill"], "gmworlds-politique")
        self.assertTrue((PLUGIN / "skills" / "gmworlds-partis" / "SKILL.md").is_file())
        manifeste = json.loads((PLUGIN / "manifeste.json").read_text(encoding="utf-8"))
        self.assertIn("gmworlds-partis", manifeste["skills"])


if __name__ == "__main__":
    unittest.main()
