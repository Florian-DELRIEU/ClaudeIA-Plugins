#!/usr/bin/env python3
"""
jdr-basic — adaptateur Narrateur → Oracle.

Lit l'archétype et la difficulté (references/narrateur/*.json), le pack d'univers
(jdr-univers/<id>/), la sauvegarde de campagne (facultative) et les listes de mots du
projet ; calcule les poids de chaque axe ; appelle l'oracle (jdr-oracle/scripts/tirage.py) ;
annote le résultat (jours, consignes) et calcule l'état suivant de la dynamique.

Usage courant :
  python3 preparer_tirage.py --campagne /mnt/project/campagne-x.json
  python3 preparer_tirage.py --campagne ... --voir          (affichage lisible)
  python3 preparer_tirage.py --univers rogue-trader --archetype Juge --difficulte 3 --karma -1
  python3 preparer_tirage.py --campagne ... --hors-cycle    (/tirage(maintenant))
  python3 preparer_tirage.py --campagne ... --retrospectif 12
  python3 preparer_tirage.py --tables-secours               (tables d100 du mode dégradé)

Formules : CONCEPTION.md §5 à la racine du plugin.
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
import unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent
GM_BASIC = ICI.parent
NARR = GM_BASIC / "references" / "narrateur"
CATEGORIES = ("opportunite", "neutre", "revelation", "complication", "menace")
STATUTS_CLOS = ("resolu", "resolue", "archive", "archivee", "joue", "jouee", "annule", "annulee")
RE_MORT = re.compile(r"\b(mort|morte|decede|decedee|tue|tuee|execute|executee|disparu definitivement)\b")


# ──────────────────────────────────────────────────────────────────────────────
# Localisation des autres skills
# ──────────────────────────────────────────────────────────────────────────────

def _trouver(nom_skill: str, temoin: str) -> Path:
    candidats = []
    if os.environ.get("JDR_SKILLS"):
        candidats.append(Path(os.environ["JDR_SKILLS"]) / nom_skill)
    candidats += [GM_BASIC.parent / nom_skill, Path("/mnt/skills/plugin-files/jdr/skills") / nom_skill]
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

def norm(texte) -> str:
    t = unicodedata.normalize("NFKD", str(texte or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower().strip()
    return re.sub(r"^(le |la |l')", "", t)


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


# ──────────────────────────────────────────────────────────────────────────────
# Contexte : sauvegarde, pack, archétype, difficulté
# ──────────────────────────────────────────────────────────────────────────────

DYNAMIQUE_DEFAUT = {
    "numero_tirage": 0,
    "cycle_position": 0,
    "adaptation": 0,
    "tirages_depuis_majeur": 99,
    "derniere_gravite_max": 0,
    "karma": 0,
    "historique_domaines": [],
    "historique_ancrages": [],
    "historique_mots": [],
    "historique_seeds": [],
    "mode_tirage": "cache",
}


def deviner_pack(meta: dict) -> str | None:
    texte = norm(f"{meta.get('univers', '')} {meta.get('systeme', '')} {meta.get('titre', '')}")
    if "rogue trader" in texte:
        return "rogue-trader"
    if any(k in texte for k in ("surviv", "apocalyp", "zombie", "infecte", "dayz", "zomboid")):
        return "survie-apocalyptique"
    return None


def charger_contexte(args) -> dict:
    camp = lire_json(Path(args.campagne)) if args.campagne else {}
    meta = camp.get("meta", {})
    narr = camp.get("narrateur", {})
    dyn = {**DYNAMIQUE_DEFAUT, **(narr.get("dynamique") or {})}
    avert = []
    if args.etat:
        try:
            dyn.update(lire_json(Path(args.etat)))
        except (OSError, json.JSONDecodeError) as e:
            avert.append(f"fichier d'état illisible ({e}), dynamique de la sauvegarde conservée")

    pack_id = args.univers or meta.get("pack_univers") or deviner_pack(meta) or "generique"
    pack_dir = UNIVERS_DIR / pack_id
    if not (pack_dir / "pack.json").exists():
        avert.append(f"pack '{pack_id}' introuvable, repli sur 'generique'")
        pack_id, pack_dir = "generique", UNIVERS_DIR / "generique"
    pack = lire_json(pack_dir / "pack.json")
    defauts = pack.get("reglages_defaut", {})

    archetypes = lire_json(NARR / "archetypes.json")
    difficultes = lire_json(NARR / "difficulte.json")

    arche_nom = args.archetype or narr.get("archetype") or defauts.get("archetype") or "Chroniqueur"
    arche_id = norm(arche_nom)
    if arche_id not in archetypes:
        avert.append(f"archétype '{arche_nom}' inconnu, repli sur Chroniqueur")
        arche_id = "chroniqueur"
    diff = args.difficulte or narr.get("difficulte_evenements") or defauts.get("difficulte") or 2
    diff = str(max(1, min(5, int(diff))))

    horizon = narr.get("horizon", {})
    X = int(args.X or horizon.get("X") or defauts.get("X") or 8)
    if X % 2:
        sys.exit(f"[erreur] X doit être pair (reçu {X})")
    jour = args.jour if args.jour is not None else (camp.get("temps", {}).get("jour_courant") or 1)
    if args.karma is not None:
        dyn["karma"] = max(-2, min(2, args.karma))

    reglages_session = {}
    if getattr(args, "reglages_mots", None):
        try:
            reglages_session = lire_json(Path(args.reglages_mots))
        except (OSError, json.JSONDecodeError) as e:
            avert.append(f"réglages de mots illisibles ({e}), ignorés")
    return {"camp": camp, "meta": meta, "narr": narr, "dyn": dyn, "pack_id": pack_id,
            "reglages_session": reglages_session,
            "pack_dir": pack_dir, "pack": pack, "arche_id": arche_id, "arche": archetypes[arche_id],
            "commun": archetypes["_commun"], "diff_id": diff, "diff": difficultes[diff],
            "X": X, "pas": X // 2, "jour": int(jour), "avertissements": avert}


# ──────────────────────────────────────────────────────────────────────────────
# Poids
# ──────────────────────────────────────────────────────────────────────────────

def poids_categories(ctx) -> dict:
    base = ctx["diff"]["categories"]
    mult_a = ctx["arche"].get("categorie_mult", {})
    mult_p = ctx["pack"].get("categorie_mult", {})
    k = ctx["dyn"].get("karma", 0) if ctx["arche_id"] == "juge" else 0
    kc = ctx["arche"].get("karma", {})
    res = {}
    for c in CATEGORIES:
        w = float(base.get(c, 0)) * mult_a.get(c, 1.0) * mult_p.get(c, 1.0)
        if k < 0:
            if c == "menace":
                w *= 1 + kc.get("menace_neg", 0) * abs(k)
            elif c == "complication":
                w *= 1 + kc.get("complication_neg", 0) * abs(k)
        elif k > 0 and c == "opportunite":
            w *= 1 + kc.get("opportunite_pos", 0) * k
        res[c] = round(w, 4)
    return res


def centre_gravite(ctx) -> tuple[float, dict]:
    a, d, dyn, commun = ctx["arche"], ctx["diff"], ctx["dyn"], ctx["commun"]
    g = a.get("gravite", {})
    courbe = g.get("courbe", {"type": "aucune"})
    t = courbe.get("type")
    if t == "cycle":
        vals = courbe["valeurs"]
        c_courbe = vals[dyn["cycle_position"] % len(vals)]
    elif t == "constante":
        c_courbe = courbe.get("valeur", 0.0)
    elif t == "oscillation":
        derniere = dyn.get("derniere_gravite_max", 0)
        if derniere and derniere <= courbe.get("bas", 2):
            c_courbe = courbe.get("amplitude", 0.6)
        elif derniere >= courbe.get("haut", 4):
            c_courbe = -courbe.get("amplitude", 0.6)
        else:
            c_courbe = 0.0
    elif t == "karma":
        c_courbe = -a.get("karma", {}).get("gravite", 0.4) * dyn.get("karma", 0)
    else:
        c_courbe = 0.0
    c_adapt = -commun.get("coef_adaptation", 0.5) * dyn.get("adaptation", 0) \
        * a.get("respect_adaptation", 1.0) * d.get("mult_adaptation", 1.0)
    centre = d["centre_gravite"] + g.get("decalage", 0.0) + c_courbe + c_adapt
    return centre, {"centre_difficulte": d["centre_gravite"], "courbe": round(c_courbe, 2),
                    "adaptation": round(c_adapt, 2), "centre": round(centre, 2)}


def poids_gravite(ctx) -> tuple[dict, dict]:
    centre, detail = centre_gravite(ctx)
    s = ctx["arche"].get("gravite", {}).get("dispersion", 0.9)
    res = {str(g): math.exp(-((g - centre) ** 2) / (2 * s * s)) for g in range(1, 6)}
    delai = max(0, ctx["arche"].get("delai_majeur", 0) + ctx["diff"].get("delai_mod", 0))
    detail["delai_majeur"] = delai
    detail["delai_actif"] = ctx["dyn"]["tirages_depuis_majeur"] < delai
    if detail["delai_actif"]:
        res["4"] = res["5"] = 0.0
    total = sum(res.values()) or 1
    return {k: round(v / total, 4) for k, v in res.items()}, detail


def poids_domaines(ctx, args) -> dict:
    lass = ctx["commun"]["lassitude"]
    recents = [d for tirage in aplatir(ctx["dyn"]["historique_domaines"])[-lass["memoire_tirages"]:] for d in tirage]
    res = {}
    for d_id, d in ctx["pack"]["domaines"].items():
        w = float(d.get("poids", 1.0)) * (lass["facteur"] ** recents.count(d_id))
        if args.accent and d_id in args.accent:
            w *= 2
        if args.exclure and d_id in args.exclure:
            w = 0.0
        res[d_id] = round(w, 4)
    for d in (args.accent or []) + (args.exclure or []):
        if d not in ctx["pack"]["domaines"]:
            ctx["avertissements"].append(f"domaine '{d}' inconnu dans le pack {ctx['pack_id']}")
    return res


def nombre_evenements(ctx, args) -> int:
    if args.n:
        return args.n
    if args.retrospectif:
        return max(1, math.ceil(args.retrospectif / ctx["pas"]))
    spec = ctx["arche"]["n"]
    if spec.get("mode") == "karma":
        return 1 + min(2, abs(int(ctx["dyn"].get("karma", 0))))
    rng = random.Random(args.graine_effective + 7)
    return rng.randint(spec["min"], spec["max"])


# ──────────────────────────────────────────────────────────────────────────────
# Ancrages
# ──────────────────────────────────────────────────────────────────────────────

def candidats_ancrage(ctx) -> list[dict]:
    camp = ctx["camp"]
    if not camp:
        return []
    commun, a = ctx["commun"], ctx["arche"]
    base = commun["poids_ancrage"]
    mult = a.get("ancrage_mult", {})
    rec = ctx["commun"]["ancrage_recent"]
    recents = {i for t in aplatir(ctx["dyn"]["historique_ancrages"])[-rec["memoire_tirages"]:] for i in t}
    res = []

    def ajouter(type_, id_, libelle):
        if not id_:
            return
        w = base.get(type_, 1.0) * mult.get(type_, 1.0)
        if id_ in recents:
            w *= rec["facteur"]
        res.append({"id": id_, "type": type_, "libelle": libelle, "poids": round(w, 4)})

    for p in camp.get("pnj", []) or []:
        if p.get("ancrable") is False or RE_MORT.search(norm(p.get("statut_actuel", ""))):
            continue
        lib = p.get("nom", p.get("id"))
        if p.get("titre"):
            lib += f", {p['titre']}"
        ajouter("pnj", p.get("id"), lib)
    for f in camp.get("factions", []) or []:
        if f.get("ancrable") is not False:
            ajouter("faction", f.get("id"), f.get("nom", f.get("id")))
    for l in camp.get("lieux", []) or []:
        if l.get("ancrable") is not False:
            ajouter("lieu", l.get("id"), l.get("nom", l.get("id")))
    for i in camp.get("intrigues", []) or []:
        st = norm(i.get("statut", ""))
        if i.get("ancrable") is False or st.startswith("resolu") or st.startswith("gelee"):
            continue
        ajouter("intrigue", i.get("id"), i.get("titre", i.get("id")))
    for v in camp.get("vaisseaux", []) or []:
        if v.get("ancrable") is not False:
            ajouter("possession", v.get("id"), v.get("nom", v.get("id")))
    narr = ctx["narr"]
    for e in narr.get("evenements_programmes", []) or []:
        if norm(e.get("statut", "")) not in STATUTS_CLOS:
            ajouter("evenement", e.get("id"), e.get("libelle", e.get("id")))
    for k, e in enumerate(narr.get("evenements_non_resolus_a_reporter", []) or []):
        if isinstance(e, dict):
            ajouter("evenement", e.get("id") or f"report_{k}", e.get("libelle", str(e)))
        else:
            ajouter("evenement", f"report_{k}", str(e))
    # dédoublonnage par id (un événement peut figurer dans les deux listes)
    vus, uniques = set(), []
    for c in res:
        if c["id"] not in vus:
            vus.add(c["id"])
            uniques.append(c)
    return uniques


# ──────────────────────────────────────────────────────────────────────────────
# Mots
# ──────────────────────────────────────────────────────────────────────────────

def chemin_liste(ref: str) -> Path:
    if ref == "generique":
        return ORACLE_DIR / "assets" / "mots" / "generique.txt"
    p = UNIVERS_DIR / "mots" / ref
    return p if p.suffix == ".txt" else p.with_suffix(".txt")


def reglages_mots(ctx) -> dict:
    """Réglages de mots propres à la campagne : narrateur.mots de la sauvegarde, complétés
    par les réglages en attente de /save passés avec --reglages-mots (ils priment)."""
    base = dict((ctx.get("narr") or {}).get("mots") or {})
    base.update(ctx.get("reglages_session") or {})
    return base


def pile_mots(pack: dict, reglages: dict) -> list[dict]:
    """
    Pile effective de listes : celle du pack, puis les réglages de la campagne.
    reglages = {"ajouter": [{"ref", "poids"}], "retirer": [ref]}
    Une ref déjà présente dans « ajouter » remplace le poids du pack.
    """
    pile = {e["ref"]: {"ref": e["ref"], "poids": e.get("poids", 1), "origine": "pack"}
            for e in pack.get("mots", {}).get("listes", [{"ref": "generique", "poids": 1}])}
    for e in reglages.get("ajouter", []) or []:
        ref = e["ref"] if isinstance(e, dict) else str(e)
        poids = e.get("poids", 1) if isinstance(e, dict) else 1
        pile[ref] = {"ref": ref, "poids": poids, "origine": "campagne"}
    for ref in reglages.get("retirer", []) or []:
        pile.pop(ref, None)
    return list(pile.values())


def config_mots(ctx, args) -> dict:
    pm = ctx["pack"].get("mots", {})
    rm = reglages_mots(ctx)
    listes = []
    for ent in pile_mots(ctx["pack"], rm):
        chemin = chemin_liste(ent["ref"])
        if not chemin.exists():
            ctx["avertissements"].append(f"liste de mots introuvable : {ent['ref']}")
            continue
        listes.append({"id": ent["ref"], "chemin": str(chemin), "poids": ent["poids"]})
    conditionnelles = {}
    for d_id, d in ctx["pack"]["domaines"].items():
        if d.get("listes"):
            conditionnelles[d_id] = [{"id": r, "chemin": str(chemin_liste(r)), "poids": 1.0}
                                     for r in d["listes"] if r not in (rm.get("retirer") or [])]
    projet_actif = rm.get("listes_projet", True) is not False
    if args.mots_projet is not None:
        dossiers = args.mots_projet or list(oracle.DOSSIERS_PROJET)
        listes += oracle.decouvrir_listes_projet(dossiers)
    elif projet_actif and not args.sans_mots_projet:
        listes += oracle.decouvrir_listes_projet()
    plafonds = {**pm.get("plafonds", {"univers": 1, "genre": 1, "epoque": 1, "theme": 1}), **(rm.get("plafonds") or {})}
    return {
        "listes": listes,
        "listes_conditionnelles": {"domaine": conditionnelles},
        "emplacements": ["concret", "dynamique", "joker"],
        "emplacements_majeurs": ["concret", "dynamique", "joker", "joker"],
        "seuil_majeur": {"axe": "gravite", "min": 4},
        "plafonds": plafonds,
        "minimum": pm.get("minimum", {"generique": 1}),
        "exclure": list(ctx["dyn"].get("historique_mots", []))[-40:],
    }


# ──────────────────────────────────────────────────────────────────────────────
# Construction de l'entrée, appel, annotation
# ──────────────────────────────────────────────────────────────────────────────

def construire_entree(ctx, args) -> tuple[dict, dict]:
    grav, detail_grav = poids_gravite(ctx)
    entree = {
        "graine": args.graine_effective,
        "n": nombre_evenements(ctx, args),
        "axes": {
            "domaine": poids_domaines(ctx, args),
            "categorie": poids_categories(ctx),
            "gravite": grav,
            "proximite": ctx["arche"].get("proximite", {}),
            "visibilite": ctx["arche"].get("visibilite", {}),
        },
        "ordre_axes": ["domaine", "categorie", "gravite", "proximite", "visibilite"],
        "diversite_domaine": ctx["commun"].get("diversite_domaine", 1.0),
        "ancrages": {
            "candidats": candidats_ancrage(ctx),
            "compatibilite": {d: v.get("ancrages") for d, v in ctx["pack"]["domaines"].items() if v.get("ancrages")},
            "part_peripherique": ctx["commun"].get("part_peripherique", 0.1),
            "diversite": ctx["commun"].get("diversite_ancrage", 0.3),
        },
        "mots": config_mots(ctx, args),
        "seeds": {
            "chemin": str(ctx["pack_dir"] / "seeds.md"),
            "probabilite": reglages_mots(ctx).get("seeds_probabilite",
                                                   ctx["pack"].get("seeds", {}).get("probabilite", 0.25)),
            "bonus_categorie": 3,
            "exclure": list(ctx["dyn"].get("historique_seeds", []))[-12:],
        },
        "contraintes_lot": contraintes_lot(ctx),
    }
    return entree, detail_grav


def contraintes_lot(ctx) -> list[dict]:
    """Contraintes de l'archétype + plafond de majeurs par tirage (sauf Aléa : délai 0)."""
    res = list(ctx["arche"].get("contraintes_lot", []))
    delai = ctx["arche"].get("delai_majeur", 0) + ctx["diff"].get("delai_mod", 0)
    if delai > 0:
        res.append({"type": "au_plus", "max": ctx["commun"].get("majeurs_par_tirage", 1),
                    "condition": {"gravite_min": 4}})
    return res


