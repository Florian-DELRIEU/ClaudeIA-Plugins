#!/usr/bin/env python3
"""Briques HTML pour les notes d'état FMG (nations), modèle en 4 couches.

Mise en page validée avec Florian le 7 décembre 2026 (exemple : Mshiris). Elle n'emploie que le
sous-ensemble de HTML que l'éditeur de notes de FMG accepte : balises
`div span table tbody tr td h3 p br em strong ul li a`, et dans `style` seulement `color`,
`background-color`, `font-size`, `font-weight`, `padding`, `margin`, `border`, `border-collapse`,
`width`.

Les règles de contenu (4 couches, règle d'inertie, chiffres vivants, échelle de tendance, lois,
scène politique) sont dans `references/notes-etats.md` : lis-les avant d'écrire une note.

Ce module ne contient AUCUNE donnée de monde, sauf la démonstration : les noms, les chiffres et le
lore viennent de l'appelant (un script de travail).

Usage en bibliothèque (depuis un script placé à côté, ou après `sys.path.insert`) :

    from notes_etat import *
    html = entete([...]) + legende("...") + titre("Vue d'ensemble") + ...

Démonstration (reconstruit la note validée de Mshiris) :

    python3 notes_etat.py --demo > mshiris.html
"""
from __future__ import annotations

import html as _html

BLEU = "#1f3a5f"
GRIS_BORD = "#888888"
FOND_ENCART = "#f4f6f7"
FOND_ENTETE = "#d9d9d9"
SURLIGNE = "#fff2a8"   # surlignage des mentions « Idéologique »
NB = " "

# Couleurs des pastilles de position (scène politique) et des relations (diplomatie)
POSITIONS = {
    "pouvoir": ("#2e7d32", "au pouvoir ou allié du gouvernement"),
    "opposition": ("#e67e22", "opposition légale"),
    "reprimee": ("#c0392b", "opposition réprimée"),
    "toleree": ("#7f8c8d", "tolérée, sans pouvoir"),
}
RELATIONS = {
    "amis": "#2c6e9b",
    "mefiance": "#e67e22",
    "guerre": "#c0392b",
    "neutre": "#7f8c8d",
}
# Palette des barres : contrastée, sans rouge (réservé aux alertes)
PALETTE = ["#2c6e9b", "#1b7f79", "#8a6d1d", "#2e7d32", "#6a3d9a", "#555555", "#b35806", "#4a6fa5"]


def esc(texte) -> str:
    """Échappe & < > dans un texte inséré."""
    return _html.escape(str(texte), quote=False)


# --- Blocs de base -----------------------------------------------------------------------------

def titre(texte: str) -> str:
    """Bandeau de section (h3 bleu). Titres en texte simple, sans émoji."""
    return (f'<h3 style="background-color:{BLEU};color:#ffffff;padding:4px 8px;font-size:15px;'
            f'font-weight:bold;margin:16px 0 6px">{esc(texte)}</h3>')


def encart(contenu: str) -> str:
    return f'<div style="border:1px solid {GRIS_BORD};padding:8px;background-color:{FOND_ENCART}">{contenu}</div>'


def legende(contenu_html: str) -> str:
    """Petite légende grise en italique sous un bloc (contenu déjà en HTML)."""
    return f'<p style="font-size:12px;color:#555555;margin:3px 0 0"><em>{contenu_html}</em></p>'


def espace() -> str:
    return f'<div style="padding:3px 0">{NB}</div>'


def badge(texte: str, fond: str = "#555555") -> str:
    return (f'<span style="color:#ffffff;background-color:{fond};padding:0 6px;font-weight:bold">'
            f'{esc(texte)}</span>')


def pastille(couleur: str) -> str:
    return f'<span style="color:{couleur};font-weight:bold">●</span>'


def barre(pct: float, couleur: str, echelle: float = 1.5) -> str:
    """Pourcentage suivi d'une barre colorée (espaces insécables, ~`echelle` par %)."""
    largeur = max(1, round(pct * echelle))
    valeur = f"{pct:g}".replace(".", ",")
    return (f'{valeur} %<br><span style="background-color:{couleur};font-size:9px">'
            f'{NB * largeur}</span>')


def ideologique() -> str:
    """Mention surlignée placée sous le nom d'un groupe défini par une idée plutôt que par un milieu."""
    return f'<span style="background-color:{SURLIGNE};padding:0 4px"><em>Idéologique</em></span>'


