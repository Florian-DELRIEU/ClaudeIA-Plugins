---
name: gm-planche-uniformes
description: Dessine des planches d'uniformes militaires de worldbuilding (drapeau, titre, encart de lore, armes légendées, rangée de soldats de face étiquetés par unité et par rôle), dans le style des fiches de r/MilitaryWorldbuilding, en PNG et SVG. Déclencher dès que Florian tape /gm-planche-uniformes (ou /planche-uniformes, /uniformes), ou demande une planche, une fiche ou une image d'uniformes, de soldats, de régiments ou d'une armée fictive ou historique, par exemple “ fais les uniformes de cette nation ”, “ dessine l'infanterie de X ”, “ une planche comme sur Reddit ”, “ ajoute un cuirassier ”, “ change la couleur des vestes ”. Couvre du Moyen Âge à la science-fiction. Un drapeau seul, des armoiries ou des variantes de pavillon → skill gm-drapeaux. Ne pas utiliser pour rédiger un prompt destiné à un générateur d'images (c'est /prompt-image), ni pour les icônes .dds.
---

# Planche d'uniformes

**Version 1.11.1** (24 déc. 2026) : skill renommé `gm-planche-uniformes` (avant : `planche-uniformes`). 1.11.0 : 19 nouvelles pièces (veste de char, bonnet de marin, casque de vol, short, armes automatiques d'époque…) et 127 tenues des principales armées de 1914-1918 et 1939-1945. 1.10.0 : 27 tenues allemandes 1939-1945 (armée d'essai), recherche qui liste aussi les tenues au-delà des six premières. 1.9.0 : vestes découpées en éléments interchangeables (col, manches, poignets, fermeture, poches, bas) et bas de pantalon, 62 nouveaux ID. 1.8.2 : détentes remises dans le bon sens, pontets et leviers dessinés sous l'arme. 1.8.1 : crosses en bois redessinées en lignes droites. 1.8.0 : catalogue avec ID, fiches d'identité, recherche en langage courant, tenues prêtes. Historique complet dans le `CHANGELOG.md` du plugin.

Une planche se décrit dans une **fiche JSON** ; `scripts/planche.py` assemble des pièces vectorielles et produit le PNG et le SVG. Ne pas dessiner les soldats à la main : la bibliothèque garantit que les proportions, les traits et les alignements restent identiques d'une planche à l'autre.

```bash
python3 scripts/planche.py fiche.json -o "Nation 1809.png"   # planche (PNG + SVG à côté)
python3 scripts/planche.py --chercher "armée allemande années 1940"   # tenues prêtes, puis dix pièces au plus
python3 scripts/planche.py --fiche casque.acier.allemand-1935           # identité et réglages d'une pièce ou d'une tenue
python3 scripts/planche.py --apercu "casque 1916" -o apercu.png         # images avec l'ID sous chacune
python3 scripts/planche.py --index [casque|coiffe|veste|tenue…]         # tous les ID, en liste courte
```

Rendu PNG : `rsvg-convert`, sinon `cairosvg` (`pip install cairosvg --break-system-packages`), sinon Chrome. Pillow sert à mesurer le texte.

## Déroulé

1. **Réunir la matière** : nation, époque, couleurs, 4 à 6 rôles, lore. Ce que Florian n'a pas précisé, l'inventer de façon cohérente et le signaler en une ligne ; ne poser une question que si l'époque ou la nation est impossible à deviner. Si la nation vient de son lore, reprendre ses noms et ses faits tels quels.
2. **Chercher dans le catalogue** avec `--chercher`, une fois par armée ou par rôle, puis une fois par élément particulier. La recherche comprend le pays, l'époque (« 1916 », « années 40 », « Seconde Guerre mondiale », « XVe siècle »), le genre (science-fiction, gothique), l'emplacement et les mots-clés. Partir d'une **tenue** quand il en existe une, puis changer ce qui doit l'être. Ne pas lire les fichiers de `catalogue/` ni `--liste` en entier : la recherche suffit et coûte dix fois moins.
3. **Inventaire des pièces, avant toute fiche.** Pour chaque élément demandé, donner le résultat à Florian avec son ID :
   - ✅ **existe** : la pièce ou la tenue trouvée ;
   - 🟡 **approchant** : la pièce la plus proche, et ce qui diffère (« `casque.acier.britannique-1915`, mais sans le bord relevé ») ;
   - ❌ **manque** : rien de proche.

   Tout est ✅ : le dire en une ligne et continuer sans attendre. Sinon, s'arrêter et demander, pour chaque 🟡 et ❌ : prendre l'approchant, créer la pièce ou s'en passer. Joindre un `--apercu` quand Florian doit choisir à l'œil. **Ne jamais remplacer une pièce en silence** : une substitution non signalée trompe Florian sur ce qu'il regarde. Lire les réglages (`--fiche`) avant de conclure : une pièce absente par son nom existe souvent par un réglage. Une arme absente se dessine avec `armurerie`.

   Pour créer une forme nouvelle (casque, manteau, armure), conseiller Opus si le modèle en cours est plus léger ; une petite variante d'une pièce existante passe avec Sonnet. Si personne ne peut répondre (tâche planifiée), prendre l'approchant et l'écrire en tête du résultat.
