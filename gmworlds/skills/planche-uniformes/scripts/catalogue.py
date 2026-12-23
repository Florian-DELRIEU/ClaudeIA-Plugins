"""Catalogue : fiches d'identité des pièces et des tenues, recherche, traduction des ID.
Données dans ../catalogue/ (emplacements, pieces, tenues, synonymes). Un ID a trois parties : emplacement.famille.precision"""
import difflib
import functools
import json
import os
import re
import unicodedata

from dessin.base import Erreur

DOSSIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "catalogue")
PLACES = {"coiffe": "coiffe", "veste": "veste", "jambes": "jambes", "arme": "arme", "visage": "visage", "equipement": "equipement", "insignes": "insigne"}   # clé d'un soldat -> pièce interne
OPTIONS = {"veste": ("col", "manches", "poignets", "fermeture", "poches", "bas"), "jambes": ("chaussures", "ourlet")}      # réglages qui acceptent un ID
FORME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+(-[a-z0-9]+)*){2}")


@functools.lru_cache(None)
def _json(nom):
    with open(os.path.join(DOSSIER, nom + ".json"), encoding="utf-8") as f:
        return json.load(f)


def pieces():
    return _json("pieces")["pieces"]


def tenues():
    return _json("tenues")["tenues"]


@functools.lru_cache(None)
def _index():
    return {c["id"]: c for c in [*pieces(), *tenues()]}


def fiche(i):
    c = _index().get(i)
    if not c:
        pres = difflib.get_close_matches(i, _index(), 4, .5)
        raise Erreur(f"ID inconnu : {i!r}. " + (f"Proches : {', '.join(pres)}" if pres else "Chercher avec --chercher."))
    return c


def est_id(v):
    return isinstance(v, str) and v.count(".") == 2 and not v.startswith("#")


# ---------------------------------------------------------------- ID -> pièce dessinée
def _option(place, cle, v):
    """Valeur d'un réglage donnée par ID (col, manches, chaussures…)."""
    c = fiche(v)
    m = f"option:{place}.{cle}="
    if not c.get("piece", "").startswith(m):
        raise Erreur(f"{place}.{cle} : « {v} » n'est pas à sa place ({_json('emplacements')['emplacements'][v.split('.')[0]]['nom']}).")
    return c["piece"][len(m):]


def _piece(place, v):
    """« casque.acier.allemand-1935 » ou {"id": …, réglages} -> {"type": …, réglages}. Le reste passe tel quel."""
    if est_id(v):
        v = {"id": v}
    if not isinstance(v, dict):
        return v
    r = dict(v)
    if "id" not in r and est_id(r.get("type")):
        r["id"] = r.pop("type")
    if "id" in r:
        i = r.pop("id")
        c = fiche(i)
        interne, _, t = c.get("piece", "tenue:").partition(":")
        if interne != PLACES[place]:
            raise Erreur(f"« {i} » ne va pas dans « {place} »." + (" Une tenue se donne au soldat : \"tenue\": \"…\"." if interne == "tenue" else ""))
        r = {"type": t, **(c.get("reglages") or {}), **r}
    for cle in OPTIONS.get(place, ()):
        if est_id(r.get(cle)):
            r[f"_{cle}"] = r[cle]                    # gardé pour contrôler l'assemblage une fois l'héritage fait
            r[cle] = _option(place, cle, r[cle])
    return r


def bloc(s, fusionne):
    """Traduit les ID d'un soldat, d'un modèle ou des défauts ; une tenue sert de base, le reste la modifie."""
    if not isinstance(s, dict):
        return s
    s, base = dict(s), {}
    if s.get("tenue"):
        i = s.pop("tenue")
        c = fiche(i)
        if "soldat" not in c:
            raise Erreur(f"« {i} » est une pièce, pas une tenue.")
        base = {"role": c["role"], **bloc(c["soldat"], fusionne)}
    for k in PLACES:
        v = s.get(k)
        if v is not None:
            s[k] = [_piece(k, x) for x in v] if isinstance(v, list) else _piece(k, v)
    return fusionne(base, s) if base else s


def assemblage(s, ou):
    """Refuse un élément choisi par ID (col, poignet, chaussure…) quand la pièce porteuse ne l'accepte pas."""
    for place, cles in OPTIONS.items():
        v = s.get(place)
        for cle in cles if isinstance(v, dict) else ():
            i = v.get(f"_{cle}")
            if not i or _option(place, cle, i) != v.get(cle):
                continue
            avec, t = fiche(i).get("avec"), v.get("type", {"veste": "vareuse", "jambes": "culotte"}[place])
            if avec and t not in avec:
                ok = [c["id"] for c in pieces() if c["piece"].partition(":")[0] == place and c["piece"].partition(":")[2] in avec]
                raise Erreur(f"{ou} : « {i} » ne va pas avec « {par_type(place, t)} ». Va avec : {', '.join(ok)}")


