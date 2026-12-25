"""gm-incarnation : brouillard de guerre (entre États, entre acteurs), journal, écriture limitée à incarnations/."""
import copy
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from _amorce import PLUGIN

SKILL = PLUGIN / "skills" / "gm-incarnation"
SCRIPT = SKILL / "scripts" / "gmw_incarnation.py"

PERSONNAGES = """# Personnages
## Mshiris
### Adewale III — Grand-duc
- **Caractère** : pieux, CARACTERE-DUC
- **Niveau** : 4 · **Fonction** : souverain
- **Défend** : DEFEND-DUC · **Veut** : VEUT-DUC · **Craint** : CRAINT-DUC · **Limite** : LIMITE-DUC
- **Voix** : VOIX-DUC · **Fermeté** : 2
### Tunde Afolabi — Général
- **Caractère** : franc
- **Veut** : VEUT-GENERAL
## Tseia
### Ade — Empereur
- **Veut** : VEUT-EMPEREUR
"""
JOURNAL = """# Journal de Mshiris
## 1848-03-12 — TITRE-REVELATEUR
- Public : FAIT-PUBLIC
- Interne : FAIT-INTERNE
- Secret [Clergé d'Afin ; Kayode Ajayi] : FAIT-SECRET
  SUITE-SECRET
- FAIT-SANS-ETIQUETTE
"""


def empreintes(dossier: Path) -> dict:
    return {p.relative_to(dossier): hashlib.sha256(p.read_bytes()).hexdigest() for p in dossier.rglob("*") if p.is_file()}


