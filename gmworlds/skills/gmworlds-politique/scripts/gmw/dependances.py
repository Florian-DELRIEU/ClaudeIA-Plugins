"""Dépendances entre domaines : quels domaines refaire après le changement d'un champ.

La table est une donnée (`domaines.json`), complétée par la clé `domaines` des fichiers de
`moteur/extensions/` (D17) : un domaine ajouté s'insère à sa place (`ordre`) sans changer ce code.

Règle : un domaine est à refaire si l'un de ses `depend` est le champ changé, l'un de ses parents
(`politique` couvre `politique.regime`) ou l'un de ses enfants (changer `politique` touche
`politique.lois`). Puis, de proche en proche, tout domaine qui dépend d'une section d'un domaine à
refaire. Le domaine qui possède le champ changé n'est pas relisté (c'est lui qui a changé).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import chemins


def charger(dossier_moteur: str | Path | None = None) -> list[dict]:
    """Domaines du plugin, plus ceux des extensions du monde, triés par `ordre`.

    Une entrée d'extension de même `id` remplace celle du plugin ; `"retirer": true` l'enlève.
    """
    donnees = json.loads((chemins.ressources() / "domaines.json").read_text(encoding="utf-8"))
    domaines = {d["id"]: d for d in donnees["domaines"]}
    if dossier_moteur:
        for chemin in sorted((Path(dossier_moteur) / "extensions").glob("*.json")):
            ajout = json.loads(chemin.read_text(encoding="utf-8-sig"))
            for d in ajout.get("domaines", []) if isinstance(ajout, dict) else []:
                if d.get("retirer"):
                    domaines.pop(d.get("id"), None)
                elif d.get("id"):
                    domaines[d["id"]] = {**domaines.get(d["id"], {}), **d}
    return sorted(domaines.values(), key=lambda d: (d.get("ordre", 1000), d["id"]))


def normaliser(champ: str) -> str:
    """« scene.groupes[nom=Armée].poids » → « scene.groupes.poids » (les sélecteurs de liste n'importent pas ici)."""
    return re.sub(r"\[[^\]]*\]", "", champ).strip(".")


def _touche(champ: str, dependance: str) -> bool:
    return champ == dependance or champ.startswith(dependance + ".") or dependance.startswith(champ + ".")


def proprietaire(champ: str, domaines: list[dict]) -> dict | None:
    """Domaine qui écrit la section du champ (`politique.regime` → domaine politique)."""
    section = normaliser(champ).split(".")[0]
    return next((d for d in domaines if section in d.get("sections", [])), None)


def a_refaire(champ: str, domaines: list[dict] | None = None) -> list[dict]:
    """Domaines à recalculer, dans l'ordre de calcul, après un changement de `champ`."""
    domaines = domaines if domaines is not None else charger()
    champ = normaliser(champ)
    source = proprietaire(champ, domaines)
    changes = {champ}
    retenus: dict[str, dict] = {}
    while True:
        nouveaux = [d for d in domaines
                    if d["id"] not in retenus and d is not source
                    and any(_touche(c, dep) for c in changes for dep in d.get("depend", []))]
        if not nouveaux:
            break
        for d in nouveaux:
            retenus[d["id"]] = d
            changes.update(d.get("sections", []))
    return [d for d in domaines if d["id"] in retenus]
