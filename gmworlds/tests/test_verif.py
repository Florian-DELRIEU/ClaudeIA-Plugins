"""Étape 8 : dépendances, corrections, vérificateur (un test par règle), extensions de monde (D17)."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _amorce import PLUGIN

from gmw import chemins, corrections, dependances, io, verif  # noqa: E402

EXEMPLES = PLUGIN / "tests" / "exemples"
SCRIPTS = PLUGIN / "commun" / "scripts"
FAKE = "sha256:" + "0" * 64


def faits_fictifs():
    """faits.json de deux États, cohérent avec tests/exemples/24-mshiris.json."""
    def etat(i, nom, guerre):
        return {
            "id": i, "nom": nom, "population": {"totale": 376833}, "villes": 12, "capitale": {"id": 24, "nom": "Awga"},
            "cultures": [{"id": 6, "nom": "Yoruba", "part": 0.9, "classe": "dominante"},
                         {"id": 7, "nom": "Norse", "part": 0.1, "classe": "minorite"}],
            "religions": [{"id": 16, "nom": "Foi d'Afin", "part": 1.0, "classe": "unanime"}],
            "statut": "en-guerre" if guerre else "en-paix", "guerres": [5] if guerre else [],
            "forces": {"effectif": 3013, "partPopulation": 0.008, "regiments": 4, "formationsNavales": 2,
                       "rang": 18, "partDepenses": 0.6276},
            "finances": {"recettes": 140.28, "rangRecettes": 16, "solde": -16.51, "rangSolde": 23,
                         "corruptionPct": 19, "detourne": 22.31, "taxeVentes": 0.04, "capitation": 0.13,
                         "depenses": [{"poste": "armee", "montant": 84.4, "part": 0.6276},
                                      {"poste": "cour", "montant": 20.47, "part": 0.1522}]},
            "puissance": {"indice": 7.7, "indiceExact": 7.72, "rang": 18, "sur": 23, "categorie": "Puissance mineure"},
            "diplomatie": [{"etat": 5 if i == 24 else 24, "statutFMG": "Enemy"}],
        }
    return {"format": "gmworlds-faits/1.0", "genere": "2026-12-11T10:00:00",
            "carte": {"fichier": "Monde.map", "versionFMG": "1.161.0", "empreinte": FAKE},
            "economieCalculee": True, "etats": [etat(24, "Mshiris", True), etat(5, "Ferevilia", True)]}


def fiche_mshiris():
    f = json.loads((EXEMPLES / "24-mshiris.json").read_text(encoding="utf-8"))
    f["scene"]["groupes"][0]["poids"] = 94          # l'exemple est un extrait : on complète à 100
    f["diplomatie"] = {"meta": {"source": "carte", "generation": 1},
                       "relations": [{"etat": 5, "nom": "Ferevilia", "statutFMG": "Enemy"}]}
    f["societe"] = {"meta": {"source": ["carte", "jugement"], "generation": 1},
                    "cultures": [{"id": 6, "nom": "Yoruba", "part": 0.9, "statut": "Dominante"},
                                 {"id": 7, "nom": "Norse", "part": 0.1, "statut": "Minorité"}]}
    return f


class Monde:
    """Dossier moteur/ temporaire complet et conforme, qu'un test abîme ensuite."""

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.m = chemins.Moteur(Path(self.tmp.name) / "moteur")
        io.ecrire_json(self.m.faits, faits_fictifs())
        io.ecrire_json(self.m.profil, json.loads((EXEMPLES / "profil-ere-industrielle.json").read_text(encoding="utf-8")))
        self.fiche = fiche_mshiris()
        self.ecrire_fiche()
        index = json.loads((EXEMPLES / "index.json").read_text(encoding="utf-8"))
        index["etats"] = [{"id": 24, "nom": "Mshiris", "fichier": "etats/24-mshiris.json", "origine": "creation"}]
        io.ecrire_json(self.m.index, index)

    def ecrire_fiche(self):
        io.ecrire_json(self.m.etat(24, "Mshiris"), self.fiche)

    def verifier(self):
        return verif.verifier(self.m.dossier)

    def fermer(self):
        self.tmp.cleanup()


