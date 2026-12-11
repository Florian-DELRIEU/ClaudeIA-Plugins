"""Règles chiffrées du moteur : seuils lus dans `regles.json`, jamais écrits en dur ici.

Les valeurs (catégories de puissance, seuils de parts, tolérances) sont des conventions du plugin,
documentées dans `references/regles.md`. Un profil résolu, une extension ou un fichier de
`moteur/extensions/` peut les remplacer par une clé `regles` de même forme (D17) : seules les clés
données changent (fusion récursive des objets ; une liste remplace la liste).
"""
from __future__ import annotations

import copy
import json

from . import chemins


def fusionner(base: dict, ajout: dict) -> dict:
    """Fusion récursive : les objets se complètent, les autres valeurs (listes comprises) remplacent."""
    resultat = copy.deepcopy(base)
    for cle, valeur in (ajout or {}).items():
        if isinstance(valeur, dict) and isinstance(resultat.get(cle), dict):
            resultat[cle] = fusionner(resultat[cle], valeur)
        else:
            resultat[cle] = copy.deepcopy(valeur)
    return resultat


def charger(*surcharges: dict | None) -> dict:
    """Règles du plugin, puis chaque surcharge (`profil["regles"]`, extensions…) dans l'ordre."""
    regles = json.loads((chemins.ressources() / "regles.json").read_text(encoding="utf-8"))
    for surcharge in surcharges:
        if not surcharge:
            continue
        if "regles" in surcharge:          # un profil ou une extension qui porte des règles
            regles = fusionner(regles, surcharge["regles"])
        elif "format" not in surcharge:    # des règles données directement
            regles = fusionner(regles, surcharge)
    return regles


# --- Puissance ------------------------------------------------------------------------------------

def categorie(indice: float, regles: dict) -> str:
    """Catégorie de puissance : la première dont `indiceMin` est atteint (liste du plus fort au plus faible)."""
    categories = sorted(regles["puissance"]["categories"], key=lambda c: -c["indiceMin"])
    for cat in categories:
        if indice >= cat["indiceMin"]:
            return cat["nom"]
    return categories[-1]["nom"]


def rangs(valeurs: dict[int, float | None]) -> dict[int, int]:
    """Rang de chaque clé, 1 = la plus forte valeur ; ex æquo = même rang ; None n'est pas classé."""
    connues = {k: v for k, v in valeurs.items() if v is not None}
    return {k: 1 + sum(1 for autre in connues.values() if autre > v) for k, v in connues.items()}


def indices_puissance(composantes: dict[int, dict[str, float | None]], regles: dict) -> dict[int, float]:
    """Indice de puissance : moyenne des composantes, chacune rapportée à la première du monde (= base).

    Formule des notes d'Aganland (Azgaars, notes-etats) : population, puissance militaire, recettes,
    industrie. Une composante absente (économie non calculée) compte pour 0 pour tous les États.
    """
    noms = regles["puissance"]["composantes"]
    base = regles["puissance"]["base"]
    maxima = {n: max((c.get(n) or 0) for c in composantes.values()) or 0 for n in noms}
    resultat = {}
    for etat, c in composantes.items():
        total = sum(((c.get(n) or 0) / maxima[n]) if maxima[n] else 0 for n in noms)
        resultat[etat] = total / len(noms) * base
    return resultat


# --- Parts de cultures et de religions -----------------------------------------------------------

def classe_part(part: float, premier: bool, regles: dict) -> str:
    """`unanime`, `dominante` (la première, ≥ majoritaire), `relative` (la première, sous la
    majorité), `minorite` (≥ seuil de minorité notable) ou `trace` (en dessous)."""
    seuils = regles["parts"]
    if premier:
        if part >= seuils["unanime"]:
            return "unanime"
        return "dominante" if part >= seuils["majoritaire"] else "relative"
    return "minorite" if part >= seuils["minorite"] else "trace"


# --- Repères de richesse d'une fiche -------------------------------------------------------------

def richesse(population: float | None, regles: dict) -> dict:
    """Repères de richesse selon la population (palier de `regles.json` › `richesse`).

    Rend {palier, groupesMin, groupesMax, atoutsMin, fragilitesMin, groupesIdeologiquesMin}.
    `ajustementGroupes` (profil, extension) décale la fourchette de groupes, jamais sous 3.
    Sans clé `richesse` (anciennes règles) : dictionnaire vide, aucun repère.
    """
    r = regles.get("richesse") or {}
    paliers = sorted(r.get("paliers") or [], key=lambda p: p.get("populationMin", 0))
    if not paliers:
        return {}
    pop = float(population or 0)
    palier = paliers[0]
    for p in paliers:
        if pop >= p.get("populationMin", 0):
            palier = p
    ajust = int(r.get("ajustementGroupes", 0) or 0)
    gmin = max(3, int(palier["groupesMin"]) + ajust)
    gmax = max(gmin, int(palier["groupesMax"]) + ajust)
    return {"palier": palier.get("nom", ""), "groupesMin": gmin, "groupesMax": gmax,
            "atoutsMin": int(palier.get("atoutsMin", 0)), "fragilitesMin": int(palier.get("fragilitesMin", 0)),
            "groupesIdeologiquesMin": int(r.get("groupesIdeologiquesMin", 0))}


# --- Comparaison de chiffres ---------------------------------------------------------------------

def egal(fiche, carte, nature: str, regles: dict) -> bool:
    """Un chiffre de fiche égal à celui de la carte, à l'arrondi d'affichage près.

    `nature` : `entier` (exact), `fraction` (0 à 1), `indice`, `montant` (tolérance absolue ou relative).
    """
    if fiche is None or carte is None:
        return fiche is None and carte is None
    if isinstance(fiche, bool) or isinstance(carte, bool):
        return fiche == carte
    if not all(isinstance(v, (int, float)) for v in (fiche, carte)):
        return fiche == carte          # un texte à la place d'un nombre : le schéma le signale (V01)
    t = regles["tolerances"]
    ecart = abs(float(fiche) - float(carte))
    if nature == "entier":
        return ecart < 0.5
    if nature == "fraction":
        return ecart <= t["fraction"]
    if nature == "indice":
        return ecart <= t["indice"]
    return ecart <= max(t["montantAbsolu"], t["montantRelatif"] * abs(float(carte)))
