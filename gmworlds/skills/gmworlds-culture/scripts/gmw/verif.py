"""Vérificateur du dossier `moteur/` : schémas, chiffres = carte, règles de cohérence.

Chaque règle a un code (V01…) décrit dans `references/regles.md`. Une erreur rend le dossier
non conforme ; un avertissement est à lire mais ne bloque pas. Les listes connues (régimes, lois,
groupes, strates, secteurs, recrutement) viennent du profil résolu `moteur/profil.json` et des
fichiers de `moteur/extensions/` (D17) : aucun catalogue dans ce code. Une valeur hors liste est
un avertissement, jamais une erreur (plan §7).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import chemins, corrections as _corrections, faits as _faits, profils as _profils, regles as _regles, schema

ERREUR, AVERTISSEMENT = "erreur", "avertissement"


@dataclass
class Constat:
    regle: str
    niveau: str
    fichier: str
    message: str

    def texte(self) -> str:
        etiquette = "ERREUR" if self.niveau == ERREUR else "Avertissement"
        return f"{etiquette} [{self.regle}] {self.fichier} : {self.message}"


@dataclass
class Rapport:
    dossier: str
    constats: list[Constat] = field(default_factory=list)
    fiches: int = 0

    def ajouter(self, regle: str, niveau: str, fichier: str, message: str) -> None:
        self.constats.append(Constat(regle, niveau, fichier, message))

    @property
    def erreurs(self) -> list[Constat]:
        return [c for c in self.constats if c.niveau == ERREUR]

    @property
    def avertissements(self) -> list[Constat]:
        return [c for c in self.constats if c.niveau == AVERTISSEMENT]

    def regles(self, niveau: str | None = None) -> set[str]:
        return {c.regle for c in self.constats if niveau is None or c.niveau == niveau}

    def texte(self) -> str:
        lignes = [c.texte() for c in self.erreurs] + [c.texte() for c in self.avertissements]
        bilan = "conforme" if not self.erreurs else "NON conforme"
        lignes.append(f"{self.dossier} : {bilan} — {self.fiches} fiche(s), {len(self.erreurs)} erreur(s), "
                      f"{len(self.avertissements)} avertissement(s).")
        return "\n".join(lignes)


# --- Catalogue du profil résolu et des extensions --------------------------------------------------

LISTES = ("regimes", "groupes", "strates", "secteurs", "recrutement", "legislatifs")


def _id(element) -> str | None:
    if isinstance(element, str):
        return chemins.slug(element)
    if isinstance(element, dict) and element.get("id"):
        return str(element["id"])
    return None


def _noms(element) -> set[str]:
    if isinstance(element, str):
        return {element.casefold(), chemins.slug(element)}
    if isinstance(element, dict):
        return {str(element.get(k)).casefold() for k in ("id", "nom") if element.get(k)}
    return set()


class Catalogue:
    """Ce que le monde connaît, lu dans un profil résolu (listes, options de loi, règles)."""

    def __init__(self, resolu: dict | None = None, sources: list[str] | None = None) -> None:
        self.ids: dict[str, set[str]] = {n: set() for n in LISTES}
        self.lois: dict[str, set[str]] = {}
        self.sources = sources or []
        self.regles: dict = {}
        resolu = resolu or {}
        for liste in LISTES:
            for element in resolu.get(liste, []) or []:
                self.ids[liste] |= _noms(element) | ({_id(element)} if _id(element) else set())
        for loi in resolu.get("lois", []) or []:
            if isinstance(loi, dict) and loi.get("domaine"):
                options = self.lois.setdefault(str(loi["domaine"]).casefold(), set())
                for option in loi.get("options", []) or []:
                    options |= _noms(option) | ({_id(option)} if _id(option) else set())
        if isinstance(resolu.get("regles"), dict):
            self.regles = resolu["regles"]

    def connait(self, liste: str, valeur) -> bool:
        return valeur is None or str(valeur).casefold() in self.ids[liste] or chemins.slug(str(valeur)) in self.ids[liste]

    def vide(self) -> bool:
        return not self.sources


def charger_catalogue(dossier: Path, rapport: Rapport | None = None) -> Catalogue:
    """Profil résolu `profil.json`, puis chaque `extensions/*.json` appliqué par-dessus avec les règles
    d'empilement de `gmw.profils` (une extension ajoutée après la résolution compte donc aussi)."""
    resolu: dict = {}
    sources: list[str] = []
    profil = dossier / "profil.json"
    if profil.is_file():
        try:
            resolu = json.loads(profil.read_text(encoding="utf-8-sig"))
            sources.append("profil.json")
        except ValueError:
            pass                                    # signalé par V01
    for chemin in sorted((dossier / "extensions").glob("*.json")):
        nom = f"extensions/{chemin.name}"
        try:
            donnees = json.loads(chemin.read_text(encoding="utf-8-sig"))
        except ValueError as e:
            if rapport:
                rapport.ajouter("V01", ERREUR, nom, f"JSON invalide ({e}).")
            continue
        if not isinstance(donnees, dict):
            continue
        if "format" in donnees:
            r = schema.valider(donnees, nom, "profil")
            if rapport:
                for message in r.erreurs:
                    rapport.ajouter("V01", ERREUR, nom, message)
            if not r.valide:
                continue
        resolu = _profils.appliquer(resolu, {k: v for k, v in donnees.items() if k != "domaines"})
        sources.append(nom)
    return Catalogue(resolu, sources)


