# Santé optionnelle — modules M1 à M11

**À lire seulement si un module est actif ou si Florian tape `/sante`.** Sans module actif,
la fiche garde la règle simple de `SKILL.md` (une blessure donne un malus fixe aux stats qui
en dépendent) et la narration décrit la dégradation physique.

Inspiré de la santé de RimWorld : le corps n'a pas une barre de points de vie, il a des
parties qui alimentent des **capacités**, qui donnent des **malus** aux stats.

## Principes

- **Tout est désactivé par défaut.** Chaque module s'active et se retire seul, à tout moment
  de la partie (section suivante).
- **Règle de base inchangée** : Score = Base + Affinité + Bonus/Malus, borné de 5 à 95. Les
  modules ne produisent que des **malus fixes par pas de 5**, jamais de multiplicateur.
- **Le jugement du MJ passe avant les chiffres.** Zone touchée, gravité d'une blessure, durée
  d'un effet, pas de temps : le MJ tranche selon la fiction. Toutes les valeurs ci-dessous sont
  des **repères indicatifs** qui servent à rester cohérent d'une séance à l'autre.
- **Narration d'abord.** Les jauges restent en coulisses. Les chiffres s'affichent avec
  `/sante(état)` ou sur demande, jamais en pleine scène.
- **Noms de stats** (Médecine, Volonté, Endurance, Technique…) : ce sont des exemples. Prendre
  l'équivalent du jeu en cours.
- **Conversion des pourcentages RimWorld** : malus = moitié de la perte de capacité, arrondie
  vers zéro au multiple de 5. Exemple : Manipulation 76 % → perte 24 → malus −10.
- **Deux niveaux par module** : _simple_ (paliers nommés, peu de suivi) ou _détaillé_
  (valeurs chiffrées). Simple par défaut.

## Activer, retirer, régler : `/sante`

| Commande | Effet |
|---|---|
| `/sante` | Liste les modules, leur mode (off, simple, détaillé) et ceux en pause |
| `/sante(+M3)` · `/sante(+M1,M2,M3)` | Active un ou plusieurs modules, en mode simple |
| `/sante(+M3=detaille)` · `/sante(M3=simple)` | Active ou change le mode d'un module |
| `/sante(-M3)` | Retire un module : il cesse de s'appliquer |
| `/sante(-M3, effacer)` | Retire le module **et** efface son état dans la sauvegarde |
| `/sante(base)` | Active M1, M2, M3 et M5 (le noyau léger conseillé) |
| `/sante(tout=off)` | Retire tous les modules |
| `/sante(état)` | Affiche l'état de santé du personnage (hors-fiction) |

Règles :

1. **Dépendances.** Activer un module dont la base est absente active aussi cette base en
   mode simple, et le dit en une ligne. Retirer une base met ses dépendants **en pause** : ils
   gardent leur état, mais ne s'appliquent plus tant que la base est absente.
2. **Retirer en cours de partie.** Un module retiré s'arrête tout de suite. Ce qui était en
   cours (une hémorragie, une maladie) se règle par la narration, au jugement du MJ. L'état
   reste dans la sauvegarde et se réapplique si le module revient.
3. **Confirmer en une ligne**, hors-fiction : `[Santé : M3 Saignement activé (simple). Écrit
   au prochain /save.]` Valeur refusée ou module inconnu : le dire en une ligne et ne rien
   changer.
4. **Où c'est écrit.** Modules actifs : `regles_maison.sante`, par exemple
   `{"M1": "simple", "M3": "detaille"}`. Absent ou vide : aucun module. État du personnage :
   `personnage_joueur.etat` (voir la fin de ce fichier). Sans sauvegarde, tenir l'état dans la
   conversation.
5. **PNJ.** Les modules s'appliquent aux PJ. Pour un PNJ important, ne suivre son état que si
   Florian le demande ; sinon, le MJ juge.

## Les modules

| Module | Repose sur | Charge | Où il sert le plus |
|---|---|---|---|
| M1 Capacités | — | 🟢 | Tous |
| M2 Blessures localisées et douleur | M1 | 🟠 | Tous |
| M3 Saignement | M2 | 🟢 | Survie, Rogue Trader |
| M4 Soins, infection, guérison | M2 | 🟠 | Survie |
| M5 Maladies | M1 | 🟠 | Survie |
| M6 Substances | M1 | 🟠 | Tous |
| M7 Toxicité et exposition | M1 | 🟢 | Survie (radiations), Rogue Trader (Warp, toxines) |
| M8 Prothèses et implants | M1 | 🟢 | Rogue Trader (augmétiques), SF |
| M9 Humeur et besoins | — | 🟢 | Survie |
| M10 Passions et rouille | — | 🟢 | Campagnes longues |
| M11 Suppression au feu | — | 🟢 | Combats à armes à feu |

