#!/usr/bin/env python3
"""Dossier de rôle d'un État ou d'un acteur : seulement ce que ce camp peut savoir (brouillard de guerre).

Usage :
    python gmw_incarnation.py lister   MOTEUR [--etat 24]
    python gmw_incarnation.py etat     MOTEUR 24 [--carte CARTE.map]
    python gmw_incarnation.py acteur   MOTEUR 24 "Clergé d'Afin" [--carte CARTE.map] [--acces pouvoir|dehors]
    python gmw_incarnation.py preparer MOTEUR 24 [--carte CARTE.map] [--remplacer] [--acteurs]
    python gmw_incarnation.py carte    MOTEUR 24 ["Kayode Ajayi"] [--ecrire carte.md]
    python gmw_incarnation.py carnet   MOTEUR 24 [--arbitre]
    python gmw_incarnation.py public   MOTEUR 9
    python gmw_incarnation.py journal  MOTEUR 24 --reporter AUTRE.md

- `etat` : la fiche complète de l'État, et la vue publique des autres.
- `acteur` : un groupe, parti, mouvement ou personnage de cet État, avec ce que lui seul sait en plus du public.
- `preparer` : écrit le dossier de l'État dans `incarnations/<id>-<slug>/dossier.md`, à côté de `moteur/`,
  et crée `journal.md` s'il manque ; `--acteurs` ajoute un dossier par acteur dans `acteurs/`.
- `carte` : cartes de jeu (comment jouer un acteur). Sans nom : état de toutes. Avec un nom : état et fiche à traduire.
  `--ecrire` range la carte dans `cartes/` avec l'empreinte de la fiche ; si la fiche change, la carte est périmée.

- `carnet` : carnet des secrets de l'État, créé vide s'il manque ; affiche son chemin, jamais son contenu, sauf avec
  `--arbitre`.

- `public` : ce que tout le monde sait d'un État, rien d'autre ; à demander pour un État que le dossier résume.
- `journal --reporter` : ajoute au journal de l'État les entrées d'une autre copie qui n'y sont pas encore ; un même
  titre avec un autre texte n'est pas recopié mais signalé.

Seuls `preparer`, `carte --ecrire`, `carnet` et `journal` écrivent, et seulement dans `incarnations/` ; jamais dans `moteur/` ni la carte FMG.

Le filtre est une liste de champs AUTORISÉS : un champ inconnu ou ajouté plus tard reste caché.
Codes de sortie : 0 bon · 1 lecture ou écriture impossible · 2 État ou acteur introuvable ou ambigu.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

_ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(_ICI))

from gmw import chemins, io, moteur as _moteur  # noqa: E402

# --- Ce que tout le monde voit ---------------------------------------------------------------------
# section → champs publics ; pour une liste d'objets : (champ, [sous-champs])

PUBLIC = {
    "identite": ["nomComplet", "forme", "capitale", "population", "villes", "cultureDominante", "religionDominante"],
    "politique": ["regime", "souverain", "legislatif", "organes", "processusLegislatif", ("lois", ["domaine", "regime"])],
    "economie": [("secteurs", ["nom"])],
    "culture": ["arts", "traditions", "langues", "valeurs"],
    "militaire": ["recrutement", "marine", "traditions", "devise", ("unitesEmblematiques", ["nom", "description"])],
    "forces": ["rang"],
    "personnages": [("fiches", ["nom", "role"])],
    "evenements": [("liste", ["titre"])],
}
RELATION_PUBLIQUE = ["nom", "statutFMG", "relation", "mesureCommerciale"]
#: Vie publique, en plus, pour qui vit dans le pays.
PUBLIC_INTERIEUR = {
    "politique": ["gouvernement", "glossaire", ("lois", ["domaine", "regime", "consequence"])],
    "societe": ["synthese", "urbanisation", "tensions", "strates", "cultures", "religions"],
    "economie": ["orientation", "ressources", "echanges", "infrastructures"],
    "culture": ["education", "sciences"],
}
GROUPE_PUBLIC = ["nom", "type", "porteurs", "chef", "orientation", "revendications", "libellePosition", "niveau", "tendance"]
PARTI_PUBLIC = ["nom", "forme", "chef", "plateforme", "libellePosition", "niveau"]
MOUVEMENT_PUBLIC = ["nom", "categorie", "orientation", "radicalisme", "tendance", "libellePosition"]
#: Réservé à qui gouverne.
GOUVERNEMENT = ["finances", "forces", "militaire", "diplomatie", "synthese"]
#: Fiche d'un personnage : ce que les autres perçoivent de lui.
CHAMPS_VISIBLES = {"fonction", "defend", "voix", "niveau", "statut"}
GENRES_NOTES_PUBLICS = {"culture", "religion"}

LIBELLES = {"nomComplet": "nom complet", "cultureDominante": "culture dominante", "religionDominante": "religion dominante",
            "processusLegislatif": "processus législatif", "libellePosition": "position affichée", "statutFMG": "statut (carte)",
            "mesureCommerciale": "mesure commerciale", "partPopulation": "part de la population", "partDepenses": "part des dépenses",
            "rangRecettes": "rang des recettes", "rangSolde": "rang du solde", "corruptionPct": "corruption (%)",
            "aSurveiller": "à surveiller", "atoutDurable": "atout durable", "unitesEmblematiques": "unités emblématiques",
            "legislatif": "législatif", "identite": "identité", "economie": "économie", "societe": "société", "scene": "scène",
            "synthese": "synthèse", "evenements": "événements", "reputation": "réputation", "regime": "régime",
            "strategie": "stratégie", "fragilites": "fragilités", "consequence": "conséquence", "categorie": "catégorie",
            "designation": "désignation", "detourne": "détourné", "taxeVentes": "taxe sur les ventes", "depenses": "dépenses",
            "regiments": "régiments", "formationsNavales": "formations navales", "role": "rôle", "intensite": "intensité",
            "education": "éducation", "modePartis": "mode des partis", "electionsAns": "élections (années)"}
CACHES_TECHNIQUES = {"meta", "format", "id", "generation", "regimeId", "recrutementId"}


class Introuvable(Exception):
    pass


# --- Filtre et mise en texte -----------------------------------------------------------------------

def garder(objet: dict, champs: list) -> dict:
    """Ne garde que les champs autorisés ; un couple (champ, sous-champs) filtre une liste d'objets."""
    sortie = {}
    for c in champs:
        if isinstance(c, tuple):
            nom, sous = c
            elements = [garder(e, sous) for e in objet.get(nom) or [] if isinstance(e, dict)]
            if any(elements):
                sortie[nom] = [e for e in elements if e]
        elif objet.get(c) not in (None, "", [], {}):
            sortie[c] = objet[c]
    return sortie


