"""Étape 3 : contrat de moteur/ — schémas et validateur gmw.schema."""
import copy
import json
import unittest

from _amorce import PLUGIN

from gmw import schema  # noqa: E402

EXEMPLES = PLUGIN / "tests" / "exemples"


def mshiris():
    return json.loads((EXEMPLES / "24-mshiris.json").read_text(encoding="utf-8"))


class ExemplesValides(unittest.TestCase):
    def test_exemples_du_plan(self):
        for nom in ("24-mshiris.json", "index.json", "corrections.json", "profil-ere-industrielle.json"):
            with self.subTest(nom):
                r = schema.valider_fichier(EXEMPLES / nom)
                self.assertTrue(r.valide, r.texte())
                self.assertEqual(r.avertissements, [])

    def test_schemas_connus(self):
        self.assertEqual(schema.types_connus(), ["corrections", "etat", "faits", "index", "profil"])


class FichiersFaux(unittest.TestCase):
    ATTENDU = {
        "1-majeur-inconnu.json": ("format", "ne connaît que la version 1.x"),
        "2-tendance-tiret.json": ("scene.groupes[1].tendance", "U+2212"),
        "3-position-inconnue.json": ("scene.groupes[0].position", "pouvoir, opposition, reprimee, toleree"),
        "4-meta-manquante.json": ("politique", "« meta » manquant"),
        "5-nombre-en-texte.json": ("finances.recettes", "nombre brut"),
    }

    def test_refuses_avec_message_clair(self):
        fichiers = sorted(p.name for p in (EXEMPLES / "faux").glob("*.json"))
        self.assertEqual(fichiers, sorted(self.ATTENDU))
        for nom, (chemin, extrait) in self.ATTENDU.items():
            with self.subTest(nom):
                r = schema.valider_fichier(EXEMPLES / "faux" / nom)
                self.assertFalse(r.valide)
                self.assertEqual(len(r.erreurs), 1, r.texte())
                self.assertIn(f"› {chemin} :", r.erreurs[0])
                self.assertIn(extrait, r.erreurs[0])


class Regles(unittest.TestCase):
    def test_champ_inconnu_refuse_puis_tolere_en_mineur_plus_recent(self):
        d = mshiris()
        d["politique"]["regmie"] = "faute de frappe"
        r = schema.valider(d, "x.json")
        self.assertFalse(r.valide)
        self.assertIn("champ inconnu « regmie »", r.erreurs[0])
        d["format"] = "gmworlds-etat/1.4"
        r = schema.valider(d, "x.json")
        self.assertTrue(r.valide, r.texte())
        self.assertTrue(any("regmie" in a for a in r.avertissements))

    def test_autres_accepte_tout(self):
        d = mshiris()
        d["politique"]["autres"] = {"ordreDeChevalerie": "Ordre du Lys"}
        self.assertTrue(schema.valider(d).valide)

    def test_etat_zero_refuse(self):
        d = mshiris()
        d["id"] = 0
        self.assertIn("minimum 1", schema.valider(d).erreurs[0])

    def test_source_liste(self):
        d = mshiris()
        d["politique"]["meta"]["source"] = ["carte", "jugement"]
        self.assertTrue(schema.valider(d).valide)
        d["politique"]["meta"]["source"] = "intuition"
        self.assertIn("meta.source", schema.valider(d).erreurs[0])

    def test_correction_sans_valeur_ni_verrou(self):
        d = {"format": "gmworlds-corrections/1.0", "corrections": [{"etat": 24, "champ": "politique.regime", "depuis": "2026-12-12"}]}
        r = schema.valider(d)
        self.assertFalse(r.valide)
        self.assertIn("« valeur »", r.erreurs[0])

    def test_type_attendu(self):
        r = schema.valider(mshiris(), "x.json", type_attendu="index")
        self.assertIn("un fichier « index » est attendu", r.erreurs[0])

    def test_sans_format(self):
        d = mshiris()
        del d["format"]
        self.assertIn("« format » manquant", schema.valider(d).erreurs[0])

    def test_profil_element_sans_id(self):
        d = json.loads((EXEMPLES / "profil-ere-industrielle.json").read_text(encoding="utf-8"))
        d["regimes"].append({"nom": "République marchande"})
        r = schema.valider(d)
        self.assertIn("regimes[1]", r.erreurs[0])


if __name__ == "__main__":
    unittest.main()
