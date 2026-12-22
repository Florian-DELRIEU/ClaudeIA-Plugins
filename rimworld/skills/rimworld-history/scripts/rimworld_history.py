#!/usr/bin/env python3
"""rimworld_history.py — extrait l'histoire d'une colonie RimWorld depuis ses sauvegardes.

Lit une ou plusieurs sauvegardes .rws d'une même partie (et, en option, le fichier
chronicle-data.js de RimLore), puis écrit ou complète, dans un dossier de sortie :
  - chronique.xml          : toutes les données, cumulées d'une extraction à l'autre
  - chronique.md           : la même chronique en version lisible
  - rapport-extraction.txt : le contrôle de la dernière extraction (comptes par source)

Usage :
  python rimworld_history.py SAUVEGARDE.rws [AUTRE.rws ...] --out DOSSIER
         [--rimlore chronicle-data.js|DOSSIER_RIMLORE] [--force]

Sources lues dans la sauvegarde :
  jeu       : lettres, messages, dialogues archivés, récits (tales), journal social (playLog),
              journal de combat (battleLog), quêtes, pions, factions, idéologies, lieux,
              graphiques de richesse / population / humeur
  mods      : Colony History (Cruesoe), RimLore (Cavan), RimStory (Continued)
Rien n'est jamais supprimé de chronique.xml : ce que le jeu a jeté entre deux extractions reste.
"""
import argparse, base64, datetime, hashlib, json, os, re, struct, sys, zlib
from collections import Counter, defaultdict
from difflib import SequenceMatcher

try:
    from lxml import etree as ET
    _LXML = True
except ImportError:  # repli : bibliothèque standard
    import xml.etree.ElementTree as ET
    _LXML = False

FORMAT_VERSION = "2"
TICKS_JOUR = 60000
TICKS_HEURE = 2500
QUADRUMS = ["Aprimay", "Jugust", "Septober", "Decembary"]
# Priorité pour choisir l'entrée principale quand plusieurs sources décrivent le même fait
PRIORITE = ["rimlore", "rimlore-combat", "colonyhistory", "jeu-lettre", "jeu-dialogue",
            "jeu-message", "jeu-recit", "jeu-quete", "jeu-social", "jeu-combat", "rimstory"]
TOLERANCE_TICKS = 2500  # 1 heure de jeu
# Faits écrits par les mods sans que le joueur les ait forcément vécus
CATEGORIES_A_VERIFIER = {"relationship", "death", "arrival", "joined"}
# Détails ajoutés aux lignes de chronique.md
DETAILS_MD = {"arme": "arme", "weather": "météo", "temperature": "température", "roomRole": "pièce"}


# ----------------------------------------------------------------- utilitaires
def parse_xml(path):
    if _LXML:
        return ET.parse(path, ET.XMLParser(huge_tree=True, remove_blank_text=True)).getroot()
    return ET.parse(path).getroot()


def iter_tags(el, *tags):
    if _LXML:
        yield from el.iter(*tags)
    else:
        for x in el.iter():
            if x.tag in tags:
                yield x


def txt(el, path, default=None):
    if el is None:
        return default
    v = el.findtext(path)
    return default if v is None else v


def nettoie(s):
    """Retire le balisage de texte riche du jeu."""
    if not s:
        return s
    s = re.sub(r"</?color[^>]*>", "", s)
    s = re.sub(r"\(\*[^()]*\)|\(/\w+\)", "", s)
    s = s.replace("r_logentry->", "")
    return s.strip()


def norm(s):
    return re.sub(r"\s+", " ", (nettoie(s) or "")).strip().lower()


def h(*parts):
    return hashlib.sha1("|".join("" if p is None else str(p) for p in parts).encode("utf-8")).hexdigest()[:12]


