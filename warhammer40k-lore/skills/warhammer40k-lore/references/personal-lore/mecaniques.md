# Lore Personnel — Mécaniques [ZV]

Contient les règles maison, technologies modifiées, systèmes alternatifs inventés par l'utilisateur.

## Format d'entrée

```
### [Nom de la mécanique / technologie]
- **Relation au canon** : Étend | Remplace | Comble un vide | Contredit
- **Contenu** : [Description]
- **Divergence canon** : [Version officielle si contradiction — utilisée pour la note entre parenthèses]
```

---

## Concepts & mécaniques

### Moteur FSD (propulsion à bulle de distorsion)
- **Relation au canon** : Comble un vide
- **Contenu** : Propulsion pure pour les trajets intra-système et inter-systèmes proches, entre la propulsion conventionnelle (trop lente) et le saut Warp (trop dangereux et imprécis). Inspiré du Frame Shift Drive d'Elite Dangerous, avec des vitesses très inférieures. Détail ci-dessous.
- **Divergence canon** : Le canon ne connaît que la propulsion conventionnelle sub-luminique et le saut Warp, sans moteur intermédiaire.

#### Principe
- Le vaisseau reste dans l'espace réel et contracte l'espace devant lui pour le dilater derrière (bulle de distorsion). Le FSD ne touche jamais au Warp et n'utilise aucun champ Geller pour se propulser.
- Aucun saut FSD : propulsion continue. Le vaisseau reste toujours sous c dans son propre référentiel (la bulle), donc sans dilatation du temps.
- Il n'y a pas de mur à c, ni de limite de distance en soi : seules l'énergie et les contraintes du vaisseau comptent. Un vaisseau capable de tenir un FSD à très haute vitesse pendant un temps indéfini pourrait aller où il veut. En pratique, c'est un moteur de proximité (intra-système et voisinage), et le Warp garde l'avantage sur l'interstellaire lointain.

#### Vitesses de référence
0,1 c est une vitesse de référence (elle peut évoluer) : elle traverse le système solaire (~60 UA) en ~83 h. La vitesse réellement atteinte dépend de la puissance disponible sur le vaisseau face à la demande du FSD.

| Vitesse | Terre-Mars | Terre-Jupiter | Terre-Neptune | Étoile la plus proche (4,2 al) |
|---|---|---|---|---|
| 0,01 c (moteur civil lent) | ~20 h | ~2,5 j | ~17 j | 420 ans |
| 0,1 c (référence) | ~2 h | ~6 h | ~40 h | 42 ans |
| 1 c (haut de gamme) | ~12 min | ~35 min | ~4 h | 4,2 ans |
| 2 c (exceptionnel) | ~6 min | ~18 min | ~2 h | 2,1 ans |

Portée inter-système à 1 c : binaire à ~0,1 al ~5 semaines ; voisin à ~0,5 al ~6 mois (réservé aux gros vaisseaux capables de supporter la maintenance et le stress) ; au-delà de ~1 al, le Warp reprend l'avantage.