Légende : 🟢 léger (quelques lignes sur la fiche) · 🟠 moyen (une jauge ou une liste à tenir) ·
🔴 lourd (suivi à chaque scène). La charge ne compte que lorsque le module sert.

---

## M1 Capacités (le socle)

**Liste simple (8)** : Conscience, Mouvement, Manipulation, Vue, Ouïe, Parole (qui couvre
l'Alimentation), Souffle (respiration et cœur), Organisme (foie, reins, estomac).
**Liste détaillée (11, celles de RimWorld)** : Conscience, Respiration, Pompage du sang,
Filtrage du sang, Digestion, Mouvement, Manipulation, Vue, Ouïe, Parole, Alimentation.

| Palier (simple) | Capacité en % (détaillé) | Malus aux stats concernées |
|---|---|---|
| Intacte | 91 à 100 % | 0 |
| Gênée | 81 à 90 % | −5 |
| Diminuée | 61 à 80 % | −10 à −15 (simple : −10) |
| Très diminuée | 21 à 60 % | −20 à −35 (simple : −20) |
| Hors d'usage | 20 % ou moins | Action impossible |

**Répercussions entre capacités** : une capacité dégradée en entraîne d'autres.

| Capacité dégradée | Répercussion |
|---|---|
| Conscience | Son malus entier s'ajoute à Mouvement, Manipulation, Parole et Alimentation |
| Souffle (cœur, poumons) | Diminué : Conscience −5 et Mouvement −5 ; Très diminué : −10 et −10 ; Hors d'usage : mort |
| Organisme (reins, foie, estomac) | Diminué : Conscience −5 et immunité −5 (M5) ; Très diminué : −10 et −10 ; Hors d'usage : mort |
| Douleur | Conscience, selon le tableau de M2 |
| Vue, Ouïe, Parole, Manipulation, Mouvement | Aucune |

Les valeurs du Souffle et de l'Organisme sont volontairement plus fortes que la conversion
stricte, qui donnerait presque 0 (elles pèsent 10 à 20 % dans RimWorld).

**Mode détaillé : de quoi dépend chaque capacité** (poids RimWorld) :

| Capacité | Dépend de |
|---|---|
| Conscience | Cerveau 100 %, douleur, pompage du sang 20 %, respiration 20 %, filtrage du sang 10 % |
| Mouvement | Conscience, jambes (50 % chacune), bassin, colonne, orteils (−4 % chacun), pompage 20 %, respiration 20 % |
| Manipulation | Conscience, bras (50 % chacun), doigts (8 % chacun) |
| Parole | Conscience, mâchoire, langue |
| Alimentation | Conscience et mâchoire (déduit : le wiki ne détaille pas) |
| Vue, Ouïe | Yeux, oreilles (un œil perdu = Vue à 50 %) |
| Respiration, Pompage, Filtrage, Digestion | Poumons, cœur, reins et foie, estomac |

Les dépendances s'enchaînent : un cœur à 50 % retire 10 % de Conscience, et le Mouvement perd
alors environ 19 % (10 % par le cœur, 10 % par la Conscience réduite).

**Seuils vitaux** : Conscience sous 30 % = inconscient ; Mouvement sous 15 % = à terre ;
Conscience, Souffle ou Organisme à 0 = mort.

**Lien avec les recettes** : la colonne « Affectée par » d'une recette cite 1 ou 2 capacités.
La stat prend le **plus fort** des malus cités, pas leur somme, pour ne pas compter deux fois
la Conscience. Exemple : Arc (Manipulation, Vue), Manipulation 76 %, Vue 100 % → malus −10.
Poumon perforé, Souffle Très diminué : Conscience −10, Mouvement −20, Manipulation −10.

## M2 Blessures localisées et douleur

- **Zone** : le MJ garde **toujours** le choix de la zone touchée. Repère de tirage 1d100 :
  01–10 tête (Conscience, ou Vue, Ouïe, Parole selon la narration) · 11–20 bras droit · 21–30
  bras gauche (Manipulation) · 31–70 torse (Souffle ou Organisme si un organe est touché) ·
  71–85 jambe droite · 86–00 jambe gauche (Mouvement). Un organe touché par une blessure grave
  au torse : le MJ en juge.
- **Gravité** : Légère, Sérieuse, Grave, Critique, Détruite (partie perdue). Le MJ la fixe selon
  l'arme, le coup et la narration.

| Gravité | Malus sur la capacité (membre) | Douleur : coupure, perforation, contusion | Douleur : brûlure, morsure |
|---|---|---|---|
| Légère | 0 | 5 | 8 |
| Sérieuse | −5 | 10 | 15 |
| Grave | −10 | 20 | 30 |
| Critique | −15 | 30 | 45 |
| Détruite | −25 | 35 | 50 |

- Un membre vaut la moitié de sa capacité, d'où ces malus. La brûlure fait 1,5 fois plus mal
  (RimWorld), d'où la dernière colonne.
- **Tête** : Grave = Conscience −10, Critique = −20, Détruite = mort.
- **Douleur totale** = somme des douleurs des blessures, moins les antidouleurs.

| Douleur totale | Effet |
|---|---|
| Moins de 40 | Aucun malus |
| 40 à 59 | Conscience −5 |
| 60 à 79 | Conscience −10 |
| 80 (seuil de choc) | À terre, incapable d'agir |

Seuil de choc : 80 par défaut, 30 avec le trait Douillet. Option : au seuil, un test de Volonté
par tour permet de rester debout.

## M3 Saignement

- Saignent : coupures, perforations, morsures, parties détruites. Ne saignent pas :
  contusions, brûlures, prothèses.
- Le **pas de temps** (une scène, quelques minutes…) est choisi par le MJ.

| Gravité | Saignement par pas (indicatif) |
|---|---|
| Légère | 1 |
| Sérieuse | 3 |
| Grave | 6 |
| Critique | 10 |
| Partie détruite | 12 |
| Organe interne | +5 |

| Perte de sang cumulée | Effet |
|---|---|
| 15 | Conscience −5 |
| 30 | Conscience −10 |
| 45 | Conscience −20 |
| 60 | Inconscient |
| 100 | Mort |

- **Tout soin arrête le saignement de la plaie**, sauf un échec critique.
- **Stabiliser** : action rapide en combat, test de Médecine à −20 ; réussite = la plaie ne
  saigne plus pendant une durée laissée au MJ.
- **Récupération** de la perte de sang : au jugement du MJ.

## M4 Soins, infection, guérison

- **Soin** = test de Médecine. Modificateurs : sans médicament −20, plantes 0, médicament
  moderne +10, haut de gamme +20, lit ou infirmerie +10, se soigner soi-même −20.
- **Qualité** : échec critique (la plaie empire d'un cran), échec (soin médiocre), réussite
  (bon soin), réussite critique (excellent).
- **Infection** : jet 6 à 18 h après la blessure, en pratique au premier repos. Chance pour une
  brûlure, morsure ou perforation : 30 % ; puis selon le soin : aucun 45 %, médiocre 30 %,
  bon 15 %, excellent 5 %. Coupures : −10. Une infection lance le module M5.
- **Guérison** : une blessure soignée descend d'un cran après : Légère 1 jour, Sérieuse 2,
  Grave 4, Critique 8 ; repos au lit : −1 jour par cran.
- **Cicatrice** : à la guérison d'une blessure Grave ou Critique, 1d100 ≤ 10 (bon soin) ou
  ≤ 25 (soin médiocre ou absent). Elle garde 3 de douleur chronique et −5 sur la capacité de la
  partie.

## M5 Maladies : la course gravité contre immunité

Utilise les **lancés continus** (`jdr-basic/references/mecanique.md`) : deux totaux sur 100,
Gravité (G) et Immunité (I), avancés une fois par jour de jeu.

| Maladie | G par jour | I par jour | Soin réussi |
|---|---|---|---|
| Infection | +40 | +30 | −25 |
| Peste | +35 | +25 | −20 |
| Grippe | +12 | +12 | −4 |

- Valeurs de base (RimWorld ×50, arrondies) : le MJ les ajuste (plaie souillée, froid, soins de
  fortune, souche virulente, constitution du personnage).
- **Modificateurs d'immunité** : repos au lit +5, malnutrition −5, personnage âgé −5, Organisme
  diminué −5. Test quotidien d'Endurance : réussite +5, réussite critique +10, échec critique
  G +5.
- **Soin raté** : la moitié de la réduction (infection −10).
- **Paliers de G** : 30 Conscience −5, 60 −10, 80 −15 et alité.
- **Chaque soir** : G d'abord (100 = mort, ou séquelle pour une maladie non mortelle), puis I
  (100 = guérison, G baisse ensuite de 20 par jour).

Exemple, infection au lit : soignée → jour 1 G 15 I 35, jour 2 G 30 I 70, jour 3 G 45 I 105
guérie ; sans soin → G 40 I 35, G 80 I 70, G 120 mort. Une infection non soignée tue en 3 jours
(environ 1,25 dans RimWorld), pour laisser du temps à la narration.

## M6 Substances : effet, tolérance, dépendance

Chaque substance tient en une ligne de fiche : effet et durée, tolérance par dose, baisse par
jour, chance de dépendance, surdose possible ou non.

- **Tolérance** (0 à 100) : le bonus de la substance baisse de 5 par tranche de 25.
- **Dépendance** : chance par dose selon la tolérance (0 / ≥ 50 / ≥ 80), sans calcul en jeu.

| Substance (exemples) | Effet | Tolérance / dose | Baisse / jour | Dépendance 0 / ≥ 50 / ≥ 80 |
|---|---|---|---|---|
| Infusion sociale | Humeur +12, 7 h | +3 | −1,5 | 2 % / 10 % / 30 % |
| Champignon festif | Humeur et loisir, 6 h | +4 | −2 | Jamais |
| Stimulant de combat | +10 aux stats de Mouvement et de Conscience, 16 h | +5 | −2 | 3 % / 15 % / 40 % |

- **Besoin** de la dépendance : +90 par dose, puis −50 par jour (drogues légères) ou −33
  (dures). À 0 : **manque** = pensée −20, Conscience −10, risque de rupture (M9).
- **Sevrage** : jauge qui part de 50 et monte de 10 par jour sans dose ; à 100, le personnage
  est libéré.
- **Surdose** (drogues dures) : chaque dose +20 à +35, −100 par jour. 50 : Conscience −25 ;
  75 : à terre, séquelle cérébrale sans soin sous 2 jours ; 100 : mort. Plus 1 % de surdose
  majeure immédiate par dose.
- Accroche : une substance qui soigne mais dont le manque tue.

## M7 Toxicité et exposition

Une jauge unique de 0 à 100 : radiations, retombées, gaz, toxines ou Warp selon l'univers.

| Jauge | Effet | Séquelle par semaine : démence / cancer |
|---|---|---|
| 20 | Conscience −5 | — |
| 40 | Conscience −5, vomissements | 5 % / 2 % |
| 60 | Conscience −10 | 17 % / 6 % |
| 80 | Inconscient | 42 % / 16 % |
| 100 | Mort | — |

- **Exposition** : retombées +40 par jour, terrain pollué +20 ; un abri couvert annule les
  retombées ; masque −10, combinaison −30.
- **Élimination** : −8 par jour hors exposition.

## M8 Prothèses et implants

| Niveau | Exemples | Malus ou bonus sur la capacité (un membre) |
|---|---|---|
| Rudimentaire | Jambe de bois, crochet | −10 |
| Simple | Prothèse mécanique, bras en acier | −5 à −10 |
| Avancé | Bionique, augmétique de qualité | +5 |
| Exceptionnel | Archotech, relique du Mécanicus | +10 |

- Une partie artificielle ne saigne pas, ne fait pas mal, ne s'infecte pas.
- Contreparties : entretien (test de Technique après une blessure de la pièce), vulnérabilité
  aux impulsions électromagnétiques en SF, regard social selon l'univers.
- Implants d'organe : cœur ou poumon bionique (Souffle +5), œil bionique (Vue +5), implant
  antidouleur (douleur −10).
- **Chirurgie** : test de Médecine ; échec = complication (infection, ou la pièce fonctionne
  un palier en dessous).

## M9 Humeur et besoins

Le MJ tient un état d'humeur en 5 crans, sans compter les pensées une à une.

| État | Effet | Rupture |
|---|---|---|
| Serein | Le MJ peut accorder une inspiration : +5 sur un test choisi | — |
| Correct | Aucun | — |
| Tendu | Malus de −5 sur des tests choisis par le MJ | — |
| À bout | Malus de −10 sur des tests choisis par le MJ | Test de Volonté en y entrant ; échec = rupture majeure |
| Brisé | Malus de −20 sur des tests choisis par le MJ | Rupture majeure, sauf réussite critique |

- **Changer de cran** : le MJ monte ou descend d'un cran après un événement marquant (deuil,
  blessure grave, victoire, bon repas après la disette), à son jugement.
- **Rupture** : le MJ propose 2 ou 3 comportements du palier (larmes, colère, fuite,
  frénésie…), le joueur en choisit un et le joue. Ensuite l'humeur remonte d'un cran
  (catharsis). Variante dure : le MJ joue le personnage pendant la crise.
- **Repère RimWorld** : ruptures mineures sous 35 % d'humeur, majeures sous 20 %, extrêmes
  sous 5 %.
- **Besoins** : pas de jauge ; un état par besoin. Un besoin négligé fait perdre un cran
  d'humeur.

| Besoin | États | Au pire |
|---|---|---|
| Faim | Rassasié, Affamé, Affaibli | Affaibli : Conscience −5, puis −10 si ça dure |
| Repos | Reposé, Fatigué, Épuisé | Épuisé : s'endort sur place |
| Loisir | Détendu, Lassé | Lassé : l'humeur perd un cran |

Ces états reprennent les jauges Faim, Soif, Fatigue et Moral du pack Survie apocalyptique.

## M10 Passions et rouille

S'applique aux **attributs** et aux **compétences** (stats) du personnage. Il règle **quand**
une progression a lieu ; le **gain** reste celui de la section « Progression en campagne » de
`SKILL.md` (paliers +5, +3, +1 pour une stat ; +1 point pour un attribut).

- **Passion** sur un attribut, une stat ou une famille : aucune, intéressé, passionné.
- **Stat** : le gain arrive après un nombre d'usages marquants : aucune 8, intéressé 3,
  passionné 2 (rapport 1 à 4, proche des 35 % et 150 % d'XP de RimWorld).
- **Attribut, plus lent** : deux fois plus d'usages marquants (aucune 16, intéressé 6,
  passionné 4).
- **Humeur** : pratiquer une stat passionnante donne une pensée +8 (intéressé) ou +14
  (passionné), ou un cran de mieux avec M9.
- **Plafond** : une progression au plus par stat et par jour de jeu.
- **Rouille** : un score de 75 ou plus non pratiqué pendant un mois de jeu perd 5 d'affinité ;
  trait Bonne mémoire : pas de rouille. Les attributs ne rouillent pas.
- **Incapable** : l'histoire peut interdire une stat ; le test ne réussit alors que sur une
  réussite critique.

## M11 Suppression au feu

L'effet du feu ennemi sur le moral et l'action, même sans être touché. 4 états, décidés par
le MJ selon la situation :

| État | Situation | Repère d'effet |
|---|---|---|
| Normal | Pas de feu notable | Aucun |
| Sous le feu, pris pour cible | Échange de tir peu nourri | Le MJ le raconte, pas de malus fixe |
| Sonné | Feu nourri | −10 aux tirs, déplacement réduit |
| Supprimé | Feu très dense | Cherche un couvert, n'agit plus tant que le feu continue |

- Les états sont plus ou moins sensibles selon les traits : Nerveux plus sensible,
  Inébranlable moins, armure intégrale moins.
- La suppression marche dans les deux sens : un tir de suppression devient une vraie option
  tactique pour les joueurs.

---

## Format d'état dans la sauvegarde

Bloc optionnel `personnage_joueur.etat` (pour plusieurs joueurs, même structure dans chaque
entrée de `personnages_joueurs[]`). Ne remplir que les modules actifs.

```json
"etat": {
  "capacites": {"Manipulation": "Diminuée", "Conscience": "Gênée"},
  "blessures": [{"zone": "bras gauche", "gravite": "Grave", "type": "coupure", "soignee": true, "jour": 12}],
  "douleur": 20,
  "sang_perdu": 0,
  "maladies": [{"nom": "Infection", "G": 15, "I": 35}],
  "substances": [{"nom": "Champignon festif", "tolerance": 8, "besoin": null}],
  "toxicite": 0,
  "protheses": [{"zone": "bras gauche", "niveau": "Simple"}],
  "humeur": "Correct",
  "besoins": {"Faim": "Rassasié", "Repos": "Fatigué"},
  "passions": {"Arc": "passionné"},
  "suppression": "Normal"
}
```

En mode simple, `capacites` donne le palier ; en mode détaillé, le pourcentage.

## Affichage : `/sante(état)`

Hors-fiction, entre crochets, une ligne par module actif, sans narrer :

```
[Santé · Gideon
 M1 Capacités : Manipulation Diminuée (−10), Conscience Gênée (−5)
 M2 Blessures : bras gauche Grave (soignée), douleur 20
 M3 Saignement : arrêté, perte de sang 8
 Modules en pause : aucun]
```
