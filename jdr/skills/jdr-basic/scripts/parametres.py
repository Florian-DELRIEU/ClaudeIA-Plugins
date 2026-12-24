#!/usr/bin/env python3
"""
jdr-basic — affichage des paramètres de partie (/parametres).

Lit le registre references/parametres.json, la sauvegarde de campagne (facultative) et le
pack d'univers actif, puis affiche pour chaque paramètre : valeur actuelle et son origine,
valeurs acceptées, effet, commande pour le changer. Détaille aussi la pile de listes de mots
du JDR (pack + réglages de la campagne + listes du projet).

Usage :
  python3 parametres.py --campagne /mnt/project/campagne-x.json
  python3 parametres.py --univers rogue-trader          (sans sauvegarde)
  python3 parametres.py --campagne ... --groupe univers  (un seul groupe)
  python3 parametres.py --campagne ... --json
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
REGISTRE = ICI.parent / "references" / "parametres.json"

_spec = importlib.util.spec_from_file_location("gm_basic_preparer", ICI / "preparer_tirage.py")
pt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pt)

ABSENT = object()


def lire_chemin(obj: dict, chemin: str):
    cur = obj
    for cle in chemin.split("."):
        if not isinstance(cur, dict) or cle not in cur:
            return ABSENT
        cur = cur[cle]
    if cur in ("", None, [], {}):
        return ABSENT
    return cur


def packs_disponibles() -> list[str]:
    return sorted(p.name for p in pt.UNIVERS_DIR.iterdir()
                  if p.is_dir() and not p.name.startswith("_") and (p / "pack.json").exists())


def listes_disponibles() -> dict[str, list[str]]:
    res = {"generique": ["generique"]}
    base = pt.UNIVERS_DIR / "mots"
    for dossier in sorted(base.iterdir()) if base.exists() else []:
        if dossier.is_dir():
            res[dossier.name] = [f"{dossier.name}/{f.stem}" for f in sorted(dossier.glob("*.txt"))]
    return res


def type_liste(ref: str) -> str:
    try:
        return pt.oracle.charger_liste(pt.chemin_liste(ref))["type"]
    except OSError:
        return "introuvable"


def oui_non(v):
    if v is True:
        return "oui"
    if v is False:
        return "non"
    return v


def calculer(args) -> dict:
    registre = pt.lire_json(REGISTRE)
    camp = pt.lire_json(Path(args.campagne)) if args.campagne else {}
    meta = camp.get("meta", {})

    if args.univers:
        pack_id, pack_origine = args.univers, "option"
    elif meta.get("pack_univers"):
        pack_id, pack_origine = meta["pack_univers"], "sauvegarde"
    elif pt.deviner_pack(meta):
        pack_id, pack_origine = pt.deviner_pack(meta), "déduit de l'univers"
    else:
        pack_id, pack_origine = "generique", "défaut"
    pack_dir = pt.UNIVERS_DIR / pack_id
    if not (pack_dir / "pack.json").exists():
        pack_id, pack_origine, pack_dir = "generique", "repli (pack introuvable)", pt.UNIVERS_DIR / "generique"
    pack = pt.lire_json(pack_dir / "pack.json")
    rd = pack.get("reglages_defaut", {})
    reglages_mots = (camp.get("narrateur") or {}).get("mots") or {}

    valeurs: dict[str, dict] = {}

    def defaut(spec, p):
        d = p.get("defaut")
        if not isinstance(d, str) or not d.startswith("@"):
            return d, "défaut"
        cle = d[1:]
        if cle == "pack.archetype":
            return rd.get("archetype", "Chroniqueur"), f"pack {pack_id}"
        if cle == "pack.difficulte":
            return rd.get("difficulte", 2), f"pack {pack_id}"
        if cle == "pack.X":
            return rd.get("X", 8), f"pack {pack_id}"
        if cle == "difficulte":
            return valeurs.get("difficulte", {}).get("valeur", 2), "suit la difficulté"
        if cle == "deduit":
            return pack_id, pack_origine
        if cle == "pack.plafonds":
            return pack.get("mots", {}).get("plafonds", {"univers": 1, "genre": 1, "epoque": 1, "theme": 1}), f"pack {pack_id}"
        if cle == "pack.seeds":
            return pack.get("seeds", {}).get("probabilite", 0.25), f"pack {pack_id}"
        return None, "calculé"

    groupes_out = []
    for g in registre["groupes"]:
        lignes = []
        for p in g["parametres"]:
            pid = p["id"]
            if pid == "pack":
                v, o = pack_id, pack_origine
            elif pid == "listes":
                pile = pt.pile_mots(pack, reglages_mots)
                v = " · ".join(f"{e['ref']} ×{e['poids']:g}" for e in pile)
                o = "pack + campagne" if reglages_mots.get("ajouter") or reglages_mots.get("retirer") else f"pack {pack_id}"
            elif pid == "listes_domaines":
                cond = {d: info.get("listes") for d, info in pack.get("domaines", {}).items() if info.get("listes")}
                v = " · ".join(f"{d} → {', '.join(l)}" for d, l in cond.items()) or "aucune"
                o = f"pack {pack_id}"
            elif pid == "plafonds":
                base, o0 = defaut(g, p)
                v = {**base, **(reglages_mots.get("plafonds") or {})}
                o = "campagne" if reglages_mots.get("plafonds") else o0
                v = " · ".join(f"{k} {n}" for k, n in v.items())
            elif pid == "seeds" and "seeds_probabilite" in reglages_mots:
                v, o = reglages_mots["seeds_probabilite"], "sauvegarde"
            elif pid == "listes_projet" and "listes_projet" in reglages_mots:
                v, o = oui_non(reglages_mots["listes_projet"]), "sauvegarde"
            elif pid == "sante":
                lu = lire_chemin(camp, p["emplacement"]) if camp else ABSENT
                if isinstance(lu, dict) and lu:
                    noms = {"simple": "simple", "detaille": "détaillé", "détaillé": "détaillé"}
                    v = " · ".join(f"{m} {noms.get(str(mode), mode)}" for m, mode in sorted(lu.items()))
                    o = "sauvegarde"
                else:
                    v, o = defaut(g, p)
            else:
                lu = lire_chemin(camp, p["emplacement"]) if camp else ABSENT
                acc = [str(a) for a in p.get("accepte", [])]
                if lu is not ABSENT and acc and str(lu) not in acc and lu in (0, "0"):
                    lu = ABSENT  # 0 = « non établi » dans le gabarit de sauvegarde
                if lu is ABSENT:
                    v, o = defaut(g, p)
                else:
                    v, o = lu, "sauvegarde"
                    if acc and str(oui_non(v)) not in acc:
                        o += " ⚠ hors des valeurs acceptées"
            v = oui_non(v)
            accepte = p.get("accepte_texte", "")
            if accepte == "@packs":
                accepte = " · ".join(packs_disponibles())
            elif accepte == "@listes":
                accepte = "voir « Listes disponibles »"
            valeurs[pid] = {"valeur": v, "origine": o}
            lignes.append({"id": pid, "valeur": v, "origine": o, "accepte": accepte,
                           "description": p["description"], "commande": p.get("commande", "")})
        groupes_out.append({"id": g["id"], "libelle": g["libelle"], "lignes": lignes})

    pile = pt.pile_mots(pack, reglages_mots)
    pile_detail = [{"ref": e["ref"], "type": type_liste(e["ref"]), "poids": e["poids"], "origine": e["origine"]}
                   for e in pile]
    projet = []
    if reglages_mots.get("listes_projet", True) is not False:
        for e in pt.oracle.decouvrir_listes_projet():
            projet.append({"ref": e["id"], "type": e["type"], "poids": e["poids"],
                           "domaines": (e.get("si") or {}).get("domaine", [])})
    return {"campagne": meta.get("slug") or meta.get("titre"), "pack": pack_id, "groupes": groupes_out,
            "pile_mots": pile_detail, "listes_projet": projet, "listes_disponibles": listes_disponibles()}


def formater(r: dict, groupe: str | None) -> str:
    entete = f"campagne « {r['campagne']} »" if r["campagne"] else "sans sauvegarde chargée"
    out = [f"[/parametres — hors-fiction · {entete} · pack {r['pack']}]", ""]
    for g in r["groupes"]:
        if groupe and g["id"] != groupe:
            continue
        out += [f"### {g['libelle']}", "",
                "| Paramètre | Valeur actuelle | Valeurs acceptées | Effet | Pour changer |",
                "|---|---|---|---|---|"]
        for l in g["lignes"]:
            out.append(f"| `{l['id']}` | **{l['valeur']}** ({l['origine']}) | {l['accepte']} | "
                       f"{l['description']} | `{l['commande']}` |")
        out.append("")
    if not groupe or groupe == "univers":
        out += ["### Listes de mots de ce JDR", "", "| Liste | Type | Poids | Origine |", "|---|---|---|---|"]
        for e in r["pile_mots"]:
            out.append(f"| `{e['ref']}` | {e['type']} | {e['poids']:g} | {e['origine']} |")
        for e in r["listes_projet"]:
            dom = f", domaines : {', '.join(e['domaines'])}" if e["domaines"] else ""
            out.append(f"| `{e['ref']}` | {e['type']} | {e['poids']:g} | projet (mots-*.txt{dom}) |")
        out += ["", "**Listes disponibles** :"]
        for dossier, refs in r["listes_disponibles"].items():
            out.append(f"- {dossier} : " + " · ".join(f"`{x}`" for x in refs))
        out.append("")
    out.append("Modifier : `/parametres(nom=valeur)` — listes : `/parametres(listes+=ref:poids)`, "
               "`/parametres(listes-=ref)`. Les changements s'écrivent au prochain `/save`.")
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description="Affiche les paramètres de partie")
    p.add_argument("--campagne")
    p.add_argument("--univers")
    p.add_argument("--groupe", choices=["mj", "narrateur", "univers"])
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    r = calculer(args)
    print(json.dumps(r, ensure_ascii=False, indent=2) if args.json else formater(r, args.groupe))
    return 0


if __name__ == "__main__":
    sys.exit(main())
