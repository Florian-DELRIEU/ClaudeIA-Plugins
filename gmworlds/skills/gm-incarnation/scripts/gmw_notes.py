#!/usr/bin/env python3
"""Affiche les voisins d'un État et les notes (lore) de la carte qui le concernent, en texte. N'écrit rien.

Usage :
    python gmw_notes.py CARTE.map --etat 24

Deux blocs : les notes de l'État (l'État, ses provinces, bourgs, régiments, cultures et religions
présentes dans ses bourgs), puis celles du reste de la carte sans rattachement direct (marqueurs,
zones, voyages, étiquettes, marchés, événements). Une note d'État au modèle en 4 couches est
signalée : elle a pu être écrite depuis une fiche du moteur.
"""
from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

_ICI = Path(__file__).resolve().parent
for _chemin in (_ICI, _ICI.parent / "lib"):   # skill livré : scripts/gmw ; dépôt : commun/lib/gmw
    if (_chemin / "gmw").is_dir():
        sys.path.insert(0, str(_chemin))
        break

from gmw import chemins, etalon, io  # noqa: E402

BLOCS = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "ul", "ol", "table"}
GENRES = {"state": "État", "province": "Province", "burg": "Bourg", "regiment": "Régiment", "culture": "Culture",
          "religion": "Religion", "marker": "Marqueur", "zone": "Zone", "journey": "Voyage", "market": "Marché",
          "label": "Étiquette", "event": "Événement"}
SANS_RATTACHEMENT = ("marker", "zone", "journey", "market", "label", "event")


class _Texte(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.morceaux: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in BLOCS:
            self.morceaux.append("\n")
        elif tag in ("td", "th"):
            self.morceaux.append(" ")

    def handle_endtag(self, tag):
        if tag in BLOCS:
            self.morceaux.append("\n")

    def handle_data(self, data):
        self.morceaux.append(data)


def texte_brut(html: str) -> str:
    p = _Texte()
    p.feed(html)
    p.close()
    lignes = (re.sub(r"[ \t\r\xa0]+", " ", x).strip() for x in "".join(p.morceaux).split("\n"))
    return "\n".join(x for x in lignes if x)


def note_en_couches(html: str, nom: str) -> bool:
    fiche = etalon.lire_note(html, nom)["fiche"]
    return bool(fiche.get("scene") and fiche.get("politique", {}).get("lois"))


def notes_de_l_etat(m, etat: int) -> tuple[list[dict], list[dict]]:
    """(notes rattachées à l'État, notes du reste de la carte sans rattachement direct)."""
    from fmg import annotations, entities  # importé tard : `gmw.io` a déjà amorcé le chemin de fmg

    bourgs = [b for b in entities.living(m.get("burgs")) if b.get("state") == etat]
    ids = {
        "state": {etat},
        "province": {p["i"] for p in entities.living(m.get("provinces")) if p.get("state") == etat},
        "burg": {b["i"] for b in bourgs},
        "culture": {b.get("culture") for b in bourgs},
        "religion": set(),
    }
    religions = m.get("cell_religion")
    ids["religion"] = {int(religions[b["cell"]]) for b in bourgs}
    siennes, autres = [], []
    for n in annotations.notes(m):
        genre = n["kind"]
        if genre == "regiment":
            if str(n["id"]).split("-")[0] == str(etat):
                siennes.append(n)
        elif genre in SANS_RATTACHEMENT:
            autres.append(n)
        elif n["id"] in ids.get(genre, ()):
            siennes.append(n)
    return siennes, autres


def voisins(m, etat: int) -> list[str]:
    """« numéro nom » des États limitrophes, tels que la carte les enregistre."""
    from fmg import entities

    par_id = {s["i"]: s for s in entities.living(m.get("states"))}
    return [f"{i} {par_id[i].get('name')}" for i in par_id.get(etat, {}).get("neighbors") or [] if i in par_id]


def _afficher(titre: str, notes: list[dict]) -> None:
    print(f"=== {titre} ({len(notes)}) ===")
    for n in notes:
        texte = texte_brut(n["note"])
        if not texte:
            continue
        marque = ""
        if n["kind"] == "state" and note_en_couches(n["note"], n["name"] or ""):
            marque = " [modèle en 4 couches : peut venir d'une fiche du moteur, la fiche à jour prime]"
        print(f"\n--- {GENRES.get(n['kind'], n['kind'])} : {n['name'] or n['id']}{marque}\n{texte}")
    print()


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("carte")
    parser.add_argument("--etat", type=int, required=True, help="numéro FMG d'un État")
    args = parser.parse_args(argv)
    try:
        carte = io.charger_carte(args.carte)
    except io.ErreurCarte as e:
        print(f"ERREUR : {e}")
        return 1
    siennes, autres = notes_de_l_etat(carte.fmg, args.etat)
    print(f"Voisins : {', '.join(voisins(carte.fmg, args.etat)) or 'aucun'}\n")
    _afficher("Notes de l'État", siennes)
    _afficher("Reste de la carte", autres)
    return 0


if __name__ == "__main__":
    sys.exit(main())
