---
name: planche-uniformes
description: Dessine des planches d'uniformes militaires de worldbuilding (drapeau, titre, encart de lore, armes légendées, rangée de soldats de face étiquetés par unité et par rôle), dans le style des fiches de r/MilitaryWorldbuilding, en PNG et SVG. Déclencher dès que Florian tape /planche-uniformes ou /uniformes, ou demande une planche, une fiche ou une image d'uniformes, de soldats, de régiments ou d'une armée fictive ou historique, par exemple “ fais les uniformes de cette nation ”, “ dessine l'infanterie de X ”, “ une planche comme sur Reddit ”, “ ajoute un cuirassier ”, “ change la couleur des vestes ”. Couvre du Moyen Âge à la science-fiction. Un drapeau seul, des armoiries ou des variantes de pavillon → skill drapeaux. Ne pas utiliser pour rédiger un prompt destiné à un générateur d'images (c'est /prompt-image), ni pour les icônes .dds.
---

# Planche d'uniformes

**Version 1.7.1** (23 déc. 2026) : inventaire obligatoire des pièces manquantes avant de dessiner. 1.7.0 : une arme conçue avec le skill `armurerie` se porte par sa fiche (`"arme": {"fiche": …}`) ; crosses affinées à la poignée, avec un creux pour le pouce ; tambour de mitraillette vu par la tranche. 1.6.0 : toutes les armes redessinées, quatre fusils et dix armes blanches de plus, versions ornées, postures naturelles pour les armes blanches, lot des deux guerres mondiales, casques refaits. 1.5.0 : six casques étanches gothiques. 1.4.0 : bras pliés et cinq façons de porter une arme longue. 1.3.1 : armes à l'échelle du soldat. 1.3.0 : lot « science-fiction gothique » (façon 40K : armures, masques, armes laser, tenues de jungle, désert, hiver, vide). 1.2.0 : le drapeau a son propre skill (`drapeaux`), une planche peut reprendre sa fiche ; étendard porté vu du bon côté. 1.1.0 : rangé dans le plugin gmworlds, lecture facultative des fiches d'État de `moteur/`. 1.0.0 : première version.

Une planche se décrit dans une **fiche JSON** ; `scripts/planche.py` assemble des pièces vectorielles et produit le PNG et le SVG. Ne pas dessiner les soldats à la main : la bibliothèque garantit que les proportions, les traits et les alignements restent identiques d'une planche à l'autre.

```bash
python3 scripts/planche.py fiche.json -o "Nation 1809.png"   # planche (PNG + SVG à côté)
python3 scripts/planche.py --liste [coiffe|veste|jambes|equipement|insignes|arme]   # pièces, options, valeurs par défaut
python3 scripts/planche.py --catalogue catalogue.png         # aperçu dessiné de toutes les pièces
```

Rendu PNG : `rsvg-convert`, sinon `cairosvg` (`pip install cairosvg --break-system-packages`), sinon Chrome. Pillow sert à mesurer le texte.

## Déroulé

1. **Réunir la matière** : nation, époque, couleurs, 4 à 6 rôles, lore. Ce que Florian n'a pas précisé, l'inventer de façon cohérente et le signaler en une ligne ; ne poser une question que si l'époque ou la nation est impossible à deviner. Si la nation vient de son lore, reprendre ses noms et ses faits tels quels.
2. **Lancer `--liste`** avant d'écrire la fiche : c'est la référence exacte des options. Partir de l'exemple le plus proche dans `exemples/` : `medieval`, `empire_1809`, `guerre_1940`, `colonie_2380`, `regiments_gothiques`, `uniformes_1914_1918`, `uniformes_1939_1945_a` et `_b` (24 tenues historiques à reprendre ou à mélanger), `chefs_et_legendes` (armes ornées).
3. **Inventaire des pièces, avant toute fiche.** Comparer chaque élément demandé (coiffe, veste, jambes, équipement, insigne, arme) à `--liste` et donner le résultat à Florian :
   - ✅ **existe** : la pièce du catalogue ;
   - 🟡 **approchant** : la pièce la plus proche, et ce qui diffère (« `casque_plat`, mais sans le bord relevé ») ;
   - ❌ **manque** : rien de proche.

   Tout est ✅ : le dire en une ligne et continuer sans attendre. Sinon, s'arrêter et demander, pour chaque 🟡 et ❌ : prendre l'approchant, créer la pièce ou s'en passer. **Ne jamais remplacer une pièce en silence** : une substitution non signalée trompe Florian sur ce qu'il regarde. Lire les options avant de conclure (`modele`, `couvre_nuque`, `patte`…) : une pièce absente par son nom existe souvent par une option. Une arme absente se dessine avec `armurerie`.

   Pour créer une forme nouvelle (casque, manteau, armure), conseiller Opus si le modèle en cours est plus léger ; une petite variante d'une pièce existante passe avec Sonnet. Si personne ne peut répondre (tâche planifiée), prendre l'approchant et l'écrire en tête du résultat.
