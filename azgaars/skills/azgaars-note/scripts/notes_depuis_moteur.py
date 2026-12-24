#!/usr/bin/env python3
"""Note d'état FMG construite depuis une fiche du moteur gmworlds (dossier `moteur/`).

Azgaars ne fait que la mise en forme : le contenu (régime, lois, scène, chiffres…) vient de la
fiche `moteur/etats/<id>-<slug>.json` écrite par le plugin gmworlds (contrat `gmworlds-etat/1.x`).
Le HTML est assemblé avec les briques de `notes_etat.py` (modèle en 4 couches).

Règle de lecture (contrat gmworlds, §5) : `moteur/` ne sert que si `moteur/index.json` existe, si
son format est `gmworlds-index/1.x` et si son empreinte égale celle de la carte ouverte. Sinon :
- pas de `moteur/` : méthode habituelle (references/notes-etats.md), rien à signaler ;
- `moteur/` inutilisable (empreinte différente, format inconnu) : le dire, proposer une
  actualisation du moteur, ne rien remplacer sans l'accord de Florian.

Une entrée inconnue d'Azgaars (loi d'un domaine ajouté par une extension, section nouvelle,
champ `autres`) s'affiche quand même, de façon générique (libellé + valeur).

    notes_depuis_moteur.py --map CARTE --verifier             état du dossier moteur/
    notes_depuis_moteur.py --map CARTE --etat 24 --out mshiris.html
    notes_depuis_moteur.py --map CARTE --tous --ops ops.json   opérations set_note pour fmg_edit.py
    (--moteur DOSSIER si moteur/ n'est pas à côté de la carte)

Codes de sortie : 0 fait · 2 erreur d'usage ou fiche introuvable · 3 pas de dossier moteur/
(méthode habituelle) · 4 dossier moteur/ inutilisable (empreinte ou format).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from notes_etat import (PALETTE, POSITIONS, RELATIONS, badge, barre, encart, entete, esc,  # noqa: E402
                        espace, evenements, legende, legende_scene, pastille, scene_politique,
                        tableau, tableau_texte, titre)

MAJEURS_CONNUS = {1}
SECTIONS_CONNUES = {"identite", "politique", "scene", "partis", "mouvements", "societe", "economie", "finances",
                    "culture", "militaire", "forces", "diplomatie", "personnages", "synthese", "evenements"}
RACINE = {"format", "id", "nom", "generation", "autres"}
POSTES = {"armee": "Armée et marine", "cour": "Cour et clergé", "administration": "Administration",
          "infrastructures": "Travaux et infrastructures"}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
        "octobre", "novembre", "décembre"]
COULEUR_RELATION = {"Guerre": "guerre", "Hostile": "mefiance", "Froide": "mefiance",
                    "Correcte": "neutre", "Cordiale": "amis", "Amicale": "amis", "Alliée": "amis"}
LIBELLE_RELATION = {"Guerre": "En guerre contre"}
# Noms seulement, jamais de chiffres à l'affichage (poids, soutien en %).
NIVEAUX = {"dominant": "Dominant", "puissant": "Puissant", "influent": "Influent", "marginal": "Marginal", "infime": "Infime"}
APPROBATIONS = {"radical": "Radical", "hostile": "Hostile", "mecontent": "Mécontent", "neutre": "Neutre",
                "satisfait": "Satisfait", "favorable": "Favorable", "loyal": "Loyal"}
MODES_PARTIS = {"interdits": "partis interdits", "unique": "parti unique", "factions-tolerees": "factions tolérées",
                "restreint": "partis restreints", "libre": "partis libres"}
RADICALISMES = {"passif": "Passif", "agitateur": "Agitateur", "protestataire": "Protestataire", "emeutier": "Émeutier"}
EFFETS = {"renforce": "renforce", "affaiblit": "affaiblit", "radicalise": "radicalise", "divise": "divise",
          "ralliement": "rallie"}


# --- Lecture du dossier moteur/ -----------------------------------------------------------------

def _majeur(fmt: str, type_: str) -> int | None:
    prefixe = f"gmworlds-{type_}/"
    if not isinstance(fmt, str) or not fmt.startswith(prefixe):
        return None
    try:
        return int(fmt[len(prefixe):].split(".")[0])
    except ValueError:
        return None


def empreinte(carte: Path) -> str:
    h = hashlib.sha256()
    with open(carte, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return "sha256:" + h.hexdigest()


def etat_moteur(carte: str | Path, moteur: str | Path | None = None) -> dict:
    """Dit si le dossier moteur/ est utilisable pour cette carte.

    Retour : {"statut": "absent" | "inutilisable" | "utilisable", "raison", "dossier", "index",
    "avertissements"}."""
    carte = Path(carte).resolve()
    dossier = Path(moteur).resolve() if moteur else carte.parent / "moteur"
    r = {"statut": "absent", "raison": "", "dossier": dossier, "index": None, "avertissements": []}
    if not dossier.is_dir():
        r["raison"] = f"pas de dossier moteur/ ({dossier}) : méthode habituelle"
        return r
    fichier = dossier / "index.json"
    if not fichier.is_file():
        r["raison"] = f"{dossier} n'a pas d'index.json : génération du moteur absente ou inachevée"
        r["statut"] = "inutilisable"
        return r
    try:
        index = json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        r.update(statut="inutilisable", raison=f"index.json illisible : {e}")
        return r
    r["index"] = index
    maj = _majeur(index.get("format"), "index")
    if maj not in MAJEURS_CONNUS:
        r.update(statut="inutilisable",
                 raison=f"format {index.get('format')!r} inconnu d'Azgaars (connu : gmworlds-index/1.x)")
        return r
    attendue = (index.get("carte") or {}).get("empreinte")
    reelle = empreinte(carte)
    if attendue != reelle:
        r.update(statut="inutilisable",
                 raison=(f"le moteur a lu une autre carte ({(index.get('carte') or {}).get('fichier')}, "
                         f"{attendue}) que {carte.name} ({reelle}) : actualise le moteur (gmworlds) "
                         "avant de t'en servir"))
        return r
    if not (index.get("autres") or {}).get("termine", True):
        r["avertissements"].append("génération du moteur non terminée (index.autres.termine = false)")
    r.update(statut="utilisable", raison="moteur/ correspond à la carte")
    return r


def lire_fiche(dossier: Path, index: dict, etat_id: int) -> dict:
    entree = next((e for e in index.get("etats", []) if e.get("id") == etat_id), None)
    if entree is None:
        raise LookupError(f"l'État {etat_id} n'a pas de fiche dans moteur/index.json")
    fiche = json.loads((dossier / entree["fichier"]).read_text(encoding="utf-8"))
    if _majeur(fiche.get("format"), "etat") not in MAJEURS_CONNUS:
        raise LookupError(f"{entree['fichier']} : format {fiche.get('format')!r} inconnu d'Azgaars")
    return fiche


def libelles_lois(dossier: Path) -> dict[str, dict]:
    """Domaine → {"libelle", "options": {id: nom}} depuis profil.json puis extensions/*.json."""
    out: dict[str, dict] = {}
    fichiers = [dossier / "profil.json"] + sorted((dossier / "extensions").glob("*.json"))
    for f in fichiers:
        try:
            profil = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        for loi in profil.get("lois") or []:
            if not isinstance(loi, dict) or "domaine" not in loi:
                continue
            d = out.setdefault(loi["domaine"], {"libelle": None, "options": {}})
            d["libelle"] = loi.get("libelle") or d["libelle"]
            for o in loi.get("options") or []:
                if isinstance(o, dict) and "id" in o:
                    d["options"][o["id"]] = o.get("nom", o["id"])
    return out


# --- Mise en forme française --------------------------------------------------------------------

def joli(cle: str) -> str:
    """`droit-de-vote` ou `droitDeVote` → « Droit de vote » (entrée inconnue)."""
    t = "".join(" " + c.lower() if c.isupper() else c for c in str(cle)).replace("-", " ").replace("_", " ")
    t = " ".join(t.split())
    return t[:1].upper() + t[1:]


def nombre(x: float, dec: int = 0) -> str:
    s = f"{abs(x):,.{dec}f}".replace(",", " ").replace(".", ",")
    return ("−" if x < 0 else "") + s


def pct(fraction: float, dec: int = 0) -> str:
    v = round(fraction * 100, dec)
    return nombre(v, dec if v != int(v) else 0) + " %"


def population(n: int) -> str:
    if n >= 100_000:
        m = n / 1_000_000
        return f"{nombre(m, 2)} million{'s' if m >= 2 else ''} d'habitants"
    return f"{nombre(n)} habitants"


def date_fr(texte: str | None) -> str | None:
    try:
        a, m, j = texte[:10].split("-")
        return f"{int(j)}{'er' if int(j) == 1 else ''} {MOIS[int(m) - 1]} {a}"
    except Exception:
        return None


def valeur_html(v) -> str:
    """Affichage générique d'une valeur JSON inconnue."""
    if isinstance(v, dict):
        return "<br>".join(f"<strong>{esc(joli(k))}</strong> : {valeur_html(x)}" for k, x in v.items() if k != "meta")
    if isinstance(v, list):
        return "<br>".join(valeur_html(x) for x in v)
    if isinstance(v, bool):
        return "oui" if v else "non"
    if isinstance(v, float):
        return esc(nombre(v, 2))
    return esc(v)


def autres(section: dict | None) -> str:
    """Champs `autres` d'une section : tableau générique, vide s'il n'y en a pas."""
    a = (section or {}).get("autres")
    if not isinstance(a, dict) or not a:
        return ""
    return espace() + tableau([["Autres éléments", "Valeur"]] +
                              [[esc(joli(k)), valeur_html(v)] for k, v in a.items()], ["30%", None])


# Identité d'une armée (gmworlds, fiches 1.4 et 1.5) : champ → libellé, dans l'ordre d'affichage.
ARMEE = (("traits", "Traits"), ("influences", "Influences"), ("doctrineDetail", "Doctrine par milieu"),
         ("armement", "Armement"), ("modeles", "Modèles"), ("esthetique", "Aspect"), ("traditions", "Traditions"),
         ("devise", "Devise"), ("unitesEmblematiques", "Unités emblématiques"),
         ("variantes", "Troupes régionales et coloniales"), ("atouts", "Atouts"),
         ("faiblesses", "Faiblesses"))
MILIEUX = {"mobile": "Cavalerie et véhicules", "aerien": "Aérien", "materiel": "Matériel"}


def identite_armee(mil: dict) -> str:
    """Tableau de l'identité d'une armée ; vide pour une fiche antérieure à 1.4."""
    def valeur(v) -> str:
        if isinstance(v, list) and v and isinstance(v[0], dict) and "territoire" in v[0]:
            return "<br>".join(f"<strong>{esc(x['territoire'])}</strong> : {esc(x['description'])} ({esc(x['cause'])})" for x in v)
        if isinstance(v, dict):
            return "<br>".join(f"<strong>{esc(MILIEUX.get(k, joli(k)))}</strong> : {esc(x)}" for k, x in v.items())
        if isinstance(v, list):
            return "<br>".join(f"<strong>{esc(x['nom'])}</strong> : {esc(x.get('description', ''))}"
                               if isinstance(x, dict) else esc(x) for x in v)
        return esc(v)

    lignes = [[libelle, valeur(mil[cle])] for cle, libelle in ARMEE if mil.get(cle)]
    return espace() + tableau([["Armée", "Détail"]] + lignes, ["22%", None]) if lignes else ""


def adaptations_armee(forc: dict) -> str:
    """Adaptations de l'armée à une crise et points à surveiller (fiche 1.5) ; vide sinon."""
    lignes = [[esc(a["cause"]) + (f" ({esc(a['depuis'])})" if a.get("depuis") else ""), esc(a["effet"]),
               esc(a["portee"]), esc(a["fin"])] for a in forc.get("adaptations") or []]
    out = espace() + tableau([["Adaptation : cause", "Effet", "Portée", "Prendrait fin avec"]] + lignes,
                             ["26%", "34%", "18%", None]) if lignes else ""
    if forc.get("aSurveiller"):
        out += f"<p><strong>À surveiller :</strong> {esc(' ; '.join(forc['aSurveiller']))}</p>"
    return out


def rang(n) -> str:
    return f"{n}{'er' if n == 1 else 'e'}"


def niveau_de(poids: float) -> str:
    """Niveau d'influence (gmworlds regles.json › scene.niveaux) quand la fiche ne l'écrit pas."""
    for nom, mini in (("dominant", 40), ("puissant", 20), ("influent", 5), ("marginal", 1)):
        if poids >= mini:
            return nom
    return "infime"


def _cap(t: str) -> str:
    return t[:1].upper() + t[1:] if t else t


def approbations_html(groupes: list[dict]) -> str:
    """Approbation des groupes d'intérêt (fiche 1.2), par noms seulement. Vide si aucune n'est donnée."""
    lignes = [[gr["nom"], NIVEAUX.get(gr.get("niveau") or niveau_de(gr["poids"]), ""), APPROBATIONS.get(gr.get("approbation"), ""), gr.get("raison", "")]
              for gr in sorted(groupes, key=lambda x: -x["poids"]) if gr.get("approbation")]
    if not lignes:
        return ""
    return espace() + tableau_texte([["Groupe", "Influence", "Approbation du pouvoir", "Pourquoi"]] + lignes,
                                    ["24%", "12%", "16%", None])


def partis_html(partis: dict | None, groupes: list[dict]) -> str:
    """Encadré « Partis » : mode des partis, élections, puis un tableau. Rien si la section est absente."""
    if not isinstance(partis, dict) or not partis:
        return ""
    noms = {gr["id"]: gr["nom"] for gr in groupes}
    poids = {gr["id"]: gr.get("poids", 0) for gr in groupes}
    mode = MODES_PARTIS.get(partis.get("modePartis"), joli(partis.get("modePartis") or ""))
    ans = partis.get("electionsAns")
    chapeau = f"Régime des partis : {mode}" + (f" · élections tous les {ans} ans" if ans else " · pas d'élections")
    liste = partis.get("partis") or []
    out = [titre("Partis"), f"<p>{esc(_cap(chapeau))}.</p>"]
    if not liste:
        out.append("<p>Aucun parti déclaré.</p>")
    else:
        lignes = [["Parti", "Groupes réunis", "Ce qu'il défend", "Influence", "Position"]]
        for pa in liste:
            _, libelle = POSITIONS.get(pa.get("position"), ("#555555", pa.get("position", "")))
            couleur = POSITIONS.get(pa.get("position"), ("#555555", ""))[0]
            chef = f"<br><em>{esc(pa['chef'])}</em>" if pa.get("chef") else ""
            lignes.append([esc(pa["nom"]) + chef, esc(", ".join(noms.get(i, i) for i in pa.get("groupes", []))),
                           esc(pa.get("plateforme", "")), esc(NIVEAUX.get(pa.get("niveau") or niveau_de(sum(poids.get(i, 0) for i in pa.get("groupes", []))), "")),
                           f'{pastille(couleur)} {esc(pa.get("libellePosition") or _cap(libelle))}'])
        out.append(tableau(lignes, ["20%", "20%", "28%", "10%", "22%"]))
    out.append(autres(partis))
    return "".join(out)


def mouvements_html(mouvements: dict | None, groupes: list[dict], lois_profil: dict | None = None) -> str:
    """Encadré « Mouvements politiques » : noms (radicalisme, tendance), jamais le soutien en %. Rien si absent."""
    liste = (mouvements or {}).get("mouvements") if isinstance(mouvements, dict) else None
    if not liste:
        return ""
    noms = {gr["id"]: gr["nom"] for gr in groupes}
    lois_profil = lois_profil or {}
    lignes = [["Mouvement", "Orientation et demandes", "Radicalisme", "Tendance", "Pressions sur les groupes"]]
    for mv in liste:
        dem = []
        for d in mv.get("demandes") or []:
            infos = lois_profil.get(d.get("domaine", "")) or {}
            dem.append(f"{infos.get('libelle') or joli(d.get('domaine', ''))} : "
                       f"{(infos.get('options') or {}).get(d.get('option')) or joli(d.get('option', ''))}")
        texte = esc(mv.get("orientation", "")) + (f"<br><em>Demande : {esc(' ; '.join(dem))}</em>" if dem else "")
        press = "<br>".join(f"{esc(EFFETS.get(x.get('effet'), x.get('effet', '')))} {esc(noms.get(x.get('groupe'), x.get('groupe', '')))}"
                            + (f" ({esc(x['pourquoi'])})" if x.get("pourquoi") else "")
                            for x in mv.get("pressions") or [])
        pos = f"<br>{esc(mv['libellePosition'])}" if mv.get("libellePosition") else ""
        lignes.append([esc(mv["nom"]) + pos, texte, esc(RADICALISMES.get(mv.get("radicalisme"), "")),
                       esc(mv.get("tendance", "→")), press])
    return titre("Mouvements politiques") + tableau(lignes, ["18%", "32%", "11%", "9%", "30%"]) + autres(mouvements)


# --- Construction de la note --------------------------------------------------------------------

def construire(fiche: dict, index: dict | None = None, lois_profil: dict | None = None) -> str:
    index = index or {}
    lois_profil = lois_profil or {}
    g = lambda nom: fiche.get(nom) or {}  # noqa: E731
    ident, pol, scene, soc, eco = g("identite"), g("politique"), g("scene"), g("societe"), g("economie")
    fin, cul, mil, forc, dip = g("finances"), g("culture"), g("militaire"), g("forces"), g("diplomatie")
    perso, syn, ev = g("personnages"), g("synthese"), g("evenements")
    nom = ident.get("nom") or fiche.get("nom")
    p: list[str] = []

    # En-tête (Structure, sauf le statut)
    lignes = []
    if pol.get("regime"):
        lignes.append(("Régime", esc(pol["regime"])))
    if pol.get("souverain"):
        lignes.append(("Souverain", esc(pol["souverain"])))
    if pol.get("gouvernement"):
        lignes.append(("Gouvernement", esc(pol["gouvernement"])))
    if (ident.get("capitale") or {}).get("nom"):
        lignes.append(("Capitale", esc(ident["capitale"]["nom"])))
    popu = (ident.get("population") or {}).get("totale")
    if popu is not None:
        v = population(popu) + (f" · {ident['villes']} villes" if ident.get("villes") is not None else "")
        lignes.append(("Population", esc(v)))
    cd, rd = ident.get("cultureDominante") or {}, ident.get("religionDominante") or {}
    if cd.get("nom") or rd.get("nom"):
        lignes.append(("Culture · Religion", esc(" · ".join(x for x in (cd.get("nom"), rd.get("nom")) if x))
                       + " (dominantes)"))
    pu = syn.get("puissance") or {}
    if pu.get("categorie"):
        v = badge(pu["categorie"]) + f" <strong>n° {pu.get('rang')} sur {pu.get('sur')}</strong>"
        if pu.get("indice") is not None:
            v += f" · indice {nombre(pu['indice'], 1)}"
        lignes.append(("Rang de puissance", v))
    statut = syn.get("statut")
    if statut:
        v = badge("En guerre", "#c0392b") if statut == "en-guerre" else esc("En paix" if statut == "en-paix" else joli(statut))
        lignes.append(("Statut", v + (f" · {esc(ident['forme'])}" if ident.get("forme") else "")))
    if lignes:
        p.append(entete(lignes))
    carte = index.get("carte") or {}
    sit = []
    if carte.get("annee") is not None:
        sit.append(f"Situation en {carte['annee']}" + (f" ({carte['ere']})" if carte.get("ere") else ""))
    d = date_fr(index.get("genere"))
    if d:
        sit.append(f"chiffres lus sur la carte du {d}")
    texte = " · ".join(sit)
    if pu.get("indice") is not None:
        texte += (". " if texte else "") + ("Indice de puissance : moyenne de la population, de la puissance "
                                            "militaire, des recettes et de l'industrie, chacune rapportée à la "
                                            "première du monde (= 100).")
    if texte:
        p.append(legende(esc(texte)))

    # Vue d'ensemble (Structure)
    vue = []
    if ident.get("nomComplet") or pol.get("regime"):
        phrase = f"{ident.get('nomComplet') or nom}"
        if pol.get("regime"):
            phrase += f" : {pol['regime'][:1].lower()}{pol['regime'][1:]}"
        if (ident.get("capitale") or {}).get("nom"):
            phrase += f", gouverné depuis {ident['capitale']['nom']}"
        vue.append(f"<p>{esc(phrase)}.</p>")
    if soc.get("synthese"):
        vue.append(f"<p>{esc(soc['synthese'])}</p>")
    if vue or ident.get("autres"):
        p.append(titre("Vue d'ensemble"))
        p.extend(vue)
        p.append(autres(ident))

    # Gouvernement et lois (Structure)
    lois = pol.get("lois") or []
    leg = pol.get("legislatif") or {}
    if lois or leg or mil.get("recrutement") or pol.get("autres"):
        p.append(titre("Gouvernement et lois"))
        lignes = [["Domaine", "Régime en vigueur", "Conséquence concrète"]]
        if leg.get("organe"):
            lignes.append(["Pouvoir législatif", leg["organe"], leg.get("designation", "")[:1].upper() + leg.get("designation", "")[1:]])
        for loi in lois:
            dom = loi.get("domaine", "")
            infos = lois_profil.get(dom) or {}
            regime_loi = loi.get("regime") or infos.get("options", {}).get(loi.get("option")) or joli(loi.get("option", ""))
            ligne = [infos.get("libelle") or joli(dom), regime_loi, loi.get("consequence", "")]
            if loi.get("autres"):
                ligne[2] += (" · " if ligne[2] else "") + " · ".join(f"{joli(k)} : {v}" for k, v in loi["autres"].items())
            lignes.append(ligne)
        if mil.get("recrutement"):
            lignes.append(["Recrutement militaire", mil["recrutement"], ""])
        if len(lignes) > 1:
            p.append(tableau_texte(lignes, ["22%", "38%", "40%"]))
        p.append(autres(pol))

    # Scène politique (Dynamique)
    groupes = scene.get("groupes") or []
    if groupes:
        p.append(titre("Scène politique"))
        p.append(scene_politique([dict(
            nom=gr["nom"], ideologique=gr.get("type") == "ideologique",
            orientation=(f"{gr['porteurs'][:1].upper()}{gr['porteurs'][1:]} : " if gr.get("porteurs") and gr.get("type") == "ideologique" else "")
            + gr.get("orientation", ""),
            poids=gr["poids"], tendance=gr.get("tendance", "→"), position=gr["position"],
            couleur=PALETTE[i % len(PALETTE)],
            **({"libelle_position": gr["libellePosition"]} if gr.get("libellePosition") else {}))
            for i, gr in enumerate(sorted(groupes, key=lambda x: -x["poids"]))]))
        p.append(legende_scene())
        p.append(approbations_html(groupes))
        p.append(autres(scene))

    # Partis et mouvements (Dynamique) : sections facultatives de la fiche 1.2
    p.append(partis_html(g("partis"), groupes))
    p.append(mouvements_html(g("mouvements"), groupes, lois_profil))

    # Population et société (Structure)
    if soc.get("strates") or soc.get("cultures") or soc.get("religions"):
        p.append(titre("Population et société"))
        blocs = []
        for cle, libelle in (("cultures", "Culture"), ("religions", "Religion")):
            if soc.get(cle):
                blocs.append(tableau_texte([[libelle, "Part du territoire", "Statut"]] +
                                           [[c["nom"], pct(c["part"]) if c.get("part") is not None else "", c.get("statut", "")]
                                            for c in soc[cle]], ["30%", "18%", None]))
        if soc.get("strates"):
            blocs.append(tableau_texte([["Strate sociale", "Part de la population", "Tendance", "Note"]] +
                                       [[s["nom"], pct(s["part"]) if s.get("part") is not None else "",
                                         s.get("tendance", ""), s.get("note", "")] for s in soc["strates"]],
                                       ["22%", "16%", "10%", None]))
        p.append(espace().join(blocs))
        p.append(autres(soc))

    # Économie (Structure)
    if eco:
        lignes = []
        if eco.get("orientation"):
            lignes.append(f"<strong>Orientation :</strong> {esc(eco['orientation'])}")
        if eco.get("secteurs"):
            secteurs = " · ".join(
                s["nom"] + (f" ({s['tendance']})" if s.get("tendance") else "")
                + (f" : {s['note'][:1].lower()}{s['note'][1:].rstrip('.')}" if s.get("note") else "")
                for s in eco["secteurs"])
            lignes.append(f"<strong>Secteurs clés :</strong> {esc(secteurs)}")
        if eco.get("atoutDurable"):
            lignes.append(f"<strong>Atout durable :</strong> {esc(eco['atoutDurable'])}")
        if lignes or eco.get("autres"):
            p.append(titre("Économie"))
            if lignes:
                p.append("<p>" + "<br>".join(lignes) + "</p>")
            p.append(autres(eco))

    # Culture (Structure, apport du moteur)
    if cul:
        lignes = [f"<strong>{l} :</strong> {esc(cul[k])}" for k, l in
                  (("arts", "Arts"), ("sciences", "Sciences"), ("traditions", "Traditions")) if cul.get(k)]
        ra = cul.get("rayonnement") or {}
        if ra.get("niveau"):
            lignes.append(f"<strong>Rayonnement :</strong> {esc(ra['niveau'])}" + (f" ({esc(ra['tendance'])})" if ra.get("tendance") else "")
                          + (f" : {esc(ra['note'])}" if ra.get("note") else ""))
        if lignes or cul.get("autres"):
            p.append(titre("Culture"))
            if lignes:
                p.append("<p>" + "<br>".join(lignes) + "</p>")
            p.append(autres(cul))

    # Personnages (Structure, banque)
    if perso.get("fiches"):
        p.append(titre("Personnages"))
        p.append("<ul>" + "".join(f"<li><strong>{esc(f['nom'])}</strong>" + (f" : {esc(f['role'])}" if f.get("role") else "") + "</li>"
                                  for f in perso["fiches"]) + "</ul>")
        p.append(autres(perso))

    # Finances (Conjoncture)
    if fin:
        p.append(titre("Finances"))
        resume = []
        if fin.get("solde") is not None:
            resume.append(("Déficit" if fin["solde"] < 0 else "Excédent") + f" de {nombre(abs(fin['solde']), 1)}")
        armee = next((x for x in fin.get("depenses") or [] if x.get("poste") == "armee"), None)
        if armee and armee.get("part") is not None:
            resume.append(f"{pct(armee['part'])} des dépenses à l'armée")
        if resume:
            p.append(f"<p>{esc(' ; '.join(resume))}.</p>")
        ind = [["Indicateur", "Valeur"]]
        if fin.get("recettes") is not None:
            ind.append(["Recettes", esc(nombre(fin["recettes"], 1)) + (f" · {rang(fin['rangRecettes'])} du monde" if fin.get("rangRecettes") else "")])
        if fin.get("solde") is not None:
            ind.append(["Trésor (solde)", esc(nombre(fin["solde"], 1)) + (f" · {rang(fin['rangSolde'])} du monde" if fin.get("rangSolde") else "")
                        + (" · <strong>Déficit</strong>" if fin["solde"] < 0 else "")])
        if fin.get("corruptionPct") is not None:
            ind.append(["Corruption", f"{nombre(fin['corruptionPct'])} % des dépenses se perdent en route"
                        + (f" ({nombre(fin['detourne'], 1)} détournés)" if fin.get("detourne") is not None else "")])
        impots = []
        if fin.get("taxeVentes") is not None:
            impots.append(f"taxe sur les ventes {pct(fin['taxeVentes'])}")
        if fin.get("capitation") is not None:
            impots.append(f"capitation {pct(fin['capitation'])}")
        if impots:
            ind.append(["Impôts", esc(" · ".join(impots))])
        if (fin.get("dette") or {}).get("texte"):
            ind.append(["Dette et créanciers", esc(fin["dette"]["texte"])])
        if len(ind) > 1:
            p.append(tableau(ind, ["28%", None]))
        dep = sorted(fin.get("depenses") or [], key=lambda x: -x.get("montant", 0))
        if dep:
            p.append(espace())
            p.append(tableau([["Dépenses", "Montant", "Part des dépenses"]] +
                             [[esc(POSTES.get(x["poste"], joli(x["poste"]))), esc(nombre(x["montant"], 1)),
                               barre(round(x["part"] * 100), PALETTE[i % len(PALETTE)], 1) if x.get("part") is not None else ""]
                              for i, x in enumerate(dep)], ["34%", "18%", None]))
        p.append(autres(fin))

    # Forces armées (Conjoncture)
    if forc or mil.get("doctrine") or identite_armee(mil):
        p.append(titre("Forces armées"))
        morceaux = []
        if forc.get("effectif") is not None:
            m = f"<strong>{nombre(forc['effectif'])} hommes</strong>"
            if forc.get("partPopulation") is not None:
                m += f" (environ {pct(forc['partPopulation'], 1)} de la population)"
            morceaux.append(m)
        if forc.get("rang"):
            morceaux.append(f"{rang(forc['rang'])} armée du monde")
        if forc.get("regiments") is not None:
            morceaux.append(f"{forc['regiments']} régiment{'s' if forc['regiments'] > 1 else ''}")
        if forc.get("formationsNavales"):
            morceaux.append(f"{forc['formationsNavales']} formation{'s' if forc['formationsNavales'] > 1 else ''} navale{'s' if forc['formationsNavales'] > 1 else ''}")
        if forc.get("partDepenses") is not None:
            morceaux.append(f"{pct(forc['partDepenses'])} des dépenses")
        lignes = [" · ".join(morceaux)] if morceaux else []
        if forc.get("emploi"):
            lignes.append(esc(forc["emploi"]))
        if mil.get("doctrine"):
            lignes.append(f"<strong>Doctrine :</strong> {esc(mil['doctrine'])}")
        if lignes:
            p.append("<p>" + "<br>".join(lignes) + "</p>")
        p.append(identite_armee(mil))
        p.append(adaptations_armee(forc))
        p.append(autres(forc))
        p.append(autres(mil))

    # Diplomatie (Conjoncture)
    rel = dip.get("relations") or []
    if rel:
        p.append(titre("Diplomatie"))
        groupes_rel: dict[str, list] = {}
        for r in rel:
            groupes_rel.setdefault(r.get("relation") or r.get("statutFMG") or "Inconnue", []).append(r)
        ordre = ["Alliée", "Amicale", "Cordiale", "Correcte", "Froide", "Hostile", "Guerre"]
        cles = sorted(groupes_rel, key=lambda k: ordre.index(k) if k in ordre else -1)
        lignes = [["Relation", "États", "Mesure commerciale"]]
        for k in cles:
            couleur = RELATIONS[COULEUR_RELATION.get(k, "neutre")]
            etats_html = ", ".join(esc(r.get("nom") or str(r["etat"]))
                                   + (f" <em>({esc(r['attitude'].lower())})</em>" if r.get("attitude") else "")
                                   for r in groupes_rel[k])
            mesures = []
            for r in groupes_rel[k]:
                m = r.get("mesureCommerciale")
                if m and m not in mesures:
                    mesures.append(m)
            lignes.append([f"{pastille(couleur)} {esc(LIBELLE_RELATION.get(k, k))}", etats_html, esc(" · ".join(mesures) or "—")])
        p.append(tableau(lignes, ["24%", "46%", None]))
        p.append(legende("Entre parenthèses : attitude envers l'État."))
        p.append(autres(dip))

    # Atouts et fragilités (Conjoncture)
    at, fr = syn.get("atouts") or [], syn.get("fragilites") or []
    if at or fr:
        p.append(titre("Atouts et fragilités"))
        n = max(len(at), len(fr))
        p.append(tableau_texte([["Atouts", "Fragilités"]] +
                               [[at[i] if i < len(at) else "", fr[i] if i < len(fr) else ""] for i in range(n)],
                               ["50%", "50%"]))

    # Climat (Conjoncture)
    cl = syn.get("climat") or {}
    if cl.get("humeur"):
        p.append(titre("Climat"))
        p.append(f"<p><strong>{esc(cl['humeur'])}</strong>" + (f" ({esc(cl['tendance'])})" if cl.get("tendance") else "")
                 + (f" : {esc(cl['cause'])}" if cl.get("cause") else "") + "</p>")
    if syn.get("autres"):
        p.append(autres(syn))

    # Sections inconnues d'Azgaars (extension) : affichage générique
    for cle, section in fiche.items():
        if cle in SECTIONS_CONNUES or cle in RACINE or not isinstance(section, dict):
            continue
        champs = {k: v for k, v in section.items() if k != "meta"}
        if champs:
            p.append(titre(joli(cle)))
            p.append(tableau([["Élément", "Valeur"]] + [[esc(joli(k)), valeur_html(v)] for k, v in champs.items()],
                             ["30%", None]))
    if fiche.get("autres"):
        p.append(titre("Autres éléments"))
        p.append(tableau([["Élément", "Valeur"]] + [[esc(joli(k)), valeur_html(v)] for k, v in fiche["autres"].items()],
                         ["30%", None]))

    # Événements en cours
    if ev.get("liste"):
        p.append(evenements([(e["titre"], e.get("lien"), e["resume"]) for e in ev["liste"]]))
    return "".join(x for x in p if x)


# --- Ligne de commande --------------------------------------------------------------------------

def main() -> int:
    from _common import bootstrap

    bootstrap()
    from fmg.fmg_rules import is_safe_html

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", required=True, help="carte actuelle <Nom>.map (moteur/ est cherché à côté)")
    ap.add_argument("--moteur", help="dossier moteur/ (par défaut : moteur/ à côté de la carte)")
    ap.add_argument("--verifier", action="store_true", help="dire seulement si moteur/ est utilisable")
    ap.add_argument("--etat", type=int, action="append", help="numéro FMG de l'État (répétable)")
    ap.add_argument("--tous", action="store_true", help="tous les États de moteur/index.json")
    ap.add_argument("--out", help="fichier HTML (un seul État)")
    ap.add_argument("--ops", help="fichier d'opérations JSON pour fmg_edit.py (set_note state)")
    a = ap.parse_args()

    em = etat_moteur(a.map, a.moteur)
    print(f"moteur/ : {em['statut']} — {em['raison']}", file=sys.stderr)
    for w in em["avertissements"]:
        print(f"avertissement : {w}", file=sys.stderr)
    if em["statut"] == "absent":
        return 3
    if em["statut"] == "inutilisable":
        return 4
    if a.verifier:
        return 0
    index, dossier = em["index"], em["dossier"]
    ids = [e["id"] for e in index.get("etats", [])] if a.tous else (a.etat or [])
    if not ids:
        print("Donne --etat N (répétable) ou --tous.", file=sys.stderr)
        return 2
    lois = libelles_lois(dossier)
    ops, sorties = [], []
    for i in ids:
        try:
            fiche = lire_fiche(dossier, index, i)
        except (LookupError, OSError, json.JSONDecodeError) as e:
            print(f"État {i} : {e}", file=sys.stderr)
            return 2
        html = construire(fiche, index, lois)
        if not is_safe_html(html):
            print(f"État {i} : HTML refusé par le contrôle de FMG", file=sys.stderr)
            return 2
        ops.append({"op": "set_note", "args": ["state", i, html]})
        sorties.append(html)
        print(f"État {i} ({fiche.get('nom')}) : note construite, {len(html)} caractères, HTML accepté", file=sys.stderr)
    if a.ops:
        Path(a.ops).write_text(json.dumps(ops, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.out:
        if len(sorties) != 1:
            print("--out ne prend qu'un État ; utilise --ops pour plusieurs.", file=sys.stderr)
            return 2
        Path(a.out).write_text(sorties[0], encoding="utf-8")
    if not a.ops and not a.out:
        print("\n".join(sorties))
    return 0


if __name__ == "__main__":
    sys.exit(main())
