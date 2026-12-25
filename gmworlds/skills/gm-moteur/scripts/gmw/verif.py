"""Vérificateur du dossier `moteur/` : schémas, chiffres = carte, règles de cohérence.

Chaque règle a un code (V01…) décrit dans `references/regles.md`. Une erreur rend le dossier
non conforme ; un avertissement est à lire mais ne bloque pas. Les listes connues (régimes, lois,
groupes, strates, secteurs, recrutement) viennent du profil résolu `moteur/profil.json` et des
fichiers de `moteur/extensions/` (D17) : aucun catalogue dans ce code. Une valeur hors liste est
un avertissement, jamais une erreur (plan §7).
"""
from __future__ import annotations

import copy
import json
import re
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
        self.resolu = resolu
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


def _liste_partis(fiche: dict) -> list[dict]:
    section = fiche.get("partis")
    return (section.get("partis") or []) if isinstance(section, dict) else []


def _mineur_fiche(fiche: dict) -> int:
    """Numéro MINEUR du format d'une fiche (« gmworlds-etat/1.3 » → 3), 0 si illisible."""
    m = re.search(r"/(\d+)\.(\d+)$", str(fiche.get("format", "")))
    return int(m.group(2)) if m else 0


def _regle_valeurs_calculees(rapport, nom, fiche, regles) -> None:
    """V26 (0.15.0) : la fiche porte elle-même les valeurs que les lecteurs ne doivent pas recalculer : `niveau` de chaque
    groupe de la scène, `niveau` et `poids` de chaque parti, justes d'après les poids. Erreur en format 1.3 ou plus ;
    avertissement pour une fiche plus ancienne (à régénérer)."""
    gravite = ERREUR if _mineur_fiche(fiche) >= 3 else AVERTISSEMENT
    copie = copy.deepcopy(fiche)
    if not _regles.deduire_valeurs(copie, regles):
        return
    attendus = {("g", g.get("id")): g for g in (copie.get("scene") or {}).get("groupes") or []}
    for g in (fiche.get("scene") or {}).get("groupes") or []:
        voulu = attendus.get(("g", g.get("id")), {}).get("niveau")
        if voulu and g.get("niveau") != voulu:
            rapport.ajouter("V26", gravite, nom, f"groupe « {g.get('nom') or g.get('id')} » : niveau "
                            f"{'absent' if not g.get('niveau') else g['niveau']}, attendu « {voulu} » d'après son poids.")
    voulus = {p.get("id"): p for p in _liste_partis(copie)}
    for p in _liste_partis(fiche):
        v = voulus.get(p.get("id"), {})
        libelle = p.get("nom") or p.get("id")
        if p.get("poids") != v.get("poids"):
            rapport.ajouter("V26", gravite, nom, f"parti « {libelle} » : poids {p.get('poids', 'absent')}, "
                            f"attendu {v.get('poids'):g} (somme des poids de ses groupes).")
        if p.get("niveau") != v.get("niveau"):
            rapport.ajouter("V26", gravite, nom, f"parti « {libelle} » : niveau {p.get('niveau', 'absent')}, "
                            f"attendu « {v.get('niveau')} ».")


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
    mouvements = (fiche.get("mouvements") or {}).get("mouvements")
    if mouvements is not None and "mouvementsMin" in reperes:
        n = len(mouvements)
        if not reperes["mouvementsMin"] <= n <= reperes["mouvementsMax"]:
            rapport.ajouter("V16", AVERTISSEMENT, nom, f"{n} mouvement(s) politique(s), repère pour un {palier} : "
                            f"{reperes['mouvementsMin']} à {reperes['mouvementsMax']}.")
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


# --- Partis et mouvements (V19 à V25, gmworlds 0.13.0) ---------------------------------------------

def _texte_synthese(fiche: dict) -> str:
    """Texte de la synthèse (sans `meta`), en minuscules, pour y chercher la mention d'un groupe ou d'un mouvement."""
    syn = {k: v for k, v in (fiche.get("synthese") or {}).items() if k not in ("meta", "puissance", "statut")}
    return json.dumps(syn, ensure_ascii=False).casefold()


def _mentionne(texte: str, *noms) -> bool:
    for n in noms:
        if not n:
            continue
        n = str(n).casefold()
        if n in texte or n.replace("-", " ") in texte:
            return True
    return False


