"""Orchestration du moteur (étape 10) : modes, archives, avancement, propositions, fin de génération.

Trois modes (format-moteur.md, §5) :
- **creation** : pas de `index.json` ; tout est à décider, État par État, domaine par domaine ;
- **actualisation** : l'empreinte de la carte a changé ; la génération précédente est archivée, les
  chiffres de la Conjoncture (et les chiffres de carte des autres sections) sont recalculés par script,
  puis Claude revoit les domaines touchés ; un changement de Structure devient une proposition ;
- **recalcul** : Florian a corrigé une décision (`corrections.json`) ; les domaines dépendants sont refaits.

Carte inchangée et génération terminée : rien n'est écrit (« aucun changement »).

Sur demande de Florian, `recreer` refait les fiches de zéro (Structure comprise) : les anciennes sont archivées, puis
retirées de `etats/`. `avis_version` signale les fiches créées par une version du plugin qui ignorait une source.

L'avancement vit dans `index.json` → `autres.aFaire` (`{"<id>": [domaines restants]}`) : une coupure
se reprend là où elle s'est arrêtée. `gmw_section.py` retire un domaine de la liste après chaque écriture.
"""
from __future__ import annotations

import copy
import datetime as _dt
import json
import re
import shutil
from pathlib import Path

from . import chemins, corrections as _corrections, dependances, faits as _faits, io, regles as _regles, sections

FORMAT_INDEX = "gmworlds-index/1.0"
STRUCTURE, DYNAMIQUE, CONJONCTURE, EVENEMENTS = "structure", "dynamique", "conjoncture", "evenements"

#: Sections recalculées par script en actualisation (chiffres de la carte, jugement gardé).
SECTIONS_CARTE = ("identite", "societe", "finances", "forces", "diplomatie", "synthese")
#: Domaines que Claude revoit pour un État dont les faits ont changé (actualisation).
DOMAINES_A_REVOIR = ("diplomatie", "scene", "partis", "synthese")


#: Versions qui ont changé ce que lit une création. Une fiche plus ancienne n'en profite qu'en étant recréée :
#: l'actualisation garde la Structure.
JALONS = (("0.29.0", "les notes de la carte n'étaient pas lues"),)


class ErreurMoteur(Exception):
    pass


def maintenant() -> str:
    return _dt.datetime.now().replace(microsecond=0).isoformat()


def couches(dossier: Path | None = None) -> dict[str, str]:
    """Couche de chaque section : `domaines.json` → `couches`, puis `couches` des extensions du monde."""
    donnees = json.loads((chemins.ressources() / "domaines.json").read_text(encoding="utf-8"))
    resultat = {k: v for k, v in donnees.get("couches", {}).items() if k != "description"}
    if dossier:
        for chemin in sorted((Path(dossier) / "extensions").glob("*.json")):
            ajout = json.loads(chemin.read_text(encoding="utf-8-sig"))
            if isinstance(ajout, dict) and isinstance(ajout.get("couches"), dict):
                resultat.update(ajout["couches"])
    return resultat


def couche(section: str, table: dict[str, str]) -> str:
    return table.get(section, STRUCTURE)


# --- Index ------------------------------------------------------------------------------------------

def lire_index(m: chemins.Moteur) -> dict | None:
    return io.lire_json(m.index) if m.index.is_file() else None


def ecrire_index(m: chemins.Moteur, index: dict) -> None:
    ordre = ["format", "plugin", "generation", "genere", "mode", "carte", "profils", "etats", "banque",
             "verification", "avertissements", "autres"]
    io.ecrire_json(m.index, {k: index[k] for k in ordre if k in index})


def liste_etats(m: chemins.Moteur, origine: str, anciens: dict | None = None) -> list[dict]:
    anciens = {e["id"]: e for e in (anciens or {}).get("etats", [])}
    etats = []
    for chemin in sorted(m.etats.glob("*.json"), key=lambda p: int(p.name.split("-")[0])) if m.etats.is_dir() else []:
        fiche = io.lire_json(chemin)
        etats.append({"id": fiche["id"], "nom": fiche["nom"], "fichier": f"etats/{chemin.name}",
                      "origine": anciens.get(fiche["id"], {}).get("origine", origine)})
    return etats


def a_faire(index: dict | None) -> dict[str, list[str]]:
    return ((index or {}).get("autres") or {}).get("aFaire") or {}


def noter_fait(m: chemins.Moteur, etat: int, domaine: str) -> None:
    """Retire (État, domaine) de la liste des travaux restants (appelé par gmw_section.py)."""
    index = lire_index(m)
    if not index:
        return
    restes = a_faire(index)
    cle = str(etat)
    if cle in restes and domaine in restes[cle]:
        restes[cle] = [d for d in restes[cle] if d != domaine]
        if not restes[cle]:
            del restes[cle]
        autres = index.setdefault("autres", {})
        autres["aFaire"] = restes
        autres["avancement"] = avancement(index)
        index["etats"] = liste_etats(m, index["mode"], index)
        ecrire_index(m, index)


