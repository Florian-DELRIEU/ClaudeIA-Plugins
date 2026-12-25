#!/usr/bin/env python3
"""vues.py — les versions lisibles et exploitables d'une chronique, tirées du seul chronique.xml.

Ajoute à chaque fait un type commun (nature), une importance (1 à 3), le rôle et le sexe des
personnages et un résumé en français, puis écrit :
  chronique.md       index court : colons et faits majeurs
  chronologie/*.md   un fichier par quadrum : heures, phrases, textes des lettres
  colons/*.md        une fiche par colon
  evenements.csv     un fait par ligne, TOUS les faits (colonne « masque » : pourquoi un fait
                     n'apparaît pas dans les fichiers lisibles)
Rien n'est retiré de chronique.xml : « masqué » ne concerne que les fichiers lisibles.

Usage (sans sauvegarde, régénère tout depuis la chronique) :  vues.py DOSSIER
"""
import csv, json, os, re, sys, unicodedata
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rimworld_history as R  # noqa: E402
import traductions as T  # noqa: E402

NATURES = {  # type commun -> (icône, libellé)
    "mort": ("☠️", "mort"), "a_terre": ("🩸", "à terre"), "blessure": ("🤕", "blessure"),
    "combat": ("⚔️", "combat"), "raid": ("🚨", "raid ou menace"), "crise": ("🧠", "crise mentale"),
    "arrivee": ("👤", "arrivée"), "depart": ("🚪", "départ"), "capture": ("⛓️", "capture"),
    "relation": ("❤️", "relation"), "conversation": ("🗨️", "conversation"), "social": ("💬", "échange"),
    "quete": ("🎯", "quête"), "recherche": ("🔬", "recherche"), "palier": ("🏆", "palier"),
    "lettre": ("📜", "lettre"), "message": ("✉️", "message"), "recit": ("📖", "récit"),
    "technique": ("⚙️", "technique"),
}
ORIGINE = ("colon", "ancien colon", "esclave", "prisonnier")  # rôles humains liés à la colonie
LIES = ORIGINE + ("animal de la colonie",)
COLONNES = ["tri", "date", "heure", "nature", "importance", "resume", "texte", "personnages", "roles",
            "masque", "titre_origine", "source", "type_interne", "id", "tick"]
DATE_RE = re.compile(r"(\d+) (\w+) (\d+)(?:, (\d+)h)?")


def cle_tri(date):
    """« 9 Jugust 5500, 14h » -> « 5500-Q2-J09 14h », triable comme du texte."""
    m = DATE_RE.match(date or "")
    if not m:
        return ""
    j, q, a, h = m.groups()
    num = R.QUADRUMS.index(q) + 1 if q in R.QUADRUMS else 0
    return f"{a}-Q{num}-J{int(j):02d}" + (f" {int(h):02d}h" if h is not None else "")


def date_fr(date):
    return re.sub(r"\b(Aprimay|Jugust|Septober|Decembary)\b", lambda m: T.QUADRUMS[m.group(1)], date or "")


def nom_fichier(s):
    s = unicodedata.normalize("NFC", s or "sans nom")
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", s).strip(". ") or "sans nom"


