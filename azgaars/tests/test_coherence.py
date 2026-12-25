"""fmg_coherence avec une seule carte : effectif cité par la note d'un État contre ses régiments."""
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "azgaars-maj" / "scripts"
CODE = """
import json, sys
import fmg_coherence as c
notes = json.load(sys.stdin)
snap = {"state": {i: {"name": f"E{i}", "note": n, "troops": t} for i, (n, t) in enumerate(notes, 1)}}
f = c.Findings()
print(json.dumps([c.check_single(snap, f, 0.05), f.numbered()]))
"""


def controler(*notes):
    import json
    r = subprocess.run([sys.executable, "-c", CODE], input=json.dumps(notes), capture_output=True, text=True, cwd=SCRIPTS)
    if r.returncode:
        raise AssertionError(r.stderr)
    return json.loads(r.stdout)


class UneSeuleCarte(unittest.TestCase):
    def test_note_perimee(self):
        bilan, constats = controler(("<p><strong>4\u202f538 soldats</strong> (0,8 % de la population)</p>", 212))
        self.assertEqual(bilan, [1, 1])
        self.assertEqual((constats[0]["type"], constats[0]["cited"], constats[0]["actual"]), ("correction", [4538], 212))

    def test_note_juste_ou_arrondie(self):
        _, constats = controler(("3&nbsp;013 hommes, dont 900 hommes de marine", 3013), ("Effectif total : 10.000", 10200))
        self.assertEqual(constats, [])

    def test_ecart_de_sept_pour_cent(self):
        _, constats = controler(("70 330 hommes ; garde de 1 200 hommes", 65515))
        self.assertEqual(constats[0]["type"], "à relire")

    def test_sans_effectif_ou_sans_note(self):
        self.assertEqual(controler(("Une armée de 12 régiments, 40 hommes de garde, effectif 35 %.", 500), ("", 500)), [[0, 1], []])

    def test_annee_et_population_ignorees(self):
        self.assertEqual(controler(("En 1848, 250 000 habitants.", 500))[0], [0, 1])


if __name__ == "__main__":
    unittest.main()