def _lois_en_vigueur(fiche: dict) -> dict[str, str]:
    """domaine → option de chaque loi de la fiche politique (sans casse)."""
    return {str(l.get("domaine", "")).casefold(): str(l.get("option", "")).casefold()
            for l in (fiche.get("politique") or {}).get("lois", []) or [] if isinstance(l, dict)}


def _type_de_mouvement(cat: Catalogue, ident) -> dict | None:
    return next((t for t in cat.resolu.get("mouvements", []) or [] if isinstance(t, dict) and t.get("id") == ident), None)


def _ecart_lois(mouvement: dict, type_: dict | None, lois: dict[str, str]) -> bool:
    """Écart entre les lois en vigueur et ce que veut le mouvement : une demande qui n'est pas la loi, ou une loi
    que son type refuse."""
    for d in mouvement.get("demandes", []) or []:
        en_vigueur = lois.get(str(d.get("domaine", "")).casefold())
        if en_vigueur is not None and en_vigueur != str(d.get("option", "")).casefold():
            return True
    for r in (type_ or {}).get("refuse", []) or []:
        if lois.get(str(r.get("domaine", "")).casefold()) == str(r.get("option", "")).casefold():
            return True
    return False


def _regle_partis(rapport, nom, fiche, regles, cat: Catalogue) -> None:
    """V19 chaque groupe dans un seul parti, groupes existants, niveau cohérent avec la somme des poids ;
    V20 mode des partis admis par le régime (interdits, unique, max) ; V21 tous les groupes d'un parti du même côté."""
    section = fiche.get("partis")
    if not isinstance(section, dict):
        return
    partis = section.get("partis") or []
    groupes = (fiche.get("scene") or {}).get("groupes") or []
    par_id = {g.get("id"): g for g in groupes}
    vus: dict[str, str] = {}
    ids: set[str] = set()
    for p in partis:
        libelle = p.get("nom") or p.get("id")
        if p.get("id") in ids:
            rapport.ajouter("V19", ERREUR, nom, f"deux partis portent l'id « {p.get('id')} ».")
        ids.add(p.get("id"))
        for g in p.get("groupes", []):
            if g not in par_id:
                rapport.ajouter("V19", ERREUR, nom, f"parti « {libelle} » : le groupe « {g} » n'existe pas dans la scène.")
            elif g in vus:
                rapport.ajouter("V19", ERREUR, nom, f"le groupe « {g} » est dans deux partis (« {vus[g]} » et « {libelle} »).")
            else:
                vus[g] = libelle
        niveau = p.get("niveau")
        fourchette = _regles.fourchette_du_niveau(niveau, regles) if niveau else None
        if fourchette is not None:
            poids = _regles.poids_parti(p, groupes)
            bas, haut = fourchette
            if poids < bas or (haut is not None and poids >= haut):
                rapport.ajouter("V19", ERREUR, nom, f"parti « {libelle} » : somme des poids {poids:g} hors de la fourchette "
                                f"du niveau {niveau} (c'est le niveau {_regles.niveau_du_poids(poids, regles)}).")
        # V21 : même côté (pouvoir ou hors pouvoir) pour le parti et tous ses groupes
        cotes = {_regles.au_pouvoir(par_id[g].get("position"), regles) for g in p.get("groupes", []) if g in par_id}
        cotes.add(_regles.au_pouvoir(p.get("position"), regles))
        if len(cotes) > 1:
            rapport.ajouter("V21", ERREUR, nom, f"parti « {libelle} » : ses groupes ne sont pas tous au pouvoir ou tous hors "
                            "du pouvoir (un parti entre ou sort du gouvernement d'un bloc).")
    # V20 : mode et nombre selon le régime du profil
    mode = section.get("modePartis")
    regime = next((r for r in cat.resolu.get("regimes", []) or []
                   if isinstance(r, dict) and r.get("id") == (fiche.get("politique") or {}).get("regimeId")), None)
    reglage = (regime or {}).get("partis") if isinstance(regime, dict) else None
    if isinstance(reglage, dict) and reglage.get("modes") and mode not in reglage["modes"]:
        rapport.ajouter("V20", ERREUR, nom, f"mode des partis « {mode} » : le régime « {regime.get('nom') or regime.get('id')} » "
                        f"admet {', '.join(reglage['modes'])}.")
    visibles = [p for p in partis if p.get("position") != "reprimee"]
    if mode == "interdits" and visibles:
        rapport.ajouter("V20", ERREUR, nom, "partis interdits : aucun parti attendu, sauf clandestins (position « reprimee »).")
    if mode == "unique" and len(partis) != 1:
        rapport.ajouter("V20", ERREUR, nom, f"parti unique : {len(partis)} parti(s) dans la fiche, un seul attendu.")
    maxi = reglage.get("max") if isinstance(reglage, dict) else None
    if isinstance(maxi, int) and len(visibles) > maxi:
        rapport.ajouter("V20", ERREUR, nom, f"{len(visibles)} partis (hors clandestins), le régime en admet {maxi} au plus.")


