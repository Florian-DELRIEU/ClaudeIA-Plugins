#!/usr/bin/env python3
"""Situation financière d'un État : les faits de la carte, rangés pour la grille d'analyse.

Ne juge pas : rassemble ce que la carte sait, et quelques estimations marquées comme telles,
pour la grille de `references/sante-financiere.md` (solde, origine du déficit, marges
internes, villes, poids de la guerre). Lecture seule.

Rappel : dans FMG, le « trésor » d'un État (`economy.treasury`) est le **solde d'une journée
type** (recettes − dépenses − corruption), pas une réserve accumulée. Réserves et dettes
accumulées ne sont pas dans la carte : elles viennent du lore (notes, fiches).

Usage :
    fmg_finances.py CARTE Mshiris
    fmg_finances.py CARTE Mshiris Tseia --avant sauvegarde/Aganland-1848.map
    fmg_finances.py CARTE --tous            (tableau de tous les États)
    fmg_finances.py CARTE Mshiris --format json

`--avant` : carte de référence (avant la guerre) ; le surcoût militaire se mesure alors contre
elle. Sans référence, il est estimé contre la part militaire médiane des États en paix.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import unicodedata

from _common import bootstrap

bootstrap()

from fmg import FmgMap, MapError, analysis, entities  # noqa: E402

POSTS = ("court", "administration", "infrastructure", "military")
LABELS = {"court": "cour et clergé", "administration": "administration",
          "infrastructure": "infrastructure", "military": "armée"}


def key(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).casefold().strip()


def load(path: str):
    try:
        return FmgMap.load(path)
    except TypeError:
        return FmgMap.load(path, allow_newer=True)


def computed(state: dict) -> bool:
    eco = state.get("economy") or {}
    return eco.get("collected") is not None and eco.get("treasury") is not None


def facts(m, state: dict, wars: dict[int, list[int]], names: dict[int, str]) -> dict:
    eco = state.get("economy") or {}
    collected = eco.get("collected") or 0.0
    spent = eco.get("spent") or {}
    budget = eco.get("budget") or {}
    pocketed = eco.get("pocketed") or 0.0
    balance = eco.get("treasury")
    total_spent = sum(spent.get(p, 0) for p in POSTS)
    budget_total = sum(budget.get(p, 0) for p in POSTS)
    burgs = entities.burgs_by_state(m).get(state["i"], [])
    with_eco = [b for b in burgs if b.get("treasury") is not None]
    surplus = sorted((b for b in with_eco if b["treasury"] > 0), key=lambda b: -b["treasury"])
    deficit = [b for b in with_eco if b["treasury"] < 0]
    embargo = []
    for tariff in eco.get("tariffs") or []:
        if tariff.get("rate") == "embargo" and tariff.get("goods") == "all" and isinstance(tariff.get("states"), list):
            embargo += [names.get(i, str(i)) for i in tariff["states"]]
    return {
        "etat": state["name"], "i": state["i"], "regime": f"{state.get('form', '')} ({state.get('formName', '')})",
        "enGuerreAvec": [names.get(i, str(i)) for i in wars.get(state["i"], [])],
        "recettes": collected,
        "depenses": {p: spent.get(p, 0) for p in POSTS}, "depensesTotal": round(total_spent, 2),
        "corruption": pocketed,
        "solde": balance,
        "soldeParRecettes": round(balance / collected, 3) if collected else None,
        "budgetVote": {p: budget.get(p, 0) for p in POSTS}, "budgetTotal": budget_total,
        "tauxCorruption": budget.get("corruption"),
        "partMilitaire": round(spent.get("military", 0) / total_spent, 3) if total_spent else None,
        "taxes": {"ventes": eco.get("salesTax"), "capitation": eco.get("pollTax"), "licenceMarche": eco.get("marketFee")},
        "ajustements": eco.get("adjustments") or [],
        "embargosSubis": [],  # rempli plus bas (vu des autres États)
        "embargosDecretes": embargo,
        "villes": {
            "nombre": len(burgs), "avecEconomie": len(with_eco),
            "excedents": round(sum(b["treasury"] for b in surplus), 2),
            "deficits": round(sum(b["treasury"] for b in deficit), 2),
            "villesEnDette": len(deficit),
            "principalesExcedentaires": [
                {"ville": b["name"], "solde": b["treasury"], "produit": b.get("product"),
                 "habitants": entities.burg_inhabitants(m, b), "capitale": bool(b.get("capital")), "port": bool(b.get("port"))}
                for b in surplus[:5]],
        },
        "indiceStabilite": analysis.stability_of(state, state["i"] in wars),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("map", help="carte actuelle")
    parser.add_argument("etats", nargs="*", help="noms ou numéros d'États")
    parser.add_argument("--avant", help="carte de référence (avant la guerre) pour mesurer le surcoût militaire")
    parser.add_argument("--tous", action="store_true", help="tableau résumé de tous les États")
    parser.add_argument("--format", choices=("texte", "json"), default="texte")
    args = parser.parse_args()

    try:
        m = load(args.map)
    except MapError as error:
        print(f"Carte illisible : {error}")
        return 2
    states = entities.states(m)
    names = {s["i"]: s["name"] for s in states}
    wars: dict[int, list[int]] = {}
    for a, b in analysis.current_wars(m):
        wars.setdefault(a, []).append(b)
        wars.setdefault(b, []).append(a)

    if not any(computed(s) for s in states):
        print("Économie non calculée : soldes, recettes et dépenses sont absents (pas nuls). "
              "Dans FMG : Tools → Regenerate → Economy, puis ré-enregistrer.")
        return 3

    # part militaire de référence : médiane des États en paix (budget voté)
    peace = [s["economy"]["budget"].get("military", 0) for s in states
             if computed(s) and s["i"] not in wars and (s["economy"].get("budget"))]
    peace_ref = statistics.median(peace) if peace else None
    medians = {}
    for tax in ("salesTax", "pollTax", "marketFee"):
        values = [s["economy"].get(tax) for s in states if computed(s) and s["economy"].get(tax) is not None]
        medians[tax] = statistics.median(values) if values else None

    before = None
    if args.avant:
        try:
            before = {s["name"]: s for s in entities.states(load(args.avant))}
        except MapError as error:
            print(f"Carte de référence illisible : {error}")
            return 2

    by_key = {key(s["name"]): s for s in states} | {str(s["i"]): s for s in states}
    chosen, unknown = [], []
    for name in (args.etats if not args.tous else [s["name"] for s in states if computed(s)]):
        s = by_key.get(key(name)) or by_key.get(name)
        (chosen.append(s) if s else unknown.append(name))

    results = []
    for s in chosen:
        if not computed(s):
            results.append({"etat": s["name"], "erreur": "économie non calculée pour cet État"})
            continue
        f = facts(m, s, wars, names)
        f["embargosSubis"] = [o["name"] for o in states if computed(o) and any(
            t.get("rate") == "embargo" and t.get("goods") == "all" and isinstance(t.get("states"), list)
            and s["i"] in t["states"] for t in o["economy"].get("tariffs") or [])]
        mil_pct = f["budgetVote"]["military"]
        ref_pct, ref_source = None, None
        if before and s["name"] in before and computed(before[s["name"]]):
            ref_pct = before[s["name"]]["economy"]["budget"].get("military", 0)
            ref_source = f"carte de référence ({args.avant})"
            f["soldeAvant"] = before[s["name"]]["economy"].get("treasury")
            f["recettesAvant"] = before[s["name"]]["economy"].get("collected")
        elif peace_ref is not None:
            ref_pct, ref_source = peace_ref, "médiane des États en paix (estimation)"
        if ref_pct is not None and mil_pct > ref_pct:
            surcout = round(f["recettes"] * (mil_pct - ref_pct) / 100, 2)
            f["surcoutMilitaire"] = {"partVotee": mil_pct, "partReference": ref_pct, "source": ref_source,
                                     "montantEstime": surcout, "soldeSansSurcout": round(f["solde"] + surcout, 2)}
        else:
            f["surcoutMilitaire"] = {"partVotee": mil_pct, "partReference": ref_pct, "source": ref_source,
                                     "montantEstime": 0, "soldeSansSurcout": f["solde"]}
        f["taxesMediane"] = {"ventes": medians["salesTax"], "capitation": medians["pollTax"], "licenceMarche": medians["marketFee"]}
        results.append(f)

    if args.format == "json":
        print(json.dumps({"etats": results, "inconnus": unknown}, ensure_ascii=False, indent=2))
        return 1 if unknown else 0

    if unknown:
        print(f"États inconnus : {', '.join(unknown)}")
    if args.tous:
        print("État | solde du jour | solde/recettes | budget voté | part armée | corruption | en guerre")
        for f in sorted((r for r in results if "erreur" not in r), key=lambda r: r["soldeParRecettes"] or 0):
            print(f"{f['etat']} | {f['solde']:+.2f} | {f['soldeParRecettes']:+.0%} | {f['budgetTotal']} % | "
                  f"{f['partMilitaire']:.0%} | {f['corruption']:.2f} | {'oui' if f['enGuerreAvec'] else 'non'}")
        return 1 if unknown else 0

    for f in results:
        if "erreur" in f:
            print(f"\n== {f['etat']} : {f['erreur']}")
            continue
        print(f"\n== {f['etat']} — {f['regime']}" + (f" — en guerre avec : {', '.join(f['enGuerreAvec'])}" if f["enGuerreAvec"] else " — en paix"))
        print(f"Solde du jour (« trésor » FMG) : {f['solde']:+.2f}, soit {f['soldeParRecettes']:+.0%} des recettes")
        print(f"Recettes {f['recettes']:.2f} · dépenses {f['depensesTotal']:.2f} · corruption {f['corruption']:.2f} (taux {f['tauxCorruption']} %)")
        print("Budget voté (% des recettes) : " + " · ".join(f"{LABELS[p]} {f['budgetVote'][p]}" for p in POSTS)
              + f" · total {f['budgetTotal']} %" + (" ⚠ au-delà de 100 : dépense plus qu'elle ne perçoit" if f["budgetTotal"] > 100 else ""))
        print(f"Part de l'armée dans les dépenses : {f['partMilitaire']:.0%}")
        sm = f["surcoutMilitaire"]
        if sm["partReference"] is not None:
            print(f"Surcoût militaire estimé : {sm['montantEstime']:.2f} par jour (armée {sm['partVotee']} % contre {sm['partReference']} %, "
                  f"{sm['source']}) → solde sans ce surcoût : {sm['soldeSansSurcout']:+.2f}")
        if "soldeAvant" in f:
            print(f"Avant : solde {f['soldeAvant']:+.2f}, recettes {f['recettesAvant']:.2f}")
        t, md = f["taxes"], f["taxesMediane"]
        print(f"Taxes : ventes {t['ventes']} (médiane {md['ventes']}) · capitation {t['capitation']} (médiane {md['capitation']}) · "
              f"licence de marché {t['licenceMarche']} (médiane {md['licenceMarche']})")
        if f["ajustements"]:
            print("Ajustements : " + " · ".join(f"{a.get('name')} {a.get('value'):+}" for a in f["ajustements"]))
        if f["embargosDecretes"] or f["embargosSubis"]:
            print(f"Embargos décrétés contre : {', '.join(f['embargosDecretes']) or '—'} · subis de : {', '.join(f['embargosSubis']) or '—'}")
        v = f["villes"]
        print(f"Villes : {v['nombre']} · excédents cumulés {v['excedents']:+.2f} · déficits cumulés {v['deficits']:+.2f} ({v['villesEnDette']} en dette)")
        for b in v["principalesExcedentaires"]:
            tags = ", ".join(x for x in ("capitale" if b["capitale"] else "", "port" if b["port"] else "") if x)
            people = f"{b['habitants']:,}".replace(",", " ")
            print(f"  - {b['ville']} : solde {b['solde']:+.2f}, produit {b['produit']}, {people} hab." + (f" ({tags})" if tags else ""))
        print(f"Indice de stabilité du plugin (alerte, guerre ; estimation grossière) : {f['indiceStabilite']}. "
              "La stabilité réelle se lit dans FMG (éditeur des États → Stability).")
    return 1 if unknown else 0


if __name__ == "__main__":
    sys.exit(main())
