<!-- Fichier généré par construire.py à partir de readme-modele.md : ne pas modifier à la main. -->
# JDR — boîte à outils de Maître du Jeu

Plugin de huit skills pour mener des parties de jeu de rôle avec Claude, avec un Narrateur
systémique inspiré des narrateurs de RimWorld, et pour faire vivre un monde par des événements
géopolitiques tirés au hasard. Version **0.10.0**.

Principe central : **le hasard fournit la surprise, Claude fournit la cohérence.** Le
Narrateur ne choisit jamais ses événements de tête. Un script tire un cadre pondéré et trois
mots sans rapport ; Claude les interprète pour imaginer l'événement.

## Installer les 8 skills ensemble

Les skills ne sont pas indépendants : des scripts lisent les fichiers d'un skill voisin. **Installe
le plugin entier**, jamais un skill isolé (sauf `obscure-maps`, autonome).

- **Où** : les 8 dossiers restent côte à côte dans le même dossier `skills/` du plugin. Les scripts
  retrouvent leurs voisins par ce chemin ; si le plugin est copié ailleurs, définir
  `JDR_SKILLS=<dossier qui contient gm-basic, gm-oracle…>`.
- **Qui appelle qui** : `gm-basic` et `gm-worlds` appellent `gm-oracle` (le tirage) et lisent
  `gm-univers` (packs et listes de mots). Sans `gm-oracle` ou `gm-univers`, `preparer_tirage.py`,
  `parametres.py` et `preparer_monde.py` s'arrêtent avec « skill introuvable ».
- **Ne pas renommer ni déplacer** un fichier d'un skill cité par un autre : `gm-oracle/scripts/tirage.py`,
  `gm-oracle/references/secours.md`, `gm-basic/references/narrateur/procedure.md`, `gm-basic/references/commandes.md`,
  `gm-basic/references/parametres.json`, `gm-univers/<pack>/`, `gm-univers/mots/`, `gm-oracle/assets/mots/generique.txt`.
- **Python 3.10+** pour les scripts ; `numpy`, `scipy` et `Pillow` seulement pour `obscure-maps`.
- Carte complète des liens : `couplage.md` du dépôt de développement (hors plugin).

## Skills inclus