def par_type(interne, t):
    return next((c["id"] for c in pieces() if c["piece"] == f"{interne}:{t}"), t)


# ---------------------------------------------------------------- recherche
def simple(t):
    t = unicodedata.normalize("NFD", str(t).lower().replace("œ", "oe").replace("’", "'"))
    return re.sub(r"[^a-z0-9.-]+", " ", "".join(c for c in t if unicodedata.category(c) != "Mn")).strip()


def racine(m):
    return m[:-1] if len(m) > 3 and m[-1] in "sx" else m


def _mots(t):
    return {racine(m) for m in re.split(r"[ .-]+", simple(t)) if m}


def comprendre(q):
    """Demande en langage courant -> {places, pays, periode, genres, mots}."""
    sy, t = _json("synonymes"), f" {simple(q)} "
    for expr, sens in sy["raccourcis"].items():          # « wehrmacht » = un pays et une période
        t = re.sub(rf"(?<![a-z0-9]){re.escape(expr)}(?![a-z0-9])", " " + sens + " ", t)
    r = {"places": set(), "pays": [], "periode": None, "genres": set(), "mots": []}

    def prend(expr):
        nonlocal t
        m = re.search(rf"(?<![a-z0-9]){re.escape(simple(expr))}(?:e|s|es|x|ne|nes)?(?![a-z0-9])", t)
        if m:
            t = t[:m.start()] + " " + t[m.end():]
        return bool(m)

    for expr, p in sorted(sy["periodes"].items(), key=lambda x: -len(x[0])):
        if prend(expr):
            r["periode"] = r["periode"] or p
    a = [int(x) for x in re.findall(r"(?<!\d)(1[0-9]{3}|20[0-9]{2})(?!\d)", t)]
    if a:
        dec = re.search(r"annees? (1[0-9]{2}0|20[0-9]0)", t)
        r["periode"] = [int(dec[1]), int(dec[1]) + 9] if dec else [min(a), max(a)]
        t = re.sub(r"(?<!\d)(1[0-9]{3}|20[0-9]{2})(?!\d)", " ", t)
    elif m := re.search(r"annees? ([2-9])0(?!\d)", t):
        r["periode"], t = [1900 + int(m[1]) * 10, 1909 + int(m[1]) * 10], t.replace(m[0], " ")
    elif m := re.search(r"(?<![a-z0-9])(x{0,2}(?:ix|iv|v?i{0,3}))e (?:siecle|s\b)", t):
        n = sum({"x": 10, "v": 5, "i": 1}[c] for c in m[1]) - (2 if re.search("i[xv]", m[1]) else 0)
        if n:
            r["periode"], t = [(n - 1) * 100 + 1, n * 100], t.replace(m[0], " ")
    for p, l in sy["pays"].items():
        if any([prend(x) for x in sorted([p, p.replace("-", " "), *l], key=len, reverse=True)]):
            r["pays"].append(p)
    for g, l in sy["genres"].items():
        if any([prend(x) for x in [g, *l]]):
            r["genres"].add(g)
    vides = {racine(v) for v in sy["vides"]}
    for m in re.split(r"[ .-]+", t):
        k = racine(m)
        if not m or k in vides:
            continue
        place = next((e for e, l in sy["emplacements"].items() if k in {racine(simple(x)) for x in (e, *l)}), None)
        if place:
            r["places"].add(place)
            if m != place and k != racine(place):       # « bottes », « képi » : précisent aussi la pièce
                r["mots"].append((k, False))
        else:
            r["mots"].append((k, True))
    return r


def _note(c, r):
    """(note, dans la période ?) ou None si la fiche ne correspond pas."""
    n, sy = 0, _json("synonymes")
    if r["genres"]:
        if c["genre"] not in r["genres"] | {"tous"}:
            return None
        n += 4 * (c["genre"] in r["genres"])
    elif c["genre"] not in ("historique", "tous") and (r["pays"] or r["periode"]):
        return None
    if r["pays"]:
        voisins = {v for p in r["pays"] for v in sy["voisins"].get(p, ())}
        if set(c["pays"]) & set(r["pays"]):
            n += 6 + 4 * any(a[:5] == b[:5] for a in _mots(c["id"]) for p in r["pays"] for b in _mots(" ".join([p, *sy["pays"][p]])) if len(a) > 4)
            n += 2 * (len(c["pays"]) < 4)               # une pièce propre au pays passe avant une pièce partagée
        elif set(c["pays"]) & voisins:
            n += 2
        elif c["pays"]:
            return None
    dedans = True
    if r["periode"] and c["periode"]:
        a, b = r["periode"]
        d, f = c["periode"]
        dedans = d <= b and f >= a
        n += (3 + max(0, 2 - abs((a + b) - (d + f)) / 80)) if dedans else -3
    tete = _mots(c["id"]) | _mots(" ".join(c["mots"])) | _mots(c["nom"])
    corps = _mots(c["description"])
    for m, exige in r["mots"]:
        v = 5 if m in tete else 2 if m in corps else 3 if len(m) > 4 and any(x.startswith(m) or m.startswith(x) and len(x) > 4 for x in tete) else 0
        if not v and exige:
            return None
        n += v
    return n, dedans