def _version(plugin: str | None) -> tuple[int, ...] | None:
    """« gmworlds 0.28.0 » → (0, 28, 0) ; None si la version est inconnue."""
    trouve = re.search(r"(\d+)\.(\d+)\.(\d+)", plugin or "")
    version = tuple(int(x) for x in trouve.groups()) if trouve else None
    return version if version and any(version) else None


def versions_creation(m: chemins.Moteur, index: dict) -> dict[str, str]:
    """{"<id>": plugin qui a créé la fiche}. `index.plugin` ne suffit pas : une actualisation le remplace sans refaire
    la Structure. Index d'avant la 0.41.0 : la plus ancienne génération archivée fait foi."""
    notees = (index.get("autres") or {}).get("creePar") or {}
    premier = index
    for chemin in m.archives.glob("*/index.json") if m.archives.is_dir() else []:
        ancien = io.lire_json(chemin)
        if ancien.get("generation", 0) < premier.get("generation", 0):
            premier = ancien
    return {str(e["id"]): notees.get(str(e["id"])) or premier.get("plugin") or "" for e in index.get("etats", [])}


def avis_version(m: chemins.Moteur, index: dict | None, plugin: str | None = None, etat: int | None = None) -> list[str]:
    """Fiches créées par une version trop ancienne du plugin. Informe seulement : recréer se demande à Florian."""
    if not index:
        return []
    par_version: dict[tuple[int, ...], int] = {}
    for ident, cree in versions_creation(m, index).items():
        version = _version(cree)
        if version and (etat is None or ident == str(etat)):
            par_version[version] = par_version.get(version, 0) + 1
    avis, actuelle = [], _version(plugin)
    for version, nombre in sorted(par_version.items()):
        texte = ".".join(map(str, version))
        manques = [f"avant la {j}, {quoi}" for j, quoi in JALONS if version < _version(j)]
        if manques:
            avis.append(f"{nombre} fiche(s) créée(s) par gmworlds {texte} : {' ; '.join(manques)}. Une actualisation garde "
                        "la Structure : proposer à Florian de recréer les fiches (`preparer … --recreer`).")
        elif actuelle and version < actuelle:
            avis.append(f"{nombre} fiche(s) créée(s) par gmworlds {texte}, plugin en {'.'.join(map(str, actuelle))} : "
                        "rien d'obligatoire.")
    return avis


def avancement(index: dict) -> dict:
    autres = index.get("autres") or {}
    total = autres.get("total") or 0
    restant = sum(len(v) for v in a_faire(index).values())
    return {"faits": total - restant, "total": total}


def suivant(m: chemins.Moteur) -> tuple[int, str] | None:
    """Prochain travail : État par État (ordre de la liste), domaines dans l'ordre de calcul."""
    index = lire_index(m)
    restes = a_faire(index)
    if not restes:
        return None
    ordre = {d["id"]: i for i, d in enumerate(dependances.charger(m.dossier))}
    cle = next(iter(restes))
    domaine = sorted(restes[cle], key=lambda d: ordre.get(d, 999))[0]
    return int(cle), domaine


# --- Archives ---------------------------------------------------------------------------------------

def archiver(m: chemins.Moteur, index: dict) -> Path:
    """Copie fiches, index et faits de la génération courante dans `archives/<n>-<date>/` (jamais de suppression)."""
    cible = m.archive(index["generation"])
    n = 2
    while cible.exists():
        cible = cible.with_name(f"{m.archive(index['generation']).name}-{n}")
        n += 1
    cible.mkdir(parents=True)
    if m.etats.is_dir():
        shutil.copytree(m.etats, cible / "etats")
    for fichier in (m.index, m.faits, m.profil):
        if fichier.is_file():
            shutil.copy2(fichier, cible / fichier.name)
    return cible


def retirer_archivees(m: chemins.Moteur, archive: Path, ids: list[int]) -> None:
    """Retire de `etats/` les fiches à recréer, chacune seulement si sa copie d'archive est identique.
    Une ancienne section laissée en place contredirait les nouvelles et ferait refuser leur écriture."""
    for ident in ids:
        chemin = m.trouver_etat(ident)
        if chemin is None:
            continue
        copie = archive / "etats" / chemin.name
        if not copie.is_file() or copie.read_bytes() != chemin.read_bytes():
            raise ErreurMoteur(f"{chemin.name} : copie d'archive absente ou différente, fiche gardée.")
        chemin.unlink()


# --- Comparaison des faits (actualisation) ----------------------------------------------------------

