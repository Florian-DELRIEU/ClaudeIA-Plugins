# symbol.army — exporter un symbole pour le convertisseur

symbol.army (gs-soft AG, moteur « MSS ») est l'éditeur de symboles militaires utilisé par Florian ; map.army est l'outil de cartographie du même éditeur. Doc consultée le 6 nov. 2026 : https://www.symbol.army/doc/en/

## Ce qu'il faut savoir

- Standards : MIL-STD-2525C / APP-6 en SIDC **alphabétiques** (15 caractères). orbat-mapper travaille en 2525D/APP-6D (20 chiffres) : le SIDC affiché par symbol.army ne se recopie pas tel quel. Le convertisseur demande l'entité 2525D (`--entity`), à choisir avec `sidc_lookup.py`.
- Mode **Extended** (options générales) : tous les symboles du mode international plus les symboles nationaux suisses. C'est là que Florian compose des icônes plus détaillées.
- Formats d'export (options *Export Format*) : **SVG**, EMF, XAML, PNG… Taille réglable. Le SVG par défaut fait 250 × 150 (viewBox 5000 × 3000).
- Le partage par URL encode le symbole et ses modificateurs : pratique pour retrouver un symbole et le modifier.

## Réglages recommandés avant l'export SVG

| Réglage (options *Symbol Format* > *1-Point Symbols*) | Valeur | Pourquoi |
|---|---|---|
| Affiliation | **Friend** | Le convertisseur attend le cadre rectangulaire ami ; les autres cadres sont générés |
| Échelon, modificateurs, textes | aucun | Les marques d'échelon sont générées pour chaque variante |
| *Show Shadow* | décoché (conseillé) | L'ombre est retirée de toute façon, mais un fichier propre est plus sûr |
| *Symbol Filled* | coché | Sans effet sur l'icône extraite |
| *Colored* | coché | Idem |
| Format d'export | **SVG** | Seul format accepté par le convertisseur |

## Structure du SVG exporté (ce que lit le convertisseur)

- `<dc:description>MSS/MilX-Export to SVG</dc:description>` : signature vérifiée.
- `<g><use xlink:href="#eg0" style="filter:url(#ef0)"/></g>` : l'ombre portée, retirée.
- `<g id="eg0">` : le symbole.
  - Premier élément : le **cadre** (`<rect … class="ss0">` pour un ami).
  - `<g mask="url(#cr0)">` : l'**icône**, découpée par un masque à la forme du cadre ami. Chaque enfant (`<g transform="matrix(…)">`) est un élément mesuré séparément (central ou traversant).
- `<style>` : classes `ss*` (formes pleines) et `ps*` (traits). Le convertisseur les préfixe et ajuste les épaisseurs de trait.

Licence : la FAQ de symbol.army ne dit rien des conditions d'utilisation des symboles exportés et renvoie à sa page *Legal*. À vérifier avant de diffuser des scénarios.