4. **Écrire la fiche**, générer, corriger les lignes `⚠` (option ignorée = faute de frappe ou option inexistante).
5. **Regarder le PNG** en entier, puis agrandir une zone en cas de doute. Vérifier : silhouettes distinctes, contraste entre veste, équipement et cuir, texte lisible, rien de coupé au bord, emblème non caché par l'arme.
6. **Livrer le PNG**, en rappelant les approchants utilisés. Garder la fiche JSON : une retouche (“ passe les parements en vert ”) se fait dans la fiche, puis on régénère. Joindre le SVG ou le JSON si Florian veut retoucher lui-même.

## Nation issue d'une carte gmworlds

Si la nation est un État d'un monde qui a un dossier `moteur/`, lire sa fiche `moteur/etats/{id}-{slug}.json` avant d'inventer (lecture seule, ne jamais écrire dans `moteur/`) :

- `identite` (`nomComplet`, `forme`) → titre ; `militaire` (`recrutement`, `doctrine`, `equipement`, `marine`) et `forces.emploi` → choix des rôles et du matériel ; `synthese`, `diplomatie.strategie` → texte de lore.
- `moteur/index.json` › `carte.annee` et `profils` → époque des uniformes.
- Le drapeau et les couleurs ne sont pas dans la fiche : reprendre la fiche du skill `drapeaux` si elle existe, sinon ceux que donne Florian, sinon les proposer comme invention.

Sans `moteur/`, le skill fonctionne seul, pour n'importe quelle nation.

## Structure de la fiche

```json
{
  "titre": "NOM DE LA NATION",
  "soustitre": "facultatif",
  "texte": "2 ou 3 phrases de lore, 25 à 45 mots.",
  "palette": {"nuit": "#26375e", "aurore": "#d9822b"},
  "drapeau": {"type": "bandes", "couleurs": ["nuit", "blanc", "aurore"], "emblemes": [{"type": "soleil", "couleur": "or", "taille": 0.3, "x": 0.5, "y": 0.5}]},
  "armes": [{"type": "fusil", "nom": "Fusil Mle 1936"}],
  "insignes_planche": [{"type": "eclair", "couleur": "or", "fond": "noir", "nom": "Transmissions"}],
  "defauts": {"veste": {"type": "vareuse", "couleur": "nuit"}, "jambes": {"type": "culotte", "couleur": "nuit"}},
  "modeles": {"troupe": {"arme": "fusil", "equipement": ["ceinturon", "bretelles", "cartouchieres"]}},
  "soldats": [
    {"modele": "troupe", "unite": "1er régiment « Les Lions »", "role": "Infanterie", "coiffe": "casque_crete", "visage": ["moustache"]}
  ]
}
```

