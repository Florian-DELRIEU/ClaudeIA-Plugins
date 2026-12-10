#!/usr/bin/env python3
"""Briques HTML pour les notes de formation FMG (« régiments » au sens de FMG).

Mise en page validée avec Florian le 20 novembre 2026. Elle n'emploie que le sous-ensemble de HTML
que l'éditeur de notes de FMG accepte : balises `div span table tbody tr td h3 p br em strong`,
et dans `style` seulement `color`, `background-color`, `font-size`, `font-weight`, `text-align`,
`margin-left`, `padding`, `border`, `border-collapse`, `width`.

Une note de formation donne les effectifs THÉORIQUES : on ne la modifie pas pour des pertes ni pour une
réorganisation temporaire (voir `references/notes-formations.md`, « Une description d'effectifs théoriques »).

Ce module ne contient AUCUNE donnée de monde : les noms, les effectifs et le lore viennent de
l'appelant (un script de travail). Il sert à produire la même note, au même format, pour chaque
formation. Voir `references/notes-formations.md` pour les règles de contenu.

Usage en bibliothèque (depuis un script placé à côté, ou après `sys.path.insert`) :

    from notes_formation import *
    html = note_formation(titre="2e Brigade « Caranololia » - 1re Division", couleur="#ffd92f", ...)

Démonstration (reconstruit la note validée de la 2e Brigade « Caranololia ») :

    python3 notes_formation.py --demo
"""
from __future__ import annotations

import html as _html
import random

TEXTE = "#222222"
GRIS = "#666666"
FOND_ENTETE = "#d9d9d9"
LIGNE = "#d0d0d0"

# --- Couleurs ---------------------------------------------------------------------------------

def _rgb(couleur: str) -> tuple[int, int, int]:
    c = couleur.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _hex(rgb) -> str:
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in rgb)


def _melange(couleur: str, autre: tuple[int, int, int], part: float) -> str:
    r = _rgb(couleur)
    return _hex(tuple(r[i] * (1 - part) + autre[i] * part for i in range(3)))


def teintes(couleur: str) -> dict[str, str]:
    """Bordure, fond de bannière et couleur des titres dérivés de la couleur de l'état."""
    return {
        "bordure": _melange(couleur, (0, 0, 0), 0.22),
        "fond": _melange(couleur, (255, 255, 255), 0.82),
        "titre": _melange(couleur, (0, 0, 0), 0.52),
    }


# --- Expérience (à la Hearts of Iron ; « régulier » n'est jamais écrit) -------------------------

_EXP = {
    # niveau: (féminin sing., féminin plur., masculin sing., masculin plur., couleur)
    "bleue": ("bleue", "bleues", "bleu", "bleus", "#2b6cb0"),
    "aguerrie": ("aguerrie", "aguerries", "aguerri", "aguerris", "#2f7d4f"),
    "veterane": ("vétérane", "vétéranes", "vétéran", "vétérans", "#9a6700"),
    "elite": ("d'élite", "d'élite", "d'élite", "d'élite", "#8e3a8e"),
}


def exp(niveau: str, genre: str = "f", pluriel: bool = False) -> str:
    """Étiquette d'expérience colorée, accordée (`genre` « f » ou « m »)."""
    fs, fp, ms, mp, couleur = _EXP[niveau]
    mot = (fp if pluriel else fs) if genre == "f" else (mp if pluriel else ms)
    return f'<span style="color:{couleur};font-weight:bold">{mot}</span>'


# --- Répartition des effectifs ------------------------------------------------------------------

def repartir(total: int, n: int, ecart: int = 0, graine=None) -> list[int]:
    """Répartit `total` en `n` parts entières dont la somme vaut exactement `total`.

    `ecart` > 0 fait varier les parts de quelques hommes (les unités n'ont pas toutes le même
    effectif) ; le tirage est déterministe pour une `graine` donnée.
    """
    base, reste = divmod(total, n)
    parts = [base + (1 if i < reste else 0) for i in range(n)]
    if ecart and n > 1:
        rng = random.Random(graine)
        for _ in range(n * 4):
            i, j = rng.sample(range(n), 2)
            d = rng.randint(0, ecart)
            if parts[i] - d >= base - ecart and parts[j] + d <= base + ecart + 1:
                parts[i] -= d
                parts[j] += d
    assert sum(parts) == total and all(p > 0 for p in parts)
    return parts


# --- Échappement ------------------------------------------------------------------------------

def esc(texte: str) -> str:
    return _html.escape(texte, quote=False)


def _nb(n) -> str:
    return f"{n:,}".replace(",", " ") if isinstance(n, int) else str(n)


# --- Briques --------------------------------------------------------------------------------------

def banniere(titre: str, couleur: str) -> str:
    t = teintes(couleur)
    return (f'<div style="border:1px solid {t["bordure"]};background-color:{t["fond"]};padding:8px 12px">'
            f'<span style="font-size:20px;font-weight:bold;color:{TEXTE}">{esc(titre)}</span></div>')


