#!/usr/bin/env python3
"""Partis et mouvements politiques d'un État, lus dans le dossier `moteur/` (gmworlds ≥ 0.12.0), sans rien écrire.

Lit `moteur/etats/<id>-<slug>.json` à côté de la carte (ou `--moteur DOSSIER`). Affiche des **noms**
(niveau d'influence, approbation, radicalisme), jamais de poids ni de soutien en %.

Usage :
    moteur_partis.py --map "Aganland.map" Mshiris Tseia      (un ou plusieurs États, par nom ou numéro)
    moteur_partis.py --map "Aganland.map" --tous              (tous les États qui ont la section)
    moteur_partis.py --moteur moteur/ 24 --format json

Sans moteur/, ou fiche sans sections `partis` / `mouvements` (fiche 1.1) : le dire, ne rien déduire.
Code de sortie : 0 fait · 1 État inconnu · 2 moteur/ introuvable ou illisible.
"""
from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from pathlib import Path

NIVEAUX = {"dominant": "dominant", "puissant": "puissant", "influent": "influent", "marginal": "marginal", "infime": "infime"}
APPROB = {"radical": "radical", "hostile": "hostile", "mecontent": "mécontent", "neutre": "neutre",
          "satisfait": "satisfait", "favorable": "favorable", "loyal": "loyal"}
MODES = {"interdits": "partis interdits", "unique": "parti unique", "factions-tolerees": "factions tolérées",
         "restreint": "partis restreints", "libre": "partis libres"}


def cle(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", str(t).casefold()) if not unicodedata.combining(c)).strip()


def charger(dossier: Path) -> list[dict]:
    fiches = []
    for f in sorted((dossier / "etats").glob("*.json"), key=lambda p: int(p.name.split("-", 1)[0]) if p.name.split("-", 1)[0].isdigit() else 0):
        try:
            fiches.append(json.loads(f.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            print(f"Avertissement : {f.name} illisible, ignorée.", file=sys.stderr)
    return fiches


def niveau_de(poids: float) -> str:
    """Niveau d'influence (seuils de gmworlds regles.json › scene.niveaux), quand la fiche ne l'écrit pas."""
    for nom, mini in (("dominant", 40), ("puissant", 20), ("influent", 5), ("marginal", 1)):
        if poids >= mini:
            return nom
    return "infime"


def resume(fiche: dict) -> dict:
    poids = {g["id"]: g.get("poids", 0) for g in (fiche.get("scene") or {}).get("groupes", [])}
    noms = {g["id"]: g["nom"] for g in (fiche.get("scene") or {}).get("groupes", [])}
    partis, mouv = fiche.get("partis"), fiche.get("mouvements")
    sortie = {"id": fiche.get("id"), "nom": fiche.get("nom"), "partis": None, "mouvements": None}
    if isinstance(partis, dict):
        sortie["partis"] = {
            "mode": MODES.get(partis.get("modePartis"), partis.get("modePartis")),
            "electionsAns": partis.get("electionsAns"),
            "liste": [{"nom": p["nom"], "forme": p.get("forme"), "niveau": p.get("niveau") or niveau_de(sum(poids.get(i, 0) for i in p.get("groupes", []))),
                       "position": p.get("libellePosition") or p.get("position"), "chef": p.get("chef"),
                       "groupes": [noms.get(i, i) for i in p.get("groupes", [])], "plateforme": p.get("plateforme")}
                      for p in partis.get("partis", [])]}
    if isinstance(mouv, dict):
        sortie["mouvements"] = [{"nom": m["nom"], "radicalisme": m.get("radicalisme"), "tendance": m.get("tendance"),
                                 "position": m.get("libellePosition") or m.get("position"), "orientation": m.get("orientation"),
                                 "demandes": [f"{d['domaine']} = {d['option']}" for d in m.get("demandes", [])],
                                 "pressions": [f"{x.get('effet')} {noms.get(x.get('groupe'), x.get('groupe'))}" for x in m.get("pressions", [])]}
                                for m in mouv.get("mouvements", [])]
    return sortie


def afficher(r: dict) -> None:
    print(f"== {r['nom']} ({r['id']})")
    if r["partis"] is None and r["mouvements"] is None:
        print("  Fiche sans sections partis ni mouvements (fiche 1.1) : domaine `partis` de gmworlds à faire.")
        return
    if r["partis"] is not None:
        p = r["partis"]
        el = f"élections tous les {p['electionsAns']} ans" if p.get("electionsAns") else "pas d'élections"
        print(f"  Partis : {p['mode']} · {el}")
        for x in p["liste"] or []:
            print(f"   - {x['nom']} ({x['forme']}, {x['niveau']}, {x['position']}) : {', '.join(x['groupes'])}")
        if not p["liste"]:
            print("   (aucun parti)")
    if r["mouvements"] is not None:
        print("  Mouvements :")
        for m in r["mouvements"]:
            print(f"   - {m['nom']} : {m['radicalisme']} {m['tendance']}, {m['position']}")
            print(f"       {m['orientation']}")
            if m["demandes"]:
                print(f"       demandes : {' ; '.join(m['demandes'])}")
            if m["pressions"]:
                print(f"       pressions : {' ; '.join(m['pressions'])}")
        if not r["mouvements"]:
            print("   (aucun mouvement)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("etats", nargs="*", help="nom ou numéro d'État")
    ap.add_argument("--map", help="carte <Nom>.map (moteur/ est cherché à côté)")
    ap.add_argument("--moteur", help="dossier moteur/")
    ap.add_argument("--tous", action="store_true")
    ap.add_argument("--format", choices=("texte", "json"), default="texte")
    a = ap.parse_args()
    dossier = Path(a.moteur) if a.moteur else (Path(a.map).resolve().parent / "moteur" if a.map else None)
    if dossier is None or not (dossier / "etats").is_dir():
        print("Pas de dossier moteur/ : rien à lire (méthode habituelle, notes de la carte).", file=sys.stderr)
        return 2
    fiches = charger(dossier)
    if a.tous:
        choisies = fiches
    elif a.etats:
        choisies, inconnus = [], []
        for n in a.etats:
            f = next((f for f in fiches if str(f.get("id")) == n or cle(f.get("nom", "")) == cle(n)), None)
            (choisies if f else inconnus).append(f or n)
        if inconnus:
            print(f"État inconnu : {', '.join(inconnus)}", file=sys.stderr)
            return 1
    else:
        ap.error("donner un ou plusieurs États, ou --tous")
    res = [resume(f) for f in choisies]
    if a.format == "json":
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for r in res:
            afficher(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
