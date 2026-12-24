"""Entrées et sorties du moteur : carte en lecture seule, JSON et CSV du contrat.

- La carte est toujours lue en lecture seule (D2), sans poser de question, même si elle est plus
  récente que la version de FMG connue : un avertissement est rendu une fois, jamais une question.
- JSON : UTF-8 sans BOM, indentation 2, caractères non ASCII gardés, écriture atomique.
- CSV : séparateur `;`, UTF-8 avec BOM, fins de ligne CRLF, aucun `;` dans un texte (Excel français).
"""
from __future__ import annotations

import csv
import hashlib
import io as _io
import json
import os
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from . import chemins

chemins.amorcer()

from fmg import SUPPORTED_VERSION, FmgMap, MapError  # noqa: E402

RAISON_LECTURE_SEULE = "gmworlds ne modifie jamais la carte : elle est ouverte en lecture seule (décision D2)."


class ErreurCarte(Exception):
    """La carte ne peut pas être lue."""


class ErreurEcriture(Exception):
    """Un fichier de moteur/ ne peut pas être écrit."""


# --- Carte --------------------------------------------------------------------------------------

@dataclass
class Carte:
    """Carte FMG chargée en lecture seule."""

    chemin: Path
    fmg: FmgMap
    empreinte: str
    avertissements: list[str] = field(default_factory=list)

    @property
    def version(self) -> str:
        return self.fmg.version_text

    @property
    def statut_version(self) -> str:
        """`supported`, `newer`, `older` ou `unknown` (vocabulaire de la bibliothèque fmg)."""
        return self.fmg.version_status

    def bloc(self, nom: str):
        """Bloc analysé de la carte (ex. `states`, `burgs`, `cultures`, `religions`)."""
        return self.fmg.get(nom)


def empreinte_fichier(chemin: str | os.PathLike) -> str:
    """`sha256:<hex>` du fichier, lu par morceaux (sert à index.json → carte.empreinte)."""
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for morceau in iter(lambda: f.read(1 << 20), b""):
            h.update(morceau)
    return "sha256:" + h.hexdigest()


def charger_carte(chemin: str | os.PathLike) -> Carte:
    """Charge une carte `.map` en lecture seule, sans question.

    Lève `ErreurCarte` si le fichier est illisible ou si sa structure n'est pas reconnue.
    Une carte plus récente que la version supportée est lue avec un avertissement.
    """
    chemin = Path(chemin)
    try:
        fmg = FmgMap.load(chemin, allow_newer=False)
    except MapError as e:
        raise ErreurCarte(str(e)) from None
    erreurs = [d for d in fmg.diagnostics if d["level"] == "error"]
    if erreurs:
        raise ErreurCarte(f"{chemin.name} : {erreurs[0]['message']} (code {erreurs[0]['code']}).")

    # lecture seule quelle que soit la version : save() lèvera ReadOnlyError
    fmg.writable = False
    fmg.read_only_reason = RAISON_LECTURE_SEULE

    avertissements: list[str] = []
    statut = fmg.version_status
    if statut == "newer":
        avertissements.append(
            f"Carte en version {fmg.version_text}, plus récente que la version connue ({SUPPORTED_VERSION}) : "
            "structure reconnue et lue en lecture seule ; le sens d'un champ a pu changer.")
    elif not fmg.readable:
        raise ErreurCarte(fmg.read_only_reason or f"{chemin.name} : carte illisible.")
    elif statut == "older":
        limites = " ; ".join(fmg.conversion_remarks)
        avertissements.append(
            f"Carte en version {fmg.version_text}, plus ancienne que la version connue ({SUPPORTED_VERSION}) : lue après "
            "conversion en mémoire" + (f" ({limites})" if limites else "") + ". La ré-enregistrer dans FMG la met à jour.")
    for d in fmg.diagnostics:
        if d["level"] == "warning" and d["code"] not in ("NEWER_VERSION", "OLD_FORMAT"):
            avertissements.append(d["message"])
    return Carte(chemin=chemin, fmg=fmg, empreinte=empreinte_fichier(chemin), avertissements=avertissements)