4. **Écrire la fiche**, générer, corriger les lignes `⚠` (option ignorée = faute de frappe ou option inexistante).
5. **Regarder le PNG** en entier, puis agrandir une zone en cas de doute. Vérifier : silhouettes distinctes, contraste entre veste, équipement et cuir, texte lisible, rien de coupé au bord, emblème non caché par l'arme.
6. **Livrer le PNG**, en rappelant les approchants utilisés. Garder la fiche JSON : une retouche (“ passe les parements en vert ”) se fait dans la fiche, puis on régénère. Joindre le SVG ou le JSON si Florian veut retoucher lui-même.

## Nation issue d'une carte gmworlds

Si la nation est un État d'un monde qui a un dossier `moteur/`, lire sa fiche `moteur/etats/{id}-{slug}.json` avant d'inventer (lecture seule, ne jamais écrire dans `moteur/`) :

- `identite` (`nomComplet`, `forme`) → titre ; `militaire` (`recrutement`, `doctrine`, `equipement`, `marine`) et `forces.emploi` → choix des rôles et du matériel ; `synthese`, `diplomatie.strategie` → texte de lore.
- `moteur/index.json` › `carte.annee` et `profils` → époque des uniformes.
- Le drapeau et les couleurs ne sont pas dans la fiche : reprendre la fiche du skill `gm-drapeaux` si elle existe, sinon ceux que donne Florian, sinon les proposer comme invention.

Sans `moteur/`, le skill fonctionne seul, pour n'importe quelle nation.

## Catalogue : pièces, tenues, ID

Trois niveaux : la **pièce** (une forme), la **tenue** (une recette de pièces et de couleurs), la **planche** (des soldats en tenue). **Règle de tri de Florian** : la couleur change → un réglage ; la forme change → une autre pièce ; l'assemblage change → une autre tenue.

Un **ID** est unique et ne change jamais : `emplacement.famille.precision`, par exemple `casque.acier.allemand-1935`, `col.ouvert.revers`, `tenue.urss.tankiste-1943`. Le pays, l'époque et les mots-clés sont dans la fiche d'identité, pas forcément dans l'ID. S'en servir avec Florian : il peut dire « mets-lui `col.ouvert.revers` ».

```json
{"tenue": "tenue.allemagne.fantassin-1940",
 "coiffe": {"id": "coiffe.drap.calot", "couleur": "feldgrau"},
 "veste": {"col": "col.ouvert.revers", "manches": "manche.retroussee.coude"},
 "jambes": {"chaussures": "chaussure.guetre.courte"},
 "arme": "arme.automatique.mitraillette"}
```

