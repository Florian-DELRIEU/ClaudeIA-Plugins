#!/usr/bin/env python3
"""Relations entre États et liens entre personnages, lus dans la banque `docs/` d'un monde.

Avec --map, la banque est cherchée à côté de la carte : `moteur/banque/` (moteur gmworlds) d'abord,
puis `docs/`. Mêmes noms de fichiers dans les deux dossiers. Une matrice absente de `moteur/banque/` est lue
dans `moteur/tableaux/` (CSV générés par gmworlds depuis les fiches).

Rassemble en une commande les trois niveaux des relations entre États et les liens entre
dirigeants, sans rien écrire :
- statut diplomatique : la carte actuelle (FMG, `states[].diplomacy`) ;
- relation : `docs/relations.csv` (matrice asymétrique, ligne = vue de, colonne = vers) ;
- attitude : `docs/attitudes.csv` (même lecture) ;
- liens entre personnes (ou avec un groupe) : `docs/liens-dirigeants.csv` ;
- nation de chaque personnage : tableau « Vue d'ensemble » de `docs/personnages.md`.

Usage :
    docs_relations.py --map "Aganland.map" Monilmaria Mshiris
    docs_relations.py --map "Aganland.map" "Catalina II" "Keoni Kealoha"
    docs_relations.py --docs docs/ Tseia --tous          (Tseia face à toutes les nations)
    docs_relations.py --map CARTE Lisa Huban --historique (liens terminés compris)

Chaque nom peut être une nation ou un personnage (casse et accents indifférents). Un
personnage est rattaché à sa nation ; les liens cherchés sont ceux entre les personnages
nommés et ceux entre tous les personnages des nations en jeu.

Code de sortie : 0 tout trouvé · 1 nom inconnu · 2 dossier docs introuvable.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from itertools import permutations
from pathlib import Path

from _common import bootstrap

bootstrap()

UNTIL = "jusqu'à"
FILES = ("relations.csv", "attitudes.csv", "liens-dirigeants.csv", "personnages.md", "README.md")


def bank_file(docs: Path, name: str) -> Path:
    """Fichier de la banque ; une matrice absente de moteur/banque/ est lue dans moteur/tableaux/ (gmworlds ≥ 0.9.0 :
    tous les CSV générés depuis les fiches y sont rangés). docs/ n'a pas de repli."""
    path = docs / name
    if not path.is_file() and name in FILES[:2] and docs.name == "banque" and (docs.parent / "tableaux" / name).is_file():
        return docs.parent / "tableaux" / name
    return path


def key(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in text if not unicodedata.combining(c)).casefold().strip()


def read_matrix(path: Path) -> dict[tuple[str, str], str] | None:
    if not path.is_file():
        return None
    rows = list(csv.reader(path.open(encoding="utf-8-sig", newline=""), delimiter=";"))
    header = [h.strip() for h in rows[0][1:]]
    cells = {}
    for row in rows[1:]:
        if not row or not row[0].strip():
            continue
        for col, value in zip(header, row[1:]):
            cells[(row[0].strip(), col)] = value.strip()
    return cells


def read_links(path: Path) -> list[dict] | None:
    if not path.is_file():
        return None
    reader = csv.DictReader(path.open(encoding="utf-8-sig", newline=""), delimiter=";")
    return [{k.strip(): (v or "").strip() for k, v in row.items() if k} for row in reader]


def read_people(path: Path) -> dict[str, str] | None:
    """Personnage → nation, d'après le tableau « Vue d'ensemble » de personnages.md."""
    if not path.is_file():
        return None
    people = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and line.startswith("|") and not set(cells[0]) <= set("-: "):
            if cells[1] != "Personnage":
                people[cells[1]] = re.sub(r"\s*\(.*\)$", "", cells[0])
    return people