# --- Garde-fous d'écriture ------------------------------------------------------------------------

def _garde(chemin: Path) -> None:
    if chemin.suffix.lower() == ".map":
        raise ErreurEcriture(f"Refus d'écrire {chemin.name} : le moteur n'écrit jamais dans une carte (D2).")


def _ecrire_atomique(chemin: Path, contenu: bytes) -> None:
    """Écrit dans un fichier temporaire du même dossier puis le renomme : jamais de fichier à moitié écrit."""
    _garde(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fd, temporaire = tempfile.mkstemp(prefix=f".{chemin.name}.", suffix=".tmp", dir=chemin.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(contenu)
        try:
            os.replace(temporaire, chemin)
        except PermissionError:
            raise ErreurEcriture(
                f"{chemin.name} est verrouillé (ouvert dans Excel ou un autre programme ?) : "
                "fermez-le puis relancez, ou écrivez sous un autre nom.") from None
    finally:
        if os.path.exists(temporaire):
            os.remove(temporaire)


# --- JSON ---------------------------------------------------------------------------------------

def lire_json(chemin: str | os.PathLike):
    """Lit un JSON du contrat. Un BOM éventuel (fichier retouché à la main) est toléré à la lecture."""
    chemin = Path(chemin)
    try:
        return json.loads(chemin.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        raise ValueError(f"{chemin.name} : JSON invalide ligne {e.lineno}, colonne {e.colno} ({e.msg}).") from None


def texte_json(donnees) -> str:
    return json.dumps(donnees, ensure_ascii=False, indent=2) + "\n"


def ecrire_json(chemin: str | os.PathLike, donnees) -> Path:
    """Écrit un JSON du contrat : UTF-8 sans BOM, indentation 2, fin de ligne finale."""
    chemin = Path(chemin)
    _ecrire_atomique(chemin, texte_json(donnees).encode("utf-8"))
    return chemin


# --- CSV ----------------------------------------------------------------------------------------

SEPARATEUR = ";"


def lire_csv(chemin: str | os.PathLike) -> list[list[str]]:
    """Lit un CSV de la banque ou des tableaux (`;`, BOM toléré, CRLF ou LF)."""
    texte = Path(chemin).read_text(encoding="utf-8-sig")
    return [ligne for ligne in csv.reader(_io.StringIO(texte, newline=""), delimiter=SEPARATEUR)]


def ecrire_csv(chemin: str | os.PathLike, en_tete: list[str], lignes: list[list]) -> Path:
    """Écrit un CSV pour Excel en français : `;`, UTF-8 avec BOM, CRLF.

    Les valeurs sont écrites telles quelles (`str()`), `None` devient une cellule vide.
    Un `;` dans une valeur est refusé (convention de la banque : jamais de guillemets).
    """
    chemin = Path(chemin)
    _ecrire_atomique(chemin, contenu_csv(chemin.name, en_tete, lignes))
    return chemin


def contenu_csv(nom: str, en_tete: list[str], lignes: list[list]) -> bytes:
    """Octets exacts qu'écrirait `ecrire_csv` (sert aussi à vérifier qu'un CSV est à jour)."""
    sortie = _io.StringIO(newline="")
    ecrivain = csv.writer(sortie, delimiter=SEPARATEUR, lineterminator="\r\n", quoting=csv.QUOTE_MINIMAL)
    for numero, ligne in enumerate([en_tete, *lignes]):
        cellules = ["" if v is None else str(v) for v in ligne]
        for cellule in cellules:
            if SEPARATEUR in cellule or "\n" in cellule or "\r" in cellule:
                raise ErreurEcriture(f"{nom}, ligne {numero + 1} : « {cellule[:40]} » contient un ; ou un "
                                     "retour à la ligne (interdit dans les CSV du moteur).")
        if len(cellules) != len(en_tete):
            raise ErreurEcriture(f"{nom}, ligne {numero + 1} : {len(cellules)} cellules pour "
                                 f"{len(en_tete)} colonnes.")
        ecrivain.writerow(cellules)
    return b"\xef\xbb\xbf" + sortie.getvalue().encode("utf-8")
