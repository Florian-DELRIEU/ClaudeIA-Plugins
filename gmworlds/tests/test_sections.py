"""Étape 9 : sections de fiche (gmw.sections), écriture validée (gmw_section.py), skills de domaine."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _amorce import PLUGIN

from gmw import chemins, io, sections  # noqa: E402
from test_verif import faits_fictifs  # noqa: E402

SCRIPTS = PLUGIN / "commun" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import gmw_section  # noqa: E402


def moteur_fictif(dossier: Path) -> chemins.Moteur:
    m = chemins.Moteur(dossier / "moteur")
    io.ecrire_json(m.faits, faits_fictifs())
    return m


POLITIQUE = {"identite": {}, "politique": {
    "regime": "Grand-duché constitutionnel", "regimeId": "monarchie-constitutionnelle", "souverain": "Grand-duc",
    "lois": [{"domaine": "suffrage", "option": "censitaire", "regime": "Suffrage censitaire"}]}}

SCENE = {"scene": {"groupes": [
    {"id": "armee", "nom": "Armée", "type": "milieu", "orientation": "Gagner la guerre", "poids": 60,
     "tendance": "↑", "position": "pouvoir"},
    {"id": "liberaux", "nom": "Libéraux", "type": "ideologique", "orientation": "La paix", "poids": 40,
     "tendance": "↓−", "position": "opposition"}]}}


class Sections(unittest.TestCase):
    def setUp(self):
        self.f = faits_fictifs()["etats"][0]

    def test_squelette_identite_depuis_la_carte(self):
        s = sections.squelette("identite", self.f)
        self.assertEqual(s["population"]["totale"], 376833)
        self.assertEqual(s["cultureDominante"]["nom"], "Yoruba")

    def test_carte_gagne_sur_un_chiffre(self):
        s, avs = sections.completer("finances", {"recettes": 999}, self.f)
        self.assertEqual(s["recettes"], 140.28)
        self.assertTrue(any("remplacé par la carte" in a for a in avs))
        self.assertEqual(s["meta"]["source"], ["carte", "regle"])

    def test_chiffre_absent_reste_absent(self):
        s, avs = sections.completer("finances", {"recettes": 1}, self.f, economie_calculee=False)
        self.assertNotIn("recettes", s)
        self.assertTrue(avs)

    def test_societe_parts_de_la_carte_et_minorite_signalee(self):
        s, avs = sections.completer("societe", {"cultures": [{"id": 6, "statut": "Dominante", "part": 0.5}]}, self.f)
        self.assertEqual(s["cultures"][0]["part"], 0.9)
        self.assertTrue(any("Norse" in a for a in avs))

    def test_diplomatie_statut_et_mesures_de_la_carte(self):
        f = dict(self.f, finances=dict(self.f["finances"], commerce=[{"etat": 5, "taux": "embargo"},
                                                                       {"etat": 7, "taux": 0.05}, {"etat": 8, "taux": 0.05}]))
        s, _ = sections.completer("diplomatie", {"relations": [{"etat": 5, "statutFMG": "Ally", "relation": "Guerre"}]}, f)
        self.assertEqual(s["relations"][0]["statutFMG"], "Enemy")
        self.assertEqual(s["relations"][0]["mesureCommerciale"], "Embargo")

    def test_section_de_jugement_garde_la_decision(self):
        s, avs = sections.completer("culture", {"arts": "Masques"}, self.f, generation=3)
        self.assertEqual(s, {"meta": {"source": "jugement", "generation": 3}, "arts": "Masques"})
        self.assertEqual(avs, [])


class Ecriture(unittest.TestCase):
    def test_ecrit_politique_puis_scene(self):
        with tempfile.TemporaryDirectory() as d:
            m = moteur_fictif(Path(d))
            c = gmw_section.ecrire(m, "24", "politique", POLITIQUE)
            self.assertEqual(c["erreurs"], [])
            c = gmw_section.ecrire(m, "Mshiris", "scene", SCENE)
            self.assertEqual(c["erreurs"], [])
            fiche = io.lire_json(m.etat(24, "Mshiris"))
            self.assertEqual(list(fiche)[:6], ["format", "id", "nom", "generation", "identite", "politique"])
            self.assertEqual(fiche["identite"]["villes"], 12)
            self.assertIn("scene", fiche)

    def test_refus_sans_ecriture(self):
        with tempfile.TemporaryDirectory() as d:
            m = moteur_fictif(Path(d))
            mauvaise = {"scene": {"groupes": [dict(SCENE["scene"]["groupes"][0], poids=70)]}}  # total 70 (V05)
            c = gmw_section.ecrire(m, "24", "scene", mauvaise)
            self.assertTrue(c["erreurs"])
            self.assertFalse(m.etat(24, "Mshiris").exists())
            c = gmw_section.ecrire(m, "24", "scene", {"scene": {"groupes": [{"nom": "x"}]}})   # schéma
            self.assertTrue(c["erreurs"])
            self.assertFalse(m.etat(24, "Mshiris").exists())

    def test_refus_garde_la_fiche_precedente(self):
        with tempfile.TemporaryDirectory() as d:
            m = moteur_fictif(Path(d))
            gmw_section.ecrire(m, "24", "scene", SCENE)
            avant = m.etat(24, "Mshiris").read_bytes()
            mauvaise = {"scene": {"groupes": [dict(g, position="opposition") for g in SCENE["scene"]["groupes"]]}}  # V06
            self.assertTrue(gmw_section.ecrire(m, "24", "scene", mauvaise)["erreurs"])
            self.assertEqual(m.etat(24, "Mshiris").read_bytes(), avant)

    def test_adaptations(self):
        une = {"cause": "blocus", "effet": "armes prises à l'ennemi", "portee": "toute l'armée", "fin": "paix"}
        with tempfile.TemporaryDirectory() as d:
            m = moteur_fictif(Path(d))
            lire = lambda: io.lire_json(m.etat(24, "Mshiris"))["forces"]
            c = gmw_section.ecrire(m, "24", "militaire", {"forces": {"emploi": "a", "adaptations": [une]}})
            self.assertEqual(c["erreurs"], [])
            c = gmw_section.ecrire(m, "24", "militaire", {"forces": {"emploi": "b"}})     # oubli : gardée et signalée
            self.assertEqual(lire()["adaptations"], [une])
            self.assertTrue(any("adaptations" in a for a in c["avertissements"]))
            c = gmw_section.ecrire(m, "24", "militaire", {"forces": {"adaptations": [une] * 3}})
            self.assertTrue(any("trop longue" in e for e in c["erreurs"]))
            gmw_section.ecrire(m, "24", "militaire", {"forces": {"emploi": "c", "adaptations": []}})
            self.assertEqual(lire()["adaptations"], [])

    def test_section_hors_domaine_refusee(self):
        with tempfile.TemporaryDirectory() as d:
            m = moteur_fictif(Path(d))
            with self.assertRaises(gmw_section.Erreur):
                gmw_section.ecrire(m, "24", "culture", {"politique": {}})

    def test_correction_gagne_et_domaines_a_refaire(self):
        with tempfile.TemporaryDirectory() as d:
            m = moteur_fictif(Path(d))
            io.ecrire_json(m.corrections, {"format": "gmworlds-corrections/1.0", "corrections": [
                {"etat": 24, "champ": "politique.regime", "valeur": "Régence", "depuis": "2026-12-11"}]})
            c = gmw_section.ecrire(m, "24", "politique", POLITIQUE)
            self.assertEqual(c["erreurs"], [])
            self.assertEqual(io.lire_json(m.etat(24, "Mshiris"))["politique"]["regime"], "Régence")
            self.assertEqual(c["a_refaire"], ["societe", "militaire", "scene", "partis", "personnages", "synthese"])

    def test_ligne_de_commande(self):
        with tempfile.TemporaryDirectory() as d:
            m = moteur_fictif(Path(d))
            entree = Path(d) / "decision.json"
            entree.write_text(json.dumps(POLITIQUE, ensure_ascii=False), encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPTS / "gmw_section.py"), str(m.dossier), "24", "politique",
                                "--entree", str(entree)], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = subprocess.run([sys.executable, str(SCRIPTS / "gmw_section.py"), str(m.dossier), "24", "forces",
                                "--squelette"], capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(json.loads(r.stdout)["forces"]["effectif"], 3013)


class Skills(unittest.TestCase):
    """Chaque domaine de domaines.json a son skill, avec une description courte et des frontières."""

    def test_un_skill_par_domaine(self):
        domaines = json.loads((PLUGIN / "commun" / "domaines.json").read_text(encoding="utf-8"))["domaines"]
        manifeste = json.loads((PLUGIN / "manifeste.json").read_text(encoding="utf-8"))["skills"]
        for d in domaines:
            self.assertIn(d["skill"], manifeste)
            self.assertTrue((PLUGIN / "skills" / d["skill"] / "SKILL.md").is_file(), d["skill"])

    def test_descriptions(self):
        dessin = {"gm-armurerie", "gm-drapeaux", "gm-planche-uniformes", "gm-vehicules"}   # skills de dessin : pas de carte
        moteur = [p for p in sorted((PLUGIN / "skills").glob("gm-*/SKILL.md")) if p.parent.name not in dessin]
        self.assertEqual(len(moteur), 12)
        for skill_md in moteur:
            texte = skill_md.read_text(encoding="utf-8")
            m = re.search(r"^name:\s*(\S+)", texte, re.M)
            self.assertEqual(m.group(1), skill_md.parent.name)
            description = re.search(r'^description:\s*"(.+)"\s*$', texte, re.M).group(1)
            self.assertLess(len(description), 1024, skill_md.parent.name)
            self.assertIn("sans modifier la carte", description, skill_md.parent.name)
            self.assertRegex(description, r"→", skill_md.parent.name)   # renvoi vers un autre skill


if __name__ == "__main__":
    unittest.main()
