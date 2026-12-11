#!/usr/bin/env python3
"""Recopie la source unique `commun/` dans les skills du plugin gmworlds.

Usage :
    python construire.py             copie commun/ dans chaque skill selon manifeste.json
    python construire.py --verifier  ne copie rien : contrôle que tout est cohérent (code 1 sinon)

Règle : on n'édite jamais les copies de `skills/<skill>/` ; on édite `commun/`, puis on relance
ce script. Le script n'efface aucun fichier : un fichier en trop dans une copie est signalé, et
c'est à la personne de le retirer.

Bibliothèque standard de Python seulement (3.10+).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent
COMMUN = RACINE / "commun"
SKILLS = RACINE / "skills"
MANIFESTE = RACINE / "manifeste.json"
PLUGIN_JSON = RACINE / ".claude-plugin" / "plugin.json"
MARKETPLACE = RACINE.parent / ".claude-plugin" / "marketplace.json"
CHANGELOG = RACINE / "CHANGELOG.md"
ORIGINE_FMG = COMMUN / "lib" / "fmg" / "ORIGINE.md"
FORMAT_MANIFESTE = "gmworlds-manifeste/1"
LIMITE_DESCRIPTION = 1024
IGNORES = {"__pycache__", ".DS_Store"}


def ignore(chemin: Path) -> bool:
    return any(partie in IGNORES for partie in chemin.parts) or chemin.suffix == ".pyc"


def fichiers(dossier: Path) -> list[Path]:
    """Fichiers d'un dossier (chemins relatifs, triés), sans les caches Python."""
    return sorted(p.relative_to(dossier) for p in dossier.rglob("*") if p.is_file() and not ignore(p.relative_to(dossier)))


def empreinte_dossier(dossier: Path, exclure: tuple[str, ...] = ()) -> str:
    """SHA-256 d'un arbre : chemins relatifs et contenus, dans l'ordre trié."""
    h = hashlib.sha256()
    for rel in fichiers(dossier):
        if rel.as_posix() in exclure:
            continue
        h.update(rel.as_posix().encode("utf-8") + b"\0")
        h.update((dossier / rel).read_bytes() + b"\0")
    return "sha256:" + h.hexdigest()


class Rapport:
    def __init__(self) -> None:
        self.erreurs: list[str] = []
        self.avertissements: list[str] = []

    def erreur(self, message: str) -> None:
        self.erreurs.append(message)

    def avertir(self, message: str) -> None:
        self.avertissements.append(message)


def lire_manifeste(rapport: Rapport) -> dict | None:
    try:
        manifeste = json.loads(MANIFESTE.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        rapport.erreur(f"manifeste.json illisible : {e}")
        return None
    if not str(manifeste.get("format", "")).startswith(FORMAT_MANIFESTE):
        rapport.erreur(f"manifeste.json : format attendu {FORMAT_MANIFESTE}.x, trouvé {manifeste.get('format')!r}")
        return None
    if not isinstance(manifeste.get("destinations"), dict) or not isinstance(manifeste.get("skills"), dict):
        rapport.erreur("manifeste.json : les clés « destinations » et « skills » sont obligatoires (objets).")
        return None
    return manifeste


def destination(element: str, destinations: dict[str, str]) -> str | None:
    """`lib/fmg` → `scripts/fmg` selon la table des destinations (préfixe le plus long)."""
    chemin = element.rstrip("/") + "/"
    for prefixe in sorted(destinations, key=len, reverse=True):
        if chemin.startswith(prefixe):
            return (destinations[prefixe] + chemin[len(prefixe):]).rstrip("/")
    return None


def copies_attendues(manifeste: dict, rapport: Rapport) -> list[tuple[Path, Path]]:
    """Liste (source, copie) de tous les fichiers à recopier."""
    paires: list[tuple[Path, Path]] = []
    for skill, elements in sorted(manifeste["skills"].items()):
        if not isinstance(elements, list):
            rapport.erreur(f"manifeste.json : la liste du skill {skill} n'est pas une liste.")
            continue
        for element in elements:
            source = COMMUN / element
            cible_rel = destination(element, manifeste["destinations"])
            if cible_rel is None:
                rapport.erreur(f"manifeste.json : aucune destination pour « {element} » (skill {skill}).")
                continue
            cible = SKILLS / skill / cible_rel
            if source.is_dir():
                paires += [(source / rel, cible / rel) for rel in fichiers(source)]
            elif source.is_file():
                paires.append((source, cible))
            else:
                rapport.erreur(f"manifeste.json : « commun/{element} » n'existe pas (skill {skill}).")
    return paires


def verifier_copies(manifeste: dict, paires: list[tuple[Path, Path]], rapport: Rapport) -> None:
    for source, cible in paires:
        rel = cible.relative_to(RACINE).as_posix()
        if not cible.is_file():
            rapport.erreur(f"copie manquante : {rel} (lancer construire.py)")
        elif cible.read_bytes() != source.read_bytes():
            rapport.erreur(f"copie différente de commun/ : {rel} (ne jamais éditer une copie ; lancer construire.py)")
    attendues = {cible for _, cible in paires}
    for skill, elements in manifeste["skills"].items():
        for element in elements if isinstance(elements, list) else []:
            if not (COMMUN / element).is_dir():
                continue
            dossier = SKILLS / skill / (destination(element, manifeste["destinations"]) or "")
            if dossier.is_dir():
                for rel in fichiers(dossier):
                    if dossier / rel not in attendues:
                        rapport.erreur(f"fichier en trop dans une copie : {(dossier / rel).relative_to(RACINE).as_posix()} "
                                       "(absent de commun/ ; à retirer à la main)")


def verifier_skills(manifeste: dict, rapport: Rapport) -> None:
    for skill in manifeste["skills"]:
        if not (SKILLS / skill / "SKILL.md").is_file():
            rapport.erreur(f"skill {skill} : SKILL.md manquant.")
    if SKILLS.is_dir():
        for dossier in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            if dossier.name not in manifeste["skills"]:
                rapport.avertir(f"skills/{dossier.name} n'est pas dans manifeste.json (rien n'y est recopié).")
            skill_md = dossier / "SKILL.md"
            if skill_md.is_file():
                texte = skill_md.read_text(encoding="utf-8")
                m = re.search(r"^description:\s*(.+?)(?=^\w[\w-]*:|^---)", texte, re.S | re.M)
                if not m:
                    rapport.erreur(f"skills/{dossier.name}/SKILL.md : pas de champ description.")
                elif len(m.group(1).strip()) >= LIMITE_DESCRIPTION:
                    rapport.erreur(f"skills/{dossier.name}/SKILL.md : description de {len(m.group(1).strip())} caractères "
                                   f"(limite {LIMITE_DESCRIPTION}).")


def verifier_versions(rapport: Rapport) -> None:
    try:
        version = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError) as e:
        rapport.erreur(f"plugin.json illisible ou sans version : {e}")
        return
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        rapport.erreur(f"plugin.json : version « {version} » hors du format MAJEUR.X.Y.")
    if MARKETPLACE.is_file():
        entrees = [p for p in json.loads(MARKETPLACE.read_text(encoding="utf-8")).get("plugins", []) if p.get("name") == "gmworlds"]
        if not entrees:
            rapport.erreur("marketplace.json : pas d'entrée gmworlds.")
        elif entrees[0].get("version") != version:
            rapport.erreur(f"marketplace.json : version {entrees[0].get('version')} ≠ plugin.json {version}.")
        elif entrees[0].get("source") != "./gmworlds":
            rapport.erreur("marketplace.json : la source de gmworlds doit être « ./gmworlds ».")
    else:
        rapport.avertir("marketplace.json introuvable (plugin sorti de son dépôt ?) : version non comparée.")
    if not CHANGELOG.is_file() or f"## {version}" not in CHANGELOG.read_text(encoding="utf-8"):
        rapport.erreur(f"CHANGELOG.md : pas de section « ## {version} ».")