| Skill | Rôle et déclencheurs |
|---|---|
| `gm-basic` | MJ universel, avec Narrateur systémique à la RimWorld, pour toute partie de JDR jouée, reprise ou préparée : scène, dialogue PNJ, action, jet de dés, ressources, briefing d'équipage, exploration, combat, intrigue. Aussi pour « qu'est-ce qui s'est passé ? », « je parle à X », « je tente de faire Y », « décris l'endroit où on est », /narrateur, /horizon, /passif, /pnj, /focale, /recul, /parametres, /tirage seul, (maintenant), (voir), (cacher). (mots) → gm-oracle ; (monde) → gm-worlds ; voix → gm-caractere ; sauvegarde → gm-memoire ; PNJ improvisé → gm-generateur ; lore hors partie → skills de lore. |
| `gm-caractere` | Fait parler chaque personnage selon son caractère, son statut et sa fonction : voix, registre selon le rang, intérêts, refus, fermeté ; pas toujours d'accord avec Florian. Déclencher à chaque interaction entre personnages, en partie (automatique avec /gm-basic) ou hors JDR : /caractere, /caractère, /fermete, faire parler, jouer ou interpréter un personnage, définir son caractère, statut ou fonction, dialogue, réplique, échange, PNJ qui répond, négocie, marchande, est interrogé, se dispute, débat, contredit, scène entre PNJ qui se parlent, « il dit quoi ? », « comment réagit-il ? ». Narration → gm-basic ; fiches sauvegardées → gm-memoire ; PNJ à inventer → gm-generateur. |
| `gm-generateur` | Improvise un PNJ, un lieu, un objet, une rumeur, une rencontre ou une petite table (météo, complication, nom rapide), pour tout univers (fantasy, SF, contemporain, horreur), vocabulaire neutre par défaut. Déclencher pour /gm-generateur, /generateur et tout élément imprévu : « génère-moi un PNJ », « j'ai besoin d'un lieu », « trouve-moi un objet », « donne-moi une rumeur », « improvise une rencontre », « un nom rapide pour… ». Événements du Narrateur → gm-oracle ; voix d'un PNJ existant → gm-caractere ; cohérence avec la campagne → gm-memoire. |
| `gm-memoire` | Sauvegarde de campagne de /gm-basic : état persistant (PNJ, vaisseaux, ressources, factions, intrigues, canon verrouillé, Narrateur, Horizon Glissant). Déclencher pour /gm-memoire, /save, /load, /etat, un fichier campagne-*.json, une session qui démarre, reprend ou se termine (« on reprend la partie », « où on en était ? », « sauvegarde la campagne », « nouvelle campagne », « fais un point d'état »), toute question d'état (trésorerie, jour de jeu, intrigues en cours, qui sait quoi, fiche sauvegardée d'un PNJ) ; propose un /save aux jalons majeurs. Se charge avec gm-basic ; voix → gm-caractere. |
| `gm-oracle` | Tire un cadre pondéré (domaine, catégorie, gravité…), un ancrage dans la campagne et trois ou quatre mots sans rapport, et fixe les règles pour en faire un événement surprenant mais cohérent. Déclencher pour /gm-oracle, /oracle, /tirage(mots), chaque tirage du Narrateur de gm-basic, « tire-moi trois mots », « inspire-moi », « surprends-moi », « donne-moi une idée d'événement », « relance ce mot ». /tirage seul, (maintenant), (voir), (cacher) → gm-basic ; (monde) → gm-worlds ; PNJ, lieux, objets à la demande → gm-generateur. |
| `gm-univers` | Packs d'univers à l'échelle du personnage (générique, Rogue Trader, Survie apocalyptique…) : domaines d'événements, seeds, mots par genre, univers et thème, jauges, ton, clichés à éviter. Déclencher pour /gm-univers, /univers, au démarrage, à la reprise et à chaque tirage du Narrateur (pack actif), et pour créer, modifier ou compléter un pack ou une liste : « crée un pack pour Cyberpunk », « ajoute des mots à la liste vaisseau », « quel univers est actif ? ». Conduite de partie → gm-basic ; monde ou État → gm-worlds ; aucune forme de /tirage. |
| `gm-worlds` | Packs d'époque à l'échelle d'un monde, d'une région ou d'un État (géopolitique, économie, société), ancrés sur la carte, avec des mots clés par époque inspirés des jeux Paradox, de l'Antiquité à l'espace. Déclencher pour /gm-worlds, /monde, /tirage(monde), /jets(on), /jets(off), « que se passe-t-il dans le monde ? », « tire un événement géopolitique », « événement pour tel État », « mots clés pour l'époque victorienne », « crée une époque ». /tirage seul et (mots) → gm-basic et gm-oracle ; PNJ, vaisseau, scène → gm-univers. |
| `obscure-maps` | Crée des cartes tactiques de bataille de JDR dans le style Obscure Battles (Jeffery Berry) : relief ombré, bois, champs, villages, cours d'eau, cartouche à échelles, palettes gris, hiver, olive, vert, ocre. Part d'une carte Azgaar (FMG, même un .map) : rivière, ville et distances réelles ; export orbat-mapper. Déclencher pour /obscure-maps, une carte de bataille, une carte tactique, une carte du champ de bataille, « une carte comme Obscure Battles », « à la Leuthen / Castiglione », une carte plus détaillée qu'un export FMG. Lire ou éditer un .map → plugin azgaars ; écrire un ORBAT → orbat-json. |

## Commandes

| Commande | Skill | Effet |
|---|---|---|
| `/pnj(nom)` | gm-basic | Fiche d'un PNJ, limitée à ce que le joueur sait |
| `/narrateur(Nom, D, x=X)` | gm-basic | Déclare ou change le Narrateur |
| `/horizon` et variantes | gm-basic | Fenêtre temporelle et événements programmés |
| `/passif` | gm-basic | Difficulté passive du monde |
| `/tirage` · `(voir)` · `(cacher)` · `(maintenant)` | gm-basic | Tirages du Narrateur (appelle gm-oracle) |
| `/tirage(mots)` · `/oracle` | gm-oracle | Trois mots d'inspiration |
| `/univers` · `/univers(id)` | gm-univers | Pack d'univers actif |
| `/monde` · `/monde(id)` · `/monde(liste)` | gm-worlds | Époque active du monde, changement, liste |
| `/tirage(monde)` | gm-worlds | Événements d'un tour de monde |
| `/focale(n)` · `/focale(auto)` | gm-basic | Granularité de la narration : de « pas à pas » à « montage » |
| `/caractere` · `/caractere(nom)` · `/caractere(nom: …)` · `/caractere(nom, mj)` | gm-caractere | Liste, affiche ou définit la fiche d'un personnage ; `mj` montre aussi les champs cachés |
| `/fermete` · `/fermete(n)` · `/fermete(nom, n)` | gm-caractere | Fermeté des PNJ, globale (1 à 3) ou par personnage |
| `/recul` | gm-basic | Annule la fin du dernier message si le MJ a pris la main sur ton personnage |
| `/parametres` | gm-basic | Tous les réglages : valeur actuelle, valeurs acceptées, effet, listes de mots du JDR |
| `/save` · `/load` · `/etat` | gm-memoire | Sauvegarde de campagne |
| `/obscure-maps` | obscure-maps | Carte tactique de bataille |

## Listes de mots de la campagne

Déposer des fichiers `mots-<nom>.txt` dans le projet Claude de la campagne : ils sont
ajoutés automatiquement aux tirages, sans repackager le plugin. Format dans `/gm-oracle`.

## Sans exécution de code

Mode de secours aux dés physiques : tables numérotées dans `gm-oracle/references/` et
`gm-basic/references/narrateur/procedure.md`.

## Fonctionnement interne

- Formules du Narrateur : `gm-basic/references/narrateur/` (`archetypes.md`, `difficulte.md`,
  `dynamique.md`, `horizon.md`, `procedure.md`) et `gm-basic/scripts/preparer_tirage.py`.
- Formats du tirage : `gm-oracle/SKILL.md` et `gm-oracle/scripts/tirage.py`.
- Contrat d'un pack d'univers : modèle commenté `gm-univers/_gabarit/` ; époques du monde : `gm-worlds/epoques/`.
- Schéma de sauvegarde (`gm-memoire/1.1`) : `gm-memoire/references/schema.md`.

## Historique

- **0.10.0** — allègement sans perte de fonction : descriptions (déclencheurs) et SKILL.md plus courts, détails déplacés dans les `references/` ;
  frontières entre skills explicitées (formes de `/tirage` réparties entre gm-basic, gm-oracle et gm-worlds ; `gm-caractere` se déclenche à chaque
  interaction entre personnages : réplique, négociation, dispute, scène entre PNJ) ; couplage entre skills documenté (`couplage.md`) ;
  police inutilisée (`ZillaSlab-MediumItalic`) et document de conception retirés du paquet ; chemin ambigu de `gm-memoire` corrigé.
  Scripts Python, commandes, formats de données et schéma `gm-memoire/1.1` inchangés.
- **0.9.0** — version de départ : 8 skills, `/focale`, `/parametres`, `/caractere` et `/fermete`, événements de monde, cartes de bataille.

## À venir

- Brancher `/gm-generateur` sur la banque de mots et les packs d'univers
- Calibrer les poids après quelques sessions réelles
