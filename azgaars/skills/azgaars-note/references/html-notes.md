# Le HTML des notes FMG : règles complètes et briques

Texte complet de la section « Le HTML des notes » du SKILL.md de `azgaars-note`. Lire la section utile (outil Read avec `offset` et `limit`).

L'éditeur de notes de FMG est un éditeur de texte enrichi (pas du Markdown) qui stocke du HTML. Tout ce qui suit a été **testé et validé dans FMG** (banc d'essai du 15 novembre 2026) : titres 1 à 6, gras, italique, souligné, barré, exposant, indice, code, couleurs de texte et de fond, polices, tailles, alignements, listes imbriquées, retraits, citation, liens, image intégrée, tableaux avec cellules fusionnées, caractères spéciaux, séparateurs, encadrés.

## Autorisé

- **Balises** : `p div br hr span strong b em i u s strike a img ol ul li blockquote code h1 h2 h3 h4 h5 h6 sub sup table tbody tr td`
- **Attributs** : `href src alt title style colspan rowspan`
- **Liens** : `https://`, `http://`, `mailto:`, ou relatifs (ex. `evenements/guerre-des-deux-empires.md`).
- **Images** : `https://…` ou intégrées en `data:image/png|jpeg|gif|webp;base64,…`.
- **Mise en forme** : tout passe par `style` : `color`, `background-color`, `font-family`, `font-size`, `font-weight`, `text-align`, `margin-left`, `padding`, `border`, `border-collapse`, `width`, `max-width`.

## Refusé (la bibliothèque rejette tout le lot)

- Balises `th thead tfoot font mark pre details summary center figure section`, ainsi que `script style iframe object embed svg math template form link meta base`.
- Attributs `class`, `id`, `target` et tout attribut d'événement (`onclick`…). Un lien ne peut donc pas forcer l'ouverture dans un nouvel onglet.
- Dans `style` : `url(`, `expression(`, `@import` (donc pas d'image de fond).
- Images SVG, commentaires `<!-- -->`, liens `javascript:` ou `data:text/`.

## Règles de rédaction

- **En-tête de tableau** : pas de `th`. Simule-le avec une première ligne de `td` en gras sur fond gris.
- **Images** : peu nombreuses et légères. Réduis à 760 px de large au plus, PNG optimisé ou JPEG ; une capture pèse environ 50 Ko et alourdit la carte d'autant. Ajoute `style="max-width:100%"` et un `alt`.
- **Couleurs** en HEX (`#c0392b`). Garde un contraste lisible ; réserve le rouge aux alertes.
- **Textes hors notes** (noms, formes, types de marqueur, libellés) : jamais de `<`, `>`, `"` ni d'entité HTML.
- **Événements** : leur note est du HTML comme les autres. Écrire la note d'un événement généré le rend « à Florian » (FMG retire `auto`) : il n'est alors plus supprimé ni réécrit par FMG. L'ancienne chronique en texte brut (`set_chronicle_entry`) n'existe plus depuis FMG 1.159.0.
- **Échappe** `&`, `<`, `>` dans le texte inséré (`html.escape(texte, quote=False)`).
- Langue des textes : celle du monde (le français pour Florian, sauf demande contraire).

## Briques réutilisables

```python
import base64, html, io

TD  = 'style="border:1px solid #888888;padding:4px"'
TDH = 'style="border:1px solid #888888;padding:4px;background-color:#d9d9d9;font-weight:bold"'

def tableau(entete, lignes):
    h = "".join(f"<td {TDH}>{c}</td>" for c in entete)
    corps = "".join("<tr>" + "".join(f"<td {TD}>{c}</td>" for c in l) + "</tr>" for l in lignes)
    return f'<table style="border-collapse:collapse;width:100%"><tbody><tr>{h}</tr>{corps}</tbody></table>'

def encart(contenu, fond="#f4f6f7"):
    return f'<div style="border:1px solid #888888;padding:8px;background-color:{fond}">{contenu}</div>'

def badge(texte, couleur="#ffffff", fond="#555555"):
    return f'<span style="color:{couleur};background-color:{fond};padding:0 4px">{texte}</span>'

def image(chemin, alt, largeur=760):
    from PIL import Image
    im = Image.open(chemin).convert("RGB")
    if im.width > largeur:
        im = im.resize((largeur, round(im.height * largeur / im.width)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f'<img src="data:image/png;base64,{b64}" alt="{html.escape(alt)}" style="max-width:100%">'
```

Pour une note d'état, utilise les briques de `scripts/notes_etat.py` (en-tête, bandeaux, scène politique, mention « Idéologique » surlignée, barres, pastilles, encart d'événements). Pour une formation, celles de `scripts/notes_formation.py`.
