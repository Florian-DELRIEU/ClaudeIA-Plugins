"""Étape 10 : orchestration (gmw.moteur, gmw_moteur.py) : modes, archives, avancement, propositions."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from _amorce import PLUGIN

from gmw import chemins, io, moteur  # noqa: E402

sys.path.insert(0, str(PLUGIN / "commun" / "scripts"))
import gmw_section  # noqa: E402

FICHE = PLUGIN / "tests" / "exemples" / "24-mshiris-complet.json"
CARTE = chemins.carte_test()
STRUCTURE = ("identite", "politique", "societe", "economie", "culture", "militaire", "personnages")


def carte_avec_guerre(source: Path, cible: Path, a: int, b: int) -> None:
    """Copie de la carte où a et b sont en guerre (fichier neuf ; la carte de test n'est jamais touchée)."""
    from fmg import FmgMap
    m = FmgMap.load(source, allow_newer=True)
    etats = m.get("states")
    for x, y in ((a, b), (b, a)):
        next(e for e in etats if isinstance(e, dict) and e.get("i") == x)["diplomacy"][y] = "Enemy"
    m.mark_dirty("states")
    m.save(cible)


def empreinte_dossier(dossier: Path) -> dict:
    return {p.relative_to(dossier).as_posix(): p.read_bytes() for p in sorted(dossier.rglob("*")) if p.is_file()}


class Unitaires(unittest.TestCase):
    def test_couches_en_donnees(self):
        c = moteur.couches()
        self.assertEqual(c["politique"], "structure")
        self.assertEqual(c["scene"], "dynamique")
        self.assertEqual(c["finances"], "conjoncture")

    def test_ecarts_au_plus_fin(self):
        vieux = {"regime": "A", "lois": [{"domaine": "presse", "option": "libre"}, {"domaine": "suffrage", "option": "aucun"}]}
        neuf = {"regime": "A", "lois": [{"domaine": "presse", "option": "censure"}, {"domaine": "suffrage", "option": "aucun"}]}
        e = moteur.ecarts("politique", vieux, neuf)
        self.assertEqual([x[0] for x in e], ["politique.lois[domaine=presse]"])

    def test_propositions_aller_retour(self):
        with tempfile.TemporaryDirectory() as d:
            m = chemins.Moteur(Path(d) / "moteur")
            n = moteur.ajouter_proposition(m, {"id": 24, "nom": "Mshiris"}, "politique.lois[domaine=presse]",
                                           {"option": "libre"}, {"option": "censure"}, "guerre")
            self.assertEqual(n, 1)
            p = moteur.lire_propositions(m)[0]
            self.assertEqual((p["etat"], p["champ"], p["propose"], p["statut"]), (24, "politique.lois[domaine=presse]",
                                                                                   {"option": "censure"}, "en attente"))
            moteur.decider_proposition(m, 1, accepter=True)
            corr = io.lire_json(m.corrections)["corrections"]
            self.assertEqual(corr[0]["valeur"], {"option": "censure"})
            self.assertEqual(moteur.lire_propositions(m)[0]["statut"], "acceptée")
            with self.assertRaises(moteur.ErreurMoteur):
                moteur.decider_proposition(m, 1, accepter=False)


@unittest.skipUnless(CARTE, "GMW_CARTE_TEST absent : test de bout en bout sauté")
class BoutEnBout(unittest.TestCase):
    """Création (fiche complète de Mshiris), 2e passage inchangé, actualisation après une guerre, recalcul."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.monde = Path(cls.tmp.name)
        cls.carte = cls.monde / "Monde.map"
        shutil.copy2(CARTE, cls.carte)
        cls.m = chemins.Moteur(cls.monde / "moteur")
        cls.m.etats.mkdir(parents=True)
        shutil.copy2(FICHE, cls.m.etats / "24-mshiris.json")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_parcours(self):
        version = io.charger_carte(self.carte).fmg
        if version.version_status != "supported":  # l'étape 3 écrit une carte modifiée : impossible sur une autre version
            self.skipTest(f"GMW_CARTE_TEST en {version.version_text} : ré-enregistre-la dans la version de FMG visée par fmg/")
        m = self.m
        # 1. création : fiche déjà complète → rien à faire ; terminer → 0 erreur
        c = moteur.preparer(self.carte, m, ["ere-industrielle"], "gmworlds 0.6.0", etats=[24])
        self.assertEqual(c["mode"], "creation")
        self.assertEqual(c["aFaire"], {})
        r = moteur.terminer(m, self.carte)["rapport"]
        self.assertEqual(r.erreurs, [], r.texte())
        index = io.lire_json(m.index)
        self.assertTrue(index["autres"]["termine"])
        self.assertEqual(index["banque"]["origine"], "moteur")
        self.assertTrue((m.tableaux / "puissance.csv").is_file())

        # 2. deuxième passage, carte inchangée : aucun fichier modifié
        avant = empreinte_dossier(m.dossier)
        c = moteur.preparer(self.carte, m, None, "gmworlds 0.6.0", etats=[24])
        self.assertTrue(c["rien"])
        self.assertEqual(empreinte_dossier(m.dossier), avant)

        # 3. carte modifiée : guerre Mshiris (24) – Ferevilia (5)
        ancienne = io.lire_json(m.etats / "24-mshiris.json")
        guerre = self.monde / "Monde-guerre.map"
        carte_avec_guerre(self.carte, guerre, 24, 5)
        self.carte.unlink()
        guerre.rename(self.carte)
        c = moteur.preparer(self.carte, m, None, "gmworlds 0.6.0", etats=[24])
        self.assertEqual(c["mode"], "actualisation")
        self.assertTrue(Path(c["archive"], "etats", "24-mshiris.json").is_file())
        self.assertEqual(c["aFaire"], {"24": ["diplomatie", "scene", "partis", "synthese"]})
        self.assertTrue(any("guerre" in i for i in c["indices"][24]))
        fiche = io.lire_json(m.etats / "24-mshiris.json")
        rel5 = next(r for r in fiche["diplomatie"]["relations"] if r["etat"] == 5)
        self.assertEqual(rel5["statutFMG"], "Enemy")                       # Conjoncture mise à jour
        self.assertNotIn("relation", rel5)                                  # à décider par Claude
        for s in STRUCTURE:                                                 # Structure intacte
            self.assertEqual(fiche[s], ancienne[s], s)

        # Claude décide la diplomatie ; un changement de loi devient une proposition
        rels = [{k: r[k] for k in ("etat", "relation", "attitude") if k in r} for r in fiche["diplomatie"]["relations"]]
        for r in rels:
            if r["etat"] == 5:
                r.update(relation="Guerre", attitude="Belliqueuse")
        cr = gmw_section.ecrire(m, "24", "diplomatie", {"diplomatie": {"relations": rels}})
        self.assertEqual(cr["erreurs"], [])
        pol = {k: v for k, v in fiche["politique"].items() if k != "meta"}
        pol["lois"] = [dict(l, option="censure", regime="Censure") if l["domaine"] == "presse" else l for l in pol["lois"]]
        cr = gmw_section.ecrire(m, "24", "politique", {"identite": {}, "politique": pol})
        self.assertEqual(cr["erreurs"], [])
        self.assertEqual(len(cr["propositions"]), 1)
        self.assertEqual(io.lire_json(m.etats / "24-mshiris.json")["politique"], ancienne["politique"])
        p = moteur.lire_propositions(m)[0]
        self.assertEqual(p["champ"], "politique.lois[domaine=presse]")

        # scène : glissement au-delà de l'inertie → proposition, scène gardée
        scene = {k: v for k, v in fiche["scene"].items() if k != "meta"}
        scene["groupes"][0]["poids"] += 10
        scene["groupes"][1]["poids"] -= 10
        cr = gmw_section.ecrire(m, "24", "scene", {"scene": scene})
        self.assertTrue(cr["propositions"])
        self.assertEqual(io.lire_json(m.etats / "24-mshiris.json")["scene"]["groupes"], ancienne["scene"]["groupes"])
        # partis et mouvements : domaine revu avec la scène ; soutien trop changé → proposition, section gardée
        dec = {s: {k: v for k, v in fiche[s].items() if k != "meta"} for s in ("partis", "mouvements")}
        dec["mouvements"]["mouvements"][0]["soutien"] += 6
        cr = gmw_section.ecrire(m, "24", "partis", dec)
        self.assertEqual(cr["erreurs"], [])
        self.assertTrue(cr["propositions"])
        self.assertEqual(io.lire_json(m.etats / "24-mshiris.json")["mouvements"], ancienne["mouvements"])
        self.assertEqual(moteur.a_faire(io.lire_json(m.index)), {"24": ["synthese"]})

        # 4. Florian accepte la proposition de loi : correction, puis recalcul
        moteur.decider_proposition(m, p["n"], accepter=True)
        moteur.noter_fait(m, 24, "scene")
        moteur.noter_fait(m, 24, "synthese")
        c = moteur.recalculer(m)
        fiche = io.lire_json(m.etats / "24-mshiris.json")
        presse = next(l for l in fiche["politique"]["lois"] if l["domaine"] == "presse")
        self.assertEqual(presse["option"], "censure")
        self.assertIn("economie", c["aFaire"]["24"])
        self.assertEqual(io.lire_json(m.index)["mode"], "recalcul")


if __name__ == "__main__":
    unittest.main()
