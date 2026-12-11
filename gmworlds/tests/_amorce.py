"""Rend `gmw` et `fmg` importables depuis commun/lib pour les tests."""
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
LIB = PLUGIN / "commun" / "lib"
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))