class BaseVerif(unittest.TestCase):
    def setUp(self):
        self.monde = Monde()
        self.addCleanup(self.monde.fermer)

    def changer(self, fonction):
        fonction(self.monde.fiche)
        self.monde.ecrire_fiche()
        return self.monde.verifier()


class DossierConforme(BaseVerif):
    def test_reference_sans_erreur(self):
        r = self.monde.verifier()
        self.assertEqual(r.erreurs, [], r.texte())
        self.assertEqual(r.fiches, 1)


class UnTestParRegle(BaseVerif):
    def test_V01_schema(self):
        r = self.changer(lambda f: f["finances"].__setitem__("recettes", "140,3"))
        self.assertIn("V01", r.regles("erreur"))

    def test_V02_numero_dans_le_nom_et_etat_de_la_carte(self):
        io.ecrire_json(self.monde.m.etats / "99-fantome.json", {**self.monde.fiche, "id": 99, "nom": "Fantôme"})
        io.ecrire_json(self.monde.m.etats / "7-mauvais.json", {**self.monde.fiche, "id": 5, "nom": "Ferevilia"})
        r = self.monde.verifier()
        messages = [c.message for c in r.erreurs if c.regle == "V02"]
        self.assertTrue(any("n'existe pas dans la carte" in m for m in messages))
        self.assertTrue(any("ne commence pas par le numéro" in m for m in messages))

    def test_V03_chiffre_different_de_la_carte(self):
        r = self.changer(lambda f: f["finances"].__setitem__("recettes", 150))
        self.assertIn("V03", r.regles("erreur"))
        r = self.changer(lambda f: f["synthese"]["puissance"].__setitem__("categorie", "Grande puissance"))
        self.assertIn("V03", r.regles("erreur"))

    def test_V04_chiffre_absent_reste_absent(self):
        faits = faits_fictifs()
        faits["economieCalculee"] = False
        for e in faits["etats"]:
            del e["finances"]
        io.ecrire_json(self.monde.m.faits, faits)
        r = self.monde.verifier()
        self.assertIn("V04", r.regles("erreur"))

    def test_V05_poids_total_100(self):
        r = self.changer(lambda f: f["scene"]["groupes"][0].__setitem__("poids", 30))
        self.assertIn("V05", r.regles("erreur"))

    def test_V06_un_groupe_au_pouvoir(self):
        r = self.changer(lambda f: f["scene"]["groupes"][0].__setitem__("position", "toleree"))
        self.assertIn("V06", r.regles("erreur"))

    def test_V07_depenses_triees(self):
        def f(fiche):
            fiche["finances"]["depenses"] = [{"poste": "cour", "montant": 20.47, "part": 0.15},
                                             {"poste": "armee", "montant": 84.4, "part": 0.63}]
        r = self.changer(f)
        self.assertIn("V07", r.regles("avertissement"))
        self.assertNotIn("V03", r.regles())

    def test_V08_statut_de_guerre(self):
        r = self.changer(lambda f: f["synthese"].__setitem__("statut", "en-paix"))
        self.assertIn("V08", r.regles("erreur"))

    def test_V09_diplomatie(self):
        r = self.changer(lambda f: f["diplomatie"]["relations"][0].__setitem__("statutFMG", "Ally"))
        self.assertIn("V09", r.regles("erreur"))

    def test_V10_societe(self):
        r = self.changer(lambda f: f["societe"]["cultures"][0].__setitem__("part", 0.5))
        self.assertIn("V10", r.regles("erreur"))
        r = self.changer(lambda f: f["societe"].__setitem__("cultures", f["societe"]["cultures"][:1] and
                                                             [{"id": 6, "nom": "Yoruba", "part": 0.9, "statut": "Dominante"}]))
        self.assertIn("V10", r.regles("avertissement"))
        self.assertNotIn("V10", r.regles("erreur"))

    def test_V11_hors_liste_avertissement_jamais_erreur(self):
        r = self.changer(lambda f: f["politique"].__setitem__("regimeId", "republique-des-lanternes"))
        self.assertIn("V11", r.regles("avertissement"))
        self.assertNotIn("V11", r.regles("erreur"))
        self.assertEqual(r.erreurs, [])

    def test_V12_correction_non_appliquee(self):
        io.ecrire_json(self.monde.m.corrections, {"format": "gmworlds-corrections/1.0", "corrections": [
            {"etat": 24, "champ": "politique.regime", "valeur": "Grand-duché constitutionnel", "depuis": "2026-12-12"}]})
        r = self.monde.verifier()
        self.assertIn("V12", r.regles("erreur"))
        self.monde.fiche["politique"]["regime"] = "Grand-duché constitutionnel"
        self.monde.ecrire_fiche()
        self.assertNotIn("V12", self.monde.verifier().regles())

    def test_V13_index(self):
        index = json.loads(self.monde.m.index.read_text(encoding="utf-8"))
        index["etats"].append({"id": 5, "nom": "Ferevilia", "fichier": "etats/5-ferevilia.json", "origine": "creation"})
        io.ecrire_json(self.monde.m.index, index)
        self.assertIn("V13", self.monde.verifier().regles("erreur"))

    def test_V14_empreinte_de_la_carte(self):
        class CarteFictive:
            empreinte = "sha256:" + "1" * 64
        faits = faits_fictifs()
        from unittest import mock
        with mock.patch("gmw.faits.calculer", return_value=faits):
            r = verif.verifier(self.monde.m.dossier, carte=CarteFictive())
        self.assertIn("V14", r.regles("avertissement"))


