# Format de la config (`CONFIG.json`)

Les chemins relatifs sont résolus depuis le dossier de la config. Les distances sur la carte sont en mètres, avec l'origine en haut à gauche et y vers le bas.

| Clé | Obligatoire | Sens | Comment la remplir |
|---|---|---|---|
| `largeur_km`, `hauteur_km` | non (10, 13) | Emprise de la carte | 10 × 13 km pour une bataille de corps d'armée ; 5 × 6,5 km pour un combat de division |
| `theme` | non (`gris`) | Palette | `ocre`, `olive`, `vert`, `gris`, `hiver` (choix : `guide-style.md`, § 3) ; le 4ᵉ argument du script la remplace |
| `graine` | non (1848) | Graine du tirage | La changer pour obtenir un autre terrain avec les mêmes données |
| `calage_lonlat` | oui | `[lon0, latN, k_lon, k_lat]` : pixel = ((lon − lon0)/k_lon, (latN − lat)/k_lat) | `calage_fmg.py MARKERS.geojson` (les marqueurs FMG portent à la fois lon/lat et x, y) |
| `m_par_px_fmg` | oui | Mètres par pixel de la carte FMG | Barre d'échelle de FMG : longueur en m divisée par sa longueur en px (Aganland : 100 km = 161,29 px, soit 620 m/px). Ne pas déduire l'échelle des lon/lat FMG, qui sont fictives |
| `riviere` | oui | `{geojson, id, nom}` | Export GeoJSON des rivières de FMG ; `id` ou `nom` de la rivière. Le nom est écrit le long du cours |
| `centre_px` | oui | Centre de la carte en pixels FMG | En général à côté de la ville, décalé pour garder la rivière dans le cadre |
| `ville` | oui | `{nom, x_px, y_px, taille}` | Ville FMG (CSV `burgs` du plugin azgaars). `taille` = nombre de maisons ; plus de 100 donne un bourg quadrillé avec une place |
| `villages` | non | Noms des villages générés (jusqu'à 12, du plus grand au plus petit) | Dans la langue de la culture FMG du lieu |
| `collines` | non | Liste de noms, ou de `{nom, x_km, y_km, hauteur_m, rayon_m}` | Sans position, des emplacements par défaut répartis sur la carte sont utilisés |
| `crete` | non | `[x_m, y_m, demi_largeur_m, demi_longueur_m, hauteur_m]` | Crête allongée nord-sud, utile pour un terrain clé |
| `bois` | non | Noms des plus grands bois, du plus grand au plus petit | Un bois sans nom n'est pas étiqueté |
| `hors_carte` | non | `[{nom, cap, km}]` : flèches au bord vers les villes voisines | `cap` en degrés depuis le nord et distance réelle, calculés depuis le CSV des villes : cap = atan2(dx, −dy), km = distance en px × m_par_px_fmg / 1000 |
| `cartouche` | non | `{titre, sous_titre, situation, credit}` | Repris par `poster.py` |

## Calcul des villes hors carte (exemple)

```python
import csv, math
CX, CY, MPX = 1134, 606, 620
for r in csv.DictReader(open('burgs.csv', encoding='utf-8')):
    dx, dy = float(r['x']) - CX, float(r['y']) - CY
    km = math.hypot(dx, dy) * MPX / 1000
    cap = (math.degrees(math.atan2(dx, -dy)) + 360) % 360
    print(r['name'], round(cap), round(km))
```

Garder 3 à 5 villes : la capitale, les villes les plus proches dans des directions différentes, et la ville d'où vient l'ennemi.

## Sorties de `carte_tactique.py`

- `PREFIXE_base.png` : terrain seul, sans texte.
- `PREFIXE_labels.png` : noms et flèches sur fond transparent, pour un calque séparé dans orbat-mapper.
- `PREFIXE_full_nolegend.png` : terrain et noms, sans cartouche.
- `PREFIXE_meta.json` : positions des villages, des collines, des ponts et des moulins, en mètres. Utile pour placer les unités ou écrire le récit.
- `PREFIXE_theme.json` : couleurs du thème, lues par `poster.py`.