def jours_evenements(ctx, args, n) -> tuple[list[int], dict]:
    rng = random.Random(args.graine_effective + 13)
    if args.retrospectif:
        debut, fin = ctx["jour"] - args.retrospectif, ctx["jour"] - 1
    else:
        debut, fin = ctx["jour"], ctx["jour"] + ctx["X"] - 1
    debut = max(debut, 0)
    fin = max(fin, debut)
    jours = sorted(rng.randint(debut, fin) for _ in range(n))
    return jours, {"debut": debut, "fin": fin}


def annoter(ctx, args, sortie) -> None:
    evs = sortie["evenements"]
    jours, _ = jours_evenements(ctx, args, len(evs))
    consignes_diff = ctx["diff"].get("consignes", {})
    for ev, j in zip(sorted(evs, key=lambda e: e["n"]), jours):
        ev["jour"] = j
        c = []
        if ev.get("categorie") in consignes_diff:
            c.append(consignes_diff[ev["categorie"]])
        anc = ev.get("ancrage")
        if anc is None:
            c.append("Périphérique : rumeur, nouvelle lointaine ou bruit de fond, sans confrontation directe.")
        elif anc.get("type") == "libre":
            c.append("Sans sauvegarde : ancrer sur l'élément établi le plus inattendu qui reste plausible.")
        if args.retrospectif:
            c.append("Rétrospectif : l'événement s'est produit pendant la suspension ; le joueur en découvre les suites.")
        if ev.get("domaine") in ctx["pack"]["domaines"]:
            ev["domaine_libelle"] = ctx["pack"]["domaines"][ev["domaine"]].get("libelle")
        ev["consignes"] = c