def _resume_faits(f: dict) -> dict:
    """Ce qui, dans les faits d'un État, peut toucher sa fiche."""
    return {k: f.get(k) for k in f if k not in ("puissance",)} | {"puissance": f.get("puissance")}


def comparer_faits(anciens: dict | None, nouveaux: dict) -> dict[int, list[str]]:
    """{id: [indices]} pour chaque État dont les faits ont changé, avec les indices de Structure à revoir."""
    avant = _faits.par_id(anciens) if anciens else {}
    resultat: dict[int, list[str]] = {}
    for ident, f in _faits.par_id(nouveaux).items():
        a = avant.get(ident)
        if a is None:
            resultat[ident] = ["nouvel État"]
            continue
        if _resume_faits(a) == _resume_faits(f):
            continue
        indices = []
        if a.get("forme") != f.get("forme") or a.get("formeFMG") != f.get("formeFMG"):
            indices.append(f"forme : {a.get('forme')} → {f.get('forme')} (régime à revoir)")
        guerres_avant = {g.get("etat") if isinstance(g, dict) else g for g in a.get("guerres") or []}
        guerres = {g.get("etat") if isinstance(g, dict) else g for g in f.get("guerres") or []}
        if guerres - guerres_avant:
            indices.append(f"nouvelle guerre ({len(guerres - guerres_avant)} adversaire(s)) : presse, armée, recrutement à revoir")
        if guerres_avant - guerres:
            indices.append("fin de guerre : recrutement et lois d'exception à revoir")
        statuts = lambda x: {(d["etat"], d.get("statutFMG")) for d in x.get("diplomatie", []) if d.get("statutFMG") in ("Suzerain", "Vassal")}
        if statuts(a) != statuts(f):
            indices.append("suzeraineté ou vassalité changée : régime et lois de colonies à revoir")
        for liste in ("cultures", "religions"):
            dom = lambda x: (x.get(liste) or [{}])[0].get("id")
            if dom(a) != dom(f):
                indices.append(f"{liste[:-1]} dominante changée : société et lois à revoir")
        resultat[ident] = indices or ["chiffres de la carte changés"]
    return resultat


# --- Actualisation : recalcul des chiffres -----------------------------------------------------------

def _sans_meta(section: dict | None) -> dict:
    return {k: v for k, v in (section or {}).items() if k != "meta"}


def rafraichir_fiche(fiche: dict, f: dict, generation: int, economie: bool, banque: bool) -> tuple[dict, list[str]]:
    """Recalcule les chiffres de la carte des sections SECTIONS_CARTE ; le jugement est gardé."""
    nouvelle = copy.deepcopy(fiche)
    avertissements: list[str] = []
    for section in SECTIONS_CARTE:
        if section not in fiche:
            continue
        ancien = fiche[section]
        contenu = _sans_meta(ancien)
        if section == "diplomatie":
            garde = {r["etat"]: r for r in contenu.get("relations", [])}
            relations = []
            for r in sections.squelette("diplomatie", f, economie)["relations"]:
                vieux = garde.get(r["etat"], {})
                r = dict(r)
                for k in ("relation", "attitude"):
                    if vieux.get(k) and vieux.get("statutFMG") == r.get("statutFMG"):
                        r[k] = vieux[k]
                if "mesureCommerciale" not in r and vieux.get("mesureCommerciale") and vieux.get("statutFMG") == r.get("statutFMG"):
                    pass                                    # mesure disparue de la carte : on ne la garde pas
                relations.append(r)
            contenu["relations"] = relations
        if section == "societe":
            for liste in ("cultures", "religions"):
                carte = {c["id"]: c for c in sections.squelette("societe", f).get(liste, [])}
                if liste in contenu:
                    contenu[liste] = [c for c in contenu[liste] if c.get("id") in carte]
        meta = ancien.get("meta", {})
        contenu["meta"] = {k: v for k, v in meta.items() if k != "generation"}
        resultat, avs = sections.completer(section, contenu, f, generation, economie, banque)
        avertissements += [f"{section} : {a}" for a in avs if "remplacé par la carte" not in a]
        if _sans_meta(resultat) == _sans_meta(ancien):
            resultat["meta"] = ancien.get("meta", resultat["meta"])    # rien n'a changé : génération d'origine
        nouvelle[section] = resultat
    nouvelle["generation"] = generation
    return nouvelle, avertissements


# --- Préparation d'une génération ------------------------------------------------------------------

