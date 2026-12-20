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

    Rend {palier, groupesMin, groupesMax, atoutsMin, fragilitesMin, groupesIdeologiquesMin, mouvementsMin, mouvementsMax}.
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
    ajust_m = int(r.get("ajustementMouvements", 0) or 0)
    mmin = max(0, int(palier.get("mouvementsMin", 0)) + ajust_m)
    mmax = max(mmin, int(palier.get("mouvementsMax", 0)) + ajust_m)
    return {"palier": palier.get("nom", ""), "groupesMin": gmin, "groupesMax": gmax,
            "atoutsMin": int(palier.get("atoutsMin", 0)), "fragilitesMin": int(palier.get("fragilitesMin", 0)),
            "groupesIdeologiquesMin": int(r.get("groupesIdeologiquesMin", 0)),
            "mouvementsMin": mmin, "mouvementsMax": mmax}


# --- Niveaux d'influence et somme des poids ------------------------------------------------------

def niveaux(regles: dict) -> list[dict]:
    """Niveaux d'influence de `regles.json` › `scene.niveaux`, du plus fort au plus faible."""
    liste = ((regles.get("scene") or {}).get("niveaux") or {}).get("liste") or []
    return sorted(liste, key=lambda n: -float(n.get("poidsMin", 0)))


def niveau_du_poids(poids: float, regles: dict) -> str | None:
    """Id du niveau d'influence d'un poids (dernier niveau dont `poidsMin` est atteint), ou None sans niveaux."""
    for n in niveaux(regles):
        if float(poids) >= float(n.get("poidsMin", 0)):
            return n["id"]
    return None


def fourchette_du_niveau(niveau: str, regles: dict) -> tuple[float, float | None] | None:
    """(poids minimal inclus, poids maximal exclu ou None) d'un niveau, ou None s'il est inconnu."""
    liste = niveaux(regles)
    for i, n in enumerate(liste):
        if n["id"] == niveau:
            haut = float(liste[i - 1]["poidsMin"]) if i > 0 else None
            return float(n["poidsMin"]), haut
    return None


def tolerance_somme(groupes: list[dict], regles: dict) -> float:
    """Tolérance sur le total des poids : base, plus un point par groupe infime, au plus `toleranceMax`."""
    s = regles["scene"]
    infimes = sum(1 for g in groupes if niveau_du_poids(g.get("poids", 0), regles) == "infime")
    base = float(s["tolerance"])
    if "toleranceParInfime" not in s:
        return base
    return min(base + infimes * float(s["toleranceParInfime"]), float(s.get("toleranceMax", 5)))


def groupes_comptes(groupes: list[dict], regles: dict) -> list[dict]:
    """Groupes qui comptent dans le nombre attendu selon la taille de l'État (les infimes en sont exclus)."""
    exclus = {n["id"] for n in niveaux(regles)} - set(
        ((regles.get("scene") or {}).get("niveaux") or {}).get("comptesDansLeNombreDeGroupes") or [])
    return [g for g in groupes if niveau_du_poids(g.get("poids", 0), regles) not in exclus]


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


# --- Partis et mouvements (gmworlds 0.13.0) -------------------------------------------------------

def poids_parti(parti: dict, groupes: list[dict]) -> float:
    """Poids d'un parti = somme des poids de ses groupes de la scène (jamais saisi). Groupe inconnu : 0."""
    par_id = {g.get("id"): g for g in groupes or []}
    return sum(par_id.get(i, {}).get("poids", 0) for i in parti.get("groupes", []))


def deduire_valeurs(fiche: dict, regles: dict) -> list[str]:
    """Écrit dans la fiche les valeurs calculées que les lecteurs (Azgaars) ne doivent plus recalculer (0.15.0) :
    `niveau` de chaque groupe de la scène (d'après son poids), `poids` de chaque parti (somme des poids de ses
    groupes) et `niveau` de chaque parti. Modifie la fiche en place ; rend la liste des champs changés."""
    changes: list[str] = []
    groupes = (fiche.get("scene") or {}).get("groupes") or []
    for g in groupes:
        if isinstance(g.get("poids"), (int, float)):
            niveau = niveau_du_poids(g["poids"], regles)
            if niveau and g.get("niveau") != niveau:
                g["niveau"] = niveau
                changes.append(f"scene.groupes[{g.get('id')}].niveau")
    partis = (fiche.get("partis") or {}).get("partis") if isinstance(fiche.get("partis"), dict) else None
    for p in partis or []:
        poids = round(poids_parti(p, groupes), 6)
        if p.get("poids") != poids:
            p["poids"] = poids
            changes.append(f"partis.partis[{p.get('id')}].poids")
        niveau = niveau_du_poids(poids, regles)
        if niveau and p.get("niveau") != niveau:
            p["niveau"] = niveau
            changes.append(f"partis.partis[{p.get('id')}].niveau")
    return changes


def au_pouvoir(position: str | None, regles: dict) -> bool:
    return position in regles["scene"]["positionsPouvoir"]


def seuils_mouvement(categorie: str | None, regles: dict) -> dict | None:
    return regles.get("mouvements", {}).get("seuils", {}).get(categorie)
