#!/usr/bin/env python3
"""comparer_cartes.py — compare plusieurs sauvegardes d'une même partie RimWorld.

Une sauvegarde est une photo de la carte. Ce script relève les bâtiments du joueur, les stocks
et l'équipement des colons dans chaque sauvegarde (autosaves comprises), garde ce relevé dans
DOSSIER/releves/, puis décrit ce qui a changé d'un relevé au suivant dans DOSSIER/modifications.md.

Usage :
  comparer_cartes.py --lister *.rws                      quelles sauvegardes vont ensemble
  comparer_cartes.py S1.rws S2.rws ... --out DOSSIER     relever et comparer
  comparer_cartes.py --out DOSSIER                       comparer les relevés déjà gardés
  comparer_cartes.py --out DOSSIER --zone X,Z[,RAYON]    enquête sur un endroit (affichée, non écrite)
  comparer_cartes.py --out DOSSIER --evenement TEXTE     enquête sur un événement de la chronique
"""
import argparse, glob, gzip, json, os, re, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import interactions  # noqa: E402
import traductions as T  # noqa: E402
from rimworld_history import Calendrier, Sauvegarde, norm, parse_xml, strip_thing, to_int, txt  # noqa: E402

FORMAT = 1
RAYON = 12  # cases : distance entre un événement et des dégâts pour les rapprocher
CAUSES = re.compile(r"zzz|feu|incendie|raid|siège|infestation|explos|tornade|météor|foudre|orage|enragé|"
                    r"folie|mécano|bataille|fire|short circuit|crash|démolit|pyromane", re.I)


def position(el):
    n = re.findall(r"-?\d+", txt(el, "pos") or "")
    return [int(n[0]), int(n[-1])] if len(n) >= 2 else None


# ------------------------------------------------------------------ relevé
def relever(sv, nom):
    joueur = sv.joueur_id
    r = {"format": FORMAT, "partie": sv.partie_id, "colonie": sv.nom_colonie, "ticks": sv.ticks,
         "startAbs": sv.start_abs, "date": sv.cal.date(sv.ticks), "fichier": nom,
         "cartes": {}, "batiments": {}, "ranges": {}, "stocks": {}, "colons": {}}
    noms_lieux = {f"WorldObject_{txt(w, 'ID')}": txt(w, "nameInt") or txt(w, "name") or txt(w, "def")
                  for w in sv.g.findall("world/worldObjects/worldObjects/li")}
    for m in sv.g.findall("maps/li"):
        mid = txt(m, "uniqueID") or "0"
        r["cartes"][mid] = noms_lieux.get(txt(m, "mapInfo/parent")) or "carte " + mid
        stock = Counter()
        for t in m.findall("things/thing"):
            cls = t.get("Class") or ""
            if cls in ("Pawn", "Corpse", "Mineable", "MinifiedThing") or "Filth" in cls or "Plant" in cls:
                continue
            if txt(t, "faction") == joueur:
                if cls == "Frame" or cls.startswith("Blueprint") or (txt(t, "def") or "").startswith("Blueprint"):
                    continue  # pas encore construit
                r["batiments"][txt(t, "id")] = {
                    "def": txt(t, "def"), "carte": mid, "pos": position(t), "pv": to_int(txt(t, "health")),
                    "mat": txt(t, "stuff"), "pose": to_int(txt(t, "spawnedTick"))}
            elif "Building" not in cls and txt(t, "faction") in (None, "null"):
                stock[txt(t, "def")] += to_int(txt(t, "stackCount")) or 1
        r["stocks"][mid] = dict(stock)
    # bâtiments démontés et rangés : ils gardent leur numéro à l'intérieur d'un MinifiedThing
    for t in list(sv.root.iter("thing")) + list(sv.root.iter("li")):
        if t.get("Class") == "MinifiedThing":
            for x in t.findall("innerContainer/innerList/li"):
                r["ranges"][txt(x, "id")] = {"def": txt(x, "def"), "pv": to_int(txt(x, "health")), "mat": txt(x, "stuff")}
    for pid, el in sv.pions.items():
        if txt(el, "faction") == joueur and el.find("skills") is not None and pid not in sv.morts_ids \
                and pid not in sv.jamais_vus:
            if pid in sv.pions_monde and pid not in sv.conteneur:
                continue
            r["colons"][pid] = {"nom": sv.nom_pion(el)[0], "equipement": {
                txt(x, "id"): txt(x, "def") for p in ("equipment/equipment", "apparel/wornApparel")
                for x in el.findall(p + "/innerList/li")}}
    return r


