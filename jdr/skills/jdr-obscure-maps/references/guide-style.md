# Guide de style — cartes tactiques (inspiré d'Obscure Battles)

Établi le 19 nov. 2026 en analysant 24 cartes de bataille de Jeffery P. Berry (de Crécy à Gettysburg, plus Stamford Bridge, l'Hydaspe, le Granique et Leuthen). Ces cartes sont protégées : ce guide n'en reprend que les **conventions** et ne copie aucune carte. Le générateur `scripts/carte_tactique.py` applique ce guide aux cartes FMG.

## 1. Méthode de l'auteur (d'après sa page « the maps »)
- Sources : satellite Google Earth, cartes d'époque, topo Google Maps.
- Photoshop en calques (sol, eau, collines, marais, routes, champs, arbres, bâtiments), puis InDesign pour la mise en page.
- Haute résolution au 1:3600, soit 1 px = 1 yard. Bois et marais par motifs, arbres, bâtiments et clôtures en modèles réutilisés.
- Troupes dessinées à leur emprise réelle au sol. La lumière suit la position du soleil selon la latitude, donc les ombres changent d'un hémisphère à l'autre.

## 2. Conventions communes (les 24 cartes)
| Élément | Convention |
|---|---|
| Cartouche | Bandeau blanc en haut : grand titre en serif à empattements (style Clarendon / Bookman), date en dessous, puis « Situation à HH:MM ». Échelles en yards, en milles et en mètres (bleu ou violet), tiques tous les 100 unités. Légende des troupes à droite, crédit discret. |
| Relief | Ombrage flou, sans courbes de niveau. Sommets éclaircis, versants assombris, lumière du nord-ouest. Les collines sont nommées en italique gris le long de leur crête (Bunker Hill, Buchberg). |
| Eau | Bleu-gris sombre et opaque (rivières, étangs) ; ruisseaux en trait fin bordés de saules ou de buissons. Nom de la rivière en italique bleu clair, lettres espacées, le long du cours (« D a n u b e »). |
| Bois | Deux écritures : **houppiers** (Dürnstein, Princeton, Gettysburg : arbres individuels, ombre portée au sud-est) ou **canopée** (Teugn, Hohenlinden, Oudenarde : masse sombre texturée, lisière nette, ombre portée). Noms en italique gras sombre. |
| Champs | Lanières parallèles groupées en blocs, couleurs variées (blé, labours, prés), avec rayures de sillons, vergers en quinconce et vignes (Castiglione, Marengo). Les haies sont des rangées de points sombres. |
| Villages | Parcelles en lanières le long de la rue, maisons sur rue, granges en fond de cour, arbres de jardin. Toits rouges ou gris selon la palette. Nom en serif gras gris, avec un léger relief blanc. |
| Routes | Fines, beige clair, sans hiérarchie forte. Les chemins de fer et les routes bordées d'arbres sont en pointillés. |
| Hors carte | Flèche au bord vers les villes voisines : « Ulm / 12 mi / 19 km ». |
| Humour | Clins d'œil discrets (« Future Site of Legoland », « Martian Invasion 1938 »). Ils font partie du ton. |
| Troupes | Bataillon = trait épais dans la couleur de l'uniforme, escadron = trait double avec un triangle de parement, batterie = petits canons. Le drapeau du chef est rond pour un corps, avec une taille selon l'échelon. Flèches de mouvement pleines ou pointillées, semi-transparentes. Dans orbat-mapper, ce sont les symboles OTAN qui jouent ce rôle. |

## 3. Les cinq palettes (thèmes du générateur)
| Thème | Pour (choix du thème) | Couleurs relevées | Bois | Champs | Cartes de référence |
|---|---|---|---|---|---|
| `gris` | Sobre, sans champs, lisibilité maximale des troupes (Elchingen, Günzburg) | sol 229 gris neutre | houppiers gris-brun | non | Elchingen, Günzburg, Haslach, Dürnstein |
| `hiver` | Neige (Trenton, Princeton) | blanc cassé et grain | houppiers bruns | non | Princeton, Trenton |
| `olive` | Europe tempérée bocagère, grands bois sombres (Teugn, Oudenarde) | sol ≈ (152,146,78) | canopée vert sombre | oui | Teugn, Oudenarde, Ramillies, Lexington |
| `vert` | Printemps, prairies, Moyen Âge (Crécy, Breed's Hill) | sol ≈ (150,160,62) | canopée | oui | Crécy, Breed's Hill, Gettysburg, Antietam |
| `ocre` | Été, plaine cultivée, Méditerranée (Castiglione, Marengo) — défaut pour une campagne cultivée | sol ≈ (206,180,106) | houppiers | oui, toits rouges | Castiglione, Marengo, Borodino, Isandlwana, Hydaspe |

## 4. Usage
Voir SKILL.md (procédure) et `config.md` (format de la config).

## 5. Pistes non encore faites
Fortifications et redoutes ; chemins bordés d'arbres en pointillés ; marais (motif de touffes) ; troupes au format orbat-mapper ; noms de villages tirés de la culture FMG (talliane pour Fiupia).
