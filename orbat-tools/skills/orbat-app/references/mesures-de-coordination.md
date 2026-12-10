# Mesures de coordination (control measures / graphismes tactiques)

Sources : `user-docs/guide/map-edit-mode.md` (Graphics tab, Draw toolbar, Control measure details), `GLOSSARY.md` § Control measures, ADR 0006 et 0008 du dépôt, paquet npm `@orbat-mapper/control-measures` (0.42.0, liste des 162 identifiants), CHANGELOG août → nov. 2026. Fonction apparue en **août 2026** ; en évolution rapide : vérifier le changelog pour tout détail de comportement.

## Vocabulaire

- **Mesure de coordination** : graphisme tactique doctrinal (limite, axe, ligne de phase, zone, tâche…) rendu par la bibliothèque `@orbat-mapper/control-measures`. Ce n'est **pas** une feature géométrique ni une unité. JSON : élément `kind: "tacticalGraphic"` avec `graphicKind` (identifiant, ex. `main-attack`), `controlPoints`, `options` (largeur, lissage…), `textAmplifiers`, `standardIdentity`, `colorMode`, `status`.
- **Point symbol** : symbole ponctuel du *symbol set 25* (checkpoint, contact point, action point…) dessiné par milsymbol ; élément `kind: "pointSymbol"` (SIDC, position, rotation, taille, amplificateurs). Jamais dans l'ORBAT.
- **Calque de mesures de coordination** : calque spécialisé (`specialization: "controlMeasure"`). Les calques de mesures s'affichent **toujours au-dessus** de tous les calques de features (pas d'entrelacement entre les deux familles). Un calque peut être **verrouillé** (contenu non modifiable, mais calque masquable, renommable, borné dans le temps, dupliqué en copie déverrouillée).
- **Couleur** : en mode *identity*, la couleur vient de l'identité (ami/hostile…) avec la même palette que les symboles d'unités ; *monochrome* sinon. **Statut** *Present* / *Planned* (planifié = tracé en tirets).

## Dessiner