def en_texte(valeur, niveau: int = 0) -> list[str]:
    marge = "  " * niveau
    lignes = []
    if isinstance(valeur, dict):
        for k, v in valeur.items():
            if k in CACHES_TECHNIQUES or v in (None, "", [], {}):
                continue
            nom = LIBELLES.get(k, k)
            if isinstance(v, dict) and set(v) <= {"id", "nom", "part"} and "nom" in v:
                v = v["nom"] + (f" ({v['part']:.0%})" if isinstance(v.get("part"), (int, float)) else "")
            if isinstance(v, (dict, list)):
                lignes += [f"{marge}- **{nom}** :", *en_texte(v, niveau + 1)]
            else:
                lignes.append(f"{marge}- **{nom}** : {v}")
    elif isinstance(valeur, list):
        for e in valeur:
            if isinstance(e, dict):
                e = {k: v for k, v in e.items() if k not in CACHES_TECHNIQUES}
                if all(not isinstance(v, (dict, list)) for v in e.values()):
                    lignes.append(f"{marge}- " + " · ".join(
                        str(v) if k == "nom" else f"{LIBELLES.get(k, k)} : {v}" for k, v in e.items() if v not in (None, "")))
                else:
                    lignes.append(f"{marge}- {e.pop('nom', '…')}")
                    lignes += en_texte(e, niveau + 1)
            else:
                lignes.append(f"{marge}- {e}")
    else:
        lignes.append(f"{marge}- {valeur}")
    return lignes


def bloc(titre: str, valeur, rang: int = 2) -> list[str]:
    lignes = en_texte(valeur) if valeur not in (None, "", [], {}) else []
    return ["", f"{'#' * rang} {titre}", *lignes] if lignes else []


# --- Lecture ---------------------------------------------------------------------------------------

