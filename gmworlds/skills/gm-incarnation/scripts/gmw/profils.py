"""Profils d'époque, d'univers, de genre et extensions : chargement, héritage, empilement (D6, D17).

Le code ne contient aucun catalogue : tous les régimes, lois, groupes, strates, secteurs, modes de
recrutement et échelles viennent des fichiers `profils/**/profil.json` (et de `moteur/extensions/`).
Les règles de fusion ne dépendent que de la forme des données :

- Héritage (`herite`) : on charge d'abord le parent, puis on applique l'enfant par-dessus.
- Empilement (`resoudre(["ere-industrielle", "fantasy"])`) : chaque profil (avec ses parents) est
  appliqué dans l'ordre ; un parent déjà appliqué n'est pas rejoué.
- Application d'un profil sur le résultat accumulé :
  1. `retirer` d'abord : un id (`"theocratie"`) est retiré de toutes les listes où il figure (éléments,
     domaines de lois, options de loi, textes) ; une forme qualifiée (`"regimes:theocratie"`,
     `"lois:suffrage"`, `"lois.suffrage:censitaire"`) vise une seule liste ;
  2. listes de premier niveau : un élément de même clé remplace l'ancien à sa place, les autres
     s'ajoutent à la fin. Clé : `id` pour un élément, `domaine` pour une loi, le texte lui-même pour
     un texte. Pour une loi de même domaine, les champs de l'enfant remplacent ceux du parent et ses
     `options` s'ajoutent à celles du parent (même règle de clé) ;
  3. objets (`technologie`, `vocabulaire`, `echelles`, ou un objet d'extension) : fusion champ par
     champ ; un texte remplace, une liste de textes s'unit, sauf sous `echelles` où chaque liste est
     une échelle ordonnée et se remplace en entier ;
  4. textes de premier niveau (`nom`, `inspiration`, `description`…) : le dernier gagne.
- Le profil résolu a `type: "monde"`, `herite: null`, et `pile` : les ids appliqués, dans l'ordre.

Bibliothèque standard seulement.
"""
from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field
from pathlib import Path

from . import chemins, schema

FORMAT_PROFIL = "gmworlds-profil/1.0"
NOM_FICHIER = "profil.json"
CHAMPS_META = ("format", "id", "type", "herite", "retirer")


class ErreurProfil(Exception):
    """Profil introuvable, invalide ou héritage circulaire. Message en français."""


@dataclass
class Profil:
    id: str
    chemin: Path
    donnees: dict

    @property
    def type(self) -> str:
        return self.donnees.get("type", "")

    @property
    def herite(self) -> str | None:
        return self.donnees.get("herite")

    @property
    def rel(self) -> str:
        """Chemin court, ex. « epoques/ere-industrielle »."""
        try:
            return self.chemin.parent.relative_to(chemins.dossier_profils()).as_posix()
        except ValueError:
            return self.chemin.as_posix()