class Dependances(unittest.TestCase):
    def test_regime_refait_exactement(self):
        ids = [d["id"] for d in dependances.a_refaire("politique.regime")]
        self.assertEqual(ids, ["societe", "militaire", "scene", "partis", "personnages", "synthese"])

    def test_selecteur_ignore(self):
        self.assertEqual([d["id"] for d in dependances.a_refaire("scene.groupes[nom=Armée].poids")],
                         ["partis", "personnages", "synthese"])

    def test_diplomatie_non_touchee_par_le_regime(self):
        self.assertNotIn("diplomatie", [d["id"] for d in dependances.a_refaire("politique")])

    def test_domaine_ajoute_par_extension_sans_code(self):
        with tempfile.TemporaryDirectory() as d:
            io.ecrire_json(Path(d) / "extensions" / "renseignement.json", {"domaines": [
                {"id": "renseignement", "nom": "renseignement", "ordre": 65, "sections": ["autres"],
                 "depend": ["politique.regime"]}]})
            domaines = dependances.charger(d)
            ids = [x["id"] for x in dependances.a_refaire("politique.regime", domaines)]
            self.assertIn("renseignement", ids)
            self.assertLess(ids.index("militaire"), ids.index("renseignement"))

    def test_script(self):
        r = subprocess.run([sys.executable, str(SCRIPTS / "gmw_dependances.py"), "politique.regime"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0)
        for nom in ("société", "militaire", "scène politique", "personnages", "synthèse"):
            self.assertIn(nom, r.stdout)
        self.assertNotIn("diplomatie", r.stdout)


class Corrections(unittest.TestCase):
    def test_chemins(self):
        self.assertEqual(corrections.decouper("scene.groupes[nom=Armée].poids"),
                         [("cle", "scene"), ("cle", "groupes"), ("choix", "nom", "Armée"), ("cle", "poids")])
        with self.assertRaises(corrections.CheminInvalide):
            corrections.decouper("scene.groupes[nom=Armée")

    def test_correction_gagne_sur_une_regeneration(self):
        corr = {"format": "gmworlds-corrections/1.0", "corrections": [
            {"etat": 24, "champ": "politique.regime", "valeur": "Grand-duché constitutionnel", "depuis": "2026-12-12"},
            {"etat": 24, "champ": "scene.groupes[nom=Cour du grand-duc].poids", "valeur": 50, "depuis": "2026-12-12"},
            {"etat": 5, "champ": "politique.regime", "valeur": "Autre État", "depuis": "2026-12-12"}]}
        regeneree = fiche_mshiris()
        regeneree["politique"]["regime"] = "Nouveau régime décidé par le moteur"
        fiche, changes, avert = corrections.appliquer(regeneree, corr)
        self.assertEqual(fiche["politique"]["regime"], "Grand-duché constitutionnel")
        self.assertEqual(fiche["scene"]["groupes"][0]["poids"], 50)
        self.assertEqual(changes, ["politique.regime", "scene.groupes[nom=Cour du grand-duc].poids"])
        self.assertEqual(fiche["politique"]["meta"]["source"], ["jugement", "correction"])
        self.assertEqual(regeneree["politique"]["regime"], "Nouveau régime décidé par le moteur")  # copie
        refaire = {d["id"] for c in changes for d in dependances.a_refaire(c)}
        self.assertIn("synthese", refaire)

    def test_verrou_garde_la_valeur_precedente(self):
        corr = {"corrections": [{"etat": 24, "champ": "politique.lois[domaine=suffrage]", "verrou": True}]}
        ancienne = fiche_mshiris()
        nouvelle = fiche_mshiris()
        nouvelle["politique"]["lois"][0] = {"domaine": "suffrage", "regime": "Universel"}
        fiche, changes, _ = corrections.appliquer(nouvelle, corr, ancienne)
        self.assertEqual(fiche["politique"]["lois"][0]["regime"], "Aucun")
        _, _, avert = corrections.appliquer(nouvelle, corr, None)
        self.assertTrue(avert)

    def test_element_de_liste_cree_si_absent(self):
        f = {"id": 1}
        corrections.ecrire(f, "politique.lois[domaine=presse].regime", "Censure")
        self.assertEqual(f["politique"]["lois"], [{"domaine": "presse", "regime": "Censure"}])


class ExtensionsDuMonde(BaseVerif):
    """Une loi et un régime fictifs dans moteur/extensions/ sont acceptés sans changer le Python."""

    def test_loi_et_regime_fictifs(self):
        def f(fiche):
            fiche["politique"]["regimeId"] = "republique-des-lanternes"
            fiche["politique"]["lois"].append({"domaine": "eclairage", "option": "lanternes-obligatoires",
                                               "regime": "Lanternes obligatoires", "consequence": "Nuits claires"})
        r = self.changer(f)
        self.assertEqual(len([c for c in r.avertissements if c.regle == "V11"]), 3)   # régime, domaine, et religion de l'exemple
        io.ecrire_json(self.monde.m.extensions / "lanternes.json", {
            "format": "gmworlds-profil/1.0", "id": "lanternes", "type": "monde", "nom": "Lanternes d'Aganland",
            "regimes": [{"id": "republique-des-lanternes", "nom": "République des lanternes"}],
            "lois": [{"domaine": "eclairage", "libelle": "Éclairage public",
                      "options": [{"id": "lanternes-obligatoires", "nom": "Lanternes obligatoires"}]},
                     {"domaine": "religion", "libelle": "Religion", "options": ["religion d'État"]}]})
        r = self.monde.verifier()
        self.assertEqual(r.erreurs, [], r.texte())
        self.assertNotIn("V11", r.regles(), r.texte())

    def test_extension_fausse_refusee(self):
        io.ecrire_json(self.monde.m.extensions / "faux.json", {"format": "gmworlds-profil/1.0", "id": "Faux!", "type": "monde", "nom": "x"})
        self.assertIn("V01", self.monde.verifier().regles("erreur"))


class Script(BaseVerif):
    def test_code_de_sortie(self):
        cmd = [sys.executable, str(SCRIPTS / "gmw_verifier.py"), str(self.monde.m.dossier)]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("conforme", r.stdout)
        self.monde.fiche["scene"]["groupes"][0]["poids"] = 1
        self.monde.ecrire_fiche()
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 1)
        self.assertIn("[V05]", r.stdout)


@unittest.skipUnless(chemins.carte_test(), "GMW_CARTE_TEST absente : test de carte sauté")
class VerifAganland(unittest.TestCase):
    def test_fiche_mshiris_contre_la_vraie_carte(self):
        carte = io.charger_carte(chemins.carte_test())
        with tempfile.TemporaryDirectory() as d:
            m = chemins.Moteur(Path(d) / "moteur")
            fiche = fiche_mshiris()
            del fiche["societe"]
            fiche["diplomatie"]["relations"] = [{"etat": 3, "nom": "Tseia", "statutFMG": "Enemy"}]
            fiche["synthese"]["puissance"]["indice"] = 7.8        # 7,7 dans la note, carte plus ancienne
            io.ecrire_json(m.etat(24, "Mshiris"), fiche)
            r = verif.verifier(m.dossier, carte=carte)
            self.assertEqual(r.erreurs, [], r.texte())


if __name__ == "__main__":
    unittest.main()