class Monde:
    """Dossier `moteur/` d'un monde, en lecture seule."""

    def __init__(self, dossier: str | Path):
        self.m = chemins.Moteur(Path(dossier).resolve())
        if not self.m.etats.is_dir():
            raise OSError(f"{self.m.etats} introuvable : donner le dossier moteur/ d'un monde généré (skill gm-moteur).")
        self.fiches = {}
        for chemin in sorted(self.m.etats.glob("*.json")):
            fiche = io.lire_json(chemin)
            self.fiches[fiche["id"]] = fiche
        self.index = io.lire_json(self.m.index) if self.m.index.is_file() else None

    @property
    def incarnations(self) -> Path:
        return self.m.dossier.parent / "incarnations"

    def dossier_etat(self, fiche: dict) -> Path:
        return self.incarnations / f"{fiche['id']}-{chemins.slug(fiche['nom'])}"

    def etat(self, ident: str) -> dict:
        if str(ident).isdigit():
            if int(ident) in self.fiches:
                return self.fiches[int(ident)]
        else:
            trouves = [f for f in self.fiches.values() if chemins.slug(f["nom"]) == chemins.slug(ident)]
            if len(trouves) == 1:
                return trouves[0]
        raise Introuvable(f"État « {ident} » introuvable ou ambigu. États : "
                          + ", ".join(f"{i} {f['nom']}" for i, f in sorted(self.fiches.items())))

    def avertissements(self, fiche: dict, carte: str | None) -> list[str]:
        sortie = []
        if self.index is None:
            sortie.append("index.json absent : génération non contrôlée.")
        else:
            if (self.index.get("autres") or {}).get("termine") is False:
                sortie.append("génération du moteur inachevée : la fiche peut être incomplète (gm-moteur).")
            if carte and self.index.get("carte", {}).get("empreinte") != io.empreinte_fichier(carte):
                sortie.append("la carte a changé depuis la dernière génération : actualiser avec gm-moteur.")
            sortie += _moteur.avis_version(self.m, self.index, etat=fiche["id"])
            if (self.index.get("carte") or {}).get("annee") and not self.calendrier():
                sortie.append("calendrier de la partie non fixé : demander à Florian quelle année on joue "
                              "(ligne « Calendrier : … » de chronique.md).")
        if not carte:
            sortie.append("notes de la carte non jointes (--carte) : elles passent avant la fiche.")
        manquantes = [s for s in ("politique", "scene", "diplomatie", "personnages", "culture", "societe") if s not in fiche]
        if not self.geographie(fiche):
            sortie.append("pas d'atlas à côté de moteur/ : positions et distances inconnues, ne pas les deviner "
                          "(le créer avec azgaars-geographie).")
        if manquantes:
            sortie.append("sections absentes de la fiche : " + ", ".join(manquantes) + ".")
        return sortie

    def voisins(self, fiche: dict) -> set[int]:
        """États à frontière commune, d'après l'atlas ; vide sans atlas."""
        chemin = self.m.dossier.parent / "atlas" / "atlas.json"
        etats = io.lire_json(chemin).get("etats", []) if chemin.is_file() else []
        return next((set(e.get("voisins") or []) for e in etats if e.get("id") == fiche["id"]), set())

    def calendrier(self) -> str:
        """Ligne « Calendrier : … » de la chronique : la date jouée, fixée par Florian pour toutes les discussions."""
        trouve = re.search(r"^[^\w\n]*calendrier[^\w\n]*:[^\w\n]*(\w.*)$", lire(self.incarnations / "chronique.md"), re.I | re.M)
        return trouve.group(1).strip() if trouve else ""

    def geographie(self, fiche: dict) -> str:
        """Fiche de l'atlas (azgaars-geographie), à côté de moteur/. Publique : la géographie est connue de tous."""
        fichiers = sorted((self.m.dossier.parent / "atlas").glob(f"{fiche['id']}-*.md"))
        exact = [f for f in fichiers if f.stem == f"{fiche['id']}-{chemins.slug(fiche['nom'])}"]
        return lire((exact or fichiers)[0]) if fichiers else ""

    def fichier_banque(self, nom: str) -> Path | None:
        for dossier in (self.m.banque, self.m.dossier.parent / "docs"):
            if (dossier / nom).is_file():
                return dossier / nom
        return None

    def fiche_personnage(self, fiche: dict, nom: str) -> str:
        """Bloc de personnages.md dont le titre porte ce nom, jusqu'au titre suivant de même rang ou au-dessus.

        Deux formes de titre : « ### Nom — Fonction » (moteur) et une ligne en gras « **Nom — fonction** » (banque docs/).

        Un homonyme rangé sous le titre d'un AUTRE État n'est jamais pris : ce serait livrer sa fiche secrète.
        """
        chemin = self.fichier_banque("personnages.md")
        if chemin is None:
            return ""
        autres = [f["nom"] for f in self.fiches.values() if f["id"] != fiche["id"]]
        prises, rang, etranger = [], 0, 0
        for ligne in chemin.read_text(encoding="utf-8-sig").splitlines():
            titre = re.match(r"(#{1,6})\s+(.*)", ligne) or re.match(r"(\*\*)([^*]+)\*\*\s*$", ligne)
            if rang and re.fullmatch(r"\s*(-{3,}|\*{3,})\s*", ligne):
                break
            if titre:
                niveau, texte = 7 if titre.group(1) == "**" else len(titre.group(1)), titre.group(2)
                if rang and niveau <= rang:
                    break
                if etranger and niveau <= etranger:
                    etranger = 0
                if not rang and not etranger:
                    if niveau > 1 and contient(texte, nom):
                        rang = niveau
                        continue
                    if any(re.sub(r"-\d+$", "", chemins.slug(texte)) == chemins.slug(a) for a in autres):
                        etranger = niveau
            if rang and ligne.strip():
                prises.append(ligne)
        return "\n".join(prises)

    def liens(self, noms: list[str]) -> list[str]:
        chemin = self.fichier_banque("liens-dirigeants.csv")
        if chemin is None or not noms:
            return []
        with chemin.open(encoding="utf-8-sig", newline="") as f:
            lignes = [{(k or "").strip(): (v or "").strip() for k, v in r.items() if isinstance(v, str)}
                      for r in csv.DictReader(f, delimiter=";")]
        cles = {chemins.slug(n) for n in noms}
        # une ligne dont « jusqu'à » est rempli est un lien terminé
        return [" · ".join(f"{k} : {v}" for k, v in r.items() if v) for r in lignes
                if any(chemins.slug(v) in cles for v in r.values() if v)
                and not any(chemins.slug(k) == "jusqu-a" and v for k, v in r.items())]


def contient(texte: str, nom: str) -> bool:
    """Le nom apparaît en mots entiers (« Ada » n'est pas dans « Adama »)."""
    return bool(nom) and f"-{chemins.slug(nom)}-" in f"-{chemins.slug(texte)}-"


def perception(texte: str) -> str:
    """Fiche d'un personnage réduite à ce que les autres voient. Champ non reconnu : caché."""
    gardes = []
    for ligne in texte.splitlines():
        visible = False   # un morceau sans étiquette (« niveau 5 · souveraine ») suit le sort du précédent
        for morceau in re.sub(r"^\s*[-*]\s+", "", ligne).replace("**", "").split(" · "):
            champ = re.match(r"\s*([^:]{1,30}?)\s*:\s*(.*)", morceau)
            if champ:
                visible = chemins.slug(champ.group(1)) in CHAMPS_VISIBLES
                if visible:
                    gardes.append(f"- **{champ.group(1)}** : {champ.group(2).strip()}")
            elif visible:
                gardes[-1] += f" · {morceau.strip()}"
    return "\n".join(gardes)


