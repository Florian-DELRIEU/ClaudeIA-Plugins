#!/usr/bin/env python3
"""Vérifications mécaniques de compatibilité d'un mod avec la liste active.

liste    : ModsConfig.xml (+ en-tête d'une sauvegarde pour les noms) -> mods-actifs.json
verifier : croise un mod candidat avec cette liste, les règles communautaires RimSort
           et la base « Use This Instead ».
"""
import argparse, gzip, json, sys
import xml.etree.ElementTree as ET
from pathlib import Path


def ouvrir(chemin):
    with open(chemin, "rb") as f:
        magie = f.read(2)
    return gzip.open(chemin, "rb") if magie == b"\x1f\x8b" else open(chemin, "rb")


def lire_modsconfig(chemin):
    racine = ET.parse(chemin).getroot()
    ids = [li.text.strip().lower() for li in racine.find("activeMods")]
    return racine.findtext("version", ""), ids


def noms_depuis_sauvegarde(chemin):
    """Lit seulement le bloc <meta> (début du fichier) : ids, noms, ids Workshop."""
    with ouvrir(chemin) as f:
        for _, el in ET.iterparse(f, events=("end",)):
            if el.tag == "meta":
                col = lambda t: [(li.text or "") for li in el.find(t)] if el.find(t) is not None else []
                ids, noms, steam = col("modIds"), col("modNames"), col("modSteamIds")
                return {
                    i.lower(): {
                        "nom": noms[k] if k < len(noms) else "",
                        "workshop": steam[k] if k < len(steam) and steam[k] != "0" else "",
                    }
                    for k, i in enumerate(ids)
                }
    return {}


def cmd_liste(a):
    version, ids = lire_modsconfig(a.modsconfig)
    noms = noms_depuis_sauvegarde(a.sauvegarde) if a.sauvegarde else {}
    mods = [{"position": k + 1, "packageId": i, **noms.get(i, {"nom": "", "workshop": ""})}
            for k, i in enumerate(ids)]
    Path(a.sortie).write_text(json.dumps({"version": version, "mods": mods}, ensure_ascii=False, indent=1),
                              encoding="utf-8")
    sans = [m["packageId"] for m in mods if not m["nom"]]
    print(f"{len(mods)} mods actifs, jeu {version} -> {a.sortie}")
    if sans:
        print(f"Sans nom (absents de la sauvegarde lue) : {', '.join(sans)}")


def cmd_verifier(a):
    donnees = json.loads(Path(a.liste).read_text(encoding="utf-8"))
    actifs = {m["packageId"]: m for m in donnees["mods"]}
    pid = (a.package_id or "").lower()
    wid = a.workshop or ""
    jeu = ".".join(donnees["version"].split(".")[:2])
    nom = lambda i: f"{actifs[i]['nom'] or i} [{i}, position {actifs[i]['position']}]"
    print(f"Candidat : packageId={pid or '?'} workshop={wid or '?'} | jeu {jeu}")

    deja = [i for i, m in actifs.items() if i == pid or (wid and m["workshop"] == wid)]
    print("Déjà actif : " + (", ".join(map(nom, deja)) if deja else "non"))

    if a.remplacements:
        with ouvrir(a.remplacements) as f:
            base = json.load(f)["rules"]
        print("\n== Use This Instead (remplacement conseillé) ==")
        n = 0
        for r in base:
            ancien = r.get("oldWorkshopId") == wid if wid else (bool(pid) and str(r.get("oldPackageId") or "").lower() == pid)
            nouveau = bool(wid) and r.get("newWorkshopId") == wid
            if ancien:
                print(f"- Candidat DÉPASSÉ : préférer « {r['newName']} » ({r['newAuthor']}, workshop "
                      f"{r['newWorkshopId']}, versions {', '.join(r.get('newVersions', []))})")
                if not wid and str(r.get("newPackageId") or "").lower() == pid:
                    print("  (même packageId pour les deux versions : relancer avec --workshop pour savoir laquelle est visée)")
                n += 1
            elif nouveau:
                print(f"- Le candidat remplace « {r['oldName']} » ({r['oldAuthor']})")
                n += 1
        if not n:
            print("- aucune entrée")

    if a.regles:
        regles = {k.lower(): v for k, v in json.loads(Path(a.regles).read_text(encoding="utf-8"))["rules"].items()}
        print("\n== Règles communautaires RimSort ==")
        n = 0
        if not pid:
            print("- packageId inconnu : règles NON vérifiées (le trouver puis relancer)")
            return
        miennes = regles.get(pid, {})
        for cle, texte in (("loadAfter", "à charger APRÈS"), ("loadBefore", "à charger AVANT"),
                           ("incompatibleWith", "INCOMPATIBLE avec")):
            for cible, info in (miennes.get(cle) or {}).items():
                c = cible.lower()
                etat = nom(c) if c in actifs else f"{cible} (non actif)"
                if cle != "incompatibleWith" or c in actifs:
                    print(f"- {texte} {etat}")
                    n += 1
        for drapeau, texte in (("loadTop", "à placer en haut de liste"), ("loadBottom", "à placer en bas de liste")):
            if (miennes.get(drapeau) or {}).get("value"):
                print(f"- {texte}")
                n += 1
        for autre in actifs:
            for cle, texte in (("loadAfter", "doit se charger après le candidat"),
                               ("loadBefore", "doit se charger avant le candidat"),
                               ("incompatibleWith", "est INCOMPATIBLE avec le candidat")):
                if pid in {k.lower() for k in (regles.get(autre, {}).get(cle) or {})}:
                    print(f"- {nom(autre)} {texte}")
                    n += 1
        if not n:
            print("- aucune règle (ce n'est PAS une preuve de compatibilité)")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(required=True)
    l = s.add_parser("liste")
    l.add_argument("modsconfig")
    l.add_argument("--sauvegarde")
    l.add_argument("--sortie", default="mods-actifs.json")
    l.set_defaults(f=cmd_liste)
    v = s.add_parser("verifier")
    v.add_argument("liste")
    v.add_argument("--package-id")
    v.add_argument("--workshop")
    v.add_argument("--regles")
    v.add_argument("--remplacements")
    v.set_defaults(f=cmd_verifier)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