def chercher(q, maxi=10, max_tenues=6):
    """(compris, tenues, pièces, hors période). Chaque liste est triée, la meilleure fiche en premier.
    Sans résultat, la demande est assouplie et compris["sans"] dit ce qui a été laissé de côté."""
    r = comprendre(q)
    r["sans"] = []
    res = _trier(r, maxi, max_tenues)
    if res[0] or res[1]:
        return r, *res
    if r["places"] == {"tenue"} and (r["pays"] or r["periode"] or r["genres"]):       # pas de tenue prête : de quoi en composer une
        _, exact, _ = _trier({**r, "places": set()}, maxi, 0) if r["mots"] else ([], [], [])
        _, large, _ = _trier({**r, "places": set(), "mots": []}, maxi, 0)
        sans = [] if exact else [m for m, e in r["mots"] if e]
        return {**r, "sans": ["tenue prête"] + sans}, [], (exact + [c for c in large if c not in exact])[:maxi], res[2]
    if res[2]:
        return r, *res
    libres = [m for m, exige in r["mots"] if exige]
    essais = []
    for ote in [[m] for m in reversed(libres)] + ([libres] if len(libres) > 1 else []):
        v = {**r, "mots": [x for x in r["mots"] if x[0] not in ote]}
        if v["mots"] or v["pays"] or v["periode"] or v["places"]:
            x = _trier(v, maxi, max_tenues)
            if x[0] or x[1]:
                essais.append((len(ote), len(x[0]) + len(x[1]), not x[0], ote, x))      # garder le mot le plus rare
    if essais:
        *_, ote, res = min(essais, key=lambda e: e[:3])
        return {**r, "sans": ote}, *res
    return r, [], [], []


def _trier(r, maxi, max_tenues):
    def place(c):
        """0 à sa place, -3 si l'élément répond quand on nomme ce qui le porte (« pantalon à revers »), None sinon."""
        if not r["places"] or c["id"].split(".")[0] in r["places"]:
            return 0
        porteur = {"option:veste": "veste", "option:jambes.ourlet": "pantalon"}
        porte = any(c.get("piece", "").startswith(k) and v in r["places"] for k, v in porteur.items()) and any(m in _mots(" ".join([c["id"], c["nom"], *c["mots"]])) for m, exige in r["mots"] if exige)
        return -3 if porte else None

    notes = [(c, (x[0] + q, x[1])) for c in [*tenues(), *pieces()] if (q := place(c)) is not None and (x := _note(c, r))]
    if not r["mots"]:                                   # demande générale : le fantassin d'abord
        notes = [(c, (n + 3 * (c.get("role") == "Fantassin"), d)) for c, (n, d) in notes]
    notes.sort(key=lambda cx: (-round(cx[1][0], 1), cx[0]["id"]))
    general = r["pays"] and not r["mots"] and not r["places"] - {"tenue"}      # « armée allemande 1940 » : seulement ce qui est propre au pays
    bon = [c for c, (n, d) in notes if d and not (general and not c["pays"])]
    ecart = lambda c: max(c["periode"][0] - r["periode"][1], r["periode"][0] - c["periode"][1])
    hors = sorted((c for c, (n, d) in notes if not d and ecart(c) <= 80 and (c["pays"] or not r["pays"])), key=ecart)
    return [c for c in bon if "soldat" in c][:max_tenues], [c for c in bon if "piece" in c][:maxi], hors[:4]


def quand(c):
    p = c["periode"]
    return {"historique": "toutes époques", "tous": "toutes époques"}.get(c["genre"], c["genre"]) if not p else f"{p[0]}-" + (str(p[1]) if p[1] < 2030 else "aujourd'hui")


def ligne(c):
    pays = ", ".join(c["pays"][:4]) + ("…" if len(c["pays"]) > 4 else "")
    return f"  {c['id']} — {c['nom']} ({', '.join(x for x in (pays, quand(c)) if x)}) : {c['description']}"


