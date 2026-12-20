"""gmworlds 0.15.0 : les fiches portent elles-mêmes les valeurs calculées (niveau des groupes, poids et niveau des
partis), contrôlées par V26, pour que les lecteurs (Azgaars) n'aient rien à recalculer."""
import copy

from _amorce import PLUGIN  # noqa: F401

from gmw import regles as _regles  # noqa: E402
from test_partis_verif import Base  # noqa: E402


class TestValeursCalculees(Base):
    def test_fiche_complete_sans_v26(self):
        self.assertFalse([c for c in self.monde.verifier().constats if c.regle == "V26"])

    def test_deduire_remplit_les_valeurs_manquantes(self):
        fiche = copy.deepcopy(self.monde.fiche)
        for g in fiche["scene"]["groupes"]:
            g.pop("niveau", None)
        for p in fiche["partis"]["partis"]:
            p.pop("niveau", None)
            p.pop("poids", None)
        changes = _regles.deduire_valeurs(fiche, _regles.charger())
        self.assertTrue(changes)
        for g in fiche["scene"]["groupes"]:
            self.assertEqual(g["niveau"], _regles.niveau_du_poids(g["poids"], _regles.charger()))
        par_id = {g["id"]: g["poids"] for g in fiche["scene"]["groupes"]}
        for p in fiche["partis"]["partis"]:
            self.assertEqual(p["poids"], sum(par_id[i] for i in p["groupes"]))
        self.assertEqual(_regles.deduire_valeurs(fiche, _regles.charger()), [])      # rien de plus au 2e passage

    def test_v26_erreur_si_niveau_de_groupe_absent_en_1_3(self):
        def f(fiche):
            fiche["format"] = "gmworlds-etat/1.3"
            fiche["scene"]["groupes"][0].pop("niveau", None)
        self.assertIn("V26", self.codes(f, "erreur"))

    def test_v26_erreur_si_poids_de_parti_faux(self):
        def f(fiche):
            fiche["format"] = "gmworlds-etat/1.3"
            fiche["partis"]["partis"][0]["poids"] = 1
        self.assertIn("V26", self.codes(f, "erreur"))

    def test_v26_erreur_si_poids_de_parti_absent(self):
        def f(fiche):
            fiche["format"] = "gmworlds-etat/1.3"
            fiche["partis"]["partis"][0].pop("poids", None)
        self.assertIn("V26", self.codes(f, "erreur"))

    def test_v26_simple_avertissement_pour_une_fiche_plus_ancienne(self):
        def f(fiche):
            fiche["format"] = "gmworlds-etat/1.2"
            fiche["partis"]["partis"][0].pop("poids", None)
        self.assertIn("V26", self.codes(f, "avertissement"))
        self.assertNotIn("V26", self.codes(f, "erreur"))
