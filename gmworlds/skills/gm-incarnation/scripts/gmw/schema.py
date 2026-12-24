"""Validateur des fichiers du contrat `moteur/` (bibliothèque standard seulement).

Lit le champ `format` (`gmworlds-<type>/<MAJEUR>.<MINEUR>`), choisit `schemas/<type>.schema.json`
et contrôle le fichier avec un sous-ensemble de JSON Schema : type, enum, const, pattern,
minLength, minimum, maximum, required, properties, additionalProperties, items, minItems, maxItems,
uniqueItems, anyOf, $ref local (`#/$defs/...`). Messages en français, avec le chemin du champ.

Règles de version (references/format-moteur.md) :
- MAJEUR inconnu : le fichier est refusé, et le message le dit ;
- MINEUR plus récent que le schéma : les champs inconnus deviennent des avertissements
  (un champ facultatif a pu être ajouté), au lieu d'erreurs.

Usage : python schema.py FICHIER.json [...]   (code 1 si une erreur)
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

if __package__ in (None, ""):  # lancé comme script : `python schema.py`
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from gmw import chemins  # noqa: E402
else:
    from . import chemins

MOTIF_FORMAT = re.compile(r"^gmworlds-([a-z]+)/(\d+)\.(\d+)$")

NOMS_TYPES = {
    "object": "un objet",
    "array": "une liste",
    "string": "un texte",
    "integer": "un nombre entier",
    "number": "un nombre",
    "boolean": "true ou false",
    "null": "null",
}


@dataclass
class Resultat:
    fichier: str
    type: str | None = None
    version: str | None = None
    erreurs: list[str] = field(default_factory=list)
    avertissements: list[str] = field(default_factory=list)

    @property
    def valide(self) -> bool:
        return not self.erreurs

    def texte(self) -> str:
        lignes = [f"ERREUR : {e}" for e in self.erreurs] + [f"Avertissement : {a}" for a in self.avertissements]
        bilan = "valide" if self.valide else f"refusé ({len(self.erreurs)} erreur(s))"
        lignes.append(f"{self.fichier} : {bilan}.")
        return "\n".join(lignes)


# --- Schémas ------------------------------------------------------------------------------------

_cache: dict[str, dict] = {}


def types_connus() -> list[str]:
    return sorted(p.name[: -len(".schema.json")] for p in chemins.dossier_schemas().glob("*.schema.json"))


def charger_schema(type_fichier: str) -> dict:
    if type_fichier not in _cache:
        chemin = chemins.dossier_schemas() / f"{type_fichier}.schema.json"
        _cache[type_fichier] = json.loads(chemin.read_text(encoding="utf-8"))
    return _cache[type_fichier]


def version_schema(schema: dict) -> tuple[int, int]:
    majeur, mineur = schema["x-gmworlds"]["version"].split(".")
    return int(majeur), int(mineur)


# --- Moteur de validation -----------------------------------------------------------------------

def _decrire(valeur) -> str:
    texte = json.dumps(valeur, ensure_ascii=False)
    return texte if len(texte) <= 40 else texte[:37] + "…"


def _type_ok(valeur, attendu: str) -> bool:
    if attendu == "integer":
        return isinstance(valeur, int) and not isinstance(valeur, bool)
    if attendu == "number":
        return isinstance(valeur, (int, float)) and not isinstance(valeur, bool)
    return {
        "object": isinstance(valeur, dict),
        "array": isinstance(valeur, list),
        "string": isinstance(valeur, str),
        "boolean": isinstance(valeur, bool),
        "null": valeur is None,
    }[attendu]


def _chemin_cle(chemin: str, cle: str) -> str:
    return f"{chemin}.{cle}" if chemin else cle


class _Validateur:
    def __init__(self, racine: dict, champs_inconnus_tolere: bool):
        self.racine = racine
        self.tolere = champs_inconnus_tolere
        self.erreurs: list[tuple[str, str]] = []
        self.avertissements: list[tuple[str, str]] = []

    def resoudre(self, schema: dict) -> dict:
        while "$ref" in schema:
            ref = schema["$ref"]
            if not ref.startswith("#/"):
                raise ValueError(f"$ref non local non pris en charge : {ref}")
            noeud = self.racine
            for partie in ref[2:].split("/"):
                noeud = noeud[partie]
            local = {k: v for k, v in schema.items() if k != "$ref"}
            fusion = {**noeud, **local}
            if "properties" in noeud and "properties" in local:  # le schéma local précise, sans effacer
                fusion["properties"] = {**noeud["properties"], **local["properties"]}
            schema = fusion
        return schema

    def valider(self, valeur, schema: dict, chemin: str) -> None:
        schema = self.resoudre(schema)

        if "anyOf" in schema:
            essais = []
            for branche in schema["anyOf"]:
                sous = _Validateur(self.racine, self.tolere)
                sous.valider(valeur, branche, chemin)
                if not sous.erreurs:
                    self.avertissements += sous.avertissements
                    break
                essais.append(sous)
            else:
                if "x-message" in schema:
                    self.erreurs.append((chemin, schema["x-message"]))
                else:
                    meilleur = min(essais, key=lambda s: len(s.erreurs))
                    self.erreurs += meilleur.erreurs

        if "type" in schema:
            attendus = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
            if not any(_type_ok(valeur, t) for t in attendus):
                noms = " ou ".join(NOMS_TYPES[t] for t in attendus)
                indice = ""
                if isinstance(valeur, str) and {"number", "integer"} & set(attendus):
                    indice = " (nombre brut attendu, sans guillemets ni virgule : 140.28 et non \"140,3\")"
                self.erreurs.append((chemin, f"{_decrire(valeur)} n'est pas {noms}{indice}."))
                return

        if "const" in schema and valeur != schema["const"]:
            self.erreurs.append((chemin, f"valeur attendue {_decrire(schema['const'])}, trouvé {_decrire(valeur)}."))
        if "enum" in schema and valeur not in schema["enum"]:
            permis = ", ".join(str(v) for v in schema["enum"])
            message = f"{_decrire(valeur)} n'est pas une valeur permise ({permis})."
            if "x-indice" in schema:
                message += " " + schema["x-indice"]
            self.erreurs.append((chemin, message))

        if isinstance(valeur, str):
            if "minLength" in schema and len(valeur) < schema["minLength"]:
                self.erreurs.append((chemin, "texte vide." if schema["minLength"] == 1
                                     else f"texte trop court (au moins {schema['minLength']} caractères)."))
            if "pattern" in schema and not re.search(schema["pattern"], valeur):
                forme = schema.get("x-forme", f"motif {schema['pattern']}")
                self.erreurs.append((chemin, f"{_decrire(valeur)} n'a pas la forme attendue ({forme})."))

        if _type_ok(valeur, "number"):
            if "minimum" in schema and valeur < schema["minimum"]:
                self.erreurs.append((chemin, f"{valeur} est inférieur au minimum {schema['minimum']}."))
            if "maximum" in schema and valeur > schema["maximum"]:
                self.erreurs.append((chemin, f"{valeur} est supérieur au maximum {schema['maximum']}."))

        if isinstance(valeur, dict):
            self._objet(valeur, schema, chemin)
        if isinstance(valeur, list):
            if "minItems" in schema and len(valeur) < schema["minItems"]:
                self.erreurs.append((chemin, f"liste trop courte ({len(valeur)} élément(s), au moins {schema['minItems']})."))
            if "maxItems" in schema and len(valeur) > schema["maxItems"]:
                self.erreurs.append((chemin, f"liste trop longue ({len(valeur)} éléments, au plus {schema['maxItems']})."))
            if schema.get("uniqueItems"):
                vus = [json.dumps(v, sort_keys=True) for v in valeur]
                if len(set(vus)) != len(vus):
                    self.erreurs.append((chemin, "la liste contient des doublons."))
            if "items" in schema:
                for i, element in enumerate(valeur):
                    self.valider(element, schema["items"], f"{chemin}[{i}]")

    def _objet(self, valeur: dict, schema: dict, chemin: str) -> None:
        for cle in schema.get("required", []):
            if cle not in valeur:
                self.erreurs.append((chemin, f"champ obligatoire « {cle} » manquant."))
        proprietes = schema.get("properties", {})
        en_plus = schema.get("additionalProperties", True)
        for cle, sous_valeur in valeur.items():
            sous_chemin = _chemin_cle(chemin, cle)
            if cle in proprietes:
                self.valider(sous_valeur, proprietes[cle], sous_chemin)
            elif en_plus is False:
                connus = ", ".join(proprietes) or "aucun"
                message = (f"champ inconnu « {cle} » (champs permis : {connus} ; "
                           "un champ propre à une extension va dans « autres »).")
                if self.tolere:
                    self.avertissements.append((sous_chemin, message + " Toléré : le fichier vient d'une version plus récente du format."))
                else:
                    self.erreurs.append((sous_chemin, message))
            elif isinstance(en_plus, dict):
                self.valider(sous_valeur, en_plus, sous_chemin)


# --- Points d'entrée ----------------------------------------------------------------------------

def valider(donnees, fichier: str = "(données)", type_attendu: str | None = None) -> Resultat:
    """Valide des données déjà chargées. `type_attendu` (ex. « etat ») refuse un autre type de fichier."""
    resultat = Resultat(fichier=fichier)

    def erreur(chemin: str, message: str) -> None:
        resultat.erreurs.append(f"{fichier} › {chemin} : {message}" if chemin else f"{fichier} : {message}")

    if not isinstance(donnees, dict):
        erreur("", "le fichier doit contenir un objet JSON ({ … }).")
        return resultat
    fmt = donnees.get("format")
    if not isinstance(fmt, str):
        erreur("", "champ « format » manquant : impossible de savoir quel fichier du contrat c'est "
                   "(attendu par exemple « gmworlds-etat/1.0 »).")
        return resultat
    m = MOTIF_FORMAT.match(fmt)
    if not m:
        erreur("format", f"« {fmt} » n'a pas la forme gmworlds-<type>/<MAJEUR>.<MINEUR> (ex. gmworlds-etat/1.0).")
        return resultat
    type_fichier, majeur, mineur = m.group(1), int(m.group(2)), int(m.group(3))
    resultat.type, resultat.version = type_fichier, f"{majeur}.{mineur}"
    if type_attendu and type_fichier != type_attendu:
        erreur("format", f"fichier de type « {type_fichier} », alors qu'un fichier « {type_attendu} » est attendu ici.")
        return resultat
    if type_fichier not in types_connus():
        erreur("format", f"type « {type_fichier} » inconnu (types du contrat : {', '.join(types_connus())}).")
        return resultat
    schema = charger_schema(type_fichier)
    majeur_connu, mineur_connu = version_schema(schema)
    if majeur != majeur_connu:
        erreur("format", f"version {majeur}.{mineur} du format « {type_fichier} » : ce lecteur ne connaît que la "
                         f"version {majeur_connu}.x. Fichier refusé ; mettre à jour le plugin qui lit, ou régénérer "
                         "le fichier avec la bonne version de gmworlds.")
        return resultat
    tolere = mineur > mineur_connu
    if tolere:
        resultat.avertissements.append(f"{fichier} : format {majeur}.{mineur} plus récent que le schéma connu "
                                       f"({majeur_connu}.{mineur_connu}) ; champs inconnus tolérés.")
    v = _Validateur(schema, tolere)
    v.valider(donnees, schema, "")
    for chemin, message in v.erreurs:
        erreur(chemin, message)
    resultat.avertissements += [f"{fichier} › {c} : {msg}" for c, msg in v.avertissements]
    return resultat


def valider_fichier(chemin: str | Path, type_attendu: str | None = None) -> Resultat:
    chemin = Path(chemin)
    try:
        donnees = json.loads(chemin.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        return Resultat(fichier=chemin.name, erreurs=[f"{chemin.name} : le fichier n'est pas en UTF-8."])
    except json.JSONDecodeError as e:
        brut = chemin.read_bytes()
        cause = " (BOM UTF-8 en tête : le contrat veut de l'UTF-8 sans BOM)" if brut.startswith(b"\xef\xbb\xbf") else ""
        return Resultat(fichier=chemin.name,
                        erreurs=[f"{chemin.name} : JSON invalide ligne {e.lineno}, colonne {e.colno} ({e.msg}){cause}."])
    except OSError as e:
        return Resultat(fichier=chemin.name, erreurs=[f"{chemin.name} : illisible ({e})."])
    return valider(donnees, chemin.name, type_attendu)


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__.strip().splitlines()[-1])
        return 2
    code = 0
    for nom in argv:
        r = valider_fichier(nom)
        print(r.texte())
        code = code or (0 if r.valide else 1)
    return code


if __name__ == "__main__":
    sys.exit(main())
