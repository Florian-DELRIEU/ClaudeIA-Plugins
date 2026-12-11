"""Lecture et édition des sauvegardes `.map` d'Azgaar's Fantasy Map Generator (FMG).

Bibliothèque standard de Python seulement : elle doit tourner partout, y compris là où rien
ne peut être installé.
"""

SUPPORTED_VERSION = "1.159.0"
FMG_COMMIT = "27f484f36a7570ca3698c0758f9a751acc0db92d"

from .mapfile import FmgMap, MapError, ReadOnlyError, WriteForbiddenError  # noqa: E402

__all__ = ["SUPPORTED_VERSION", "FMG_COMMIT", "FmgMap", "MapError", "ReadOnlyError", "WriteForbiddenError"]
