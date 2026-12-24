"""Étalon : lit les notes d'État en 4 couches d'une carte de référence, pour les tests seulement.

Décision D10 : pendant un test, une note de référence n'est **jamais** une donnée d'entrée. Ce module sert
uniquement à comparer les fiches du moteur aux notes existantes (étape 13, `gmw_comparer.py`).
Il ne s'appuie que sur la structure produite par `notes_etat.py` d'Azgaars (bandeaux h3, encart
d'en-tête, tableaux à en-tête gris) : une section ou un tableau non reconnu est **signalé**, jamais
deviné.

Résultat par État : une `fiche` de même forme que les sections d'une fiche du moteur (sans `meta`),
les `textes` en prose, et les listes `nonReconnues` et `avertissements`.
"""
from __future__ import annotations

import html as _html
import re
from html.parser import HTMLParser

#: Couleur des pastilles de position de la scène (notes_etat.POSITIONS d'Azgaars) → clé du contrat.
COULEURS_POSITION = {"#2e7d32": "pouvoir", "#e67e22": "opposition", "#c0392b": "reprimee", "#7f8c8d": "toleree"}

#: Bandeaux reconnus (titres des h3 de notes_etat.py) → nom de section de l'étalon.
SECTIONS = {
    "vue d'ensemble": "vueEnsemble",
    "gouvernement et lois": "politique",
    "scène politique": "scene",
    "population et société": "societe",
    "économie": "economie",
    "finances": "finances",
    "forces armées": "forces",
    "diplomatie": "diplomatie",
    "atouts et fragilités": "atoutsFragilites",
    "climat": "climat",
    "événements en cours": "evenements",
}

#: Lignes de l'en-tête → clé.
ENTETE = {
    "régime": "regime", "souverain": "souverain", "gouvernement": "gouvernement", "capitale": "capitale",
    "population": "population", "culture · religion": "cultureReligion", "rang de puissance": "puissance",
    "statut": "statut",
}

TENDANCES = ("↑++", "↑+", "↑−", "↑", "→", "↓−", "↓++", "↓+", "↓")


# --- Arbre HTML minimal ----------------------------------------------------------------------------

class Noeud:
    def __init__(self, balise: str, attributs: dict, parent: "Noeud | None" = None):
        self.balise, self.attributs, self.parent = balise, attributs, parent
        self.enfants: list[Noeud | str] = []

    def texte(self) -> str:
        morceaux = []
        for e in self.enfants:
            if isinstance(e, str):
                morceaux.append(e)
            elif e.balise == "br":
                morceaux.append("\n")
            else:
                morceaux.append(e.texte())
        return "".join(morceaux)

    def tous(self, balise: str) -> list["Noeud"]:
        trouves = []
        for e in self.enfants:
            if isinstance(e, Noeud):
                if e.balise == balise:
                    trouves.append(e)
                trouves += e.tous(balise)
        return trouves

    def style(self) -> str:
        return (self.attributs.get("style") or "").replace(" ", "").lower()


VIDES = {"br", "img", "hr", "meta", "input"}