# --- Journal ---------------------------------------------------------------------------------------

def filtrer_journal(texte: str, noms: list[str], pouvoir: bool) -> str:
    """Lignes visibles : « Public », « Interne » (qui gouverne), « Secret [A ; B] » (nommés). Sans étiquette : interne."""
    cles = {chemins.slug(n) for n in noms if n}
    sortie, titre, visible = [], None, False
    for ligne in texte.splitlines():
        if ligne.startswith("#"):
            titre, visible = (ligne if ligne.startswith("##") else None), False
            continue
        if not ligne.strip():
            continue
        if not ligne[0].isspace():   # une ligne en retrait suit le sort de la précédente
            corps = re.sub(r"^[-*]\s*", "", ligne).replace("**", "")
            secret = re.match(r"secret\s*(?:\[(.*?)\])?", corps, re.I)
            if secret:
                visible = bool(cles & {chemins.slug(n) for n in (secret.group(1) or "").split(";") if n.strip()})
            elif re.match(r"public\s*:", corps, re.I):
                visible = True
            else:
                visible = pouvoir
        if visible:
            if titre:
                sortie += ["", re.split(r"\s+[—–-]\s+", titre)[0] if not pouvoir else titre]
                titre = None
            sortie.append(ligne)
    return "\n".join(sortie).strip()


def entrees_journal(texte: str) -> list[tuple[str, str]]:
    """(titre, corps) de chaque entrée « ## … »."""
    morceaux = re.split(r"^##\s+(.+)$", texte, flags=re.M)
    return [(t.strip(), c.strip()) for t, c in zip(morceaux[1::2], morceaux[2::2])]


def reporter_journal(monde: Monde, fiche: dict, source: str) -> str:
    """Ajoute au journal qui fait foi les entrées d'une autre copie. Le passé n'est jamais réécrit."""
    cible = monde.dossier_etat(fiche) / "journal.md"
    actuel = lire(cible) or f"# Journal de {fiche['nom']}"
    cle = lambda texte: " ".join(texte.split())  # noqa: E731
    connues = {(cle(t), cle(c)) for t, c in entrees_journal(actuel)}
    titres = {t for t, _ in connues}
    nouvelles, conflits = [], []
    for titre, corps in entrees_journal(Path(source).read_text(encoding="utf-8-sig")):
        if (cle(titre), cle(corps)) in connues:
            continue
        if cle(titre) in titres:
            conflits.append(titre)
            continue
        nouvelles.append(f"## {titre}\n{corps}")
        connues.add((cle(titre), cle(corps)))
        titres.add(cle(titre))
    if nouvelles:
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text("\n\n".join([actuel, *nouvelles]) + "\n", encoding="utf-8")
    return "\n".join([f"{len(nouvelles)} entrée(s) ajoutée(s) à {cible}"]
                     + [f"Non recopiée, même titre mais autre texte, à trancher : {t}" for t in conflits])


def lire(chemin: Path) -> str:
    return chemin.read_text(encoding="utf-8-sig").strip() if chemin.is_file() else ""


# --- Dossiers --------------------------------------------------------------------------------------

def vue_publique(fiche: dict) -> dict:
    vue = {s: garder(fiche.get(s) or {}, champs) for s, champs in PUBLIC.items()}
    synthese = fiche.get("synthese") or {}
    vue["reputation"] = {"puissance": (synthese.get("puissance") or {}).get("categorie"), "statut": synthese.get("statut")}
    vue["diplomatie"] = [garder(r, RELATION_PUBLIQUE) for r in (fiche.get("diplomatie") or {}).get("relations") or []]
    return {k: v for k, v in vue.items() if v}


#: Statuts FMG qui méritent la vue publique complète, comme une frontière commune (Enemy : en guerre).
STATUTS_PROCHES = {"Enemy", "Ally", "Suzerain", "Vassal"}


def texte_public(fiche: dict) -> list[str]:
    lignes = [f"## {fiche['nom']} ({fiche['id']})"]
    for section, valeur in vue_publique(fiche).items():
        lignes += [f"- **{LIBELLES.get(section, section)}** :", *en_texte(valeur, 1)]
    return lignes


def resume_public(fiche: dict, relation: dict) -> str:
    """Un État lointain en une ligne, tirée de sa vue publique."""
    vue = vue_publique(fiche)
    reputation = vue.get("reputation") or {}
    details = [("", (vue.get("identite") or {}).get("forme")), ("souverain : ", (vue.get("politique") or {}).get("souverain")),
               ("puissance : ", reputation.get("puissance")), ("", reputation.get("statut")),
               ("avec nous : ", relation.get("relation") or relation.get("statutFMG"))]
    return f"- **{fiche['nom']}** ({fiche['id']}) : " + " · ".join(f"{t}{v}" for t, v in details if v)


def autres_etats(monde: Monde, fiche: dict) -> list[str]:
    """Vue publique complète des voisins, alliés, ennemis en guerre, suzerain et vassaux ; une ligne pour les autres."""
    relations = {r.get("etat"): r for r in (fiche.get("diplomatie") or {}).get("relations") or []}
    proches = monde.voisins(fiche) | {i for i, r in relations.items() if r.get("statutFMG") in STATUTS_PROCHES}
    lointains = []
    lignes, reste = ["", "# Les autres États, vus de l'extérieur"], []
    for i, f in sorted(monde.fiches.items()):
        if i == fiche["id"]:
            continue
        if i in proches:
            lignes += ["", *texte_public(f)]
        elif i in relations:
            lointains.append(resume_public(f, relations[i]))
        else:
            reste.append(f"{f['nom']} ({(f.get('identite') or {}).get('forme') or 'forme inconnue'})")
    if lointains:
        lignes += ["", "## Plus lointains (détail public : commande « public »)", *lointains]
    if reste:
        lignes += ["", "## Sans lien connu", "- " + ", ".join(reste)]
    return lignes if len(lignes) > 2 else []


