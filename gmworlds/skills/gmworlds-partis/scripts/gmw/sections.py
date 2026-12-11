"""Sections d'une fiche d'État : chiffres de la carte, provenance, assemblage (étape 9).

Les skills de domaine décident (jugement) ; ce module remplit tout ce qui vient de la carte
(`moteur/faits.json`) pour que Claude ne recopie jamais un chiffre à la main :

- `squelette(section, f)` : base d'une section, uniquement les champs tirés de la carte ;
- `completer(section, contenu, f)` : fusionne la décision de Claude et la carte. La carte gagne
  toujours sur un chiffre (avertissement si Claude en avait mis un autre) ; un chiffre que la carte
  ne donne pas est retiré (V04) ;
- `meta` par défaut : provenance habituelle de la section (format-moteur.md, §4).

Aucune liste de régimes, lois ou groupes ici (D17) : seulement la forme du contrat.
"""
from __future__ import annotations

import copy
from collections import Counter

#: Provenance habituelle de chaque section (format-moteur.md, §4). Section inconnue : jugement.
SOURCES = {
    "identite": ["carte", "jugement"],
    "politique": "jugement",
    "scene": "jugement",
    "partis": "jugement",
    "mouvements": "jugement",
    "societe": ["carte", "jugement"],
    "economie": "jugement",
    "finances": ["carte", "regle"],
    "culture": "jugement",
    "militaire": "jugement",
    "forces": ["carte", "regle"],
    "diplomatie": ["carte", "jugement"],
    "personnages": "jugement",
    "synthese": ["regle", "jugement"],
    "evenements": "lore",
}

#: Statuts FMG sans relation à décrire (la fiche peut quand même les citer).
STATUTS_NEUTRES = {"Neutral", "Unknown", "x"}


def _choisir(d: dict | None, *cles) -> dict:
    return {k: copy.deepcopy(d[k]) for k in cles if isinstance(d, dict) and d.get(k) is not None}


def _dominante(liste: list | None) -> dict | None:
    if not liste:
        return None
    premiere = liste[0]
    if premiere.get("classe") not in ("unanime", "dominante", "relative"):
        return None
    return _choisir(premiere, "id", "nom", "part")


def _taux_courant(commerce: list) -> float | None:
    taux = [c["taux"] for c in commerce if isinstance(c.get("taux"), (int, float))]
    return Counter(taux).most_common(1)[0][0] if taux else None


def mesures_commerciales(f: dict) -> dict[int, str]:
    """Mesure commerciale envers chaque État, tirée des droits de douane de la carte.

    `embargo` → « Embargo » ; taux au-dessus du taux le plus courant de l'État → « Droits majorés (20 %) ».
    """
    commerce = (f.get("finances") or {}).get("commerce") or []
    courant = _taux_courant(commerce)
    mesures = {}
    for c in commerce:
        taux = c.get("taux")
        if taux == "embargo":
            mesures[c["etat"]] = "Embargo"
        elif isinstance(taux, (int, float)) and courant is not None and taux > courant:
            mesures[c["etat"]] = f"Droits majorés ({taux:.0%})".replace("%", " %")
    return mesures


def squelette(section: str, f: dict, economie_calculee: bool = True) -> dict:
    """Champs d'une section tirés de la carte (faits d'un État). Section de pur jugement : {}."""
    if section == "identite":
        base = _choisir(f, "nom", "nomComplet", "forme", "capitale", "population", "villes")
        for cle, liste in (("cultureDominante", "cultures"), ("religionDominante", "religions")):
            dom = _dominante(f.get(liste))
            if dom:
                base[cle] = dom
        return base
    if section == "finances":
        if not economie_calculee or not f.get("finances"):
            return {}
        fin = f["finances"]
        base = _choisir(fin, "recettes", "rangRecettes", "solde", "rangSolde", "corruptionPct", "detourne",
                        "taxeVentes", "capitation")
        if fin.get("depenses"):
            base["depenses"] = [_choisir(d, "poste", "montant", "part") for d in fin["depenses"]]
        return base
    if section == "forces":
        return _choisir(f.get("forces"), "effectif", "partPopulation", "rang", "regiments", "formationsNavales",
                        "partDepenses")
    if section == "societe":
        return {liste: [_choisir(c, "id", "nom", "part") for c in f.get(liste, []) if c.get("classe") != "trace"]
                for liste in ("cultures", "religions") if f.get(liste)}
    if section == "diplomatie":
        mesures = mesures_commerciales(f)
        relations = []
        for d in f.get("diplomatie", []):
            if d.get("statutFMG") in STATUTS_NEUTRES and d.get("etat") not in mesures:
                continue
            r = {"etat": d["etat"], "nom": d.get("nom"), "statutFMG": d.get("statutFMG")}
            if d["etat"] in mesures:
                r["mesureCommerciale"] = mesures[d["etat"]]
            relations.append({k: v for k, v in r.items() if v is not None})
        return {"relations": relations}
    if section == "synthese":
        base = {}
        p = f.get("puissance") or {}
        if p:
            base["puissance"] = {k: v for k, v in (("categorie", p.get("categorie")), ("rang", p.get("rang")),
                                                   ("sur", p.get("sur")), ("indice", p.get("indice")))
                                 if v is not None}
        if f.get("statut"):
            base["statut"] = f["statut"]
        return base
    return {}