def etat_suivant(ctx, args, sortie) -> dict:
    dyn = {k: (list(v) if isinstance(v, list) else v) for k, v in ctx["dyn"].items()}
    evs = sortie["evenements"]
    commun = ctx["commun"]
    dyn["numero_tirage"] = dyn.get("numero_tirage", 0) + 1
    courbe = ctx["arche"].get("gravite", {}).get("courbe", {})
    if courbe.get("type") == "cycle":
        dyn["cycle_position"] = (dyn.get("cycle_position", 0) + 1) % len(courbe["valeurs"])
    gravites = [e.get("gravite", 0) for e in evs if isinstance(e.get("gravite"), int)]
    majeurs_durs = sum(1 for e in evs if e.get("gravite", 0) >= 4 and e.get("categorie") in ("complication", "menace"))
    adapt = max(0, dyn.get("adaptation", 0) - 1) + majeurs_durs + (2 if args.crise else 0)
    dyn["adaptation"] = min(commun.get("adaptation_max", 4), adapt)
    dyn["tirages_depuis_majeur"] = 0 if any(g >= 4 for g in gravites) else min(99, dyn.get("tirages_depuis_majeur", 99) + 1)
    dyn["derniere_gravite_max"] = max(gravites) if gravites else 0

    def pousser(cle, valeurs, garder):
        h = aplatir(dyn.get(cle, []))
        h.append(valeurs)
        dyn[cle] = h[-garder:]

    pousser("historique_domaines", [e.get("domaine") for e in evs], 9)
    pousser("historique_ancrages", [e["ancrage"]["id"] for e in evs if e.get("ancrage") and e["ancrage"].get("id")], 9)
    mots = list(dyn.get("historique_mots", [])) + [m["mot"] for e in evs for m in e.get("mots", [])]
    dyn["historique_mots"] = mots[-40:]
    seeds = list(dyn.get("historique_seeds", [])) + [e["seed"]["id"] for e in evs if e.get("seed")]
    dyn["historique_seeds"] = seeds[-12:]
    return dyn