# ----------------------------------------------------------------- les personnages
class Personnages:
    def __init__(self, racine):
        self.colonie = racine.get("colonie")
        self.annuaire = {p.get("id"): p for p in racine.findall("annuaire/pion")}
        self.fiches = {p.get("id"): p for p in racine.findall("pions/pion")}
        self.rimlore = {}  # dernière fiche RimLore (noms français)
        self.statuts = defaultdict(set)
        for pid, p in self.fiches.items():
            for e in p.findall("etats/etat"):
                d = e.find("donnees")
                if d is None:
                    continue
                if e.get("source") == "rimlore":
                    self.rimlore[pid] = d
                else:
                    self.statuts[pid].add(d.findtext("statut"))
        self._roles = {}

    def nom(self, pid, defaut=None):
        a = self.annuaire.get(pid)
        n = (a.get("court") if a is not None else None) or defaut or pid
        m = re.match(r"^(\S+) \1(\d+)$", n or "")  # « Tiger Tiger83176 » : animal sans nom
        return T.race(m.group(1)) if m else n

    def vu(self, pid):
        a = self.annuaire.get(pid)
        return a is None or a.get("vu") != "non"

    def humain(self, pid):
        p = self.fiches.get(pid)
        return p is not None and len(p.findall("competences/competence")) > 0

    def role(self, pid):
        if pid not in self._roles:
            self._roles[pid] = self._role(pid)
        return self._roles[pid]

    def _role(self, pid):
        p, a = self.fiches.get(pid), self.annuaire.get(pid)
        if p is not None:
            st, chez_nous = p.get("statut") or "", p.get("faction") == self.colonie
            if not self.humain(pid):
                return "animal de la colonie" if chez_nous else "animal"
            if st == "membre":
                return "colon"
            if st in ("esclave", "prisonnier"):
                return st
            vus = self.statuts[pid]
            if "membre" in vus:
                return "ancien colon"
            if st == "mort" and chez_nous:
                return "ancien colon"
            if "prisonnier" in vus:
                return "prisonnier"
            return "étranger"
        race = a.get("race") if a is not None else None
        if race and race not in ("Human", "CreepJoiner") and not re.search(r"(?i)human", race):
            return "animal"
        return "étranger"

    def sexe(self, pid):
        for el in (self.fiches.get(pid), self.annuaire.get(pid)):
            if el is not None and el.get("genre"):
                return "F" if el.get("genre") == "Female" else "M"
        d = self.rimlore.get(pid)
        if d is not None and d.findtext("gender"):
            return "F" if d.findtext("gender") == "Female" else "M"
        return "M" if self.humain(pid) else ""  # le jeu n'écrit pas le genre masculin


# ----------------------------------------------------------------- les faits
class Fait:
    def __init__(self, el):
        self.el = el
        self.id, self.source = el.get("id"), el.get("source")
        self.cat, self.type = (el.get("categorie") or "").lower(), el.get("type") or ""
        self.tick = R.to_int(el.get("tick") or el.get("tickDeduit"))
        self.date = el.get("date") or ""
        self.titre = (el.findtext("titre") or "").replace("\n", " ").strip()
        self.texte = (el.findtext("texte") or "").strip()
        self.pions = [(p.get("id"), p.text) for p in el.findall("pions/pion")]
        self.complements = [(c.text or "").strip() for c in el.findall("complement")]
        self.infos = {i.get("nom"): i.text for i in el.findall("info")}
        self.nature, self.importance, self.masque, self.resume = "recit", 1, "", ""


def nature_de(f):
    t, c = f.type, f.cat
    if t.startswith("RealRuins") or t in ("SilentInput", "RejectInput") or c == "note" \
            or re.match(r"(?i)(loaded preset|enregistré sous)", f.titre):
        return "technique"
    if c in ("mort", "death", "died") or t == "PawnDeath":
        return "mort"
    if "(Transition_Died)" in f.titre:
        return "mort"
    if t in ("down", "Downed") or "(Transition_Downed)" in f.titre:
        return "a_terre"
    if t in ("Wounded", "VSIE_WasBadlyInjured"):
        return "blessure"
    if c == "combat" or t in ("KilledCapacity", "Hunted", "KilledBy", "KilledColonyAnimal"):
        return "combat"
    if c == "captured" or t == "Captured":
        return "capture"
    if c in ("joined", "arrival", "tamed") or t == "AcceptCreepJoiner":
        return "arrivee"
    if c in ("left", "departure"):
        return "depart"
    if c == "relationship" or t in ("MarriageProposal", "Breakup"):
        return "relation"
    if t.startswith("MentalState") or re.match(r"(?i)(erre tristement|crise|pétage de plombs)", f.titre) \
            or t == "SocialFight":
        return "crise"
    if c == "quete" or t == "NewQuest":
        return "quete"
    if c == "research" or t == "FinishedResearchProject":
        return "recherche"
    if c in ("milestone", "era"):
        return "palier"
    if t in ("Raid", "MajorThreat", "ManhunterPack") or c in ("raid", "rimstory") \
            or (c in ("letter", "lettre") and t in ("ThreatBig", "ThreatSmall")):
        return "raid"
    if c == "social":
        return "conversation" if f.texte else "social"
    if c in ("letter", "lettre", "dialogue", "archive"):
        return "lettre"
    if c == "message":
        return "message"
    return "recit"


