#!/usr/bin/env python3
"""
jdr-oracle — tirage aléatoire pondéré, agnostique.

L'oracle ne connaît ni les archétypes du Narrateur ni les univers. Il reçoit des tables
de poids et des chemins de listes de mots, et renvoie des tirages bruts. Toute la
signification vit en amont (jdr-basic, jdr-univers).

Sous-commandes :
  tirer       tirage complet depuis un fichier d'entrée JSON (défaut)
  mots        quelques mots seuls, pour une improvisation rapide
  mot         un seul mot (relance d'un emplacement)
  tables-des  tables numérotées pour le mode de secours aux dés
  verifier    contrôle d'une ou plusieurs listes de mots

Format complet : voir CONCEPTION.md à la racine du plugin, §7 et §8.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import random
import re
import sys
import unicodedata
from pathlib import Path

NATURES = ("concret", "dynamique", "abstrait")
ICI = Path(__file__).resolve().parent
LISTE_GENERIQUE = ICI.parent / "assets" / "mots" / "generique.txt"
DOSSIERS_PROJET = ("/mnt/project", "/mnt/project-files", "/mnt/user-data/uploads")


# ──────────────────────────────────────────────────────────────────────────────
# Utilitaires
# ──────────────────────────────────────────────────────────────────────────────

def sans_accents(texte: str) -> str:
    nfkd = unicodedata.normalize("NFKD", texte)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower().strip()


def tirer_pondere(rng: random.Random, poids: dict):
    """Tire une clé selon des poids positifs. Renvoie None si aucun poids > 0."""
    items = [(k, float(v)) for k, v in poids.items() if v is not None and float(v) > 0]
    if not items:
        return None
    total = sum(p for _, p in items)
    seuil = rng.random() * total
    cumul = 0.0
    for cle, p in items:
        cumul += p
        if seuil < cumul:
            return cle
    return items[-1][0]


def valeur_typee(v):
    """'3' -> 3 ; le reste inchangé."""
    if isinstance(v, str) and re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def nouvelle_graine() -> int:
    return int.from_bytes(os.urandom(4), "big") % 1_000_000_000


# ──────────────────────────────────────────────────────────────────────────────
# Listes de mots
# ──────────────────────────────────────────────────────────────────────────────

_CACHE_LISTES: dict[str, dict] = {}


def charger_liste(chemin: str | Path, type_defaut: str = "theme") -> dict:
    """
    Lit une liste au format :
        #! nom: Vaisseau
        #! type: theme
        #! poids: 1
        #! domaines: groupe, lieu
        [concret]
        mot
        [dynamique]
        ...
    Les lignes vides et les lignes commençant par '#' (hors '#!') sont ignorées.
    Un mot hors section est classé 'concret' par défaut.
    """
    chemin = str(Path(chemin).resolve())
    if chemin in _CACHE_LISTES:
        return _CACHE_LISTES[chemin]
    entete: dict[str, str] = {}
    mots: dict[str, list[str]] = {n: [] for n in NATURES}
    vus: dict[str, set] = {n: set() for n in NATURES}
    section = "concret"
    with open(chemin, encoding="utf-8") as f:
        for brut in f:
            ligne = brut.strip()
            if not ligne:
                continue
            if ligne.startswith("#!"):
                if ":" in ligne:
                    cle, val = ligne[2:].split(":", 1)
                    entete[cle.strip().lower()] = val.strip()
                continue
            if ligne.startswith("#"):
                continue
            m = re.fullmatch(r"\[(\w+)\]", ligne)
            if m:
                nom = sans_accents(m.group(1))
                section = nom if nom in NATURES else "concret"
                continue
            cle = ligne.lower()
            if cle not in vus[section]:
                vus[section].add(cle)
                mots[section].append(ligne)
    liste = {
        "id": entete.get("id") or Path(chemin).stem,
        "nom": entete.get("nom", Path(chemin).stem),
        "type": entete.get("type", type_defaut),
        "poids": float(entete.get("poids", 1)),
        "domaines": [d.strip() for d in entete.get("domaines", "").split(",") if d.strip()],
        "chemin": chemin,
        "mots": mots,
    }
    _CACHE_LISTES[chemin] = liste
    return liste


def decouvrir_listes_projet(dossiers=DOSSIERS_PROJET) -> list[dict]:
    """Listes `mots-*.txt` déposées dans le projet de campagne ou en pièce jointe."""
    trouvees = []
    for d in dossiers:
        for chemin in sorted(glob.glob(os.path.join(d, "**", "mots-*.txt"), recursive=True)):
            l = charger_liste(chemin, type_defaut="theme")
            entree = {"id": l["id"], "chemin": l["chemin"], "type": l["type"], "poids": l["poids"]}
            if l["domaines"]:
                entree["si"] = {"domaine": l["domaines"]}
            trouvees.append(entree)
    return trouvees


# ──────────────────────────────────────────────────────────────────────────────
# Seeds
# ──────────────────────────────────────────────────────────────────────────────

_RE_SECTION = re.compile(r"^##\s+([a-z0-9_\-]+)", re.IGNORECASE)
_RE_LIGNE = re.compile(r"^\|\s*([A-Za-z]{1,3}\d{1,3})\s*\|\s*(.+?)\s*\|\s*([^|]+?)\s*\|\s*$")


def charger_seeds(chemin: str | Path) -> dict[str, list[dict]]:
    sections: dict[str, list[dict]] = {}
    courant = None
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            ligne = ligne.rstrip("\n")
            m = _RE_SECTION.match(ligne)
            if m:
                courant = m.group(1).lower()
                sections.setdefault(courant, [])
                continue
            if courant is None:
                continue
            m = _RE_LIGNE.match(ligne)
            if m:
                sections[courant].append({
                    "id": m.group(1),
                    "texte": m.group(2),
                    "categorie_defaut": sans_accents(m.group(3)),
                })
    return sections


# ──────────────────────────────────────────────────────────────────────────────
# Oracle
# ──────────────────────────────────────────────────────────────────────────────

class Oracle:
    def __init__(self, entree: dict, base: Path | None = None):
        self.e = entree
        self.base = base or Path.cwd()
        self.avertissements: list[str] = []
        self.axes: dict = entree.get("axes", {})
        self.ordre = entree.get("ordre_axes") or list(self.axes.keys())
        self.mots_cfg: dict = entree.get("mots", {})
        self.anc_cfg: dict = entree.get("ancrages", {})
        self.seeds_cfg: dict = entree.get("seeds", {})
        self._seeds = None
        self.seeds_utilises: set = set(self.seeds_cfg.get("exclure", []))

    # chemins relatifs au fichier d'entrée
    def _chemin(self, p: str) -> Path:
        q = Path(p)
        return q if q.is_absolute() else (self.base / q)

    # ── cadre ────────────────────────────────────────────────────────────────
    def _tirer_cadre(self, rng, deja: list[dict]) -> dict:
        ev: dict = {}
        diversite = float(self.e.get("diversite_domaine", 1.0))
        for axe in self.ordre:
            table = dict(self.axes.get(axe, {}))
            if axe == "domaine" and diversite < 1.0:
                for d in deja:
                    if d.get("domaine") in table:
                        table[d["domaine"]] = float(table[d["domaine"]]) * diversite
            choix = tirer_pondere(rng, table)
            if choix is None:
                self.avertissements.append(f"axe '{axe}' : aucun poids positif, ignoré")
                continue
            ev[axe] = valeur_typee(choix)
        seuil = self.mots_cfg.get("seuil_majeur", {"axe": "gravite", "min": 4})
        v = ev.get(seuil.get("axe", "gravite"))
        ev["majeur"] = isinstance(v, (int, float)) and v >= seuil.get("min", 4)
        return ev

    # ── ancrage ──────────────────────────────────────────────────────────────
    def _tirer_ancrage(self, rng, ev: dict, deja: set | None = None):
        candidats = self.anc_cfg.get("candidats", [])
        if not candidats:
            return "libre"
        if rng.random() < float(self.anc_cfg.get("part_peripherique", 0.1)):
            return None
        compat = self.anc_cfg.get("compatibilite", {}).get(str(ev.get("domaine")), None)
        pool = [c for c in candidats if compat is None or c.get("type") in compat]
        if not pool:
            pool = candidats
        div = float(self.anc_cfg.get("diversite", 1.0))
        deja = deja or set()
        poids = {i: c.get("poids", 1.0) * (div if c.get("id") in deja else 1.0) for i, c in enumerate(pool)}
        i = tirer_pondere(rng, poids)
        if i is None:
            return None
        c = pool[i]
        return {k: c[k] for k in ("id", "type", "libelle") if k in c}

    # ── mots ─────────────────────────────────────────────────────────────────
    def _listes_pour(self, ev: dict) -> list[dict]:
        entrees = list(self.mots_cfg.get("listes", []))
        for axe, par_valeur in self.mots_cfg.get("listes_conditionnelles", {}).items():
            entrees += par_valeur.get(str(ev.get(axe)), [])
        retenues, vus = [], set()
        for ent in entrees:
            cond = ent.get("si")
            if cond and any(str(ev.get(a)) not in [str(x) for x in vals] for a, vals in cond.items()):
                continue
            chemin = self._chemin(ent["chemin"])
            if not chemin.exists():
                self.avertissements.append(f"liste introuvable : {chemin}")
                continue
            liste = charger_liste(chemin)
            cle = liste["chemin"]
            if cle in vus:
                continue
            vus.add(cle)
            retenues.append({
                "id": ent.get("id", liste["id"]),
                "type": ent.get("type", liste["type"]),
                "poids": float(ent.get("poids", liste["poids"])),
                "liste": liste,
            })
        return retenues

    def tirer_mot(self, rng, listes, nature_emplacement, exclus: set, compte: dict,
                  plafonds: dict, force_type: str | None = None):
        natures = [nature_emplacement] if nature_emplacement in NATURES else list(NATURES)

        def dispo(l):
            return [m for n in natures for m in l["liste"]["mots"][n] if m.lower() not in exclus]

        def candidates(respecter_plafonds: bool):
            res = {}
            for i, l in enumerate(listes):
                if force_type and l["type"] != force_type:
                    continue
                if respecter_plafonds and l["type"] in plafonds and compte.get(l["type"], 0) >= plafonds[l["type"]]:
                    continue
                if dispo(l):
                    res[i] = l["poids"]
            return res

        poids = candidates(True)
        if not poids and force_type:
            force_type = None
            poids = candidates(True)
        if not poids:
            poids = candidates(False)
            if poids:
                self.avertissements.append("plafonds de listes levés faute de mots disponibles")
        i = tirer_pondere(rng, poids)
        if i is None:
            self.avertissements.append(f"aucun mot disponible pour l'emplacement '{nature_emplacement}'")
            return None
        l = listes[i]
        pool = [(n, m) for n in natures for m in l["liste"]["mots"][n] if m.lower() not in exclus]
        nature, mot = pool[rng.randrange(len(pool))]
        return {"mot": mot, "nature": nature, "liste": l["id"], "type": l["type"]}

    def _tirer_mots(self, rng, ev: dict, exclus_lot: set) -> list[dict]:
        listes = self._listes_pour(ev)
        if not listes:
            self.avertissements.append("aucune liste de mots chargée")
            return []
        emplacements = (self.mots_cfg.get("emplacements_majeurs") if ev.get("majeur") else None) \
            or self.mots_cfg.get("emplacements") or ["concret", "dynamique", "joker"]
        plafonds = self.mots_cfg.get("plafonds", {"univers": 1, "genre": 1, "epoque": 1, "theme": 1})
        minimum = self.mots_cfg.get("minimum", {"generique": 1})
        exclus = {m.lower() for m in self.mots_cfg.get("exclure", [])} | exclus_lot
        compte: dict = {}
        resultat = []
        # ordre de remplissage aléatoire : le minimum générique ne tombe pas toujours au même endroit
        ordre = list(range(len(emplacements)))
        rng.shuffle(ordre)
        provisoire: dict[int, dict] = {}
        for rang, idx in enumerate(ordre):
            restant = len(ordre) - rang
            force = None
            for t, mini in minimum.items():
                if compte.get(t, 0) < mini and restant <= mini - compte.get(t, 0):
                    force = t
            mot = self.tirer_mot(rng, listes, emplacements[idx], exclus, compte, plafonds, force)
            if mot is None:
                continue
            exclus.add(mot["mot"].lower())
            compte[mot["type"]] = compte.get(mot["type"], 0) + 1
            provisoire[idx] = mot
        for idx in range(len(emplacements)):
            if idx in provisoire:
                m = provisoire[idx]
                resultat.append({"mot": m["mot"], "emplacement": emplacements[idx],
                                 "nature": m["nature"], "liste": m["liste"]})
        return resultat

    # ── seed ─────────────────────────────────────────────────────────────────
    def _tirer_seed(self, rng, ev: dict):
        chemin = self.seeds_cfg.get("chemin")
        if not chemin or rng.random() >= float(self.seeds_cfg.get("probabilite", 0.25)):
            return None
        if self._seeds is None:
            p = self._chemin(chemin)
            if not p.exists():
                self.avertissements.append(f"fichier de seeds introuvable : {p}")
                self._seeds = {}
            else:
                self._seeds = charger_seeds(p)
        section = self._seeds.get(str(ev.get("domaine", "")).lower(), [])
        section = [s for s in section if s["id"] not in self.seeds_utilises]
        if not section:
            return None
        bonus = float(self.seeds_cfg.get("bonus_categorie", 3))
        cat = sans_accents(str(ev.get("categorie", "")))
        poids = {i: (bonus if s["categorie_defaut"] == cat else 1.0) for i, s in enumerate(section)}
        s = section[tirer_pondere(rng, poids)]
        self.seeds_utilises.add(s["id"])
        return s

    # ── contraintes ──────────────────────────────────────────────────────────
    @staticmethod
    def _satisfait(ev: dict, condition: dict) -> bool:
        for cle, val in condition.items():
            if cle.endswith("_min"):
                v = ev.get(cle[:-4])
                if not isinstance(v, (int, float)) or v < val:
                    return False
            elif cle.endswith("_max"):
                v = ev.get(cle[:-4])
                if not isinstance(v, (int, float)) or v > val:
                    return False
            else:
                if str(ev.get(cle)) not in [str(x) for x in val]:
                    return False
        return True

    def _lot_valide(self, lot: list[dict]) -> bool:
        for c in self.e.get("contraintes_lot", []):
            nb = sum(1 for ev in lot if self._satisfait(ev, c["condition"]))
            if c.get("type") == "au_moins_un" and nb < 1:
                return False
            if c.get("type") == "au_plus" and nb > int(c.get("max", 1)):
                return False
        return True

    # ── tirage complet ───────────────────────────────────────────────────────
    def tirer(self, graine: int | None = None) -> dict:
        graine = graine if graine is not None else self.e.get("graine")
        if graine is None:
            graine = nouvelle_graine()
        rng = random.Random(graine)
        n = int(self.e.get("n", 1))
        cadres: list[dict] = []
        for _ in range(n):
            cadres.append(self._tirer_cadre(rng, cadres))
        essais = 0
        while n and not self._lot_valide(cadres) and essais < 200:
            # retirer un événement au hasard (pas toujours le dernier) et le refaire
            k = rng.randrange(n)
            cadres[k] = self._tirer_cadre(rng, cadres[:k] + cadres[k + 1:])
            essais += 1
        if n and not self._lot_valide(cadres):
            self.avertissements.append("contrainte de lot non satisfaite après 200 essais")
        evenements = []
        exclus_lot: set = set()
        ancres_lot: set = set()
        for i, cadre in enumerate(cadres, 1):
            ev = {"n": i, **cadre}
            ancrage = self._tirer_ancrage(rng, ev, ancres_lot)
            if isinstance(ancrage, dict) and ancrage.get("id"):
                ancres_lot.add(ancrage["id"])
            ev["ancrage"] = ancrage if ancrage != "libre" else {"id": None, "type": "libre",
                                                                 "libelle": "à ancrer librement"}
            ev["mots"] = self._tirer_mots(rng, ev, exclus_lot)
            exclus_lot |= {m["mot"].lower() for m in ev["mots"]}
            ev["seed"] = self._tirer_seed(rng, ev)
            evenements.append(ev)
        return {"graine": graine, "evenements": evenements, "avertissements": self.avertissements}


# ──────────────────────────────────────────────────────────────────────────────
# Affichage texte
# ──────────────────────────────────────────────────────────────────────────────

AXES_CONNUS = ("domaine", "categorie", "gravite", "proximite", "visibilite")


def formater_texte(sortie: dict) -> str:
    lignes = [f"── TIRAGE · graine {sortie.get('graine')} " + "─" * 30]
    for ev in sortie.get("evenements", []):
        titre = f"Événement {ev['n']}" + (" · MAJEUR" if ev.get("majeur") else "")
        if ev.get("jour") is not None:
            titre += f" · J{ev['jour']}"
        lignes.append(titre)
        cadre = []
        for a in AXES_CONNUS:
            if a not in ev:
                continue
            if a == "gravite":
                cadre.append(f"gravité {ev[a]}")
            elif a == "domaine" and ev.get("domaine_libelle"):
                cadre.append(f"{ev['domaine_libelle']} [{ev[a]}]")
            else:
                cadre.append(str(ev[a]))
        autres = [f"{k}={v}" for k, v in ev.items()
                  if k not in AXES_CONNUS + ("n", "majeur", "ancrage", "mots", "seed", "jour", "consignes",
                                             "domaine_libelle")]
        lignes.append("  Cadre    : " + " · ".join(cadre + autres))
        a = ev.get("ancrage")
        if a is None:
            lignes.append("  Ancrage  : aucun — périphérique (rumeur, bruit de fond)")
        else:
            lignes.append(f"  Ancrage  : {a.get('libelle')} ({a.get('type')})")
        mots = " · ".join(f"{m['mot']} ({m['emplacement']}, {m['liste']})" for m in ev.get("mots", []))
        lignes.append("  Mots     : " + (mots or "—"))
        s = ev.get("seed")
        if s:
            lignes.append(f"  Seed     : {s['id']} — {s['texte']} ({s['categorie_defaut']})")
        for c in ev.get("consignes", []) or []:
            lignes.append(f"  Consigne : {c}")
    for a in sortie.get("avertissements", []):
        lignes.append(f"[avertissement] {a}")
    return "\n".join(lignes)


# ──────────────────────────────────────────────────────────────────────────────
# Interface en ligne de commande
# ──────────────────────────────────────────────────────────────────────────────

def _charger_entree(chemin: str) -> tuple[dict, Path]:
    p = Path(chemin).resolve()
    with open(p, encoding="utf-8") as f:
        return json.load(f), p.parent


def _listes_cli(chemins: list[str] | None, projet: bool) -> list[dict]:
    chemins = chemins or [str(LISTE_GENERIQUE)]
    res = []
    for c in chemins:
        l = charger_liste(c, type_defaut="generique" if Path(c).resolve() == LISTE_GENERIQUE else "theme")
        res.append({"id": l["id"], "chemin": l["chemin"], "type": l["type"], "poids": l["poids"]})
    if projet:
        res += decouvrir_listes_projet()
    return res


def cmd_tirer(args):
    entree, base = _charger_entree(args.entree)
    sortie = Oracle(entree, base).tirer(args.graine)
    _ecrire(sortie, args)


def cmd_mots(args):
    emplacements = [e.strip() for e in args.emplacements.split(",")]
    entree = {"n": args.n_tirages, "axes": {},
              "mots": {"listes": _listes_cli(args.listes, args.projet), "emplacements": emplacements,
                       "plafonds": {"univers": 1, "genre": 1, "epoque": 1, "theme": 1}, "minimum": {"generique": 0}}}
    o = Oracle(entree)
    graine = args.graine if args.graine is not None else nouvelle_graine()
    rng = random.Random(graine)
    tirages = [o._tirer_mots(rng, {}, set()) for _ in range(args.n_tirages)]
    sortie = {"graine": graine, "tirages": tirages, "avertissements": o.avertissements}
    if args.texte:
        print(f"── MOTS · graine {graine}")
        for i, t in enumerate(tirages, 1):
            print(f"  {i}. " + " · ".join(m["mot"] for m in t))
    else:
        print(json.dumps(sortie, ensure_ascii=False, indent=2))


def cmd_mot(args):
    if args.entree:
        entree, base = _charger_entree(args.entree)
    else:
        entree, base = {"mots": {"listes": _listes_cli(args.listes, args.projet)}}, Path.cwd()
    o = Oracle(entree, base)
    ev = {"domaine": args.domaine} if args.domaine else {}
    listes = o._listes_pour(ev)
    graine = args.graine if args.graine is not None else nouvelle_graine()
    rng = random.Random(graine)
    exclus = {m.lower() for m in (args.exclure or [])} | {m.lower() for m in o.mots_cfg.get("exclure", [])}
    mot = o.tirer_mot(rng, listes, args.nature, exclus, {}, {})
    print(json.dumps({"graine": graine, "mot": mot, "avertissements": o.avertissements},
                     ensure_ascii=False, indent=2))


def cmd_tables(args):
    l = charger_liste(args.liste)
    out = [f"# Tables de secours — {l['nom']}", "",
           "Pour chaque emplacement : lancer 1d10 pour la page, puis 1d100 pour le mot.",
           "Résultat au-delà de la dernière entrée : relancer.", ""]
    for nature in NATURES:
        mots = l["mots"][nature]
        if not mots:
            continue
        pages = math.ceil(len(mots) / 100)
        out.append(f"## {nature.capitalize()} ({len(mots)} mots, {pages} page(s))")
        out.append("")
        if pages > 1:
            tranche = 10 // pages
            bornes = []
            for p in range(pages):
                debut, fin = p * tranche + 1, (p + 1) * tranche
                bornes.append(f"page {chr(65 + p)} = d10 {debut}–{fin}")
            reste = 10 - pages * tranche
            out.append("Page : " + " · ".join(bornes) + (f" · {10 - reste + 1}–10 relancer" if reste else ""))
            out.append("")
        for p in range(pages):
            bloc = mots[p * 100:(p + 1) * 100]
            out.append(f"### Page {chr(65 + p)}")
            out.append("")
            out.append("| d100 | mot | d100 | mot | d100 | mot | d100 | mot |")
            out.append("|---|---|---|---|---|---|---|---|")
            colonnes = 4
            hauteur = math.ceil(len(bloc) / colonnes)
            for r in range(hauteur):
                cellules = []
                for c in range(colonnes):
                    k = c * hauteur + r
                    if k < len(bloc):
                        num = (k + 1) % 100
                        cellules += [f"{num:02d}", bloc[k]]
                    else:
                        cellules += ["", ""]
                out.append("| " + " | ".join(cellules) + " |")
            out.append("")
    texte = "\n".join(out)
    if args.sortie:
        Path(args.sortie).write_text(texte, encoding="utf-8")
        print(f"tables écrites : {args.sortie}")
    else:
        print(texte)


def cmd_verifier(args):
    toutes: dict[str, list[str]] = {}
    for c in args.listes:
        l = charger_liste(c)
        tailles = {n: len(l["mots"][n]) for n in NATURES}
        print(f"{l['id']:<22} type={l['type']:<9} " + " ".join(f"{n}={t}" for n, t in tailles.items()))
        for n in NATURES:
            for m in l["mots"][n]:
                toutes.setdefault(m.lower(), []).append(f"{l['id']}:{n}")
    doublons = {m: o for m, o in toutes.items() if len(o) > 1}
    if doublons:
        print(f"\n{len(doublons)} mot(s) présents plusieurs fois :")
        for m, o in sorted(doublons.items()):
            print(f"  {m} → {', '.join(o)}")
    else:
        print("\naucun doublon")


def _ecrire(sortie, args):
    texte = formater_texte(sortie) if getattr(args, "texte", False) else json.dumps(sortie, ensure_ascii=False, indent=2)
    if getattr(args, "sortie", None):
        Path(args.sortie).write_text(json.dumps(sortie, ensure_ascii=False, indent=2), encoding="utf-8")
    print(texte)


def main(argv=None):
    p = argparse.ArgumentParser(description="jdr-oracle — tirage pondéré agnostique")
    sp = p.add_subparsers(dest="cmd")

    t = sp.add_parser("tirer", help="tirage complet depuis un fichier d'entrée")
    t.add_argument("--entree", required=True)
    t.add_argument("--graine", type=int)
    t.add_argument("--texte", action="store_true", help="affichage lisible")
    t.add_argument("--sortie", help="écrit aussi le JSON dans ce fichier")
    t.set_defaults(f=cmd_tirer)

    m = sp.add_parser("mots", help="quelques mots seuls")
    m.add_argument("--listes", nargs="*")
    m.add_argument("--projet", action="store_true", help="ajoute les mots-*.txt du projet")
    m.add_argument("--emplacements", default="concret,dynamique,joker")
    m.add_argument("--n-tirages", type=int, default=1)
    m.add_argument("--graine", type=int)
    m.add_argument("--texte", action="store_true")
    m.set_defaults(f=cmd_mots)

    u = sp.add_parser("mot", help="un seul mot (relance)")
    u.add_argument("--nature", required=True, choices=list(NATURES) + ["joker"])
    u.add_argument("--entree")
    u.add_argument("--listes", nargs="*")
    u.add_argument("--projet", action="store_true")
    u.add_argument("--domaine")
    u.add_argument("--exclure", nargs="*")
    u.add_argument("--graine", type=int)
    u.set_defaults(f=cmd_mot)

    d = sp.add_parser("tables-des", help="tables numérotées pour le mode de secours")
    d.add_argument("--liste", default=str(LISTE_GENERIQUE))
    d.add_argument("--sortie")
    d.set_defaults(f=cmd_tables)

    v = sp.add_parser("verifier", help="contrôle de listes")
    v.add_argument("listes", nargs="+")
    v.set_defaults(f=cmd_verifier)

    args = p.parse_args(argv)
    if not getattr(args, "f", None):
        p.print_help()
        return 1
    args.f(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