def verifier_fmg(rapport: Rapport) -> None:
    if not ORIGINE_FMG.is_file():
        return
    m = re.search(r"sha256:[0-9a-f]{64}", ORIGINE_FMG.read_text(encoding="utf-8"))
    if not m:
        rapport.erreur("commun/lib/fmg/ORIGINE.md : empreinte sha256 absente.")
        return
    reelle = empreinte_dossier(ORIGINE_FMG.parent, exclure=("ORIGINE.md",))
    if reelle != m.group(0):
        rapport.erreur("commun/lib/fmg/ a été modifiée : elle doit rester la copie exacte d'Azgaars notée dans ORIGINE.md "
                       f"(attendu {m.group(0)[:19]}…, trouvé {reelle[:19]}…).")


def verifier_json_et_carte(rapport: Rapport) -> None:
    for chemin in sorted(COMMUN.rglob("*.json")):
        try:
            json.loads(chemin.read_text(encoding="utf-8"))
        except ValueError as e:
            rapport.erreur(f"JSON invalide : {chemin.relative_to(RACINE).as_posix()} ({e})")
    for chemin in RACINE.rglob("*"):
        if chemin.suffix.lower() == ".map" and chemin.is_file():
            rapport.erreur(f"carte .map dans le plugin : {chemin.relative_to(RACINE).as_posix()} "
                           "(dépôt public : jamais de carte ; tests via GMW_CARTE_TEST).")


def construire(manifeste: dict, paires: list[tuple[Path, Path]]) -> int:
    copies = 0
    for source, cible in paires:
        if cible.is_file() and cible.read_bytes() == source.read_bytes():
            continue
        cible.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, cible)
        copies += 1
    return copies


def main(argv: list[str] | None = None) -> int:
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8", errors="backslashreplace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--verifier", action="store_true", help="contrôler sans rien copier")
    args = parser.parse_args(argv)

    rapport = Rapport()
    manifeste = lire_manifeste(rapport)
    paires = copies_attendues(manifeste, rapport) if manifeste else []
    if manifeste and not args.verifier and not rapport.erreurs:
        print(f"{construire(manifeste, paires)} fichier(s) recopié(s) sur {len(paires)}.")
    if manifeste:
        verifier_copies(manifeste, paires, rapport)
        verifier_skills(manifeste, rapport)
    verifier_versions(rapport)
    verifier_fmg(rapport)
    verifier_json_et_carte(rapport)

    for message in rapport.avertissements:
        print(f"Avertissement : {message}")
    for message in rapport.erreurs:
        print(f"ERREUR : {message}")
    nb_skills = len(manifeste["skills"]) if manifeste else 0
    if rapport.erreurs:
        print(f"Échec : {len(rapport.erreurs)} erreur(s).")
        return 1
    print(f"OK : {nb_skills} skill(s), {len(paires)} copie(s) conformes, {len(rapport.avertissements)} avertissement(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
