"""Étape 1 : squelette du plugin et construire.py --verifier."""
import json
import subprocess
import sys
import unittest

from _amorce import PLUGIN


class Squelette(unittest.TestCase):
    def test_verifier_passe(self):
        r = subprocess.run([sys.executable, str(PLUGIN / "construire.py"), "--verifier"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_plugin_dans_la_marketplace(self):
        version = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
        marketplace = json.loads((PLUGIN.parent / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        entree = [p for p in marketplace["plugins"] if p["name"] == "gmworlds"]
        self.assertEqual(len(entree), 1)
        self.assertEqual(entree[0]["source"], "./gmworlds")
        self.assertEqual(entree[0]["version"], version)


if __name__ == "__main__":
    unittest.main()