- `tenue` se met sur un soldat, un modèle ou dans `defauts` ; tout ce qui est écrit à côté la modifie. Elle apporte aussi `role`, pas `unite`.
- Un ID remplace le nom interne partout (`"coiffe": "casque.fer.morion"`, listes d'équipement, insignes, visage, armes). Les anciens noms (`casque_crete`, `vareuse`…) marchent toujours.
- **Éléments interchangeables** : garder la tenue et ne changer qu'une partie. Chaque élément a son ID ; `--apercu manche` (ou `col`, `poignet`…) les montre tous.

  | Clé dans `veste` | ID | Exemples |
  |---|---|---|
  | `col` | `col.…` | droit, montant haut, rabattu, ouvert, fourrure, roulé, marin |
  | `manches` | `manche.…` | amples, raglan, à crevés, retroussées, courtes, à coudières |
  | `poignets` | `poignet.…` | parement droit, en pointe, à patte, mousquetaire, tricot, fourrure |
  | `fermeture` | `fermeture.…` | une rangée, croisée, cachée, zip, brandebourgs, plastron, laçage |
  | `poches` | `poche.…` | sans, plaquées, à rabat, fendues, zippées, treillis, cartouches |
  | `bas` | `bas.veste.…` | taille, élastiqué, hanches, genou, mollet, jupe, fendu, basques |

  Dans `jambes` : `chaussures` (`chaussure.…`) et, sur le pantalon droit, `ourlet` (`bas.pantalon.…`).
- **Vestes concernées** : tunique, vareuse, capote, manteau de cuir, blouson, treillis, blouse de saut, chemise, gymnasterka et veste matelassée changent de tout ; habit, justaucorps, dolman, gambison et combinaison changent seulement de manches et de poignets ; surcot et débardeur, de rien. Un élément absent laisse le dessin d'origine.
- Un assemblage impossible est refusé avec la liste de ce qui convient (poignet sur un bras nu, poches de hanche sur une veste courte, plastron sous un col ouvert) : ne pas contourner avec l'ancien nom.
- Exemple complet : `exemples/declinaisons.json`, une vareuse déclinée en huit tenues.
- Ajouter une pièce ou une tenue : `references/catalogue.md`.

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
- **Arme sur mesure** (skill `gm-armurerie`) : `{"fiche": "corbeau", "porte": "port_haut"}`, dans `arme` comme dans `armes`.
  - `fiche` : nom d'un concept de `lore-perso` (`concepts/armes/<nom>/`), ou chemin d'un `arme.json` relatif à la planche ;
  - `habillage` : nom d'un habillage de la fiche (nation, couleurs) ; `couleurs` : `{"chene": "noir"}` pour recolorer sans toucher au modèle ;
  - `baionnette` ou un autre groupe de la fiche : `true` pour l'ajouter.
  - Une arme nommée ou importante pour le lore mérite sa fiche ; le catalogue suffit pour les autres.
- **Armes automatiques d'époque** : `arme.pistolet-mitrailleur.…` (pliant, à tambour, monture de bois, à tube) et `arme.mitrailleuse-legere.…` (à bande, chargeur dessus ou dessous, à plateau, à manchon d'eau) pour 1914-1945 ; `mitraillette` et `mitrailleuse` ont une allure plus récente. Formes génériques, pas des copies.
- **Mélanger les positions** : trois ou quatre par planche selon les rôles, car tout le monde en `patrouille` cacherait les uniformes. Un `bouclier` impose `main` aux armes à feu. Avec `bretelle`, `dos`, `patrouille` et `port_haut`, la baïonnette du fusil et du mousquet est retirée sauf `"baionnette": true`.
- **Armes ornées** : `"orne": true` sur une arme blanche, réservé aux généraux, chefs et personnages de légende (un ou deux par planche). C'est la **même arme en plus belle** : même lame, mêmes proportions, garde dorée, gravure, petite gemme. Régler `garde`, `poignee`, `gemme`. Florian refuse qu'une version ornée change la nature de l'arme (pas de lame élargie, de pointe fourchue ni de second tranchant). Pas de version ornée pour `pelle` et `massue`.
- **Liserés partiels** : `"passepoil_col": couleur` sur une veste borde le col seul (`passepoil` borde aussi le devant) ; `"bord": couleur` et `"embleme": "aucun"` sur un brassard.
- **Couvre-nuque** : `"couvre_nuque": couleur` sur n'importe quelle coiffe.
- **Lunettes relevées** : `"lunettes": couleur` sur n'importe quelle coiffe (`hauteur_lunettes` pour les descendre ou les monter).
- **Jambes** : `renforts` (empiècements de cuisse), `genouilleres`, `jambieres` (plaques de tibia) s'ajoutent à tout pantalon.
- **Étendard** : l'arme `etendard` reprend seule le drapeau de la planche.
- **Couleurs** : `#rrggbb`, nom de palette, ou motif : `{"camo": ["#..", "#..", "#.."], "style": "pixel", "taille": 1}` (`style` : taches par défaut, `pixel` ou `eclats`), `{"rayures": [..], "largeur": 12}`, `{"tartan": [..]}`, `{"mailles": "acier"}`.
- **Drapeau**, deux possibilités :
  - reprendre une fiche du skill `gm-drapeaux` : `"drapeau": "valmorene.json"`, ou `"valmorene.json#Pavillon de guerre"` pour une variante. Chemin relatif à la fiche de la planche. Les noms de sa palette deviennent utilisables pour les uniformes. À préférer dès que la nation a déjà son drapeau : tout reste identique d'une image à l'autre ;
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

## Tenues historiques

178 tenues des deux guerres mondiales (France, Royaume-Uni, Allemagne, Russie et URSS, Autriche-Hongrie, Italie, Empire ottoman, États-Unis, Japon, plus quelques autres pays), 5 napoléoniennes, 4 médiévales ou de la Renaissance, plus 5 de science-fiction gothique . Les trouver par `--chercher "armée italienne 14-18"` ou `"tankiste américain"` ; ne pas afficher `--index tenue`, devenu long. Elles servent telles quelles, ou de base à une nation fictive (garder la coupe, changer drap, insignes et coiffe). Repères absents des fiches : France, bleu horizon à partir de 1915, kaki en 1940 ; URSS, pattes d'épaule à partir de 1943 ; bersaglier, `plumes` sur le casque italien.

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

Quand aucune pièce ne convient et que Florian veut la créer : lire `references/ajouter-piece.md` (dessin) puis `references/catalogue.md` (ID et fiche d'identité), et travailler dans le dépôt du plugin. Une pièce sans fiche est refusée par les tests : elle serait introuvable. Préférer une pièce réglable à trois pièces voisines. Après l'accord de Florian sur l'image, enregistrer dans le plugin (version à incrémenter) : elle resservira telle quelle, même à un modèle plus léger.
