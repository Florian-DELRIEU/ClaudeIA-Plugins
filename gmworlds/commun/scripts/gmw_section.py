#!/usr/bin/env python3
"""Écrit les sections d'un domaine dans la fiche d'un État, après validation (étape 9).

Usage :
    python gmw_section.py MOTEUR ETAT DOMAINE --squelette           base tirée de la carte, à compléter
    python gmw_section.py MOTEUR ETAT DOMAINE --entree decision.json écrit les sections du domaine
    python gmw_section.py MOTEUR ETAT DOMAINE --entree x.json --essai montre le résultat, n'écrit rien
    python gmw_section.py MOTEUR ETAT DOMAINE --reperes             repères de richesse (groupes, atouts…)

MOTEUR : dossier moteur/ (faits.json obligatoire : lancer d'abord gmw_faits.py ; profil.json conseillé).
ETAT : numéro FMG ou nom de l'État. DOMAINE : id de domaines.json (politique, economie, societe,
culture, militaire, diplomatie, scene, partis, personnages, synthese) ou d'une extension du monde.
Entrée : objet JSON dont les clés sont les sections du domaine (ex. {"identite": {…}, "politique": {…}}).

Ce que fait le script, dans l'ordre :
1. complète chaque section avec les chiffres de la carte (la carte gagne toujours) et `meta` ;
2. applique moteur/corrections.json (les corrections de Florian gagnent), puis écrit les valeurs
   calculées : niveau de chaque groupe, poids et niveau de chaque parti (format 1.3) ;
3. valide la fiche (schéma etat), l'écrit, la contrôle avec le vérificateur (V01 à V27) ;
   en cas d'erreur, la fiche précédente est remise et le code de sortie vaut 1 ;
4. affiche les avertissements et, si une correction a changé un champ, les domaines à refaire ;
5. hors création (index.json en actualisation ou recalcul) : une section Structure déjà écrite ne
   change pas, l'écart va dans propositions.md ; la scène n'accepte que des glissements limités ;
6. retire (État, domaine) de la liste des travaux restants de index.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_ICI = Path(__file__).resolve().parent
for _chemin in (_ICI, _ICI.parent / "lib"):   # skill livré : scripts/gmw ; dépôt : commun/lib/gmw
    if (_chemin / "gmw").is_dir():
        sys.path.insert(0, str(_chemin))
        break

from gmw import chemins, corrections, dependances, faits as _faits, io, moteur, schema, sections, tableaux, verif  # noqa: E402
from gmw import regles as _regles  # noqa: E402

FORMAT_ETAT = "gmworlds-etat/1.5"


class Erreur(Exception):
    pass


def trouver_etat(faits: dict, etat: str) -> dict:
    par_id = _faits.par_id(faits)
    if str(etat).isdigit():
        f = par_id.get(int(etat))
    else:
        cible = chemins.slug(etat)
        f = next((e for e in par_id.values() if chemins.slug(e.get("nom", "")) == cible), None)
    if f is None:
        raise Erreur(f"État « {etat} » absent de faits.json (numéro FMG ou nom exact).")
    return f


def trouver_domaine(domaine: str, dossier: Path) -> dict:
    domaines = dependances.charger(dossier)
    d = next((d for d in domaines if d["id"] == domaine), None)
    if d is None:                                     # nom de section donné à la place du domaine
        d = next((d for d in domaines if domaine in d.get("sections", [])), None)
    if d is None:
        raise Erreur(f"domaine « {domaine} » inconnu (domaines.json et moteur/extensions/) : "
                     + ", ".join(x["id"] for x in domaines) + ".")
    return d


def generation_courante(m: chemins.Moteur, fiche: dict | None) -> int:
    if m.index.is_file():
        try:
            return int(io.lire_json(m.index).get("generation", 1))
        except (ValueError, TypeError):
            pass
    return int((fiche or {}).get("generation", 1))


def preparer(m: chemins.Moteur, etat: str, domaine: str, entree: dict | None) -> tuple:
    if not m.faits.is_file():
        raise Erreur(f"{m.faits} introuvable : lancer d'abord gmw_faits.py CARTE.")
    faits = io.lire_json(m.faits)
    f = trouver_etat(faits, etat)
    d = trouver_domaine(domaine, m.dossier)
    chemin_existant = m.trouver_etat(f["id"])
    ancienne = io.lire_json(chemin_existant) if chemin_existant else None
    generation = generation_courante(m, ancienne)
    economie = bool(faits.get("economieCalculee"))
    banque = {"diplomatie": (m.banque / "relations.csv").is_file(), "personnages": (m.banque / "personnages.md").is_file()}
    return faits, f, d, chemin_existant, ancienne, generation, economie, banque


def squelette(m: chemins.Moteur, etat: str, domaine: str) -> dict:
    _, f, d, _, _, _, economie, _ = preparer(m, etat, domaine, None)
    return {s: sections.squelette(s, f, economie) for s in d.get("sections", [])}


def reperes(m: chemins.Moteur, etat: str) -> dict:
    """Repères de richesse de l'État (regles.json › richesse, ajustés par le profil résolu)."""
    if not m.faits.is_file():
        raise Erreur(f"{m.faits} introuvable : lancer d'abord gmw_faits.py CARTE.")
    f = trouver_etat(io.lire_json(m.faits), etat)
    cat = verif.charger_catalogue(m.dossier)
    regles = _regles.charger({"regles": cat.regles})
    sortie = {"etat": f["id"], "nom": f.get("nom"), "population": (f.get("population") or {}).get("totale"),
              **_regles.richesse((f.get("population") or {}).get("totale"), regles)}
    chemin = m.trouver_etat(f["id"])
    fiche = io.lire_json(chemin) if chemin else {}
    resolu = cat.resolu
    regime = next((r for r in resolu.get("regimes", []) or [] if isinstance(r, dict)
                   and r.get("id") == (fiche.get("politique") or {}).get("regimeId")), None)
    if regime and regime.get("partis"):                    # aide au domaine partis (lecture de la fiche et du profil)
        sortie["partis"] = {"regime": regime.get("id"), **regime["partis"],
                            "formes": (resolu.get("partis") or {}).get("formes"),
                            "regroupement": (resolu.get("partis") or {}).get("regroupement")}
    scene = (fiche.get("scene") or {}).get("groupes")
    if scene:
        sortie["groupes"] = [{k: g.get(k) for k in ("id", "nom", "poids", "niveau", "position", "approbation") if g.get(k) is not None}
                             for g in scene]
    if resolu.get("mouvements"):
        seuils = (regles.get("mouvements") or {}).get("seuils", {})
        sortie["typesDeMouvement"] = [{"id": t.get("id"), "nom": t.get("nom"), "categorie": t.get("categorie"),
                                       "groupeAssocie": t.get("groupeAssocie"), **(seuils.get(t.get("categorie")) or {})}
                                      for t in resolu["mouvements"] if isinstance(t, dict)]
    return sortie