@dataclass
class Catalogue:
    """Tous les profils trouvés sous un ou plusieurs dossiers, indexés par id."""
    profils: dict[str, Profil] = field(default_factory=dict)
    erreurs: list[str] = field(default_factory=list)

    @classmethod
    def charger(cls, *racines: str | Path) -> "Catalogue":
        cat = cls()
        for racine in racines or (chemins.dossier_profils(),):
            racine = Path(racine)
            if not racine.is_dir():
                continue
            for chemin in sorted(racine.rglob(NOM_FICHIER)):
                cat.ajouter_fichier(chemin)
        return cat

    def ajouter_fichier(self, chemin: Path) -> Profil | None:
        try:
            donnees = json.loads(chemin.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            self.erreurs.append(f"{chemin} : illisible ({e}).")
            return None
        res = schema.valider(donnees, str(chemin), type_attendu="profil")
        if not res.valide:
            self.erreurs += res.erreurs
            return None
        self.erreurs += _doublons(donnees, str(chemin))
        pid = donnees["id"]
        if pid in self.profils:
            self.erreurs.append(f"{chemin} : id « {pid} » déjà pris par {self.profils[pid].chemin}.")
            return None
        profil = Profil(pid, chemin, donnees)
        self.profils[pid] = profil
        return profil

    def trouver(self, nom: str) -> Profil:
        """Par id (« fantasy ») ou par chemin court (« genres/fantasy »)."""
        if nom in self.profils:
            return self.profils[nom]
        cle = nom.strip("/").split("/")[-1]
        if cle in self.profils:
            return self.profils[cle]
        connus = ", ".join(sorted(self.profils)) or "aucun"
        raise ErreurProfil(f"profil « {nom} » introuvable (profils connus : {connus}).")

    def chaine(self, nom: str) -> list[Profil]:
        """Le profil et ses parents, du plus ancien au plus récent."""
        chaine: list[Profil] = []
        profil: Profil | None = self.trouver(nom)
        while profil is not None:
            if profil in chaine:
                ids = " → ".join(p.id for p in reversed(chaine + [profil]))
                raise ErreurProfil(f"héritage circulaire : {ids}.")
            chaine.append(profil)
            profil = self.trouver(profil.herite) if profil.herite else None
        return list(reversed(chaine))


def _doublons(donnees: dict, fichier: str) -> list[str]:
    erreurs = []
    for champ, valeur in donnees.items():
        if not isinstance(valeur, list) or champ == "retirer":
            continue
        vus: set[str] = set()
        for item in valeur:
            cle = _cle(item)
            if cle in vus:
                erreurs.append(f"{fichier} › {champ} : « {cle} » apparaît deux fois.")
            vus.add(cle)
    return erreurs


# --- Fusion ---------------------------------------------------------------------------------------

def _cle(item) -> str:
    if isinstance(item, dict):
        return str(item.get("id", item.get("domaine", json.dumps(item, sort_keys=True, ensure_ascii=False))))
    return str(item)


def _fusion_liste(base: list, ajout: list, profond: bool = True) -> list:
    resultat = list(base)
    index = {_cle(item): i for i, item in enumerate(resultat)}
    for item in ajout:
        cle = _cle(item)
        if cle in index:
            ancien = resultat[index[cle]]
            if profond and isinstance(ancien, dict) and isinstance(item, dict) and "domaine" in item and "id" not in item:
                nouveau = {**ancien, **copy.deepcopy(item)}
                if isinstance(ancien.get("options"), list) and isinstance(item.get("options"), list):
                    nouveau["options"] = _fusion_liste(ancien["options"], item["options"], profond=False)
                resultat[index[cle]] = nouveau
            else:
                resultat[index[cle]] = copy.deepcopy(item)
        else:
            index[cle] = len(resultat)
            resultat.append(copy.deepcopy(item))
    return resultat


def _fusion_objet(base: dict, ajout: dict, echelle: bool = False) -> dict:
    resultat = copy.deepcopy(base)
    for cle, valeur in ajout.items():
        ancien = resultat.get(cle)
        if isinstance(ancien, dict) and isinstance(valeur, dict):
            resultat[cle] = _fusion_objet(ancien, valeur, echelle=echelle or cle == "echelles")
        elif isinstance(ancien, list) and isinstance(valeur, list) and not echelle:
            resultat[cle] = _fusion_liste(ancien, valeur)
        else:
            resultat[cle] = copy.deepcopy(valeur)
    return resultat


def _retirer(resultat: dict, cibles: list[str]) -> None:
    for cible in cibles:
        champ_vise, _, ident = cible.rpartition(":")
        champ_vise, _, domaine_vise = champ_vise.partition(".")
        for champ, valeur in resultat.items():
            if not isinstance(valeur, list) or (champ_vise and champ != champ_vise):
                continue
            if not domaine_vise:
                valeur[:] = [item for item in valeur if _cle(item) != ident]
            for item in valeur:  # options de loi
                if isinstance(item, dict) and isinstance(item.get("options"), list):
                    if not domaine_vise or item.get("domaine") == domaine_vise:
                        item["options"] = [o for o in item["options"] if _cle(o) != ident]


def appliquer(resultat: dict, profil: dict) -> dict:
    """Applique un profil (déjà chargé) sur un résultat accumulé ; renvoie le nouveau résultat."""
    resultat = copy.deepcopy(resultat)
    _retirer(resultat, profil.get("retirer", []))
    for cle, valeur in profil.items():
        if cle in CHAMPS_META:
            continue
        ancien = resultat.get(cle)
        if isinstance(valeur, list):
            resultat[cle] = _fusion_liste(ancien if isinstance(ancien, list) else [], valeur)
        elif isinstance(valeur, dict):
            resultat[cle] = _fusion_objet(ancien if isinstance(ancien, dict) else {}, valeur,
                                          echelle=cle == "echelles")
        else:
            resultat[cle] = valeur
    return resultat


def resoudre(noms: list[str], catalogue: Catalogue | None = None,
             extensions_monde: str | Path | None = None) -> dict:
    """Empile les profils `noms` (ids ou chemins courts) et renvoie le profil résolu.

    `extensions_monde` : dossier `moteur/extensions/` d'un monde ; ses `*.json` (même format) sont
    appliqués en dernier, dans l'ordre alphabétique.
    """
    if not noms:
        raise ErreurProfil("aucun profil demandé (ex. : ere-industrielle genres/fantasy).")
    catalogue = catalogue or Catalogue.charger()
    if catalogue.erreurs:
        raise ErreurProfil("profils invalides :\n- " + "\n- ".join(catalogue.erreurs))
    sequence: list[Profil] = []
    for nom in noms:
        for profil in catalogue.chaine(nom):
            if profil not in sequence:
                sequence.append(profil)
    if extensions_monde and Path(extensions_monde).is_dir():
        local = Catalogue()
        for chemin in sorted(Path(extensions_monde).glob("*.json")):
            profil = local.ajouter_fichier(chemin)
            if profil and profil.herite and profil.herite not in {p.id for p in sequence}:
                local.erreurs.append(f"{chemin} : hérite de « {profil.herite} », absent de la pile.")
            if profil:
                sequence.append(profil)
        if local.erreurs:
            raise ErreurProfil("extensions du monde invalides :\n- " + "\n- ".join(local.erreurs))

    resultat: dict = {}
    for profil in sequence:
        resultat = appliquer(resultat, profil.donnees)
    demandes = [catalogue.trouver(n) for n in noms]
    pile = [p.id for p in sequence]
    resolu = {
        "format": FORMAT_PROFIL,
        "id": demandes[0].id if len(demandes) == 1 else "--".join(p.id for p in demandes),
        "type": "monde",
        "nom": " + ".join(p.donnees["nom"] for p in demandes),
        "herite": None,
        "pile": pile,
    }
    for cle, valeur in resultat.items():
        if cle not in resolu:
            resolu[cle] = valeur
    if len(demandes) == 1:
        resolu["nom"] = demandes[0].donnees["nom"]
    return resolu


def verifier_resolu(resolu: dict) -> schema.Resultat:
    """Le profil résolu doit lui aussi passer le schéma et n'avoir aucun doublon."""
    res = schema.valider(resolu, "profil résolu", type_attendu="profil")
    res.erreurs += _doublons(resolu, "profil résolu")
    return res
