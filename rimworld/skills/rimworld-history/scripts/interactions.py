#!/usr/bin/env python3
"""interactions.py — registre cumulatif des interactions sociales d'une partie RimWorld.

Le jeu ne garde que les 150 dernières interactions. Ce module ajoute celles de chaque sauvegarde lue
à DOSSIER/interactions.csv, sans doublon et sans jamais rien retirer. Il est appelé tout seul par
rimworld_history.py et comparer_cartes.py ; il peut aussi être lancé seul :

  interactions.py S1.rws [S2.rws ...] --out DOSSIER          enregistrer
  interactions.py --out DOSSIER --pion Cyboot [--avec Megumi] afficher les interactions de quelqu'un
  interactions.py --out DOSSIER --couverture                  périodes connues et trous
"""
import argparse, csv, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rimworld_history as R  # noqa: E402

LIMITE_JEU = 150
COLONNES = ["date", "type", "de", "faction_de", "a", "faction_a", "texte", "type_interne",
            "id_de", "id_a", "log", "tick", "partie", "vu_dans"]
TYPES = {"Chitchat": "bavardage", "Conversation": "début de conversation", "EndConversation": "conversation",
         "DeepTalk": "discussion profonde", "KindWords": "mots gentils", "Slight": "affront", "Insult": "insulte",
         "RR_ScienceTalk": "discussion scientifique", "VSIE_Teaching": "enseignement", "Nuzzle": "câlin d'un animal",
         "AnimalChat": "parle à un animal", "SnapOut_CalmDownInteraction": "tentative d'apaisement",
         "InhumanRambling": "propos inhumains", "RomanceAttempt": "tentative de séduction",
         "VRE_FlirtingAttempt": "flirt", "MarriageProposal": "demande en mariage", "Breakup": "rupture",
         "ReduceWill": "affaiblit la volonté d'un prisonnier", "EnslaveAttempt": "tentative d'asservissement",
         "RecruitAttempt": "tentative de recrutement", "ConvertIdeoAttempt": "tentative de conversion", "BuildRapport": "gagne la confiance d'un prisonnier"}


def _cle(l):
    # le numéro de log peut resservir si une ancienne partie est rechargée : le tick les départage
    return l["log"], str(l["tick"]), l["id_de"]


def lire(dossier):
    f = os.path.join(dossier, "interactions.csv")
    if not os.path.exists(f):
        return {}
    with open(f, encoding="utf-8-sig", newline="") as h:
        return {_cle(l): l for l in csv.DictReader(h, delimiter=";")}


def _couverture(dossier):
    f = os.path.join(dossier, "releves", "couverture-sociale.json")
    if os.path.exists(f):
        with open(f, encoding="utf-8") as h:
            return json.load(h)
    return {"periodes": []}


def _depuis_sauvegarde(sv, nom):
    def qui(pid):
        el = sv.pions.get(pid)
        if el is None:
            return pid or "", ""
        fac = R.txt(sv.factions.get(R.txt(el, "faction")), "name") or ""
        if R.txt(el, "faction") == sv.joueur_id:
            fac = "colonie"
        return sv.nom_pion(el)[0] or f"{R.txt(el, 'def')} sans nom", fac
    lignes, ticks = [], []
    entrees = sv.g.findall("playLog/entries/li")
    for e in entrees:
        t = R.to_int(R.txt(e, "ticksAbs"))
        t = None if t is None else t - sv.start_abs
        a, b = R.strip_thing(R.txt(e, "initiator")), R.strip_thing(R.txt(e, "recipient"))
        idef = R.txt(e, "intDef") or (e.get("Class") or "").split(".")[-1]
        texte = next((c.text for c in e if c.tag.startswith("rulesInit") and c.text), None)
        (na, fa), (nb, fb) = qui(a), qui(b)
        if t is not None:
            ticks.append(t)
        lignes.append({"date": sv.cal.date(t) or "", "type": TYPES.get(idef, idef), "de": na, "faction_de": fa,
                       "a": nb, "faction_a": fb, "texte": R.nettoie(texte) or "", "type_interne": idef,
                       "id_de": a or "", "id_a": b or "", "log": R.txt(e, "logID") or "0",  # absent = 0
                       "tick": "" if t is None else str(t), "partie": sv.partie_id, "vu_dans": nom})
    # journal plein : on ne sait rien d'avant sa plus vieille entrée ; sinon il remonte au début
    debut = min(ticks) if ticks and len(entrees) >= LIMITE_JEU else 0
    return lignes, [debut, sv.ticks]


