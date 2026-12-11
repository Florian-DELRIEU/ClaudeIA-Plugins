"""Banque d'un monde : `moteur/banque/` (ancienne banque `docs/` d'Azgaars, noms de fichiers inchangés).

- `dossier_banque` : `moteur/banque/` s'il existe, sinon `docs/` à côté de la carte (repli) ;
- `migrer_docs` : copie `docs/` dans `moteur/banque/` (copie seulement, jamais de suppression) ;
- `fichier` : chemin d'un fichier de la banque ; une matrice absente de `moteur/banque/` est lue dans
  `moteur/tableaux/` (matrices générées depuis les fiches, gmworlds ≥ 0.9.0) ;
- `construire_matrices` : écrit `relations.csv` et `attitudes.csv` depuis les fiches dans `moteur/tableaux/`
  (avec les autres CSV générés). Une banque de Florian (`banque/`, `docs/`) n'est jamais écrite.
"""
from __future__ import annotations

import datetime as _dt
import filecmp
import shutil
from pathlib import Path

from . import chemins, io

FICHIERS = ("relations.csv", "attitudes.csv", "liens-dirigeants.csv", "personnages.md", "README.md")
EN_TETE_MATRICE = "Vue de \\ Vers"


class ErreurBanque(Exception):
    pass


MATRICES = FICHIERS[:2]


def dossier_banque(moteur: Path | None = None, carte: Path | None = None) -> Path | None:
    """Banque à lire : moteur/banque/ (si elle contient une matrice), sinon docs/ à côté de la carte, sinon
    moteur/banque/ (personnages seuls) ou moteur/tableaux/ (matrices générées seules)."""
    candidats = []
    if moteur:
        candidats.append(Path(moteur) / "banque")
    if carte:
        base = Path(carte).resolve().parent
        candidats += [base / chemins.NOM_DOSSIER_MOTEUR / "banque", base / "docs"]
    for c in candidats:
        if c.is_dir() and any((c / f).is_file() for f in MATRICES):
            return c
    trouve = next((c for c in candidats if c.is_dir()), None)
    if trouve is None:
        trouve = next((c.parent / "tableaux" for c in candidats
                       if c.name == "banque" and any((c.parent / "tableaux" / f).is_file() for f in MATRICES)), None)
    return trouve


def fichier(dossier: Path, nom: str) -> Path:
    """Fichier `nom` de la banque `dossier`. Une matrice absente de moteur/banque/ est prise dans
    moteur/tableaux/ (générée depuis les fiches) ; docs/ n'a pas de repli."""
    chemin = Path(dossier) / nom
    if not chemin.is_file() and nom in MATRICES and Path(dossier).name == "banque":
        genere = Path(dossier).parent / "tableaux" / nom
        if genere.is_file():
            return genere
    return chemin


def migrer_docs(docs: Path, m: chemins.Moteur, remplacer: bool = False) -> list[str]:
    """Copie les fichiers de la banque docs/ dans moteur/banque/. Un fichier différent déjà présent est
    refusé (sauf `remplacer`, qui le garde d'abord sous `<nom>.avant-<date>`). Rien n'est supprimé."""
    docs = Path(docs)
    if not docs.is_dir():
        raise ErreurBanque(f"dossier {docs} introuvable.")
    a_copier = [docs / f for f in FICHIERS if (docs / f).is_file()]
    if not a_copier:
        raise ErreurBanque(f"{docs} ne contient aucun fichier de banque ({', '.join(FICHIERS)}).")
    conflits = [p.name for p in a_copier if (m.banque / p.name).is_file() and not filecmp.cmp(p, m.banque / p.name, shallow=False)]
    if conflits and not remplacer:
        raise ErreurBanque("déjà présents et différents dans moteur/banque/ : " + ", ".join(conflits)
                           + ". Relancer avec --remplacer (l'ancienne version est gardée à côté).")
    m.banque.mkdir(parents=True, exist_ok=True)
    jour = _dt.date.today().isoformat()
    copies = []
    for p in a_copier:
        cible = m.banque / p.name
        if cible.is_file() and filecmp.cmp(p, cible, shallow=False):
            continue
        if cible.is_file():
            shutil.copy2(cible, cible.with_name(f"{cible.name}.avant-{jour}"))
        shutil.copy2(p, cible)
        copies.append(p.name)
    if m.index.is_file():
        from . import moteur as _moteur
        index = io.lire_json(m.index)
        index["banque"] = {"origine": "docs", "copieeLe": jour}
        _moteur.ecrire_index(m, index)
    return copies


def construire_matrices(m: chemins.Moteur) -> list[Path]:
    """relations.csv et attitudes.csv depuis les fiches, dans moteur/tableaux/ (voir gmw.tableaux)."""
    from . import tableaux
    return [p for p in tableaux.ecrire(m) if p.name in MATRICES]