def notes_carte(carte: str | None, etat: int, public: bool) -> list[str]:
    """Notes (lore) rattachées à l'État. Jamais celles du reste de la carte : elles peuvent trahir les autres."""
    if not carte:
        return []
    import gmw_notes
    siennes, _ = gmw_notes.notes_de_l_etat(io.charger_carte(carte).fmg, etat)
    lignes = []
    for n in siennes:
        if public and n["kind"] not in GENRES_NOTES_PUBLICS:
            continue
        texte = gmw_notes.texte_brut(n["note"])
        if texte:
            lignes += ["", f"## {gmw_notes.GENRES.get(n['kind'], n['kind'])} : {n['name'] or n['id']}", texte]
    regle = ("> La carte fait loi : en cas de contradiction, ses chiffres d'abord, puis ces notes, puis la fiche. "
             "Une note qui donne un autre chiffre que la carte est périmée sur ce point.")
    return ["", "# Notes de la carte", regle, *lignes] if lignes else []


def entete(monde: Monde, titre: str, fiche: dict, carte: str | None) -> list[str]:
    lignes = [f"# {titre}"]
    index = (monde.index or {}).get("carte") or {}
    if index.get("annee"):
        lignes.append(f"Année {index['annee']} {index.get('ere') or ''}".rstrip() + f" · génération {fiche.get('generation')}")
    if monde.calendrier():
        lignes.append(f"Calendrier de la partie : {monde.calendrier()}")
    joues = "\n".join(ligne for ligne in re.sub(r"^# .*\n?", "", lire(monde.incarnations / "discussions.md")).splitlines()
                      if not contient(ligne.split(":")[0], fiche["nom"]))       # lui-même n'est pas « joué ailleurs »
    if joues.strip():
        lignes += ["", "## États joués par leur propre discussion (leur écrire une dépêche, ne jamais les jouer)",
                   joues.strip(), ""]
    return lignes + [f"> Attention : {a}" for a in monde.avertissements(fiche, carte)]


def noms_personnages(fiche: dict) -> list[str]:
    noms = [f["nom"] for f in (fiche.get("personnages") or {}).get("fiches") or []]
    for section, cle in (("scene", "groupes"), ("partis", "partis"), ("mouvements", "mouvements")):
        noms += [e["chef"] for e in (fiche.get(section) or {}).get(cle) or [] if e.get("chef")]
    return list(dict.fromkeys(noms))


def dossier_etat(monde: Monde, fiche: dict, carte: str | None = None) -> str:
    lignes = entete(monde, f"Dossier de l'État : {fiche['nom']} ({fiche['id']})", fiche, carte)
    lignes.append("> Confidentiel : tout ce qui suit est connu de cet État, sauf « Les autres États » (vue publique).")
    for section, valeur in fiche.items():
        if isinstance(valeur, dict):
            lignes += bloc(LIBELLES.get(section, section).capitalize(), valeur)
    cartes = [(n, monde.fiche_personnage(fiche, n)) for n in noms_personnages(fiche)]
    if any(t for _, t in cartes):
        lignes += ["", "# Fiches des personnages"]
        for nom, texte in cartes:
            lignes += ["", f"## {nom}", texte] if texte else []
    lignes += bloc("Liens entre personnages", monde.liens([n for n, _ in cartes]), 1)
    lignes += notes_carte(carte, fiche["id"], public=False)
    journal = lire(monde.dossier_etat(fiche) / "journal.md")
    lignes += ["", "# Journal de l'État", re.sub(r"^# .*\n?", "", journal)] if journal else []
    chronique = lire(monde.incarnations / "chronique.md")
    lignes += ["", "# Chronique publique du monde", re.sub(r"^# .*\n?", "", chronique)] if chronique else []
    return "\n".join(lignes + ["", monde.geographie(fiche)] + autres_etats(monde, fiche)) + "\n"


def acteurs(fiche: dict) -> list[tuple[str, dict]]:
    """(genre, élément) de tous les acteurs d'une fiche."""
    liste = [("groupe", g) for g in (fiche.get("scene") or {}).get("groupes") or []]
    liste += [("parti", p) for p in (fiche.get("partis") or {}).get("partis") or []]
    liste += [("mouvement", x) for x in (fiche.get("mouvements") or {}).get("mouvements") or []]
    connus = set()
    fiches = (fiche.get("personnages") or {}).get("fiches") or []
    for p in [*fiches, *({"nom": n} for n in noms_personnages(fiche))]:
        if chemins.slug(p["nom"]) not in connus:
            connus.add(chemins.slug(p["nom"]))
            liste.append(("personnage", p))
    return liste