def _depuis_chronique(dossier):
    """Reprend les interactions d'une chronique écrite avant la 0.1.4."""
    f = os.path.join(dossier, "chronique.xml")
    if not os.path.exists(f):
        return []
    r = R.parse_xml(f)
    fac = {p.get("id"): p.get("factionNom") or "" for p in r.findall("annuaire/pion")}
    out = []
    for ev in r.findall("evenements/evenement"):
        for e in ev.findall("sources/source") or [ev]:
            if e.get("source") != "jeu-social":
                continue
            p = [(x.get("id"), x.text) for x in e.findall("pions/pion")] + [("", ""), ("", "")]
            f1, f2 = ("colonie" if fac.get(i) and fac.get(i) == r.get("colonie") else fac.get(i, "") for i in (p[0][0], p[1][0]))
            out.append({"date": e.get("date") or "", "type": TYPES.get(e.get("type"), e.get("type")), "de": p[0][1],
                        "faction_de": f1, "a": p[1][1], "faction_a": f2, "texte": R.txt(e, "texte") or "",
                        "type_interne": e.get("type") or "", "id_de": p[0][0], "id_a": p[1][0],
                        "log": e.get("logID") if e.get("logID") not in (None, "", "None") else "0", "tick": e.get("tick") or "", "partie": r.get("partie"),
                        "vu_dans": "chronique"})
    return out


def enregistrer(sv, nom, dossier):
    """Ajoute les interactions d'une sauvegarde. Retourne (nouvelles, total)."""
    os.makedirs(os.path.join(dossier, "releves"), exist_ok=True)
    tout = lire(dossier)
    if any(l["partie"] != sv.partie_id for l in tout.values()):
        raise ValueError("interactions.csv appartient à une autre partie")
    if not tout:
        for l in _depuis_chronique(dossier):
            if l["partie"] == sv.partie_id:
                tout[_cle(l)] = l
    lignes, periode = _depuis_sauvegarde(sv, nom)
    nouv = 0
    for l in lignes:
        vieux = tout.get(_cle(l))
        if vieux is None:
            tout[_cle(l)] = l
            nouv += 1
        elif not vieux["texte"] and l["texte"]:
            vieux["texte"] = l["texte"]
    f = os.path.join(dossier, "interactions.csv")
    with open(f + ".tmp", "w", encoding="utf-8-sig", newline="") as h:  # BOM et « ; » : s'ouvre dans Excel
        w = csv.DictWriter(h, COLONNES, delimiter=";")
        w.writeheader()
        w.writerows(sorted(tout.values(), key=lambda l: (int(l["tick"] or -1), int(l["log"]))))
    os.replace(f + ".tmp", f)
    c = _couverture(dossier)
    c["startAbs"] = sv.start_abs
    if periode not in c["periodes"]:
        c["periodes"] = sorted(c["periodes"] + [periode])
    with open(os.path.join(dossier, "releves", "couverture-sociale.json"), "w", encoding="utf-8") as h:
        json.dump(c, h)
    return nouv, len(tout)


def trous(dossier):
    """Périodes de la partie dont le journal social est perdu : [(début, fin)] en ticks, et part couverte."""
    p = sorted(_couverture(dossier)["periodes"])
    fin, out = 0, []
    for a, b in p:
        if a > fin:
            out.append((fin, a))
        fin = max(fin, b)
    return out, (1 - sum(b - a for a, b in out) / fin if fin else 0)


def texte_couverture(dossier):
    t, part = trous(dossier)
    cal = R.Calendrier(_couverture(dossier).get("startAbs") or 0)
    L = [f"  interactions sociales : {len(lire(dossier))} enregistrées, {part:.0%} de la partie couverte"]
    L += [f"    trou : {cal.date(a)} → {cal.date(b)} (environ {max(1, round((b - a) / 2500))} h)" for a, b in t]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Registre des interactions sociales.")
    ap.add_argument("sauvegardes", nargs="*")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pion")
    ap.add_argument("--avec")
    ap.add_argument("--couverture", action="store_true")
    a = ap.parse_args(argv)
    for f in a.sauvegardes:
        try:
            n, t = enregistrer(R.Sauvegarde(f), os.path.basename(f), a.out)
            print(f"{os.path.basename(f)} : {n} nouvelle(s), {t} au total")
        except ValueError as err:
            print(f"! {os.path.basename(f)} ignorée : {err}", file=sys.stderr)
    if a.pion:
        def est(l, c, n):
            return n.lower() == l[c].lower() or n == l["id_" + c]
        for l in lire(a.out).values():
            if (est(l, "de", a.pion) and (not a.avec or est(l, "a", a.avec))) or \
                    (est(l, "a", a.pion) and (not a.avec or est(l, "de", a.avec))):
                print(f"{l['date']} : {l['de']} → {l['a'] or '—'}, {l['type']}" + (f" : {l['texte']}" if l["texte"] else ""))
    if a.couverture or a.sauvegardes:
        print(texte_couverture(a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
