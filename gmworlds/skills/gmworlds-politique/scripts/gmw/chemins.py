"""Chemins du plugin et du dossier `moteur/` d'un monde.

Deux dispositions, mêmes chemins relatifs :
- dans le dépôt : `commun/lib/gmw/chemins.py`, ressources dans `commun/` (schemas/, references/, profils/) ;
- dans un skill livré : `skills/<skill>/scripts/gmw/chemins.py`, ressources dans `skills/<skill>/`.

Les noms de `moteur/` sont figés par le contrat (references/format-moteur.md, section « Arborescence »).
"""
from __future__ import annotations

import datetime as _dt
import os
import re
import sys
import unicodedata
from pathlib import Path

#: Variable d'environnement qui donne la carte de test (jamais dans le dépôt public).
VARIABLE_CARTE_TEST = "GMW_CARTE_TEST"

NOM_DOSSIER_MOTEUR = "moteur"


# --- Ressources du plugin -----------------------------------------------------------------------

def ressources() -> Path:
    """Dossier qui contient schemas/, references/ et profils/ (commun/ ou le dossier du skill)."""
    return Path(__file__).resolve().parents[2]


def dossier_schemas() -> Path:
    return ressources() / "schemas"


def dossier_references() -> Path:
    return ressources() / "references"


def dossier_profils() -> Path:
    return ressources() / "profils"


def dossier_fmg() -> Path:
    """Dossier qui contient le paquet `fmg` (à côté du paquet `gmw`)."""
    return Path(__file__).resolve().parents[1]


def amorcer() -> None:
    """Rend `fmg` importable et force une sortie UTF-8 (console Windows en cp1252)."""
    chemin = str(dossier_fmg())
    if chemin not in sys.path:
        sys.path.insert(0, chemin)
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8", errors="backslashreplace")
        except (AttributeError, ValueError):
            pass


def carte_test() -> Path | None:
    """Carte de test donnée par GMW_CARTE_TEST, ou None si absente (les tests passent alors leur tour)."""
    valeur = os.environ.get(VARIABLE_CARTE_TEST, "").strip()
    if not valeur:
        return None
    chemin = Path(valeur).expanduser()
    return chemin if chemin.is_file() else None


# --- Noms ---------------------------------------------------------------------------------------

def slug(nom: str) -> str:
    """« Mshiris » → « mshiris », « Ferévilia du Nord » → « ferevilia-du-nord »."""
    texte = unicodedata.normalize("NFKD", nom)
    texte = "".join(c for c in texte if not unicodedata.combining(c)).lower()
    texte = re.sub(r"[^a-z0-9]+", "-", texte).strip("-")
    return texte or "sans-nom"


# --- Dossier moteur/ d'un monde -----------------------------------------------------------------

class Moteur:
    """Chemins du dossier `moteur/` placé à côté d'une carte.

    >>> m = Moteur.pour_carte("Aganland/Aganland.map")
    >>> m.etat(24, "Mshiris")      # Aganland/moteur/etats/24-mshiris.json
    """

    def __init__(self, dossier: str | os.PathLike):
        self.dossier = Path(dossier)

    @classmethod
    def pour_carte(cls, carte: str | os.PathLike) -> "Moteur":
        return cls(Path(carte).resolve().parent / NOM_DOSSIER_MOTEUR)

    # fichiers de premier niveau
    @property
    def index(self) -> Path:
        return self.dossier / "index.json"

    @property
    def readme(self) -> Path:
        return self.dossier / "README.md"

    @property
    def profil(self) -> Path:
        return self.dossier / "profil.json"

    @property
    def faits(self) -> Path:
        return self.dossier / "faits.json"

    @property
    def corrections(self) -> Path:
        return self.dossier / "corrections.json"

    @property
    def propositions(self) -> Path:
        return self.dossier / "propositions.md"

    # sous-dossiers
    @property
    def etats(self) -> Path:
        return self.dossier / "etats"

    @property
    def banque(self) -> Path:
        return self.dossier / "banque"

    @property
    def tableaux(self) -> Path:
        return self.dossier / "tableaux"

    @property
    def extensions(self) -> Path:
        return self.dossier / "extensions"

    @property
    def archives(self) -> Path:
        return self.dossier / "archives"

    def etat(self, identifiant: int, nom: str) -> Path:
        """Fiche d'un État : `etats/<id>-<slug>.json`."""
        return self.etats / f"{int(identifiant)}-{slug(nom)}.json"

    def trouver_etat(self, identifiant: int) -> Path | None:
        """Fiche existante d'un État par son numéro (le nom a pu changer depuis)."""
        if not self.etats.is_dir():
            return None
        trouves = sorted(self.etats.glob(f"{int(identifiant)}-*.json"))
        return trouves[0] if trouves else None

    def archive(self, generation: int, date: _dt.date | None = None) -> Path:
        """Dossier d'archive d'une génération : `archives/<n>-<AAAA-MM-JJ>/`."""
        date = date or _dt.date.today()
        return self.archives / f"{int(generation)}-{date.isoformat()}"