def victime(f):
    ids = [p for p, _ in f.pions]
    if not ids:
        return None
    if f.source in ("rimlore-combat", "jeu-combat"):
        return ids[-1]
    if f.type == "KilledColonyAnimal":
        return ids[-1]
    return ids[0]


def importance_de(f, P):
    roles = [P.role(p) for p, _ in f.pions]
    n = f.nature
    if n == "technique":
        return 1
    if n in ("mort", "a_terre", "blessure"):
        v = victime(f)
        rv = P.role(v) if v else None
        if rv in ORIGINE:
            return 3 if n != "blessure" else 2
        return 2 if rv == "animal de la colonie" else 1
    if n in ("arrivee", "depart", "capture"):
        if f.cat == "tamed":
            return 2
        return 3 if not roles or any(r in ORIGINE for r in roles) else 2
    if n in ("relation", "crise", "raid", "palier"):
        return 3 if not roles or any(r in LIES for r in roles) else 2
    if n in ("quete", "recherche", "lettre"):
        return 2
    if n == "conversation":
        return 2 if f.type in ("DeepTalk", "Insult", "RomanceAttempt", "VRE_FlirtingAttempt",
                               "MarriageProposal", "Breakup") else 1
    if n == "social":
        return 2 if f.type in ("Insult", "RomanceAttempt", "MarriageProposal", "Breakup") else 1
    return 1


# ----------------------------------------------------------------- le résumé en français
def accord(sexe):
    return "e" if sexe == "F" else ""


def resume_de(f, P):
    """Résumé en français, sans noms internes de créatures ni « un.45 »."""
    s = _resume(f, P)
    s = re.sub(r"\b(?:AEXP|AA|VFE\w?|RG|DA)_(\w+?)(\d*)\b", lambda m: T.race(m.group(0).rstrip("0123456789")), s)
    return re.sub(r"\b([Uu]n|[Ll]e)\.(\d)", r"\1 .\2", s)


def _resume(f, P):
    noms = [P.nom(p, n) for p, n in f.pions]
    a = noms[0] if noms else None
    b = noms[1] if len(noms) > 1 else None
    v = victime(f)
    e = accord(P.sexe(v)) if v else ""
    t, c, titre = f.type, f.cat, f.titre
    vn = P.nom(v, dict(f.pions).get(v)) if v else None
    if f.source == "jeu-combat":
        if "(Transition_Died)" in titre and vn:
            return f"{vn} est mort{e}"
        if "(Transition_Downed)" in titre and vn:
            return f"{vn} est tombé{e}"
        autres = [n for n in noms if n != vn]
        return f"Combat : {autres[0]} contre {vn}" if autres and vn else f"Combat impliquant {vn or '?'}"
    if c == "social":
        if f.texte:
            return f.texte
        lib = T.INTERACTIONS.get(t, t)
        return f"{a} → {b} : {lib}" if b else f"{a} : {lib}"
    arme = ""
    m = re.search(r" with (.+)$", titre)
    if m and (t in T.RECITS):
        arme = f" (arme : {re.sub(r'^(un|une|a|an) ', '', m.group(1))})"
    if t in T.RECITS and a and (c in ("tale", "recit")):
        modele, deux = T.RECITS[t]
        if not deux or b:
            ea = accord(P.sexe(f.pions[0][0]))
            return modele.format(a=a, b=b, e=ea, noms=", ".join(noms)) + arme
        if t in ("Wounded", "Downed"):
            return f"{a} a été {'blessé' if t == 'Wounded' else 'mis' }{accord(P.sexe(f.pions[0][0]))}" \
                   + ("" if t == "Wounded" else " à terre") + arme
    if c == "joined":
        if f.el.get("narratif") == "retour" and a:
            return f"{a} est de retour"
        return f"{a} a rejoint la colonie" if a else titre
    if c == "tamed":
        return f"{a} a été apprivoisé{e} et rejoint la colonie" if a else titre
    if c == "left":
        return f"{a} a quitté la colonie" if a else titre
    if c == "captured":
        return f"{a} a été fait{e} prisonni{'ère' if e else 'er'}" if a else titre
    if c == "died":
        cause = re.search(r" died of (.+)$", titre)
        return f"{a} est mort{e}" + (f" (cause : {T.sante(cause.group(1))})" if cause else "") if a else titre
    if c == "colony":
        m = re.match(r"The colony is now known as (.+)", titre)
        return f"La colonie s'appelle désormais {m.group(1)}" if m else titre
    if f.source == "rimstory":
        fac = titre.split(" : ", 1)[1] if " : " in titre else ""
        return ("Grande menace" + (f" : {fac}" if fac else "")) if t == "ABigThreat" else \
            ("Incident" + (f" : {fac}" if fac else ""))
    for motif, fr in T.TITRES:
        titre = re.sub(motif, fr, titre)
    return titre


