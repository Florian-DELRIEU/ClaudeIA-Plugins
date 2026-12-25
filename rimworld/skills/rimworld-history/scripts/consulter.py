#!/usr/bin/env python3
"""consulter.py — sort seulement la partie voulue d'une chronique (un jour, un colon, un type de fait).

  consulter.py DOSSIER --jour "9 juilloût 5500" [--presents]
  consulter.py DOSSIER --de "1 juilloût 5500" --a "9 juilloût 5500" --pion Megumi
  consulter.py DOSSIER --nature mort --importance 3
  --tout     : inclure les faits masqués des fichiers lisibles
  --presents : ajouter humeur, santé et position des personnages cités (dernière fiche connue à cette date)
"""
import argparse, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vues as V  # noqa: E402

QUADRUMS = {**{q.lower(): i for i, q in enumerate(V.R.QUADRUMS)},
            **{V.T.QUADRUMS[q].lower(): i for i, q in enumerate(V.R.QUADRUMS)}}


def jour_num(texte):
    m = V.DATE_RE.match((texte or "").strip())
    if not m or m.group(2).lower() not in QUADRUMS:
        return None
    return int(m.group(3)) * 60 + QUADRUMS[m.group(2).lower()] * 15 + int(m.group(1))


def presents(P, faits):
    ids, fin = [], max((f.tick or 0 for f in faits), default=0)
    for f in faits:
        ids += [p for p, _ in f.pions if p not in ids and P.role(p) in V.LIES]
    L = []
    for pid in ids:
        fiche = P.fiches.get(pid)
        if fiche is None:
            continue
        avant = [e for e in fiche.findall("etats/etat")
                 if e.get("source") == "rimlore" and (V.R.to_int(e.get("tick")) or 0) <= fin + V.R.TICKS_JOUR]
        if not avant:
            L.append(f"- {P.nom(pid)} : pas de fiche à cette date")
            continue
        e, d = avant[-1], avant[-1].find("donnees")
        bouts = []
        if d.findtext("mood") not in (None, "0"):  # 0 : humeur non relevée (personnage absent)
            bouts.append(f"humeur {float(d.findtext('mood')):.0%}")
        if d.findtext("location") not in (None, "Unknown"):
            bouts.append(f"lieu : {d.findtext('location')}")
        soins = [] if pid.startswith("CreepJoiner") else [x.text for x in d.findall("hediffs/li")]
        if soins:
            bouts.append("santé : " + ", ".join(soins))
        L.append(f"- {P.nom(pid)} (fiche du {V.date_fr(e.get('date'))}) : " + " ; ".join(bouts))
    return L


def main(argv=None):
    ap = argparse.ArgumentParser(description="Consulter une partie d'une chronique.")
    ap.add_argument("dossier")
    ap.add_argument("--jour")
    ap.add_argument("--de")
    ap.add_argument("--a")
    ap.add_argument("--pion", action="append", default=[])
    ap.add_argument("--nature", choices=sorted(V.NATURES))
    ap.add_argument("--importance", type=int, choices=(1, 2, 3), default=1)
    ap.add_argument("--tout", action="store_true")
    ap.add_argument("--presents", action="store_true")
    a = ap.parse_args(argv)
    bornes = {}
    for nom, v in (("de", a.jour or a.de), ("a", a.jour or a.a)):
        if v:
            bornes[nom] = jour_num(v)
            if bornes[nom] is None:
                ap.error(f"date non comprise : {v} (exemple : « 9 juilloût 5500 »)")
    V.T.charger(a.dossier)
    P, faits = V.analyser(V.R.lire_chronique(a.dossier))
    voulus = {n.lower() for n in a.pion}
    ids = {pid for pid in set(P.annuaire) | set(P.fiches) if pid.lower() in voulus or P.nom(pid).lower() in voulus}
    if a.pion and not ids:
        print("Aucun personnage de ce nom.")
        return 1
    out = []
    for f in faits:
        j = jour_num(f.date)
        if (f.masque and not a.tout) or f.importance < a.importance or (a.nature and f.nature != a.nature):
            continue
        if bornes and (j is None or j < bornes.get("de", j) or j > bornes.get("a", j)):
            continue
        if ids and not any(p in ids for p, _ in f.pions):
            continue
        out.append(f)
    jour = None
    for f in out:
        j = V.date_fr(f.date.split(",")[0]) or "date inconnue"
        if j != jour:
            print(f"\n## {j}")
            jour = j
        print(V.ligne(f) + (f"  [masqué : {f.masque}]" if f.masque else ""))
    print(f"\n{len(out)} fait(s).")
    if a.presents and out:
        print("\n## Personnages de la colonie cités\n" + "\n".join(presents(P, out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
