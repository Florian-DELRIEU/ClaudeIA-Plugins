"""Comparaison à l'étalon (critère M1) : fiches du moteur côte à côte avec les notes d'une carte de référence.

Décision D10 : pendant un test, les notes ne sont jamais une donnée d'entrée. Ce module ne fait que les **lire**
(via `etalon.py`) et les mettre en regard des fiches de `moteur/etats/`, pour que Florian juge si
les fiches sont au moins aussi riches et cohérentes que les notes.

Trois mesures par État :
- **richesse** : nombre d'éléments par rubrique (lois, groupes, atouts, relations…) et nombre de mots ;
- **concordance avec la carte** : les chiffres que les deux tirent de la carte (population, rangs,
  effectifs, finances, statut) doivent être égaux, à l'arrondi de la note près ;
- **cohérence interne** de la fiche : poids de la scène = 100, un groupe au pouvoir, guerres de la
  diplomatie = guerres de la note.

Les choix inventés (régime, lois, groupes) ne sont pas notés : ils sont seulement montrés côte à côte.
"""
from __future__ import annotations

import datetime as _dt
from pathlib import Path

from . import chemins, etalon, io

#: Rubriques comptées des deux côtés : nom affiché → fonction (fiche) → liste ou None.
RUBRIQUES = {
    "Lois": lambda f: _chemin(f, "politique", "lois"),
    "Groupes de la scène": lambda f: _chemin(f, "scene", "groupes"),
    "Atouts": lambda f: _chemin(f, "synthese", "atouts"),
    "Fragilités": lambda f: _chemin(f, "synthese", "fragilites"),
    "Secteurs économiques": lambda f: _chemin(f, "economie", "secteurs"),
    "Postes de dépenses": lambda f: _chemin(f, "finances", "depenses"),
    "Cultures": lambda f: _chemin(f, "societe", "cultures"),
    "Religions": lambda f: _chemin(f, "societe", "religions"),
}

#: Rubriques propres au moteur (absentes du modèle de note) : comptées comme un apport.
APPORTS = {
    "Strates sociales": lambda f: _chemin(f, "societe", "strates"),
    "Culture (arts, sciences, traditions, rayonnement)": lambda f: [
        k for k in ("arts", "sciences", "traditions", "rayonnement") if _chemin(f, "culture", k)] or None,
    "Doctrine militaire": lambda f: [1] if _chemin(f, "militaire", "doctrine") else None,
    "Personnages": lambda f: _chemin(f, "personnages", "fiches"),
}

#: Chiffres tirés de la carte des deux côtés : (libellé, chemin, tolérance relative, tolérance absolue).
CHIFFRES = [
    ("Capitale", ("identite", "capitale", "nom"), None, None),
    ("Population", ("identite", "population", "totale"), 0.03, 0),
    ("Villes", ("identite", "villes"), 0, 0),
    ("Catégorie de puissance", ("synthese", "puissance", "categorie"), None, None),
    ("Rang de puissance", ("synthese", "puissance", "rang"), 0, 0),
    ("Statut", ("synthese", "statut"), None, None),
    ("Recettes", ("finances", "recettes"), 0, 0.1),
    ("Rang des recettes", ("finances", "rangRecettes"), 0, 0),
    ("Solde", ("finances", "solde"), 0, 0.1),
    ("Rang du solde", ("finances", "rangSolde"), 0, 0),
    ("Corruption (%)", ("finances", "corruptionPct"), 0, 1),
    ("Effectif militaire", ("forces", "effectif"), 0, 0),
    ("Rang militaire", ("forces", "rang"), 0, 0),
    ("Régiments", ("forces", "regiments"), 0, 0),
    ("Formations navales", ("forces", "formationsNavales"), 0, 0),
    ("Part de l'armée dans les dépenses", ("forces", "partDepenses"), 0, 0.006),
]