Trois points d'entrée :
1. **Onglet Graphics** (sidebar, oct. 2026) : catalogue complet avec recherche et filtres *All*, *Points*, *Lines*, *Areas*, *Tasks*, *Generic*. Clic = dessiner (re-clic = annuler) ; **glisser-déposer** sur la carte = poser à un endroit précis. Pied : taille des cellules, replier/déplier les sections, afficher les descriptions. Interrupteur **px / m** pour les symboles ponctuels : *px* = taille fixe à l'écran ; *m* = taille au sol (grandit avec le zoom).
2. **Barre de dessin** (bouton *Draw* de la barre d'outils) : jusqu'à **5 mesures épinglées** (les dernières utilisées) + **All…** pour chercher le reste ; palette de style (sur la sélection, ou sur les prochaines mesures si rien n'est sélectionné).
3. Les outils de dessin de features et de mesures sont regroupés en **boutons scindés** qui retiennent le dernier outil.

- Accrochage (*snapping*) aux objets proches ; *Keep tool active to add multiple* pour enchaîner.
- Une mesure **neuve passe directement en édition** ; une mesure sélectionnée repasse en édition par un nouveau clic.
- S'il n'existe aucun calque adapté, l'appli en crée un au premier tracé. Le nouvel élément va dans le **calque actif** (activer un calque de mesures remplace le calque de features actif et inversement).

## Éditer

Panneau de détails d'une mesure : onglets **Style** (couleur, épaisseur, échelon, taille ; *Reset size* = taille prévue pour le zoom courant), **Text labels** (amplificateurs texte, ex-*Amplifiers* : désignation unique *T*, *H*, *W*…), **Details** (nom, description, **description doctrinale** de la mesure), **State** (formes datées). Barre d'outils : zoom to, duplicate, style, edit shape, edit data.

En édition :
- déplacer les sommets, **déplacer les étiquettes** ;
- **poignées de largeur** des flèches à chaque sommet (`Alt`+clic sur une poignée = la réinitialiser ; *Reset arrow widths* pour tout remettre) ;
- **Classic Arrow** : tracée depuis la pointe, tête de taille constante, poignée de tête (longueur/largeur ; `Alt`+clic = taille par défaut) ;
- **lissage** au choix *Rounded* / *Curve* (mémorisé comme défaut), et style **Bézier** (oct. 2026) pour lignes, polygones et Classic Arrows génériques : les points de contrôle façonnent la courbe au lieu d'être dessus ; curseur de résolution du lissage ;
- *Duplicate* : copie décalée de 24 px, nom incrémenté, sélectionnée et en édition.

Plusieurs éléments sélectionnés : *Move*, *Duplicate*, *Delete* dans la barre de dessin.

Les étiquettes d'une zone **rétrécissent et s'estompent** avec elle quand on dézoome (oct. 2026).

## Dans le temps

Une mesure peut :
- être **bornée** (*visible from / until*) — ex. une flèche d'attaque qui n'existe que du 9 au 15 juin ;
- **changer de forme** à des heures données (onglet *State* ; `state[].patch.controlPoints`) — ex. une FLOT qui recule puis avance. Avec *Record feature geometry* activé, chaque modification de forme crée une entrée à l'heure courante (chaque glissement repart de la forme affichée à cette heure — correctif oct. 2026) ;
- être masquée (`isHidden`).
Les éléments masqués dans le temps n'apparaissent dans Layers qu'avec **Show time-hidden items**.

## Import / export

- **GeoJSON** : import, export, presse-papier (copier/coller), undo/redo.
- **KML/KMZ** : export avec géométrie rendue complète et styles résolus ; tirets et motifs remplacés par du plein (limite KML). KMZ : étiquettes **Native** (cherchables, mais toujours droites) ou **Rendered** (images transparentes qui gardent orientation, taille, ancrage, typo, halo).
- **MilX** (map.army) : les graphismes tactiques importés deviennent des mesures de coordination, un calque par calque MilX ; formes libres = graphismes génériques ; graphismes sans équivalent **signalés** (non importés).
- **Import partiel d'un scénario** : calques de mesures inclus, avec remappage d'ID ou **remplacement** d'un calque de même ID (voir `import-export.md`).

## Catalogue (162 identifiants `graphicKind`, paquet 0.42.0)

Le site peut être en retard d'une version sur le paquet : en cas de doute, chercher dans l'onglet Graphics.

| Famille | Identifiants |
|---|---|
| **Lignes de contrôle** | `boundary`, `phase-line`, `light-line`, `flot`, `forward-edge-of-battle-area`, `line-of-departure`, `line-of-departure-contact`, `limit-of-advance`, `final-coordination-line`, `probable-line-of-deployment`, `release-line`, `holding-line`, `handover-line`, `battle-handover-line`, `bridgehead-line`, `airhead-line`, `infiltration-lane`, `engineer-work-line`, `fortified-line`, `generic-c2-line` |
| **Flèches / manœuvre** | `main-attack`, `supporting-attack`, `direction-of-main-attack`, `direction-of-supporting-attack`, `direction-of-attack-aviation`, `airborne-attack`, `attack-helicopter`, `frontal-attack`, `turning-movement`, `envelopment`, `infiltration`, `classic-arrow`, `block-arrow`, `flow-arrow`, `split-arrow`, `principal-direction-of-fire`, `secondary-direction-of-fire`, `final-protective-fire-left`, `final-protective-fire-right` |
| **Zones** | `area`, `area-of-operations`, `area-defense`, `assembly-area`, `attack-position`, `assault-position`, `battle-position`, `battle-position-prepared`, `engagement-area`, `encirclement`, `objective-area`, `search-area`, `named-area-of-interest`, `target-area-of-interest`, `drop-zone`, `landing-zone`, `pickup-zone`, `extraction-zone`, `airfield-zone`, `base-camp`, `guerrilla-base`, `limited-access-area`, `penetration-box`, `no-fire-area-irregular`, `joint-tactical-action-area`, `submarine-action-area`, `submarine-generated-action-area`, `mobile-defense`, `fortified-area`, `strong-point`, `generic-c2-area`, `smoke`, `bomb-area`, `series-or-group-of-targets`, `radar-search-doctrine` |
| **Tâches de mission** | `attack-by-fire`, `support-by-fire`, `ambush`, `block`, `block-mission-task`, `breach`, `bypass`, `canalize`, `clear`, `contain`, `cordon-and-knock`, `cordon-and-search`, `counterattack`, `counterattack-by-fire`, `cover`, `delay`, `defeat`, `demonstrate`, `destroy`, `disengage`, `disrupt`, `disrupt-mission-task`, `evacuate`, `exploitation`, `fix`, `fix-mission-task`, `follow-and-assume`, `follow-and-support`, `forward-passage-of-lines`, `rearward-passage-of-lines`, `guard`, `interdict`, `isolate`, `movement-to-contact`, `neutralize`, `occupy`, `penetrate`, `pursuit`, `relief-in-place`, `retain`, `retire`, `screen`, `secure`, `seize`, `suppress`, `turn`, `turn-mission-task`, `withdraw`, `withdraw-under-pressure` |
| **Obstacles / génie** | `minefield`, `minefield-dynamic`, `mined-area`, `uxo-area`, `obstacle-belt`, `obstacle-zone`, `obstacle-free-zone`, `obstacle-restricted-zone`, `obstacle-bypass-easy`, `obstacle-bypass-difficult`, `obstacle-bypass-impossible`, `antitank-ditch-under-construction`, `antitank-ditch-completed`, `antitank-wall`, `wire-obstacle-unspecified`, `single-fence`, `double-fence`, `double-apron-fence`, `low-wire-fence`, `high-wire-fence`, `single-concertina`, `double-strand-concertina`, `triple-strand-concertina`, `roadblock-planned`, `roadblock-explosives-safe`, `roadblock-explosives-armed`, `roadblock-complete`, `bridge-or-gap`, `ferry`, `raft-site`, `lane`, `ford-easy`, `ford-difficult` |
| **Génériques** | `line`, `polygon`, `rectangle`, `circle`, `sector`, `text` |

Le regroupement en familles est le nôtre (pour s'y retrouver) ; les filtres de l'onglet Graphics sont *Points / Lines / Areas / Tasks / Generic*. Les **symboles ponctuels** (checkpoints, contact points…) ne sont pas dans cette liste : ce sont des `pointSymbol` choisis par SIDC dans l'onglet Graphics.
