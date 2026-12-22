#!/usr/bin/env python3
"""Décrit un colon RimWorld par 8 aspects indépendants (sans note globale)."""
import argparse
from statistics import pstdev

NIVEAU = [(120, "Maître"), (90, "Expert"), (65, "Vétéran"), (45, "Confirmé"), (30, "Novice"), (0, "Bleu")]
REPARTITION = [(7.5, "Ultra-spécialisé"), (6, "Hyper-spécialisé"), (5, "Très spécialisé"), (4, "Spécialisé"),
               (3.2, "Semi-spécialisé"), (2.5, "Orienté"), (1.5, "Équilibré"), (0, "Homogène")]
SOMMET = [(17, "Légendaire"), (14, "Virtuose"), (11, "Doué"), (8, "Professionnel"), (5, "Amateur"), (0, "Débutant")]
POTENTIEL = [(10, "Prometteur"), (6, "Normal"), (3, "Limité"), (0, "Figé")]
DISPONIBILITE = [(3, "Bloqué"), (2, "Contraint"), (1, "Restreint"), (0, "Complet")]
ETATS = {
    "mental": ("Explosif", "Fragile", "Stable", "Serein", "Imperturbable"),
    "rendement": ("Très lent", "Lent", "Normal", "Efficace", "Infatigable"),
    "corps": ("Infirme", "Diminué", "Sain", "Résistant", "Surhumain"),
}


def palier(valeur, paliers):
    return next(nom for seuil, nom in paliers if valeur >= seuil)


def etat(total, noms):
    t = round(total)
    return noms[0 if t <= -15 else 1 if t <= -5 else 2 if t <= 4 else 3 if t <= 14 else 4]


def liste(p, texte, nom, maximum):
    try:
        v = [int(x) for x in texte.split(",")]
    except ValueError:
        p.error(f"{nom} : nombres entiers attendus")
    if len(v) != 12:
        p.error(f"{nom} : il faut 12 valeurs, {len(v)} reçues")
    if min(v) < 0 or max(v) > maximum:
        p.error(f"{nom} : chaque valeur doit être entre 0 et {maximum}")
    return v


def points(p, elements):
    res = []
    for e in elements:
        nom, _, pts = e.rpartition(":")
        try:
            res.append((nom, float(pts.replace("−", "-").replace(",", "."))))
        except ValueError:
            p.error(f'élément illisible : "{e}" (attendu "Nom:points")')
    return res


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--niveaux", required=True, help="12 niveaux séparés par des virgules (inutilisable = 0)")
    p.add_argument("--flammes", help="12 valeurs dans le même ordre : 0, 1 (une flamme) ou 2 (deux flammes)")
    for a in ETATS:
        p.add_argument(f"--{a}", action="append", default=[], help='"Nom:points", répétable')
    p.add_argument("--incapacites", type=int, default=0, help="nombre de types de travaux refusés")
    p.add_argument("--sans-apprentissage", action="store_true", help="colon qui n'apprend pas : toujours Figé")
    a = p.parse_args()

    n = liste(p, a.niveaux, "niveaux", 20)
    if a.incapacites < 0:
        p.error("incapacites : nombre positif attendu")
    ecart = round(pstdev(n), 1)

    print(f"Niveau        : {palier(sum(n), NIVEAU)} (somme {sum(n)})")
    print(f"Répartition   : {palier(ecart, REPARTITION)} (écart-type {ecart})")
    print(f"Sommet        : {palier(max(n), SOMMET)} ({max(n)})")
    if a.sans_apprentissage:
        print("Potentiel     : Figé (n'apprend pas)")
    elif a.flammes is None:
        print("Potentiel     : non évalué (flammes non fournies)")
    else:
        f = liste(p, a.flammes, "flammes", 2)
        pot = sum((0, 1, 3)[x] for x, niv in zip(f, n) if niv < 15)
        print(f"Potentiel     : {palier(pot, POTENTIEL)} ({pot})")
    for nom, noms in ETATS.items():
        el = points(p, getattr(a, nom))
        total = sum(v for _, v in el)
        detail = " : " + ", ".join(f"{k} {v:+g}" for k, v in el) if el else ""
        print(f"{nom.capitalize():<14}: {etat(total, noms)} ({total:+g}{detail})")
    print(f"Disponibilité : {palier(a.incapacites, DISPONIBILITE)} ({a.incapacites} refus)")


if __name__ == "__main__":
    main()