STATUTS_LISIBLES = {"en-guerre": "En guerre", "paix": "En paix", "vassal": "Vassal", "protectorat": "Protectorat"}


def _chemin(f: dict, *cles):
    for c in cles:
        if not isinstance(f, dict) or c not in f:
            return None
        f = f[c]
    return f


def _nb(valeur) -> int:
    return len(valeur) if isinstance(valeur, (list, dict)) else (1 if valeur else 0)


def mots(objet, ignorer=("meta", "format", "id", "etat", "statutFMG", "lien", "source", "regimeId",
                         "recrutementId", "position", "type")) -> int:
    """Nombre de mots des textes d'un objet JSON (méta-données et identifiants exclus)."""
    if isinstance(objet, str):
        return len(objet.split())
    if isinstance(objet, list):
        return sum(mots(x, ignorer) for x in objet)
    if isinstance(objet, dict):
        return sum(mots(v, ignorer) for k, v in objet.items() if k not in ignorer)
    return 0


def _egal(a, b, rel, abs_) -> bool:
    if a is None or b is None:
        return True   # rien à comparer
    if rel is None:
        return str(a).strip().lower() == str(b).strip().lower()
    try:
        a, b = float(a), float(b)
    except (TypeError, ValueError):
        return False
    return abs(a - b) <= max(abs_ or 0, rel * max(abs(a), abs(b)))


def _guerres_note(fiche_note: dict) -> set[str]:
    noms = set()
    for ligne in _chemin(fiche_note, "diplomatie", "lignes") or []:
        if "guerre" in (ligne.get("relation") or "").lower():
            noms.update(ligne.get("etats") or [])
    return noms


def _guerres_moteur(fiche: dict) -> set[str]:
    return {r.get("nom") for r in _chemin(fiche, "diplomatie", "relations") or []
            if "guerre" in (r.get("relation") or "").lower() or r.get("statutFMG") == "Enemy"}


def _relations_note(fiche_note: dict) -> int:
    return sum(len(l.get("etats") or []) for l in _chemin(fiche_note, "diplomatie", "lignes") or [])


def comparer_etat(fiche: dict | None, note: dict) -> dict:
    """Compare la fiche du moteur d'un État à sa note (résultat de `etalon.lire_note`)."""
    fn = note.get("fiche") or {}
    r = {"id": note["id"], "nom": note["nom"], "fiche": fiche is not None, "aUneNote": note.get("aUneNote", False)}
    if fiche is None:
        return r
    rubriques = {}
    for nom, f in RUBRIQUES.items():
        rubriques[nom] = (_nb(f(fiche)), _nb(f(fn)))
    rubriques["Relations diplomatiques (États)"] = (_nb(_chemin(fiche, "diplomatie", "relations")), _relations_note(fn))
    apports = {nom: _nb(f(fiche)) for nom, f in APPORTS.items()}
    absents = []
    if _nb(_chemin(fn, "evenements", "liste")) and not _chemin(fiche, "evenements"):
        absents.append(f"Événements en cours ({_nb(_chemin(fn, 'evenements', 'liste'))}) : hors périmètre du moteur "
                       "(photo à un instant t, les événements restent dans les notes)")
    mots_moteur = mots({k: v for k, v in fiche.items() if k not in ("format", "id", "nom", "generation")})
    mots_note = mots(fn) + mots(note.get("textes") or {})

    ecarts = []
    for libelle, chemin_, rel, abs_ in CHIFFRES:
        a, b = _chemin(fiche, *chemin_), _chemin(fn, *chemin_)
        if a is not None and b is not None and not _egal(a, b, rel, abs_):
            ecarts.append((libelle, a, b))
    compares = sum(1 for _, c, *_ in CHIFFRES if _chemin(fiche, *c) is not None and _chemin(fn, *c) is not None)

    coherence = []
    groupes = _chemin(fiche, "scene", "groupes") or []
    if groupes:
        total = sum(g.get("poids") or 0 for g in groupes)
        if abs(total - 100) > 5:      # tolérance maximale de V05 : « environ 100 »
            coherence.append(f"poids de la scène = {total} (attendu environ 100)")
        if not any(g.get("position") == "pouvoir" for g in groupes):
            coherence.append("aucun groupe au pouvoir")
    gm, gn = _guerres_moteur(fiche), _guerres_note(fn)
    if gn and gm != gn:
        manque, en_trop = sorted(gn - gm), sorted(gm - gn)
        if manque:
            coherence.append("guerres de la note absentes de la fiche : " + ", ".join(manque))
        if en_trop:
            coherence.append("guerres de la fiche absentes de la note : " + ", ".join(en_trop))

    en_retrait = [nom for nom, (m, n) in rubriques.items() if m < n]
    elements = (sum(m for m, _ in rubriques.values()) + sum(apports.values()), sum(n for _, n in rubriques.values()))
    r.update({
        "rubriques": rubriques, "apports": apports, "absents": absents,
        "mots": (mots_moteur, mots_note), "ecarts": ecarts, "chiffresCompares": compares,
        "coherence": coherence, "enRetrait": en_retrait, "elements": elements,
        "auMoinsAussiRiche": not en_retrait and mots_moteur >= mots_note,
    })
    return r


