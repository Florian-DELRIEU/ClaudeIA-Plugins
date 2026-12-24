"""Tableaux CSV de `moteur/tableaux/`, tous régénérés depuis les fiches, jamais édités à la main.

Un seul dossier pour **tous** les CSV générés par le moteur :

- `puissance.csv`  : id;etat;population;puissance_militaire;recettes;industrie;indice;rang;categorie
- `finances.csv`   : id;etat;recettes;rang_recettes;solde;rang_solde;corruption_pct;taxe_ventes;capitation;part_armee
- `partis.csv`     : id_etat;etat;id;parti;forme;mode;groupes;poids;niveau;position;chef  (écrit seulement si une fiche a la section `partis`)
- `mouvements.csv` : id_etat;etat;id;mouvement;type;categorie;soutien;radicalisme;tendance;position;chef;groupes_vises
                     (écrit seulement si une fiche a la section `mouvements`)
- `relations.csv`, `attitudes.csv` : matrices tirées des fiches (`diplomatie.relations[]`), ligne = vue de,
  colonne = vers, même forme que celles de la banque.

`solde` = revenu net d'une **période type** (le « trésor » de FMG : recettes − dépenses − corruption), pas une
réserve : négatif = déficit sur la période, faible ≠ au bord de la ruine (voir `references/jugement.md`).

**Jamais de CSV obsolète** : `ecrire` est appelé après chaque écriture de fiche ou de faits (gmw_section,
gmw_moteur, gmw_faits) ; `ecarts` liste les CSV qui ne correspondent plus aux fiches (règle V15 du
vérificateur). Ancien emplacement : un monde généré avant gmworlds 0.9.0 sans banque `docs/` a des matrices
dans `banque/` (`index.banque.origine = moteur`) ; elles sont tenues identiques à celles de `tableaux/` tant
qu'elles existent (rien n'est supprimé).

Pour Excel en français : `;`, UTF-8 avec BOM, CRLF (gmw.io.ecrire_csv) et **virgule décimale**
(`140,28`). Valeurs = celles des fiches ; `puissance_militaire` et `industrie`, absentes des fiches,
viennent de `faits.json`. Chiffre absent → cellule vide (jamais 0).
"""
from __future__ import annotations

from pathlib import Path

from . import chemins, faits as _faits, io

COLONNES = {
    "puissance.csv": ["id", "etat", "population", "puissance_militaire", "recettes", "industrie", "indice", "rang",
                      "categorie"],
    "finances.csv": ["id", "etat", "recettes", "rang_recettes", "solde", "rang_solde", "corruption_pct", "taxe_ventes",
                     "capitation", "part_armee"],
}
#: Matrices de la banque, générées depuis les fiches (nom du fichier → clé de `diplomatie.relations[]`).
MATRICES = {"relations.csv": "relation", "attitudes.csv": "attitude"}
EN_TETE_MATRICE = "Vue de \\ Vers"
FICHIERS = (*COLONNES, *MATRICES)
#: Tableaux des sections facultatives (fiches 1.2) : écrits seulement si une fiche a la section.
COLONNES_FACULTATIVES = {
    "partis.csv": ["id_etat", "etat", "id", "parti", "forme", "mode", "groupes", "poids", "niveau", "position", "chef"],
    "mouvements.csv": ["id_etat", "etat", "id", "mouvement", "type", "categorie", "soutien", "radicalisme", "tendance",
                       "position", "chef", "groupes_vises"],
}
FACULTATIFS = tuple(COLONNES_FACULTATIVES)


def nombre(valeur) -> str | None:
    """Nombre au format français d'Excel : 140.28 → « 140,28 » ; entier inchangé ; None → vide."""
    if valeur is None or isinstance(valeur, bool):
        return None
    if isinstance(valeur, float):
        texte = repr(round(valeur, 6))
        if texte.endswith(".0"):
            texte = texte[:-2]
        return texte.replace(".", ",")
    return str(valeur)


def lire_nombre(texte: str):
    """Inverse de `nombre` (tests, lecteurs) : « 140,28 » → 140.28 ; vide → None."""
    if texte == "":
        return None
    t = texte.replace(",", ".")
    try:
        return int(t)
    except ValueError:
        try:
            return float(t)
        except ValueError:
            return texte


def _get(d: dict | None, *cles):
    for c in cles:
        if not isinstance(d, dict):
            return None
        d = d.get(c)
    return d


def lignes(m: chemins.Moteur) -> dict[str, list[list]]:
    faits = _faits.par_id(io.lire_json(m.faits)) if m.faits.is_file() else {}
    puissance, finances = [], []
    fiches = [io.lire_json(p) for p in m.etats.glob("*.json")] if m.etats.is_dir() else []
    for fiche in sorted(fiches, key=lambda x: x["id"]):
        f = faits.get(fiche["id"], {})
        p = _get(fiche, "synthese", "puissance") or {}
        puissance.append([fiche["id"], fiche["nom"], _get(fiche, "identite", "population", "totale"),
                          _get(f, "forces", "puissanceMilitaire"), _get(fiche, "finances", "recettes"),
                          f.get("industrie"), p.get("indice"), p.get("rang"), p.get("categorie")])
        fin = fiche.get("finances") or {}
        armee = next((d.get("part") for d in fin.get("depenses", []) if d.get("poste") == "armee"), None)
        finances.append([fiche["id"], fiche["nom"], fin.get("recettes"), fin.get("rangRecettes"), fin.get("solde"),
                         fin.get("rangSolde"), fin.get("corruptionPct"), fin.get("taxeVentes"), fin.get("capitation"),
                         armee])
    return {"puissance.csv": puissance, "finances.csv": finances}


