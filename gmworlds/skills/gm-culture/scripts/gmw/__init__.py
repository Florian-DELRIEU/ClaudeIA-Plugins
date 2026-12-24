"""Bibliothèque du moteur gmworlds.

Bibliothèque standard de Python seulement (3.10+). Le moteur ne modifie jamais la carte (D2) :
la lecture passe par `gmw.io.charger_carte`, toujours en lecture seule.
"""

__all__ = ["chemins", "corrections", "dependances", "etalon", "faits", "io", "profils", "regles", "schema", "verif"]
