#!/usr/bin/env python3
"""
jdr-worlds — prépare un tirage d'événements de MONDE et le confie à jdr-oracle.

Pendant de jdr-basic/scripts/preparer_tirage.py, à l'échelle des États et des régions :
  - le cadre (domaine, catégorie, gravité, proximité, visibilité) est pondéré par l'époque
    choisie (epoques/<id>/pack.json, qui hérite de socle/pack.json) ;
  - l'ancrage est un élément de la carte (état, province, ville, culture, religion, marché…),
    passé avec --ancre ou --ancrages ;
  - les mots viennent de la fiche de l'époque (epoques/<id>/mots.txt) et de la liste générique ;
  - un état facultatif (etat-monde.json) évite de répéter domaines, ancrages, mots et seeds
    d'un tirage à l'autre.

Ce script ne lance jamais de d100 et ne lit ni ne modifie aucune carte.

Exemples :
  python3 preparer_monde.py --liste
  python3 preparer_monde.py --info ere-industrielle
  python3 preparer_monde.py --epoque ere-industrielle --ancre etat:Rothamia etat:Norkego ville:Bingia --voir
"""
from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import math
import os
import random
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent
GM_WORLDS = ICI.parent
EPOQUES = GM_WORLDS / "epoques"
SOCLE = GM_WORLDS / "socle"

CATEGORIES = ("opportunite", "neutre", "revelation", "complication", "menace")

# Poids des catégories par difficulté (CONCEPTION.md §5, même table que le Narrateur).
BASE_CATEGORIES = {
    1: {"opportunite": 35, "neutre": 20, "revelation": 10, "complication": 25, "menace": 10},
    2: {"opportunite": 25, "neutre": 15, "revelation": 10, "complication": 25, "menace": 25},
    3: {"opportunite": 10, "neutre": 5, "revelation": 10, "complication": 30, "menace": 45},
    4: {"opportunite": 5, "neutre": 0, "revelation": 5, "complication": 25, "menace": 65},
    5: {"opportunite": 3, "neutre": 0, "revelation": 5, "complication": 20, "menace": 72},
}
CENTRE_GRAVITE = {1: 1.6, 2: 2.2, 3: 2.8, 4: 3.4, 5: 4.0}
DISPERSION_GRAVITE = 1.0
PROXIMITE = {"immediate": 0.30, "proche": 0.40, "lointaine": 0.30}
VISIBILITE = {"evidente": 0.45, "indices": 0.35, "cachee": 0.20}

POIDS_ANCRAGE = {
    "etat": 1.0, "province": 0.9, "ville": 0.9, "culture": 0.7, "religion": 0.7,
    "marche": 0.8, "bien": 0.6, "armee": 0.7, "region": 0.8, "evenement": 0.8,
}
LASSITUDE = {"memoire_tirages": 3, "facteur": 0.5}
ANCRAGE_RECENT = {"memoire_tirages": 3, "facteur": 0.4}
PART_PERIPHERIQUE = 0.1
DIVERSITE_DOMAINE = 0.4
DIVERSITE_ANCRAGE = 0.3

ETAT_DEFAUT = {
    "numero_tirage": 0,
    "historique_domaines": [],
    "historique_ancrages": [],
    "historique_mots": [],
    "historique_seeds": [],
}


# ──────────────────────────────────────────────────────────────────────────────
# Localisation des autres skills (jdr-oracle, jdr-univers)
# ──────────────────────────────────────────────────────────────────────────────

def _trouver(nom_skill: str, temoin: str) -> Path:
    candidats = []
    if os.environ.get("JDR_SKILLS"):
        candidats.append(Path(os.environ["JDR_SKILLS"]) / nom_skill)
    candidats += [GM_WORLDS.parent / nom_skill, Path("/mnt/skills/plugin-files/jdr/skills") / nom_skill]
    for c in candidats:
        if (c / temoin).exists():
            return c
    for p in glob.glob(f"/mnt/skills/**/{nom_skill}/{temoin}", recursive=True):
        return Path(p).parents[len(Path(temoin).parts) - 1]
    sys.exit(f"[erreur] skill '{nom_skill}' introuvable (définir JDR_SKILLS=<dossier des skills>)")


