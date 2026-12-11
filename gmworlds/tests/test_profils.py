"""Étapes 5 et 6 : profils (socle, 7 époques, genres/fantasy, warhammer-40k) et gmw.profils."""
import contextlib
import io as _io
import json
import re
import tempfile
import unittest
from pathlib import Path

from _amorce import PLUGIN

from gmw import chemins, profils, schema  # noqa: E402

PROFILS = PLUGIN / "commun" / "profils"
EPOQUES = ["antiquite", "moyen-age", "age-moderne", "ere-industrielle", "guerres-mondiales", "contemporain", "espace"]


def ecrire(dossier: Path, rel: str, donnees: dict) -> None:
    chemin = dossier / rel / "profil.json"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(json.dumps({"format": "gmworlds-profil/1.0", **donnees}, ensure_ascii=False), encoding="utf-8")


def ids(liste):
    return [profils._cle(x) for x in liste]


class ProfilsLivres(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = profils.Catalogue.charger()

    def test_catalogue_complet_et_sans_erreur(self):
        self.assertEqual(self.catalogue.erreurs, [])
        attendus = {"socle", "fantasy", "warhammer-40k", *EPOQUES}
        self.assertEqual(set(self.catalogue.profils), attendus)
        self.assertEqual(chemins.dossier_profils(), PROFILS)

    def test_chaque_profil_a_son_profil_md(self):
        for pid, p in self.catalogue.profils.items():
            with self.subTest(pid):
                self.assertTrue((p.chemin.parent / "profil.md").is_file())

    def test_chaque_profil_se_resout_et_passe_le_schema(self):
        for pid in self.catalogue.profils:
            with self.subTest(pid):
                resolu = profils.resoudre([pid], self.catalogue)
                r = profils.verifier_resolu(resolu)
                self.assertTrue(r.valide, r.texte())
                self.assertEqual(resolu["type"], "monde")
                for cle in ("regimes", "lois", "groupes", "strates", "secteurs", "recrutement") if pid not in ("socle", "fantasy") else ():
                    self.assertTrue(resolu.get(cle), f"{pid} : liste « {cle} » vide")

    def test_les_epoques_heritent_des_echelles_du_socle(self):
        socle = self.catalogue.trouver("socle").donnees["echelles"]
        for pid in EPOQUES + ["warhammer-40k"]:
            with self.subTest(pid):
                resolu = profils.resoudre([pid], self.catalogue)
                self.assertEqual(resolu["pile"], ["socle", pid])
                self.assertEqual(resolu["echelles"]["relation"], socle["relation"])

    def test_references_internes_coherentes(self):
        """loisTypiques et conditions.regime / classesMonde pointent vers des ids existants."""
        piles = [[e] for e in EPOQUES] + [["warhammer-40k"], ["moyen-age", "fantasy"]]
        for pile in piles:
            resolu = profils.resoudre(pile, self.catalogue)
            options = {l["domaine"]: set(ids(l["options"])) for l in resolu["lois"]}
            regimes = set(ids(resolu["regimes"]))
            classes = set(ids(resolu.get("classesMonde", [])))
            for elt in resolu["regimes"] + resolu["groupes"]:
                with self.subTest(pile=pile, element=elt["id"]):
                    for domaine, option in elt.get("loisTypiques", {}).items():
                        self.assertIn(domaine, options)
                        self.assertIn(option, options[domaine])
                    cond = elt.get("conditions", {})
                    for r in cond.get("regime", []):
                        self.assertIn(r, regimes)
                    for c in cond.get("classesMonde", []):
                        self.assertIn(c, classes)

    def test_ere_industrielle_couvre_l_exemple_du_contrat(self):
        exemple = json.loads((PLUGIN / "tests" / "exemples" / "profil-ere-industrielle.json").read_text(encoding="utf-8"))
        resolu = profils.resoudre(["ere-industrielle"], self.catalogue)
        self.assertIn("monarchie-constitutionnelle", ids(resolu["regimes"]))
        self.assertIn("industriels", ids(resolu["groupes"]))
        suffrage = next(l for l in resolu["lois"] if l["domaine"] == "suffrage")
        self.assertLessEqual(set(exemple["lois"][0]["options"]), set(ids(suffrage["options"])))


class Empilement(unittest.TestCase):
    def test_ere_industrielle_plus_fantasy(self):
        resolu = profils.resoudre(["ere-industrielle", "genres/fantasy"])
        self.assertTrue(profils.verifier_resolu(resolu).valide)
        self.assertEqual(resolu["pile"], ["socle", "ere-industrielle", "fantasy"])
        self.assertEqual(resolu["id"], "ere-industrielle--fantasy")
        self.assertEqual(resolu["nom"], "Ère industrielle + Fantasy")
        self.assertEqual(resolu["inspiration"], "Victoria")  # le genre n'en a pas : celle de l'époque reste
        regimes = ids(resolu["regimes"])
        industriels = ids(profils.resoudre(["ere-industrielle"])["regimes"])
        self.assertEqual(regimes[:len(industriels)], industriels)  # ordre gardé
        self.assertIn("magocratie", regimes)
        domaines = ids(resolu["lois"])
        self.assertEqual(domaines[:4], ["religion", "citoyennete", "justice", "fiscalite"])  # socle d'abord
        self.assertIn("suffrage", domaines)
        self.assertIn("magie", domaines)
        citoyennete = next(l for l in resolu["lois"] if l["domaine"] == "citoyennete")
        self.assertEqual(ids(citoyennete["options"]),
                         ["culture-exclusive", "cultures-tolerees", "egalite-culturelle", "pacte-entre-les-peuples"])
        self.assertEqual(resolu["technologie"]["niveau"], "vapeur, chemin de fer, télégraphe, presse")
        self.assertEqual(len(resolu["technologie"]["effets"]), 5)  # 3 de l'époque + 2 du genre
        self.assertIn("mages", ids(resolu["strates"]))
        self.assertIn("ouvriers", ids(resolu["strates"]))

    def test_warhammer_retire_la_loi_religion_du_socle(self):
        resolu = profils.resoudre(["warhammer-40k"])
        domaines = ids(resolu["lois"])
        self.assertNotIn("religion", domaines)
        self.assertIn("credo", domaines)
        dime = next(l for l in resolu["lois"] if l["domaine"] == "dime")
        self.assertEqual(ids(dime["options"])[:3], ["aptus-non", "solutio-tertius", "solutio-prima"])
        self.assertEqual(ids(dime["options"])[9], "experima")


class RèglesDeFusion(unittest.TestCase):
    """Profils synthétiques : remplacement par id, retirer, échelles, cycle, extensions du monde."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.racine = Path(self.tmp.name)
        ecrire(self.racine, "base", {"id": "base", "type": "socle", "nom": "Base",
                                     "regimes": [{"id": "a", "nom": "A"}, {"id": "b", "nom": "B"}],
                                     "lois": [{"domaine": "d", "libelle": "D", "options": ["x", "y"]}],
                                     "strates": ["s1", "s2"],
                                     "echelles": {"e": ["1", "2", "3"]},
                                     "vocabulaire": {"etat": "État", "ville": "ville"}})
        ecrire(self.racine, "enfant", {"id": "enfant", "type": "epoque", "nom": "Enfant", "herite": "base",
                                       "retirer": ["regimes:b", "s1", "lois.d:x"],
                                       "regimes": [{"id": "a", "nom": "A bis"}, {"id": "c", "nom": "C"}],
                                       "lois": [{"domaine": "d", "libelle": "D bis", "options": ["z"]}],
                                       "echelles": {"e": ["haut", "bas"]},
                                       "vocabulaire": {"ville": "cité"},
                                       "nouveauDomaine": [{"id": "n1", "nom": "N1"}]})

    def tearDown(self):
        self.tmp.cleanup()

    def test_heritage(self):
        cat = profils.Catalogue.charger(self.racine)
        self.assertEqual(cat.erreurs, [])
        r = profils.resoudre(["enfant"], cat)
        self.assertEqual(r["pile"], ["base", "enfant"])
        self.assertEqual(r["regimes"], [{"id": "a", "nom": "A bis"}, {"id": "c", "nom": "C"}])
        self.assertEqual(r["lois"], [{"domaine": "d", "libelle": "D bis", "options": ["y", "z"]}])
        self.assertEqual(r["strates"], ["s2"])
        self.assertEqual(r["echelles"], {"e": ["haut", "bas"]})  # une échelle se remplace
        self.assertEqual(r["vocabulaire"], {"etat": "État", "ville": "cité"})
        self.assertEqual(r["nouveauDomaine"], [{"id": "n1", "nom": "N1"}])  # D17 : liste d'extension
        self.assertNotIn("retirer", r)
        self.assertTrue(profils.verifier_resolu(r).valide)

    def test_extension_du_monde_appliquee_en_dernier(self):
        moteur = chemins.Moteur(self.racine / "monde" / "moteur")
        moteur.extensions.mkdir(parents=True)
        (moteur.extensions / "lois-locales.json").write_text(json.dumps({
            "format": "gmworlds-profil/1.0", "id": "lois-locales", "type": "extension", "nom": "Lois locales",
            "lois": [{"domaine": "d", "libelle": "D", "options": ["w"]}]}), encoding="utf-8")
        cat = profils.Catalogue.charger(self.racine / "base", self.racine / "enfant")
        r = profils.resoudre(["enfant"], cat, moteur.extensions)
        self.assertEqual(r["pile"], ["base", "enfant", "lois-locales"])
        self.assertEqual(r["lois"][0]["options"], ["y", "z", "w"])

    def test_heritage_circulaire_refuse(self):
        ecrire(self.racine, "boucle1", {"id": "boucle1", "type": "epoque", "nom": "B1", "herite": "boucle2"})
        ecrire(self.racine, "boucle2", {"id": "boucle2", "type": "epoque", "nom": "B2", "herite": "boucle1"})
        cat = profils.Catalogue.charger(self.racine)
        with self.assertRaisesRegex(profils.ErreurProfil, "circulaire"):
            profils.resoudre(["boucle1"], cat)

    def test_profil_inconnu_et_doublon(self):
        ecrire(self.racine, "double", {"id": "x", "type": "extension", "nom": "X",
                                       "regimes": [{"id": "a", "nom": "A"}, {"id": "a", "nom": "A2"}]})
        cat = profils.Catalogue.charger(self.racine)
        self.assertTrue(any("deux fois" in e for e in cat.erreurs))
        with self.assertRaisesRegex(profils.ErreurProfil, "introuvable"):
            profils.Catalogue.charger(self.racine / "base").trouver("absent")


class AucunCatalogueDansLeCode(unittest.TestCase):
    def test_aucun_id_de_profil_dans_le_code(self):
        """D17 : les listes vivent dans les données ; aucun id d'élément livré n'apparaît dans le code."""
        code = (PLUGIN / "commun" / "lib" / "gmw" / "profils.py").read_text(encoding="utf-8")
        code += (PLUGIN / "commun" / "scripts" / "gmw_profil.py").read_text(encoding="utf-8")
        code = re.sub(r'"""(.|\n)*?"""', "", code)  # docstrings (exemples d'usage) exclues
        elements = set()
        for p in profils.Catalogue.charger().profils.values():
            for valeur in p.donnees.values():
                if isinstance(valeur, list):
                    elements |= {profils._cle(x) for x in valeur if isinstance(x, dict)}
        trouves = sorted(e for e in elements if re.search(rf'["\']{re.escape(e)}["\']', code))
        self.assertEqual(trouves, [])


class LigneDeCommande(unittest.TestCase):
    def lancer(self, *args):
        import importlib.util
        spec = importlib.util.spec_from_file_location("gmw_profil", PLUGIN / "commun" / "scripts" / "gmw_profil.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        sortie = _io.StringIO()
        with contextlib.redirect_stdout(sortie):
            code = module.main(list(args))
        return code, sortie.getvalue()

    def test_verifier(self):
        code, texte = self.lancer("--verifier")
        self.assertEqual(code, 0, texte)
        self.assertIn("10 profil(s)", texte)

    def test_resoudre_dans_moteur(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, texte = self.lancer("--resoudre", "moyen-age", "genres/fantasy", "--moteur", tmp)
            self.assertEqual(code, 0, texte)
            r = schema.valider_fichier(Path(tmp) / "profil.json", type_attendu="profil")
            self.assertTrue(r.valide, r.texte())

    def test_profil_inconnu(self):
        code, texte = self.lancer("--resoudre", "renaissance-elfique")
        self.assertEqual(code, 1)
        self.assertIn("introuvable", texte)


if __name__ == "__main__":
    unittest.main()