def fmg_status(map_path: str | None, nations: set[str]):
    """{(A, B): statut de A envers B} pour les nations demandées, ou un message d'erreur."""
    if not map_path:
        return None, "carte non fournie (--map) : statut diplomatique non lu"
    from fmg import FmgMap, MapError
    from fmg import entities

    try:
        try:
            m = FmgMap.load(map_path)
        except TypeError:
            m = FmgMap.load(map_path, allow_newer=True)
    except MapError as error:
        return None, f"carte illisible : {error}"
    by_name = {key(s.get("name", "")): s for s in entities.states(m)}
    status, missing = {}, []
    for a, b in permutations(sorted(nations), 2):
        sa, sb = by_name.get(key(a)), by_name.get(key(b))
        if sa is None or sb is None:
            missing.append(a if sa is None else b)
            continue
        diplomacy = sa.get("diplomacy") or []
        status[(a, b)] = diplomacy[sb["i"]] if sb["i"] < len(diplomacy) else "Unknown"
    note = f"absent de la carte : {', '.join(sorted(set(missing)))}" if missing else None
    return status, note


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("noms", nargs="+", help="nations ou personnages")
    parser.add_argument("--map", help="carte actuelle <Nom>.map (moteur/banque/, sinon docs/, est cherché à côté)")
    parser.add_argument("--docs", help="dossier de la banque (par défaut : moteur/banque/ à côté de la carte, sinon docs/)")
    parser.add_argument("--tous", action="store_true", help="un seul nom : face à toutes les nations")
    parser.add_argument("--historique", action="store_true", help="inclure les liens terminés (jusqu'à rempli)")
    parser.add_argument("--format", choices=("texte", "json"), default="texte")
    args = parser.parse_args()

    docs = Path(args.docs) if args.docs else None
    if docs is None and args.map:
        # Azgaars 1.13 (même ordre que gmworlds) : moteur/banque/ s'il a une matrice, sinon docs/, sinon
        # moteur/banque/ (personnages seuls), sinon moteur/tableaux/ (matrices générées depuis les fiches).
        dossier = Path(args.map).resolve().parent
        banque, anciens, tableaux = dossier / "moteur" / "banque", dossier / "docs", dossier / "moteur" / "tableaux"
        docs = next((d for d in (banque, anciens) if d.is_dir() and any((d / f).is_file() for f in FILES[:2])),
                    next((d for d in (anciens, banque, tableaux) if d.is_dir()), anciens))
    if docs is None or not docs.is_dir():
        print(f"Dossier docs introuvable : {docs}. Donne --docs ou une carte dont le dossier contient docs/.")
        return 2

    relations = read_matrix(bank_file(docs, "relations.csv"))
    attitudes = read_matrix(bank_file(docs, "attitudes.csv"))
    links = read_links(docs / "liens-dirigeants.csv")
    people = read_people(docs / "personnages.md") or {}
    absent = [f for f in FILES if not bank_file(docs, f).is_file()]

    nation_names = {r for (r, _c) in (relations or attitudes or {})} | set(people.values())
    nations_by_key = {key(n): n for n in nation_names}
    people_by_key = {key(p): p for p in people}

    nations, persons, unknown = [], [], []
    for name in args.noms:
        if key(name) in nations_by_key:
            nations.append(nations_by_key[key(name)])
        elif key(name) in people_by_key:
            person = people_by_key[key(name)]
            persons.append(person)
            nations.append(people[person])
        else:
            unknown.append(name)
    nations = list(dict.fromkeys(nations))
    if args.tous and len(nations) == 1:
        others = sorted(n for n in nation_names if n != nations[0] and (relations is None or (nations[0], n) in relations))
        nations += others

    pairs = list(permutations(nations, 2))
    if args.tous:
        pairs = [(a, b) for a, b in pairs if nations[0] in (a, b)]
    status, status_note = fmg_status(args.map, set(nations)) if len(nations) > 1 else (None, None)

    def cell(matrix, a, b):
        if matrix is None:
            return "fichier absent"
        value = matrix.get((a, b))
        return value if value else "cellule vide"

    states_out = [
        {"de": a, "vers": b, "relation": cell(relations, a, b), "attitude": cell(attitudes, a, b),
         "statut": (status or {}).get((a, b), "non lu")}
        for a, b in pairs
    ]

    in_play = set(persons) | {p for p, n in people.items() if n in nations}
    links_out = []
    if links is not None:
        for row in links:
            de, vers = row.get("de"), row.get("vers")
            # lien entre deux personnages en jeu, ou entre un personnage en jeu et un groupe
            if (de in in_play and (vers in in_play or vers not in people)) or (vers in in_play and de not in people):
                if args.historique or not row.get(UNTIL):
                    if not args.tous or nations[0] in (people.get(row["de"]), people.get(row["vers"])):
                        links_out.append(row)
    names_in_links = {r.get("de") for r in links or []} | {r.get("vers") for r in links or []}
    orphans = sorted(n for n in names_in_links if n and n not in people)

    result = {
        "docs": str(docs), "fichiers_absents": absent, "noms_inconnus": unknown,
        "personnages": {p: people[p] for p in persons}, "etats": states_out,
        "liens": None if links is None else links_out,
        "liens_hors_fiches": orphans, "statut_note": status_note,
    }

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Banque : {docs}")
        if absent:
            print(f"Fichiers absents : {', '.join(absent)}")
        if unknown:
            print(f"Noms inconnus (ni nation ni personnage) : {', '.join(unknown)}")
        for p in persons:
            print(f"{p} → nation : {people[p]}")
        if states_out:
            print("\nÉtats (ligne = vue de → vers)")
            for s in states_out:
                print(f"- {s['de']} → {s['vers']} : relation {s['relation']} · attitude {s['attitude']} · statut {s['statut']}")
        if status_note:
            print(f"  ({status_note})")
        print("\nLiens entre personnages" + (" (historique compris)" if args.historique else " (en vigueur)"))
        if links is None:
            print("- fichier liens-dirigeants.csv absent")
        elif not links_out:
            print("- aucun lien noté entre ces personnages")
        group = [r for r in links_out if r["de"] not in people or r["vers"] not in people]
        cross = [r for r in links_out if r not in group and people.get(r["de"]) != people.get(r["vers"])]
        inner = [r for r in links_out if r not in group and people.get(r["de"]) == people.get(r["vers"])]
        for title, rows in (("entre nations", cross), ("au sein d'une même nation (qui décide)", inner),
                            ("avec un groupe", group)):
            if rows:
                print(f"  {title} :")
            for r in rows:
                print_link(r)
        if orphans:
            print(f"\nNoms hors fiches (groupes, ou faute de frappe à vérifier) : {', '.join(orphans)}")
    return 1 if unknown else 0


def print_link(r: dict) -> None:
    extra = " · ".join(x for x in (
        f"affinité {r['affinité']}" if r.get("affinité") else "",
        f"emprise {r['emprise']}" if r.get("emprise") and r["emprise"] != "Aucune" else "",
        f"depuis {r['depuis']}" if r.get("depuis") else "",
        f"jusqu'à {r.get(UNTIL)}" if r.get(UNTIL) else "",
    ) if x)
    print(f"  - {r['de']} {r.get('sens') or '→'} {r['vers']} [{r.get('nature', '')}] {r.get('détail', '')}"
          + (f" — {extra}" if extra else ""))

if __name__ == "__main__":
    sys.exit(main())