def trouver_acteur(fiche: dict, nom: str) -> tuple[str, dict]:
    tous = acteurs(fiche)
    cle = chemins.slug(nom)
    exacts = [a for a in tous if cle in (chemins.slug(a[1]["nom"]), a[1].get("id"))]
    trouves = exacts or [a for a in tous if contient(a[1]["nom"], nom)]
    if len(trouves) != 1:
        raise Introuvable(f"acteur « {nom} » {'ambigu' if trouves else 'introuvable'} dans {fiche['nom']}. Choix : "
                          + " ; ".join(f"{a['nom']} ({g})" for g, a in (trouves or tous)))
    return trouves[0]


def au_pouvoir(fiche: dict, genre: str, acteur: dict) -> bool:
    """Gouverne-t-il ? Un personnage : cité comme souverain ou gouvernement, ou chef d'un groupe ou parti au pouvoir."""
    if genre in ("groupe", "parti"):
        return acteur.get("position") == "pouvoir"
    if genre == "mouvement":
        return False
    politique = fiche.get("politique") or {}
    if any(contient(politique.get(c) or "", acteur["nom"]) for c in ("souverain", "gouvernement")):
        return True
    return any(e.get("position") == "pouvoir" and chemins.slug(e.get("chef") or "") == chemins.slug(acteur["nom"])
               for g, e in acteurs(fiche) if g in ("groupe", "parti"))


def dossier_acteur(monde: Monde, fiche: dict, nom: str, carte: str | None = None, acces: str | None = None,
                   choisi: tuple[str, dict] | None = None) -> str:
    genre, acteur = choisi or trouver_acteur(fiche, nom)
    pouvoir = acces == "pouvoir" if acces else au_pouvoir(fiche, genre, acteur)
    lignes = entete(monde, f"Dossier d'acteur : {acteur['nom']} ({genre}), {fiche['nom']}", fiche, carte)
    lignes.append(f"> Accès aux dossiers du gouvernement : {'oui' if pouvoir else 'non'}. "
                  "Ce qui n'est pas dans ce dossier, l'acteur l'ignore.")
    lignes.append(f"> Empreinte de sa fiche : {empreinte_acteur(monde, fiche, genre, acteur)}")
    lignes += bloc("Lui-même", acteur)
    statut, jeu = carte_de_jeu(monde, fiche, genre, acteur)
    if statut == "à jour":
        lignes += ["", "# Carte de jeu : comment le jouer (en cas de contradiction, la fiche l'emporte)", jeu]
    elif statut == "périmée":
        lignes.append("> Attention : carte de jeu périmée, non jointe. La refaire depuis la fiche.")

    # les siens : ceux dont il connaît les cartes de l'intérieur
    siens = [acteur]
    groupes = (fiche.get("scene") or {}).get("groupes") or []
    partis = (fiche.get("partis") or {}).get("partis") or []
    if genre == "personnage":
        siens += [e for g, e in acteurs(fiche) if g != "personnage" and chemins.slug(e.get("chef") or "") == chemins.slug(acteur["nom"])]
    if genre == "parti":
        siens += [g for g in groupes if g.get("id") in acteur.get("groupes", [])]
    lignes += bloc("Les siens", siens[1:])

    # un parti n'apprend pas pour autant les secrets de chaque groupe qui le compose
    inities = [acteur] if genre == "parti" else siens
    mes_noms = [str(e[c]) for e in inities for c in ("nom", "id", "chef") if e.get(c)]
    mes_chefs = [acteur["nom"]] if genre == "personnage" else [acteur["chef"]] if acteur.get("chef") else []
    for chef in mes_chefs:
        texte = monde.fiche_personnage(fiche, chef)
        lignes += ["", f"## Fiche personnelle : {chef}", texte] if texte else []
    lignes += bloc("Liens personnels", monde.liens(mes_chefs))

    lignes += ["", "# La scène politique, vue de sa place"]
    prises = {id(e) for e in siens}
    lignes += bloc("Groupes", [garder(g, GROUPE_PUBLIC) for g in groupes if id(g) not in prises])
    lignes += bloc("Partis", [garder(p, PARTI_PUBLIC) for p in partis if id(p) not in prises])
    lignes += bloc("Mouvements", [garder(x, MOUVEMENT_PUBLIC) for x in (fiche.get("mouvements") or {}).get("mouvements") or []
                                  if id(x) not in prises])
    autres = [p for p in noms_personnages(fiche) if chemins.slug(p) not in {chemins.slug(c) for c in mes_chefs}]
    if autres:
        lignes += ["", "## Personnages, tels qu'on les perçoit"]
        roles = {p["nom"]: p.get("role") for p in (fiche.get("personnages") or {}).get("fiches") or []}
        for p in autres:
            lignes += [f"### {p}" + (f" ({roles[p]})" if roles.get(p) else ""), *filter(None, [perception(monde.fiche_personnage(fiche, p))])]

    lignes += ["", "# Le pays"]
    vue = vue_publique(fiche)
    for section in dict.fromkeys([*vue, *PUBLIC_INTERIEUR]):
        if section in ("personnages", "reputation") or (pouvoir and section in GOUVERNEMENT):
            continue
        valeur = vue.get(section) or {}
        if isinstance(valeur, dict):
            valeur = {**valeur, **garder(fiche.get(section) or {}, PUBLIC_INTERIEUR.get(section, []))}
        lignes += bloc(LIBELLES.get(section, section).capitalize(), valeur)
    if pouvoir:
        lignes += ["", "# Dossiers du gouvernement"]
        for section in GOUVERNEMENT:
            lignes += bloc(LIBELLES.get(section, section).capitalize(), fiche.get(section))

    lignes += notes_carte(carte, fiche["id"], public=True)
    journal = filtrer_journal(lire(monde.dossier_etat(fiche) / "journal.md"), mes_noms, pouvoir)
    lignes += ["", "# Ce qu'il sait des affaires récentes", journal] if journal else []
    chronique = lire(monde.incarnations / "chronique.md")
    lignes += ["", "# Chronique publique du monde", re.sub(r"^# .*\n?", "", chronique)] if chronique else []
    return "\n".join(lignes + ["", monde.geographie(fiche)] + autres_etats(monde, fiche)) + "\n"