def masque_de(f, P, combats):
    if f.nature == "technique":
        return "bruit technique"
    if f.el.get("doublonProbableDe"):
        return "doublon probable"
    if f.el.get("narratif") == "hors-recit":
        return "hors récit (personnage jamais vu)"
    if f.source == "jeu-social" and f.type == "Conversation" and not f.texte:
        return "début de conversation"
    if f.cat in ("social", "tale", "recit", "combat", "mort") and f.pions \
            and not any(P.role(p) in LIES for p, _ in f.pions):
        return "sans personnage de la colonie"
    if f.source in ("rimlore", "jeu-recit") and f.type in ("Wounded", "Downed") and f.tick is not None:
        v = victime(f)
        if any(abs(t - f.tick) <= 250 for t in combats.get(v, ())):
            return "redite d'une ligne de combat"
    return ""


def analyser(racine):
    """Les faits d'une chronique, dans son ordre, avec nature, importance, résumé et masque."""
    P = Personnages(racine)
    faits = [Fait(e) for e in racine.findall("evenements/evenement")]
    combats = defaultdict(list)  # victime -> ticks des lignes de combat
    for f in faits:
        if f.source == "rimlore-combat" and f.type in ("hit", "down", "death") and f.tick is not None:
            combats[victime(f)].append(f.tick)
    for f in faits:
        f.nature = nature_de(f)
        f.importance = importance_de(f, P)
        f.resume = resume_de(f, P)
        f.masque = masque_de(f, P, combats)
    return P, faits


def annoter(racine):
    """Écrit dans l'arbre XML : nature, importance, résumé, rôle et sexe."""
    P, faits = analyser(racine)
    for f in faits:
        f.el.set("nature", f.nature)
        f.el.set("importance", str(f.importance))
        ancien = f.el.find("resume")
        if ancien is not None:
            f.el.remove(ancien)
        R.ET.SubElement(f.el, "resume").text = f.resume
        for p in f.el.findall("pions/pion"):
            p.set("role", P.role(p.get("id")))
            if P.sexe(p.get("id")):
                p.set("sexe", P.sexe(p.get("id")))


# ----------------------------------------------------------------- écriture des fichiers lisibles
def ecrire(chemin, lignes):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as h:
        h.write("\n".join(lignes).rstrip() + "\n")


def csv_sur(v):
    """Un texte du jeu qui commence par = + - @ serait lu comme une formule par Excel."""
    return "'" + v if isinstance(v, str) and v[:1] in ("=", "+", "-", "@", "\t") else v


def ecrire_csv(dossier, P, faits):
    f_csv = os.path.join(dossier, "evenements.csv")
    with open(f_csv, "w", encoding="utf-8-sig", newline="") as h:
        w = csv.DictWriter(h, COLONNES, delimiter=";")
        w.writeheader()
        for f in faits:
            m = DATE_RE.match(f.date)
            textes = " | ".join(x for x in [f.texte] + f.complements if x)
            w.writerow({k: csv_sur(v) for k, v in {
                "tri": cle_tri(f.date), "date": date_fr(f.date.split(",")[0]),
                "heure": f"{m.group(4)}h" if m and m.group(4) else "", "nature": NATURES[f.nature][1],
                "importance": f.importance, "resume": f.resume, "texte": textes,
                "personnages": ", ".join(P.nom(p, n) for p, n in f.pions),
                "roles": ", ".join(P.role(p) for p, _ in f.pions), "masque": f.masque,
                "titre_origine": f.titre, "source": f.source, "type_interne": f.type, "id": f.id,
                "tick": "" if f.tick is None else f.tick}.items()})


