"""Étapes 11 et 12 : banque (gmw_relations.py, gmw_migrer_docs.py) et tableaux (gmw_tableaux.py)."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _amorce import PLUGIN

from gmw import banque, chemins, io, moteur, tableaux  # noqa: E402

SCRIPTS = PLUGIN / "commun" / "scripts"
FICHE = PLUGIN / "tests" / "exemples" / "24-mshiris-complet.json"
CARTE = chemins.carte_test()
#: Banque docs/ d'un monde de référence (jamais dans le dépôt) ; tests sautés si absente.
BANQUE = Path(os.environ.get("GMW_BANQUE_TEST", "")) if os.environ.get("GMW_BANQUE_TEST") else None
DOCS_RELATIONS = PLUGIN.parent / "azgaars" / "skills" / "azgaars-lire" / "scripts" / "docs_relations.py"

REQUETES = [["Monilmaria", "Mshiris"], ["Tseia", "--tous"], ["Lisa", "Huban", "--historique"], ["Catalina II", "Keoni Kealoha"],
            ["Ferevilia", "--tous", "--historique"], ["Inconnu", "Mshiris"]]


def lancer(script: Path, *args) -> tuple[int, dict]:
    r = subprocess.run([sys.executable, "-B", str(script), *args, "--format", "json"], capture_output=True, text=True,
                       encoding="utf-8")                 # -B : pas de __pycache__ dans le dossier d'Azgaars
    donnees = json.loads(r.stdout)
    donnees.pop("docs", None)                       # chemin de la banque lue : seul écart attendu
    return r.returncode, donnees


@unittest.skipUnless(CARTE and BANQUE and BANQUE.is_dir() and DOCS_RELATIONS.is_file(),
                     "GMW_CARTE_TEST, GMW_BANQUE_TEST ou Azgaars absents : comparaison sautée")
class Relations(unittest.TestCase):
    """gmw_relations.py donne les mêmes réponses que docs_relations.py d'Azgaars sur la même banque."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        monde = Path(cls.tmp.name)
        cls.carte = monde / "Monde.map"
        shutil.copy2(CARTE, cls.carte)
        shutil.copytree(BANQUE, monde / "docs")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_memes_reponses_sur_docs(self):
        for requete in REQUETES:
            with self.subTest(requete=requete):
                self.assertEqual(lancer(DOCS_RELATIONS, "--map", str(self.carte), *requete),
                                 lancer(SCRIPTS / "gmw_relations.py", "--map", str(self.carte), *requete))

    def test_memes_reponses_apres_copie_dans_moteur(self):
        m = chemins.Moteur(self.carte.parent / "moteur")
        copies = banque.migrer_docs(self.carte.parent / "docs", m)
        self.assertIn("relations.csv", copies)
        self.assertTrue((self.carte.parent / "docs" / "relations.csv").is_file())     # rien n'est supprimé
        self.assertEqual(banque.dossier_banque(None, self.carte), m.banque)
        for requete in REQUETES[:3]:
            with self.subTest(requete=requete):
                self.assertEqual(lancer(DOCS_RELATIONS, "--map", str(self.carte), "--docs", str(self.carte.parent / "docs"), *requete),
                                 lancer(SCRIPTS / "gmw_relations.py", "--map", str(self.carte), *requete))
        self.assertEqual(banque.migrer_docs(self.carte.parent / "docs", m), [])            # 2e copie : rien

    def test_copie_refuse_un_fichier_different(self):
        with tempfile.TemporaryDirectory() as d:
            m = chemins.Moteur(Path(d) / "moteur")
            m.banque.mkdir(parents=True)
            (m.banque / "relations.csv").write_text("autre", encoding="utf-8")
            with self.assertRaises(banque.ErreurBanque):
                banque.migrer_docs(self.carte.parent / "docs", m)