def rapport(q):
    r, t, p, h = chercher(q, max_tenues=99)
    t, autres = t[:6], t[6:]
    compris = [*sorted(r["places"]), *r["pays"], *(["-".join(map(str, dict.fromkeys(r["periode"])))] if r["periode"] else []), *sorted(r["genres"]), *(m for m, e in r["mots"] if e or m not in ("uniforme",))]
    out = ["Compris : " + (" · ".join(compris) or "rien")]
    if r["sans"]:
        out.append("🟡 Rien d'exact. Approchants sans tenir compte de : " + ", ".join(r["sans"]))
    st, sp = [], []
    if t:
        st = ["Tenues prêtes"] + [ligne(c) for c in t]
    if autres:                                          # le reste en une ligne, pour ne rien cacher sans tout décrire
        st.append(f"  … et {len(autres)} autres : " + ", ".join(c["id"] for c in autres))
    if p:
        sp = ["Pièces"] + [ligne(c) for c in p]
    # « képi » : le mot nomme une pièce, sans pays ni époque ; elle passe avant les tenues qui la portent
    nomme = not r["pays"] and not r["periode"] and any(m in _mots(c["id"]) for c in p for m, _ in r["mots"])
    out += sp + st if nomme else st + sp
    if h and len(t) + len(p) < 2:
        out += ["Approchants, d'une autre époque"] + [ligne(c) for c in h]
    if not (t or p or h):
        vocab = {m for c in _index().values() for m in _mots(" ".join([c["id"], c["nom"], *c["mots"]]))}
        pres = sorted({x for m, _ in r["mots"] for x in difflib.get_close_matches(m, vocab, 3, .75)})
        out.append("❌ Rien ne correspond : la pièce manque, ou la demande est trop précise." + (f" Mots proches : {', '.join(pres)}" if pres else ""))
    return "\n".join(out)


def index(filtre=None):
    """Tous les ID, compacts, par emplacement et par famille."""
    e, out = _json("emplacements")["emplacements"], []
    if filtre and filtre not in e:
        raise Erreur(f"Emplacement inconnu : {filtre!r}. Emplacements : {', '.join(e)}")
    for k in [filtre] if filtre else e:
        fam = {}
        for c in _index().values():
            a, b, d = c["id"].split(".")
            if a == k:
                fam.setdefault(b, []).append(d)
        out += [f"[{k}] {e[k]['contenu']}"] + [f"  {k}.{b}. " + " | ".join(v) for b, v in fam.items()]
    return "\n".join(out)


# ---------------------------------------------------------------- contrôle
def verifier(connus):
    """Fautes du catalogue. connus = {pièce interne : types dessinables} fourni par planche.py."""
    m, vus, formes, noms = [], set(), {}, {}
    e, sy = _json("emplacements")["emplacements"], _json("synonymes")
    couverts = set()
    for c in [*pieces(), *tenues()]:
        i = c.get("id", "?")
        if not FORME.fullmatch(i):
            m.append(f"{i} : forme attendue emplacement.famille.precision (minuscules, chiffres et tirets, sans accent)")
        if i.split(".")[0] not in e:
            m.append(f"{i} : emplacement hors de la liste fermée")
        if i in vus:
            m.append(f"{i} : ID en double")
        vus.add(i)
        for k in ("nom", "description", "genre"):
            if not c.get(k):
                m.append(f"{i} : « {k} » manque")
        if len(c.get("description", "")) > 110:
            m.append(f"{i} : description trop longue (110 caractères au plus)")
        for k in ("pays", "mots", "periode"):
            if k not in c:
                m.append(f"{i} : « {k} » manque")
        if not c.get("mots") and c.get("genre") != "tous":
            m.append(f"{i} : aucun mot-clé")
        if c.get("genre") == "historique" and not c.get("periode"):
            m.append(f"{i} : période manquante")
        if c.get("genre") not in ("historique", "tous", *sy["genres"]):
            m.append(f"{i} : genre inconnu {c.get('genre')!r}")
        if c.get("periode") and not (len(c["periode"]) == 2 and c["periode"][0] <= c["periode"][1]):
            m.append(f"{i} : période incohérente")
        m += [f"{i} : pays absent de synonymes.json : {p}" for p in c.get("pays", ()) if p not in sy["pays"]]
        n = simple(c.get("nom", ""))
        if n in noms:
            m.append(f"{i} : même nom courant que {noms[n]}")
        noms[n] = i
        if "soldat" in c:
            continue
        cle = (c.get("piece"), json.dumps(c.get("reglages") or {}, sort_keys=True))
        if cle in formes:
            m.append(f"{i} : même forme que {formes[cle]}")
        formes[cle] = i
        interne, _, t = (c.get("piece") or "").partition(":")
        if t not in connus.get(interne, ()):
            m.append(f"{i} : pièce interne inconnue {c.get('piece')!r}")
        couverts.add((interne, t))
        m += [f"{i} : « avec » cite une pièce inconnue : {x}" for x in c.get("avec", ()) if x not in connus.get(t.split(".")[0], ())]
    m += [f"{k}:{t} : pièce dessinée sans fiche d'identité" for k, l in connus.items() for t in l if (k, t) not in couverts]
    return m
