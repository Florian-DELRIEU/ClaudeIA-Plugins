"""Corrections de Florian (`moteur/corrections.json`) : elles gagnent toujours sur le moteur (D14).

Chemin d'un champ : clés séparées par des points ; `[clé=valeur]` choisit un élément de liste
(`scene.groupes[nom=Armée].poids`, `politique.lois[domaine=suffrage]`).

- `valeur` impose une valeur ;
- `verrou: true` fige la valeur de la fiche précédente (la nouvelle décision du moteur est écartée).

`appliquer` est appelé après chaque décision du moteur (gmw_section.py, étape 9) ; il rend la
liste des champs réellement changés, pour recalculer les domaines dépendants (gmw.dependances).
"""
from __future__ import annotations

import copy
import re

MOTIF_SELECTEUR = re.compile(r"^([^\[\]]+)\[([^=\]]+)=([^\]]*)\]$")


class CheminInvalide(ValueError):
    """Chemin de champ mal formé."""


class CheminIntrouvable(KeyError):
    """Le chemin ne mène à rien dans la fiche."""


def decouper(champ: str) -> list[tuple]:
    """`scene.groupes[nom=Armée].poids` → [("cle","scene"), ("cle","groupes"), ("choix","nom","Armée"), ("cle","poids")]."""
    if not isinstance(champ, str) or not champ.strip():
        raise CheminInvalide("chemin vide")
    etapes: list[tuple] = []
    for morceau in _morceaux(champ):
        m = MOTIF_SELECTEUR.match(morceau)
        if m:
            etapes += [("cle", m.group(1)), ("choix", m.group(2).strip(), m.group(3).strip())]
        elif "[" in morceau or "]" in morceau or not morceau:
            raise CheminInvalide(f"« {champ} » : morceau « {morceau} » mal formé (attendu cle ou cle[champ=valeur]).")
        else:
            etapes.append(("cle", morceau))
    return etapes


def _morceaux(champ: str) -> list[str]:
    """Découpe aux points qui ne sont pas dans un sélecteur [..]."""
    morceaux, courant, profondeur = [], "", 0
    for c in champ:
        if c == "[":
            profondeur += 1
        elif c == "]":
            profondeur -= 1
        if c == "." and profondeur == 0:
            morceaux.append(courant)
            courant = ""
        else:
            courant += c
    morceaux.append(courant)
    return morceaux


def _egal(valeur, attendu: str) -> bool:
    return str(valeur) == attendu or (isinstance(valeur, str) and valeur.casefold() == attendu.casefold())


def lire(fiche: dict, champ: str):
    """Valeur au bout du chemin ; lève CheminIntrouvable."""
    noeud = fiche
    for etape in decouper(champ):
        if etape[0] == "cle":
            if not isinstance(noeud, dict) or etape[1] not in noeud:
                raise CheminIntrouvable(champ)
            noeud = noeud[etape[1]]
        else:
            if not isinstance(noeud, list):
                raise CheminIntrouvable(champ)
            trouve = next((e for e in noeud if isinstance(e, dict) and _egal(e.get(etape[1]), etape[2])), None)
            if trouve is None:
                raise CheminIntrouvable(champ)
            noeud = trouve
    return noeud


def ecrire(fiche: dict, champ: str, valeur) -> None:
    """Écrit la valeur ; crée les objets intermédiaires et l'élément de liste choisi s'il manque."""
    etapes = decouper(champ)
    noeud = fiche
    for n, etape in enumerate(etapes):
        dernier = n == len(etapes) - 1
        suivante = etapes[n + 1] if not dernier else None
        if etape[0] == "cle":
            if dernier:
                noeud[etape[1]] = copy.deepcopy(valeur)
                return
            if etape[1] not in noeud or noeud[etape[1]] is None:
                noeud[etape[1]] = [] if suivante[0] == "choix" else {}
            noeud = noeud[etape[1]]
        else:
            cle, attendu = etape[1], etape[2]
            index = next((i for i, e in enumerate(noeud) if isinstance(e, dict) and _egal(e.get(cle), attendu)), None)
            if dernier:
                element = copy.deepcopy(valeur)
                if isinstance(element, dict):
                    element.setdefault(cle, attendu)
                if index is None:
                    noeud.append(element)
                else:
                    noeud[index] = element
                return
            if index is None:
                noeud.append({cle: attendu})
                index = len(noeud) - 1
            noeud = noeud[index]


def pour_etat(corrections: dict | None, etat: int) -> list[dict]:
    return [c for c in (corrections or {}).get("corrections", []) if c.get("etat") == etat]


def appliquer(fiche: dict, corrections: dict | None, ancienne: dict | None = None) -> tuple[dict, list[str], list[str]]:
    """Applique les corrections d'un État à une fiche (copie). Rend (fiche, champs changés, avertissements).

    La section touchée reçoit `correction` dans `meta.source`.
    """
    resultat = copy.deepcopy(fiche)
    changes, avertissements = [], []
    for c in pour_etat(corrections, fiche.get("id")):
        champ = c.get("champ", "")
        try:
            avant = lire(resultat, champ)
        except CheminIntrouvable:
            avant = None
        except CheminInvalide as e:
            avertissements.append(f"correction ignorée : {e}")
            continue
        if "valeur" in c:
            nouvelle = c["valeur"]
        elif c.get("verrou"):
            try:
                nouvelle = lire(ancienne or {}, champ)
            except CheminIntrouvable:
                avertissements.append(f"verrou sur « {champ} » : aucune valeur précédente à garder ; décision du moteur conservée.")
                continue
        else:
            avertissements.append(f"correction sur « {champ} » sans valeur ni verrou : ignorée.")
            continue
        if avant == nouvelle:
            continue
        ecrire(resultat, champ, nouvelle)
        changes.append(champ)
        section = resultat.get(decouper(champ)[0][1])
        if isinstance(section, dict):
            meta = section.setdefault("meta", {"source": "correction", "generation": resultat.get("generation", 1)})
            sources = meta.get("source")
            sources = sources if isinstance(sources, list) else [sources] if sources else []
            if "correction" not in sources:
                sources.append("correction")
            meta["source"] = sources[0] if len(sources) == 1 else sources
    return resultat, changes, avertissements