def titre_section(texte: str, couleur: str) -> str:
    return f'<h3 style="font-size:16px;color:{teintes(couleur)["titre"]}">{esc(texte)}</h3>'


def tableau_entete(lignes: list[tuple[str, str]]) -> str:
    """Tableau « étiquette / valeur » de l'en-tête. Les valeurs sont du texte (échappé)."""
    corps = "".join(
        f'<tr><td style="width:110px;padding:3px 8px 3px 0;color:{GRIS};font-weight:bold">{esc(e)}</td>'
        f'<td style="padding:3px 0">{esc(v)}</td></tr>'
        for e, v in lignes)
    return f'<table style="border-collapse:collapse;width:100%"><tbody>{corps}</tbody></table>'


def bloc_organisation(entete: str, lignes: list[tuple[str, str]]) -> str:
    """Encadré de l'organisation supérieure : une ligne d'en-tête (nom, chef, effectif) puis des
    lignes « étiquette / valeur ». Les valeurs sont du HTML déjà prêt (`<br>` autorisé)."""
    corps = "".join(
        f'<tr><td style="width:110px;padding:2px 8px 2px 4px;color:{GRIS};font-weight:bold;'
        f'border:1px solid #e2e2e2">{esc(e)}</td>'
        f'<td style="padding:2px 6px;border:1px solid #e2e2e2">{v}</td></tr>'
        for e, v in lignes)
    return (f'<div style="border:1px solid #cccccc;padding:8px 12px">'
            f'<span style="font-size:15px;font-weight:bold">{esc(entete)}</span>'
            f'<table style="border-collapse:collapse;width:100%"><tbody>{corps}</tbody></table></div>')


def detail_unites(n: int, pluriel: str, tailles: list[int], *, genre: str = "f",
                  exp_globale: str | None = None, exp_unites: dict[int, str] | None = None,
                  suffixe: str = "") -> str:
    """Ligne de détail d'une subdivision : `6 compagnies de ligne : 175 aguerrie · 172 · …`.

    `exp_globale` qualifie toutes les unités (« 6 compagnies de ligne bleues : … ») ; `exp_unites`
    qualifie certaines seulement (`{0: "aguerrie"}` = la première). `suffixe` s'ajoute après la
    dernière taille (« canons »)."""
    if len(tailles) != n:
        raise ValueError("Le nombre de tailles doit valoir n.")
    titre = f"{n} {pluriel}"
    if exp_globale:
        titre += " " + exp(exp_globale, genre, pluriel=n > 1)
    parts = []
    if n > 8:  # trop d'unités pour les lister une à une : « 172 × 4 · 171 × 2 »
        comptes: dict[int, int] = {}
        for t in tailles:
            comptes[t] = comptes.get(t, 0) + 1
        parts = [f"{_nb(t)} × {c}" if c > 1 else _nb(t) for t, c in comptes.items()]
    else:
        for i, t in enumerate(tailles):
            txt = _nb(t)
            if exp_unites and i in exp_unites:
                txt += " " + exp(exp_unites[i], genre)
            parts.append(txt)
    return f"{titre} : " + " · ".join(parts) + (f" {suffixe}" if suffixe else "")


def ligne_composition(nom: str, effectif, *, chef: str | None = None, detail: str | None = None,
                      niveau: int = 0, gras: bool | None = None) -> str:
    """Une ligne du tableau de composition. `niveau` 0 = unité principale, 1, 2… = sous-unités en
    retrait (18 px par niveau). `gras` vaut par défaut `niveau == 0`. `detail` est du HTML déjà prêt
    (voir `detail_unites`)."""
    gras = (niveau == 0) if gras is None else gras
    titre = esc(nom) + (f" — {esc(chef)}" if chef else "")
    retrait = f"margin-left:{18 * niveau}px;" if niveau else ""
    poids = "font-weight:bold;" if gras else ""
    cellule = f'<div style="{retrait}{poids}">{titre}</div>'
    if detail:
        cellule += f'<div style="{retrait}font-size:13px;color:{GRIS}">{detail}</div>'
    return (f'<tr><td style="padding:4px 8px;border:1px solid {LIGNE}">{cellule}</td>'
            f'<td style="padding:4px 8px;border:1px solid {LIGNE};text-align:right;{poids}">'
            f'{esc(_nb(effectif))}</td></tr>')


def ligne_ext(texte: str) -> str:
    """Ligne `EXT:` : élément de la formation situé hors du reste (texte court, échappé)."""
    return (f'<tr><td colspan="2" style="padding:4px 8px;border:1px solid {LIGNE};color:{GRIS}">'
            f'<span style="font-weight:bold">EXT:</span> {esc(texte)}</td></tr>')


def tableau_composition(lignes_html: list[str]) -> str:
    entete = (f'<tr><td style="padding:4px 8px;border:1px solid {LIGNE};background-color:{FOND_ENTETE};'
              f'font-weight:bold">Unité</td>'
              f'<td style="width:90px;padding:4px 8px;border:1px solid {LIGNE};background-color:{FOND_ENTETE};'
              f'font-weight:bold;text-align:right">Effectif</td></tr>')
    return (f'<table style="border-collapse:collapse;width:100%"><tbody>{entete}'
            f'{"".join(lignes_html)}</tbody></table>')