def preparer(carte_chemin: str | Path, m: chemins.Moteur, profils: list[str] | None = None,
             plugin: str = "gmworlds", etats: list[int] | None = None, forcer: bool = False,
             recreer: bool = False) -> dict:
    """Choisit le mode, archive si besoin, écrit faits.json, profil.json et index.json.

    `recreer` : nouvelle création, même si la carte n'a pas changé (tous les domaines, Structure comprise).

    Rend un compte rendu {mode, generation, rien, aFaire, indices, avertissements, archive}.
    """
    from . import profils as _profils

    carte = io.charger_carte(carte_chemin)
    index = lire_index(m)
    compte = {"mode": None, "generation": None, "rien": False, "aFaire": {}, "indices": {}, "avertissements": [],
              "archive": None}

    meme_carte = bool(index) and index["carte"]["empreinte"] == carte.empreinte
    if recreer and index and etats and not meme_carte:
        raise ErreurMoteur("la carte a changé : lancer d'abord `preparer` sans --recreer, sinon les autres fiches "
                           "garderaient d'anciens chiffres.")
    if recreer and index and etats and a_faire(index):
        raise ErreurMoteur("génération inachevée : la finir avant de recréer quelques États.")
    if meme_carte and not forcer and not recreer:
        compte.update(mode=index["mode"], generation=index["generation"], aFaire=a_faire(index))
        if not a_faire(index) and (index.get("autres") or {}).get("termine"):
            compte["rien"] = True                     # 2e passage sans changement : aucun fichier touché
        return compte                                 # sinon : reprise de la génération en cours

    if not index and not profils and not m.profil.is_file():
        raise ErreurMoteur("création : aucun profil. Choisir un profil (skill gm-profils), puis --profil ID.")

    regles = _regles.charger()
    nouveaux = _faits.calculer(carte, regles, plugin=plugin)
    anciens = io.lire_json(m.faits) if m.faits.is_file() else None
    if index:
        compte["archive"] = str(archiver(m, index))
    io.ecrire_json(m.faits, nouveaux)
    if profils:
        resolu = _profils.resoudre(profils, extensions_monde=m.extensions)
        res = _profils.verifier_resolu(resolu)
        if not res.valide:
            raise ErreurMoteur(res.texte())
        io.ecrire_json(m.profil, resolu)
    pile = profils or (index or {}).get("profils") or io.lire_json(m.profil).get("pile") or [io.lire_json(m.profil)["id"]]

    ids = [e["id"] for e in nouveaux["etats"] if not etats or e["id"] in etats]
    domaines = [d["id"] for d in dependances.charger(m.dossier)]
    cree_par = versions_creation(m, index) if index else {}
    if index and recreer:
        mode, generation = "creation", index["generation"] + 1
        travail = {str(i): list(domaines) for i in ids}
        retirer_archivees(m, Path(compte["archive"]), ids)
        cree_par.update({str(i): plugin for i in ids})
    elif not index:
        mode, generation = "creation", 1
        travail = {str(i): list(domaines) for i in ids}
        # fiches déjà commencées (reprise d'un essai) : seuls les domaines absents restent à faire
        for i in ids:
            chemin = m.trouver_etat(i)
            if chemin:
                fiche = io.lire_json(chemin)
                faits_dom = [d["id"] for d in dependances.charger(m.dossier)
                             if d.get("sections") and d["sections"][0] in fiche]
                travail[str(i)] = [d for d in domaines if d not in faits_dom]
        travail = {k: v for k, v in travail.items() if v}
    else:
        mode, generation = "actualisation", index["generation"] + 1
        changes = comparer_faits(anciens, nouveaux)
        par_id = _faits.par_id(nouveaux)
        economie = bool(nouveaux.get("economieCalculee"))
        banque = (m.banque / "relations.csv").is_file()
        travail = {}
        for i in ids:
            chemin = m.trouver_etat(i)
            if not chemin:
                travail[str(i)] = list(domaines)       # État nouveau : création complète
                cree_par[str(i)] = plugin
                continue
            fiche = io.lire_json(chemin)
            fiche, avs = rafraichir_fiche(fiche, par_id[i], generation, economie, banque)
            io.ecrire_json(chemin, fiche)
            compte["avertissements"] += [f"{fiche['nom']} : {a}" for a in avs]
            if i in changes:
                compte["indices"][i] = changes[i]
                travail[str(i)] = [d for d in domaines if d in DOMAINES_A_REVOIR]
        for chemin in sorted(m.etats.glob("*.json")):
            ident = int(chemin.name.split("-")[0])
            if ident not in par_id:
                compte["avertissements"].append(f"{chemin.name} : l'État n'existe plus dans la carte (fiche gardée, "
                                                "à archiver avec l'accord de Florian).")

    nouvel_index = {
        "format": FORMAT_INDEX, "plugin": plugin, "generation": generation, "genere": maintenant(), "mode": mode,
        "carte": {k: v for k, v in nouveaux["carte"].items() if v is not None},
        "profils": list(pile), "etats": [],
        "avertissements": list(dict.fromkeys(nouveaux.get("avertissements", []) + carte.avertissements)),
        "autres": {"aFaire": travail, "total": sum(len(v) for v in travail.values()), "termine": False,
                   "creePar": cree_par or {str(i): plugin for i in ids},
                   **({"indices": {str(k): v for k, v in compte["indices"].items()}} if compte["indices"] else {})},
    }
    if index and index.get("banque"):
        nouvel_index["banque"] = index["banque"]
    recopie = recopier_docs(m, carte_chemin, compte["avertissements"])
    if recopie:
        ancienne = nouvel_index.get("banque") or {}
        nouvel_index["banque"] = {"origine": "docs",
                                  "copieeLe": recopie.get("copieeLe") or ancienne.get("copieeLe") or maintenant()[:10]}
    nouvel_index["etats"] = liste_etats(m, mode, index)
    nouvel_index["autres"]["avancement"] = avancement(nouvel_index)
    ecrire_index(m, nouvel_index)
    _regenerer_tableaux(m, compte["avertissements"])          # faits et fiches ont pu changer
    compte.update(mode=mode, generation=generation, aFaire=travail)
    return compte