- **Raccourci** : `"arme": "fusil"` équivaut à `{"type": "fusil"}`. Vaut pour toutes les pièces.
- **Héritage** : `defauts`, puis `modeles`, puis le soldat. Deux dictionnaires du même type se complètent ; un type différent repart de zéro (redonner alors la couleur). Les listes (`equipement`, `insignes`, `visage`) sont remplacées, pas fusionnées. `null` retire une pièce.
- **Champs d'un soldat** : `unite`, `role`, `coiffe`, `veste`, `jambes` (avec `chaussures`), `equipement`, `insignes`, `arme` (une ou une liste), `visage`, `cheveux` (couleur ou `chauve`), `peau`, `gants` (couleur), `crispins`.
- **Visage** : moustache, moustache_large, barbe, barbe_longue, favoris, bouc, lunettes, lunettes_soleil, lunettes_protection, masque_gaz, masque_acier, respirateur, foulard, cagoule, cicatrice, bandeau_oeil, oeil_bionique. Pas d'yeux ni d'expression : c'est la signature du style.
- **Port de l'arme** (`porte`), positions choisies par Florian :
  - `pied` : crosse au sol (défaut des fusils) ; parade, infanterie de ligne ;
  - `bretelle` : à l'épaule, main sur la sangle ; marche, éclaireur, tireur ;
  - `dos` : en travers du dos, bras libres ; médecin, artilleur, radio, uniforme décoré à montrer ;
  - `patrouille` : à deux mains, canon bas (défaut des armes d'assaut) ; fantassin, sapeur ;
  - `port_haut` : à deux mains, canon haut ; assaut, troupe de choc, une ou deux par planche au plus ;
  - `main` : pistolet, ou arme à feu courte canon vers le bas.
- **Port d'une arme blanche** (`porte`), choisi par Florian ; sans précision, le script décide selon l'arme :
  - `pommeau` : au fourreau, main posée sur le pommeau (défaut des lames) ; officier au repos ;
  - `sol` : pointe entre les pieds, deux mains sur le pommeau ; garde d'honneur, chef ;
  - `canne` : pointe au sol sur le côté, une main dessus ; officier détendu ;
  - `garde` : arme relevée vers l'épaule, à deux mains (une seule pour une lame courte) ; combattant, un ou deux par planche ;
  - `dos` : en travers du dos, poignée au-dessus de l'épaule ; seulement sur demande ;
  - `fourreau` : à la ceinture, bras libres ; choisi seul si une autre arme occupe la main. Une hache ou une masse se passe alors dans la ceinture ;
  - `main` : arme sortie, posture automatique (épée au sol, sabre en appui, hache et arme courte en garde).

  Une arme trop courte pour toucher le sol passe d'elle-même en `garde` ; un `bouclier` impose une seule main.
- **Arme sur mesure** (skill `armurerie`) : `{"fiche": "corbeau", "porte": "port_haut"}`, dans `arme` comme dans `armes`.
  - `fiche` : nom d'un concept de `lore-perso` (`concepts/armes/<nom>/`), ou chemin d'un `arme.json` relatif à la planche ;
  - `habillage` : nom d'un habillage de la fiche (nation, couleurs) ; `couleurs` : `{"chene": "noir"}` pour recolorer sans toucher au modèle ;
  - `baionnette` ou un autre groupe de la fiche : `true` pour l'ajouter.
  - Une arme nommée ou importante pour le lore mérite sa fiche ; le catalogue suffit pour les autres.
- **Mélanger les positions** : trois ou quatre par planche selon les rôles, car tout le monde en `patrouille` cacherait les uniformes. Un `bouclier` impose `main` aux armes à feu. Avec `bretelle`, `dos`, `patrouille` et `port_haut`, la baïonnette du fusil et du mousquet est retirée sauf `"baionnette": true`.
- **Armes ornées** : `"orne": true` sur une arme blanche, réservé aux généraux, chefs et personnages de légende (un ou deux par planche). C'est la **même arme en plus belle** : même lame, mêmes proportions, garde dorée, gravure, petite gemme. Régler `garde`, `poignee`, `gemme`. Florian refuse qu'une version ornée change la nature de l'arme (pas de lame élargie, de pointe fourchue ni de second tranchant). Pas de version ornée pour `pelle` et `massue`.
- **Couvre-nuque** : `"couvre_nuque": couleur` sur n'importe quelle coiffe.
- **Lunettes relevées** : `"lunettes": couleur` sur n'importe quelle coiffe (`hauteur_lunettes` pour les descendre ou les monter).
- **Jambes** : `renforts` (empiècements de cuisse), `genouilleres`, `jambieres` (plaques de tibia) s'ajoutent à tout pantalon.
- **Étendard** : l'arme `etendard` reprend seule le drapeau de la planche.
- **Couleurs** : `#rrggbb`, nom de palette, ou motif : `{"camo": ["#..", "#..", "#.."], "style": "pixel", "taille": 1}` (`style` : taches par défaut, `pixel` ou `eclats`), `{"rayures": [..], "largeur": 12}`, `{"tartan": [..]}`, `{"mailles": "acier"}`.
- **Drapeau**, deux possibilités :
  - reprendre une fiche du skill `drapeaux` : `"drapeau": "valmorene.json"`, ou `"valmorene.json#Pavillon de guerre"` pour une variante. Chemin relatif à la fiche de la planche. Les noms de sa palette deviennent utilisables pour les uniformes. À préférer dès que la nation a déjà son drapeau : tout reste identique d'une image à l'autre ;
  - le décrire sur place, avec les mêmes clés : `type` (uni, bandes, bandes_verticales, croix, croix_nordique, sautoir, ecartele, diagonale, rayons, gironne, damier), `couleurs`, `emblemes`, etc. Sans `ratio`, il remplit le cadre.
- **Emblème** absent de la liste : tracé SVG, `{"type": "loup", "chemin": "M…Z"}`, dans un cercle de rayon 1 centré sur 0,0.
- **Nombre de soldats** : 4 à 6 idéalement ; de 8 à 14, deux rangées (`par_rangee` pour forcer).

## Régiments de science-fiction gothique (façon 40K)

Un régiment = **un monde d'origine + une référence historique + un détail étrange**. Combinaisons de départ, à varier :

| Milieu ou rôle | Pièces |
|---|---|
| Jungle, monde hostile | chapeau à `bord_releve`, bob ou bandana, bras_de_chemise ou debardeur, treillis à éclats, fusil_pompe |
| Désert | chech, capote claire à `pans_releves`, bandes_molletieres, fusil_laser long |
| Hiver | chapka ou papakha, veste_matelassee, bottes_souples, grenades à manche |
| Ruche, atmosphère toxique | casque_joues, masque_gaz + boitier_respirateur, combinaison à `anneaux` |
| Vide spatial | un casque `vide_…` (voir ci-dessous), combinaison à `anneaux`, carapace, jambieres |
| Saut, infiltration | harnais_saut, capuche + respirateur, fusil_laser court |
| Assaut lourd | plastron_tranchee, masque_acier, bouclier, massue |
| Sapeur | reservoirs, tablier de cuir, lance_flammes |
| Parade, vieille noblesse | mitre ou shako, tunique à `patte`, epaulettes, tabard |
| Officier, prévôt | bicorne, casquette ou mitre, justaucorps ou tunique, cape, sabre, pistolet_laser |

**Casques étanches** : Florian veut des silhouettes très différentes d'un régiment à l'autre. Choisir selon l'histoire du régiment, et ne pas donner le même à deux régiments d'une même planche :

| Casque | Aspect | Convient à |
|---|---|---|
| `vide_combat` | casque de troupe, visière bandeau, respirateur | troupe régulière, allure militaire (le préféré de Florian) |
| `vide_meurtriere` | heaume blindé, fente lumineuse | abordage, infanterie lourde |
| `vide_hublots` | deux lentilles, tuyaux, laiton | vieux matériel, monde-forge, mineurs |
| `vide_ogive` | cathédrale, visière en vitrail | croisés, garde d'élite, sergent |
| `vide_grille` | hublot barré, collerette boulonnée | ouvriers, forçats |
| `vide_mortuaire` | capuche, masque d'acier en crâne | fanatiques, unité punitive |

Tous acceptent `couleur`, `garniture`, `visiere` et `insigne`. `casque_scaphandre`, plus moderne, va à la science-fiction classique.

Quand Florian cite un régiment officiel, s'en tenir à l'inspiration : composer un régiment **à lui** (nom, couleurs, emblème, silhouette différents), en partant de la même source historique. Ne pas reproduire l'uniforme, l'aigle ou les insignes d'un régiment ou d'une faction de Games Workshop, et le lui dire en une phrase. Pour ses propres unités, lire d'abord le lore personnel du skill `warhammer40k-lore`.

## Les deux guerres mondiales

Les 24 tenues des exemples servent de base à une armée historique ou à une nation fictive (reprendre une coupe, changer drap, insignes et coiffe). Repères :

| Pays | Pièces qui le font reconnaître |
|---|---|
| Allemagne | `casque_acier` (`"modele": "1916"` avec ergots, `"1935"` par défaut), vareuse feldgrau, étui `boite_masque` ; parachutiste : `casque_para` + `blouse_saut` à éclats |
| France | `casque_crete`, capote à `pans_releves` ; bleu horizon à partir de 1915, kaki en 1940 |
| Royaume-Uni | `casque_plat`, équipement de toile ; parachutiste : béret bordeaux + `blouse_saut` à taches |
| États-Unis | `casque_plat` en 1918, `casque_rond` en 1944, guêtres de toile, blouson |
| Russie, URSS | `papakha` en 1916, `casque_bol` ou `chapka` en 39-45, `gymnasterka`, bottes, `couverture` roulée ; pattes d'épaule à partir de 1943 |
| Italie | gris-vert, col ouvert ; bersaglier : `casque_bol` `"modele": "italien"` avec `plumes` ; Ardito : fez noir et poignard |
| Japon | casquette souple à étoile et `couvre_nuque`, ou `casque_bol` `"modele": "japonais"` |
| Autres | Pologne `rogatywka`, Empire ottoman `kabalak`, équipage de char `casque_tankiste`, neige `blouse_saut` blanche + capuche |

Pour une tenue réelle, vérifier l'année et les détails par une recherche avant de l'affirmer. Aucun insigne nazi (croix gammée, runes SS) : laisser l'emplacement vide ou mettre un emblème neutre. Les armes sont des modèles génériques, pas des copies de modèles réels.

## Ce qui fait une bonne planche

- **Une couleur nationale commune, un écart par soldat.** Mettre le drap dans `defauts`, puis distinguer chacun par la coiffe, l'équipement ou un détail de grade. Six soldats identiques, ou six sans lien, ratent le but.
- **Reprendre les couleurs du drapeau** en petites touches : revers, parements, cocarde, pattes d'épaule.
- **Assourdir les draps** (saturation basse), réserver les tons vifs aux insignes. Dans les tons sombres, éclaircir un peu le drap : sous `#303030`, les traits noirs disparaissent.
- **Hiérarchie lisible** : officier avec bottes, gants, étui ou sabre et médailles ; troupe avec sac, cartouchières et fusil.
- **Cohérence d'époque** : habit et shako vers 1810, tunique et képi vers 1870, vareuse et bandes molletières vers 1914-1940, treillis et gilet après 1980. Un mélange doit être voulu par le lore.
- **Noms d'unités** : numéro + type + surnom entre guillemets ; varier les numéros. Une langue fictive peut servir pour le surnom (grec et cyrillique pris en charge).

## Limites à dire franchement

Personnages debout, de face, jambes droites ; seuls les bras changent, selon le port de l'arme ; pas d'animaux ni de véhicules. Le style est proche de celui des planches Reddit, mais les pièces sont originales : ne pas chercher à recopier la planche d'un autre auteur, un personnage connu ou un logo. Pas de symboles haineux réels.

## Ajouter une pièce

Quand aucune pièce ne convient, lire `references/ajouter-piece.md`, puis coder la pièce dans une copie du skill. Si elle est réussie et réutilisable, proposer à Florian une mise à jour du skill (version à incrémenter).
