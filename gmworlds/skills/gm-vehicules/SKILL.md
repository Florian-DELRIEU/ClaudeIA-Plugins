---
name: gm-vehicules
description: "Dessine des schémas de véhicules militaires fictifs ou d'époque, en vectoriel et à l'échelle : chars, blindés, VCI, camions, automitrailleuses, canons tractés. Planche de profil avec repères légendés, cotes, détail agrandi, caractéristiques, taille face à un homme, variantes et camouflages. Déclencher dès que Florian tape /gm-vehicules (ou /vehicules), ou demande de créer, dessiner, imaginer ou modifier un véhicule ou une pièce d'artillerie pour un univers : « invente un char pour cette nation », « un canon du XIXe », « mets-le en camouflage hiver », « une version citerne », « compare la taille de ces chars », « fais-le en coupe », « vu de face et de haut ». Contient un catalogue de pièces avec ID (roues, chenilles, canons, équipements, camouflages). Arme portée par un soldat → gm-armurerie ; soldats → gm-planche-uniformes ; drapeau → gm-drapeaux ; prompt pour un générateur d'images → /prompt-image. Pas encore d'avions ni de navires. Dessin de worldbuilding : aspect extérieur seulement."
---

# Véhicules

**Version 0.7.0** (24 déc. 2026) : méthode de dessin complète (`references/methode.md`). 0.6.1 : trois schémas nommés, présentation, vue générale, vue technique. 0.6.0 : vues de face et de dessus (`--vues`). 0.5.0 : vue en coupe sur demande (`--coupe`), mesures estimées (« ≈ »). 0.4.0 : bande « Armement » (calibres, repères numérotés). 0.3.0 : catalogue de pièces, variantes, camouflages et comparaison à l'échelle. 0.2.0 : catalogue et recherche. 0.1.0 : fiche cotée et planche de profil.

**Ce skill garde une méthode, pas une collection de véhicules** (choix de Florian). Les exemples sont des points de départ ; un véhicule dessiné pour Florian n'y est pas ajouté. Ce qui s'ajoute : une pièce réutilisable au catalogue, une règle apprise dans `references/`.

Un véhicule se décrit dans une **fiche JSON en millimètres réels**. Roues, chenilles, canons et accessoires viennent du **catalogue** (par ID) ; la **caisse et la tourelle se dessinent sur mesure**, car ce sont elles qui donnent son caractère au véhicule.

```bash
python3 scripts/vehicules.py fiche.json -o "Char.png"                       # présentation (PNG + SVG à côté)
python3 scripts/vehicules.py fiche.json --variante "Ambulance" --habillage "Désert" -o p.png
python3 scripts/vehicules.py fiche.json --vue detail -o v.png               # le véhicule seul (detail | simple | silhouette)
python3 scripts/vehicules.py fiche.json --schema generale -o g.png          # vue générale
python3 scripts/vehicules.py fiche.json --schema technique -o t.png         # vue technique
python3 scripts/vehicules.py --comparer a.json b.json --titre "…" -o c.png  # même échelle, avec un soldat
python3 scripts/vehicules.py --chercher "roue de camion"                    # pièces, camouflages, fiches de départ
python3 scripts/vehicules.py --fiche equipement.phare                       # réglages d'une pièce
python3 scripts/vehicules.py --apercu roue -o a.png                         # images avec l'ID
python3 scripts/vehicules.py --verifier fiche.json                          # contrôle sans dessiner
```

Rendu PNG : `rsvg-convert`, sinon `cairosvg`, sinon Chrome. Le soldat vient de `gm-planche-uniformes` ; sans lui, une silhouette grise le remplace.

## Les trois schémas (choix de Florian)

| Schéma | Contenu | Quand |
|---|---|---|
| **Présentation** | profil annoté, détail agrandi, armement, caractéristiques, variantes | **par défaut**, sans rien demander |
| **Vue générale** | profil, face et dessus à la même échelle, cotés | « vue générale », « de face », « de haut », « trois vues » |
| **Vue technique** | coupe : intérieur simplifié, repères numérotés par système | « vue technique », « en coupe », « l'intérieur » |

Les trois sortent de la même fiche. Livrer la présentation seule ; proposer les autres en une ligne, sans les dessiner d'office.

## Déroulé

1. **Cadrer** : époque, rôle, nation, et une idée forte qui distingue le véhicule. Inventer le reste et le signaler en une ligne. Ne poser une question que si l'époque ou le rôle est impossible à deviner.
2. **Lire `references/methode.md`** : cotes, couches, caisse et tourelle, relecture. Partir de son gabarit ou de l'exemple le plus proche (`--index vehicule`), jamais d'une page blanche.
3. **Chercher les pièces** (`--chercher`). Si une pièce demandée manque ou n'est qu'approchante, le dire à Florian : ne jamais la remplacer en silence.
4. **Lire `references/fiche.md`**, écrire la fiche, avec le **calibre de chaque arme** dans `armes`, puis `--verifier`.
5. **Générer et regarder la planche**, avec la relecture de `methode.md` et la liste « Vraisemblance » de `fiche.md`.
6. **Livrer le PNG**, corriger dans la fiche. Une demande ouverte (« propose-moi des chars ») se traite d'abord en 3 silhouettes avec `--comparer --vue silhouette`.

## Autres vues et modèle relevé sur une image

- **Vue générale** : lire `references/vues.md`.
- **Vue technique** : lire `references/coupe.md`.
- **Véhicule vu sur une capture ou une photo** : suivre « Relever un véhicule sur une image » dans `references/methode.md`.

## Règle de tri

- La **couleur** change → un `habillage` (camouflage, nation, marquage).
- La **forme** change → une `variante` (groupes de pièces ajoutés ou retirés : citerne, ambulance, jupes).
- Le **châssis** change → une autre fiche.

## Catalogue

| Famille | Contenu |
|---|---|
| `roue.…` | bois à rayons, camion, tout-terrain, blindé, bandage plein |
| `train.chenille.…` | grands galets, rouleaux, entrelacé, moderne, enveloppant |
| `canon.…`, `mitrailleuse.…`, `missile.…` | bronze, char lisse, frein de bouche, moderne, petit calibre |
| `equipement.…` | phares, tourelleau, viseurs, bâche, citerne, ridelle, blocs réactifs, outils… |
| `coupe.…`, `interieur.…` | parois coupées, sièges, moteur, boîte, obus, culasse, radio… |
| `vue.face.…`, `vue.dessus.…` | chenille, pneu, roue, bouche, phare, tourelleau, trappe |
| `detail.…`, `marquage.…` | rivets, soudure, numéro, insigne, bandes |
| `camo.…` | taches, bandes, éclats, pixels, hiver, 1917, urbain : à donner comme **valeur d'une couleur** |

Un ID ne change jamais. Ajouter une pièce : fonction décorée par `@piece` dans `scripts/pieces.py`, réglages documentés ; une pièce réglable vaut mieux que trois voisines.

## Limites à dire franchement

- Pas de vue arrière ni de perspective. Chaque vue se dessine : rien n'est déduit du profil.
- Pas d'avions, d'hélicoptères ni de navires. La coupe est simplifiée et inventée, sauf information de Florian.
- Les véhicules sont inventés, d'après l'allure d'une époque. Pour un modèle réel, vérifier ses dimensions par une recherche et présenter le dessin comme une interprétation.
- Aucun insigne nazi ; ne pas recopier un véhicule propre à un jeu ou à une marque (Games Workshop, etc.) : composer un modèle à Florian. Pas d'emblème de la Croix-Rouge sur les ambulances (emblème protégé) : croix blanche sur fond vert.