ORACLE_DIR = _trouver("jdr-oracle", "scripts/tirage.py")
UNIVERS_DIR = _trouver("jdr-univers", "SKILL.md")


def _charger_oracle():
    spec = importlib.util.spec_from_file_location("gm_oracle_tirage", ORACLE_DIR / "scripts" / "tirage.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


oracle = _charger_oracle()


# ──────────────────────────────────────────────────────────────────────────────
# Utilitaires
# ──────────────────────────────────────────────────────────────────────────────

def sans_accents(texte) -> str:
    nfkd = unicodedata.normalize("NFKD", str(texte or ""))
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower().strip()


def slug(texte) -> str:
    return re.sub(r"[^a-z0-9]+", "-", sans_accents(texte)).strip("-") or "x"


def lire_json(p: Path) -> dict:
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def aplatir(historique) -> list:
    """Historique stocké par tirage ([[a, b], [c]]) ou à plat ([a, b, c])."""
    if not historique:
        return []
    if all(isinstance(x, list) for x in historique):
        return historique
    return [[x] for x in historique]


def plat(historique) -> list:
    return [x for t in aplatir(historique) for x in t]


# ──────────────────────────────────────────────────────────────────────────────
# Époques et packs
# ──────────────────────────────────────────────────────────────────────────────

def epoques_disponibles() -> list[dict]:
    res = []
    for p in sorted(EPOQUES.glob("*/pack.json")):
        d = lire_json(p)
        d.setdefault("id", p.parent.name)
        res.append(d)
    return sorted(res, key=lambda d: (d.get("ordre", 99), d["id"]))


def charger_pack(epoque_id: str) -> dict:
    dossier = EPOQUES / epoque_id
    if not (dossier / "pack.json").exists():
        ids = ", ".join(d["id"] for d in epoques_disponibles())
        sys.exit(f"[erreur] époque inconnue : '{epoque_id}'. Disponibles : {ids}")
    socle = lire_json(SOCLE / "pack.json")
    epoque = lire_json(dossier / "pack.json")

    domaines: dict = {k: dict(v) for k, v in socle.get("domaines", {}).items()}
    for d_id, d in (epoque.get("domaines") or {}).items():
        domaines.setdefault(d_id, {"libelle": d_id, "poids": 1.0, "ancrages": [], "listes": []}).update(d)

    mots = {**socle.get("mots", {}), **(epoque.get("mots") or {})}
    mots["plafonds"] = {**socle.get("mots", {}).get("plafonds", {}), **(epoque.get("mots") or {}).get("plafonds", {})}
    mots["minimum"] = (epoque.get("mots") or {}).get("minimum", socle.get("mots", {}).get("minimum", {"generique": 1}))

    return {
        "id": epoque.get("id", epoque_id),
        "nom": epoque.get("nom", epoque_id),
        "inspiration": epoque.get("inspiration", ""),
        "fenetre": epoque.get("fenetre", ""),
        "dossier": dossier,
        "reglages": {**socle.get("reglages_defaut", {}), **(epoque.get("reglages_defaut") or {})},
        "domaines": domaines,
        "mots": mots,
        "seeds_probabilite": (epoque.get("seeds") or socle.get("seeds") or {}).get("probabilite", 0.3),
    }


def chemin_liste(ref: str, dossier_pack: Path) -> Path:
    """generique · ./fichier.txt (dans l'époque) · @autre-epoque (sa fiche) · genres/fantasy (jdr-univers)."""
    if ref == "generique":
        return ORACLE_DIR / "assets" / "mots" / "generique.txt"
    if ref.startswith("./"):
        return dossier_pack / ref[2:]
    if ref.startswith("@"):
        return EPOQUES / ref[1:] / "mots.txt"
    p = UNIVERS_DIR / "mots" / ref
    return p if p.suffix == ".txt" else p.with_suffix(".txt")


# ──────────────────────────────────────────────────────────────────────────────
# État (anti-répétition d'un tirage à l'autre)
# ──────────────────────────────────────────────────────────────────────────────

def lire_etat(chemin: str | None) -> dict:
    etat = json.loads(json.dumps(ETAT_DEFAUT))
    if chemin:
        p = Path(chemin)
        if not p.exists():
            sys.exit(f"[erreur] fichier d'état introuvable : {p}")
        etat.update(lire_json(p))
    return etat


def etat_suivant(etat: dict, sortie: dict) -> dict:
    evs = sortie.get("evenements", [])
    suivant = dict(etat)
    suivant["numero_tirage"] = etat.get("numero_tirage", 0) + 1
    suivant["historique_domaines"] = (aplatir(etat.get("historique_domaines")) + [[e["domaine"] for e in evs if "domaine" in e]])[-9:]
    suivant["historique_ancrages"] = (aplatir(etat.get("historique_ancrages")) +
                                      [[e["ancrage"]["id"] for e in evs if isinstance(e.get("ancrage"), dict) and e["ancrage"].get("id")]])[-9:]
    suivant["historique_mots"] = (plat(etat.get("historique_mots")) + [m["mot"] for e in evs for m in e.get("mots", [])])[-40:]
    suivant["historique_seeds"] = (plat(etat.get("historique_seeds")) + [e["seed"]["id"] for e in evs if e.get("seed")])[-12:]
    return suivant


# ──────────────────────────────────────────────────────────────────────────────
# Axes du cadre
# ──────────────────────────────────────────────────────────────────────────────

def poids_domaines(pack: dict, args, etat: dict, avertissements: list) -> dict:
    recents = plat(aplatir(etat["historique_domaines"])[-LASSITUDE["memoire_tirages"]:])
    res = {}
    for d_id, d in pack["domaines"].items():
        w = float(d.get("poids", 1.0)) * (LASSITUDE["facteur"] ** recents.count(d_id))
        if args.accent and d_id in args.accent:
            w *= 2
        if args.exclure and d_id in args.exclure:
            w = 0.0
        res[d_id] = round(w, 4)
    for d in (args.accent or []) + (args.exclure or []):
        if d not in pack["domaines"]:
            avertissements.append(f"domaine '{d}' inconnu dans l'époque {pack['id']} "
                                  f"(connus : {', '.join(pack['domaines'])})")
    return res


def poids_categories(difficulte: int) -> dict:
    return {c: float(BASE_CATEGORIES[difficulte].get(c, 0)) for c in CATEGORIES}


def poids_gravite(difficulte: int, chaos: float) -> dict:
    centre = CENTRE_GRAVITE[difficulte] + 0.7 * (chaos - 1.0)
    res = {str(g): math.exp(-((g - centre) ** 2) / (2 * DISPERSION_GRAVITE ** 2)) for g in range(1, 6)}
    total = sum(res.values()) or 1.0
    return {k: round(v / total, 4) for k, v in res.items()}


# ──────────────────────────────────────────────────────────────────────────────
# Ancrages
# ──────────────────────────────────────────────────────────────────────────────

def candidats_ancrage(args, etat: dict, avertissements: list) -> list[dict]:
    bruts: list[dict] = []
    if args.ancrages:
        data = lire_json(Path(args.ancrages))
        liste = data.get("candidats", []) if isinstance(data, dict) else data
        for c in liste:
            if not c.get("libelle"):
                avertissements.append(f"ancrage ignoré (pas de libellé) : {c}")
                continue
            bruts.append({"type": sans_accents(c.get("type", "etat")), "libelle": c["libelle"],
                          "id": c.get("id"), "poids": c.get("poids")})
    for jeton in args.ancre or []:
        if ":" in jeton:
            type_, libelle = jeton.split(":", 1)
        else:
            type_, libelle = "etat", jeton
        bruts.append({"type": sans_accents(type_), "libelle": libelle.strip(), "id": None, "poids": None})

    recents = set(plat(aplatir(etat["historique_ancrages"])[-ANCRAGE_RECENT["memoire_tirages"]:]))
    res, vus = [], set()
    for b in bruts:
        id_ = b["id"] or f"{b['type']}_{slug(b['libelle'])}"
        if id_ in vus:
            continue
        vus.add(id_)
        w = float(b["poids"]) if b["poids"] is not None else POIDS_ANCRAGE.get(b["type"], 0.8)
        if id_ in recents:
            w *= ANCRAGE_RECENT["facteur"]
        res.append({"id": id_, "type": b["type"], "libelle": b["libelle"], "poids": round(w, 4)})
    return res


# ──────────────────────────────────────────────────────────────────────────────
# Mots et seeds
# ──────────────────────────────────────────────────────────────────────────────

def pile_mots(pack: dict, args) -> list[dict]:
    pile = {e["ref"]: {"ref": e["ref"], "poids": e.get("poids", 1)} for e in pack["mots"].get("listes", [])}
    for jeton in args.ajouter or []:
        ref, _, poids = jeton.partition(":")
        pile[ref] = {"ref": ref, "poids": float(poids) if poids else 1.0}
    for ref in args.retirer or []:
        pile.pop(ref, None)
    return list(pile.values())


def config_mots(pack: dict, args, etat: dict, avertissements: list) -> dict:
    listes = []
    for ent in pile_mots(pack, args):
        chemin = chemin_liste(ent["ref"], pack["dossier"])
        if not chemin.exists():
            avertissements.append(f"liste de mots introuvable : {ent['ref']}")
            continue
        id_ = oracle.charger_liste(chemin)["id"] if ent["ref"].startswith(("./", "@")) else ent["ref"]
        listes.append({"id": id_, "chemin": str(chemin), "poids": ent["poids"]})
    conditionnelles = {}
    for d_id, d in pack["domaines"].items():
        refs = [r for r in d.get("listes", []) if r not in (args.retirer or [])]
        entrees = []
        for r in refs:
            chemin = chemin_liste(r, pack["dossier"])
            if chemin.exists():
                entrees.append({"id": r, "chemin": str(chemin), "poids": 1.0})
            else:
                avertissements.append(f"liste de domaine introuvable : {r}")
        if entrees:
            conditionnelles[d_id] = entrees
    if not args.sans_mots_projet:
        listes += oracle.decouvrir_listes_projet(args.mots_projet or oracle.DOSSIERS_PROJET)
    plafonds = dict(pack["mots"].get("plafonds", {}))
    if args.mots_monde is not None:
        plafonds["monde"] = args.mots_monde
    return {
        "listes": listes,
        "listes_conditionnelles": {"domaine": conditionnelles},
        "emplacements": ["concret", "dynamique", "joker"],
        "emplacements_majeurs": ["concret", "dynamique", "joker", "joker"],
        "seuil_majeur": {"axe": "gravite", "min": 4},
        "plafonds": plafonds,
        "minimum": pack["mots"].get("minimum", {"generique": 1}),
        "exclure": plat(etat["historique_mots"])[-40:],
    }


def fusionner_seeds(pack: dict, avertissements: list) -> Path:
    """Fusionne socle/seeds.md et epoques/<id>/seeds.md dans un fichier temporaire lisible par l'oracle."""
    sections: dict[str, list[dict]] = {}
    ids: set = set()
    for p in (SOCLE / "seeds.md", pack["dossier"] / "seeds.md"):
        if not p.exists():
            continue
        for dom, lst in oracle.charger_seeds(p).items():
            for s in lst:
                if s["id"] in ids:
                    avertissements.append(f"seed en double ignoré : {s['id']}")
                    continue
                ids.add(s["id"])
                sections.setdefault(dom, []).append(s)
    lignes = ["# Seeds fusionnés (généré par preparer_monde.py)", ""]
    for dom, lst in sections.items():
        libelle = pack["domaines"].get(dom, {}).get("libelle", dom)
        lignes += [f"## {dom} — {libelle}", "", "| # | Seed | Catégorie |", "|---|---|---|"]
        lignes += [f"| {s['id']} | {s['texte']} | {s['categorie_defaut']} |" for s in lst]
        lignes.append("")
    dossier = Path(tempfile.mkdtemp(prefix="jdr-worlds-"))
    chemin = dossier / "seeds-fusionnes.md"
    chemin.write_text("\n".join(lignes), encoding="utf-8")
    return chemin


# ──────────────────────────────────────────────────────────────────────────────
# Construction de l'entrée, appel, annotation
# ──────────────────────────────────────────────────────────────────────────────

def construire_entree(pack: dict, args, etat: dict, difficulte: int, chaos: float, avertissements: list) -> dict:
    return {
        "graine": args.graine,
        "n": args.n,
        "axes": {
            "domaine": poids_domaines(pack, args, etat, avertissements),
            "categorie": poids_categories(difficulte),
            "gravite": poids_gravite(difficulte, chaos),
            "proximite": PROXIMITE,
            "visibilite": VISIBILITE,
        },
        "ordre_axes": ["domaine", "categorie", "gravite", "proximite", "visibilite"],
        "diversite_domaine": DIVERSITE_DOMAINE,
        "ancrages": {
            "candidats": candidats_ancrage(args, etat, avertissements),
            "compatibilite": {d: v["ancrages"] for d, v in pack["domaines"].items() if v.get("ancrages")},
            "part_peripherique": PART_PERIPHERIQUE,
            "diversite": DIVERSITE_ANCRAGE,
        },
        "mots": config_mots(pack, args, etat, avertissements),
        "seeds": {
            "chemin": str(fusionner_seeds(pack, avertissements)),
            "probabilite": args.seeds if args.seeds is not None else pack["seeds_probabilite"],
            "bonus_categorie": 3,
            "exclure": plat(etat["historique_seeds"])[-12:],
        },
        "contraintes_lot": [{"type": "au_plus", "max": 1, "condition": {"gravite_min": 4}}],
    }


def annoter(pack: dict, sortie: dict, difficulte: int) -> None:
    for ev in sortie.get("evenements", []):
        ev["domaine_libelle"] = pack["domaines"].get(ev.get("domaine"), {}).get("libelle", ev.get("domaine"))
        consignes = []
        if ev.get("majeur"):
            consignes.append("Événement majeur : il redessine une frontière, un régime, un marché ou un équilibre entre États.")
        if difficulte >= 4 and ev.get("categorie") == "opportunite":
            consignes.append("Difficulté élevée : une opportunité a toujours un coût (ou un piège à D5).")
        if ev.get("ancrage") is None:
            consignes.append("Périphérique : rumeur ou nouvelle de l'autre bout du monde, sans conséquence directe immédiate.")
        ev["consignes"] = consignes


# ──────────────────────────────────────────────────────────────────────────────
# Affichages d'information
# ──────────────────────────────────────────────────────────────────────────────

def afficher_liste() -> None:
    print("Époques disponibles (/monde(liste)) :")
    for d in epoques_disponibles():
        print(f"  {d['id']:<18} {d.get('nom', ''):<18} inspiration : {d.get('inspiration', '')} — {d.get('fenetre', '')}")


def afficher_info(epoque_id: str) -> None:
    pack = charger_pack(epoque_id)
    print(f"[/monde — hors-fiction]")
    print(f"Époque active : {pack['nom']} ({pack['id']}) — inspiration {pack['inspiration']}, {pack['fenetre']}")
    print("Domaines      : " + " · ".join(f"{v.get('libelle', k)} ×{v.get('poids', 1)}" for k, v in pack["domaines"].items()))
    pile = []
    for ent in pack["mots"].get("listes", []):
        chemin = chemin_liste(ent["ref"], pack["dossier"])
        if chemin.exists():
            l = oracle.charger_liste(chemin)
            n = sum(len(v) for v in l["mots"].values())
            pile.append(f"{ent['ref']} ×{ent.get('poids', 1)} ({n} mots, type {l['type']})")
        else:
            pile.append(f"{ent['ref']} (introuvable)")
    print("Mots          : " + " · ".join(pile))
    print("Plafonds      : " + ", ".join(f"{k} {v}" for k, v in pack["mots"].get("plafonds", {}).items()))
    r = pack["reglages"]
    print(f"Réglages      : difficulté {r.get('difficulte', 2)}, chaos {r.get('chaos', 1.0)}")


def formater(pack: dict, sortie: dict, difficulte: int, chaos: float) -> str:
    entete = (f"[Monde : {pack['nom']} ({pack['id']}) · difficulté {difficulte} · chaos {chaos:g}]")
    return entete + "\n" + oracle.formater_texte(sortie)


# ──────────────────────────────────────────────────────────────────────────────
# Programme principal
# ──────────────────────────────────────────────────────────────────────────────

def main(argv=None):
    p = argparse.ArgumentParser(description="jdr-worlds — prépare un tirage d'événements de monde pour jdr-oracle")
    p.add_argument("--liste", action="store_true", help="liste les époques disponibles")
    p.add_argument("--info", metavar="EPOQUE", help="affiche domaines, pile de mots et réglages d'une époque")
    p.add_argument("--epoque", help="id de l'époque (voir --liste)")
    p.add_argument("--n", type=int, help="nombre d'événements (défaut : réglage de l'époque, soit 2)")
    p.add_argument("--difficulte", type=int, choices=range(1, 6), help="1 à 5 (défaut : réglage de l'époque)")
    p.add_argument("--chaos", type=float, help="0,3 à 2,5 : décale la gravité (défaut : réglage de l'époque)")
    p.add_argument("--accent", nargs="*", help="domaines à privilégier (×2)")
    p.add_argument("--exclure", nargs="*", help="domaines exclus de ce tirage")
    p.add_argument("--ancre", nargs="*", metavar="TYPE:LIBELLE", help="ancrages de la carte, ex. etat:Rothamia ville:Bingia")
    p.add_argument("--ancrages", help="fichier JSON de candidats : liste ou {\"candidats\": [...]}, entrées {type, libelle, id?, poids?}")
    p.add_argument("--ajouter", nargs="*", metavar="REF[:POIDS]", help="ajoute des listes de mots (ex. genres/fantasy:1 @moyen-age:2)")
    p.add_argument("--retirer", nargs="*", metavar="REF", help="retire des listes de mots de la pile")
    p.add_argument("--mots-monde", type=int, help="plafond de mots de la fiche d'époque par événement (défaut : 2)")
    p.add_argument("--seeds", type=float, help="probabilité d'un seed par événement (défaut : celle de l'époque)")
    p.add_argument("--mots-projet", nargs="*", help="dossiers où chercher les mots-*.txt (défaut : projet)")
    p.add_argument("--sans-mots-projet", action="store_true")
    p.add_argument("--etat", help="état du tirage précédent (etat-monde.json) pour éviter les répétitions")
    p.add_argument("--etat-sortie", default="etat-monde.json", help="où écrire l'état suivant (défaut : etat-monde.json)")
    p.add_argument("--sans-etat", action="store_true", help="n'écrit pas l'état suivant")
    p.add_argument("--graine", type=int)
    p.add_argument("--voir", action="store_true", help="affichage lisible")
    p.add_argument("--sortie", help="écrit le résultat JSON dans ce fichier")
    args = p.parse_args(argv)

    if args.liste:
        return afficher_liste()
    if args.info:
        return afficher_info(args.info)
    if not args.epoque:
        sys.exit("[erreur] préciser --epoque <id> (voir --liste)")

    pack = charger_pack(args.epoque)
    difficulte = args.difficulte if args.difficulte is not None else int(pack["reglages"].get("difficulte", 2))
    chaos = max(0.3, min(2.5, args.chaos if args.chaos is not None else float(pack["reglages"].get("chaos", 1.0))))
    if args.n is None:
        args.n = int(pack["reglages"].get("n", 2))
    if args.graine is None:
        args.graine = oracle.nouvelle_graine()

    avertissements: list[str] = []
    etat = lire_etat(args.etat)
    entree = construire_entree(pack, args, etat, difficulte, chaos, avertissements)

    # Entrée conservée pour relancer un mot : tirage.py mot --entree derniere-entree-oracle.json
    Path("derniere-entree-oracle.json").write_text(json.dumps(entree, ensure_ascii=False, indent=2), encoding="utf-8")

    sortie = oracle.Oracle(entree, Path.cwd()).tirer(args.graine)
    sortie["avertissements"] = avertissements + sortie.get("avertissements", [])
    annoter(pack, sortie, difficulte)
    sortie["monde"] = {"epoque": pack["id"], "nom": pack["nom"], "difficulte": difficulte, "chaos": chaos,
                       "ton": str(pack["dossier"] / "pack.md")}

    if not args.sans_etat:
        suivant = etat_suivant(etat, sortie)
        Path(args.etat_sortie).write_text(json.dumps(suivant, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.sortie:
        Path(args.sortie).write_text(json.dumps(sortie, ensure_ascii=False, indent=2), encoding="utf-8")
    print(formater(pack, sortie, difficulte, chaos) if args.voir else json.dumps(sortie, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
