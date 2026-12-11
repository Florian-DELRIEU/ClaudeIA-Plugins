"""Faits calculés depuis la carte : `moteur/faits.json` (`gmworlds-faits/1.0`).

Tout vient de la carte (D5), lue en lecture seule (D2) ; les seuils viennent de `regles.json`.
Chaque champ lu dans la carte est contrôlé (présence et type) : la carte de test est en FMG 1.161,
plus récente que la bibliothèque (1.159), et le sens d'un champ a pu changer. Un champ manquant
ou d'un type inattendu donne un avertissement, une fois par génération, et le chiffre reste absent.

Un chiffre absent reste absent : si l'économie n'est pas calculée, `finances` est omis et les
recettes ne comptent pas dans l'indice de puissance (avertissement, renvoi à Tools → Regenerate).
"""
from __future__ import annotations

import datetime as _dt
from pathlib import Path

from . import chemins, regles as _regles

chemins.amorcer()

from fmg import analysis, economy, entities, military  # noqa: E402

FORMAT = "gmworlds-faits/1.0"

#: Postes de dépense de FMG → clé du contrat (anglais de FMG → français du moteur).
POSTES = {"military": "armee", "court": "cour", "administration": "administration", "infrastructure": "infrastructures"}

#: Statuts diplomatiques de FMG à ignorer (soi-même).
SOI = {"x"}


class _Lecteur:
    """Lit un champ d'un objet de la carte en vérifiant son type ; note un avertissement sinon."""

    def __init__(self) -> None:
        self.avertissements: list[str] = []
        self._vus: set[str] = set()

    def lire(self, objet: dict, cle: str, types: tuple, ou: str, defaut=None, obligatoire: bool = True):
        if not isinstance(objet, dict) or cle not in objet or objet[cle] is None:
            if obligatoire:
                self._avertir(f"{ou}.{cle}", f"champ « {cle} » absent ({ou}) : chiffre laissé absent.")
            return defaut
        valeur = objet[cle]
        if isinstance(valeur, bool) and bool not in types:
            ok = False
        else:
            ok = isinstance(valeur, types)
        if not ok:
            self._avertir(f"{ou}.{cle}", f"champ « {cle} » de type inattendu ({type(valeur).__name__}) dans {ou} : "
                                         "ignoré (le format de FMG a pu changer).")
            return defaut
        return valeur

    def _avertir(self, cle: str, message: str) -> None:
        # une fois par génération et par champ (pas 23 fois le même message)
        generique = cle.split(".", 1)[-1]
        if generique not in self._vus:
            self._vus.add(generique)
            self.avertissements.append(message)


NOMBRE = (int, float)


def _arrondi(valeur, chiffres: int = 2):
    return None if valeur is None else round(float(valeur), chiffres)


def _parts(m, etat: dict, bloc: str, collection: list, regles: dict) -> list[dict]:
    """Toutes les cultures (ou religions) du territoire, part de cellules décroissante, avec leur classe."""
    comptes = entities.cell_owner_counts(m, bloc, within_state=etat["i"])
    total = sum(comptes.values())
    if not total:
        return []
    resultat = []
    for rang, (ident, nombre) in enumerate(sorted(comptes.items(), key=lambda kv: (-kv[1], kv[0]))):
        objet = collection[ident] if 0 <= ident < len(collection) and isinstance(collection[ident], dict) else {}
        part = nombre / total
        resultat.append({
            "id": ident,
            "nom": objet.get("name") or f"#{ident}",
            "part": round(part, 4),
            "cellules": nombre,
            "classe": _regles.classe_part(part, rang == 0, regles),
        })
    return resultat


def _commerce(lecteur: _Lecteur, eco: dict, ids: list[int], ou: str) -> tuple[list[dict], list[dict]]:
    """Mesures commerciales décrétées : taux effectif sur tous les biens pour chaque autre État
    (`embargo` ou une fraction), puis embargos ou droits sur des biens précis."""
    tarifs = lecteur.lire(eco, "tariffs", (list,), ou, defaut=[], obligatoire=False)
    taux: dict[int, float | str] = {}
    par_bien: list[dict] = []
    for tarif in tarifs:
        if not isinstance(tarif, dict):
            continue
        cibles = tarif.get("states")
        biens = tarif.get("goods")
        valeur = tarif.get("rate")
        if biens != "all":
            par_bien.append({"etats": cibles, "biens": biens, "taux": valeur})
            continue
        for ident in ids:
            if cibles == "all" or (isinstance(cibles, list) and ident in cibles):
                taux[ident] = valeur
    return [{"etat": i, "taux": t} for i, t in sorted(taux.items())], par_bien