def tableau(lignes: list[list[str]], largeurs: list[str | None] | None = None) -> str:
    """Tableau dont la première ligne sert d'en-tête (td gras sur fond gris, pas de th).
    Les cellules sont du HTML déjà échappé."""
    largeurs = largeurs or [None] * len(lignes[0])
    out = ['<table style="border-collapse:collapse;width:100%"><tbody>']
    for i, ligne in enumerate(lignes):
        out.append("<tr>")
        for cellule, largeur in zip(ligne, largeurs):
            st = f"border:1px solid {GRIS_BORD};padding:4px;"
            if i == 0:
                st += f"background-color:{FOND_ENTETE};font-weight:bold;"
            if largeur:
                st += f"width:{largeur};"
            out.append(f'<td style="{st}">{cellule}</td>')
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def tableau_texte(lignes: list[list[str]], largeurs=None) -> str:
    """Comme `tableau`, mais échappe chaque cellule (texte brut)."""
    return tableau([[esc(c) for c in l] for l in lignes], largeurs)


# --- Blocs propres aux notes d'état ------------------------------------------------------------

def entete(lignes: list[tuple[str, str]]) -> str:
    """Encart d'identité : liste de (libellé, valeur HTML)."""
    corps = "".join(
        f'<tr><td style="padding:3px;width:28%;font-weight:bold;color:{BLEU}">{esc(l)}</td>'
        f'<td style="padding:3px">{v}</td></tr>' for l, v in lignes)
    return encart(f'<table style="border-collapse:collapse;width:100%"><tbody>{corps}</tbody></table>')


def scene_politique(groupes: list[dict]) -> str:
    """Tableau de la scène politique.

    Chaque groupe : {"nom", "ideologique": bool, "orientation", "poids": %, "tendance": "↑+",
    "position": clé de POSITIONS, "couleur": couleur de la barre}.
    Les poids doivent faire 100 % ; on trie par poids décroissant."""
    total = sum(g["poids"] for g in groupes)
    if round(total) != 100:
        raise ValueError(f"Les poids politiques font {total} %, pas 100 %.")
    lignes = [["Groupe", "Orientation", "Poids politique", "Tendance", "Position"]]
    for g in sorted(groupes, key=lambda g: -g["poids"]):
        nom = esc(g["nom"]) + (f"<br>{ideologique()}" if g.get("ideologique") else "")
        couleur, libelle = POSITIONS[g["position"]]
        lignes.append([nom, esc(g["orientation"]), barre(g["poids"], g["couleur"]),
                       esc(g["tendance"]), f'{pastille(couleur)} {esc(g.get("libelle_position", libelle.capitalize()))}'])
    return tableau(lignes, ["22%", "34%", "14%", "10%", "20%"])


def legende_scene() -> str:
    pastilles = " · ".join(f"{pastille(c)} {esc(l)}" for c, l in POSITIONS.values())
    return legende(pastilles + ". Tendance : ↑ hausse, ↓ baisse, → stable ; + ou − précise la vitesse "
                   "(↑++ : montée extrêmement rapide).")


def evenements(items: list[tuple[str, str | None, str]]) -> str:
    """Encart « Événements en cours » : liste de (titre, lien relatif ou None, résumé)."""
    li = []
    for t, lien, resume in items:
        nom = f'<a href="{_html.escape(lien)}">{esc(t)}</a>' if lien else esc(t)
        li.append(f"<li><strong>{nom}</strong> : {esc(resume)}</li>")
    return encart(f"<h3>Événements en cours</h3><ul>{''.join(li)}</ul>")


# --- Démonstration : Mshiris (note validée le 7 décembre 2026) ----------------------------------