def comparer(moteur: chemins.Moteur, carte) -> dict:
    """Compare toutes les fiches d'un dossier moteur/ aux notes de la carte de référence."""
    donnees = etalon.lire_carte(carte)
    resultats = []
    for note in donnees["etats"]:
        chemin = moteur.trouver_etat(note["id"])
        fiche = io.lire_json(chemin) if chemin else None
        r = comparer_etat(fiche, note)
        r["_fiche"], r["_note"] = fiche, note
        resultats.append(r)
    return {"carte": Path(carte.chemin).name, "moteur": str(moteur.dossier), "etats": resultats,
            "bilanEtalon": donnees["bilan"]}


# --- Rapport Markdown ------------------------------------------------------------------------------

def _c(v) -> str:
    if v is None or v == "" or v == []:
        return "—"
    if isinstance(v, float):
        v = f"{v:.2f}".rstrip("0").rstrip(".")
    return str(v).replace("|", "/").replace("\n", " ")


def _profils(moteur: chemins.Moteur) -> str:
    index = io.lire_json(moteur.index) if moteur.index.is_file() else {}
    return " + ".join(index.get("profils") or []) or "?"


def _groupes(f: dict) -> list[str]:
    return [f"{g.get('nom')} ({g.get('poids')} %, {g.get('libellePosition') or g.get('position')}, {g.get('tendance')})"
            for g in _chemin(f, "scene", "groupes") or []]


def _lois(f: dict) -> list[str]:
    return [f"{l.get('domaine')} : {l.get('regime')}" for l in _chemin(f, "politique", "lois") or []]


def _cote_a_cote(lignes: list[tuple[str, object, object]]) -> list[str]:
    sortie = ["| | Fiche du moteur | Note d'Aganland |", "|---|---|---|"]
    for libelle, a, b in lignes:
        sortie.append(f"| {libelle} | {_c(a)} | {_c(b)} |")
    return sortie


def _listes(titre: str, a: list[str], b: list[str]) -> list[str]:
    n = max(len(a), len(b))
    if not n:
        return []
    sortie = [f"**{titre}**", "", "| Fiche du moteur | Note d'Aganland |", "|---|---|"]
    for i in range(n):
        sortie.append(f"| {_c(a[i] if i < len(a) else '')} | {_c(b[i] if i < len(b) else '')} |")
    return sortie + [""]