def horizon_suivant(ctx, args) -> dict | None:
    if args.hors_cycle or args.retrospectif:
        return None
    return {"X": ctx["X"], "pas": ctx["pas"], "etat": "actif",
            "fenetre_active": {"debut": ctx["jour"], "fin": ctx["jour"] + ctx["X"] - 1},
            "dernier_tirage": ctx["jour"], "prochain_tirage": ctx["jour"] + ctx["pas"]}


# ──────────────────────────────────────────────────────────────────────────────
# Affichage
# ──────────────────────────────────────────────────────────────────────────────

def formater(resultat: dict) -> str:
    p = resultat["parametres"]
    g = p["gravite"]
    lignes = [
        f"── NARRATEUR · {p['archetype']} D{p['difficulte']} ({p['difficulte_libelle']}) · "
        f"pack {p['pack']} · J{p['jour']} · X={p['X']}",
        f"   n={p['n']} · centre gravité {g['centre']} (difficulté {g['centre_difficulte']}, "
        f"courbe {g['courbe']:+}, adaptation {g['adaptation']:+})"
        + (" · délai majeur ACTIF" if g["delai_actif"] else ""),
        "   gravité : " + " · ".join(f"{k}:{v:.0%}" for k, v in p["poids_gravite"].items()),
        "   catégories : " + " · ".join(f"{k}:{v:.0%}" for k, v in p["poids_categories_pct"].items()),
        f"   ancrages candidats : {p['ancrages_candidats']} · listes de mots : {', '.join(p['listes_mots'])}",
        "",
        oracle.formater_texte(resultat["tirage"]),
    ]
    for a in resultat.get("avertissements", []):
        lignes.append(f"[avertissement] {a}")
    e = resultat["etat_suivant"]
    lignes += ["", f"── ÉTAT SUIVANT · tirage n°{e['numero_tirage']} · adaptation {e['adaptation']} · "
                   f"cycle {e['cycle_position']} · depuis majeur {e['tirages_depuis_majeur']}"]
    if resultat.get("horizon_suivant"):
        h = resultat["horizon_suivant"]
        lignes.append(f"   horizon : fenêtre J{h['fenetre_active']['debut']}→J{h['fenetre_active']['fin']} · "
                      f"prochain tirage J{h['prochain_tirage']}")
    lignes.append(f"   entrée de l'oracle (relance d'un mot) : {resultat['fichier_entree']}")
    lignes.append(f"   état à repasser au prochain tirage (--etat) : {resultat.get('fichier_etat')}")
    return "\n".join(lignes)