def _regle_mouvements(rapport, nom, fiche, regles, cat: Catalogue) -> None:
    """V22 type, catégorie, demandes, soutien et pressions cohérents ; V23 mouvement dangereux oublié de la synthèse,
    ou dont les demandes sont déjà la loi ; V24 radicalisme élevé sans écart avec les lois."""
    section = fiche.get("mouvements")
    if not isinstance(section, dict):
        return
    groupes = {g.get("id") for g in (fiche.get("scene") or {}).get("groupes", []) or []}
    types = [t for t in cat.resolu.get("mouvements", []) or [] if isinstance(t, dict)]
    lois = _lois_en_vigueur(fiche)
    texte = _texte_synthese(fiche)
    for mv in section.get("mouvements") or []:
        libelle = mv.get("nom") or mv.get("id")
        type_ = _type_de_mouvement(cat, mv.get("type"))
        if types and type_ is None:
            rapport.ajouter("V22", ERREUR, nom, f"mouvement « {libelle} » : le type « {mv.get('type')} » n'existe pas dans le profil "
                            f"(types : {', '.join(str(t.get('id')) for t in types)}).")
        if type_ is not None and type_.get("categorie") and type_["categorie"] != mv.get("categorie"):
            rapport.ajouter("V22", ERREUR, nom, f"mouvement « {libelle} » : catégorie « {mv.get('categorie')} », le type "
                            f"« {mv.get('type')} » est « {type_['categorie']} ».")
        seuils = _regles.seuils_mouvement(mv.get("categorie"), regles)
        if seuils and mv.get("soutien", 0) < seuils["maintien"]:
            rapport.ajouter("V22", ERREUR, nom, f"mouvement « {libelle} » : soutien {mv.get('soutien'):g} % sous le seuil de maintien "
                            f"({seuils['maintien']:g} %) de la catégorie {mv.get('categorie')} : il se serait dissous.")
        for d in mv.get("demandes", []) or []:
            domaine, option = str(d.get("domaine", "")).casefold(), str(d.get("option", "")).casefold()
            if cat.lois and (domaine not in cat.lois or option not in cat.lois[domaine]):
                rapport.ajouter("V22", ERREUR, nom, f"mouvement « {libelle} » : demande « {d.get('domaine')} = {d.get('option')} » "
                                "qui n'est pas une loi du profil (domaine et option de profil.lois, pas un pseudo-domaine).")
        for pr in mv.get("pressions", []) or []:
            if pr.get("groupe") not in groupes:
                rapport.ajouter("V22", ERREUR, nom, f"mouvement « {libelle} » : la pression vise le groupe « {pr.get('groupe')} », "
                                "absent de la scène.")
        eleve = mv.get("radicalisme") in ("protestataire", "emeutier")
        if eleve and not _mentionne(texte, mv.get("nom"), mv.get("id"), mv.get("chef")):
            rapport.ajouter("V23", AVERTISSEMENT, nom, f"mouvement « {libelle} » ({mv.get('radicalisme')}) : "
                            "non mentionné dans la synthèse (atouts, fragilités, enjeux, climat).")
        demandes = mv.get("demandes") or []
        if demandes and all(lois.get(str(d.get("domaine", "")).casefold()) == str(d.get("option", "")).casefold() for d in demandes):
            rapport.ajouter("V23", AVERTISSEMENT, nom, f"mouvement « {libelle} » : toutes ses demandes sont déjà la loi en vigueur.")
        if eleve and not _ecart_lois(mv, type_, lois):
            rapport.ajouter("V24", AVERTISSEMENT, nom, f"mouvement « {libelle} » ({mv.get('radicalisme')}) : aucun écart entre "
                            "les lois en vigueur et ses demandes, un radicalisme élevé ne s'explique pas.")