def _demo() -> str:
    p = []
    p.append(entete([
        ("Régime", "Grand-duché de la foi d'Afin"),
        ("Souverain", "Grand-duc Obafemi II"),
        ("Gouvernement", "Cour d'Awga et banquiers de Ferevilia (créanciers)"),
        ("Capitale", "Awga"),
        ("Population", "0,38 million d'habitants · 12 villes"),
        ("Culture · Religion", "Yoruba · Foi d'Afin (dominantes)"),
        ("Rang de puissance", badge("Puissance mineure") + " <strong>n° 18 sur 23</strong> · indice 7,7"),
        ("Statut", badge("En guerre", "#c0392b") + " · État indépendant"),
    ]))
    p.append(legende("Situation en 1848 · chiffres lus sur la carte du 4 décembre 2026. Indice de puissance : "
                     "moyenne de la population, de la puissance militaire, des recettes et de l'industrie, "
                     "chacune rapportée à la première du monde (Ferevilia = 100)."))

    # Couche Structure
    p.append(titre("Vue d'ensemble"))
    p.append("<p>Mshiris est un petit grand-duché yoruba de la foi d'Afin, gouverné depuis le port d'Awga par "
             "le grand-duc Obafemi II. Le pouvoir est concentré autour du grand-duc et de sa cour, sans suffrage, "
             "mais l'économie est tournée vers le commerce. Le pays exporte du sucre, du cuir et du pétrole de "
             "lampe, et pratique le libre-échange avec Monilmaria et Mihuero.</p>")
    p.append("<p>Cette vocation commerciale donne du poids aux planteurs, aux négociants du port et à ceux qui "
             "avancent le crédit. La population est unanimement yoruba et fidèle à la foi d'Afin, qui a une place "
             "établie dans l'État.</p>")
    p.append(titre("Gouvernement et lois"))
    p.append("<p>Le grand-duc et sa cour légifèrent seuls : il n'y a ni suffrage ni assemblée.</p>")
    p.append(tableau_texte([
        ["Domaine", "Régime en vigueur", "Conséquence concrète"],
        ["Suffrage", "Aucun", "Le grand-duc décide seul ; aucun scrutin"],
        ["Pouvoir législatif", "Cour du grand-duc",
         "La cour, composée de nobles et de dignitaires nommés par le grand-duc, fait et applique les lois ; "
         "pas d'assemblée élue"],
        ["Recrutement militaire", "Armée permanente de métier, complétée par des levées en temps de guerre",
         "L'État entretient une petite armée en temps normal ; les levées sont exceptionnelles"],
        ["Commerce", "Libre-échange avec Monilmaria et Mihuero ; droit de base de 5 %",
         "Leurs marchands entrent librement ; les autres paient le droit de base"],
        ["Religion", "Religion d'État exclusive : Foi d'Afin, sans sévérité particulière",
         "La foi d'Afin est le seul culte reconnu et le clergé a sa place dans l'État"],
    ], ["22%", "38%", "40%"]))

    # Couche Dynamique politique
    p.append(titre("Scène politique"))
    p.append(scene_politique([
        dict(nom="Cour du grand-duc", orientation="Maintenir l'autorité d'Obafemi II, garder la main sur les "
             "finances, refuser toute tutelle étrangère", poids=30, tendance="→", position="pouvoir",
             libelle_position="Au pouvoir", couleur="#2c6e9b"),
        dict(nom="Négociants et armateurs d'Awga", orientation="Libre-échange avec Monilmaria et Mihuero, ports "
             "ouverts, droits bas, crédit abordable", poids=20, tendance="→", position="pouvoir",
             libelle_position="Soutient le gouvernement", couleur="#1b7f79"),
        dict(nom="Planteurs de sucre", orientation="Garder Ferevilia comme premier débouché du sucre et obtenir "
             "des relations commerciales apaisées avec lui", poids=16, tendance="→", position="pouvoir",
             libelle_position="Soutient le gouvernement", couleur="#8a6d1d"),
        dict(nom="Clergé d'Afin", orientation="Préserver la place de la foi d'Afin dans l'État et l'obéissance "
             "au grand-duc", poids=12, tendance="→", position="pouvoir",
             libelle_position="Soutient le gouvernement", couleur="#2e7d32"),
        dict(nom="Armée", orientation="Obtenir hommes, crédits et équipement pour vaincre Tseia plutôt que "
             "négocier la paix", poids=12, tendance="↑++", position="pouvoir",
             libelle_position="Soutient le gouvernement", couleur="#6a3d9a"),
        dict(nom="Partisans du protectorat ferevilien", ideologique=True, orientation="Banquiers et créanciers : "
             "obtenir la protection de Ferevilia et la garantie des dettes, au prix d'une part de souveraineté",
             poids=6, tendance="↑+", position="opposition", couleur="#555555"),
        dict(nom="Patriotes d'Awga", ideologique=True, orientation="Garder l'indépendance entière et renégocier "
             "la dette plutôt que céder la souveraineté", poids=4, tendance="↑", position="opposition",
             couleur="#b35806"),
    ]))
    p.append(legende_scene())

    # Couche Structure (suite)
    p.append(titre("Population et société"))
    p.append("<p>Mshiris n'a aucune minorité : une seule culture et une seule religion couvrent tout le territoire.</p>")
    p.append(tableau_texte([["Culture", "Part du territoire", "Statut"], ["Yoruba", "100 %", "Unanime"]],
                           ["30%", "18%", None]))
    p.append(espace())
    p.append(tableau_texte([["Religion", "Part du territoire", "Statut"], ["Foi d'Afin", "100 %", "Unanime"]],
                           ["30%", "18%", None]))
    p.append(titre("Économie"))
    p.append("<p><strong>Orientation :</strong> économie d'exportation à crédit.<br>"
             "<strong>Secteurs clés :</strong> sucre, cuir et pétrole de lampe d'Awga.<br>"
             "<strong>Atout durable :</strong> le port d'Awga.</p>")

    # Couche Conjoncture
    p.append(titre("Finances"))
    p.append("<p>Mshiris est en guerre contre le camp tseien, consacre 63 % de ses dépenses à l'armée et affiche "
             "un déficit de 16,5.</p>")
    p.append(tableau([
        ["Indicateur", "Valeur"],
        ["Recettes", "140,3 · 16e du monde"],
        ["Trésor (solde)", "−16,5 · 23e du monde · <strong>Déficit</strong>"],
        ["Corruption", "19 % des dépenses se perdent en route (22,3 détournés)"],
        ["Impôts", "taxe sur les ventes 4 % · capitation 13 %"],
        ["Dette et créanciers", "Dette croissante auprès des banquiers fereviliens"],
    ], ["28%", None]))
    p.append(espace())
    p.append(tableau([
        ["Dépenses", "Montant", "Part des dépenses"],
        ["Armée et marine", "84,4", barre(63, "#555555", 1)],
        ["Cour et clergé", "20,5", barre(15, "#2c6e9b", 1)],
        ["Administration", "16,7", barre(12, "#6a3d9a", 1)],
        ["Travaux et infrastructures", "12,9", barre(10, "#8a6d1d", 1)],
    ], ["34%", "18%", None]))
    p.append(titre("Forces armées"))
    p.append("<p><strong>3 013 hommes</strong> (environ 0,8 % de la population) · 19e armée du monde · "
             "4 régiments · 2 formations navales (7 unités navales) · 63 % des dépenses.<br>"
             "Armée mobilisée contre le camp tseien, avec une petite marine.</p>")
    p.append(titre("Diplomatie"))
    p.append(tableau([
        ["Relation", "États", "Mesure commerciale"],
        [f'{pastille(RELATIONS["amis"])} Relations amicales', "Monilmaria, Mihuero", "Droits nuls"],
        [f'{pastille(RELATIONS["mefiance"])} Méfiance', "Ferevilia, Pupoupia, Kuakahia", "Droits majorés à 20 %"],
        [f'{pastille(RELATIONS["guerre"])} En guerre contre', "Tseia, Amaia, Kuilaumia, Rudia", "Embargo"],
    ], ["30%", "40%", None]))
    p.append(titre("Atouts et fragilités"))
    p.append(tableau_texte([
        ["Atouts", "Fragilités"],
        ["Port d'Awga", "Trésor en déficit"],
        ["Exportations de sucre et de pétrole de lampe", "Dépenses militaires très élevées"],
        ["Appui de Ferevilia", "Dette envers les banquiers fereviliens"],
        ["", "Risque de protectorat"],
    ], ["50%", "50%"]))
    p.append(titre("Climat"))
    p.append("<p>Tendu : la guerre pèse sur les finances et la peur d'un protectorat ferevilien grandit à Awga.</p>")

    # Couche Événements
    p.append(evenements([("La guerre des deux empires", "evenements/guerre-des-deux-empires.md",
                          "attaqué par Tseia, Mshiris combat le camp tseien aux côtés de Ferevilia.")]))
    return "".join(p)


if __name__ == "__main__":
    import sys

    choix = {"--demo": _demo}
    fonction = next((f for opt, f in choix.items() if opt in sys.argv), None)
    if fonction is None:
        print(__doc__)
    else:
        from _common import bootstrap

        bootstrap()
        from fmg.fmg_rules import is_safe_html

        sortie = fonction()
        print(sortie)
        print("\nHTML accepté par la bibliothèque :", is_safe_html(sortie), file=sys.stderr)