def ligne(f, heure=True):
    m = DATE_RE.match(f.date)
    h = f"{m.group(4)}h " if heure and m and m.group(4) else ""
    texte = f"- {h}{NATURES[f.nature][0]} {f.resume}"
    suite = []
    for x in [f.texte] + f.complements:
        x = " ".join(x.split())
        if f.cat == "tale" and len(x) < 45 and not x.endswith("."):
            continue  # simple étiquette du récit, souvent en anglais
        if x and R.norm(x) not in R.norm(f.resume) and x not in suite:
            suite.append(x)
    details = []
    if f.infos.get("weather"):
        details.append(f"météo : {T.METEO.get(f.infos['weather'], f.infos['weather'])}")
    if f.infos.get("temperature"):
        try:
            details.append(f"{float(f.infos['temperature']):.0f} °C")
        except ValueError:
            pass
    if details:
        texte += f" *({' ; '.join(details)})*"
    for x in suite:
        texte += f"\n  > {x}"
    return texte


def condenser(faits):
    """Lignes identiques réunies en une ligne « ×n » (le CSV les garde toutes).

    Un même message est réuni sur la journée, les autres faits seulement dans la même heure.
    """
    vus, out = {}, []
    for f in faits:
        quand = f.date.split(",")[0] if f.nature == "message" else f.date
        cle = (quand, f.nature, f.resume, f.texte)
        if cle in vus:
            vus[cle][1] += 1
            continue
        item = [f, 1]
        vus[cle] = item
        out.append(item)
    return out


def ecrire_chronologie(dossier, faits):
    periodes = defaultdict(list)
    for f in faits:
        if f.masque:
            continue
        m = DATE_RE.match(f.date)
        if m:
            q = R.QUADRUMS.index(m.group(2)) + 1
            periodes[(int(m.group(3)), q, m.group(2))].append(f)
        else:
            periodes[(9999, 0, None)].append(f)
    index = []
    for (annee, q, quad), evs in sorted(periodes.items(), key=lambda x: x[0][:2]):
        nom = "sans-date.md" if quad is None else f"{annee}-{q}-{T.QUADRUMS[quad]}.md"
        titre = "Faits sans date" if quad is None else f"{T.QUADRUMS[quad].capitalize()} {annee}"
        L, jour = [f"# {titre}", ""], None
        for f, n in condenser(evs):
            j = date_fr(f.date.split(",")[0]) if f.date else None
            if j != jour and quad is not None:
                L += ["", f"## {j}", ""]
                jour = j
            L.append(ligne(f) + (f" (×{n})" if n > 1 else ""))
        ecrire(os.path.join(dossier, "chronologie", nom), L)
        index.append((titre, f"chronologie/{nom}", len(evs), [f for f in evs if f.importance == 3]))
    return index


def fiche_colon(P, pid, faits, fichier):
    p, d = P.fiches[pid], P.rimlore.get(pid)
    nom = P.nom(pid, p.get("court"))
    L = [f"# {nom}", ""]
    ident = [("Nom complet", p.get("complet")), ("Rôle", P.role(pid)),
             ("Sexe", {"F": "femme", "M": "homme"}.get(P.sexe(pid))), ("Âge", p.get("ageBio")),
             ("Xénotype", (d.findtext("xenotype") if d is not None else None) or p.get("xenotype")),
             ("Idéologie", p.get("ideologie")), ("Lieu", p.get("lieu")),
             ("Enfance", d.findtext("childhood") if d is not None else None),
             ("Vie adulte", d.findtext("adulthood") if d is not None else None)]
    L += [f"- **{k}** : {v}" for k, v in ident if v]
    traits = [x.text for x in d.findall("traits/li")] if d is not None else []
    traits = traits or [T.trait(x.get("def"), x.get("degre")) for x in p.findall("traits/trait")]
    if traits:
        L += ["", "## Traits", ""] + [f"- {T.trait(x)}" for x in traits if x]
    comp = []
    for s in p.findall("competences/competence"):
        flamme = {"Minor": " 🔥", "Major": " 🔥🔥"}.get(s.get("passion"), "")
        comp.append(f"| {T.COMPETENCES.get(s.get('def'), s.get('def'))} | {s.get('niveau')}{flamme} |")
    if comp:
        L += ["", "## Compétences", "", "| Compétence | Niveau |", "|---|---|"] + comp
    # pour un « inconnu qui demande à rejoindre », la fiche du mod pourrait montrer un état caché : sauvegarde seule
    soins = [x.text for x in d.findall("hediffs/li")] if d is not None and not pid.startswith("CreepJoiner") else []
    soins = soins or [T.sante(x.text) for x in p.findall("sante/etat")]
    if soins:
        L += ["", "## Santé (dernier relevé)", ""] + [f"- {T.sante(x)}" for x in soins]
    rel = [f"- {T.RELATIONS.get(r.get('def'), r.get('def'))} : {r.get('nom')}"
           for r in p.findall("relations/relation") if r.get("nom") and r.get("lien") != "arriere-plan"]
    if rel:
        L += ["", "## Relations", ""] + rel
    siens = [f for f in faits if not f.masque and any(x == pid for x, _ in f.pions)]
    marquants = [f for f in siens if f.importance >= 2]
    if marquants:
        L += ["", "## Moments marquants", ""]
        L += [f"- {date_fr(f.date) or 'date inconnue'} : {NATURES[f.nature][0]} {f.resume}" + (f" (×{n})" if n > 1 else "")
              for f, n in condenser(marquants)]
    paroles = sum(1 for f in siens if f.nature in ("conversation", "social"))
    L += ["", f"Échanges sociaux connus : {paroles} (détail dans `../chronologie/` et `../interactions.csv`)."]
    ecrire(fichier, L)