def _fusion_liste(decision: list, carte: list, cle: str, avertir, nom_liste: str) -> list:
    """Éléments de Claude complétés par la carte (même `cle`) ; les éléments sans équivalent restent."""
    par_cle = {c.get(cle): c for c in carte}
    resultat = []
    for e in decision:
        e = copy.deepcopy(e)
        ref = par_cle.get(e.get(cle))
        if ref is None and cle == "id" and e.get("nom"):
            ref = next((c for c in carte if str(c.get("nom", "")).casefold() == str(e["nom"]).casefold()), None)
        if ref is not None:
            for k, v in ref.items():
                if k in e and e[k] != v and k not in ("nom", "mesureCommerciale"):
                    avertir(f"{nom_liste} « {e.get('nom', e.get(cle))} » : {k} = {e[k]!r} remplacé par la carte ({v!r}).")
                if k == "mesureCommerciale" and k in e:
                    continue                         # le jugement peut préciser la mesure
                e[k] = v
            e = {cle: e.get(cle), **{k: e[k] for k in ref if k in e}, **e}   # ordre : clé, carte, décision
        resultat.append(e)
    return resultat


def _fusion(decision: dict, carte: dict, chemin: str, avertir) -> dict:
    resultat = copy.deepcopy(decision)
    for k, v in carte.items():
        if isinstance(v, dict) and isinstance(resultat.get(k), dict):
            resultat[k] = _fusion(resultat[k], v, f"{chemin}.{k}", avertir)
        elif k in resultat and resultat[k] != v and not isinstance(v, list):
            avertir(f"{chemin}.{k} = {resultat[k]!r} remplacé par la carte ({v!r}).")
            resultat[k] = copy.deepcopy(v)
        elif k not in resultat or not isinstance(v, list):
            resultat[k] = copy.deepcopy(v)
    return {**{k: resultat[k] for k in carte if k in resultat}, **resultat}   # chiffres de la carte d'abord


#: Chiffres qu'une décision ne peut pas apporter si la carte ne les donne pas (V04).
CHIFFRES_CARTE = {
    "finances": ("recettes", "rangRecettes", "solde", "rangSolde", "corruptionPct", "detourne", "taxeVentes",
                 "capitation", "depenses"),
    "forces": ("effectif", "partPopulation", "rang", "regiments", "formationsNavales", "partDepenses"),
}


def completer(section: str, contenu: dict, f: dict | None, generation: int = 1,
              economie_calculee: bool = True, banque: bool = False) -> tuple[dict, list[str]]:
    """Décision de Claude + chiffres de la carte + `meta`. Rend (section, avertissements)."""
    avertissements: list[str] = []
    avertir = avertissements.append
    resultat = copy.deepcopy(contenu) if isinstance(contenu, dict) else {}
    if f is not None:
        carte = squelette(section, f, economie_calculee)
        if section == "societe":
            for liste in ("cultures", "religions"):
                if liste in resultat:
                    resultat[liste] = _fusion_liste(resultat[liste], carte.get(liste, []), "id", avertir, liste)
                    vus = {c.get("id") for c in resultat[liste]}
                    for c in carte.get(liste, []):
                        if c["id"] not in vus:
                            avertir(f"{liste} : « {c['nom']} » ({c['part']:.0%} du territoire) n'a pas de statut "
                                    "dans la décision : à ajouter (V10).")
        elif section == "diplomatie":
            if "relations" in resultat:
                resultat["relations"] = _fusion_liste(resultat["relations"], carte["relations"], "etat", avertir,
                                                      "relation")
                vus = {r.get("etat") for r in resultat["relations"]}
                manquants = [r["nom"] for r in carte["relations"] if r["etat"] not in vus]
                if manquants:
                    avertir("relations de la carte absentes de la décision : " + ", ".join(manquants) + ".")
            else:
                resultat["relations"] = carte["relations"]
        elif section == "finances":
            depenses = carte.pop("depenses", None)
            resultat = _fusion(resultat, carte, section, avertir)
            if depenses is not None:
                resultat["depenses"] = depenses       # toujours celles de la carte, triées
            if not economie_calculee:
                for k in CHIFFRES_CARTE["finances"]:
                    if resultat.pop(k, None) is not None:
                        avertir(f"finances.{k} retiré : l'économie de la carte n'est pas calculée (V04).")
        else:
            resultat = _fusion(resultat, carte, section, avertir)
        if section == "forces":
            for k in CHIFFRES_CARTE["forces"]:
                if k not in carte and resultat.pop(k, None) is not None:
                    avertir(f"forces.{k} retiré : la carte ne donne pas ce chiffre (V04).")
    meta = resultat.get("meta") if isinstance(resultat.get("meta"), dict) else {}
    source = meta.get("source") or SOURCES.get(section, "jugement")
    if section == "diplomatie" and banque and "meta" not in contenu:
        source = ["carte", "banque"]
    if section == "personnages" and banque and "meta" not in contenu:
        source = "banque"
    meta = {"source": source, "generation": generation, **({"note": meta["note"]} if meta.get("note") else {})}
    resultat = {"meta": meta, **{k: v for k, v in resultat.items() if k != "meta"}}
    return resultat, avertissements
