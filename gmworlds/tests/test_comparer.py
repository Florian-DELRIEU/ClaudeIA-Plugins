"""Étape 13 : comparaison à l'étalon (critère M1) — fiches du moteur côte à côte avec les notes."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _amorce import PLUGIN

from gmw import chemins, comparer  # noqa: E402

SCRIPTS = PLUGIN / "commun" / "scripts"
NOTE = {
    "id": 3, "nom": "Lanternie", "aUneNote": True,
    "fiche": {
        "identite": {"capitale": {"nom": "Mèche"}, "population": {"totale": 100000}, "villes": 4},
        "politique": {"regime": "République des lanternes", "lois": [{"domaine": "Suffrage", "regime": "Censitaire"}]},
        "scene": {"groupes": [{"nom": "Allumeurs", "poids": 70, "position": "pouvoir"},
                              {"nom": "Obscurantistes", "poids": 30, "position": "reprimee"}]},
        "synthese": {"puissance": {"categorie": "Puissance mineure", "rang": 3}, "statut": "en-guerre",
                     "atouts": ["Huile", "Mèches"], "fragilites": ["Vent"]},
        "forces": {"effectif": 1200, "rang": 2},
        "diplomatie": {"lignes": [{"relation": "En guerre contre", "etats": ["Ombrie"]}]},
        "evenements": {"liste": [{"titre": "La grande panne"}]},
    },
    "textes": {"vueEnsemble": ["La Lanternie éclaire le monde."]},
}


def fiche(**changements):
    f = {
        "format": "gmworlds-etat/1.0", "id": 3, "nom": "Lanternie",
        "identite": {"capitale": {"nom": "Mèche"}, "population": {"totale": 98500}, "villes": 4},
        "politique": {"regime": "Lanternat", "lois": [{"domaine": "suffrage", "regime": "Aucun"},
                                                    {"domaine": "presse", "regime": "Libre"}]},
        "scene": {"groupes": [{"nom": "Cour", "poids": 60, "position": "pouvoir"},
                              {"nom": "Huiliers", "poids": 40, "position": "opposition"}]},
        "synthese": {"puissance": {"categorie": "Puissance mineure", "rang": 3}, "statut": "en-guerre",
                     "atouts": ["Huile abondante dans les collines"], "fragilites": ["Vent du nord", "Dette"]},
        "forces": {"effectif": 1200, "rang": 2},
        "diplomatie": {"relations": [{"nom": "Ombrie", "relation": "Guerre", "statutFMG": "Enemy"}]},
        "personnages": {"fiches": [{"nom": "Bougie Ier", "role": "Consul"}]},
    }
    for cle, valeur in changements.items():
        f[cle] = valeur
    return f


class Comparaison(unittest.TestCase):
    def test_rubriques_et_chiffres(self):
        r = comparer.comparer_etat(fiche(), NOTE)
        self.assertEqual(r["rubriques"]["Lois"], (2, 1))
        self.assertEqual(r["rubriques"]["Atouts"], (1, 2))
        self.assertIn("Atouts", r["enRetrait"])
        self.assertEqual(r["apports"]["Personnages"], 1)
        self.assertEqual(r["ecarts"], [])          # population à 1,5 % : arrondi de la note toléré
        self.assertEqual(r["coherence"], [])
        self.assertTrue(r["absents"])              # événements : seulement dans la note

    def test_ecarts_et_incoherences(self):
        f = fiche(forces={"effectif": 900, "rang": 2},
                  scene={"groupes": [{"nom": "Cour", "poids": 50, "position": "opposition"}]},
                  diplomatie={"relations": []})
        r = comparer.comparer_etat(f, NOTE)
        self.assertEqual(r["ecarts"], [("Effectif militaire", 900, 1200)])
        self.assertEqual(len(r["coherence"]), 3)   # poids 50, aucun groupe au pouvoir, guerre manquante

    def test_pas_de_fiche(self):
        self.assertFalse(comparer.comparer_etat(None, NOTE)["fiche"])

    def test_mots_ignore_meta(self):
        self.assertEqual(comparer.mots({"meta": {"note": "un deux"}, "a": "trois quatre", "b": ["cinq"]}), 3)


@unittest.skipUnless(chemins.carte_test(), "GMW_CARTE_TEST non défini")
class SurAganland(unittest.TestCase):
    def test_rapport_et_refus_moteur(self):
        with tempfile.TemporaryDirectory() as d:
            m = chemins.Moteur(Path(d) / "moteur")
            m.etats.mkdir(parents=True)
            import json
            (m.etats / "24-mshiris.json").write_text(json.dumps(fiche(id=24, nom="Mshiris")), encoding="utf-8")
            carte = str(chemins.carte_test())
            sortie = Path(d) / "rapport.md"
            p = subprocess.run([sys.executable, str(SCRIPTS / "gmw_comparer.py"), carte, str(m.dossier),
                                "--rapport", str(sortie)], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            texte = sortie.read_text(encoding="utf-8")
            self.assertIn("1/23 États", texte)
            self.assertIn("### 24 — Mshiris", texte)
            p = subprocess.run([sys.executable, str(SCRIPTS / "gmw_comparer.py"), carte, str(m.dossier),
                                "--rapport", str(m.dossier / "r.md")], capture_output=True, text=True)
            self.assertEqual(p.returncode, 1)
            self.assertFalse((m.dossier / "r.md").exists())


if __name__ == "__main__":
    unittest.main()
