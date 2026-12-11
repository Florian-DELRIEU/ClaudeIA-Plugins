"""Banque d'un monde : `moteur/banque/` (ancienne banque `docs/` d'Azgaars, noms de fichiers inchangés).

- `dossier_banque` : `moteur/banque/` s'il existe, sinon `docs/` à côté de la carte (repli) ;
- `migrer_docs` : copie `docs/` dans `moteur/banque/` (copie seulement, jamais de suppression) ;
- `construire_matrices` : sans banque copiée, écrit `relations.csv` et `attitudes.csv` depuis les fiches
  (valeurs initiales du moteur, `index.banque.origine = moteur`).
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


def dossier_banque(moteur: Path | None = None, carte: Path | None = None) -> Path | None:
    """Banque à lire : moteur/banque/ (si elle contient une matrice), sinon docs/ à côté de la carte."""
    candidats = []
    if moteur:
        candidats.append(Path(moteur) / "banque")
    if carte:
        base = Path(carte).resolve().parent
        candidats += [base / chemins.NOM_DOSSIER_MOTEUR / "banque", base / "docs"]
    for c in candidats:
        if c.is_dir() and any((c / f).is_file() for f in FICHIERS[:2]):
            return c
    return next((c for c in candidats if c.is_dir()), None)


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
    """relations.csv et attitudes.csv depuis les fiches (diplomatie.relations[].relation / attitude).

    Ligne = vue de, colonne = vers ; diagonale vide ; paire sans valeur dans la fiche : cellule vide.
    """
    fiches = sorted((io.lire_json(p) for p in m.etats.glob("*.json")), key=lambda f: f["id"]) if m.etats.is_dir() else []
    noms = [f["nom"] for f in fiches]
    ecrits = []
    for nom_fichier, cle in (("relations.csv", "relation"), ("attitudes.csv", "attitude")):
        lignes = []
        for f in fiches:
            valeurs = {r["etat"]: r.get(cle) for r in (f.get("diplomatie") or {}).get("relations", [])}
            lignes.append([f["nom"], *[("" if g["id"] == f["id"] else valeurs.get(g["id"]) or "") for g in fiches]])
        ecrits.append(io.ecrire_csv(m.banque / nom_fichier, [EN_TETE_MATRICE, *noms], lignes))
    return ecrits
