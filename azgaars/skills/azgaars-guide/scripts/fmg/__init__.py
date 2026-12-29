"""Lecture et édition des sauvegardes `.map` d'Azgaar's Fantasy Map Generator (FMG).

Bibliothèque standard de Python seulement : elle doit tourner partout, y compris là où rien
ne peut être installé.
"""

SUPPORTED_VERSION = "1.164.0"
FMG_COMMIT = "2d77578cf10b91b6abd47253885c4448afc5dca3"

from .mapfile import FmgMap, MapError, ReadOnlyError, WriteForbiddenError  # noqa: E402

__all__ = ["SUPPORTED_VERSION", "FMG_COMMIT", "FmgMap", "MapError", "ReadOnlyError", "WriteForbiddenError"]