def calculer(carte, regles: dict | None = None, plugin: str | None = None) -> dict:
    """Faits de tous les États d'une carte chargée (`gmw.io.Carte`)."""
    regles = regles or _regles.charger()
    m = carte.fmg
    lecteur = _Lecteur()
    calculee = economy.is_computed(m)
    avertissements = list(carte.avertissements)
    if not calculee:
        avertissements.append("Économie non calculée dans cette carte : finances absentes (pas à zéro) ; "
                              "dans FMG, Tools → Regenerate → Economy, puis enregistrer la carte.")

    etats = entities.states(m)
    ids = [e["i"] for e in etats]
    noms = {e["i"]: e.get("name") or f"#{e['i']}" for e in etats}
    puissances = military.unit_powers(m)
    industrie = analysis.industry_index(m)
    guerres = analysis.current_wars(m)
    en_guerre: dict[int, list[int]] = {}
    for a, b in guerres:
        en_guerre.setdefault(a, []).append(b)
        en_guerre.setdefault(b, []).append(a)
    cultures = m.get("cultures")
    religions = m.get("religions")
    ports = analysis.ports_by_state(m)
    villes = entities.burgs_by_state(m)

    fiches: dict[int, dict] = {}
    for etat in etats:
        i = etat["i"]
        ou = f"states[{i}]"
        lire = lecteur.lire
        nom = lire(etat, "name", (str,), ou, defaut=f"#{i}")
        population = entities.state_inhabitants(m, etat)
        echelle = entities.population_scale(m)
        urbaine = lire(etat, "urban", NOMBRE, ou, defaut=0)
        rurale = lire(etat, "rural", NOMBRE, ou, defaut=0)
        capitale = entities.capital_of(m, etat)
        f: dict = {
            "id": i,
            "nom": nom,
            "nomComplet": lire(etat, "fullName", (str,), ou, obligatoire=False) or entities.state_full_name(etat),
            "forme": lire(etat, "formName", (str,), ou, obligatoire=False),
            "formeFMG": lire(etat, "form", (str,), ou, obligatoire=False),
            "typeFMG": lire(etat, "type", (str,), ou, obligatoire=False),
            "capitale": {"id": capitale["i"], "nom": capitale.get("name")} if capitale else None,
            "population": {
                "totale": population,
                "urbaine": round(urbaine * echelle * entities.urbanization_rate(m)),
                "rurale": round(rurale * echelle),
            },
            "villes": len(villes.get(i, [])),
            "ports": len(ports.get(i, [])),
            "provinces": len(analysis.state_provinces(m, etat)),
            "cultures": _parts(m, etat, "cell_culture", cultures, regles),
            "religions": _parts(m, etat, "cell_religion", religions, regles),
            "biomes": analysis.dominant_biomes(m, etat),
            "industrie": round(industrie.get(i, 0), 4),
            "agressivite": analysis.aggression_of(etat),
            "stabiliteEstimee": analysis.stability_of(etat, i in en_guerre),
            "guerres": sorted(en_guerre.get(i, [])),
            "statut": "en-guerre" if i in en_guerre else "en-paix",
        }
        f = {k: v for k, v in f.items() if v is not None}

        # Forces (carte) ---------------------------------------------------------------------
        regiments = lire(etat, "military", (list,), ou, defaut=[], obligatoire=False)
        effectif = military.state_troops(m, etat)
        navales = sum(1 for r in regiments if isinstance(r, dict) and r.get("n"))
        f["forces"] = {
            "effectif": effectif,
            "partPopulation": round(effectif / population, 4) if population else 0,
            "puissanceMilitaire": round(military.state_power(m, etat, puissances)),
            "regiments": len(regiments),
            "formationsNavales": navales,
            "alerte": lire(etat, "alert", NOMBRE, ou, obligatoire=False),
        }

        # Finances (carte, si l'économie est calculée) ---------------------------------------
        eco = lire(etat, "economy", (dict,), ou, defaut={}, obligatoire=calculee)
        if calculee and eco:
            oe = f"{ou}.economy"
            recettes = lire(eco, "collected", NOMBRE, oe)
            solde = lire(eco, "treasury", NOMBRE, oe)
            depense = lire(eco, "spent", (dict,), oe, defaut={})
            budget = lire(eco, "budget", (dict,), oe, defaut={})
            postes = [(POSTES.get(k, k), float(v)) for k, v in depense.items() if isinstance(v, NOMBRE)]
            total = sum(v for _, v in postes)
            finances = {
                "recettes": _arrondi(recettes),
                "solde": _arrondi(solde),
                "corruptionPct": lire(budget, "corruption", NOMBRE, f"{oe}.budget", obligatoire=False),
                "detourne": _arrondi(lire(eco, "pocketed", NOMBRE, oe, obligatoire=False)),
                "taxeVentes": lire(eco, "salesTax", NOMBRE, oe, obligatoire=False),
                "capitation": lire(eco, "pollTax", NOMBRE, oe, obligatoire=False),
                "droitMarche": lire(eco, "marketFee", NOMBRE, oe, obligatoire=False),
                "depensesTotal": round(total, 2),
                "depenses": [{"poste": p, "montant": round(v, 2), "part": round(v / total, 4) if total else 0}
                             for p, v in sorted(postes, key=lambda pv: -pv[1])],
            }
            commerce, par_bien = _commerce(lecteur, eco, [j for j in ids if j != i], oe)
            finances["commerce"] = commerce
            if par_bien:
                finances["commerceParBien"] = par_bien
            f["finances"] = {k: v for k, v in finances.items() if v is not None}
            armee = next((d["part"] for d in finances["depenses"] if d["poste"] == "armee"), None)
            if armee is not None:
                f["forces"]["partDepenses"] = armee
        f["forces"] = {k: v for k, v in f["forces"].items() if v is not None}

        # Diplomatie (statuts de FMG) -----------------------------------------------------------
        diplomatie = lire(etat, "diplomacy", (list,), ou, defaut=[])
        f["diplomatie"] = [{"etat": j, "nom": noms[j], "statutFMG": diplomatie[j]}
                           for j in ids if j != i and j < len(diplomatie) and diplomatie[j] not in SOI]
        fiches[i] = f

    # Rangs et indice de puissance -----------------------------------------------------------------
    sur = len(fiches)
    if calculee:
        for cle, nom_rang in (("recettes", "rangRecettes"), ("solde", "rangSolde")):
            for i, r in _regles.rangs({i: f.get("finances", {}).get(cle) for i, f in fiches.items()}).items():
                fiches[i]["finances"][nom_rang] = r
    for i, r in _regles.rangs({i: f["forces"]["puissanceMilitaire"] for i, f in fiches.items()}).items():
        fiches[i]["forces"]["rang"] = r
    composantes = {i: {
        "population": f["population"]["totale"],
        "puissanceMilitaire": f["forces"]["puissanceMilitaire"],
        "recettes": f.get("finances", {}).get("recettes"),
        "industrie": f["industrie"],
    } for i, f in fiches.items()}
    indices = _regles.indices_puissance(composantes, regles)
    decimales = regles["puissance"]["decimales"]
    for i, r in _regles.rangs(indices).items():
        fiches[i]["puissance"] = {
            "indice": round(indices[i], decimales),
            "indiceExact": round(indices[i], 4),
            "rang": r,
            "sur": sur,
            "categorie": _regles.categorie(indices[i], regles),
        }

    cal = entities.calendar(m)
    resultat = {
        "format": FORMAT,
        "genere": _dt.datetime.now().replace(microsecond=0).isoformat(),
        "carte": {
            "fichier": Path(carte.chemin).name,
            "versionFMG": carte.version,
            "empreinte": carte.empreinte,
        },
        "economieCalculee": calculee,
        "regles": {
            "indicePuissance": "moyenne de " + ", ".join(regles["puissance"]["composantes"])
                               + f", chacune rapportée à la première du monde (= {regles['puissance']['base']})",
            "categories": regles["puissance"]["categories"],
        },
        "guerres": [{"a": a, "b": b} for a, b in guerres],
        "etats": [fiches[i] for i in sorted(fiches)],
        "avertissements": avertissements + lecteur.avertissements,
    }
    if plugin:
        resultat["plugin"] = plugin
    if cal.get("year") is not None:
        resultat["carte"]["annee"] = int(cal["year"])
    if cal.get("era"):
        resultat["carte"]["ere"] = cal["era"]
    return resultat


def par_id(faits: dict) -> dict[int, dict]:
    """`{id: faits de l'État}` d'un faits.json chargé."""
    return {f["id"]: f for f in faits.get("etats", [])}
