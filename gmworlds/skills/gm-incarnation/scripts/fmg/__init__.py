"""Lecture et édition des sauvegardes `.map` d'Azgaar's Fantasy Map Generator (FMG).

Bibliothèque standard de Python seulement : elle doit tourner partout, y compris là où rien
ne peut être installé.
"""

SUPPORTED_VERSION = "1.163.0"
FMG_COMMIT = "6724489453d619e035779b131d612e0676ac5eb4"

from .mapfile import FmgMap, MapError, ReadOnlyError, WriteForbiddenError  # noqa: E402

__all__ = ["SUPPORTED_VERSION", "FMG_COMMIT", "FmgMap", "MapError", "ReadOnlyError", "WriteForbiddenError"]