class _Analyseur(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.racine = Noeud("racine", {})
        self.courant = self.racine

    def handle_starttag(self, balise, attrs):
        n = Noeud(balise, dict(attrs), self.courant)
        self.courant.enfants.append(n)
        if balise not in VIDES:
            self.courant = n

    def handle_endtag(self, balise):
        n = self.courant
        while n is not self.racine and n.balise != balise:
            n = n.parent
        if n is not self.racine:
            self.courant = n.parent

    def handle_data(self, data):
        self.courant.enfants.append(data)


def analyser(html_note: str) -> Noeud:
    a = _Analyseur()
    a.feed(html_note or "")
    a.close()
    return a.racine


# --- Conversions -----------------------------------------------------------------------------------

def propre(texte: str) -> str:
    return re.sub(r"[ \t  ]+", " ", (texte or "").replace(" ", " ")).strip()


def nombre_fr(texte: str) -> float | None:
    """« 140,3 » → 140.3 ; « −16,5 » → -16.5 ; « 3 013 » → 3013 ; None si aucun nombre."""
    t = (texte or "").replace(" ", "").replace(" ", "").replace(" ", "").replace("−", "-")
    m = re.search(r"-?\d+(?:,\d+)?", t)
    if not m:
        return None
    v = float(m.group(0).replace(",", "."))
    return int(v) if v.is_integer() else v


def pourcentage(texte: str) -> float | None:
    v = nombre_fr(texte)
    return None if v is None else round(v / 100, 4)


def tendance(texte: str) -> str | None:
    t = propre(texte).replace("-", "−")
    return t if t in TENDANCES else None


def lignes_tableau(table: Noeud) -> list[list[Noeud]]:
    return [[td for td in tr.tous("td")] for tr in table.tous("tr")]


# --- Lecture d'une note ----------------------------------------------------------------------------

class _Lecture:
    def __init__(self, nom: str):
        self.nom = nom
        self.fiche: dict = {}
        self.textes: dict = {}
        self.non_reconnues: list[str] = []
        self.avertissements: list[str] = []

    def avertir(self, message: str) -> None:
        self.avertissements.append(f"{self.nom} : {message}")


def _decouper(racine: Noeud) -> tuple[list[Noeud | str], list[tuple[str, list[Noeud | str]]]]:
    """(blocs avant le premier bandeau, [(titre, blocs)]). Le h3 de l'encart Événements est dans un div."""
    avant: list = []
    sections: list[tuple[str, list]] = []
    for e in racine.enfants:
        if isinstance(e, Noeud) and e.balise == "h3":
            sections.append((propre(e.texte()), []))
            continue
        if isinstance(e, Noeud) and e.balise == "div":
            h3 = [h for h in e.tous("h3")]
            if h3 and propre(h3[0].texte()).lower() == "événements en cours":
                sections.append((propre(h3[0].texte()), [e]))
                continue
        (sections[-1][1] if sections else avant).append(e)
    return avant, sections


def _entete(lecture: _Lecture, blocs: list) -> None:
    tables = [t for b in blocs if isinstance(b, Noeud) for t in ([b] if b.balise == "table" else b.tous("table"))]
    if not tables:
        lecture.avertir("encart d'en-tête introuvable")
        return
    valeurs = {}
    for ligne in lignes_tableau(tables[0]):
        if len(ligne) < 2:
            continue
        libelle = propre(ligne[0].texte()).lower()
        cle = ENTETE.get(libelle)
        if cle is None:
            lecture.avertir(f"ligne d'en-tête non reconnue : « {propre(ligne[0].texte())} »")
            lecture.non_reconnues.append(f"en-tête : {propre(ligne[0].texte())}")
            continue
        valeurs[cle] = propre(ligne[1].texte())
    identite, politique, synthese = {}, {}, {}
    for cle in ("regime", "souverain", "gouvernement"):
        if cle in valeurs:
            politique[cle] = valeurs[cle]
    if "capitale" in valeurs:
        identite["capitale"] = {"nom": valeurs["capitale"]}
    if "population" in valeurs:
        m = re.search(r"([\d,]+)\s*million", valeurs["population"])
        v = re.search(r"(\d+)\s*villes?", valeurs["population"])
        if m:
            identite["population"] = {"totale": round(float(m.group(1).replace(",", ".")) * 1_000_000)}
        if v:
            identite["villes"] = int(v.group(1))
    if "cultureReligion" in valeurs:
        partie = valeurs["cultureReligion"].split("(")[0]
        morceaux = [propre(x) for x in partie.split("·")]
        if len(morceaux) == 2:
            identite["cultureDominante"] = {"nom": morceaux[0]}
            identite["religionDominante"] = {"nom": morceaux[1]}
    if "puissance" in valeurs:
        m = re.search(r"^(.*?)\s*n°\s*(\d+)\s*sur\s*(\d+)\s*·\s*indice\s*([\d,]+)", valeurs["puissance"])
        if m:
            synthese["puissance"] = {"categorie": propre(m.group(1)), "rang": int(m.group(2)), "sur": int(m.group(3)),
                                     "indice": nombre_fr(m.group(4))}
        else:
            lecture.avertir(f"rang de puissance illisible : « {valeurs['puissance']} »")
    if "statut" in valeurs:
        synthese["statut"] = "en-guerre" if "en guerre" in valeurs["statut"].lower() else "en-paix"
        synthese["statutTexte"] = valeurs["statut"]
    if identite:
        lecture.fiche["identite"] = identite
    if politique:
        lecture.fiche["politique"] = politique
    if synthese:
        lecture.fiche["synthese"] = synthese


def _paragraphes(blocs: list) -> list[str]:
    return [propre(b.texte()) for b in blocs if isinstance(b, Noeud) and b.balise == "p"
            and "font-size:12px" not in b.style()]


def _tables(blocs: list) -> list[Noeud]:
    return [b for b in blocs if isinstance(b, Noeud) and b.balise == "table"]


def _en_tete(table: Noeud) -> list[str]:
    lignes = lignes_tableau(table)
    return [propre(td.texte()) for td in lignes[0]] if lignes else []


def _section_politique(lecture: _Lecture, blocs: list) -> None:
    politique = lecture.fiche.setdefault("politique", {})
    textes = _paragraphes(blocs)
    if textes:
        lecture.textes["politique"] = textes
    for table in _tables(blocs):
        if _en_tete(table)[:3] != ["Domaine", "Régime en vigueur", "Conséquence concrète"]:
            lecture.avertir(f"tableau non reconnu dans « Gouvernement et lois » : {_en_tete(table)}")
            continue
        lois = []
        for ligne in lignes_tableau(table)[1:]:
            domaine, regime, consequence = (propre(td.texte()) for td in ligne[:3])
            if domaine.lower() == "pouvoir législatif":     # dans une fiche : politique.legislatif
                politique["legislatif"] = {"organe": regime, "description": consequence}
                continue
            if domaine.lower() == "recrutement militaire":  # dans une fiche : militaire.recrutement
                lecture.fiche["militaire"] = {"recrutement": regime, "consequence": consequence}
                continue
            lois.append({"domaine": domaine, "regime": regime, "consequence": consequence})
        politique["lois"] = lois


def _section_scene(lecture: _Lecture, blocs: list) -> None:
    groupes = []
    for table in _tables(blocs):
        if _en_tete(table)[:5] != ["Groupe", "Orientation", "Poids politique", "Tendance", "Position"]:
            lecture.avertir(f"tableau non reconnu dans « Scène politique » : {_en_tete(table)}")
            continue
        for ligne in lignes_tableau(table)[1:]:
            nom_td, orientation, poids, tend, position = ligne[:5]
            ideologique = "idéologique" in nom_td.texte().lower()
            nom = propre(nom_td.texte().split("\n")[0])
            couleur = next((COULEURS_POSITION.get(re.sub(r".*color:(#[0-9a-f]{6}).*", r"\1", s.style()))
                            for s in position.tous("span") if "color:" in s.style()), None)
            g = {
                "nom": nom,
                "type": "ideologique" if ideologique else "milieu",
                "orientation": propre(orientation.texte()),
                "poids": nombre_fr(poids.texte().split("\n")[0]),
                "tendance": tendance(tend.texte()),
                "position": couleur,
                "libellePosition": propre(position.texte().replace("●", "")),
            }
            if g["position"] is None:
                lecture.avertir(f"position du groupe « {nom} » non reconnue (pastille sans couleur connue)")
            if g["tendance"] is None:
                lecture.avertir(f"tendance du groupe « {nom} » non reconnue : « {propre(tend.texte())} »")
            groupes.append(g)
    if groupes:
        lecture.fiche["scene"] = {"groupes": groupes}
        total = sum(g["poids"] or 0 for g in groupes)
        if round(total) != 100:
            lecture.avertir(f"poids de la scène = {total} %, pas 100 %")


def _section_societe(lecture: _Lecture, blocs: list) -> None:
    societe = lecture.fiche.setdefault("societe", {})
    textes = _paragraphes(blocs)
    if textes:
        societe["synthese"] = " ".join(textes)
    for table in _tables(blocs):
        tete = _en_tete(table)
        cle = {"Culture": "cultures", "Religion": "religions"}.get(tete[0] if tete else "")
        if cle is None or tete[1:3] != ["Part du territoire", "Statut"]:
            lecture.avertir(f"tableau non reconnu dans « Population et société » : {tete}")
            continue
        societe[cle] = [{"nom": propre(l[0].texte()), "part": pourcentage(l[1].texte()), "statut": propre(l[2].texte())}
                        for l in lignes_tableau(table)[1:]]


def _section_economie(lecture: _Lecture, blocs: list) -> None:
    economie = {}
    for p in blocs:
        if not (isinstance(p, Noeud) and p.balise == "p") or "font-size:12px" in p.style():
            continue
        for ligne in p.texte().split("\n"):
            if ":" not in ligne:
                continue
            libelle, valeur = (propre(x) for x in ligne.split(":", 1))
            cle = {"orientation": "orientation", "secteurs clés": "secteurs", "atout durable": "atoutDurable"}.get(libelle.lower())
            if cle is None:
                lecture.avertir(f"ligne d'économie non reconnue : « {libelle} »")
                continue
            valeur = valeur.rstrip(".")
            if cle == "secteurs":
                economie[cle] = [{"nom": propre(s)} for s in re.split(r",\s*|\s+et\s+", valeur) if propre(s)]
            else:
                economie[cle] = valeur
    if economie:
        lecture.fiche["economie"] = economie


INDICATEURS = {"recettes": "recettes", "trésor (solde)": "solde", "corruption": "corruption", "impôts": "impots",
               "dette et créanciers": "dette"}


def _section_finances(lecture: _Lecture, blocs: list) -> None:
    finances = {}
    textes = _paragraphes(blocs)
    if textes:
        lecture.textes["finances"] = textes
    for table in _tables(blocs):
        tete = _en_tete(table)
        lignes = lignes_tableau(table)[1:]
        if tete[:2] == ["Indicateur", "Valeur"]:
            for ligne in lignes:
                libelle = propre(ligne[0].texte()).lower()
                valeur = propre(ligne[1].texte())
                cle = INDICATEURS.get(libelle)
                if cle is None:
                    lecture.avertir(f"indicateur de finances non reconnu : « {libelle} »")
                    continue
                if cle == "recettes":
                    finances["recettes"] = nombre_fr(valeur)
                    r = re.search(r"(\d+)e du monde", valeur)
                    if r:
                        finances["rangRecettes"] = int(r.group(1))
                elif cle == "solde":
                    finances["solde"] = nombre_fr(valeur)
                    r = re.search(r"(\d+)e du monde", valeur)
                    if r:
                        finances["rangSolde"] = int(r.group(1))
                elif cle == "corruption":
                    finances["corruptionPct"] = nombre_fr(valeur)
                    d = re.search(r"\(([\d,]+) détourn", valeur)
                    if d:
                        finances["detourne"] = nombre_fr(d.group(1))
                elif cle == "impots":
                    v = re.search(r"ventes\s*([\d,]+)\s*%", valeur)
                    c = re.search(r"capitation\s*([\d,]+)\s*%", valeur)
                    if v:
                        finances["taxeVentes"] = pourcentage(v.group(1))
                    if c:
                        finances["capitation"] = pourcentage(c.group(1))
                elif cle == "dette":
                    finances["dette"] = {"texte": valeur, "source": "lore"}
        elif tete[:3] == ["Dépenses", "Montant", "Part des dépenses"]:
            finances["depenses"] = [{"poste": propre(l[0].texte()), "montant": nombre_fr(l[1].texte()),
                                     "part": pourcentage(l[2].texte().split("\n")[0])} for l in lignes]
        else:
            lecture.avertir(f"tableau non reconnu dans « Finances » : {tete}")
    if finances:
        lecture.fiche["finances"] = finances


def _section_forces(lecture: _Lecture, blocs: list) -> None:
    texte = " ".join(propre(b.texte()) for b in blocs if isinstance(b, Noeud) and b.balise == "p")
    forces = {}
    m = re.search(r"([\d   ]+)\s*hommes", texte)
    if m:
        forces["effectif"] = nombre_fr(m.group(1))
    m = re.search(r"([\d,]+)\s*%\s*de la population", texte)
    if m:
        forces["partPopulation"] = pourcentage(m.group(1))
    m = re.search(r"(\d+)e armée", texte)
    if m:
        forces["rang"] = int(m.group(1))
    m = re.search(r"(\d+)\s*régiments?", texte)
    if m:
        forces["regiments"] = int(m.group(1))
    m = re.search(r"(\d+)\s*formations? navales?", texte)
    if m:
        forces["formationsNavales"] = int(m.group(1))
    m = re.search(r"([\d,]+)\s*%\s*des dépenses", texte)
    if m:
        forces["partDepenses"] = pourcentage(m.group(1))
    if "\n" in "".join(b.texte() for b in blocs if isinstance(b, Noeud)):
        derniere = [propre(x) for b in blocs if isinstance(b, Noeud) for x in b.texte().split("\n")][-1]
        if derniere:
            forces["emploi"] = derniere
    if texte:
        lecture.textes["forces"] = texte
    if not forces:
        lecture.avertir("section « Forces armées » sans chiffre reconnu")
    lecture.fiche["forces"] = forces


def _section_diplomatie(lecture: _Lecture, blocs: list) -> None:
    lignes_diplo = []
    for table in _tables(blocs):
        if _en_tete(table)[:3] != ["Relation", "États", "Mesure commerciale"]:
            lecture.avertir(f"tableau non reconnu dans « Diplomatie » : {_en_tete(table)}")
            continue
        for l in lignes_tableau(table)[1:]:
            lignes_diplo.append({
                "relation": propre(l[0].texte().replace("●", "")),
                "etats": [propre(x) for x in re.split(r",\s*", propre(l[1].texte())) if propre(x)],
                "mesureCommerciale": propre(l[2].texte()),
            })
    lecture.fiche["diplomatie"] = {"lignes": lignes_diplo}


def _section_atouts(lecture: _Lecture, blocs: list) -> None:
    synthese = lecture.fiche.setdefault("synthese", {})
    for table in _tables(blocs):
        if _en_tete(table)[:2] != ["Atouts", "Fragilités"]:
            lecture.avertir(f"tableau non reconnu dans « Atouts et fragilités » : {_en_tete(table)}")
            continue
        lignes = lignes_tableau(table)[1:]
        synthese["atouts"] = [propre(l[0].texte()) for l in lignes if propre(l[0].texte())]
        synthese["fragilites"] = [propre(l[1].texte()) for l in lignes if len(l) > 1 and propre(l[1].texte())]


def _section_climat(lecture: _Lecture, blocs: list) -> None:
    texte = " ".join(_paragraphes(blocs))
    if not texte:
        lecture.avertir("section « Climat » vide")
        return
    humeur, _, cause = texte.partition(":")
    climat = {"humeur": propre(humeur)}
    if cause:
        climat["cause"] = propre(cause).rstrip(".")
    lecture.fiche.setdefault("synthese", {})["climat"] = climat


def _section_evenements(lecture: _Lecture, blocs: list) -> None:
    liste = []
    for b in blocs:
        if not isinstance(b, Noeud):
            continue
        for li in b.tous("li"):
            liens = li.tous("a")
            texte = propre(li.texte())
            titre, _, resume = texte.partition(":")
            e = {"titre": propre(titre), "resume": propre(resume)}
            if liens:
                e["lien"] = liens[0].attributs.get("href")
            liste.append(e)
    lecture.fiche["evenements"] = {"liste": liste}


LECTEURS = {
    "vueEnsemble": lambda l, b: l.textes.__setitem__("vueEnsemble", _paragraphes(b)),
    "politique": _section_politique,
    "scene": _section_scene,
    "societe": _section_societe,
    "economie": _section_economie,
    "finances": _section_finances,
    "forces": _section_forces,
    "diplomatie": _section_diplomatie,
    "atoutsFragilites": _section_atouts,
    "climat": _section_climat,
    "evenements": _section_evenements,
}


def lire_note(html_note: str, nom: str = "?") -> dict:
    """Lit une note d'État ; renvoie `{fiche, textes, sections, nonReconnues, avertissements}`."""
    lecture = _Lecture(nom)
    if not (html_note or "").strip():
        lecture.avertir("note vide")
        return {"fiche": {}, "textes": {}, "sections": [], "nonReconnues": [], "avertissements": lecture.avertissements}
    avant, sections = _decouper(analyser(html_note))
    _entete(lecture, avant)
    vues = []
    for titre, blocs in sections:
        cle = SECTIONS.get(titre.lower())
        if cle is None:
            lecture.non_reconnues.append(titre)
            lecture.avertir(f"section non reconnue : « {titre} » (ignorée, jamais devinée)")
            continue
        vues.append(cle)
        LECTEURS[cle](lecture, blocs)
    manquantes = [c for c in SECTIONS.values() if c not in vues and c != "evenements"]
    if manquantes:
        lecture.avertir(f"sections absentes : {', '.join(manquantes)}")
    return {"fiche": lecture.fiche, "textes": lecture.textes, "sections": vues,
            "nonReconnues": lecture.non_reconnues, "avertissements": lecture.avertissements}


def lire_carte(carte) -> dict:
    """Étalon de toutes les notes d'État d'une carte chargée (`gmw.io.Carte`). Aucune écriture."""
    from fmg import entities  # importé tard : `gmw.io` a déjà amorcé le chemin de fmg

    etats = []
    for etat in entities.states(carte.fmg):
        note = etat.get("note") or ""
        r = lire_note(note, etat.get("name") or f"#{etat['i']}")
        etats.append({"id": etat["i"], "nom": etat.get("name"), "aUneNote": bool(note.strip()), **r})
    return {
        "usage": "étalon de comparaison pour les tests (D10) : jamais une donnée d'entrée des fiches évaluées",
        "carte": {"fichier": carte.chemin.name, "versionFMG": carte.version, "empreinte": carte.empreinte},
        "etats": etats,
        "bilan": {
            "etats": len(etats),
            "notes": sum(1 for e in etats if e["aUneNote"]),
            "lues": sum(1 for e in etats if e["aUneNote"] and e["fiche"].get("scene") and e["fiche"].get("politique", {}).get("lois")),
            "nonReconnues": sum(len(e["nonReconnues"]) for e in etats),
        },
    }