def recopier_docs(m: chemins.Moteur, carte_chemin: str | Path, avertissements: list[str]) -> dict | None:
    """Banque de Florian : si `docs/` existe à côté de la carte, il est recopié dans moteur/banque/ à chaque
    génération (copie seulement, rien n'est supprimé). Un fichier déjà présent et différent n'est jamais écrasé :
    moteur/banque/ fait foi, avertissement. Sans docs/ : rien (banque générée par le moteur). Rend index.banque."""
    from . import banque as _banque
    docs = Path(carte_chemin).resolve().parent / "docs"
    if not docs.is_dir() or not any((docs / f).is_file() for f in _banque.FICHIERS):
        return None
    try:
        copies = _banque.migrer_docs(docs, m)
    except _banque.ErreurBanque as e:
        avertissements.append(f"banque docs/ non recopiée : {e} moteur/banque/ fait foi.")
        return None
    if copies:
        avertissements.append(f"banque docs/ recopiée dans moteur/banque/ : {', '.join(copies)}.")
    return {"origine": "docs", **({"copieeLe": _dt.date.today().isoformat()} if copies else {})}


def _regenerer_tableaux(m: chemins.Moteur, avertissements: list[str]) -> None:
    """Après toute écriture de fiche ou de faits : les CSV de tableaux/ suivent (jamais de CSV obsolète)."""
    from . import tableaux as _tableaux
    if m.etats.is_dir() and any(m.etats.glob("*.json")):
        probleme = _tableaux.regenerer(m)
        if probleme:
            avertissements.append(probleme)


def recalculer(m: chemins.Moteur) -> dict:
    """Mode recalcul : applique corrections.json aux fiches ; les domaines dépendants des champs changés sont à refaire."""
    index = lire_index(m)
    if not index:
        raise ErreurMoteur("pas de index.json : rien à recalculer (lancer d'abord une création).")
    corr = io.lire_json(m.corrections) if m.corrections.is_file() else None
    if not corr:
        raise ErreurMoteur("corrections.json absent ou vide : rien à recalculer.")
    archive = archiver(m, index)
    generation = index["generation"] + 1
    domaines = dependances.charger(m.dossier)
    from . import verif as _verif
    regles_calc = _regles.charger({"regles": _verif.charger_catalogue(m.dossier).regles})
    travail: dict[str, list[str]] = {}
    for chemin in sorted(m.etats.glob("*.json")):
        fiche = io.lire_json(chemin)
        nouvelle, changes, _avs = _corrections.appliquer(fiche, corr, fiche)
        if not changes:
            continue
        nouvelle["generation"] = generation
        _regles.deduire_valeurs(nouvelle, regles_calc)     # un poids corrigé change les niveaux (1.3)
        io.ecrire_json(chemin, nouvelle)
        refaire: list[str] = []
        for champ in changes:
            for d in dependances.a_refaire(champ, domaines):
                if d["id"] not in refaire:
                    refaire.append(d["id"])
        if refaire:
            travail[str(fiche["id"])] = refaire
    index.update(generation=generation, genere=maintenant(), mode="recalcul")
    index["autres"] = {"aFaire": travail, "total": sum(len(v) for v in travail.values()), "termine": False,
                       "creePar": versions_creation(m, index)}
    index["autres"]["avancement"] = avancement(index)
    ecrire_index(m, index)
    avertissements: list[str] = []
    _regenerer_tableaux(m, avertissements)
    return {"archive": str(archive), "generation": generation, "aFaire": travail, "avertissements": avertissements}


CLES_LISTE = ("domaine", "id", "etat", "nom")