def _regle_approbation(rapport, nom, fiche, regles, cat: Catalogue) -> None:
    """V25 (avertissements) : un groupe radical au pouvoir absent de la synthèse ; un groupe loyal alors que le mouvement
    qui le porte conteste une loi en vigueur (les revendications sont du texte libre : on compare les demandes
    structurées du mouvement associé au groupe)."""
    groupes = (fiche.get("scene") or {}).get("groupes") or []
    if not any(g.get("approbation") for g in groupes):
        return
    texte = _texte_synthese(fiche)
    lois = _lois_en_vigueur(fiche)
    mouvements = (fiche.get("mouvements") or {}).get("mouvements") or []
    for g in groupes:
        libelle = g.get("nom") or g.get("id")
        if g.get("approbation") == "radical" and _regles.au_pouvoir(g.get("position"), regles) \
                and not _mentionne(texte, g.get("nom"), g.get("id"), g.get("chef")):
            rapport.ajouter("V25", AVERTISSEMENT, nom, f"groupe « {libelle} » : radical alors qu'il est au pouvoir, "
                            "et absent de la synthèse.")
        if g.get("approbation") == "loyal":
            for mv in mouvements:
                type_ = _type_de_mouvement(cat, mv.get("type"))
                associe = (type_ or {}).get("groupeAssocie")
                if associe == g.get("id") and _ecart_lois(mv, type_, lois):
                    rapport.ajouter("V25", AVERTISSEMENT, nom, f"groupe « {libelle} » : loyal alors que le mouvement "
                                    f"« {mv.get('nom') or mv.get('id')} », qui le porte, conteste une loi en vigueur.")
                    break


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


def _regle_homonymes(rapport, fiches: dict[str, dict]) -> None:
    """V27 (avertissement) : un personnage ou un chef porte le même nom dans plusieurs États."""
    porteurs: dict[str, dict[str, str]] = {}
    for rel, fiche in fiches.items():
        noms = [p.get("nom") for p in (fiche.get("personnages") or {}).get("fiches") or []]
        for section, liste in (("scene", "groupes"), ("partis", "partis"), ("mouvements", "mouvements")):
            noms += [e.get("chef") for e in (fiche.get(section) or {}).get(liste) or []]
        for nom in noms:
            if nom:
                porteurs.setdefault(chemins.slug(nom), {}).setdefault(rel, nom)
    for rel in fiches:
        doubles = [f"{p[rel]} ({', '.join(str(fiches[r].get('nom')) for r in p if r != rel)})"
                   for p in porteurs.values() if rel in p and len(p) > 1]
        if doubles:
            rapport.ajouter("V27", AVERTISSEMENT, rel, f"nom(s) déjà porté(s) dans un autre État : {' ; '.join(doubles)}. "
                                                       "En changer un, sauf si c'est la même personne.")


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
    lues: dict[str, dict] = {}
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
        lues[rel] = fiche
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
        _regle_partis(rapport, rel, fiche, regles, cat)
        _regle_valeurs_calculees(rapport, rel, fiche, regles)
        _regle_mouvements(rapport, rel, fiche, regles, cat)
        _regle_approbation(rapport, rel, fiche, regles, cat)
        _regle_richesse(rapport, rel, fiche, f, regles)
        _regle_depenses_triees(rapport, rel, fiche)
        _regle_catalogue(rapport, rel, fiche, cat)
        _regle_corrections(rapport, rel, fiche, corr)
    _regle_homonymes(rapport, lues)
    _regle_tableaux(rapport, dossier)
    if corr:
        connus = {json.loads(p.read_text(encoding="utf-8-sig")).get("id") for p in fichiers}
        for c in corr.get("corrections", []):
            if c.get("etat") not in connus:
                rapport.ajouter("V12", AVERTISSEMENT, "corrections.json", f"correction pour l'État n° {c.get('etat')}, qui n'a pas de fiche.")
    return rapport