def to_int(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return None


def strip_thing(ref):
    if not ref or ref == "null":
        return None
    return ref[6:] if ref.startswith("Thing_") else ref


class Calendrier:
    def __init__(self, start_abs):
        self.start_abs = start_abs

    def date(self, tick):
        """tick = ticks de partie (TicksGame). Date approximée à ±1 jour (longitude ignorée)."""
        if tick is None:
            return None
        a = tick + self.start_abs
        jour_abs = a // TICKS_JOUR
        annee = 5500 + jour_abs // 60
        q = QUADRUMS[(jour_abs // 15) % 4]
        j = jour_abs % 15 + 1
        heure = (a % TICKS_JOUR) // TICKS_HEURE
        return f"{j} {q} {annee}, {heure}h"

    def jour(self, tick):
        if tick is None:
            return None
        a = tick + self.start_abs
        jour_abs = a // TICKS_JOUR
        return f"{jour_abs % 15 + 1} {QUADRUMS[(jour_abs // 15) % 4]} {5500 + jour_abs // 60}"


def json_vers_xml(parent, tag, val):
    """Convertit un objet JSON (RimLore) en sous-arbre XML générique."""
    tag = re.sub(r"[^\w.-]", "_", tag) or "v"
    if tag[0].isdigit():
        tag = "_" + tag
    el = ET.SubElement(parent, tag)
    if isinstance(val, dict):
        for k, v in val.items():
            if v is None:
                continue
            if isinstance(v, (dict, list)):
                json_vers_xml(el, k, v)
            else:
                ET.SubElement(el, re.sub(r"[^\w.-]", "_", k) if not k[0].isdigit() else "_" + k).text = str(v)
    elif isinstance(val, list):
        for v in val:
            if isinstance(v, (dict, list)):
                json_vers_xml(el, "li", v)
            else:
                ET.SubElement(el, "li").text = str(v)
    elif val is not None:
        el.text = str(val)
    return el


# ----------------------------------------------------------------- lecture d'une sauvegarde
class Sauvegarde:
    def __init__(self, path):
        self.path = path
        self.root = parse_xml(path)
        self.g = self.root.find("game")
        tm = self.g.find("tickManager")
        self.ticks = to_int(txt(tm, "ticksGame")) or 0
        self.start_abs = to_int(txt(tm, "gameStartAbsTick")) or 0
        self.cal = Calendrier(self.start_abs)
        self.version = txt(self.root, "meta/gameVersion")
        self.mods = list(zip([e.text for e in self.root.findall("meta/modIds/li")],
                             [e.text for e in self.root.findall("meta/modNames/li")]))
        self.factions = {}
        for f in self.g.findall("world/factionManager/allFactions/li"):
            self.factions["Faction_" + (txt(f, "loadID") or "")] = f
        self.joueur_id = self._faction_joueur()
        self.joueur = self.factions.get(self.joueur_id)
        seed = txt(self.g, "world/info/seedString")
        tile = txt(self.g, "info/startingTile")
        self.partie_id = h(seed, tile, self.start_abs, self.joueur_id)
        self.nom_colonie = txt(self.joueur, "name")
        if not self.nom_colonie:
            for wo in self.g.findall("world/worldObjects/worldObjects/li"):
                if txt(wo, "faction") == self.joueur_id and (txt(wo, "nameInt") or txt(wo, "name")):
                    self.nom_colonie = txt(wo, "nameInt") or txt(wo, "name")
                    break
        self.nom_colonie = self.nom_colonie or "colonie sans nom"
        self.ideos = {"Ideo_" + (txt(i, "id") or ""): i for i in self.g.findall("world/ideoManager/ideos/li")}
        self.pions = {}
        for el in iter_tags(self.root, "thing", "li"):
            if el.find("kindDef") is not None and el.find("ageTracker") is not None:
                pid = txt(el, "id")
                if pid and pid not in self.pions:
                    self.pions[pid] = el
        self.morts_ids = {txt(el, "id") for el in self.g.findall("world/worldPawns/pawnsDead/li")}
        # le jeu n'écrit everSeenByPlayer que s'il vaut False : absent = personnage déjà vu
        self.jamais_vus = {pid for pid, el in self.pions.items()
                           if txt(el, "social/everSeenByPlayer") == "False"}
        self.pions_monde = set()
        for tag in ("pawnsAlive", "pawnsMothballed"):
            for el in self.g.findall(f"world/worldPawns/{tag}/li"):
                self.pions_monde.add(txt(el, "id"))
        self.depart = {strip_thing(x.text) for x in self.g.findall("info/startingAndOptionalPawns/li")}
        # où se trouvent les pions hors carte (vaisseau, caravane, avant-poste...)
        self.conteneur = {}
        for wo in self.g.findall("world/worldObjects/worldObjects/li"):
            nom = txt(wo, "nameInt") or txt(wo, "name") or txt(wo, "def") or (wo.get("Class") or "").split(".")[-1]
            for el in iter_tags(wo, "thing", "li"):
                if el.find("kindDef") is not None and el.find("ageTracker") is not None:
                    self.conteneur.setdefault(txt(el, "id"), nom)
            # les pions d'une caravane sont rangés dans worldPawns, la caravane n'a que leurs références
            if txt(wo, "faction") == self.joueur_id:
                for ref in wo.findall("pawns/innerList/li"):
                    if strip_thing(ref.text):
                        self.conteneur.setdefault(strip_thing(ref.text), nom)

    def _faction_joueur(self):
        for fid, f in self.factions.items():
            d = txt(f, "def") or ""
            if d in ("PlayerColony", "PlayerTribe", "GravshipCrew") or d.startswith("Player"):
                return fid
        # repli : faction des colons présents sur la première carte
        cnt = Counter()
        for t in self.root.iter("thing"):
            if t.find("kindDef") is not None and txt(t, "guest/joinStatus") is None:
                cnt[txt(t, "faction")] += 1
        return cnt.most_common(1)[0][0] if cnt else None

    # ---- noms
    def nom_pion(self, el):
        n = el.find("name")
        if n is None:
            return None, None
        if n.find("first") is not None or n.find("nick") is not None:
            first, nick, last = txt(n, "first", ""), txt(n, "nick", ""), txt(n, "last", "")
            court = nick or first or last
            if nick and nick not in (first, last):
                complet = f"{first} '{nick}' {last}".strip()
            else:
                complet = f"{first} {last}".strip()
            return court, complet
        v = txt(n, "name") or (n.text or "").strip() or None
        return v, v


# ----------------------------------------------------------------- extraction
class Extraction:
    def __init__(self, sv, rimlore_js=None):
        self.sv = sv
        self.cal = sv.cal
        self.events = []
        self.annuaire = {}
        self.pions = {}
        self.etats = defaultdict(list)
        self.controle = []  # (source, disponible, extrait, remarque)
        self.rimlore_js = rimlore_js
        self.ids_caches = set()  # à retirer aussi d'une chronique déjà écrite

    def ev(self, source, sid, tick, categorie, titre, texte=None, pions=(), type_=None,
           reconstruit=False, cles=(), extra=None, date_texte=None):
        pions = [(p, self.annuaire.get(p, {}).get("court") or n) for p, n in pions if p]
        self.events.append({
            "id": sid, "source": source, "tick": tick, "categorie": categorie, "type": type_,
            "titre": nettoie(titre), "texte": nettoie(texte), "pions": pions,
            "reconstruit": reconstruit, "cles": list(cles), "extra": extra or {},
            "dateTexte": date_texte,
        })

    def run(self):
        self.lire_annuaire()
        self.lire_archive()
        self.lire_recits()
        self.lire_social()
        self.lire_combats()
        self.lire_quetes()
        self.lire_colonyhistory()
        self.lire_rimlore()
        self.lire_rimstory()
        self.lire_pions_suivis()
        return self

    # ---- annuaire de tous les pions (pour résoudre les identifiants)
    def lire_annuaire(self):
        sv = self.sv
        for pid, el in sv.pions.items():
            court, complet = sv.nom_pion(el)
            fac = txt(el, "faction")
            self.annuaire[pid] = {
                "court": court or f"{txt(el, 'def')} {pid}", "complet": complet,
                "race": txt(el, "def"), "faction": fac,
                "factionNom": txt(sv.factions.get(fac), "name") if fac else None,
                "mort": pid in sv.morts_ids or txt(el, "healthTracker/healthState") == "Dead",
                "vu": "non" if pid in sv.jamais_vus else "oui",
            }
        # pions disparus de la sauvegarde mais cités dans les récits
        for t in sv.g.findall("taleManager/tales/li"):
            for pd in [t.find("pawnData"), t.find("firstPawnData"), t.find("secondPawnData")]:
                if pd is None:
                    continue
                pid = strip_thing(txt(pd, "pawn"))
                if pid and pid not in self.annuaire:
                    court, complet = sv.nom_pion(pd)
                    self.annuaire[pid] = {"court": court or pid, "complet": complet,
                                          "race": None, "faction": txt(pd, "faction"),
                                          "factionNom": None, "mort": None}
        for v in sv.g.findall("relationshipRecords/records/values/li"):
            for ref in v.findall("references/li"):
                pid = strip_thing(ref.text)
                if pid and pid not in self.annuaire:
                    self.annuaire[pid] = {"court": txt(v, "name") or pid, "complet": txt(v, "name"),
                                          "race": None, "faction": None, "factionNom": None, "mort": None}

    def nom(self, pid):
        return self.annuaire.get(pid, {}).get("court") or pid

    # ---- lettres, messages, dialogues archivés
    def lire_archive(self):
        items = self.sv.g.findall("history/archive/archivables/li")
        cnt = Counter()
        occ = Counter()
        for li in items:
            cls = li.get("Class") or "?"
            texte = txt(li, "text")
            label = txt(li, "label")
            if cls == "Message":
                src, cat, titre = "jeu-message", "message", texte
                tick = to_int(txt(li, "startingTick"))
            elif cls == "ArchivedDialog":
                src, cat, titre = "jeu-dialogue", "dialogue", txt(li, "title") or texte
                tick = to_int(txt(li, "createdTick"))
            else:
                src, cat, titre = "jeu-lettre", "lettre", label or texte
                tick = to_int(txt(li, "arrivalTick"))
            ident = txt(li, "ID")
            base = h(cls, ident, txt(li, "startingFrame"), label, (texte or "")[:200])
            occ[base] += 1
            pions = [(strip_thing(r.text), None) for r in li.findall("lookTargets/targets/li")
                     if r.text and r.text.startswith("Thing_") and strip_thing(r.text) in self.annuaire]
            extra = {}
            if txt(li, "relatedFaction") not in (None, "null"):
                extra["faction"] = txt(li, "relatedFaction")
            for r in li.findall("lookTargets/targets/li"):  # "(158, 0, 204), Map_1" : case visée par la lettre
                if r.text and re.match(r"\(-?\d+, -?\d+, -?\d+\), Map_\d+", r.text):
                    extra["position"] = r.text
                    break
            self.ev(src, f"jeu-{cls}-{base}-{occ[base]}", tick, cat, titre,
                    texte if texte != titre else None, pions, type_=txt(li, "def") or cls,
                    extra=extra)
            cnt[src] += 1
        self.controle.append(("archive du jeu (lettres/messages/dialogues)", len(items), sum(cnt.values()), dict(cnt)))

    # ---- récits (tales)
    def lire_recits(self):
        tales = self.sv.g.findall("taleManager/tales/li")
        occ = Counter()
        for t in tales:
            d = txt(t, "def")
            date_abs = to_int(txt(t, "date"))
            tick = None if date_abs is None else date_abs - self.sv.start_abs
            pions = []
            for tag in ("pawnData", "firstPawnData", "secondPawnData"):
                pd = t.find(tag)
                if pd is not None:
                    pid = strip_thing(txt(pd, "pawn"))
                    court, _ = self.sv.nom_pion(pd)
                    pions.append((pid, court))
            tid = txt(t, "id")
            base = tid if tid else h(d, date_abs)
            occ[base] += 1
            noms = ", ".join(n or self.nom(p) for p, n in pions if p)
            titre = (txt(t, "customLabel") or d) + (f" : {noms}" if noms else "")
            extra = {}
            surr = t.find("surroundings")
            if surr is not None and surr.get("IsNull") != "True":
                for k in ("biome", "weather", "roomRole", "temperature"):
                    if txt(surr, k):
                        extra[k] = txt(surr, k)
            for k in ("thingData/thingDef", "defData/def", "victim", "instigator"):
                if txt(t, k):
                    extra[k.split("/")[0]] = txt(t, k)
            self.ev("jeu-recit", f"jeu-recit-{base}-{occ[base]}", tick, "recit", titre, None, pions,
                    type_=d, cles=[("recit", d, tick, frozenset(p for p, _ in pions if p))], extra=extra)
        self.controle.append(("récits du jeu (tales)", len(tales), len(tales), None))

    # ---- journal social
    def lire_social(self):
        entries = self.sv.g.findall("playLog/entries/li")
        for e in entries:
            ini = strip_thing(txt(e, "initiator"))
            rec = strip_thing(txt(e, "recipient"))
            idef = txt(e, "intDef")
            texte = None
            for c in e:
                if c.tag.startswith("rulesInit") and c.text:
                    texte = c.text
            titre = f"{self.nom(ini)} → {self.nom(rec)} : {idef}" if rec else f"{self.nom(ini)} : {idef}"
            lid = txt(e, "logID")
            tick_abs = to_int(txt(e, "ticksAbs"))
            tick = None if tick_abs is None else tick_abs - self.sv.start_abs
            self.ev("jeu-social", f"jeu-social-{lid}", tick, "social", titre, texte,
                    [(ini, None), (rec, None)], type_=idef, cles=[("log", lid)],
                    extra={"classe": e.get("Class")})
        self.controle.append(("journal social du jeu (playLog, 150 max)", len(entries), len(entries), None))

    # ---- journal de combat
    def lire_combats(self):
        n = 0
        batailles = self.sv.g.findall("battleLog/battles/li")
        for b in batailles:
            bid = txt(b, "loadID")
            for e in b.findall("entries/li"):
                n += 1
                cls = (e.get("Class") or "").replace("BattleLogEntry_", "")
                ini = strip_thing(txt(e, "initiator"))
                rec = strip_thing(txt(e, "recipientPawn") or txt(e, "subjectPawn") or txt(e, "recipientThing"))
                quoi = txt(e, "transitionDef") or txt(e, "ruleDef") or txt(e, "def") or txt(e, "weaponDef") or ""
                arme = txt(e, "weaponDef") or txt(e, "ownerDef") or txt(e, "implementType")
                titre = f"{cls} : {self.nom(ini) if ini else '?'} → {self.nom(rec) if rec else '?'} ({quoi})"
                lid = txt(e, "logID")
                tick_abs = to_int(txt(e, "ticksAbs"))
                tick = None if tick_abs is None else tick_abs - self.sv.start_abs
                cat = "mort" if quoi == "Transition_Died" else "combat"
                self.ev("jeu-combat", f"jeu-combat-{lid}", tick, cat, titre, None,
                        [(ini, None), (rec, None)], type_=cls, cles=[("log", lid)],
                        extra={"bataille": bid, "arme": arme} if arme else {"bataille": bid})
        self.controle.append(("journal de combat du jeu (battleLog)", n, n, f"{len(batailles)} bataille(s)"))

    # ---- quêtes
    def lire_quetes(self):
        toutes = self.sv.g.findall("questManager/quests/li")
        qs = [q for q in toutes if txt(q, "hidden") != "True" and txt(q, "hiddenInUI") != "True"]
        for q in toutes:
            if q not in qs:
                self.ids_caches.add(f"jeu-quete-{h(txt(q, 'name'), to_int(txt(q, 'appearanceTick')))}")
        for q in qs:
            nom = txt(q, "name")
            app = to_int(txt(q, "appearanceTick"))
            acc = to_int(txt(q, "acceptanceTick"))
            self.ev("jeu-quete", f"jeu-quete-{h(nom, app)}", app, "quete", f"Quête : {nom}",
                    txt(q, "description"), type_="quete",
                    extra={"acceptee": "oui" if acc and acc > 0 else "non",
                           "tickAcceptation": acc if acc and acc > 0 else None,
                           "difficulte": txt(q, "challengeRating")})
        self.controle.append(("quêtes visibles du jeu", len(qs), len(qs),
                              "des éléments cachés par le jeu ont été ignorés" if len(qs) < len(toutes) else None))

    # ---- Colony History (Cruesoe)
    def lire_colonyhistory(self):
        rec = None
        for li in self.sv.g.iter("li"):
            if li.get("Class") == "ColonyHistory.ColonyHistoryRecord":
                rec = li
                break
        if rec is None:
            self.controle.append(("Colony History", 0, 0, "mod absent de cette sauvegarde"))
            return
        entries = rec.findall("entries/li")
        occ = Counter()
        for e in entries:
            cat = txt(e, "category") or "Letter"
            kind = txt(e, "kind")
            tick = to_int(txt(e, "tick"))
            recon = txt(e, "reconstructed") == "True"
            if recon and tick == 0:
                tick = None  # date d'origine perdue
            ids = [t.text for t in e.findall("pawnIds/li")]
            noms = [t.text for t in e.findall("pawnNames/li")]
            label = txt(e, "label")
            valeur = txt(e, "value")
            if not label:
                label = {"Death": "Décès", "Arrival": "Arrivée", "Relationship": "Relation",
                         "Milestone": "Palier", "Era": "Ère"}.get(cat, cat)
                if kind:
                    label += f" ({kind})"
                if valeur:
                    label += f" : {valeur}"
                if noms:
                    label += " — " + ", ".join(noms)
            base = h(cat, kind, txt(e, "tick"), txt(e, "label"), ",".join(ids), valeur)
            occ[base] += 1
            self.ev("colonyhistory", f"ch-{base}-{occ[base]}", tick, cat.lower(),
                    label, txt(e, "text") if txt(e, "text") != label else None,
                    list(zip(ids, noms + [None] * (len(ids) - len(noms)))),
                    type_=kind, reconstruit=recon, extra={"valeur": valeur} if valeur else None)
        meta = {k: txt(rec, k) for k in ("lastEra", "wealthReached", "peakWealth", "peakPopulation")}
        self.colonyhistory_meta = meta
        self.controle.append(("Colony History", len(entries), len(entries),
                              f"{sum(1 for e in entries if txt(e, 'reconstructed') == 'True')} reconstruite(s)"))

    # ---- RimLore (Cavan)
    def lire_rimlore(self):
        comp = None
        for li in self.sv.g.iter("li"):
            if li.get("Class") == "ColonyChronicle.ChronicleComponent":
                comp = li
                break
        js_objs = None
        if self.rimlore_js:
            js_objs = lire_js_rimlore(self.rimlore_js)
            sess = [o for o in js_objs if o.get("t") == "session"]
            cid = txt(comp, "colonyId") if comp is not None else None
            if sess and cid and sess[0].get("colonyId") != cid:
                print(f"! chronicle-data.js d'une autre colonie ({sess[0].get('colony')}) : ignoré", file=sys.stderr)
                js_objs = None
        if comp is None and js_objs is None:
            self.controle.append(("RimLore", 0, 0, "mod absent de cette sauvegarde"))
            return
        n_save = len(comp.findall("entries/li")) if comp is not None else 0
        occ = Counter()
        if js_objs is not None:
            evs = [o for o in js_objs if o.get("t") == "event"]
            for o in evs:
                self._rl_event(o.get("tick"), o.get("cat"), o.get("sub"), o.get("label"), o.get("text"),
                               o.get("pawns") or [], o.get("names") or [], o.get("date"), occ, o.get("cause"))
            nb_comb = 0
            batailles = {o["id"]: o.get("name") for o in js_objs if o.get("t") == "battle"}
            for o in js_objs:
                if o.get("t") == "combat":
                    nb_comb += 1
                    cat = "mort" if o.get("kind") == "death" else "combat"
                    self.ev("rimlore-combat", f"rlc-{o.get('log')}", o.get("tick"), cat, o.get("text"),
                            None, list(zip(o.get("pawns") or [], o.get("names") or [])), type_=o.get("kind"),
                            cles=[("log", str(o.get("log")))],
                            extra={"bataille": batailles.get(o.get("battle"), o.get("battle"))},
                            date_texte=o.get("date"))
                elif o.get("t") == "snap":
                    p = o.get("pawn") or {}
                    for r in p.get("relations") or []:
                        if isinstance(r, dict) and r.get("id") in self.sv.jamais_vus:
                            r["lien"] = "arriere-plan"
                    self.etats[p.get("id")].append({"source": "rimlore", "tick": o.get("tick"),
                                                    "complet": bool(o.get("full")), "data": p})
                elif o.get("t") == "ideo":
                    self.rimlore_ideo = o.get("ideo")
            self.controle.append(("RimLore (chronicle-data.js)", len(evs) + nb_comb, len(evs) + nb_comb,
                                  f"{len(evs)} événements, {nb_comb} lignes de combat, "
                                  f"{sum(1 for o in js_objs if o.get('t') == 'snap')} instantanés de colons ; "
                                  f"{n_save} événements dans la sauvegarde"))
        else:
            for e in comp.findall("entries/li"):
                self._rl_event(to_int(txt(e, "tick")), txt(e, "category"), txt(e, "subtype"), txt(e, "label"),
                               txt(e, "text"), [x.text for x in e.findall("pawnIds/li")],
                               [x.text for x in e.findall("pawnNames/li")], txt(e, "date"), occ, None)
            self.controle.append(("RimLore (sauvegarde seule, sans chronicle-data.js)", n_save, n_save,
                                  "combats et instantanés de colons non disponibles sans chronicle-data.js"))

    def _rl_event(self, tick, cat, sub, label, text, pawns, names, date, occ, cause):
        tick = tick or None  # 0 (fichier JS) et absent (sauvegarde) = date inconnue
        base = h(tick or 0, cat, sub, label, ",".join(pawns))
        occ[base] += 1
        cles = []
        if cat == "tale" and sub:
            cles.append(("recit", sub, tick, frozenset(pawns)))
        self.ev("rimlore", f"rl-{base}-{occ[base]}", tick, cat or "note", label,
                text if text != label else None, list(zip(pawns, names + [None] * (len(pawns) - len(names)))),
                type_=sub, cles=cles, extra={"cause": cause} if cause else None, date_texte=date)

    # ---- RimStory
    def lire_rimstory(self):
        rs = None
        for li in self.sv.g.iter("li"):
            if li.get("Class") == "RimStory.Saves":
                rs = li
                break
        if rs is None:
            return
        evs = rs.findall("RS_EventsLog/li")
        for e in evs:
            cls = (e.get("Class") or "").replace("RimStory.", "")
            fac = txt(e, "RS_FactionAttacked")
            fnom = txt(self.sv.factions.get(fac), "name") if fac else None
            d = e.find("RS_DateAttacked")
            date_txt = None
            if d is not None:
                date_txt = f"{txt(d, 'RS_DateDay')} {txt(d, 'RS_DateQuadrum')} {txt(d, 'RS_DateYear')}"
            titre = f"{cls}" + (f" : {fnom or fac}" if fac else "")
            self.ev("rimstory", f"rs-{h(cls, fac, date_txt)}", None, "rimstory", titre, None, type_=cls,
                    extra={"faction": fac}, date_texte=date_txt)
        morts = [x.text for x in rs.findall("RS_DeadPawns/li")]
        self.controle.append(("RimStory", len(evs), len(evs),
                              f"{len(morts)} mort(s) listé(s), dont {sum(1 for m in morts if m in (None, 'null'))} sans nom"))

    # ---- pions suivis : colonie, prisonniers, esclaves, animaux, morts
    def lire_pions_suivis(self):
        sv = self.sv
        joueur = sv.joueur_id
        suivis = set()
        for pid, el in sv.pions.items():
            fac = txt(el, "faction")
            hote = txt(el, "guest/hostFaction")
            escl = txt(el, "guest/slaveFaction")
            if joueur and (fac == joueur or hote == joueur or escl == joueur):
                suivis.add(pid)
        for pid in self.etats:
            suivis.add(pid)
        for e in self.events:
            if e["source"] == "colonyhistory":
                for p, _ in e["pions"]:
                    if p in sv.pions and txt(sv.pions[p], "faction") == joueur:
                        suivis.add(p)
        for pid in suivis:
            el = sv.pions.get(pid)
            if el is None:
                continue
            self.pions[pid] = self._fiche(pid, el)

    def _fiche(self, pid, el):
        sv = self.sv
        court, complet = sv.nom_pion(el)
        fac = txt(el, "faction")
        mort = pid in sv.morts_ids or txt(el, "healthTracker/healthState") == "Dead"
        hote = txt(el, "guest/hostFaction")
        escl = txt(el, "guest/slaveFaction")
        if mort:
            statut = "mort"
        elif escl == sv.joueur_id:
            statut = "esclave"
        elif hote == sv.joueur_id and fac != sv.joueur_id:
            statut = "prisonnier"
        elif el.find("story") is None or el.find("skills") is None:
            statut = "animal ou mécanoïde"
        elif pid in sv.pions_monde and pid not in sv.conteneur:
            statut = "candidat de départ non retenu" if pid in sv.depart else "pion du monde (hors colonie)"
        else:
            statut = "membre"
        bio = to_int(txt(el, "ageTracker/ageBiologicalTicks"))
        naiss = to_int(txt(el, "ageTracker/birthAbsTicks"))
        f = {
            "id": pid, "court": court or pid, "complet": complet, "race": txt(el, "def"),
            "type": txt(el, "kindDef"), "genre": txt(el, "gender"), "statut": statut,
            "faction": txt(sv.factions.get(fac), "name") if fac else None,
            "ageBio": None if bio is None else round(bio / 3600000, 1),
            "anneeNaissance": None if naiss is None else 5500 + naiss // 3600000,
            "xenotype": txt(el, "genes/xenotype") or txt(el, "genes/xenotypeName"),
            "enfance": txt(el, "story/childhood"), "adulte": txt(el, "story/adulthood"),
            "traits": [(txt(t, "def"), txt(t, "degree")) for t in el.findall("story/traits/allTraits/li")],
            "competences": [(txt(s, "def"), txt(s, "level", "0"), txt(s, "passion")) for s in el.findall("skills/skills/li")],
            "relations": [],
            "ideologie": None,
            "sante": [],
            "lieu": "mort" if mort else ("carte" if txt(el, "map") not in (None, "null")
                                         else sv.conteneur.get(pid, "hors carte")),
        }
        for r in el.findall("social/directRelations/li"):
            autre = strip_thing(txt(r, "otherPawn"))
            f["relations"].append((txt(r, "def"), autre, self.nom(autre) if autre else None, txt(r, "startTicks")))
        ide = sv.ideos.get(txt(el, "ideo/ideo"))
        if ide is not None:
            f["ideologie"] = txt(ide, "name")
        for hd in el.findall("healthTracker/hediffSet/hediffs/li"):
            d = txt(hd, "def")
            if txt(hd, "visible") == "False":
                continue  # état de santé que le jeu ne montre pas encore
            if d in (None, "BloodLoss") or hd.get("Class") == "Hediff_Injury" and txt(hd, "isPermanent") != "True":
                continue
            part = txt(hd, "part/index")
            f["sante"].append(d + (f" (partie {part})" if part else "") + (" permanent" if txt(hd, "isPermanent") == "True" else ""))
        self.etats[pid].append({"source": "sauvegarde", "tick": sv.ticks, "complet": True,
                                "data": {"competences": f["competences"], "traits": f["traits"],
                                         "sante": f["sante"], "statut": statut,
                                         "relations": [(a, b) for a, _, b, _ in f["relations"]]}})
        return f

    # ---- données globales
    def globales(self):
        sv = self.sv
        g = {}
        g["factions"] = []
        rel = {}
        if sv.joueur is not None:
            for r in sv.joueur.findall("relations/li"):
                rel[txt(r, "other")] = (txt(r, "kind") or "Neutral", txt(r, "goodwill") or "0")
        for fid, f in sv.factions.items():
            if fid == sv.joueur_id:
                continue
            k, gw = rel.get(fid, ("?", "?"))
            g["factions"].append({"id": fid, "nom": txt(f, "name"), "def": txt(f, "def"),
                                  "relation": k, "bienveillance": gw})
        ids = set()
        if sv.joueur is not None:
            ids.add(txt(sv.joueur, "ideos/primaryIdeo"))
            ids.update(x.text for x in sv.joueur.findall("ideos/ideosMinor/li"))
        for pid in self.pions:
            ids.add(txt(sv.pions[pid], "ideo/ideo"))
        g["ideologies"] = []
        for iid in ids:
            i = sv.ideos.get(iid)
            if i is None:
                continue
            g["ideologies"].append({"id": iid, "nom": txt(i, "name"), "membre": txt(i, "memberName"),
                                    "culture": txt(i, "culture"), "description": nettoie(txt(i, "description")),
                                    "principale": iid == txt(sv.joueur, "ideos/primaryIdeo"),
                                    "memes": [m.text for m in i.findall("memes/li")],
                                    "preceptes": [txt(p, "def") for p in i.findall("precepts/li")]})
        g["lieux"] = []
        for wo in sv.g.findall("world/worldObjects/worldObjects/li"):
            if txt(wo, "faction") == sv.joueur_id:
                g["lieux"].append({"classe": (wo.get("Class") or "").split(".")[-1], "def": txt(wo, "def"),
                                   "nom": txt(wo, "nameInt") or txt(wo, "name"), "tuile": txt(wo, "tile")})
        g["vaisseau"] = txt(sv.g, "world/lastGravshipName")
        g["series"] = {}
        for grp in sv.g.findall("history/autoRecorderGroups/li"):
            gd = txt(grp, "def")
            if gd == "Debug":
                continue
            for rec in grp.findall("recorders/li"):
                raw = None
                try:
                    if rec.find("records") is not None and rec.findtext("records"):
                        raw = base64.b64decode("".join(rec.findtext("records").split()))
                    elif rec.find("recordsDeflate") is not None and rec.findtext("recordsDeflate"):
                        raw = zlib.decompress(base64.b64decode("".join(rec.findtext("recordsDeflate").split())), -15)
                except Exception:
                    raw = None
                if raw:
                    g["series"][txt(rec, "def")] = list(struct.unpack("<%df" % (len(raw) // 4), raw[:len(raw) // 4 * 4]))
        g["colonyhistory"] = getattr(self, "colonyhistory_meta", None)
        g["rimloreIdeo"] = getattr(self, "rimlore_ideo", None)
        return g


def lire_js_rimlore(chemin):
    if os.path.isdir(chemin):
        chemin = os.path.join(chemin, "chronicle-data.js")
    objs = []
    with open(chemin, encoding="utf-8") as f:
        for ligne in f:
            m = re.match(r"\s*C\((\{.*\})\);?\s*$", ligne)
            if m:
                try:
                    objs.append(json.loads(m.group(1)))
                except json.JSONDecodeError:
                    pass
    return objs


# ----------------------------------------------------------------- dédoublonnage
def nom_quete(e):
    """Nom de la quête annoncée par une lettre ou décrite par le jeu (texte après « : »)."""
    if e["source"] == "jeu-quete" or e["type"] == "NewQuest" or (e["categorie"] in ("letter", "lettre")):
        return norm((e["titre"] or "").split(":", 1)[-1])
    return None


def meme_fait(a, b):
    """Compare deux entrées de sources différentes : "sur", "probable" ou None."""
    # 1. identifiant commun donné par le jeu
    logs_a = {c for c in a.get("cles") or [] if c[0] == "log"}
    logs_b = {c for c in b.get("cles") or [] if c[0] == "log"}
    if logs_a and logs_b:
        return "sur" if logs_a & logs_b else None
    ta, tb = a["tick"], b["tick"]
    pa, pb = {p for p, _ in a["pions"] if p}, {p for p, _ in b["pions"] if p}
    # 2. même récit : type, tick et personnages identiques
    ra = {c for c in a.get("cles") or [] if c[0] == "recit"}
    rb = {c for c in b.get("cles") or [] if c[0] == "recit"}
    if ra and rb:
        return "sur" if ra & rb and ta is not None else None
    # 3. arrivée du même personnage : Colony History la note jusqu'à une heure après RimLore
    arr = {"arrival", "joined"}
    if (a["categorie"] or "").lower() in arr and (b["categorie"] or "").lower() in arr:
        proche = ta is not None and tb is not None and abs(ta - tb) <= TOLERANCE_TICKS
        return "sur" if pa and pa == pb and proche else None
    # 4. quête et lettre qui l'annonce : même tick, même nom
    if (a["source"] == "jeu-quete") != (b["source"] == "jeu-quete"):
        return "sur" if ta is not None and ta == tb and nom_quete(a) and nom_quete(a) == nom_quete(b) else None
    # 5. même titre
    if not norm(a["titre"]) or norm(a["titre"]) != norm(b["titre"]):
        return None
    if ta is not None and tb is not None and ta != tb:
        return None  # le même message revient souvent : un autre tick est un autre fait
    if pa and pb and not (pa <= pb or pb <= pa):
        return None
    if ta is None or tb is None:
        return "probable"
    xa, xb = norm(a["texte"]), norm(b["texte"])
    if not xa or not xb or xa in xb or xb in xa or SequenceMatcher(None, xa, xb, False).ratio() >= 0.6:
        return "sur"
    return "probable"


def marquer_doublons(events):
    """Rattache chaque entrée à l'entrée principale qui décrit le même fait.

    doublonDe         : même fait prouvé, les détails seront fusionnés
    doublonProbableDe : même titre mais preuve insuffisante, rien n'est fusionné
    Une entrée principale n'absorbe qu'une entrée par source.
    """
    rang = {s: i for i, s in enumerate(PRIORITE)}
    ordre = sorted(events, key=lambda e: (rang.get(e["source"], 99), e["tick"] if e["tick"] is not None else -1))
    par_tick, par_titre, par_pion = defaultdict(list), defaultdict(list), defaultdict(list)
    par_log = defaultdict(list)
    pris = defaultdict(set)
    probables = []
    for e in ordre:
        e["doublonDe"] = e["doublonProbableDe"] = None
        arrivee = (e["categorie"] or "").lower() in ("arrival", "joined")
        logs = [c for c in e.get("cles") or [] if c[0] == "log"]
        cands = list(par_tick[e["tick"]]) if e["tick"] is not None else []
        for c in logs:
            cands += par_log[c]
        if arrivee:
            for p, _ in e["pions"]:
                cands += par_pion[p]
        sure = [p for p in cands if p["source"] != e["source"] and e["source"] not in pris[p["id"]]
                and meme_fait(p, e) == "sur"]
        if sure:
            # plusieurs candidats au même tick : garder le texte le plus proche
            cible = max(sure, key=lambda p: SequenceMatcher(None, norm(p["texte"]) or "", norm(e["texte"]) or "", False).ratio())
            e["doublonDe"] = cible["id"]
            pris[cible["id"]].add(e["source"])
            continue
        if e["tick"] is not None:
            par_tick[e["tick"]].append(e)
        for c in logs:
            par_log[c].append(e)
        if arrivee:
            for p, _ in e["pions"]:
                par_pion[p].append(e)
        par_titre[norm(e["titre"])].append(e)
        probables.append(e)
    for e in probables:  # second passage, une fois toutes les preuves épuisées
        for p in par_titre[norm(e["titre"])]:
            if p is not e and rang.get(p["source"], 99) < rang.get(e["source"], 99) and not p["doublonProbableDe"] \
                    and e["source"] not in pris[p["id"]] and meme_fait(p, e) == "probable":
                e["doublonProbableDe"] = p["id"]
                pris[p["id"]].add(e["source"])
                break


def fusionner_fait(principal, autres):
    """Réunit les détails de toutes les sources d'un même fait, avec leur origine."""
    f = {"tick": principal["tick"], "texte": principal["texte"], "complements": [], "pions": [], "infos": []}
    vus, textes = {}, [norm(principal["titre"]), norm(principal["texte"])]
    for e in [principal] + autres:
        if f["tick"] is None:
            f["tick"] = e["tick"]
        x = norm(e["texte"])
        if x and not f["texte"]:
            f["texte"] = e["texte"]
            textes.append(x)
        elif x and not any(x in t for t in textes if t):
            f["complements"].append((e["source"], e["texte"]))
            textes.append(x)
        for p, n in e["pions"]:
            if p and p not in vus:
                vus[p] = n
                f["pions"].append((p, n))
        for k, v in (e.get("extra") or {}).items():
            if v not in (None, "") and (k, str(v)) not in [(a, b) for a, b, _ in f["infos"]]:
                f["infos"].append((k, str(v), e["source"]))
    return f


def qualifier(events, annuaire, premier_membre):
    """Écarte du récit les faits que le joueur n'a pas vécus.

    narratif = "hors-recit" : relation, décès ou arrivée d'un personnage jamais vu et sans témoin
    narratif = "retour"     : « a rejoint la colonie » alors que le pion en était déjà membre
    """
    temoins = Counter()
    for e in events:
        if (e["categorie"] or "").lower() not in CATEGORIES_A_VERIFIER:
            temoins.update({p for p, _ in e["pions"] if p})
    for e in events:
        e["narratif"] = None
        if (e["categorie"] or "").lower() not in CATEGORIES_A_VERIFIER:
            continue
        ids = [p for p, _ in e["pions"] if p]
        if any((annuaire.get(p) or {}).get("vu") != "oui" and not temoins[p] for p in ids):
            e["narratif"] = "hors-recit"
        elif e["type"] == "Joined" or e["categorie"] == "joined":
            if ids and e["tick"] is not None and all(premier_membre.get(p, e["tick"]) < e["tick"] for p in ids):
                e["narratif"] = "retour"


def rang_causal(e):
    """Ordre des entrées qui portent le même tick : la cause avant la conséquence."""
    t, cat = e["type"] or "", (e["categorie"] or "").lower()
    if t in ("Raid", "MajorThreat") or cat in ("lettre", "letter", "dialogue", "archive"):
        return 0   # annonce
    if t in ("miss", "RangedFire", "Conversation", "Chitchat"):
        return 1   # tir, début d'échange
    if t in ("hit", "RangedImpact", "MeleeCombat", "ExplosionImpact", "DamageTaken"):
        return 2   # impact
    if t == "Wounded":
        return 3
    if cat in ("mort", "death") or t in ("Hunted", "KilledCapacity"):
        return 5
    if t in ("down", "Downed", "StateTransition"):
        return 4
    if cat == "message":
        return 7   # alerte ou bilan
    return 6       # conséquence, souvenir, autre


# ----------------------------------------------------------------- chronique (fusion + écriture)
class Chronique:
    def __init__(self, dossier):
        self.dossier = dossier
        self.fichier = os.path.join(dossier, "chronique.xml")
        self.events = {}
        self.annuaire = {}
        self.pions = {}
        self.etats = defaultdict(list)
        self.extractions = []
        self.partie_id = None
        self.colonie = None
        self.globales = {}
        if os.path.exists(self.fichier):
            self._charger()

    def _charger(self):
        r = parse_xml(self.fichier)
        self.partie_id = r.get("partie")
        self.colonie = r.get("colonie")
        for x in r.findall("extractions/extraction"):
            self.extractions.append(dict(x.attrib))
        for ev in r.findall("evenements/evenement"):
            # un fait fusionné garde ses entrées d'origine dans <sources> : ce sont elles qu'on relit
            for e in ev.findall("sources/source") or [ev]:
                d = self._lire_entree(e)
                self.events[d["id"]] = d
        for p in r.findall("annuaire/pion"):
            self.annuaire[p.get("id")] = {k: p.get(k) for k in ("court", "complet", "race", "factionNom", "vu")}
        for p in r.findall("pions/pion"):
            self.pions[p.get("id")] = p  # élément brut, remplacé si le pion est revu
            for et in p.findall("etats/etat"):
                self.etats[p.get("id")].append(et)
        gl = r.find("globales")
        if gl is not None:
            self.globales_xml = gl

    @staticmethod
    def _lire_entree(e):
        d = {"id": e.get("id"), "source": e.get("source"), "tick": to_int(e.get("tick")),
             "categorie": e.get("categorie"), "type": e.get("type"), "titre": txt(e, "titre"),
             "texte": txt(e, "texte"), "reconstruit": e.get("reconstruit") == "oui",
             "pions": [(p.get("id"), p.text) for p in e.findall("pions/pion")],
             "extra": {x.get("nom"): x.text for x in e.findall("info")},
             "dateTexte": e.get("dateTexte"), "premiere": e.get("premiereExtraction"),
             "derniere": e.get("derniereExtraction"), "cles": []}
        if d["type"] and (d["source"] == "jeu-recit" or d["source"] == "rimlore" and d["categorie"] == "tale"):
            d["cles"] = [("recit", d["type"], d["tick"], frozenset(p for p, _ in d["pions"] if p))]
        elif e.get("logID"):
            d["cles"] = [("log", e.get("logID"))]
        return d

    def _ecrire_entree(self, parent, balise, e):
        """Écrit une entrée telle que sa source la donne."""
        att = {"id": e["id"], "source": e["source"], "categorie": e["categorie"] or ""}
        if e["type"]:
            att["type"] = e["type"]
        if e["tick"] is not None:
            att["tick"] = str(e["tick"])
            att["date"] = self.cal.date(e["tick"])
        if e.get("dateTexte"):
            att["dateTexte"] = e["dateTexte"]
        if e["reconstruit"]:
            att["reconstruit"] = "oui"
        for c in e.get("cles") or []:
            if c[0] == "log":
                att["logID"] = str(c[1])
        att["premiereExtraction"] = str(e.get("premiere") or "")
        att["derniereExtraction"] = str(e.get("derniere") or "")
        el = ET.SubElement(parent, balise, att)
        ET.SubElement(el, "titre").text = e["titre"]
        if e.get("texte"):
            ET.SubElement(el, "texte").text = e["texte"]
        self._ecrire_pions_cites(el, e["pions"])
        for k, v in (e.get("extra") or {}).items():
            if v not in (None, ""):
                ET.SubElement(el, "info", {"nom": k}).text = str(v)
        return el

    def _ecrire_pions_cites(self, el, pions):
        if any(p for p, _ in pions):
            pp = ET.SubElement(el, "pions")
            for p, n in pions:
                if p:
                    ET.SubElement(pp, "pion", {"id": p}).text = n or self.annuaire.get(p, {}).get("court") or p

    def fusionner(self, ext, nom_fichier):
        sv = ext.sv
        if self.partie_id and self.partie_id != sv.partie_id:
            raise ValueError(f"partie différente ({sv.nom_colonie}, id {sv.partie_id}) de celle du dossier "
                             f"({self.colonie}, id {self.partie_id})")
        self.partie_id = sv.partie_id
        self.colonie = sv.nom_colonie
        num = str(len(self.extractions) + 1)
        nouveaux = 0
        for i in ext.ids_caches:
            self.events.pop(i, None)
        for e in ext.events:
            vieux = self.events.get(e["id"])
            e["premiere"] = vieux["premiere"] if vieux else num
            e["derniere"] = num
            if not vieux:
                nouveaux += 1
            self.events[e["id"]] = e
        for pid, a in ext.annuaire.items():
            deja = (self.annuaire.get(pid) or {}).get("vu")
            self.annuaire[pid] = {"court": a["court"], "complet": a["complet"], "race": a["race"],
                                  "factionNom": a["factionNom"],
                                  "vu": "oui" if deja == "oui" else a.get("vu") or deja}  # vu un jour = vu
        # une sauvegarde plus ancienne que la dernière extraction n'écrase pas les fiches à jour
        plus_recente = max([to_int(x.get("ticksJeu")) or 0 for x in self.extractions] + [-1])
        a_jour = sv.ticks >= plus_recente
        self.ext_pions = getattr(self, "ext_pions", {})
        if a_jour:
            self.ext_pions.update(ext.pions)
        else:
            for pid, f in ext.pions.items():
                if pid not in self.pions and pid not in self.ext_pions:
                    self.ext_pions[pid] = f
        self.ext_etats = getattr(self, "ext_etats", defaultdict(list))
        for pid, lst in ext.etats.items():
            self.ext_etats[pid].extend(lst)
        if a_jour or not self.globales:
            self.globales = ext.globales()
        self.cal = ext.cal
        self.extractions.append({"numero": num, "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                                 "sauvegarde": nom_fichier, "ticksJeu": str(sv.ticks),
                                 "dateJeu": sv.cal.date(sv.ticks), "versionJeu": sv.version or "",
                                 "nouveauxEvenements": str(nouveaux)})
        return nouveaux

    # ---- écriture XML
    def ecrire(self):
        os.makedirs(self.dossier, exist_ok=True)
        evs = list(self.events.values())
        marquer_doublons(evs)
        premier = {}  # premier tick où une sauvegarde montre le pion comme membre
        for pid, lst in self.etats.items():
            for et in lst:
                if et.get("source") == "sauvegarde" and txt(et, "donnees/statut") == "membre":
                    premier[pid] = min(premier.get(pid, 1 << 60), to_int(et.get("tick")) or 0)
        for pid, lst in getattr(self, "ext_etats", {}).items():
            for st in lst:
                if st["source"] == "sauvegarde" and st["data"].get("statut") == "membre":
                    premier[pid] = min(premier.get(pid, 1 << 60), st["tick"] or 0)
        qualifier(evs, self.annuaire, premier)
        groupes = defaultdict(list)
        for e in evs:
            if e["doublonDe"]:
                groupes[e["doublonDe"]].append(e)
        evs = [e for e in evs if not e["doublonDe"]]  # un fait = une entrée
        for e in evs:
            autres = sorted(groupes[e["id"]], key=lambda x: PRIORITE.index(x["source"]) if x["source"] in PRIORITE else 99)
            e["_autres"], e["_fait"] = autres, fusionner_fait(e, autres)
            e["_tickEmprunte"] = e["_fait"]["tick"] if e["tick"] is None else None
        def tick_eff(e):
            return e["tick"] if e["tick"] is not None else e.get("_tickEmprunte")
        evs.sort(key=lambda e: (tick_eff(e) is None, tick_eff(e) or 0, rang_causal(e),
                                PRIORITE.index(e["source"]) if e["source"] in PRIORITE else 99))
        racine = ET.Element("chroniqueRimWorld", {"format": FORMAT_VERSION, "partie": self.partie_id or "",
                                                  "colonie": self.colonie or ""})
        xs = ET.SubElement(racine, "extractions")
        for x in self.extractions:
            ET.SubElement(xs, "extraction", {k: v for k, v in x.items() if v is not None})
        self._ecrire_globales(racine)
        self._ecrire_pions(racine)
        an = ET.SubElement(racine, "annuaire")
        for pid in sorted(self.annuaire):
            a = self.annuaire[pid]
            ET.SubElement(an, "pion", {"id": pid, **{k: str(v) for k, v in a.items() if v}})
        ee = ET.SubElement(racine, "evenements")
        for e in evs:
            f, autres = e["_fait"], e["_autres"]
            el = self._ecrire_entree(ee, "evenement", {**e, "texte": f["texte"], "pions": f["pions"], "extra": {}})
            if e.get("_tickEmprunte") is not None:
                el.set("tickDeduit", str(e["_tickEmprunte"]))
                el.set("date", self.cal.date(e["_tickEmprunte"]))
            if e.get("doublonProbableDe"):
                el.set("doublonProbableDe", e["doublonProbableDe"])
            if e.get("narratif"):
                el.set("narratif", e["narratif"])
            for s, x in f["complements"]:
                ET.SubElement(el, "complement", {"source": s}).text = x
            for k, v, s in f["infos"]:
                ET.SubElement(el, "info", {"nom": k, "source": s}).text = v
            if autres:
                ss = ET.SubElement(el, "sources")
                for x in [e] + autres:
                    self._ecrire_entree(ss, "source", x)
        arbre = ET.ElementTree(racine)
        tmp = self.fichier + ".tmp"
        if _LXML:
            arbre.write(tmp, encoding="utf-8", xml_declaration=True, pretty_print=True)
        else:
            ET.indent(arbre)
            arbre.write(tmp, encoding="utf-8", xml_declaration=True)
        os.replace(tmp, self.fichier)
        self.evs_tries = evs
        return evs

    def _ecrire_globales(self, racine):
        g = self.globales
        if not g and hasattr(self, "globales_xml"):
            racine.append(self.globales_xml)
            return
        gl = ET.SubElement(racine, "globales")
        if g.get("vaisseau"):
            ET.SubElement(gl, "vaisseau").text = g["vaisseau"]
        li = ET.SubElement(gl, "lieux")
        for l in g.get("lieux", []):
            ET.SubElement(li, "lieu", {k: str(v) for k, v in l.items() if v})
        ch = g.get("colonyhistory")
        if ch:
            ET.SubElement(gl, "colonyHistory", {k: str(v) for k, v in ch.items() if v})
        ids = ET.SubElement(gl, "ideologies")
        for i in g.get("ideologies", []):
            el = ET.SubElement(ids, "ideologie", {"id": i["id"], "nom": i["nom"] or "", "membre": i["membre"] or "",
                                                  "culture": i["culture"] or "",
                                                  "principale": "oui" if i["principale"] else "non"})
            if i["description"]:
                ET.SubElement(el, "description").text = i["description"]
            m = ET.SubElement(el, "memes")
            for x in i["memes"]:
                ET.SubElement(m, "meme").text = x
            p = ET.SubElement(el, "preceptes")
            for x in i["preceptes"]:
                ET.SubElement(p, "precepte").text = x
        if g.get("rimloreIdeo"):
            json_vers_xml(gl, "ideologieRimLore", g["rimloreIdeo"])
        fs = ET.SubElement(gl, "factions")
        for f in g.get("factions", []):
            ET.SubElement(fs, "faction", {k: str(v) for k, v in f.items() if v is not None})
        se = ET.SubElement(gl, "series", {"note": "un point environ tous les 30 000 ticks (½ jour) ; "
                                                  "le jeu espace les points sur les longues parties"})
        for nom, vals in g.get("series", {}).items():
            ET.SubElement(se, "serie", {"nom": nom}).text = " ".join(f"{v:.0f}" if abs(v) >= 10 else f"{v:.2f}" for v in vals)

    def _ecrire_pions(self, racine):
        pe = ET.SubElement(racine, "pions")
        ext_pions = getattr(self, "ext_pions", {})
        ext_etats = getattr(self, "ext_etats", {})
        tous = set(self.pions) | set(ext_pions)
        for pid in sorted(tous):
            if pid in ext_pions:
                f = ext_pions[pid]
                el = ET.SubElement(pe, "pion", {k: str(f[k]) for k in ("id", "court", "complet", "race", "type",
                                                                        "genre", "statut", "faction", "ageBio",
                                                                        "anneeNaissance", "xenotype", "ideologie",
                                                                        "lieu") if f.get(k) is not None})
                hist = ET.SubElement(el, "histoire", {"enfance": f["enfance"] or "", "adulte": f["adulte"] or ""})
                tr = ET.SubElement(el, "traits")
                for d, deg in f["traits"]:
                    ET.SubElement(tr, "trait", {"def": d or "", **({"degre": deg} if deg else {})})
                co = ET.SubElement(el, "competences")
                for d, lv, pa in f["competences"]:
                    ET.SubElement(co, "competence", {"def": d or "", "niveau": lv or "0", **({"passion": pa} if pa else {})})
                re_ = ET.SubElement(el, "relations")
                for d, autre, nom, st in f["relations"]:
                    fond = (self.annuaire.get(autre) or {}).get("vu") != "oui"
                    ET.SubElement(re_, "relation", {"def": d or "", "avec": autre or "", "nom": nom or "",
                                                    **({"lien": "arriere-plan"} if fond else {}),
                                                    **({"depuisTick": st} if st else {})})
                sa = ET.SubElement(el, "sante")
                for s in f["sante"]:
                    ET.SubElement(sa, "etat").text = s
                ancien = self.pions.get(pid)
                anciens_etats = list(self.etats.get(pid, []))
            else:
                el = self.pions[pid]
                for c in list(el):
                    if c.tag == "etats":
                        el.remove(c)
                pe.append(el)
                anciens_etats = list(self.etats.get(pid, []))
            ets = ET.SubElement(el, "etats")
            vus = set()
            dernier_sauv = None
            for et in anciens_etats:
                cle = (et.get("source"), et.get("tick"))
                if cle in vus:
                    continue
                vus.add(cle)
                ets.append(et)
                if et.get("source") == "sauvegarde":
                    dernier_sauv = et
            for st in sorted(ext_etats.get(pid, []), key=lambda s: s["tick"] or 0):
                cle = (st["source"], str(st["tick"]))
                if cle in vus:
                    continue
                if st["source"] == "sauvegarde" and dernier_sauv is not None and \
                        dernier_sauv.get("empreinte") == h(json.dumps(st["data"], sort_keys=True, default=str)):
                    continue  # rien n'a changé depuis le dernier état enregistré
                vus.add(cle)
                emp = h(json.dumps(st["data"], sort_keys=True, default=str))
                att = {"source": st["source"], "tick": str(st["tick"]),
                       "date": self.cal.date(st["tick"]) if st["tick"] is not None else ""}
                if st["source"] == "sauvegarde":
                    att["empreinte"] = emp
                if not st["complet"]:
                    att["partiel"] = "oui"
                x = ET.SubElement(ets, "etat", att)
                if st["source"] == "sauvegarde":
                    dernier_sauv = x
                json_vers_xml(x, "donnees", st["data"])

    # ---- écriture Markdown
    def ecrire_md(self):
        evs = [e for e in self.evs_tries if not e.get("doublonProbableDe") and e.get("narratif") != "hors-recit"]
        L = []
        derniere = self.extractions[-1] if self.extractions else {}
        L.append(f"# Chronique — {self.colonie}\n")
        L.append(f"Partie `{self.partie_id}` · {len(self.extractions)} extraction(s) · "
                 f"dernière : {derniere.get('sauvegarde')} ({derniere.get('dateJeu')}), le {derniere.get('date')}\n")
        L.append("Dates de jeu calculées depuis les ticks, à ±1 jour près (quadrums : Aprimay = avrimai, "
                 "Jugust = juilloût, Septober, Decembary).\n")
        pions = {k: v for k, v in getattr(self, "ext_pions", {}).items()
                 if (self.annuaire.get(k) or {}).get("vu") == "oui" and not v["statut"].startswith("candidat")}
        if pions:
            L.append("## Membres et proches de la colonie\n")
            L.append("| Nom | Nom complet | Statut | Âge | Xénotype | Traits (noms internes) | Lieu |")
            L.append("|---|---|---|---|---|---|---|")
            for p in sorted(pions.values(), key=lambda p: (p["statut"], p["court"] or "")):
                L.append(f"| {p['court']} | {p['complet'] or ''} | {p['statut']} | {p['ageBio'] or ''} | {p['xenotype'] or ''} | "
                         f"{', '.join(d for d, _ in p['traits'] if d)} | {p['lieu']} |")
            L.append("")
        ico = {"lettre": "📜", "letter": "📜", "message": "✉️", "dialogue": "🗨️", "recit": "📖", "tale": "📖",
               "social": "💬", "combat": "⚔️", "mort": "☠️", "death": "☠️", "quete": "🎯", "research": "🔬",
               "arrival": "👤", "joined": "👤", "relationship": "❤️", "milestone": "🏆", "era": "🏛️",
               "rimstory": "📕", "note": "📝", "archive": "🗂️"}
        L.append("## Chronologie\n")
        L.append("Légende : " + " · ".join(f"{v} {k}" for k, v in [
            ("lettre", "📜"), ("message", "✉️"), ("dialogue", "🗨️"), ("récit", "📖"), ("social", "💬"),
            ("combat", "⚔️"), ("mort", "☠️"), ("quête", "🎯"), ("recherche", "🔬"), ("arrivée", "👤"),
            ("relation", "❤️"), ("palier", "🏆"), ("ère", "🏛️"), ("RimStory", "📕"), ("note", "📝"), ("archive", "🗂️")]) + "\n")
        jour_cour = "§"
        sans_date = []
        for e in evs:
            t = e["tick"] if e["tick"] is not None else e.get("_tickEmprunte")
            if t is None:
                sans_date.append(e)
                continue
            j = self.cal.jour(t)
            if j != jour_cour:
                L.append(f"\n### {j}\n")
                jour_cour = j
            L.append(self._ligne_md(e, ico))
        if sans_date:
            L.append("\n### Date inconnue (reconstruit ou non daté)\n")
            for e in sans_date:
                L.append(self._ligne_md(e, ico))
        with open(os.path.join(self.dossier, "chronique.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(L) + "\n")

    @staticmethod
    def _ligne_md(e, ico):
        i = ico.get((e["categorie"] or "").lower(), "•")
        t = (e["titre"] or "").replace("\n", " ")
        if len(t) > 220:
            t = t[:217] + "…"
        extra = " *(reconstruit)*" if e["reconstruit"] else ""
        if e.get("narratif") == "retour":
            extra += " *(retour : déjà membre de la colonie)*"
        details = []
        for k, v, _ in e["_fait"]["infos"]:
            if k in DETAILS_MD and v not in ("None", "null"):
                details.append(f"{DETAILS_MD[k]} : " + (f"{float(v):.0f} °C" if k == "temperature" else v))
        if details:
            extra += f" *({' ; '.join(details)})*"
        return f"- {i} {t}{extra}"


# ----------------------------------------------------------------- rapport
def rapport(chron, exts, nouveaux_total, dossier):
    L = [f"Extraction du {datetime.datetime.now():%Y-%m-%d %H:%M} — colonie {chron.colonie} (partie {chron.partie_id})", ""]
    for ext, nom, nouv in exts:
        L.append(f"== {nom} : {ext.sv.cal.date(ext.sv.ticks)}, RimWorld {ext.sv.version}, {nouv} nouvel(s) événement(s)")
        for src, dispo, pris, rem in ext.controle:
            etat = "OK" if dispo == pris else "ÉCART"
            L.append(f"  [{etat}] {src} : {pris}/{dispo}" + (f" — {rem}" if rem else ""))
        L.append(f"  pions suivis : {len(ext.pions)} ; annuaire : {len(ext.annuaire)} pions")
        mods = [n for i, n in ext.sv.mods if re.search(r"history|rimlore|rimstory|chronicle|diary|epitaph|talelog|rimlogging", ((i or "") + (n or "")).replace(" ", ""), re.I)]
        L.append(f"  mods d'historique ou de journal détectés : {', '.join(mods) or 'aucun'}")
    evs = list(chron.events.values())
    L.append("")
    fusion = sum(1 for e in evs if e.get("doublonDe"))
    L.append(f"Chronique cumulée : {len(evs)} entrées lues, {len(evs) - fusion} faits après fusion ; "
             f"{nouveaux_total} nouvelle(s) entrée(s) dans cette extraction")
    L.append(f"  fusionnées (même fait prouvé) : {fusion} ; "
             f"doublons probables non fusionnés : {sum(1 for e in evs if e.get('doublonProbableDe'))}")
    par_src = Counter(e["source"] for e in evs)
    L.append("  par source : " + ", ".join(f"{k} {v}" for k, v in sorted(par_src.items())))
    sans = sum(1 for e in evs if e["tick"] is None and not e.get("doublonDe") and e.get("_tickEmprunte") is None)
    L.append(f"  entrées principales sans date : {sans}")
    hors = [e for e in evs if e.get("narratif") == "hors-recit"]
    L.append(f"  hors récit (personnages jamais vus) : {len(hors)} ; "
             f"retours de membres : {sum(1 for e in evs if e.get('narratif') == 'retour')}")
    texte = "\n".join(L)
    with open(os.path.join(dossier, "rapport-extraction.txt"), "w", encoding="utf-8") as f:
        f.write(texte + "\n")
    return texte


def lire_ticks(chemin):
    """Lit ticksGame en parcourant le fichier, sans le charger en entier."""
    with open(chemin, encoding="utf-8-sig", errors="replace") as f:
        for ligne in f:
            m = re.search(r"<ticksGame>(\d+)</ticksGame>", ligne)
            if m:
                return int(m.group(1))
    return 0


# ----------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description="Extrait l'histoire d'une colonie RimWorld.")
    ap.add_argument("sauvegardes", nargs="+", help="fichiers .rws d'une même partie")
    ap.add_argument("--out", required=True, help="dossier de sortie (créé si absent)")
    ap.add_argument("--rimlore", help="chronicle-data.js de RimLore, ou son dossier")
    ap.add_argument("--force", action="store_true", help="accepter une partie différente de celle du dossier")
    a = ap.parse_args(argv)

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import interactions as social  # ici et non en tête : interactions importe ce fichier
    chron = Chronique(a.out)
    if a.force:
        chron.partie_id = None
    # ordre chronologique de jeu, lu sans charger les fichiers entiers en mémoire
    chemins = sorted(a.sauvegardes, key=lire_ticks)
    exts = []
    total = 0
    for i, p in enumerate(chemins):
        sv = Sauvegarde(p)
        rl = a.rimlore if i == len(chemins) - 1 else None  # le JS correspond à l'état le plus récent
        ext = Extraction(sv, rl).run()
        try:
            n = chron.fusionner(ext, os.path.basename(sv.path))
        except ValueError as err:
            print(f"! {os.path.basename(sv.path)} ignorée : {err}", file=sys.stderr)
            continue
        total += n
        exts.append((ext, os.path.basename(sv.path), n))
        social.enregistrer(sv, os.path.basename(sv.path), a.out)
        # libérer l'arbre XML avant la sauvegarde suivante
        sv.root = sv.g = sv.joueur = None
        sv.pions, sv.factions, sv.ideos = {}, {}, {}
    if not exts:
        print("Aucune sauvegarde extraite.", file=sys.stderr)
        return 2
    chron.ecrire()
    chron.ecrire_md()
    print(rapport(chron, exts, total, a.out))
    couv = social.texte_couverture(a.out)
    print(couv)
    with open(os.path.join(a.out, "rapport-extraction.txt"), "a", encoding="utf-8") as f:
        f.write(couv + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
