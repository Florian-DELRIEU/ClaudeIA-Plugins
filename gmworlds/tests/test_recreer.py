"""0.41.0 : fiches créées par une ancienne version du plugin (avis, --recreer) et homonymes entre États (V27)."""
import json
import unittest
from types import SimpleNamespace
from unittest import mock

from _amorce import PLUGIN  # noqa: F401
from test_verif import Monde

from gmw import io, moteur


class Recreer(unittest.TestCase):
    def setUp(self):
        self.monde = Monde()
        self.addCleanup(self.monde.fermer)
        self.m = self.monde.m
        index = io.lire_json(self.m.index)
        index["plugin"] = "gmworlds 0.28.0"
        index["autres"] = {"termine": True, "aFaire": {}}
        self.empreinte = index["carte"]["empreinte"]
        io.ecrire_json(self.m.index, index)

    def preparer(self, plugin="gmworlds 0.41.0", empreinte=None, **options):
        faits = io.lire_json(self.m.faits)
        faits["carte"]["empreinte"] = empreinte or self.empreinte
        carte = SimpleNamespace(empreinte=empreinte or self.empreinte, avertissements=[])
        with mock.patch.object(moteur.io, "charger_carte", return_value=carte), \
                mock.patch.object(moteur._faits, "calculer", return_value=faits):
            return moteur.preparer(self.m.dossier.parent / "x.map", self.m, None, plugin, **options)

    def avis(self, plugin="gmworlds 0.41.0"):
        return " ".join(moteur.avis_version(self.m, moteur.lire_index(self.m), plugin))

    def test_avis_sans_rien_ecrire(self):
        avant = self.m.index.read_bytes()
        self.assertTrue(self.preparer()["rien"])
        self.assertIn("0.28.0", self.avis())
        self.assertIn("--recreer", self.avis())
        self.assertEqual(self.m.index.read_bytes(), avant)

    def test_une_actualisation_ne_fait_pas_taire_l_avis(self):
        self.assertEqual(self.preparer(empreinte="sha256:" + "f" * 64)["mode"], "actualisation")
        self.assertEqual(moteur.lire_index(self.m)["plugin"], "gmworlds 0.41.0")
        self.assertIn("0.28.0", self.avis())

    def test_actualisation_ancienne_retrouvee_dans_les_archives(self):
        moteur.archiver(self.m, io.lire_json(self.m.index))
        index = io.lire_json(self.m.index)
        index.update(plugin="gmworlds 0.40.0", generation=index["generation"] + 1)      # actualisé avant la 0.41.0
        io.ecrire_json(self.m.index, index)
        self.assertIn("0.28.0", self.avis())

    def test_recreer(self):
        ancienne = self.m.etat(24, "Mshiris").read_bytes()
        generation = io.lire_json(self.m.index)["generation"]
        c = self.preparer(recreer=True)
        self.assertEqual((c["mode"], c["generation"]), ("creation", generation + 1))
        self.assertIn("politique", c["aFaire"]["24"])
        self.assertFalse(self.m.etat(24, "Mshiris").exists())
        archives = list(self.m.archives.glob("*/etats/24-mshiris.json"))
        self.assertEqual([a.read_bytes() for a in archives], [ancienne])
        index = moteur.lire_index(self.m)
        self.assertEqual(index["autres"]["creePar"]["24"], "gmworlds 0.41.0")
        index["etats"] = [{"id": 24, "nom": "Mshiris", "fichier": "etats/24-mshiris.json", "origine": "creation"}]
        self.assertEqual(moteur.avis_version(self.m, index, "gmworlds 0.41.0"), [])

    def test_recreer_quelques_etats_demande_une_carte_inchangee(self):
        with self.assertRaises(moteur.ErreurMoteur):
            self.preparer(recreer=True, etats=[24], empreinte="sha256:" + "f" * 64)
        self.assertTrue(self.m.etat(24, "Mshiris").is_file())

    def test_fiche_non_archivee_jamais_retiree(self):
        archive = moteur.archiver(self.m, io.lire_json(self.m.index))
        (archive / "etats" / "24-mshiris.json").write_text("{}", encoding="utf-8")
        with self.assertRaises(moteur.ErreurMoteur):
            moteur.retirer_archivees(self.m, archive, [24])
        self.assertTrue(self.m.etat(24, "Mshiris").is_file())

    def test_version_inconnue_ou_a_jour(self):
        index = io.lire_json(self.m.index)
        for plugin in ("gmworlds 0.41.0", "gmworlds 0.0.0", "gmworlds"):
            self.assertEqual(moteur.avis_version(self.m, {**index, "plugin": plugin}, "gmworlds 0.41.0"), [])


class Homonymes(unittest.TestCase):
    def test_V27(self):
        monde = Monde()
        self.addCleanup(monde.fermer)
        monde.fiche["personnages"] = {"meta": {"source": "banque", "generation": 1}, "fiches": [
            {"nom": "Gonzalo Cisneros", "role": "Ministre"}, {"nom": "Seul", "role": "Général"}]}
        monde.ecrire_fiche()
        self.assertNotIn("V27", monde.verifier().regles())           # un seul État : le même nom peut revenir
        autre = json.loads(json.dumps(monde.fiche))
        autre.update(id=5, nom="Ferevilia")
        autre["personnages"]["fiches"] = [{"nom": "Gonzalo CISNEROS", "role": "Général"}]
        autre["scene"]["groupes"][0].pop("chef", None)
        io.ecrire_json(monde.m.etat(5, "Ferevilia"), autre)
        constats = [c for c in monde.verifier().constats if c.regle == "V27"]
        self.assertEqual({c.fichier for c in constats}, {"etats/24-mshiris.json", "etats/5-ferevilia.json"})
        self.assertTrue(all(c.niveau == "avertissement" and "isneros" in c.message.lower() and "Seul" not in c.message
                            for c in constats))


if __name__ == "__main__":
    unittest.main()