def ecrire(m: chemins.Moteur, etat: str, domaine: str, entree: dict, essai: bool = False) -> dict:
    """Rend un compte rendu {fichier, fiche, avertissements, changes, a_refaire, erreurs}."""
    faits, f, d, chemin_existant, ancienne, generation, economie, banque = preparer(m, etat, domaine, entree)
    if not isinstance(entree, dict) or not entree:
        raise Erreur("l'entrée doit être un objet JSON dont les clés sont les sections du domaine.")
    inconnues = [s for s in entree if s not in d.get("sections", [])]
    if inconnues:
        raise Erreur(f"sections {', '.join(inconnues)} hors du domaine « {d['id']} » "
                     f"(il écrit : {', '.join(d.get('sections', []))}).")

    fiche = dict(ancienne) if ancienne else {"format": FORMAT_ETAT, "id": f["id"], "nom": f["nom"]}
    fiche["format"] = FORMAT_ETAT
    fiche["nom"] = f["nom"]
    fiche["generation"] = generation
    avertissements: list[str] = []
    for section, contenu in entree.items():
        fiche[section], avs = sections.completer(section, contenu, f, generation, economie,
                                                    banque.get(section, False))
        avertissements += [f"{section} : {a}" for a in avs]
        if section == "forces" and isinstance(contenu, dict):      # jamais de perte silencieuse (1.5)
            for cle in ("adaptations", "aSurveiller"):
                if cle not in contenu and ((ancienne or {}).get("forces") or {}).get(cle):
                    fiche[section][cle] = ancienne["forces"][cle]
                    avertissements.append(f"forces.{cle} gardé de la fiche précédente : vérifier que la cause existe "
                                          "encore (liste vide pour le retirer).")

    # hors création : Structure inchangée (écart → propositions.md), Dynamique par glissements limités
    propositions: list[str] = []
    if not essai:
        fiche, propositions = moteur.garder_structure(m, fiche, ancienne, list(entree))
    corr = io.lire_json(m.corrections) if m.corrections.is_file() else None
    fiche, changes, avs = corrections.appliquer(fiche, corr, ancienne)
    avertissements += avs
    # valeurs calculées (niveaux, poids des partis) : écrites par le script, jamais recalculées par les lecteurs (1.3)
    regles = _regles.charger({"regles": verif.charger_catalogue(m.dossier).regles})
    _regles.deduire_valeurs(fiche, regles)
    # ordre des clés : celui du contrat
    ordre = ["format", "id", "nom", "generation"] + [s for dom in dependances.charger(m.dossier) for s in dom.get("sections", [])]
    fiche = {k: fiche[k] for k in ordre if k in fiche} | {k: v for k, v in fiche.items() if k not in ordre}

    r = schema.valider(fiche, f"{f['id']}-{chemins.slug(f['nom'])}.json", "etat")
    compte = {"fichier": None, "fiche": fiche, "avertissements": avertissements + list(r.avertissements),
              "changes": changes, "a_refaire": [], "erreurs": list(r.erreurs), "propositions": propositions}
    for champ in changes:
        for x in dependances.a_refaire(champ, dependances.charger(m.dossier)):
            if x["id"] not in compte["a_refaire"]:
                compte["a_refaire"].append(x["id"])
    if r.erreurs or essai:
        return compte

    cible = m.etat(f["id"], f["nom"])
    avant = chemin_existant.read_bytes() if chemin_existant else None
    io.ecrire_json(cible, fiche)
    if chemin_existant and chemin_existant != cible:
        chemin_existant.unlink()                       # l'État a changé de nom : la fiche suit
    rapport = verif.verifier(m.dossier)
    rel = f"etats/{cible.name}"
    erreurs = [c.texte() for c in rapport.erreurs if c.fichier == rel]
    compte["avertissements"] += [c.texte() for c in rapport.avertissements if c.fichier == rel
                                and not (c.regle == "V13" and avant is None)]     # fiche neuve : l'index suit juste après
    if erreurs:                                        # remettre l'état d'avant
        cible.unlink()
        if avant is not None:
            chemin_existant.write_bytes(avant)
        compte["erreurs"] = erreurs
        return compte
    compte["fichier"] = str(cible)
    moteur.noter_fait(m, f["id"], d["id"])            # avancement dans index.json (reprise après coupure)
    probleme = tableaux.regenerer(m)                  # tableaux/*.csv suivent la fiche (jamais de CSV obsolète)
    if probleme:
        compte["avertissements"].append(probleme)
    return compte


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("moteur", help="dossier moteur/")
    parser.add_argument("etat", help="numéro FMG ou nom de l'État")
    parser.add_argument("domaine", help="domaine (domaines.json) ou section")
    groupe = parser.add_mutually_exclusive_group(required=True)
    groupe.add_argument("--entree", help="fichier JSON de la décision (sections du domaine)")
    groupe.add_argument("--squelette", action="store_true", help="affiche la base tirée de la carte")
    groupe.add_argument("--reperes", action="store_true", help="repères de richesse de l'État (taille, profil)")
    parser.add_argument("--essai", action="store_true", help="montre la fiche sans l'écrire")
    args = parser.parse_args(argv)
    m = chemins.Moteur(args.moteur)
    try:
        if args.squelette:
            print(io.texte_json(squelette(m, args.etat, args.domaine)), end="")
            return 0
        if args.reperes:
            print(io.texte_json(reperes(m, args.etat)), end="")
            return 0
        entree = io.lire_json(args.entree)
        compte = ecrire(m, args.etat, args.domaine, entree, args.essai)
    except (Erreur, ValueError, OSError) as e:
        print(f"ERREUR : {e}")
        return 1
    for a in compte["avertissements"]:
        print(f"Avertissement : {a}")
    for e in compte["erreurs"]:
        print(f"ERREUR : {e}")
    if compte["erreurs"]:
        print("Rien n'est écrit : corriger la décision et relancer.")
        return 1
    if args.essai:
        print(io.texte_json(compte["fiche"]), end="")
        return 0
    for p in compte["propositions"]:
        print(f"Proposition : {p}")
    print(f"{compte['fichier']} : sections {', '.join(entree)} écrites (génération {compte['fiche']['generation']}).")
    if compte["changes"]:
        print("Corrections appliquées : " + ", ".join(compte["changes"]))
        if compte["a_refaire"]:
            print("Domaines à refaire : " + ", ".join(compte["a_refaire"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