def ecarts(section: str, vieux: dict, neuf: dict) -> list[tuple[str, object, object]]:
    """Champs qui diffèrent, au plus fin : un élément de liste est désigné par sa clé
    (`politique.lois[domaine=presse]`), comme dans corrections.json."""
    resultat = []
    for champ in sorted(set(vieux) | set(neuf)):
        a, b = vieux.get(champ), neuf.get(champ)
        if a == b:
            continue
        cle = None
        if isinstance(a, list) and isinstance(b, list) and all(isinstance(x, dict) for x in a + b):
            cle = next((k for k in CLES_LISTE if all(k in x for x in a + b)
                        and len({str(x[k]) for x in a}) == len(a) and len({str(x[k]) for x in b}) == len(b)), None)
        if cle is None:
            resultat.append((f"{section}.{champ}", a, b))
            continue
        pa, pb = {str(x[cle]): x for x in a}, {str(x[cle]): x for x in b}
        for k in list(pa) + [k for k in pb if k not in pa]:
            if pa.get(k) != pb.get(k):
                resultat.append((f"{section}.{champ}[{cle}={k}]", pa.get(k), pb.get(k)))
    return resultat


# --- Garde de la Structure (actualisation, recalcul) ------------------------------------------------

def garder_structure(m: chemins.Moteur, fiche: dict, ancienne: dict | None, sections_ecrites: list[str],
                     raison: str = "") -> tuple[dict, list[str]]:
    """Hors création : une section Structure déjà écrite ne change pas ; l'écart devient une proposition.

    La Dynamique (scène) n'accepte que des glissements de poids limités, sans groupe ajouté ni retiré ; partis et mouvements : pas de parti ni de mouvement ajouté ou retiré, soutien et radicalisme limités (`regles.json` › inertie).
    Rend (fiche, messages).
    """
    index = lire_index(m)
    if not index or index.get("mode") == "creation" or not ancienne:
        return fiche, []
    table = couches(m.dossier)
    regles = _regles.charger()
    limite = regles.get("inertie", {}).get("glissementPoidsMax", 5)
    messages: list[str] = []
    resultat = copy.deepcopy(fiche)
    for section in sections_ecrites:
        if section not in ancienne:
            continue
        c = couche(section, table)
        vieux, neuf = _sans_meta(ancienne[section]), _sans_meta(fiche.get(section))
        if c == STRUCTURE and vieux != neuf:
            note = raison or ((fiche.get(section) or {}).get("meta") or {}).get("note", "")
            for champ, avant, apres in ecarts(section, vieux, neuf):
                n = ajouter_proposition(m, fiche, champ, avant, apres, note)
                messages.append(f"{champ} : changement de Structure proposé (P{n}), fiche inchangée.")
            resultat[section] = ancienne[section]
        elif c == DYNAMIQUE and section == "scene" and vieux != neuf:
            avant = {g.get("id") or g.get("nom"): g for g in vieux.get("groupes", [])}
            apres = {g.get("id") or g.get("nom"): g for g in neuf.get("groupes", [])}
            ecart = max((abs(apres[k].get("poids", 0) - avant[k].get("poids", 0)) for k in avant if k in apres), default=0)
            if set(avant) != set(apres) or ecart > limite:
                n = ajouter_proposition(m, fiche, "scene.groupes", vieux.get("groupes"), neuf.get("groupes"),
                                        raison or f"groupe ajouté ou retiré, ou glissement de {ecart} points (> {limite})")
                messages.append(f"scene : changement au-delà de l'inertie proposé (P{n}) ; tendances et poids gardés.")
                resultat[section] = ancienne[section]
        elif c == DYNAMIQUE and section in ("partis", "mouvements") and vieux != neuf:
            raison_inertie = (_inertie_partis(vieux, neuf) if section == "partis"
                              else _inertie_mouvements(vieux, neuf, regles))
            if raison_inertie:
                champ = f"{section}.{section}"
                n = ajouter_proposition(m, fiche, champ, vieux.get(section), neuf.get(section), raison or raison_inertie)
                messages.append(f"{section} : changement au-delà de l'inertie proposé (P{n}) ; section gardée.")
                resultat[section] = ancienne[section]
    return resultat, messages


# --- Inertie de partis et mouvements ----------------------------------------------------------------

def _inertie_partis(vieux: dict, neuf: dict) -> str | None:
    """Raison d'un changement de partis au-delà de l'inertie, ou None (les groupes d'un parti peuvent bouger)."""
    if vieux.get("modePartis") != neuf.get("modePartis"):
        return f"mode des partis : {vieux.get('modePartis')} → {neuf.get('modePartis')}"
    avant = {p.get("id") or p.get("nom") for p in vieux.get("partis", [])}
    apres = {p.get("id") or p.get("nom") for p in neuf.get("partis", [])}
    if avant != apres:
        return "parti ajouté ou retiré : " + ", ".join(sorted(str(x) for x in avant ^ apres))
    return None