def rapport(resultat: dict, date: _dt.date | None = None) -> str:
    date = date or _dt.date.today()
    etats = resultat["etats"]
    avec = [r for r in etats if r["fiche"]]
    riches = sum(1 for r in avec if r["auMoinsAussiRiche"])
    plus_elements = sum(1 for r in avec if r["elements"][0] >= r["elements"][1])
    plus_mots = sum(1 for r in avec if r["mots"][0] >= r["mots"][1])
    retraits = {}
    for r in avec:
        for nom in r["enRetrait"]:
            retraits[nom] = retraits.get(nom, 0) + 1
    sans_ecart = sum(1 for r in avec if not r["ecarts"])
    coherents = sum(1 for r in avec if not r["coherence"])
    mm = sum(r["mots"][0] for r in avec)
    mn = sum(r["mots"][1] for r in avec)
    moteur = chemins.Moteur(resultat["moteur"])
    L = [
        f"# Comparaison à l'étalon — {resultat['carte']}",
        "",
        f"Date : {date.isoformat()} · Moteur : `{Path(resultat['moteur']).name}/` (profils {_profils(moteur)}) · "
        f"Étalon : {resultat['bilanEtalon']['lues']}/{resultat['bilanEtalon']['notes']} notes lues. "
        "Les notes ne servent que de point de comparaison (décision D10) : rien n'en est repris.",
        "",
        "## Bilan (critère M1)",
        "",
        f"- **Fiches comparées** : {len(avec)}/{len(etats)} États.",
        f"- **Plus d'éléments que la note** (rubriques communes + apports du moteur) : {plus_elements}/{len(avec)}.",
        f"- **Plus de mots que la note** : {plus_mots}/{len(avec)}.",
        f"- **Au moins autant dans chaque rubrique commune et en mots** : {riches}/{len(avec)}.",
        "- **Rubriques où la fiche a moins d'éléments que la note** (nombre d'États) : "
        + (", ".join(f"{nom} {n}" for nom, n in sorted(retraits.items(), key=lambda kv: -kv[1])) or "aucune") + ".",
        f"- **Chiffres de la carte identiques à la note** : {sans_ecart}/{len(avec)} fiches sans écart "
        "(tolérance : arrondi de la note).",
        f"- **Cohérence interne** : {coherents}/{len(avec)} fiches sans remarque (scène = 100 %, un groupe au pouvoir, "
        "mêmes guerres que la note).",
        f"- **Volume de texte** : {mm} mots dans les fiches contre {mn} dans les notes "
        f"({(mm / mn * 100 if mn else 0):.0f} %).",
        "- Les choix inventés (régime, lois, groupes, personnages) ne sont pas notés : ils sont montrés côte à côte "
        "pour que Florian juge leur crédibilité.",
        "",
        "## Vue d'ensemble",
        "",
        "Colonnes « m/n » = fiche du moteur / note. Mots = tout le texte de la fiche et de la note.",
        "",
        "| État | Régime (moteur) | Régime (note) | Lois | Groupes | Atouts + fragilités | Relations | Mots | "
        "Éléments | Apports du moteur | Écarts de chiffres | Cohérence | Rubriques en retrait |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in etats:
        if not r["fiche"]:
            L.append(f"| {r['id']} {r['nom']} | pas de fiche | | | | | | | | | | | |")
            continue
        f, fn = r["_fiche"], r["_note"]["fiche"]
        ru = r["rubriques"]
        af = (ru["Atouts"][0] + ru["Fragilités"][0], ru["Atouts"][1] + ru["Fragilités"][1])
        apports = sum(1 for v in r["apports"].values() if v)
        L.append(
            f"| {r['id']} {r['nom']} | {_c(_chemin(f, 'politique', 'regime'))} | {_c(_chemin(fn, 'politique', 'regime'))} "
            f"| {ru['Lois'][0]}/{ru['Lois'][1]} | {ru['Groupes de la scène'][0]}/{ru['Groupes de la scène'][1]} "
            f"| {af[0]}/{af[1]} | {ru['Relations diplomatiques (États)'][0]}/{ru['Relations diplomatiques (États)'][1]} "
            f"| {r['mots'][0]}/{r['mots'][1]} | {r['elements'][0]}/{r['elements'][1]} | {apports}/{len(APPORTS)} "
            f"| {len(r['ecarts']) or '0'} | {'ok' if not r['coherence'] else len(r['coherence'])} "
            f"| {', '.join(r['enRetrait']) or '—'} |")
    L += ["", "## Détail par État", ""]
    for r in etats:
        L.append(f"### {r['id']} — {r['nom']}")
        L.append("")
        if not r["fiche"]:
            L += ["Pas de fiche dans ce dossier moteur/.", ""]
            continue
        f, note = r["_fiche"], r["_note"]
        fn = note["fiche"]
        L += _cote_a_cote([
            ("Régime", _chemin(f, "politique", "regime"), _chemin(fn, "politique", "regime")),
            ("Souverain", _chemin(f, "politique", "souverain"), _chemin(fn, "politique", "souverain")),
            ("Gouvernement", _chemin(f, "politique", "gouvernement"), _chemin(fn, "politique", "gouvernement")),
            ("Législatif", _chemin(f, "politique", "legislatif", "organe"), _chemin(fn, "politique", "legislatif", "organe")),
            ("Puissance", f"{_chemin(f, 'synthese', 'puissance', 'categorie')} n° {_chemin(f, 'synthese', 'puissance', 'rang')}",
             f"{_chemin(fn, 'synthese', 'puissance', 'categorie')} n° {_chemin(fn, 'synthese', 'puissance', 'rang')}"),
            ("Statut", STATUTS_LISIBLES.get(_chemin(f, "synthese", "statut"), _chemin(f, "synthese", "statut")),
             _chemin(fn, "synthese", "statutTexte") or _chemin(fn, "synthese", "statut")),
            ("Économie", _chemin(f, "economie", "orientation"), _chemin(fn, "economie", "orientation")),
            ("Recrutement", _chemin(f, "militaire", "recrutement"), _chemin(fn, "militaire", "recrutement")),
            ("Climat", f"{_chemin(f, 'synthese', 'climat', 'humeur')} : {_chemin(f, 'synthese', 'climat', 'cause')}",
             f"{_chemin(fn, 'synthese', 'climat', 'humeur')} : {_chemin(fn, 'synthese', 'climat', 'cause')}"),
        ])
        L.append("")
        L += _listes("Lois", _lois(f), _lois(fn))
        L += _listes("Scène politique", _groupes(f), _groupes(fn))
        L += _listes("Atouts", _chemin(f, "synthese", "atouts") or [], _chemin(fn, "synthese", "atouts") or [])
        L += _listes("Fragilités", _chemin(f, "synthese", "fragilites") or [], _chemin(fn, "synthese", "fragilites") or [])
        comptes = ", ".join(f"{nom} {m}/{n}" for nom, (m, n) in r["rubriques"].items())
        L.append(f"- **Éléments (moteur/note)** : {comptes} ; mots {r['mots'][0]}/{r['mots'][1]}.")
        apports = [f"{nom} ({v})" for nom, v in r["apports"].items() if v]
        L.append(f"- **Apports du moteur absents du modèle de note** : {', '.join(apports) or 'aucun'}.")
        for a in r["absents"]:
            L.append(f"- **Dans la note seulement** : {a}.")
        if r["ecarts"]:
            L.append(f"- **Écarts de chiffres** ({len(r['ecarts'])}/{r['chiffresCompares']}) : " + " ; ".join(
                f"{lib} {_c(a)} (moteur) contre {_c(b)} (note)" for lib, a, b in r["ecarts"]) + ".")
        else:
            L.append(f"- **Chiffres de la carte** : {r['chiffresCompares']} comparés, aucun écart.")
        L.append(f"- **Cohérence interne** : {'; '.join(r['coherence']) if r['coherence'] else 'rien à signaler'}.")
        L.append("")
    return "\n".join(L).rstrip() + "\n"