# --- Cartes de jeu -----------------------------------------------------------------------------------
# La fiche dit qui il est, la carte comment le jouer. La carte est dérivée : elle porte l'empreinte de sa fiche.

#: Ce qui définit durablement un groupe, un parti ou un mouvement. Poids, tendance et soutien varient sans le changer.
FOND = ("nom", "type", "forme", "categorie", "porteurs", "chef", "leviers", "orientation", "revendications", "plateforme",
        "demandes", "groupes", "position", "radicalisme", "role")


def fiche_source(monde: Monde, fiche: dict, genre: str, acteur: dict) -> str:
    """Texte dont la carte est la traduction : l'entrée de l'acteur, et la fiche du personnage (ou du chef)."""
    lignes = en_texte({c: acteur[c] for c in FOND if acteur.get(c)})
    personne = acteur["nom"] if genre == "personnage" else acteur.get("chef")
    texte = monde.fiche_personnage(fiche, personne) if personne else ""
    return "\n".join(lignes + ([f"## {personne}", texte] if texte else []))


def empreinte_acteur(monde: Monde, fiche: dict, genre: str, acteur: dict) -> str:
    # les espaces et la mise en page ne comptent pas ; le moindre mot, si
    brut = json.dumps({c: acteur.get(c) for c in FOND}, ensure_ascii=False, sort_keys=True)
    texte = " ".join((brut + " " + fiche_source(monde, fiche, genre, acteur)).split())
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()[:12]


def nom_fichier(genre: str, acteur: dict) -> str:
    return f"{genre}-{chemins.slug(acteur['nom'])}.md"


def chemin_carte(monde: Monde, fiche: dict, genre: str, acteur: dict) -> Path:
    return monde.dossier_etat(fiche) / "cartes" / nom_fichier(genre, acteur)


MARQUE = re.compile(r"^<!-- empreinte : (\w+).*?-->\n?", re.M)


def carte_de_jeu(monde: Monde, fiche: dict, genre: str, acteur: dict) -> tuple[str, str]:
    """(« absente », « périmée » ou « à jour », texte sans l'empreinte)."""
    texte = lire(chemin_carte(monde, fiche, genre, acteur))
    if not texte:
        return "absente", ""
    marque = MARQUE.search(texte)
    bonne = marque and marque.group(1) == empreinte_acteur(monde, fiche, genre, acteur)
    return ("à jour" if bonne else "périmée"), MARQUE.sub("", texte).strip()


def ecrire_carte(monde: Monde, fiche: dict, genre: str, acteur: dict, texte: str) -> Path:
    texte = MARQUE.sub("", texte).strip()
    if not texte:
        raise ValueError("carte de jeu vide.")
    doublons = {c for c in re.findall(r"^\s*[-*]?\s*\**(\w+)\**\s*:", texte, re.M)
                if chemins.slug(c) in ("veut", "craint", "limite", "defend")}
    if doublons:
        raise ValueError(f"la carte recopie la fiche ({', '.join(sorted(doublons))}) : ne garder que la façon de jouer.")
    cible = chemin_carte(monde, fiche, genre, acteur)
    cible.parent.mkdir(parents=True, exist_ok=True)
    marque = f"<!-- empreinte : {empreinte_acteur(monde, fiche, genre, acteur)} · générée depuis la fiche, ne pas corriger ici -->"
    cible.write_text(f"{marque}\n{texte}\n", encoding="utf-8")
    return cible


def etat_cartes(monde: Monde, fiche: dict, nom: str | None) -> str:
    if nom is None:
        return "\n".join(f"- {carte_de_jeu(monde, fiche, g, a)[0]} : {a['nom']} ({g})" for g, a in acteurs(fiche))
    genre, acteur = trouver_acteur(fiche, nom)
    lignes = [f"{acteur['nom']} ({genre}) : carte {carte_de_jeu(monde, fiche, genre, acteur)[0]}"]
    if genre == "personnage" and not monde.fiche_personnage(fiche, acteur["nom"]):
        lignes.append("Pas de fiche de caractère : déduire son comportement des intérêts de son groupe ou mouvement.")
    return "\n".join([*lignes, "", "# Fiche à traduire", fiche_source(monde, fiche, genre, acteur)])


# --- Carnets secrets ---------------------------------------------------------------------------------

CARNET = """# Carnet des secrets : {nom}
> Écrit par l'auteur de l'intrigue, puis tenu par le gardien. La discussion qui joue l'État ne l'ouvre pas.

## À savoir (factions, leviers, personnages utiles)
## Intrigues (but réel, niveau 1 réserve / 2 manœuvre / 3 complot, complices, moyens)
## Étapes et traces laissées
## Ce qui fait avancer, ce qui fait renoncer, comment cela peut éclater
## Ce qui a déjà été vu, et par qui
## Fausses pistes, promesses et mensonges
## Suivi (date, cause, changement)
"""