#### Modèle de puissance
```
P = (m · R · v / τ²) · g(β)        avec β = v / c
```
- m = masse, R = taille (rayon) de la bulle, v = vitesse, τ = temps caractéristique propre au drive (constante 1/τ², plus τ est grand plus le drive est efficace). Dimension : kg·m²·s⁻³, une puissance ; g(β) est sans dimension.
- g(β) décrit la montée de la demande énergétique avec la vitesse. **Elle reste à définir plus tard.** β_s (seuil où la courbe de vitesse devient raide, ~0,3 envisagé) et τ sont les valeurs à fixer.
- Abandonné : le modèle avec longueur optimale de bulle ℓ et exposant n, ainsi que l'exposant de masse.
- Effet de la taille : avec m ∝ L³ et R ∝ L, à vitesse égale P ∝ L⁴ (croiseur 10× plus long qu'une corvette : 10 000× plus de puissance). Les radiateurs ne croissent qu'en L² : un gros vaisseau est thermiquement défavorisé d'un facteur L².
- Calibrage indicatif : corvette (m = 5×10⁷ kg, R = 200 m) à 1 GW pour 0,1 c avec g(0,1 c) = 1 donne τ ≈ 5 h.
- Question ouverte sur g : à basse vitesse, P linéaire en v (g ≈ 1) ou en v³ (énergie cinétique par longueur de vaisseau) ?

#### Sprint, croisière et taille du vaisseau
| Régime | Petit vaisseau | Gros vaisseau |
|---|---|---|
| Sprint (minutes à heures) | Facile et peu coûteux, mais signature thermique forte | Très coûteux, réservé aux urgences |
| Croisière prolongée (semaines à mois) | Impossible : pas de stabilisateurs ni d'équipe de maintenance | Possible grâce à des systèmes lourds et capricieux |

Effet paradoxal : un gros vaisseau a un FSD beaucoup plus gourmand, mais peut bien mieux dissiper l'énergie et encaisser les contraintes, par des systèmes exotiques ou lourds et par des quantités de personnel dédié. Seul un gros vaisseau peut embarquer les systèmes qui permettent une croisière FSD très longue.

#### Mécanismes de dissipation et d'absorption
Dans le vide, la chaleur ne part que par rayonnement, éjection de matière ou stockage temporaire : tout le reste en est une variante.

| | Mécanisme | Principe | Limite | Lien 40k |
|---|---|---|---|---|
| 🌡️ | Radiateurs déployables | Rayonnement en σT⁴ : ~57 kW/m² à 1000 K, ~0,9 MW/m² à 2000 K (×16) | Surface ∝ L², fragiles au combat, visibles | Ailes et flèches de dissipation, ornées de rites |
| 🧊 | Puits thermiques | Absorption par fusion ou vaporisation d'un fluide (eau : ~2,7 MJ/kg) | 1 GW pendant 1 h ≈ 1300 t d'eau | Cuves-réservoirs sacrées, glace collectée sur comètes |
| 💨 | Purge de matière | Éjection de fluide chauffé ou de blindage ablatif | Consommable, laisse une traînée détectable | Mise au rebut d'éléments « souillés » |
| 🔦 | Rejet dirigé | Chaleur convertie en faisceau étroit (laser ou maser) tiré à l'écart | Dangereux dans l'axe, visible depuis l'axe | Lances de dissipation, confondues avec des armes |
| ♻️ | Récupération | Cycle thermodynamique qui reconvertit une partie de la chaleur | Plafonnée par Carnot | « Rites de cycle » du Mechanicus |
| 🌀 | Exutoire Warp / Puits de Geller | Chaleur déversée dans l'Immaterium (voir plus bas) | Fuites psychiques, attirance de démons | Le plus dangereux, le plus efficace |
| 🛡️ | Absorption mécanique | Quille interne découplée, amortisseurs actifs contre les marées de la bulle | Poids, maintenance continue | Adamantium, céramite, esprits-machines de coque |

Légende : 🌡️ dissipation passive, 🧊 stockage, 💨 perte de masse, 🔦 rejet ciblé, ♻️ récupération, 🌀 warp, 🛡️ structure.

- **Enchaînement typique** : sprint, le puits thermique encaisse ; croisière, les radiateurs prennent le relais ; surchauffe imminente, purge ou exutoire Warp (avec conséquences) ; la structure tient le stress mécanique tout du long.
- **Par classe** : petit vaisseau, uniquement 🧊 et 💨, tient peu de temps et recharge en escale ; croiseur, 🌡️ 🧊 🔦 lourds, tient des jours en croisière ; capital, tout plus l'exutoire 🌀, seul à tenir des semaines, au prix d'un cortège de rites et de Navigateurs.
- **Signatures de détection** : radiateurs = infrarouge ; purge = traînée de matière ; rejet dirigé = faisceau visible ; exutoire Warp = perturbations psychiques. Un vaisseau furtif doit tricher (par exemple tout stocker en 🧊 pour rester froid), ce qui contraint grandement ses capacités en FSD, ou trouver une astuce.

#### Exutoire Warp / Puits de Geller
Méthode de dissipation la plus efficace et la plus dangereuse. C'est un dispositif à part, sans lien avec la bulle de distorsion du FSD.
- **Principe** : un anneau de champ Geller inversé est monté autour du réacteur et des échangeurs du drive. Il ouvre volontairement une micro-brèche stable vers l'Immaterium dans laquelle la chaleur s'écoule au lieu de rayonner. Équipement ajouté au vaisseau, s'appuyant sur la technologie Geller et les Navigateurs déjà à bord.
- **Gains** : presque plus besoin de radiateurs (moins visible en infrarouge, moins vulnérable). Fraction de chaleur évacuée : 70 à 95 % selon l'ouverture, le reste par les voies classiques. Les effets découlent directement de ces gains énergétiques : un croiseur passe de ~0,01 c soutenable à ~0,3 c, un capital de quelques jours à plusieurs semaines (estimation).
- **Règle centrale du risque** : rien n'entre dans le Warp sans que le Warp rende quelque chose. Chaque joule déversé revient en pression psychique, proportionnelle à la puissance évacuée et à la durée. Maintenir l'ouverture demande une tension constante, comparable à celle d'un voyage Warp (choix retenu, ni échelle déterministe ni jet probabiliste).
- **Niveaux d'ouverture (propositions provisoires)** :

| Ouverture | Puissance évacuée | Effets |
|---|---|---|
| 🟢 Fermée | ~0 | Aucun |
| 🟡 Filet | Faible | Cauchemars à bord, esprits-machines nerveux, appareils qui déraillent |
| 🟠 Standard | Moyenne | Psykers instables, murmures, corrosion « spirituelle » de l'équipement, tentation de baisser la vigilance |
| 🔴 Pleine | Forte | Fissures récurrentes, apparitions, mutinerie, démons mineurs |
| ⚫ Rupture | Dépassement | La brèche s'élargit, le vaisseau devient une porte |

Légende : 🟢 sûr, 🟡 incident mineur, 🟠 dégradation grave, 🔴 danger létal, ⚫ perte du vaisseau. Facteurs aggravants : tempête Warp proche, faille Warp, Navigateur peu aguerri, durée ininterrompue, âge de la machine.
- **Contrôle** : ancre psychique (Navigateur, psyker sanctionné ou « prêtre du puits » qui tient l'ouverture) ; régulateur mécanique (esprit-machine dédié qui ferme la brèche au-delà d'un seuil, peut être trompé) ; rites (purification quotidienne, sceaux, litanies, cadence imposée par le Mechanicus).
- **Défaillances typiques** : ouverture rampante (la brèche s'élargit sans alarme) ; reflux (l'énergie revient, brûlant équipement ou équipage) ; corruption (l'esprit-machine du drive devient capricieux puis hostile) ; piège (un démon attiré par l'énergie se cramponne à la brèche).
- **Détection et factions** : visible pour les astropathes, les Eldars, les Nécrons et tout auspex Warp, mais invisible en infrarouge (discrétion thermique contre discrétion psychique). Imperium : usage naturel (Navigateurs, Astropathes), au prix d'un risque constant. Eldars : n'en ont pas vraiment besoin, leurs vaisseaux disposent d'autres moyens de déplacement. Chaos : ne craint pas le Warp et fait des sauts Warp même sur les courts trajets, donc le FSD et son exutoire lui servent peu. Nécrons : n'en ont aucun besoin.

#### Contraintes générales du FSD
- Impossible près d'une forte masse (puits gravitationnels) : décélération et approche en propulsion classique.
- Consommation énergétique et chaleur très élevées, donc usage continu limité.
- Signature détectable : idéal pour interceptions, embuscades et pièges.
- Fiabilité dépendante d'un rite du Mechanicus ou d'un esprit-machine capricieux.
- Interdiction possible par des champs de brouillage ou des mines Geller.
- Trajets inter-systèmes proches : maintenance rude et continue, ou technologie de canalisation du stress imposé au vaisseau.

#### Mines Geller (proposition)
Charge qui perturbe l'espace-temps local pour forcer un vaisseau à sortir du FSD.
- **Principe** : la charge ouvre une brèche Warp brève et instable sur la trajectoire ; la turbulence déforme localement l'espace-temps et fait s'effondrer la bulle de distorsion.
- **Effet sur le vaisseau** : sortie brutale en espace normal, choc sur la structure, surchauffe soudaine faute de dissipation, perte de contrôle possible de l'exutoire Warp.
- **Déploiement** : champs posés sur les routes prévisibles (approches de mondes, points de rendez-vous, couloirs commerciaux) ou lancés devant un vaisseau qui approche.
- **Détection** : les brèches en veille sont repérables par les auspex Warp et les Navigateurs, une mine inerte se voit peu.
- **Parades** : ralentir (une bulle moins tendue est plus stable), éclaireurs de tête, sortie volontaire du FSD avant la zone.

#### Points ouverts
- Origine du moteur : technologie rare et récente (prototype, privilège d'une faction ou d'un secteur) ou invention redécouverte du Mechanicus et mal comprise. Piste d'inspiration : dans Elite Dangerous, le FSD est un drive rétro-conçu à partir de technologie xéno.
- Forme de g(β) (comportement à basse vitesse et montée vers 1 c), valeurs de τ (unique ou par génération de drive et par faction) et de β_s.
- Tableau de référence par classe de vaisseau (vitesse soutenable et sprint maximal).