class Incarnation(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory()
        self.addCleanup(self._t.cleanup)
        self.monde = Path(self._t.name) / "Mon monde"
        self.moteur = self.monde / "moteur"
        (self.moteur / "etats").mkdir(parents=True)
        (self.moteur / "banque").mkdir()
        fiche = json.loads((PLUGIN / "tests" / "exemples" / "24-mshiris-complet.json").read_text(encoding="utf-8"))
        fiche["diplomatie"]["strategie"] = "STRATEGIE-M"
        tseia = copy.deepcopy(fiche)   # mêmes noms de personnages : l'homonyme ne doit pas livrer sa fiche
        clerge = next(g for g in fiche["scene"]["groupes"] if g["id"] == "clerge")
        clerge.update(leviers="LEVIERS-CLERGE", raison="RAISON-CLERGE")
        tseia.update(id=3, nom="Tseia", champFutur={"x": "CHAMP-FUTUR"})
        tseia["diplomatie"] = {"strategie": "STRATEGIE-T", "relations": [
            {"etat": 24, "nom": "Mshiris", "statutFMG": "Enemy", "relation": "Guerre", "attitude": "ATTITUDE-T", "enjeu": "ENJEU-T"}]}
        tseia["militaire"]["faiblesses"] = ["FAIBLESSE-T"]
        tseia["militaire"]["nouveau"] = "NOUVEAU-T"
        tseia["synthese"]["fragilites"] = ["FRAGILITE-T"]
        tseia["finances"]["recettes"] = 98765
        for f in (fiche, tseia):
            (self.moteur / "etats" / f"{f['id']}-{f['nom'].lower()}.json").write_text(json.dumps(f, ensure_ascii=False), encoding="utf-8")
        (self.moteur / "banque" / "personnages.md").write_text(PERSONNAGES, encoding="utf-8")
        (self.monde / "incarnations" / "24-mshiris").mkdir(parents=True)
        (self.monde / "incarnations" / "24-mshiris" / "journal.md").write_text(JOURNAL, encoding="utf-8")
        (self.monde / "incarnations" / "chronique.md").write_text("# Chronique\n- CHRONIQUE\n", encoding="utf-8")

    def lancer(self, *args, code=0):
        r = subprocess.run([sys.executable, str(SCRIPT), args[0], str(self.moteur), *args[1:]],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def contient(self, texte, *mots):
        for mot in mots:
            self.assertIn(mot, texte)

    def cache(self, texte, *mots):
        for mot in mots:
            self.assertNotIn(mot, texte)

    def test_etat_sait_tout_de_lui_et_le_public_des_autres(self):
        t = self.lancer("etat", "24")
        self.contient(t, "STRATEGIE-M", "LEVIERS-CLERGE", "VEUT-DUC", "VEUT-GENERAL", "FAIT-SECRET", "CHRONIQUE", "## Tseia (3)", "Enemy")
        self.cache(t, "STRATEGIE-T", "ATTITUDE-T", "ENJEU-T", "FAIBLESSE-T", "FRAGILITE-T", "98765", "VEUT-EMPEREUR", "CHAMP-FUTUR", "NOUVEAU-T")

    def test_l_autre_ne_lit_pas_le_journal(self):
        self.cache(self.lancer("etat", "Tseia"), "FAIT-", "TITRE-REVELATEUR", "STRATEGIE-M", "VEUT-DUC", "LEVIERS-CLERGE")

    def test_acteur_hors_du_pouvoir(self):
        t = self.lancer("acteur", "24", "Clergé d'Afin")
        self.contient(t, "gouvernement : non", "LEVIERS-CLERGE", "FAIT-PUBLIC", "FAIT-SECRET", "SUITE-SECRET", "DEFEND-DUC", "VOIX-DUC")
        self.cache(t, "FAIT-INTERNE", "FAIT-SANS-ETIQUETTE", "TITRE-REVELATEUR", "STRATEGIE-", "140.28",
                   "VEUT-DUC", "CRAINT-DUC", "LIMITE-DUC", "CARACTERE-DUC", "VEUT-GENERAL")

    def test_acteur_non_initie(self):
        t = self.lancer("acteur", "24", "paysannerie")
        self.contient(t, "FAIT-PUBLIC")
        self.cache(t, "FAIT-SECRET", "SUITE-SECRET", "LEVIERS-CLERGE", "RAISON-CLERGE", "FAIT-INTERNE")

    def test_personnage_au_pouvoir(self):
        t = self.lancer("acteur", "24", "Adewale III")
        self.contient(t, "gouvernement : oui", "VEUT-DUC", "STRATEGIE-M", "140.28", "FAIT-INTERNE")
        self.cache(t, "FAIT-SECRET", "SUITE-SECRET", "VEUT-GENERAL", "LEVIERS-CLERGE", "ATTITUDE-T")

    def test_acces_impose(self):
        self.contient(self.lancer("acteur", "24", "Tunde Afolabi"), "gouvernement : non")
        self.contient(self.lancer("acteur", "24", "Tunde Afolabi", "--acces", "pouvoir"), "gouvernement : oui", "STRATEGIE-M")
        self.cache(self.lancer("acteur", "24", "Adewale III", "--acces", "dehors"), "STRATEGIE-M", "FAIT-INTERNE")

    def test_introuvable(self):
        self.contient(self.lancer("acteur", "24", "Personne", code=2), "introuvable", "Clergé d'Afin")
        self.contient(self.lancer("etat", "99", code=2), "24 Mshiris")

    def test_tous_les_acteurs_ont_un_dossier(self):
        noms = re.findall(r"^- (?:groupe|parti|mouvement|personnage) : (.+?)(?: \(.*\))?(?: \[au pouvoir\])?$",
                          self.lancer("lister", "--etat", "24"), re.M)
        self.assertGreaterEqual(len(noms), 13)
        for nom in noms:
            self.contient(self.lancer("acteur", "24", nom), f"Dossier d'acteur : {nom}")

    def test_preparer_n_ecrit_que_dans_incarnations(self):
        avant = empreintes(self.moteur)
        self.lancer("preparer", "24")
        self.lancer("preparer", "24", code=1)
        self.lancer("preparer", "24", "--remplacer")
        self.lancer("preparer", "3")
        self.assertEqual(avant, empreintes(self.moteur))
        dossier = self.monde / "incarnations"
        self.assertEqual((dossier / "24-mshiris" / "journal.md").read_text(encoding="utf-8"), JOURNAL)
        self.assertTrue((dossier / "3-tseia" / "dossier.md").is_file() and (dossier / "3-tseia" / "journal.md").is_file())

    def test_notes_de_la_carte(self):
        """Lore de l'État seulement ; un acteur n'en lit que la culture et la religion."""
        sys.path.insert(0, str(SCRIPT.parent))
        self.addCleanup(sys.path.remove, str(SCRIPT.parent))
        import gmw_incarnation
        import gmw_notes
        siennes = [{"kind": "state", "id": 24, "name": "Mshiris", "note": "<p>NOTE-ETAT</p>"},
                   {"kind": "religion", "id": 16, "name": "Afin", "note": "<p>NOTE-FOI</p>"}]
        autres = [{"kind": "marker", "id": 1, "name": "Camp", "note": "<p>NOTE-AILLEURS</p>"}]
        with mock.patch.object(gmw_incarnation.io, "charger_carte"), \
                mock.patch.object(gmw_notes, "notes_de_l_etat", return_value=(siennes, autres)):
            etat = "\n".join(gmw_incarnation.notes_carte("x.map", 24, public=False))
            acteur = "\n".join(gmw_incarnation.notes_carte("x.map", 24, public=True))
        self.contient(etat, "NOTE-ETAT", "NOTE-FOI")
        self.cache(etat, "NOTE-AILLEURS")
        self.contient(acteur, "NOTE-FOI")
        self.cache(acteur, "NOTE-ETAT", "NOTE-AILLEURS")

    def test_consignes(self):
        texte = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for ref in re.findall(r"`(references/[\w-]+\.md)`", texte):
            self.assertTrue((SKILL / ref).is_file(), ref)
        for t in (texte, (SKILL / "references" / "agents.md").read_text(encoding="utf-8")):
            self.contient(t, "ou je joue la scène normalement ?", "Ne jamais lancer d'abord")

    def carte(self, nom, texte="## Réactions\n- JEU-CARTE\n", code=0):
        f = self.monde / "brouillon.md"
        f.write_text(texte, encoding="utf-8")
        return self.lancer("carte", "24", nom, "--ecrire", str(f), code=code)

    def test_carte_suit_la_fiche(self):
        avant = empreintes(self.moteur)
        self.contient(self.lancer("carte", "24", "Adewale III"), "absente", "VEUT-DUC")
        self.carte("Adewale III")
        self.assertEqual(avant, empreintes(self.moteur))
        self.contient(self.lancer("carte", "24"), "- à jour : Adewale III", "- absente : Tunde Afolabi")
        t = self.lancer("acteur", "24", "Adewale III")
        self.contient(t, "JEU-CARTE", "VEUT-DUC")
        self.cache(self.lancer("acteur", "24", "Tunde Afolabi"), "JEU-CARTE")
        banque = self.moteur / "banque" / "personnages.md"
        banque.write_text(PERSONNAGES.replace("VEUT-GENERAL", "AUTRE") + "\n", encoding="utf-8")   # un autre change
        self.contient(self.lancer("carte", "24"), "- à jour : Adewale III")
        banque.write_text(PERSONNAGES.replace("VEUT-DUC", "VEUT-NOUVEAU"), encoding="utf-8")   # lui change
        self.contient(self.lancer("carte", "24"), "- périmée : Adewale III")
        t = self.lancer("acteur", "24", "Adewale III")
        self.contient(t, "carte de jeu périmée", "VEUT-NOUVEAU")
        self.cache(t, "JEU-CARTE")
        self.carte("Adewale III")
        self.contient(self.lancer("carte", "24"), "- à jour : Adewale III")

    def test_carte_d_un_groupe_ignore_le_poids(self):
        self.carte("clerge")
        chemin = self.moteur / "etats" / "24-mshiris.json"
        fiche = json.loads(chemin.read_text(encoding="utf-8"))
        clerge = next(g for g in fiche["scene"]["groupes"] if g["id"] == "clerge")
        clerge.update(poids=17, tendance="↑")
        chemin.write_text(json.dumps(fiche, ensure_ascii=False), encoding="utf-8")
        self.contient(self.lancer("carte", "24"), "- à jour : Clergé d'Afin")
        clerge["orientation"] = "Bénir la guerre."
        chemin.write_text(json.dumps(fiche, ensure_ascii=False), encoding="utf-8")
        self.contient(self.lancer("carte", "24"), "- périmée : Clergé d'Afin")

    def test_banque_aux_titres_en_gras(self):
        """Forme de l'ancienne banque docs/ : « **Nom — fonction** » et champs sans gras."""
        (self.moteur / "banque" / "personnages.md").write_text("""## La guerre
### Mshiris

**Adewale III — grand-duc**
- Caractère : CARACTERE-DUC.
- Statut : niveau 5 · souverain en guerre.
- Défend : DEFEND-DUC. · Veut : VEUT-DUC.
- Craint : CRAINT-DUC · autre peur : PEUR-DUC
- Voix : VOIX-DUC.

**Tunde Afolabi — général**
- Veut : VEUT-GENERAL.

---
## Suite
HORS-FICHE
""", encoding="utf-8")
        t = self.lancer("acteur", "24", "Adewale III")
        self.contient(t, "CARACTERE-DUC", "VEUT-DUC", "CRAINT-DUC", "VOIX-DUC")
        self.cache(t, "VEUT-GENERAL", "HORS-FICHE")
        self.contient(self.lancer("acteur", "24", "Tunde Afolabi"), "VEUT-GENERAL")
        t = self.lancer("acteur", "24", "paysannerie")
        self.contient(t, "niveau 5 · souverain en guerre", "DEFEND-DUC", "VOIX-DUC")
        self.cache(t, "CARACTERE-DUC", "VEUT-DUC", "CRAINT-DUC", "PEUR-DUC", "VEUT-GENERAL")

    def test_atlas(self):
        """La fiche de l'atlas est jointe aux dossiers ; sans elle, un avertissement."""
        self.contient(self.lancer("etat", "24"), "pas d'atlas")
        (self.monde / "atlas").mkdir()
        (self.monde / "atlas" / "24-mshiris.md").write_text("# Géographie\nATLAS-MSHIRIS\n", encoding="utf-8")
        (self.monde / "atlas" / "3-tseia.md").write_text("# Géographie\nATLAS-TSEIA\n", encoding="utf-8")
        for t in (self.lancer("etat", "24"), self.lancer("acteur", "24", "clerge")):
            self.contient(t, "ATLAS-MSHIRIS")
            self.cache(t, "ATLAS-TSEIA", "pas d'atlas")

    def test_calendrier_et_discussions(self):
        """La date jouée et les États joués ailleurs sont en tête de tous les dossiers."""
        index = {"carte": {"annee": 532, "ere": "Ere", "empreinte": "x"}, "plugin": "gmworlds 0.28.0", "generation": 1,
                 "etats": [{"id": 24, "nom": "Mshiris"}, {"id": 3, "nom": "Tseia"}]}
        (self.moteur / "index.json").write_text(json.dumps(index), encoding="utf-8")
        t = self.lancer("etat", "24")
        self.contient(t, "calendrier de la partie non fixé", "gmworlds 0.28.0", "notes de la carte non jointes")
        chronique = self.monde / "incarnations" / "chronique.md"
        chronique.write_text("# Chronique\n**Calendrier** : 1848 (an 532)\n- CHRONIQUE\n", encoding="utf-8")
        (self.monde / "incarnations" / "discussions.md").write_text("# Discussions\n- Tseia (3) : « Incarner Tseia »\n- Mshiris (24) : « Incarner MOI-MEME »\n", encoding="utf-8")
        for t in (self.lancer("etat", "24"), self.lancer("acteur", "24", "clerge")):
            self.contient(t, "Calendrier de la partie : 1848 (an 532)", "jamais les jouer", "- Tseia (3)")
            self.cache(t, "calendrier de la partie non fixé", "MOI-MEME")
        chronique.write_text("Calendrier :\n- CHRONIQUE\n", encoding="utf-8")
        self.contient(self.lancer("etat", "24"), "calendrier de la partie non fixé")

    def test_etats_lointains_en_une_ligne(self):
        """Vue publique complète pour un proche (statut ou frontière), une ligne sinon, jamais de secret."""
        chemin = self.moteur / "etats" / "24-mshiris.json"
        fiche = json.loads(chemin.read_text(encoding="utf-8"))
        for r in fiche["diplomatie"]["relations"]:
            r["statutFMG"] = "Neutral"
        chemin.write_text(json.dumps(fiche, ensure_ascii=False), encoding="utf-8")
        t = self.lancer("etat", "24")
        self.contient(t, "## Plus lointains", "- **Tseia** (3) : ")
        self.cache(t, "## Tseia (3)", "STRATEGIE-T", "ATTITUDE-T")
        (self.monde / "atlas").mkdir()
        (self.monde / "atlas" / "atlas.json").write_text('{"etats": [{"id": 24, "voisins": [3]}]}', encoding="utf-8")
        self.contient(self.lancer("etat", "24"), "## Tseia (3)")
        t = self.lancer("public", "Tseia")
        self.contient(t, "## Tseia (3)")
        self.cache(t, "STRATEGIE-T", "ATTITUDE-T", "FAIBLESSE-T", "FRAGILITE-T", "98765", "NOUVEAU-T", "CHAMP-FUTUR")

    def test_reporter_un_journal(self):
        """Les entrées qui manquent sont ajoutées une fois ; le passé n'est pas réécrit."""
        avant = empreintes(self.moteur)
        autre = self.monde / "copie.md"
        autre.write_text(JOURNAL + "\n## 1848-04-01 — NOUVELLE\n- Interne : AJOUT\n", encoding="utf-8")
        journal = self.monde / "incarnations" / "24-mshiris" / "journal.md"
        self.contient(self.lancer("journal", "24", "--reporter", str(autre)), "1 entrée(s) ajoutée(s)")
        self.contient(self.lancer("journal", "24", "--reporter", str(autre)), "0 entrée(s) ajoutée(s)")
        texte = journal.read_text(encoding="utf-8")
        self.assertTrue(texte.startswith(JOURNAL.strip()))
        self.assertEqual((texte.count("AJOUT"), texte.count("FAIT-SECRET")), (1, 1))
        autre.write_text("## 1848-04-01 — NOUVELLE\n- Interne : AUTRE-VERSION\n", encoding="utf-8")
        self.contient(self.lancer("journal", "24", "--reporter", str(autre)), "à trancher : 1848-04-01 — NOUVELLE")
        self.assertEqual(journal.read_text(encoding="utf-8"), texte)
        self.assertEqual(avant, empreintes(self.moteur))

    def test_carnet_secret(self):
        """Le carnet n'apparaît dans aucun dossier ni aucune sortie, sauf pour l'arbitre ; jamais écrasé."""
        avant = empreintes(self.moteur)
        self.contient(self.lancer("carnet", "24", "--arbitre"), "Carnet absent")
        self.contient(self.lancer("carnet", "24"), "Carnet créé")
        f = self.monde / "incarnations" / "24-mshiris" / "secrets" / "carnet.md"
        f.write_text("COMPLOT-SECRET", encoding="utf-8")
        sorties = [self.lancer("carnet", "24"), self.lancer("etat", "24"), self.lancer("etat", "3"),
                   self.lancer("acteur", "24", "clerge"), self.lancer("acteur", "24", "Adewale III"),
                   self.lancer("preparer", "24", "--acteurs")]
        self.contient(sorties[0], "Carnet existant")
        for s in sorties:
            self.cache(s, "COMPLOT-SECRET")
        for p in (self.monde / "incarnations").rglob("*.md"):
            if p != f:
                self.cache(p.read_text(encoding="utf-8"), "COMPLOT-SECRET")
        self.contient(self.lancer("carnet", "24", "--arbitre"), "COMPLOT-SECRET")
        self.assertEqual(avant, empreintes(self.moteur))

    def test_carte_refuse_les_doublons(self):
        self.contient(self.carte("Adewale III", "- **Veut** : le trône", code=1), "recopie la fiche")
        self.contient(self.carte("Adewale III", "\n", code=1), "vide")
        self.contient(self.lancer("carte", "24"), "- absente : Adewale III")

    def test_preparer_les_acteurs(self):
        self.lancer("preparer", "24", "--acteurs")
        dossiers = {f.name: f.read_text(encoding="utf-8") for f in (self.monde / "incarnations" / "24-mshiris" / "acteurs").glob("*.md")}
        self.assertEqual(len(dossiers), len(self.lancer("carte", "24").splitlines()))
        self.contient(dossiers["groupe-clerge-d-afin.md"], "FAIT-SECRET", "Empreinte de sa fiche")
        self.cache(dossiers["groupe-clerge-d-afin.md"], "VEUT-DUC", "FAIT-INTERNE")


if __name__ == "__main__":
    unittest.main()