def _inertie_mouvements(vieux: dict, neuf: dict, regles: dict) -> str | None:
    inertie = regles.get("inertie", {})
    limite_soutien = inertie.get("glissementSoutienMax", 5)
    limite_palier = inertie.get("glissementRadicalismeMax", 1)
    paliers = regles.get("mouvements", {}).get("radicalisme", [])
    avant = {x.get("id") or x.get("nom"): x for x in vieux.get("mouvements", [])}
    apres = {x.get("id") or x.get("nom"): x for x in neuf.get("mouvements", [])}
    if set(avant) != set(apres):
        return "mouvement ajouté ou retiré : " + ", ".join(sorted(str(x) for x in set(avant) ^ set(apres)))
    for k in avant:
        ecart = abs(apres[k].get("soutien", 0) - avant[k].get("soutien", 0))
        if ecart > limite_soutien:
            return f"soutien de « {k} » : glissement de {ecart:g} points (> {limite_soutien})"
        a, b = avant[k].get("radicalisme"), apres[k].get("radicalisme")
        if a in paliers and b in paliers and abs(paliers.index(a) - paliers.index(b)) > limite_palier:
            return f"radicalisme de « {k} » : {a} → {b} (plus de {limite_palier} palier)"
    return None


# --- Propositions -----------------------------------------------------------------------------------

EN_TETE_PROPOSITIONS = """# Propositions en attente — moteur gmworlds

*Changements de Structure (ou de banque) que le moteur propose sans les appliquer. Accepter : `gmw_moteur.py MOTEUR accepter N` (la proposition devient une correction, puis `recalculer`). Refuser : `gmw_moteur.py MOTEUR refuser N`. Valeurs en JSON.*
"""

_TITRE = re.compile(r"^## P(\d+) — (.+?) \((\d+)\) · (.+?) · génération (\d+) · (en attente|acceptée|refusée)\s*$")
_VALEUR = re.compile(r"^- \*\*(Actuel|Proposé)\*\* : ``(.*)``\s*$")
_RAISON = re.compile(r"^- \*\*Raison\*\* : (.*)$")


def _json_ligne(valeur) -> str:
    return json.dumps(valeur, ensure_ascii=False)


def lire_propositions(m: chemins.Moteur) -> list[dict]:
    if not m.propositions.is_file():
        return []
    props, courante = [], None
    for ligne in m.propositions.read_text(encoding="utf-8").splitlines():
        t = _TITRE.match(ligne)
        if t:
            courante = {"n": int(t[1]), "nom": t[2], "etat": int(t[3]), "champ": t[4], "generation": int(t[5]),
                        "statut": t[6], "raison": ""}
            props.append(courante)
            continue
        if courante is None:
            continue
        v = _VALEUR.match(ligne)
        if v:
            courante["actuel" if v[1] == "Actuel" else "propose"] = json.loads(v[2]) if v[2] else None
        r = _RAISON.match(ligne)
        if r:
            courante["raison"] = r[1]
    return props


def ecrire_propositions(m: chemins.Moteur, props: list[dict]) -> None:
    lignes = [EN_TETE_PROPOSITIONS]
    for p in props:
        lignes += [f"## P{p['n']} — {p['nom']} ({p['etat']}) · {p['champ']} · génération {p['generation']} · {p['statut']}",
                   f"- **Actuel** : ``{_json_ligne(p.get('actuel'))}``",
                   f"- **Proposé** : ``{_json_ligne(p.get('propose'))}``",
                   f"- **Raison** : {p.get('raison') or '—'}", ""]
    io._ecrire_atomique(m.propositions, "\n".join(lignes).encode("utf-8"))


def ajouter_proposition(m: chemins.Moteur, fiche: dict, champ: str, actuel, propose, raison: str = "") -> int:
    props = lire_propositions(m)
    index = lire_index(m) or {}
    for p in props:                                   # même champ encore en attente : remplacé
        if p["etat"] == fiche["id"] and p["champ"] == champ and p["statut"] == "en attente":
            p.update(propose=propose, actuel=actuel, raison=raison or p["raison"], generation=index.get("generation", 1))
            ecrire_propositions(m, props)
            return p["n"]
    n = max((p["n"] for p in props), default=0) + 1
    props.append({"n": n, "nom": fiche["nom"], "etat": fiche["id"], "champ": champ,
                  "generation": index.get("generation", 1), "statut": "en attente",
                  "actuel": actuel, "propose": propose, "raison": raison})
    ecrire_propositions(m, props)
    return n


