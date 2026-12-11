"""Tableaux croisés de `moteur/tableaux/` (étape 12), régénérés depuis les fiches, jamais édités à la main.

- `puissance.csv` : id;etat;population;puissance_militaire;recettes;industrie;indice;rang;categorie
- `finances.csv`  : id;etat;recettes;rang_recettes;solde;rang_solde;corruption_pct;taxe_ventes;capitation;part_armee

Pour Excel en français : `;`, UTF-8 avec BOM, CRLF (gmw.io.ecrire_csv) et **virgule décimale**
(`140,28`). Valeurs = celles des fiches ; `puissance_militaire` et `industrie`, absentes des fiches,
viennent de `faits.json`. Chiffre absent → cellule vide (jamais 0).
"""
from __future__ import annotations

from pathlib import Path

from . import chemins, faits as _faits, io

COLONNES = {
    "puissance.csv": ["id", "etat", "population", "puissance_militaire", "recettes", "industrie", "indice", "rang",
                      "categorie"],
    "finances.csv": ["id", "etat", "recettes", "rang_recettes", "solde", "rang_solde", "corruption_pct", "taxe_ventes",
                     "capitation", "part_armee"],
}


def nombre(valeur) -> str | None:
    """Nombre au format français d'Excel : 140.28 → « 140,28 » ; entier inchangé ; None → vide."""
    if valeur is None or isinstance(valeur, bool):
        return None
    if isinstance(valeur, float):
        texte = repr(round(valeur, 6))
        if texte.endswith(".0"):
            texte = texte[:-2]
        return texte.replace(".", ",")
    return str(valeur)


def lire_nombre(texte: str):
    """Inverse de `nombre` (tests, lecteurs) : « 140,28 » → 140.28 ; vide → None."""
    if texte == "":
        return None
    t = texte.replace(",", ".")
    try:
        return int(t)
    except ValueError:
        try:
            return float(t)
        except ValueError:
            return texte


def _get(d: dict | None, *cles):
    for c in cles:
        if not isinstance(d, dict):
            return None
        d = d.get(c)
    return d


def lignes(m: chemins.Moteur) -> dict[str, list[list]]:
    faits = _faits.par_id(io.lire_json(m.faits)) if m.faits.is_file() else {}
    puissance, finances = [], []
    fiches = [io.lire_json(p) for p in m.etats.glob("*.json")] if m.etats.is_dir() else []
    for fiche in sorted(fiches, key=lambda x: x["id"]):
        f = faits.get(fiche["id"], {})
        p = _get(fiche, "synthese", "puissance") or {}
        puissance.append([fiche["id"], fiche["nom"], _get(fiche, "identite", "population", "totale"),
                          _get(f, "forces", "puissanceMilitaire"), _get(fiche, "finances", "recettes"),
                          f.get("industrie"), p.get("indice"), p.get("rang"), p.get("categorie")])
        fin = fiche.get("finances") or {}
        armee = next((d.get("part") for d in fin.get("depenses", []) if d.get("poste") == "armee"), None)
        finances.append([fiche["id"], fiche["nom"], fin.get("recettes"), fin.get("rangRecettes"), fin.get("solde"),
                         fin.get("rangSolde"), fin.get("corruptionPct"), fin.get("taxeVentes"), fin.get("capitation"),
                         armee])
    return {"puissance.csv": puissance, "finances.csv": finances}


def ecrire(m: chemins.Moteur) -> list[Path]:
    ecrits = []
    for nom, rangees in lignes(m).items():
        cellules = [[r[0], r[1], *[nombre(v) if not isinstance(v, str) else v for v in r[2:]]] for r in rangees]
        ecrits.append(io.ecrire_csv(m.tableaux / nom, COLONNES[nom], cellules))
    return ecrits