def _fiches(m: chemins.Moteur) -> list[dict]:
    return sorted((io.lire_json(p) for p in m.etats.glob("*.json")), key=lambda f: f["id"]) if m.etats.is_dir() else []


def matrices(m: chemins.Moteur) -> dict[str, tuple[list[str], list[list]]]:
    """relations.csv et attitudes.csv depuis les fiches. Diagonale vide ; paire sans valeur : cellule vide."""
    fiches = _fiches(m)
    noms = [f["nom"] for f in fiches]
    sortie = {}
    for nom_fichier, cle in MATRICES.items():
        rangees = []
        for f in fiches:
            valeurs = {r["etat"]: r.get(cle) for r in (f.get("diplomatie") or {}).get("relations", [])}
            rangees.append([f["nom"], *[("" if g["id"] == f["id"] else valeurs.get(g["id"]) or "") for g in fiches]])
        sortie[nom_fichier] = ([EN_TETE_MATRICE, *noms], rangees)
    return sortie


def lignes_facultatives(m: chemins.Moteur) -> dict[str, list[list]]:
    """partis.csv et mouvements.csv : une ligne par parti, par mouvement ; fichier absent si aucune fiche n'a la section.
    Poids d'un parti = somme des poids de ses groupes (calculée, jamais saisie) ; niveau écrit, sinon déduit."""
    from . import regles as _regles
    regles = _regles.charger()
    partis, mouvements = [], []
    a_partis = a_mouvements = False
    for fiche in _fiches(m):
        scene = (fiche.get("scene") or {}).get("groupes") or []
        if isinstance(fiche.get("partis"), dict):
            a_partis = True
            mode = fiche["partis"].get("modePartis")
            for p in fiche["partis"].get("partis", []):
                poids = _regles.poids_parti(p, scene)
                partis.append([fiche["id"], fiche["nom"], p.get("id"), p.get("nom"), p.get("forme"), mode,
                               ", ".join(p.get("groupes", [])), poids, p.get("niveau") or _regles.niveau_du_poids(poids, regles),
                               p.get("position"), p.get("chef")])
        if isinstance(fiche.get("mouvements"), dict):
            a_mouvements = True
            for x in fiche["mouvements"].get("mouvements", []):
                mouvements.append([fiche["id"], fiche["nom"], x.get("id"), x.get("nom"), x.get("type"), x.get("categorie"),
                                   x.get("soutien"), x.get("radicalisme"), x.get("tendance"), x.get("position"),
                                   x.get("chef"), ", ".join(pr.get("groupe", "") for pr in x.get("pressions", []) or [])])
    sortie = {}
    if a_partis:
        sortie["partis.csv"] = partis
    if a_mouvements:
        sortie["mouvements.csv"] = mouvements
    return sortie


def attendus(m: chemins.Moteur) -> dict[Path, bytes]:
    """Contenu exact de chaque CSV généré, par chemin (tableaux/ et, s'il existe, l'ancien emplacement banque/)."""
    sortie: dict[Path, bytes] = {}
    for nom, rangees in lignes(m).items():
        cellules = [[r[0], r[1], *[nombre(v) if not isinstance(v, str) else v for v in r[2:]]] for r in rangees]
        sortie[m.tableaux / nom] = io.contenu_csv(nom, COLONNES[nom], cellules)
    for nom, rangees in lignes_facultatives(m).items():
        cellules = [[nombre(v) if isinstance(v, (int, float)) and not isinstance(v, bool)
                     else ("" if v is None else " ".join(str(v).replace(";", ",").split())) for v in r] for r in rangees]
        sortie[m.tableaux / nom] = io.contenu_csv(nom, COLONNES_FACULTATIVES[nom], cellules)
    for nom, (en_tete, rangees) in matrices(m).items():
        sortie[m.tableaux / nom] = io.contenu_csv(nom, en_tete, rangees)
        if _ancien_emplacement(m) and (m.banque / nom).is_file():
            sortie[m.banque / nom] = sortie[m.tableaux / nom]
    return sortie


def _ancien_emplacement(m: chemins.Moteur) -> bool:
    """Matrices générées dans banque/ par gmworlds < 0.9.0 (banque d'origine moteur, pas une banque de Florian)."""
    if not m.index.is_file():
        return False
    return ((io.lire_json(m.index).get("banque") or {}).get("origine")) == "moteur"


def ecrire(m: chemins.Moteur) -> list[Path]:
    """Régénère tous les CSV générés ; un fichier déjà identique n'est pas réécrit."""
    ecrits = []
    for chemin, contenu in attendus(m).items():
        if not (chemin.is_file() and chemin.read_bytes() == contenu):
            io._ecrire_atomique(chemin, contenu)
        ecrits.append(chemin)
    return ecrits


def ecarts(m: chemins.Moteur) -> list[str]:
    """CSV générés absents ou différents des fiches (chemins relatifs au dossier moteur/). Vide = à jour."""
    if not m.etats.is_dir() or not any(m.etats.glob("*.json")):
        return []
    return [chemin.relative_to(m.dossier).as_posix() for chemin, contenu in attendus(m).items()
            if not (chemin.is_file() and chemin.read_bytes() == contenu)]


def regenerer(m: chemins.Moteur) -> str | None:
    """Appelé après chaque écriture de fiche ou de faits. Renvoie un avertissement si l'écriture échoue
    (fichier ouvert dans Excel…), sans annuler l'écriture de la fiche : V15 le signalera."""
    try:
        ecrire(m)
    except (io.ErreurEcriture, OSError) as e:
        return f"tableaux CSV non régénérés ({e}) : fermer le fichier puis lancer gmw_tableaux.py."
    return None