@unittest.skipUnless(CARTE, "GMW_CARTE_TEST absent")
class Tableaux(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        monde = Path(cls.tmp.name)
        cls.carte = monde / "Monde.map"
        shutil.copy2(CARTE, cls.carte)
        cls.m = chemins.Moteur(monde / "moteur")
        cls.m.etats.mkdir(parents=True)
        shutil.copy2(FICHE, cls.m.etats / "24-mshiris.json")
        moteur.preparer(cls.carte, cls.m, ["ere-industrielle"], "gmworlds 0.6.0", etats=[24])
        cls.r = subprocess.run([sys.executable, str(SCRIPTS / "gmw_tableaux.py"), str(cls.m.dossier)],
                               capture_output=True, text=True, encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_format_excel_francais(self):
        self.assertEqual(self.r.returncode, 0, self.r.stdout)
        for nom in ("puissance.csv", "finances.csv"):
            brut = (self.m.tableaux / nom).read_bytes()
            self.assertTrue(brut.startswith(b"\xef\xbb\xbf"), nom)                 # BOM UTF-8
            self.assertIn(b"\r\n", brut)
            self.assertNotIn(b"\n", brut.replace(b"\r\n", b""))                     # CRLF seulement
            self.assertEqual(io.lire_csv(self.m.tableaux / nom)[0], tableaux.COLONNES[nom])
        self.assertIn("140,28", (self.m.tableaux / "finances.csv").read_text(encoding="utf-8-sig"))

    def test_valeurs_egales_aux_fiches(self):
        fiche = io.lire_json(self.m.etats / "24-mshiris.json")
        faits = io.lire_json(self.m.faits)["etats"]
        f = next(e for e in faits if e["id"] == 24)
        ligne = dict(zip(tableaux.COLONNES["finances.csv"], io.lire_csv(self.m.tableaux / "finances.csv")[1]))
        fin = fiche["finances"]
        attendu = {"recettes": fin["recettes"], "rang_recettes": fin["rangRecettes"], "solde": fin["solde"],
                   "rang_solde": fin["rangSolde"], "corruption_pct": fin["corruptionPct"], "taxe_ventes": fin["taxeVentes"],
                   "capitation": fin["capitation"],
                   "part_armee": next(d["part"] for d in fin["depenses"] if d["poste"] == "armee")}
        for cle, valeur in attendu.items():
            self.assertEqual(tableaux.lire_nombre(ligne[cle]), valeur, cle)
        ligne = dict(zip(tableaux.COLONNES["puissance.csv"], io.lire_csv(self.m.tableaux / "puissance.csv")[1]))
        p = fiche["synthese"]["puissance"]
        self.assertEqual(tableaux.lire_nombre(ligne["population"]), fiche["identite"]["population"]["totale"])
        self.assertEqual(tableaux.lire_nombre(ligne["indice"]), p["indice"])
        self.assertEqual(tableaux.lire_nombre(ligne["rang"]), p["rang"])
        self.assertEqual(ligne["categorie"], p["categorie"])
        self.assertEqual(tableaux.lire_nombre(ligne["industrie"]), f["industrie"])
        self.assertEqual(tableaux.lire_nombre(ligne["puissance_militaire"]), f["forces"]["puissanceMilitaire"])

    def test_matrices_depuis_les_fiches(self):
        banque.construire_matrices(self.m)
        lignes = io.lire_csv(self.m.tableaux / "relations.csv")                 # tous les CSV générés : tableaux/
        self.assertEqual(lignes[0][0], "Vue de \\ Vers")
        self.assertEqual(lignes[1][0], "Mshiris")
        self.assertFalse((self.m.banque / "relations.csv").exists())            # la banque n'est pas écrite
        self.assertEqual(banque.fichier(self.m.banque, "relations.csv"), self.m.tableaux / "relations.csv")

    def test_tous_les_csv_dans_tableaux(self):
        tableaux.ecrire(self.m)
        self.assertEqual(sorted(p.name for p in self.m.tableaux.glob("*.csv")),
                         sorted(tableaux.FICHIERS + tableaux.FACULTATIFS))       # la fiche d'essai a partis et mouvements
        self.assertEqual(tableaux.ecarts(self.m), [])


@unittest.skipUnless(CARTE, "GMW_CARTE_TEST absent")
class CsvToujoursAJour(unittest.TestCase):
    """Les CSV générés suivent les fiches : régénérés à chaque écriture ; V15 échoue si l'un d'eux diffère."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        monde = Path(self.tmp.name)
        self.carte = monde / "Monde.map"
        shutil.copy2(CARTE, self.carte)
        self.m = chemins.Moteur(monde / "moteur")
        self.m.etats.mkdir(parents=True)
        shutil.copy2(FICHE, self.m.etats / "24-mshiris.json")
        moteur.preparer(self.carte, self.m, ["ere-industrielle"], "gmworlds 0.9.0", etats=[24])

    def tearDown(self):
        self.tmp.cleanup()

    def test_preparer_produit_des_csv_a_jour(self):
        self.assertEqual(tableaux.ecarts(self.m), [])
        self.assertTrue((self.m.tableaux / "finances.csv").is_file())

    def test_fiche_modifiee_a_la_main_detectee_puis_corrigee(self):
        from gmw import verif
        chemin = self.m.etats / "24-mshiris.json"
        fiche = io.lire_json(chemin)
        fiche["nom"] = "Mshiris-Neuve"                                           # retouche hors des scripts
        io.ecrire_json(chemin, fiche)
        self.assertIn("tableaux/finances.csv", tableaux.ecarts(self.m))
        v15 = [c for c in verif.verifier(self.m.dossier).erreurs if c.regle == "V15"]
        self.assertTrue(v15, "V15 doit signaler un CSV obsolète")
        r = subprocess.run([sys.executable, str(SCRIPTS / "gmw_tableaux.py"), str(self.m.dossier)],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(tableaux.ecarts(self.m), [])
        self.assertFalse([c for c in verif.verifier(self.m.dossier).erreurs if c.regle == "V15"])

    def test_section_ecrite_regenere_les_csv(self):
        sys.path.insert(0, str(SCRIPTS))
        import gmw_section
        (self.m.tableaux / "finances.csv").write_bytes(b"obsolete")
        compte = gmw_section.ecrire(self.m, "24", "economie", {"finances": {}})
        self.assertFalse(compte["erreurs"], compte["erreurs"])
        self.assertEqual(tableaux.ecarts(self.m), [])

    def test_ancien_emplacement_tenu_identique(self):
        index = io.lire_json(self.m.index)
        index["banque"] = {"origine": "moteur"}
        moteur.ecrire_index(self.m, index)
        self.m.banque.mkdir(exist_ok=True)
        (self.m.banque / "relations.csv").write_text("ancienne matrice", encoding="utf-8")
        self.assertIn("banque/relations.csv", tableaux.ecarts(self.m))
        tableaux.ecrire(self.m)
        self.assertEqual((self.m.banque / "relations.csv").read_bytes(), (self.m.tableaux / "relations.csv").read_bytes())
        self.assertFalse((self.m.banque / "attitudes.csv").exists())             # rien n'est créé dans banque/


@unittest.skipUnless(CARTE and BANQUE and BANQUE.is_dir(), "GMW_CARTE_TEST ou GMW_BANQUE_TEST absent")
class RecopieAutomatique(unittest.TestCase):
    """docs/ présent : recopié dans moteur/banque/ à la génération, sans écraser ; docs/ absent : rien de copié."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.monde = Path(self.tmp.name)
        self.carte = self.monde / "Monde.map"
        shutil.copy2(CARTE, self.carte)
        self.m = chemins.Moteur(self.monde / "moteur")

    def tearDown(self):
        self.tmp.cleanup()

    def test_docs_recopie_a_la_generation(self):
        shutil.copytree(BANQUE, self.monde / "docs")
        moteur.preparer(self.carte, self.m, ["ere-industrielle"], "gmworlds 0.10.0", etats=[24])
        self.assertEqual((self.m.banque / "relations.csv").read_bytes(), (BANQUE / "relations.csv").read_bytes())
        self.assertEqual(io.lire_json(self.m.index)["banque"]["origine"], "docs")
        self.assertTrue((self.monde / "docs" / "relations.csv").is_file())                     # rien supprimé

    def test_fichier_different_jamais_ecrase(self):
        shutil.copytree(BANQUE, self.monde / "docs")
        self.m.banque.mkdir(parents=True)
        (self.m.banque / "relations.csv").write_text("modifiée par Florian", encoding="utf-8")
        compte = moteur.preparer(self.carte, self.m, ["ere-industrielle"], "gmworlds 0.10.0", etats=[24])
        self.assertEqual((self.m.banque / "relations.csv").read_text(encoding="utf-8"), "modifiée par Florian")
        self.assertTrue(any("non recopiée" in a for a in compte["avertissements"]))

    def test_sans_docs_banque_generee(self):
        moteur.preparer(self.carte, self.m, ["ere-industrielle"], "gmworlds 0.10.0", etats=[24])
        self.assertFalse((self.m.banque / "relations.csv").exists())
        self.assertNotEqual((io.lire_json(self.m.index).get("banque") or {}).get("origine"), "docs")


class Nombres(unittest.TestCase):
    def test_virgule_decimale(self):
        self.assertEqual(tableaux.nombre(140.28), "140,28")
        self.assertEqual(tableaux.nombre(12), "12")
        self.assertIsNone(tableaux.nombre(None))
        self.assertEqual(tableaux.lire_nombre("0,63"), 0.63)


if __name__ == "__main__":
    unittest.main()