def carnet(monde: Monde, fiche: dict, arbitre: bool = False) -> str:
    chemin = monde.dossier_etat(fiche) / "secrets" / "carnet.md"
    if arbitre:
        return lire(chemin) or "Carnet absent."
    if chemin.is_file():
        return f"Carnet existant : {chemin}"
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(CARNET.format(nom=fiche["nom"]), encoding="utf-8")
    return f"Carnet créé : {chemin}"


def preparer(monde: Monde, fiche: dict, carte: str | None = None, remplacer: bool = False,
             avec_acteurs: bool = False) -> list[Path]:
    dossier = monde.dossier_etat(fiche)
    cible = dossier / "dossier.md"
    if cible.exists() and not remplacer:
        raise OSError(f"{cible} existe déjà : --remplacer pour le régénérer (le journal est gardé).")
    texte = dossier_etat(monde, fiche, carte)
    dossiers_acteurs = {nom_fichier(g, a): dossier_acteur(monde, fiche, a["nom"], carte, choisi=(g, a))
                        for g, a in acteurs(fiche)} if avec_acteurs else {}
    dossier.mkdir(parents=True, exist_ok=True)
    cible.write_text(texte, encoding="utf-8")
    ecrits = [cible]
    journal = dossier / "journal.md"
    if not journal.exists():
        journal.write_text(f"# Journal de {fiche['nom']}\n", encoding="utf-8")
        ecrits.append(journal)
    for nom, contenu in dossiers_acteurs.items():
        (dossier / "acteurs").mkdir(exist_ok=True)
        ecrits.append(dossier / "acteurs" / nom)
        ecrits[-1].write_text(contenu, encoding="utf-8")
    return ecrits


def lister(monde: Monde, etat: str | None) -> str:
    if etat is None:
        return "\n".join(f"{i} {f['nom']} : {len(acteurs(f))} acteurs" for i, f in sorted(monde.fiches.items()))
    fiche = monde.etat(etat)
    return "\n".join([f"{fiche['nom']} ({fiche['id']})"] + [
        f"- {genre} : {a['nom']}" + (f" ({a['role']})" if a.get("role") else "")
        + (" [au pouvoir]" if au_pouvoir(fiche, genre, a) else "") for genre, a in acteurs(fiche)])


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sous = parser.add_subparsers(dest="commande", required=True)
    for nom in ("lister", "etat", "acteur", "preparer", "carte", "carnet", "journal", "public"):
        p = sous.add_parser(nom)
        p.add_argument("moteur", help="dossier moteur/ du monde")
        if nom == "lister":
            p.add_argument("--etat")
            continue
        p.add_argument("etat", help="numéro FMG ou nom de l'État")
        if nom == "acteur":
            p.add_argument("nom", help="nom ou id d'un groupe, parti, mouvement ou personnage")
            p.add_argument("--acces", choices=("pouvoir", "dehors"), help="impose l'accès aux dossiers du gouvernement")
        if nom == "carnet":
            p.add_argument("--arbitre", action="store_true", help="afficher le contenu (seulement si Florian le demande)")
            continue
        if nom == "public":
            continue
        if nom == "journal":
            p.add_argument("--reporter", metavar="AUTRE.md", required=True, help="copie dont les entrées manquent ici")
            continue
        if nom == "carte":
            p.add_argument("nom", nargs="?", help="acteur ; sans nom : état de toutes les cartes de jeu")
            p.add_argument("--ecrire", metavar="FICHIER.md", help="carte rédigée, à ranger avec l'empreinte de la fiche")
            continue
        if nom == "preparer":
            p.add_argument("--acteurs", action="store_true", help="écrire aussi un dossier par acteur")
            p.add_argument("--remplacer", action="store_true")
        p.add_argument("--carte", help="carte .map, pour y lire les notes de l'État (lecture seule)")
    a = parser.parse_args(argv)
    try:
        monde = Monde(a.moteur)
        if a.commande == "lister":
            print(lister(monde, a.etat))
        elif a.commande == "etat":
            print(dossier_etat(monde, monde.etat(a.etat), a.carte), end="")
        elif a.commande == "acteur":
            print(dossier_acteur(monde, monde.etat(a.etat), a.nom, a.carte, a.acces), end="")
        elif a.commande == "carnet":
            print(carnet(monde, monde.etat(a.etat), a.arbitre))
        elif a.commande == "public":
            print("\n".join(texte_public(monde.etat(a.etat))))
        elif a.commande == "journal":
            print(reporter_journal(monde, monde.etat(a.etat), a.reporter))
        elif a.commande == "carte":
            fiche = monde.etat(a.etat)
            if a.ecrire and not a.nom:
                raise Introuvable("--ecrire demande le nom d'un acteur.")
            if a.ecrire:
                genre, acteur = trouver_acteur(fiche, a.nom)
                print(f"Écrit : {ecrire_carte(monde, fiche, genre, acteur, Path(a.ecrire).read_text(encoding='utf-8-sig'))}")
            else:
                print(etat_cartes(monde, fiche, a.nom))
        else:
            for chemin in preparer(monde, monde.etat(a.etat), a.carte, a.remplacer, a.acteurs):
                print(f"Écrit : {chemin}")
    except Introuvable as e:
        print(f"ERREUR : {e}", file=sys.stderr)
        return 2
    except (OSError, ValueError, KeyError, io.ErreurCarte) as e:
        print(f"ERREUR : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