# --- Règles ---------------------------------------------------------------------------------------

def _lire_json(chemin: Path, rapport: Rapport, type_attendu: str):
    """Charge et valide un fichier du contrat (V01). Rend les données, ou None si illisible."""
    r = schema.valider_fichier(chemin, type_attendu)
    nom = chemin.relative_to(Path(rapport.dossier)).as_posix() if chemin.is_relative_to(Path(rapport.dossier)) else chemin.name
    for message in r.erreurs:
        rapport.ajouter("V01", ERREUR, nom, message)
    for message in r.avertissements:
        rapport.ajouter("V01", AVERTISSEMENT, nom, message)
    try:
        return json.loads(chemin.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


CHIFFRES = [
    # (section de fiche, champ de fiche, chemin dans les faits, nature)
    ("identite", "population.totale", "population.totale", "entier"),
    ("identite", "villes", "villes", "entier"),
    ("identite", "capitale.id", "capitale.id", "entier"),
    ("finances", "recettes", "finances.recettes", "montant"),
    ("finances", "rangRecettes", "finances.rangRecettes", "entier"),
    ("finances", "solde", "finances.solde", "montant"),
    ("finances", "rangSolde", "finances.rangSolde", "entier"),
    ("finances", "corruptionPct", "finances.corruptionPct", "entier"),
    ("finances", "detourne", "finances.detourne", "montant"),
    ("finances", "taxeVentes", "finances.taxeVentes", "fraction"),
    ("finances", "capitation", "finances.capitation", "fraction"),
    ("forces", "effectif", "forces.effectif", "entier"),
    ("forces", "partPopulation", "forces.partPopulation", "fraction"),
    ("forces", "rang", "forces.rang", "entier"),
    ("forces", "regiments", "forces.regiments", "entier"),
    ("forces", "formationsNavales", "forces.formationsNavales", "entier"),
    ("forces", "partDepenses", "forces.partDepenses", "fraction"),
    ("synthese", "puissance.indice", "puissance.indiceExact", "indice"),
    ("synthese", "puissance.rang", "puissance.rang", "entier"),
    ("synthese", "puissance.sur", "puissance.sur", "entier"),
    ("synthese", "puissance.categorie", "puissance.categorie", "texte"),
]


def _get(objet, chemin: str):
    for cle in chemin.split("."):
        if not isinstance(objet, dict) or cle not in objet:
            return None
        objet = objet[cle]
    return objet


def _regle_chiffres(rapport, nom, fiche, f, regles, economie_calculee: bool) -> None:
    """V03 chiffres = carte ; V04 chiffre absent reste absent."""
    for section, champ, chemin_faits, nature in CHIFFRES:
        if section not in fiche:
            continue
        valeur = _get(fiche[section], champ)
        if valeur is None:
            continue
        attendu = _get(f, chemin_faits)
        if attendu is None:
            rapport.ajouter("V04", ERREUR, nom, f"{section}.{champ} = {valeur} alors que la carte ne donne pas ce chiffre "
                                                "(un chiffre absent reste absent, jamais inventé).")
            continue
        ok = valeur == attendu if nature == "texte" else _regles.egal(valeur, attendu, nature, regles)
        if not ok:
            rapport.ajouter("V03", ERREUR, nom, f"{section}.{champ} = {valeur}, la carte donne {attendu}.")
    # dépenses : montant et part par poste
    depenses_faits = {d["poste"]: d for d in f.get("finances", {}).get("depenses", [])}
    for d in fiche.get("finances", {}).get("depenses", []) or []:
        ref = depenses_faits.get(d.get("poste"))
        if ref is None:
            rapport.ajouter("V04" if not economie_calculee else "V03", ERREUR, nom,
                            f"poste de dépense « {d.get('poste')} » absent de la carte.")
            continue
        if not _regles.egal(d.get("montant"), ref["montant"], "montant", regles):
            rapport.ajouter("V03", ERREUR, nom, f"dépense {d['poste']} = {d.get('montant')}, la carte donne {ref['montant']}.")
        if "part" in d and not _regles.egal(d["part"], ref["part"], "fraction", regles):
            rapport.ajouter("V03", ERREUR, nom, f"part de la dépense {d['poste']} = {d['part']}, la carte donne {ref['part']}.")
    if not economie_calculee and any(k in fiche.get("finances", {}) for k in ("recettes", "solde", "depenses")):
        rapport.ajouter("V04", ERREUR, nom, "finances chiffrées alors que l'économie de la carte n'est pas calculée.")


def _regle_scene(rapport, nom, fiche, regles) -> None:
    """V05 poids total proche de 100 (tolérance selon les groupes infimes) et niveau cohérent avec le poids ;
    V06 au moins un groupe au pouvoir."""
    groupes = fiche.get("scene", {}).get("groupes")
    if not groupes:
        return
    total = sum(g.get("poids", 0) for g in groupes)
    attendu = regles["scene"]["totalPoids"]
    tolerance = _regles.tolerance_somme(groupes, regles)
    if abs(total - attendu) > tolerance:
        rapport.ajouter("V05", ERREUR, nom, f"poids de la scène politique = {total:g}, attendu {attendu} "
                        f"(à {tolerance:g} près, selon les groupes infimes).")
    for g in groupes:
        niveau = g.get("niveau")
        fourchette = _regles.fourchette_du_niveau(niveau, regles) if niveau else None
        if fourchette is None:
            continue
        bas, haut = fourchette
        poids = g.get("poids", 0)
        if poids < bas or (haut is not None and poids >= haut):
            reel = _regles.niveau_du_poids(poids, regles)
            rapport.ajouter("V05", ERREUR, nom, f"groupe « {g.get('nom') or g.get('id')} » : poids {poids:g} hors de la "
                            f"fourchette du niveau {niveau} (c'est un poids de niveau {reel}).")
    if not any(g.get("position") in regles["scene"]["positionsPouvoir"] for g in groupes):
        rapport.ajouter("V06", ERREUR, nom, "aucun groupe de la scène politique n'est au pouvoir (position « pouvoir »).")


def _population(fiche: dict, f: dict | None) -> float | None:
    if f is not None and isinstance(f.get("population"), dict):
        return f["population"].get("totale")
    return ((fiche.get("identite") or {}).get("population") or {}).get("totale")


def _regle_richesse(rapport, nom, fiche, f, regles) -> None:
    """V16 nombre de groupes de la scène selon la taille ; V17 atouts et fragilités assez nombreux ;
    V18 la fiche politique dit qui décide les lois (avertissements : repères, pas des contraintes)."""
    reperes = _regles.richesse(_population(fiche, f), regles)
    if not reperes:
        return
    palier = f"{reperes['palier']}" if reperes.get("palier") else "cette taille"
    groupes = (fiche.get("scene") or {}).get("groupes")
    if groupes:
        n = len(_regles.groupes_comptes(groupes, regles))      # les groupes infimes ne comptent pas
        if not reperes["groupesMin"] <= n <= reperes["groupesMax"]:
            rapport.ajouter("V16", AVERTISSEMENT, nom, f"{n} groupe(s) d'intérêt (hors infimes), repère pour un {palier} : "
                            f"{reperes['groupesMin']} à {reperes['groupesMax']}.")
        ideo = sum(1 for g in groupes if g.get("type") == "ideologique")
        if ideo < reperes["groupesIdeologiquesMin"]:
            rapport.ajouter("V16", AVERTISSEMENT, nom, f"{ideo} groupe(s) idéologique(s), "
                            f"au moins {reperes['groupesIdeologiquesMin']} attendu(s).")
    syn = fiche.get("synthese") or {}
    for cle, libelle, mini in (("atouts", "atout(s)", reperes["atoutsMin"]),
                               ("fragilites", "fragilité(s)", reperes["fragilitesMin"])):
        if cle in syn and len(syn[cle] or []) < mini:
            rapport.ajouter("V17", AVERTISSEMENT, nom, f"{len(syn[cle] or [])} {libelle}, repère pour un {palier} : "
                            f"au moins {mini}, chacun appuyé sur un fait de la carte.")
    pol = fiche.get("politique") or {}
    if pol.get("legislatif") or pol.get("organes"):
        roles = [o.get("role") for o in [pol.get("legislatif") or {}] + list(pol.get("organes") or []) if isinstance(o, dict)]
        if not any(roles) and not pol.get("processusLegislatif"):
            rapport.ajouter("V18", AVERTISSEMENT, nom, "la fiche ne dit pas qui décide les lois : ajouter "
                            "« organes » (rôle de chacun) ou « processusLegislatif ».")


def _regle_depenses_triees(rapport, nom, fiche) -> None:
    """V07 dépenses triées par importance."""
    montants = [d.get("montant", 0) for d in fiche.get("finances", {}).get("depenses", []) or []]
    if montants != sorted(montants, reverse=True):
        rapport.ajouter("V07", AVERTISSEMENT, nom, "dépenses non triées par montant décroissant.")


def _regle_statut(rapport, nom, fiche, f) -> None:
    """V08 statut de guerre = carte."""
    statut = fiche.get("synthese", {}).get("statut")
    if statut is None:
        return
    en_guerre = f.get("statut") == "en-guerre"
    if (statut == "en-guerre") != en_guerre:
        noms = ", ".join(str(g) for g in f.get("guerres", [])) or "aucune guerre"
        rapport.ajouter("V08", ERREUR, nom, f"statut « {statut} » alors que la carte dit {'en guerre' if en_guerre else 'en paix'} ({noms}).")


def _regle_diplomatie(rapport, nom, fiche, f) -> None:
    """V09 statuts diplomatiques = carte."""
    statuts = {d["etat"]: d["statutFMG"] for d in f.get("diplomatie", [])}
    for r in fiche.get("diplomatie", {}).get("relations", []) or []:
        attendu = statuts.get(r.get("etat"))
        if attendu is None:
            rapport.ajouter("V09", ERREUR, nom, f"relation avec l'État n° {r.get('etat')}, absent de la carte.")
        elif r.get("statutFMG") != attendu:
            rapport.ajouter("V09", ERREUR, nom, f"statut FMG envers l'État n° {r['etat']} = {r.get('statutFMG')}, la carte donne {attendu}.")


def _regle_societe(rapport, nom, fiche, f, regles) -> None:
    """V10 parts de cultures et de religions = carte ; minorités notables présentes."""
    societe = fiche.get("societe", {})
    for liste in ("cultures", "religions"):
        if liste not in societe:
            continue
        faits_par_id = {c["id"]: c for c in f.get(liste, [])}
        faits_par_nom = {c["nom"].casefold(): c for c in f.get(liste, [])}
        vus = set()
        for c in societe[liste]:
            ref = faits_par_id.get(c.get("id")) if "id" in c else faits_par_nom.get(str(c.get("nom")).casefold())
            if ref is None:
                if "id" in c:
                    rapport.ajouter("V10", ERREUR, nom, f"{liste} : « {c.get('nom')} » (n° {c['id']}) absente du territoire sur la carte.")
                continue
            vus.add(ref["id"])
            if "part" in c and not _regles.egal(c["part"], ref["part"], "fraction", regles):
                rapport.ajouter("V10", ERREUR, nom, f"{liste} : part de « {c.get('nom')} » = {c['part']}, la carte donne {ref['part']}.")
        for ref in f.get(liste, []):
            if ref["classe"] != "trace" and ref["id"] not in vus:
                rapport.ajouter("V10", AVERTISSEMENT, nom, f"{liste} : « {ref['nom']} » ({ref['part']:.0%} du territoire, "
                                                          f"{ref['classe']}) n'apparaît pas dans la fiche.")


def _regle_catalogue(rapport, nom, fiche, cat: Catalogue) -> None:
    """V11 valeurs connues du profil résolu et des extensions (hors liste = avertissement)."""
    if cat.vide():
        return
    hors = []
    politique = fiche.get("politique", {})
    if not cat.connait("regimes", politique.get("regimeId")):
        hors.append(f"régime « {politique['regimeId']} »")
    for loi in politique.get("lois", []) or []:
        domaine = str(loi.get("domaine", "")).casefold()
        if domaine not in cat.lois:
            hors.append(f"domaine de loi « {loi.get('domaine')} »")
        elif loi.get("option") and str(loi["option"]).casefold() not in cat.lois[domaine] \
                and chemins.slug(str(loi["option"])) not in cat.lois[domaine]:
            hors.append(f"option « {loi['option']} » de la loi « {loi.get('domaine')} »")
    if cat.ids["legislatifs"]:                     # profils sans liste « legislatifs » : rien à contrôler
        organes = [politique.get("legislatif") or {}] + list(politique.get("organes") or [])
        for o in organes:
            if isinstance(o, dict) and o.get("id") and not cat.connait("legislatifs", o["id"]):
                hors.append(f"organe « {o['id']} »")
    for g in fiche.get("scene", {}).get("groupes", []) or []:
        if g.get("id") and not cat.connait("groupes", g["id"]):
            hors.append(f"groupe « {g['id']} »")
    for s in fiche.get("societe", {}).get("strates", []) or []:
        if s.get("id") and not cat.connait("strates", s["id"]):
            hors.append(f"strate « {s['id']} »")
    for s in fiche.get("economie", {}).get("secteurs", []) or []:
        if s.get("id") and not cat.connait("secteurs", s["id"]):
            hors.append(f"secteur « {s['id']} »")
    if not cat.connait("recrutement", fiche.get("militaire", {}).get("recrutementId")):
        hors.append(f"recrutement « {fiche['militaire']['recrutementId']} »")
    for h in hors:
        rapport.ajouter("V11", AVERTISSEMENT, nom, f"{h} absent du profil et des extensions (hors liste : accepté, à justifier).")


def _regle_corrections(rapport, nom, fiche, corr: dict | None) -> None:
    """V12 chaque correction à valeur imposée est bien dans la fiche."""
    for c in _corrections.pour_etat(corr, fiche.get("id")):
        if "valeur" not in c:
            continue
        try:
            valeur = _corrections.lire(fiche, c["champ"])
        except _corrections.CheminIntrouvable:
            rapport.ajouter("V12", ERREUR, nom, f"correction « {c['champ']} » non appliquée : champ absent de la fiche.")
            continue
        except _corrections.CheminInvalide as e:
            rapport.ajouter("V12", ERREUR, "corrections.json", str(e))
            continue
        attendu = c["valeur"]
        if isinstance(attendu, dict) and isinstance(valeur, dict):
            ok = all(valeur.get(k) == v for k, v in attendu.items())
        else:
            ok = valeur == attendu
        if not ok:
            rapport.ajouter("V12", ERREUR, nom, f"correction « {c['champ']} » non appliquée : fiche = {valeur!r}, "
                                                f"Florian a fixé {attendu!r}.")


# --- Point d'entrée -------------------------------------------------------------------------------

def _regle_tableaux(rapport, dossier: Path) -> None:
    """V15 tableaux CSV générés (tableaux/, ancien emplacement banque/) identiques aux fiches."""
    from . import chemins as _chemins, tableaux as _tableaux
    m = _chemins.Moteur(dossier)
    if not m.tableaux.is_dir():
        return                                         # génération pas encore commencée
    try:
        ecarts = _tableaux.ecarts(m)
    except (ValueError, KeyError, OSError) as e:
        rapport.ajouter("V15", ERREUR, "tableaux/", f"impossible de recalculer les CSV ({e}).")
        return
    for rel in ecarts:
        rapport.ajouter("V15", ERREUR, rel, "absent ou différent des fiches : lancer gmw_tableaux.py (jamais à la main).")


def verifier(dossier: str | Path, carte=None, regles: dict | None = None) -> Rapport:
    """Contrôle tout un dossier `moteur/`. `carte` : `gmw.io.Carte` facultative (faits recalculés, empreinte)."""
    dossier = Path(dossier)
    rapport = Rapport(dossier=str(dossier))
    m = chemins.Moteur(dossier)
    if not dossier.is_dir():
        rapport.ajouter("V13", ERREUR, str(dossier), "dossier moteur/ introuvable.")
        return rapport

    cat = charger_catalogue(dossier, rapport)
    if m.profil.is_file():
        _lire_json(m.profil, rapport, "profil")
    regles = regles or _regles.charger({"regles": cat.regles})
    corr = _lire_json(m.corrections, rapport, "corrections") if m.corrections.is_file() else None

    # Faits : recalculés depuis la carte si elle est donnée, sinon faits.json
    faits = None
    if carte is not None:
        faits = _faits.calculer(carte, regles)
        if m.faits.is_file():
            ecrits = json.loads(m.faits.read_text(encoding="utf-8"))
            if ecrits.get("carte", {}).get("empreinte") != carte.empreinte:
                rapport.ajouter("V14", AVERTISSEMENT, "faits.json", "faits extraits d'une autre version de la carte : relancer gmw_faits.py.")
    elif m.faits.is_file():
        faits = _lire_json(m.faits, rapport, "faits")
    else:
        rapport.ajouter("V03", AVERTISSEMENT, str(dossier), "ni faits.json ni carte : les chiffres ne sont pas contrôlés.")
    faits_par_id = _faits.par_id(faits) if faits else {}
    economie = bool(faits and faits.get("economieCalculee"))

    # Index
    index = _lire_json(m.index, rapport, "index") if m.index.is_file() else None
    if index is None and not m.index.is_file():
        rapport.ajouter("V13", AVERTISSEMENT, "index.json", "absent (génération pas encore terminée ?).")
    if index and carte is not None and index.get("carte", {}).get("empreinte") != carte.empreinte:
        rapport.ajouter("V14", AVERTISSEMENT, "index.json", "l'empreinte de la carte a changé depuis la génération : "
                                                            "fiches à actualiser.")

    # Fiches
    fichiers = sorted(m.etats.glob("*.json")) if m.etats.is_dir() else []
    listes = {}
    if index:
        listes = {e.get("fichier"): e for e in index.get("etats", [])}
        for rel in listes:
            if not (dossier / rel).is_file():
                rapport.ajouter("V13", ERREUR, "index.json", f"fiche « {rel} » listée mais absente.")
    for chemin in fichiers:
        rel = f"etats/{chemin.name}"
        rapport.fiches += 1
        fiche = _lire_json(chemin, rapport, "etat")
        if not isinstance(fiche, dict):
            continue
        ident = fiche.get("id")
        if not chemin.name.startswith(f"{ident}-"):
            rapport.ajouter("V02", ERREUR, rel, f"le nom du fichier ne commence pas par le numéro de l'État ({ident}-…).")
        if index and rel not in listes:
            rapport.ajouter("V13", AVERTISSEMENT, rel, "fiche absente de index.json.")
        f = faits_par_id.get(ident)
        if faits and f is None:
            rapport.ajouter("V02", ERREUR, rel, f"l'État n° {ident} n'existe pas dans la carte.")
        if f is not None:
            _regle_chiffres(rapport, rel, fiche, f, regles, economie)
            _regle_statut(rapport, rel, fiche, f)
            _regle_diplomatie(rapport, rel, fiche, f)
            _regle_societe(rapport, rel, fiche, f, regles)
        _regle_scene(rapport, rel, fiche, regles)
        _regle_richesse(rapport, rel, fiche, f, regles)
        _regle_depenses_triees(rapport, rel, fiche)
        _regle_catalogue(rapport, rel, fiche, cat)
        _regle_corrections(rapport, rel, fiche, corr)
    _regle_tableaux(rapport, dossier)
    if corr:
        connus = {json.loads(p.read_text(encoding="utf-8-sig")).get("id") for p in fichiers}
        for c in corr.get("corrections", []):
            if c.get("etat") not in connus:
                rapport.ajouter("V12", AVERTISSEMENT, "corrections.json", f"correction pour l'État n° {c.get('etat')}, qui n'a pas de fiche.")
    return rapport