def generer(dossier, racine=None):
    if racine is None:
        racine = R.lire_chronique(dossier)
    T.charger(dossier)
    P, faits = analyser(racine)
    ecrire_csv(dossier, P, faits)
    index = ecrire_chronologie(dossier, faits)

    colons, pris = [], set()
    ordre = {r: i for i, r in enumerate(ORIGINE)}
    for pid, p in sorted(P.fiches.items(), key=lambda x: (ordre.get(P.role(x[0]), 9), x[1].get("court") or "")):
        if P.role(pid) not in ORIGINE or not P.vu(pid):
            continue
        base = nom_fichier(P.nom(pid, p.get("court")))
        n = base if base.lower() not in pris else f"{base} ({nom_fichier(pid)})"
        pris.add(n.lower())
        fiche_colon(P, pid, faits, os.path.join(dossier, "colons", n + ".md"))
        colons.append((P.nom(pid, p.get("court")), P.role(pid), p.get("ageBio") or "", f"colons/{n}.md"))

    lien = lambda s: s.replace(" ", "%20").replace("(", "%28").replace(")", "%29")
    derniere = (racine.findall("extractions/extraction") or [None])[-1]
    L = [f"# Chronique — {racine.get('colonie')}", ""]
    if derniere is not None:
        L.append(f"Partie `{racine.get('partie')}` · dernière extraction : {derniere.get('sauvegarde')} "
                 f"({date_fr(derniere.get('dateJeu'))}). Dates à ±1 jour près.")
    L += ["", "## Colons et prisonniers", "", "| Nom | Rôle | Âge |", "|---|---|---|"]
    L += [f"| [{n}]({lien(f)}) | {r} | {a} |" for n, r, a, f in colons]
    L += ["", "## Périodes (récit complet)", ""]
    L += [f"- [{t}]({lien(f)}) : {n} faits" for t, f, n, _ in index]
    L += ["", "## Faits majeurs", ""]
    for _, _, _, majeurs in index:
        jour = None
        for f, _ in condenser(majeurs):
            j = date_fr(f.date.split(",")[0]) or "date inconnue"
            if j != jour:
                L += ["", f"### {j}", ""]
                jour = j
            L.append(f"- {NATURES[f.nature][0]} {f.resume}")
    L += ["", "Tous les faits, filtrables : `evenements.csv`. Données complètes : `chronique.xml`."]
    ecrire(os.path.join(dossier, "chronique.md"), L)
    return P, faits


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print(__doc__)
        return 2
    _, faits = generer(args[0])
    masques = sum(1 for f in faits if f.masque)
    print(f"{len(faits)} faits : {len(faits) - masques} dans les fichiers lisibles, {masques} masqués "
          "(tous présents dans evenements.csv et chronique.xml)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