def paragraphe_lore(texte: str) -> str:
    return f'<p><em>{esc(texte)}</em></p>'


def paragraphe_non_combattants(elements: list[str], total_approx: int | None = None) -> str:
    txt = " · ".join(esc(e) for e in elements)
    if total_approx is not None:
        txt += f'<br><span style="font-size:13px;color:{GRIS}">hors effectif, environ {_nb(total_approx)} hommes</span>'
    return f"<p>{txt}</p>"


def note_formation(*, titre: str, couleur: str, entete: list[tuple[str, str]],
                   organisation: str | None, composition: list[str], lore: str,
                   non_combattants: list[str], total_non_combattants: int | None = None,
                   titre_non_combattants: str = "Non-combattants") -> str:
    """Assemble la note dans l'ordre validé : bannière, en-tête, Organisation (s'il y en a une),
    Composition, Lore, Non-combattants. Chaque argument est déjà construit par les briques."""
    morceaux = [banniere(titre, couleur), tableau_entete(entete)]
    if organisation:
        morceaux += [titre_section("Organisation", couleur), organisation]
    morceaux += [titre_section("Composition", couleur), tableau_composition(composition),
                 titre_section("Lore", couleur), paragraphe_lore(lore),
                 titre_section(titre_non_combattants, couleur),
                 paragraphe_non_combattants(non_combattants, total_non_combattants)]
    return "".join(morceaux)


# --- Démonstration : la note validée de la 2e Brigade « Caranololia » ---------------------------

def _demo() -> str:
    comp = [
        ligne_composition("2e Régiment d'Infanterie", 3094, chef="colonel Matteo Sorgiani"),
        ligne_composition("1er Bataillon", 1032, chef="chef de bataillon Livio Pesaresi", niveau=1,
                          detail=detail_unites(6, "compagnies de ligne", [175, 172, 171, 171, 172, 171],
                                               exp_unites={0: "aguerrie"})),
        ligne_composition("2e Bataillon", 1031, chef="chef de bataillon Cosimo Vellani", niveau=1,
                          detail=detail_unites(6, "compagnies de ligne", [172, 172, 172, 172, 172, 171])),
        ligne_composition("3e Bataillon", 1031, chef="chef de bataillon Tommaso Bellandi", niveau=1,
                          detail=detail_unites(6, "compagnies de ligne", [172, 172, 172, 172, 172, 171],
                                               exp_globale="bleue")),
        ligne_composition("2e Bataillon d'Infanterie Légère", 534, chef="chef de bataillon Silvio Corradini",
                          detail=detail_unites(4, "compagnies de tirailleurs", [140, 131, 131, 132],
                                               exp_unites={0: "aguerrie"})),
        ligne_composition("2e Régiment de Cavalerie", 975, chef="colonel Aldo Fratesi",
                          detail=detail_unites(6, "escadrons de cavalerie", [163, 163, 163, 162, 162, 162],
                                               genre="m")),
        ligne_composition("2e Bataillon d'Artillerie", "32 canons", chef="chef de bataillon Ottavio Brunelli",
                          detail=detail_unites(2, "batteries d'artillerie", [16, 16], suffixe="canons")),
    ]
    organisation = bloc_organisation(
        "1re Division — général de division Aurelio Cantarelli (9 257 hommes)",
        [("Brigades", "2e Brigade « Caranololia » | 3e Brigade « Bolia »"),
         ("Artillerie", "2e Bataillon d'Artillerie (32 canons, 2 batteries) | "
                        "3e Bataillon d'Artillerie (6 canons, 1 batterie)"),
         ("Hors effectif", "Génie : compagnie de sapeurs-pionniers (90) · compagnie de pontonniers (80)<br>"
                           "Train : compagnie du train (120) + environ 150 voituriers civils requis<br>"
                           "État-major (40) · intendance (40) · prévôté (12)")])
    return note_formation(
        titre="2e Brigade « Caranololia » - 1re Division", couleur="#ffd92f",
        entete=[("Lieu d'origine", "canton de Caranololia (Castefia), capitale Acciano (9 794 hab.)."),
                ("Recrutement", "armée fédérale levée par les cités."),
                ("Uniforme", "redingote gris-bleu à parements jaunes."),
                ("Commandant", "général de brigade Bartolomeo Ferrandi.")],
        organisation=organisation, composition=comp,
        lore="La brigade est levée par les cités du canton de Caranololia.",
        non_combattants=["état-major de brigade (25)", "ambulance (45)"], total_non_combattants=70,
        titre_non_combattants="Non-combattants de la brigade")


if __name__ == "__main__":
    import sys

    if "--demo" in sys.argv:
        from _common import bootstrap

        bootstrap()
        from fmg.fmg_rules import is_safe_html

        sortie = _demo()
        print(sortie)
        print("\nHTML accepté par la bibliothèque :", is_safe_html(sortie), file=sys.stderr)
    else:
        print(__doc__)