def _bornes_d100(poids: list[float]) -> list[str]:
    """Répartit 100 faces entre des poids (plus forts restes), renvoie les plages lisibles."""
    total = sum(poids) or 1
    bruts = [100 * w / total for w in poids]
    parts = [int(b) for b in bruts]
    for i in sorted(range(len(bruts)), key=lambda i: bruts[i] - parts[i], reverse=True)[:100 - sum(parts)]:
        parts[i] += 1
    fmt = lambda n: "00" if n == 100 else f"{n:02d}"
    res, cumul = [], 0
    for part in parts:
        if part == 0:
            res.append("—")
            continue
        debut, cumul = cumul + 1, cumul + part
        res.append(fmt(debut) if debut == cumul else f"{fmt(debut)}–{fmt(cumul)}")
    return res


def tables_secours() -> str:
    """Tables d100 approximatives (sans dynamique) pour le mode dégradé."""
    diffs = lire_json(NARR / "difficulte.json")
    out = ["### Catégorie (1d100)", "", "| D | " + " | ".join(CATEGORIES) + " |",
           "|---|" + "---|" * len(CATEGORIES)]
    for d in "12345":
        cats = diffs[d]["categories"]
        out.append(f"| {d} | " + " | ".join(_bornes_d100([cats.get(c, 0) for c in CATEGORIES])) + " |")
    out += ["", "### Gravité (1d100), archétype neutre", "", "| D | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
    for d in "12345":
        c = diffs[d]["centre_gravite"]
        w = [math.exp(-((g - c) ** 2) / (2 * 0.9 * 0.9)) for g in range(1, 6)]
        out.append(f"| {d} | " + " | ".join(_bornes_d100(w)) + " |")
    return "\n".join(out)


# ──────────────────────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────────────────────

def main(argv=None):
    p = argparse.ArgumentParser(description="Narrateur → Oracle : prépare et lance un tirage")
    p.add_argument("--campagne", help="sauvegarde campagne-<slug>.json (facultatif)")
    p.add_argument("--univers", help="id du pack (sinon meta.pack_univers, sinon déduit, sinon generique)")
    p.add_argument("--archetype")
    p.add_argument("--difficulte", type=int)
    p.add_argument("--X", type=int)
    p.add_argument("--jour", type=int, help="jour du tirage (sinon temps.jour_courant)")
    p.add_argument("--karma", type=int, help="Juge : bilan moral des actions récentes, -2 à +2")
    p.add_argument("--crise", action="store_true", help="le groupe vient de subir une catastrophe (adaptation +2)")
    p.add_argument("--accent", nargs="*", help="domaines à privilégier (×2)")
    p.add_argument("--exclure", nargs="*", help="domaines exclus de ce tirage")
    p.add_argument("--n", type=int, help="force le nombre d'événements")
    p.add_argument("--retrospectif", type=int, metavar="JOURS", help="rattrapage après suspension")
    p.add_argument("--hors-cycle", action="store_true", help="/tirage(maintenant) : ne décale pas l'Horizon")
    p.add_argument("--mots-projet", nargs="*", help="dossiers où chercher les mots-*.txt (défaut : projet)")
    p.add_argument("--sans-mots-projet", action="store_true")
    p.add_argument("--etat", help="dynamique à utiliser (prime sur la sauvegarde), ex. etat-narrateur.json")
    p.add_argument("--reglages-mots", help="réglages de mots en attente de /save (même format que narrateur.mots)")
    p.add_argument("--graine", type=int)
    p.add_argument("--voir", action="store_true", help="affichage lisible")
    p.add_argument("--sortie", help="écrit le résultat JSON dans ce fichier")
    p.add_argument("--tables-secours", action="store_true", help="imprime les tables d100 du mode dégradé")
    args = p.parse_args(argv)

    if args.tables_secours:
        print(tables_secours())
        return 0

    args.graine_effective = args.graine if args.graine is not None else oracle.nouvelle_graine()
    ctx = charger_contexte(args)
    entree, detail_grav = construire_entree(ctx, args)

    dossier = Path(args.sortie).resolve().parent if args.sortie else Path.cwd()
    fichier_entree = dossier / "derniere-entree-oracle.json"
    try:
        fichier_entree.write_text(json.dumps(entree, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        fichier_entree = Path("/tmp/derniere-entree-oracle.json")
        fichier_entree.write_text(json.dumps(entree, ensure_ascii=False, indent=2), encoding="utf-8")

    sortie = oracle.Oracle(entree, Path("/")).tirer()
    annoter(ctx, args, sortie)
    cats = entree["axes"]["categorie"]
    tot = sum(cats.values()) or 1
    resultat = {
        "parametres": {
            "archetype": ctx["arche"]["nom"], "difficulte": int(ctx["diff_id"]),
            "difficulte_libelle": ctx["diff"]["nom"], "pack": ctx["pack_id"], "jour": ctx["jour"],
            "X": ctx["X"], "n": entree["n"], "gravite": detail_grav,
            "poids_gravite": entree["axes"]["gravite"],
            "poids_categories_pct": {k: v / tot for k, v in cats.items()},
            "ancrages_candidats": len(entree["ancrages"]["candidats"]),
            "listes_mots": [l["id"] for l in entree["mots"]["listes"]],
            "mode": "retrospectif" if args.retrospectif else ("hors-cycle" if args.hors_cycle else "cycle"),
        },
        "tirage": sortie,
        "etat_suivant": etat_suivant(ctx, args, sortie),
        "horizon_suivant": horizon_suivant(ctx, args),
        "avertissements": ctx["avertissements"],
        "fichier_entree": str(fichier_entree),
    }
    fichier_etat = fichier_entree.parent / "etat-narrateur.json"
    fichier_etat.write_text(json.dumps(resultat["etat_suivant"], ensure_ascii=False, indent=2), encoding="utf-8")
    resultat["fichier_etat"] = str(fichier_etat)
    if args.sortie:
        Path(args.sortie).write_text(json.dumps(resultat, ensure_ascii=False, indent=2), encoding="utf-8")
    print(formater(resultat) if args.voir else json.dumps(resultat, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