def charger_releves(dossier):
    out = []
    for f in glob.glob(os.path.join(dossier, "releves", "*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as h:
            out.append(json.load(h))
    return sorted(out, key=lambda r: r["ticks"])


def garder(r, dossier):
    d = os.path.join(dossier, "releves")
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f"releve_{r['ticks']:010d}.json.gz")
    with gzip.open(f, "wt", encoding="utf-8") as h:
        json.dump(r, h, ensure_ascii=False, sort_keys=True)


# ------------------------------------------------------------------ comparaison
def comparer(a, b):
    A, B = a["batiments"], b["batiments"]
    d = {k: [] for k in ("disparus", "apparus", "abimes", "repares", "deplaces", "ranges", "remplaces", "partis", "retires", "remis")}
    occupe = {(y["carte"], tuple(y["pos"] or ())): (i, y) for i, y in B.items() if i not in A}
    pris = set()
    for i, x in A.items():
        y = B.get(i)
        if y is None:
            if i in b["ranges"]:
                d["ranges"].append((i, x, b["ranges"][i]))
            elif x["carte"] not in b["cartes"]:
                d["partis"].append((i, x))
            else:
                n = occupe.get((x["carte"], tuple(x["pos"] or ())))
                if n and (n[1]["def"] == x["def"] or "Wall" in x["def"]) and n[0] not in pris:
                    pris.add(n[0])
                    d["remplaces"].append((i, x, n[1]))
                elif x["def"].endswith("Spot"):
                    d["retires"].append((i, x))  # simple marque au sol : rien à détruire
                else:
                    d["disparus"].append((i, x))
            continue
        if (x["carte"], x["pos"]) != (y["carte"], y["pos"]):
            d["deplaces"].append((i, x, y))
        if x["pv"] is not None and y["pv"] is not None and x["pv"] != y["pv"]:
            d["abimes" if y["pv"] < x["pv"] else "repares"].append((i, x, y))
    d["remis"] = [(i, y) for i, y in B.items() if i not in A and i in a["ranges"]]
    d["apparus"] = [(i, y) for i, y in B.items() if i not in A and i not in pris and i not in a["ranges"]]
    # stocks et colons
    d["stocks"] = {}
    for c in sorted(set(a["stocks"]) & set(b["stocks"])):
        diff = {k: b["stocks"][c].get(k, 0) - a["stocks"][c].get(k, 0)
                for k in set(a["stocks"][c]) | set(b["stocks"][c])}
        d["stocks"][c] = {k: v for k, v in diff.items() if v}
    d["colons"] = []
    for p in sorted(set(a["colons"]) | set(b["colons"])):
        x, y = a["colons"].get(p), b["colons"].get(p)
        if x is None or y is None:
            d["colons"].append((y or x)["nom"] + (" : présent dans le second relevé seulement" if x is None
                                                  else " : absent du second relevé"))
            continue
        gagne = [n for i, n in y["equipement"].items() if i not in x["equipement"]]
        perdu = [n for i, n in x["equipement"].items() if i not in y["equipement"]]
        for i, n in y["equipement"].items():
            for q, z in a["colons"].items():
                if q != p and i in z["equipement"]:
                    d["colons"].append(f"{y['nom']} porte maintenant {n}, qui était à {z['nom']}")
        if gagne or perdu:
            d["colons"].append(f"{y['nom']} : " + " ; ".join(
                t for t in (("équipé de " + ", ".join(gagne)) if gagne else "",
                            ("ne porte plus " + ", ".join(perdu)) if perdu else "") if t))
    return d


def grouper(elements, ecart=4):
    """Regroupe des bâtiments voisins : [(id, bâtiment, ...)] -> liste de groupes."""
    reste, groupes = [e for e in elements if e[1]["pos"]], []
    while reste:
        g = [reste.pop()]
        i = 0
        while i < len(g):
            x = g[i][1]
            proches = [e for e in reste if e[1]["carte"] == x["carte"]
                       and max(abs(e[1]["pos"][0] - x["pos"][0]), abs(e[1]["pos"][1] - x["pos"][1])) <= ecart]
            for e in proches:
                reste.remove(e)
            g += proches
            i += 1
        groupes.append(g)
    return sorted(groupes, key=len, reverse=True)


def distance(pos, groupe):
    return min(max(abs(pos[0] - e[1]["pos"][0]), abs(pos[1] - e[1]["pos"][1])) for e in groupe)


# ------------------------------------------------------------------ chronique
def lire_evenements(dossier):
    f = os.path.join(dossier, "chronique.xml")
    if not os.path.exists(f):
        return None, []
    r = parse_xml(f)
    evs = []
    for e in r.findall("evenements/evenement"):
        t = to_int(e.get("tick") or e.get("tickDeduit"))
        if t is None or e.get("doublonProbableDe") or e.get("narratif") == "hors-recit":
            continue
        lieu = [i.text for i in e.findall("info") if i.get("nom") == "position"]
        pos = carte = None
        if lieu:
            n = re.findall(r"-?\d+", lieu[0])
            pos, carte = [int(n[0]), int(n[-2])], n[-1]
        evs.append({"tick": t, "date": e.get("date"), "titre": txt(e, "resume") or txt(e, "titre") or "", "texte": txt(e, "texte") or "",
                    "pos": pos, "carte": carte, "categorie": e.get("categorie"), "type": e.get("type")})
    return r.get("partie"), evs


def suspects(evs, a, b):
    vus, out = set(), []
    for e in evs:
        if a["ticks"] < e["tick"] <= b["ticks"] and e["categorie"] in ("letter", "lettre", "message") \
                and CAUSES.search(e["titre"] + " " + e["texte"]) and "caravane" not in norm(e["titre"]):
            k = (e["titre"], e["date"])
            if k not in vus:
                vus.add(k)
                out.append(e)
    return out


# ------------------------------------------------------------------ rapport
def compte(elements):
    return ", ".join(f"{n} × {T.objet(d)}" + (f" ({T.objet(m)})" if m else "") for (d, m), n in
                     Counter((e[1]["def"], e[1]["mat"]) for e in elements).most_common())


def nomme(x):
    return T.objet(x["def"]) + (f" ({T.objet(x['mat'])})" if x["mat"] else "")


def lieu(groupe):
    xs, zs = [e[1]["pos"][0] for e in groupe], [e[1]["pos"][1] for e in groupe]
    return f"cases ({min(xs)}–{max(xs)}, {min(zs)}–{max(zs)})"


def section(a, b, evs, zone=None):
    cal = Calendrier(b["startAbs"])
    if zone:
        def garde(e):
            return e[1]["pos"] and max(abs(e[1]["pos"][0] - zone[0]), abs(e[1]["pos"][1] - zone[1])) <= zone[2] \
                or len(e) > 2 and e[2].get("pos") and e[2]["pos"] and max(abs(e[2]["pos"][0] - zone[0]), abs(e[2]["pos"][1] - zone[1])) <= zone[2]
    d = comparer(a, b)
    if zone:
        for k in ("disparus", "apparus", "abimes", "repares", "deplaces", "ranges", "remplaces", "partis", "retires", "remis"):
            d[k] = [e for e in d[k] if garde(e)]
    L = [f"## Du {a['date']} au {b['date']}", "", f"`{a['fichier']}` → `{b['fichier']}`", ""]
    nb = len(L)
    sus = suspects(evs, a, b)
    # disparitions et dégâts, rapprochés des événements
    pertes = d["disparus"] + d["abimes"]
    for g in grouper(pertes):
        dis, abi = [e for e in g if len(e) == 2], [e for e in g if len(e) == 3]
        L.append(f"- 🧱 **{a['cartes'].get(g[0][1]['carte'])}, {lieu(g)}**")
        if dis:
            L.append(f"  - Disparus : {compte(dis)}")
        if abi:
            L.append("  - Abîmés : " + ", ".join(f"{T.objet(x['def'])} {x['pv']} → {y['pv']} PV" for _, x, y in abi[:12])
                     + (f" et {len(abi) - 12} autres" if len(abi) > 12 else ""))
        pres = [e for e in sus if e["pos"] and e["carte"] == g[0][1]["carte"] and distance(e["pos"], g) <= RAYON]
        if pres:
            L.append("  - Cause probable (même endroit) : " + " ; ".join(f"{e['titre']} ({e['date']})" for e in pres[:6]))
        elif abi and sus:
            L.append("  - Causes possibles (même période, lieu non prouvé) : "
                     + " ; ".join(f"{e['titre']} ({e['date']})" for e in sus[:6]))
        elif dis:
            L.append("  - Cause inconnue : détruit ou démonté par le joueur")
    if d["remplaces"]:
        L.append("- 🔁 **Remplacés au même endroit** : " + ", ".join(
            f"{n} × {t}" for t, n in Counter(f"{nomme(x)} → {nomme(y)}"
                                             for _, x, y in d["remplaces"]).most_common()))
    if d["partis"]:
        L.append(f"- 🚀 **Sur une carte quittée entre-temps** : {compte(d['partis'])}")
    if d["ranges"]:
        L.append("- 📦 **Démontés et rangés (non détruits)** : " + ", ".join(
            T.objet(x["def"]) + (f" (abîmé : {x['pv']} → {y['pv']} PV)" if None not in (x["pv"], y["pv"]) and y["pv"] < x["pv"] else "")
            for _, x, y in d["ranges"]))
    if d["remis"]:
        L.append(f"- 📤 **Remis en place** : {compte(d['remis'])}")
    if d["retires"]:
        L.append(f"- ✖️ **Emplacements retirés** : {compte(d['retires'])}")
    if d["deplaces"]:
        L.append(f"- ↔️ **Déplacés** : {compte(d['deplaces'])}")
    if d["apparus"]:
        L.append("- 🏗️ **Construits ou installés**")
        for g in grouper(d["apparus"]):
            p = [e[1]["pose"] for e in g if e[1].get("pose") is not None and a["ticks"] < e[1]["pose"] <= b["ticks"]]
            quand = "" if not p else f", le {cal.jour(min(p))}" if cal.jour(min(p)) == cal.jour(max(p)) \
                else f", du {cal.jour(min(p))} au {cal.jour(max(p))}"
            L.append(f"  - {b['cartes'].get(g[0][1]['carte'])}, {lieu(g)}{quand} : {compte(g)}")
    if d["repares"]:
        L.append(f"- 🔧 **Réparés** : {compte(d['repares'])}")
    if not zone:
        for c in d["colons"]:
            L.append(f"- 👤 {re.sub(r'[A-Za-z]+(?:_[A-Za-z0-9]+)+', lambda m: T.objet(m.group(0)), c)}")
        for c, s in d["stocks"].items():
            gros = sorted(s.items(), key=lambda x: (-abs(x[1]), x[0]))[:10]
            if gros:
                L.append(f"- 🎒 **Stocks de {b['cartes'].get(c)}** : " + ", ".join(f"{T.objet(k)} {v:+d}" for k, v in gros))
    if len(L) == nb:
        L.append("- Aucun changement relevé" + (" dans cette zone." if zone else "."))
    return "\n".join(L) + "\n"


ENTETE = """Chaque section compare deux sauvegardes qui se suivent. Les causes sont des **rapprochements** avec la chronique, \
pas des certitudes : une sauvegarde ne dit pas pourquoi un objet a disparu. Un nom d'objet sans traduction connue reste le nom interne du jeu.

Légende : 🧱 pertes et dégâts · 🔁 remplacé · 🚀 carte quittée · 📦 rangé · 📤 remis en place · ✖️ emplacement retiré · ↔️ déplacé · 🏗️ construit · 🔧 réparé · \
👤 colon · 🎒 stocks (10 plus gros écarts)
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description="Compare les sauvegardes d'une même partie RimWorld.")
    ap.add_argument("sauvegardes", nargs="*")
    ap.add_argument("--out", help="dossier de la chronique")
    ap.add_argument("--lister", action="store_true", help="indiquer la partie de chaque sauvegarde")
    ap.add_argument("--zone", help="X,Z ou X,Z,RAYON")
    ap.add_argument("--evenement", help="texte à chercher dans la chronique, ex. Zzztt")
    a = ap.parse_args(argv)
    if a.lister:
        parties = defaultdict(list)
        for f in a.sauvegardes:
            try:
                sv = Sauvegarde(f)
            except Exception as err:
                print(f"! {os.path.basename(f)} illisible : {err}", file=sys.stderr)
                continue
            parties[sv.partie_id].append((sv.ticks, os.path.basename(f), sv.cal.date(sv.ticks), sv.nom_colonie))
        for pid, l in parties.items():
            l.sort()
            print(f"Partie {pid} — {l[-1][3]}")
            for _, f, d, _ in l:
                print(f"  {d:26} {f}")
        return 0
    if not a.out:
        ap.error("--out est obligatoire")
    T.charger(a.out)
    partie, evs = lire_evenements(a.out)
    releves = charger_releves(a.out)
    partie = partie or (releves[0]["partie"] if releves else None)
    for f in a.sauvegardes:
        sv = Sauvegarde(f)
        partie = partie or sv.partie_id
        if sv.partie_id != partie:
            print(f"! {os.path.basename(f)} ignorée : autre partie ({sv.nom_colonie})", file=sys.stderr)
            continue
        garder(relever(sv, os.path.basename(f)), a.out)
        interactions.enregistrer(sv, os.path.basename(f), a.out)
        del sv
    releves = [r for r in charger_releves(a.out) if r["partie"] == partie]
    if len(releves) < 2:
        print(f"{len(releves)} relevé : il en faut au moins deux pour comparer.")
        return 0 if releves else 2
    paires = list(zip(releves, releves[1:]))
    zone = None
    if a.zone:
        n = [int(x) for x in a.zone.split(",")]
        zone = (n[0], n[1], n[2] if len(n) > 2 else RAYON)
    if a.evenement:
        trouves = [e for e in evs if norm(a.evenement) in norm(e["titre"] + " " + e["texte"])]
        if not trouves:
            print("Aucun événement daté ne correspond dans la chronique.")
            return 1
        for e in trouves:
            print(f"# {e['titre']} — {e['date']}\n{e['texte']}")
            z = zone or (e["pos"][0], e["pos"][1], RAYON) if e["pos"] else zone
            p = [(x, y) for x, y in paires if x["ticks"] < e["tick"] <= y["ticks"]]
            print(f"Lieu : {tuple(e['pos'])}, carte {e['carte']}" if e["pos"] else "Lieu inconnu")
            print("Autour de cette heure :")
            for o in evs:
                if e["tick"] - 15000 <= o["tick"] <= e["tick"] + 15000 and o["categorie"] not in ("social", "recit", "tale", "combat"):
                    print(f"  {o['date']} : {o['titre'][:120]}")
            print("\n" + (section(*p[0], evs, z) if p else "Aucune sauvegarde avant et après cet événement : pas de comparaison possible."))
        return 0
    if zone:
        for x, y in paires:
            print(section(x, y, evs, zone))
        return 0
    corps = [f"# Modifications — {releves[-1]['colonie']}\n",
             f"Partie `{partie}` · {len(releves)} relevés, du {releves[0]['date']} au {releves[-1]['date']}\n", ENTETE]
    corps.append("## Résumé\n\n| Période | Disparus ou abîmés | Construits | Déplacés ou rangés |\n|---|---|---|---|")
    for x, y in paires:
        d = comparer(x, y)
        corps[-1] += (f"\n| {x['date']} → {y['date']} | {len(d['disparus']) + len(d['abimes'])} | {len(d['apparus'])} "
                      f"| {len(d['deplaces']) + len(d['ranges'])} |")
    corps.append("\n# Détail\n")
    corps += [section(x, y, evs) for x, y in paires]
    with open(os.path.join(a.out, "modifications.md"), "w", encoding="utf-8") as f:
        f.write(re.sub(r"\b(Aprimay|Jugust|Septober|Decembary)\b", lambda m: T.QUADRUMS[m.group(1)], "\n".join(corps)))
    print(f"{len(releves)} relevés, {len(paires)} comparaisons écrites dans modifications.md")
    for r in releves:
        print(f"  {r['date']:26} {len(r['batiments']):4} bâtiments  {r['fichier']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
