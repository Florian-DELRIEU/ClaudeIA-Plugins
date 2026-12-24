---
name: gm-armurerie
description: "Conçoit des armes fictives ou d'époque en dessin vectoriel précis (fusils, pistolets, armes futuristes, lames) : planche détaillée avec repères légendés, détail agrandi, silhouette et caractéristiques, puis version simplifiée tirée du même dessin et portée par un soldat dans gm-planche-uniformes. Déclencher dès que Florian tape /gm-armurerie (ou /armurerie), ou demande de créer, imaginer, dessiner, détailler ou modifier une arme pour un univers : « invente un fusil pour cette nation », « dessine cette arme en détail », « propose des silhouettes », « ajoute une lunette », « corrige la crosse », « mes armes enregistrées ». Lit et range les armes dans lore-perso (concepts/armes). Planche de soldats → gm-planche-uniformes ; drapeau → gm-drapeaux ; prompt pour un générateur d'images → /prompt-image. Dessin de worldbuilding uniquement : pas de plan de fabrication ni de mécanisme interne réel."
---

# Armurerie

**Version 0.1.3** (24 déc. 2026) : skill renommé `gm-armurerie` (avant : `armurerie`). 0.1.2 : sens de la détente et ordre des pièces. 0.1.1 : règle de forme des crosses en bois, d'après les références de Florian. 0.1.0 : première version.

Une arme se décrit une seule fois, dans une **fiche JSON cotée en millimètres réels**. `scripts/armurerie.py` en tire la grande vue détaillée, la silhouette et la version simplifiée des soldats. Les petits détails portent un `+` et disparaissent d'eux-mêmes sur le soldat : il n'y a jamais deux dessins à tenir d'accord.

```bash
python3 scripts/armurerie.py corbeau -o "Corbeau.png"                      # planche d'une arme de lore-perso
python3 scripts/armurerie.py arme.json --habillage Valmorène -o p.png      # avec les noms et couleurs d'un univers
python3 scripts/armurerie.py arme.json --vue detail -o a.png               # l'arme seule, fond transparent (detail | simple | silhouette)
python3 scripts/armurerie.py --comparer a.json b.json c.json -o s.png      # silhouettes à la même échelle
python3 scripts/armurerie.py --verifier arme.json                          # contrôle sans dessiner
python3 scripts/armurerie.py --concepts                                    # armes déjà conservées
```

Rendu PNG : `rsvg-convert`, sinon `cairosvg` (`pip install cairosvg --break-system-packages`), sinon Chrome.

## Déroulé

1. **Cadrer** : époque, usage, qui la porte, une idée forte qui la distingue (un chien en tête de corbeau, un radiateur en ogives). Inventer le reste et le dire en une ligne. Regarder `--concepts` : l'arme existe peut-être déjà.
2. **Silhouettes d'abord** quand la demande est ouverte : 3 ou 4 fiches réduites aux grandes pièces, montrées avec `--comparer`. Sur un soldat, une arme se reconnaît à sa silhouette, pas à ses gravures. Si Florian fournit un croquis, le redessiner en vectoriel.
3. **Lire `references/fiche.md`**, puis dessiner la version détaillée en partant de l'arme la plus proche (concepts de lore-perso, ou `exemples/` pour un pistolet et une épée).
4. **`--verifier`**, générer, puis **regarder la planche** : la grande vue, le détail agrandi, la version simplifiée et la main du soldat. Passer la liste « Vraisemblance » de `references/fiche.md`.
5. **Livrer le PNG**, demander l'avis de Florian, corriger dans la fiche.
6. **Conserver** l'arme quand elle lui plaît (section suivante).

Style retenu par Florian : trait net, aplats mats, pièces mécaniques lisibles, aucun reflet. Les armes sont des modèles inventés ; ne pas recopier le dessin d'une arme de jeu ou d'un artiste.

## Où vont les armes

- Une arme validée se range dans **lore-perso**, `concepts/armes/<id>/` : `arme.json` (le modèle) et `description.md`. Suivre la section « Concepts » du skill `lore-perso`. Rien dans ce skill-ci, qui ne garde que l'outil et deux exemples.
- **Modèle neutre, habillage à part** : le modèle ne cite aucune nation. Ce qui dépend d'un univers (nom, nation, époque, texte, couleurs, porteur) va dans `habillages`, qui se superpose sans modifier le dessin.
- Si la bibliothèque n'est pas trouvée, attacher le dépôt `ClaudeIA-Plugins`, ou donner le chemin de la fiche, ou définir `ARMES_CONCEPTS`.

## Faire porter l'arme

Dans une fiche de `gm-planche-uniformes` : `"arme": {"fiche": "corbeau", "habillage": "Valmorène", "porte": "port_haut"}`, et `"armes": [{"fiche": "corbeau"}]` pour le bandeau. `couleurs` recolore une seule arme, `"baionnette": true` ajoute un groupe.