def decider_proposition(m: chemins.Moteur, n: int, accepter: bool) -> dict:
    """Accepter : la valeur proposée devient une correction (`corrections.json`). Refuser : statut seulement."""
    props = lire_propositions(m)
    p = next((p for p in props if p["n"] == n), None)
    if p is None:
        raise ErreurMoteur(f"proposition P{n} introuvable dans propositions.md.")
    if p["statut"] != "en attente":
        raise ErreurMoteur(f"proposition P{n} déjà {p['statut']}.")
    p["statut"] = "acceptée" if accepter else "refusée"
    if accepter:
        corr = io.lire_json(m.corrections) if m.corrections.is_file() else {"format": "gmworlds-corrections/1.0",
                                                                             "corrections": []}
        corr["corrections"] = [c for c in corr["corrections"] if not (c.get("etat") == p["etat"] and c.get("champ") == p["champ"])]
        corr["corrections"].append({"etat": p["etat"], "champ": p["champ"], "valeur": p["propose"],
                                    "depuis": _dt.date.today().isoformat(), "note": f"proposition P{n} acceptée"})
        io.ecrire_json(m.corrections, corr)
    ecrire_propositions(m, props)
    return p


# --- Fin de génération ------------------------------------------------------------------------------

README = """# Dossier moteur/ — généré par gmworlds

Fiches d'États décrites par le moteur gmworlds à partir de la carte `{carte}` (génération {generation}, mode {mode}). Le moteur ne modifie jamais la carte ; le plugin Azgaars lit ces fichiers pour écrire les notes.

- `index.json` : point d'entrée (version du format, empreinte de la carte, profils, liste des fiches, avancement).
- `etats/<id>-<nom>.json` : une fiche par État (contrat : `format-moteur.md` du plugin).
- `faits.json` : chiffres tirés de la carte (jamais à la main). `profil.json` : profil résolu ({profils}).
- `corrections.json` : vos décisions, qui gagnent toujours. `propositions.md` : changements de Structure en attente de votre accord.
- `banque/` : la banque du monde (personnages ; relations, attitudes et liens copiés de votre `docs/`). Ses fichiers font foi.
- `tableaux/` : **tous les CSV générés** depuis les fiches, régénérés à chaque écriture d'une fiche (ne pas les éditer) : `finances.csv`, `puissance.csv`, `relations.csv`, `attitudes.csv` (matrices : ligne = vue de, colonne = vers). Dans `finances.csv`, `solde` est le revenu net d'une période type (recettes − dépenses − corruption) : négatif = déficit, et un solde faible ne veut pas dire un pays au bord de la ruine (ce n'est pas une réserve).
- `archives/<n>-<date>/` : fiches et index des générations précédentes.

Échelles — relation : Guerre, Hostile, Froide, Correcte, Cordiale, Amicale, Alliée (hors échelle : Suzerain / Vassal, Tuteur / Sous tutelle) ; attitude : Belliqueuse, Hostile, Méfiante, Indifférente, Cordiale, Coopérative. Tendances : ↑++ (forte hausse) à ↓++ (forte baisse), → stable.

Couches : Structure (régime, lois, société, économie, culture, militaire, personnages) ne change qu'avec votre accord ; Dynamique (scène politique) glisse peu à peu ; Conjoncture (finances, forces, diplomatie, synthèse) suit la carte.
"""


def terminer(m: chemins.Moteur, carte_chemin: str | Path | None = None) -> dict:
    """Vérifie tout, régénère banque et tableaux, écrit README.md et l'index final."""
    from . import tableaux as _tableaux, verif

    index = lire_index(m)
    if not index:
        raise ErreurMoteur("pas de index.json : lancer d'abord `preparer`.")
    restes = a_faire(index)
    if restes:
        raise ErreurMoteur(f"génération inachevée : {sum(len(v) for v in restes.values())} domaine(s) restant(s) "
                           f"(prochain : État {next(iter(restes))}).")
    if not (index.get("banque") or {}).get("origine") == "docs":
        index["banque"] = {"origine": "moteur"}
    produits = [str(p) for p in _tableaux.ecrire(m)]         # tous les CSV générés, dans tableaux/
    carte = io.charger_carte(carte_chemin) if carte_chemin else None
    index["etats"] = liste_etats(m, index["mode"], index)
    texte = README.format(carte=index["carte"]["fichier"], generation=index["generation"], mode=index["mode"],
                          profils=" + ".join(index["profils"]))
    if not m.readme.is_file() or m.readme.read_text(encoding="utf-8") != texte:
        io._ecrire_atomique(m.readme, texte.encode("utf-8"))
    ecrire_index(m, index)                                  # liste des fiches à jour avant le contrôle (V13)
    rapport = verif.verifier(m.dossier, carte)
    index["verification"] = {"erreurs": len(rapport.erreurs), "avertissements": len(rapport.avertissements)}
    index["autres"] = {**(index.get("autres") or {}), "termine": not rapport.erreurs, "aFaire": {}}
    index["autres"]["avancement"] = avancement(index)
    ecrire_index(m, index)
    return {"rapport": rapport, "produits": produits}
