# Changelog — gmworlds

## 0.41.0 — 25/12/2026
- **Fiches périmées** : `gmw_moteur.py` signale les fiches créées par une version du plugin qui ignorait une source (avant la 0.29.0 : les notes de la carte), même après une actualisation. Nouvelle option `preparer --recreer`, sur accord de Florian : tout est redécidé, les anciennes fiches sont archivées.
- **La carte fait loi** : corrections de Florian, puis chiffres de la carte, puis ses notes, puis la fiche (la fiche passait avant les notes). Écrit aussi dans `gm-incarnation` et en tête des notes jointes aux dossiers.
- `gm-incarnation`, **secrets** : dossier filtré obligatoire ; interdiction de parcourir `moteur/` ou la banque, même pour retrouver ses propres personnages.
- `gm-incarnation`, **débats développés** par défaut : répliques de plusieurs phrases qui se répondent ; débat court sur demande.
- `gm-incarnation`, **un seul journal** par État : `journal --reporter` y ajoute, sans doublon, les entrées écrites ailleurs.
- `gm-incarnation`, **dépêches** : un État qui a sa propre discussion n'est jamais joué par une autre ; la liste (`incarnations/discussions.md`) est en tête des dossiers.
- `gm-incarnation`, **calendrier** : une ligne `Calendrier : …` de la chronique fixe la date jouée ; absente, le dossier demande de poser la question à Florian.
- `gm-incarnation`, **dossiers allégés** : vue publique complète des seuls États proches (voisins, alliés, ennemis en guerre, suzerain, vassaux), une ligne pour les autres ; commande `public` pour le détail.
- **Homonymes** : règle V27 (avertissement), un même nom de personnage dans plusieurs États.

## 0.40.0 — 24/12/2026
- `gm-incarnation` connaît la **géographie** : la fiche de l'atlas (`atlas/`, écrit par `azgaars-geographie`) est jointe aux dossiers d'État et d'acteur. Sans atlas, un avertissement demande de ne rien deviner.
- Règles de dialogue : vérifier les frontières, pas d'invasion sans frontière commune, passage ou flotte ; délai des nouvelles et des dépêches.

## 0.39.0 — 24/12/2026
- `gm-incarnation` : le **gardien des secrets** remplace les agents de faction. Un seul agent par État garde les complots et répond par des faits bruts ; la discussion joue tout et interprète sans connaître l'intrigue.
- L'intrigue est écrite une seule fois par Sonnet, puis gardée par Haiku. Un carnet unique par État (`secrets/carnet.md`) remplace les carnets par faction.
- Le gardien n'est interrogé que lorsqu'un complot est susceptible d'intervenir : sujets de veille, enquête, geste de l'État, rendez-vous, demande de Florian.
- Toute manœuvre laisse une trace visible et finit par avoir une conséquence ; un fait ne nomme jamais un contact secret.

## 0.38.0 — 24/12/2026
- `gm-incarnation` : les agents sont réservés aux **factions à secrets**, dans les affaires très importantes. Les personnages et les scènes ordinaires sont joués par la discussion seule.
- **Carnet secret** par faction (`gmw_incarnation.py carnet`) : écrit par l'agent, jamais ouvert par la discussion, lisible par l'arbitre.
- Secrets à trois niveaux (réserve, manœuvre, complot) qui montent ou retombent selon le jeu ; un complot n'éclate qu'avec l'accord de l'arbitre.
- Agents dormants, réveillés quand l'affaire les touche ou en fin de tour. Accord demandé une fois par faction. Cartes de jeu facultatives.

## 0.37.2 — 24/12/2026
- `gm-incarnation` : un chef de groupe sans fiche de caractère est joué d'après les intérêts de son groupe ; le skill ne propose plus de lui créer une fiche.

## 0.37.1 — 24/12/2026
- `gm-incarnation`, premier essai sur de vraies fiches : les fiches de personnages dont le nom est en gras (ancienne banque `docs/`) sont maintenant trouvées ; elles étaient ignorées.
- Consignes des agents : ne plus réciter les répliques de référence, choisir vraiment une position, lire un seul fichier au lieu d'un dossier collé.
- Coût mesuré des agents noté dans `references/agents.md` ; cas des chefs de groupes sans fiche de caractère.

## 0.37.0 — 24/12/2026
- `gm-incarnation` : système d'**agents** pour jouer les personnages (`references/agents.md`). Haiku par défaut, Sonnet pour un personnage central et ambigu ; la discussion garde la décision.
- Agents créés à chaque scène ; **agents dormants** en option, gardés un moment quand Florian le veut et réveillés quand leur personnage intervient. Le journal reste la sauvegarde.
- **Cartes de jeu** : comment jouer un personnage, générées depuis sa fiche, qui fait toujours foi. Une empreinte signale une carte périmée dès que la fiche change (`gmw_incarnation.py carte`).
- Consignes contre la caricature et la dérive ; contrôle de chaque réplique, une seule reprise.
- Accord toujours demandé avant de lancer, pour la scène ou en gardant les agents, au choix de Florian.
- `preparer --acteurs` : un dossier par acteur, pour une discussion qui n'a pas accès à `moteur/`.

## 0.36.0 — 24/12/2026
- Nouveau skill `gm-incarnation` : une discussion **joue** un État, une faction, ou tient le rôle de coordinateur / maître du jeu. Souverain, partis, assemblées et contre-pouvoirs prennent position selon leurs intérêts, leur culture, leur religion et leur caractère, puis l'État décide.
- Trois modes : libre, forcé, dé (lancé par Florian, sur demande). Initiatives désactivées par défaut.
- **Brouillard de guerre** par script (`gmw_incarnation.py`) : un État ne lit que le côté public des autres, un acteur ne lit que ce que sa place lui permet. Liste de champs autorisés : un champ inconnu reste caché.
- Sous-agents proposés seulement pour les affaires à secrets, et lancés seulement avec l'accord de Florian, à chaque scène.
- Mémoire de partie dans `incarnations/`, à côté de `moteur/` : la carte et `moteur/` ne sont jamais modifiés.

## 0.35.0 — 24/12/2026
- `gm-vehicules` 0.7.0 : **méthode de dessin** (`references/methode.md`) : cotes, ordre des couches, caisse et tourelle, gabarit de char testé, relevé d'un véhicule sur une image, passage aux autres vues, relecture. Le skill garde la méthode, pas les véhicules dessinés.

## 0.34.1 — 24/12/2026
- `gm-vehicules` 0.6.1 : trois schémas nommés avec `--schema` : `presentation` (par défaut), `generale` (trois vues), `technique` (coupe). `--vues` et `--coupe` marchent toujours.

## 0.34.0 — 24/12/2026
- `gm-vehicules` 0.6.0 : **vues de face et de dessus** ; planche « trois vues » (`--vues`) à la même échelle, avec cotes et traits de rappel. Les neuf exemples les ont, variantes et camouflages compris.
- 11 nouvelles pièces vues de face ou de dessus ; `symetrie` pour ne dessiner qu'un côté ; contrôle de la largeur.
- Les parties nuancées (masques, casemates) prennent maintenant le camouflage.

## 0.33.0 — 24/12/2026
- `gm-vehicules` 0.5.0 : **vue en coupe** sur demande (`--coupe`), dans le même style : parois coupées, intérieur simplifié, repères numérotés et légende par système. 17 nouvelles pièces ; exemple sur le char moyen de 1943.
- Clé `estime` : « ≈ » devant les mesures d'un véhicule relevé sur une image.

## 0.32.0 — 24/12/2026
- Nouveau skill `gm-vehicules` (0.4.0) : planches de véhicules militaires de profil, cotées en millimètres réels, avec repères, détail agrandi, caractéristiques et taille face à un homme.
- Catalogue de pièces à ID (roues, trains de chenilles, bouches à feu, équipements, marquages) et 12 camouflages, avec recherche en langage courant.
- Variantes (forme) et habillages (couleurs) sur une même fiche ; comparaison de plusieurs véhicules à la même échelle.
- Bande « Armement » : calibre, nombre, emplacement et munition de chaque arme, reliés au dessin par des repères numérotés.
- Neuf exemples : deux canons, cinq chars, un VCI 8×8, un camion 6×6.

## 0.31.0 — 24/12/2026
- `gm-militaire` sépare l'**identité** durable d'une armée de sa **situation** : la guerre ou la crise du moment ne nourrit plus les traits, la doctrine, les atouts ni les faiblesses.
- La géographie, les colonies et les vassaux sont examinés à chaque fois ; nouveau champ `variantes` pour les troupes régionales, coloniales ou vassales.
- **Adaptations** à une situation exceptionnelle (`forces.adaptations`, deux au plus), décidées par trois questions ; en cas de doute, `forces.aSurveiller`. Une adaptation ne rejoint l'identité qu'avec l'accord de Florian.
- `gmw_section.py` garde et signale une adaptation oubliée lors d'une réécriture. Fiche d'État en `gmworlds-etat/1.5` : champs facultatifs, les fiches existantes restent valides. Azgaars 1.17.0 les affiche.

## 0.30.0 — 24/12/2026
- `gm-militaire` définit l'identité d'une armée : traits signature, influences partagées, doctrine par milieu, armement, aspect (en texte), traditions, devise, unités emblématiques, atouts et faiblesses ; modèles précis d'armes sur demande.
- Méthode en cinq étapes ; les ressemblances entre armées proches sont admises quand elles s'expliquent.
- Fiche d'État en `gmworlds-etat/1.4` : champs facultatifs, les fiches existantes restent valides. Azgaars 1.16.0 les affiche dans les notes.
- `gmw_notes.py` donne aussi les voisins de l'État.

## 0.29.0 — 24/12/2026
- **Les skills de domaine lisent désormais les notes de la carte** (lore) en usage normal : la décision D10 ne les écarte plus que pendant les tests contre l'étalon.
- Priorité : corrections de Florian, puis fiche à jour, puis notes. Une note d'État au modèle en 4 couches est signalée, car elle peut venir d'une ancienne fiche.
- Nouvel outil `gmw_notes.py CARTE.map --etat N` : affiche en texte les notes qui concernent un État, sans rien écrire.

## 0.28.0 — 24/12/2026
- Les 11 skills du moteur passent du préfixe `gmworlds-` à `gm-` : `gm-culture`, `gm-diplomatie`, `gm-economie`, `gm-militaire`, `gm-moteur`, `gm-partis`, `gm-personnages`, `gm-politique`, `gm-profils`, `gm-societe`, `gm-synthese`. Les anciens noms restent dans les descriptions.
- Formats de données inchangés (`gmworlds-etat/1.3`, `gmworlds-index/1.0`…) : les dossiers `moteur/` existants restent valides.
- Renvois mis à jour vers les skills du plugin jdr, renommés en `jdr-…`.
- Bibliothèque `fmg/` recopiée d'azgaars 1.15.1 (textes seulement).

## 0.27.0 — 24/12/2026
- Skills de dessin renommés avec le préfixe `gm-` : `planche-uniformes` → `gm-planche-uniformes`, `drapeaux` → `gm-drapeaux`, `armurerie` → `gm-armurerie`. Contenu et fiches inchangés ; les anciens noms restent dans les phrases de déclenchement.

## 0.26.0 — 23/12/2026
- `planche-uniformes` 1.11.0, étape 4 (premier lot) : **19 nouvelles pièces**. Casque de vol, casque d'équipage de char, bonnet de marin, col à grands revers, capuche rabattue, fermeture croisée asymétrique, gilet de sauvetage, short, quatre pistolets-mitrailleurs, cinq mitrailleuses légères, deux lance-roquettes (formes génériques).
- **127 nouvelles tenues** : 63 pour 1914-1918 (France, Royaume-Uni, Australie, Allemagne, Russie, Autriche-Hongrie, Italie, Empire ottoman, États-Unis) et 64 pour 1939-1945 (URSS, Royaume-Uni, États-Unis, France, Italie, Japon). 192 tenues au catalogue.
- Tenues allemandes de 1939-1945 mises à jour avec ces pièces ; cinq tenues plus anciennes reçoivent une arme automatique d'époque.
- Recherche : le fantassin passe en tête d'une demande générale ; surnoms des armes reconnus.

## 0.25.0 — 23/12/2026
- `planche-uniformes` 1.10.0, étape 3 du catalogue, armée d'essai : **27 nouvelles tenues allemandes 1939-1945** (30 en tout, 65 tenues au catalogue). Armée de terre (1940, 1943, 1945, hiver, désert, montagne, chars, canon d'assaut, appui, génie, radio, santé, prévôté, officier, général), Luftwaffe, marine, milice. Aucun insigne nazi.
- Recherche : au-delà des six premières, les autres tenues sont listées par leur ID.
- Réglages `passepoil_col` (liseré du col seul) et `bord` (brassard).
- Formes encore manquantes notées dans `references/catalogue.md` pour l'étape 4.

## 0.24.0 — 23/12/2026
- `planche-uniformes` 1.9.0, étape 2 du catalogue modulable : les vestes se découpent en **éléments interchangeables**. Six nouveaux cols, 10 manches, 10 poignets, 11 fermetures, 10 poches, 11 bas de veste et 4 bas de pantalon, soit 62 nouveaux ID (243 pièces en tout).
- Dix vestes changent de tout, cinq autres de manches et de poignets. Bras pliés compris : manches retroussées, coudières et parements suivent l'arme.
- Assemblages impossibles refusés avec une explication ; recherche étendue (« pantalon à revers », « manteau fourrure ») ; `--fiche` indique les réglages propres à chaque élément.
- Brodequins acceptés avec le pantalon droit et le treillis.
- Nouvel exemple `declinaisons.json`. Les planches existantes sont inchangées.

## 0.23.2 — 23/12/2026
- `planche-uniformes` 1.8.2 : queue de détente remise dans le bon sens sur les 16 armes à feu (creux vers la bouche). Pontets et détentes passent sous le bois et la culasse au lieu d'être posés dessus. Levier du `fusil_levier` redessiné le long de la poignée ; vis cachée du `fusil` déplacée ; platine du `mousquet` et bas de crosse du `fusil_pompe` ajustés.
- `armurerie` 0.1.2 : ces deux règles sont écrites dans le guide des fiches ; pistolet d'exemple corrigé.

## 0.23.1 — 23/12/2026
- `planche-uniformes` 1.8.1 : crosses en bois redessinées d'après des références de Florian (`fusil`, `mousquet`, `fusil_levier`, `fusil_barillet`, `fusil_semi`, `fusil_pompe`, `mitraillette`) : lignes droites, crosse qui descend, décroché court pour le pouce, demi-poignée anguleuse. Tracé commun `_crosse()`, pour que toutes les crosses suivent la même règle.
- `armurerie` 0.1.1 : la règle est écrite dans le guide des fiches d'armes.

## 0.23.0 — 23/12/2026
- `planche-uniformes` 1.8.0, étape 1 du catalogue modulable demandé par Florian : 181 pièces et 38 tenues ont un **ID** unique (`emplacement.famille.precision`) et une fiche d'identité (nom, description, pays, époque, genre, mots-clés).
- **Recherche en langage courant** (`--chercher "armée allemande années 1940"`) : tenues prêtes d'abord, puis dix pièces au plus, approchants signalés. `--fiche`, `--apercu` (images avec l'ID dessous), `--index`, `--verifier`.
- **Tenues** : `"tenue": "tenue.allemagne.fantassin-1940"` habille un soldat, le reste de la fiche la modifie. Les ID marchent partout ; les anciens noms aussi, et les planches existantes sont inchangées.
- Cols et chaussures choisis par ID : assemblage impossible refusé, avec la liste de ce qui convient.
- Guide `references/catalogue.md` : choix des ID, règle de tri, contrôle, étapes suivantes.

## 0.22.1 — 23/12/2026
- `planche-uniformes` 1.7.1 : avant de dessiner, inventaire obligatoire des pièces demandées (existe, approchant, manque). Plus de remplacement silencieux : Florian choisit entre l'approchant, une nouvelle pièce ou rien.

## 0.22.0 — 23/12/2026
- Nouveau skill **`armurerie`** (0.1.0) : une arme se dessine une fois, dans une fiche cotée en millimètres ; le script en tire la planche détaillée (repères, détail agrandi, caractéristiques), la silhouette et la version simplifiée portée par un soldat. Comparaison de silhouettes, habillages par univers, contrôle des fiches.
- Les armes créées sont conservées dans le plugin `lore-perso` (`concepts/armes/`), pas ici.
- `planche-uniformes` 1.7.0 : `"arme": {"fiche": …}` fait porter une arme de l'armurerie, recolorable. Crosses affinées à la poignée avec un creux pour le pouce (`fusil`, `mousquet`, `fusil_barillet`, `fusil_semi`, `fusil_pompe`, `mitraillette`) et mains replacées dessus. Le tambour de la `mitraillette` se voit par la tranche.
- Dessin commun : `commun/dessin/fiche_arme.py`.

## 0.21.0 — 23/12/2026
- `planche-uniformes` 1.6.0. **Armes à feu** redessinées dans un style « planche d'arsenal » (trait fin, aplats mats, pièces mécaniques lisibles), d'après des références choisies par Florian ; quatre modèles de plus : `fusil_levier`, `fusil_barillet`, `fusil_semi`, `fusil_compact`.
- **Armes blanches** biseautées ; dix de plus : `glaive`, `rapiere`, `sabre_abordage`, `machette`, `couteau`, `poignard_tranchee`, `hache`, `masse`, `epee_chaine`, `lame_energie`. Option `orne` pour les chefs et les légendes : même silhouette, finitions plus riches. Fourreaux taillés sur la lame ; courbure du sabre corrigée.
- **Postures** des armes blanches : `pommeau`, `sol`, `canne`, `garde`, `dos`, choisies selon l'arme ; l'ancienne pose à bras tendu disparaît.
- **Deux guerres mondiales** : coiffes `casque_para`, `casque_bol` (trois modèles, plumes), `casque_tankiste`, `rogatywka`, `kabalak`, couvre-nuque sur toute coiffe ; vestes `gymnasterka`, `blouse_saut` ; équipements `boite_masque`, `jumelles`.
- **Casques** refaits pour la ressemblance : allemand (modèles 1916 et 1935), Adrian, Brodie, M1 ; `papakha` et `chapka` en laine bouclée.
- Quatre exemples (24 tenues de 1914-1918 et 1939-1945, chefs et légendes), tests des postures, des casques et de la silhouette des armes ornées.

## 0.20.0 — 23/12/2026
- `planche-uniformes` 1.5.0 : six casques étanches gothiques aux silhouettes distinctes (`vide_combat`, `vide_meurtriere`, `vide_hublots`, `vide_ogive`, `vide_grille`, `vide_mortuaire`) et guide pour les attribuer selon le régiment.

## 0.19.0 — 23/12/2026
- `planche-uniformes` 1.4.0 : bras pliés et mains qui tiennent l'arme. Ports `pied`, `bretelle`, `dos`, `patrouille` (remplace l'arme posée sur la poitrine ; `poitrine` reste accepté) et `port_haut`, choisis par Florian. Les bras mécaniques et les avant-bras d'armure suivent la position ; un bouclier impose le port à une main.
- Exemples variés, test de toutes les armes dans toutes les positions.

## 0.18.1 — 23/12/2026
- `planche-uniformes` 1.3.1 : armes agrandies et mises à l'échelle du soldat (545 unités par mètre). Une arme portée sur la poitrine a la même taille qu'en main (elle était réduite à 68 %) ; armes du bandeau plus grandes, sur toute la largeur dès qu'il y en a deux.

## 0.18.0 — 23/12/2026
- `planche-uniformes` 1.3.0, lot « science-fiction gothique » : 5 coiffes (casque_joues, casque_scaphandre, bandana, chech, mitre), lunettes relevées sur toute coiffe, 3 éléments de visage (masque_acier, respirateur, oeil_bionique), 2 vestes (veste_matelassee, debardeur), 11 équipements (plastron_tranchee, carapace, boitier_respirateur, reservoirs, radio_dorsale, grenades, tablier, tabard, harnais_saut, bras_mecanique, bouclier), plaques d'identité, 7 armes (fusil_laser, lance_flammes, fusil_pompe, lance_grenades, pistolet_laser, pelle, massue).
- Options : camouflage `eclats`, capote à `pans_releves`, `patte` de boutonnage, `anneaux` de combinaison, `renforts` et `jambieres`, genouillères sur tout pantalon, cartouchières `longue`. Une arme courte tenue en main se porte canon vers le bas.
- Guide des régiments par milieu, exemple `regiments_gothiques.json`. `drapeaux` 1.0.1 : 4 emblèmes de plus.
- Test : toutes les pièces du catalogue se dessinent.

## 0.17.0 — 23/12/2026
- Nouveau skill **`drapeaux`** (1.0.0), séparé de `planche-uniformes` à la demande de Florian : drapeau seul en PNG et SVG (fond transparent, aux bonnes proportions), variantes (civil, guerre, étendard…), planche légendée d'une nation ou d'un monde entier.
- Source unique **`commun/dessin/`** (primitives, drapeaux et emblèmes, rendu), recopiée par `construire.py` dans les deux skills. `scripts/base.py` et `scripts/drapeau.py` de `planche-uniformes` y sont déplacés.
- Drapeaux : `ratio`, 5 formes, fonds `gironne` et `damier`, `guindant`, emblèmes répétés (cercle, arc, ligne, colonne), armoiries (`champ`, `charge`, `bord`), 10 emblèmes de plus.
- `planche-uniformes` 1.2.0 : accepte une fiche du skill `drapeaux` (`"drapeau": "nation.json#variante"`) ; correction de l'étendard porté, dont la hampe était du mauvais côté.
- Tests : `test_dessin.py`.

## 0.16.0 — 23/12/2026
- Nouveau skill **`planche-uniformes`** (1.1.0) : planches d'uniformes militaires fictifs en PNG et SVG (drapeau, titre, lore, armes, soldats étiquetés), du Moyen Âge à la science-fiction, à partir d'une fiche JSON. Autonome : rien n'est recopié de `commun/` ; il peut lire une fiche de `moteur/etats/` pour rester fidèle à un État, sans jamais y écrire. Rendu PNG par `rsvg-convert`, `cairosvg` ou Chrome (seul skill du plugin à sortir de la bibliothèque standard).

## 0.15.1 — 20/12/2026
- Bibliothèque `fmg/` d'Azgaars 1.15.0 : cartes **FMG 1.163.0** (biomes et bases de noms rangés dans les réglages, climats de Köppen) et lecture des anciennes cartes depuis la 1.108, converties en mémoire.
- `gmw.io.charger_carte` : une ancienne carte convertie est lue avec un avertissement qui dit ce qui manque ; une carte que la bibliothèque ne sait pas convertir est refusée clairement.

## 0.15.0 — 20/12/2026
- Valeurs calculées écrites dans les fiches (format 1.3), pour qu'Azgaars n'ait plus rien à calculer : `niveau` de chaque groupe de la scène, `poids` (somme des poids de ses groupes) et `niveau` de chaque parti. `gmw_section.py` les écrit après les corrections, `recalculer` les remet à jour, `gmw.regles.deduire_valeurs` fait le calcul.
- Vérificateur **V26** : ces valeurs doivent être présentes et justes (erreur en format 1.3, avertissement pour une fiche plus ancienne, à régénérer). Schéma `etat` 1.3 (`partis[].poids`), contrat et skills mis à jour, fiche d'essai complète en 1.3, `tests/test_valeurs_calculees.py` (215 tests OK avec carte).

## 0.14.1 — 12/12/2026
- Descriptions des skills : les chevrons (`<id>-<slug>`, `<domaine>`) sont remplacés par des accolades, refusés par claude.ai (balises XML).

## 0.14.0 — 11/12/2026
- Partis et mouvements, lot C : essai de génération (Mshiris, Amaia, Tseia, Ferevilia) vérifié par V01 à V25, 0 erreur, 0 avertissement ; Azgaars 1.14.0 affiche les nouvelles sections (test `tests/test_azgaars_partis.py`, 209 tests OK). Aucun changement de code gmworlds.

## 0.13.0 — 11/12/2026
- Partis et mouvements, lot B : skill **`gmworlds-partis`** (décrit par jugement le mode des partis permis par le régime, les partis qui regroupent des groupes de la scène, puis les mouvements : type du profil, soutien, radicalisme, demandes en vraies lois du profil, pressions). Le domaine `partis` (ordre 72) lui est rattaché au lieu de `gmworlds-politique` (`domaines.json`, `manifeste.json`).
- Vérificateur **V19 à V25** : V19 (un groupe dans un seul parti, groupes existants, niveau du parti), V20 (mode admis par le régime, interdits, unique, plafond), V21 (un parti et ses groupes du même côté du pouvoir), V22 (type et catégorie du profil, soutien au moins égal au seuil de maintien, demandes = lois du profil, pressions sur des groupes existants), V23 et V24 (mouvement dangereux oublié de la synthèse, demandes déjà la loi, radicalisme sans écart), V25 (approbation : radical au pouvoir absent de la synthèse, loyal alors que son mouvement conteste une loi) ; V16 contrôle aussi le nombre de mouvements.
- Inertie de la couche dynamique étendue à `partis` et `mouvements` (`regles.json` › inertie : `glissementSoutienMax` 5, `glissementRadicalismeMax` 1) ; en actualisation, `partis` est revu avec la scène.
- `gmw_section.py` : `--reperes` ajoute les réglages de partis du régime, les groupes de la scène et les types de mouvement avec leurs seuils ; contrôle par V01 à V25.
- `gmw_tableaux.py` : `partis.csv` et `mouvements.csv` (écrits seulement si une fiche a la section, contrôlés par V15).
- Skills `gmworlds-politique` (niveau, approbation, raison), `-synthese` (mouvements dangereux), `-personnages` (chefs), `-moteur` (inertie, tableaux).
- Tests : `test_partis_verif.py`.

## 0.12.0 — 11/12/2026
- Partis et mouvements politiques (conception validée par Florian le 11/12) : lot A, schémas et données. Fiche d'État en format **1.2** (champs facultatifs, une fiche 1.0 ou 1.1 reste valide).
- Fiche : sections `partis` (`modePartis`, `electionsAns`, partis qui regroupent des groupes de `scene`) et `mouvements` (soutien en %, radicalisme passif / agitateur / protestataire / émeutier, `pressions` : effet et intensité de 1 à 3) ; groupes de `scene` : `niveau`, `approbation` (7 noms : radical, hostile, mécontent, neutre, satisfait, favorable, loyal, jamais de chiffre), `raison`.
- Niveaux d'influence (`regles.json` › `scene.niveaux`) : dominant 40 et plus, puissant 20 à 39, influent 5 à 19, marginal 1 à 4, infime moins de 1 (poids décimal permis). Un parti a le niveau de la somme des poids de ses groupes.
- Somme des poids : « environ 100 », tolérance 0,5 plus 1 point par groupe infime, au plus 5 (V05) ; V05 contrôle aussi qu'un `niveau` écrit correspond au poids ; V16 ne compte plus les groupes infimes.
- Profils : `regimes[].partis` (modes admis, défaut, plafond, élections) pour les 88 régimes des 9 profils d'époque, de genre et d'univers ; `partis` (formes et regroupement) ; 5 à 8 types de `mouvements` par profil (catégorie, groupe associé, lois voulues et refusées, radicalisation). Seuils de création et de maintien des mouvements et nombre de mouvements selon la taille dans `regles.json`.
- `domaines.json` : domaine `partis` (ordre 72, sections `partis` et `mouvements`, couche dynamique) ; `personnages` et `synthese` en dépendent. Son skill `gmworlds-partis` arrive en 0.13.0 ; en attendant, il est rattaché à `gmworlds-politique`.
- Tests : `test_partis.py` (niveaux, tolérance, V05, V16, schémas, profils).

## 0.11.0 — 11/12/2026
- Fiches plus riches (retours 3 à 6 de Florian) ; fiche d'État en format **1.1** (champs facultatifs, une fiche 1.0 reste valide).
- Groupes d'intérêt : nombre selon la population et le profil (`regles.json` › `richesse`, 5 paliers de 5-7 à 12-16 groupes ; `ajustementGroupes` par profil), lu par `gmw_section.py … --reperes` ; plusieurs factions d'un même milieu permises ; nouveaux champs `chef`, `leviers`, `revendications`. Avertissement V16.
- Atouts et fragilités : minimum selon la taille (3 à 7 chacun), une phrase appuyée sur un fait de la carte ; `enjeux`. Avertissement V17.
- Qui décide les lois : `politique.organes` (nature, composition, désignation, rôle), `legislatif.role`, `processusLegislatif`, `glossaire` ; profils : `legislatifs` décrits pour chaque régime et `glossaire`. Avertissement V18 ; V11 contrôle les ids d'organes.
- Détails par domaine : économie (`ressources`, `echanges`, `infrastructures`, `acteurs`), société (`urbanisation`, `tensions`, `conditions` des strates), culture (`langues`, `valeurs`, `education`), militaire (`commandement`, `equipement`, `marine`, `moral`, `menaces`), diplomatie (`strategie`, `enjeu`) ; skills de domaine et `jugement.md` mis à jour.
- Profils plus variés (données seulement) : 2 à 4 régimes, 1 à 2 domaines de lois et 3 à 9 groupes de plus par époque, fantasy élargie, organes législatifs Warhammer 40K.
- `tests/test_richesse.py`. Essai : Mshiris, Tseia, Amaia, Ferevilia dans `moteur-etats/essai-lot-g/`.

## 0.10.0 — 11/12/2026
- Banque : `docs/` à côté de la carte est **recopié automatiquement** dans `moteur/banque/` à chaque `preparer` (`gmw.moteur.recopier_docs`, `banque.origine = docs`) : copie seulement, rien n'est supprimé, un fichier différent déjà présent n'est jamais écrasé (avertissement). Sans `docs/`, banque générée par le moteur. `gmw_migrer_docs.py` reste pour une copie à la main (`--remplacer`).

## 0.9.0 — 11/12/2026
- Tous les CSV générés réunis dans `moteur/tableaux/` : `finances.csv`, `puissance.csv`, et désormais `relations.csv` et `attitudes.csv` (matrices tirées des fiches, **toujours** produites, banque copiée ou non). `moteur/banque/` ne garde que la banque qui fait foi (personnages, fichiers copiés de `docs/`). Fiches JSON inchangées.
- **Jamais de CSV obsolète** : régénération automatique après chaque écriture de fiche ou de faits (`gmw_section.py`, `preparer`, `recalculer`, `terminer`, `gmw_faits.py`) ; nouvelle règle **V15** du vérificateur (erreur si un CSV diffère des fiches) ; `gmw.tableaux.ecarts`.
- Compatibilité : lecture `banque/<fichier>`, sinon `tableaux/<fichier>` (`gmw.banque.fichier`, `gmw_relations.py`, Azgaars 1.13.0) ; un monde déjà généré avec des matrices d'origine moteur dans `banque/` les garde, tenues identiques à `tableaux/` (rien n'est supprimé).
- `solde` expliqué partout : revenu net d'une période type (recettes − dépenses − corruption), pas une réserve ; négatif = déficit, faible ≠ ruine ; seuils solde / recettes alignés sur `azgaars-economie` (`jugement.md`, `regles.md`, `format-moteur.md`, schéma, skills économie, synthèse, politique, moteur, README du dossier moteur/). « solde négatif : dette probable » retiré.

## 0.8.0 — 11/12/2026
- Bascule de la banque (M3) : tout se lit depuis `moteur/banque/`, repli documenté sur `docs/` (jamais supprimé, jamais écrit) ; `references/banque.md` (ordre de lecture, basculer un monde, écriture), recopié dans `gmworlds-moteur`, `-diplomatie`, `-personnages` ; `liens-dirigeants.csv` de la banque fait foi pour les personnages.
- `references/frontieres.md` : décrire et décider = gmworlds ; modifier la carte = Azgaars ; tirer des événements = `jdr:gm-worlds` ; pièges `gmworlds-economie` / `azgaars-economie` ; recopié dans `gmworlds-moteur`.
- `tests/test_documentation.py` : descriptions de tous les skills (gmworlds et Azgaars) < 1 024 caractères, frontières, ordre de lecture de la banque.
- README : organisation, tableau d'avancement 0.8.0, qui fait quoi.

## 0.7.0 — 11/12/2026
- Comparaison à l'étalon (critère M1) : `gmw/comparer.py` et `scripts/gmw_comparer.py` (rapport Markdown : bilan, vue d'ensemble des 23 États, détail côte à côte par État ; richesse par rubrique et en mots, apports propres au moteur, chiffres de la carte comparés à la note, cohérence interne) ; refus d'écrire dans `moteur/` (D10) ; `tests/test_comparer.py`.
- Essai science-fiction : Aganland (Ferevilia, Kuilaumia, Mshiris) avec le profil `espace`, puis avec `warhammer-40k` : 0 erreur, 0 avertissement.
- `gmworlds-moteur` § 6 : comparer à une carte de référence.

## 0.6.0 — 11/12/2026
- Skill `gmworlds-moteur` et `scripts/gmw_moteur.py` (`preparer`, `etat`, `suivant`, `terminer`, `recalculer`, `propositions`, `accepter`, `refuser`) : modes création, actualisation (carte changée : archive, chiffres recalculés, domaines à revoir et indices) et recalcul (corrections) ; carte inchangée = aucun fichier touché ; avancement dans `index.json` (`autres.aFaire`) pour reprendre après une coupure.
- Inertie : hors création, `gmw_section.py` garde la Structure et écrit l'écart dans `propositions.md` (une entrée par champ ou par loi) ; scène limitée à 5 points de glissement (`regles.json` → `inertie`) ; couches des sections en données (`domaines.json` → `couches`).
- Skill `gmworlds-profils` : choisir, empiler, étendre un monde (`moteur/extensions/`).
- Banque : `gmw/banque.py`, `scripts/gmw_relations.py` (portage de `docs_relations.py` d'Azgaars, mêmes réponses ; lit `moteur/banque/`, sinon `docs/`), `scripts/gmw_migrer_docs.py` (copie de `docs/`, jamais de suppression), matrices tirées des fiches quand la banque n'est pas copiée.
- Tableaux : `gmw/tableaux.py`, `scripts/gmw_tableaux.py` → `tableaux/puissance.csv` et `finances.csv` (Excel en français : `;`, BOM, CRLF, virgule décimale).
- `format-moteur.md` §11 (modes, `propositions.md`, archives, banque, tableaux), `jugement.md` §3, `regles.md` §9.
- Essai : Aganland complet en création (23 fiches, 0 erreur, 0 avertissement) ; 2e passage sans changement ; guerre ajoutée = Conjoncture mise à jour, Structure seulement proposée.

## 0.5.0 — 11/12/2026
- 8 skills de domaine : `gmworlds-politique` (identité, régime, lois, puis scène politique), `-economie`, `-societe`, `-culture`, `-militaire`, `-diplomatie`, `-personnages` (fiches au format jdr:gm-caractere dans `banque/personnages.md`), `-synthese` ; descriptions < 1 024 caractères avec renvois vers Azgaars et jdr.
- Méthode de jugement commune : `references/jugement.md` (entrées, mode création, méthode en cinq temps, lecture des indices de la carte, cohérence, frontières).
- Écriture validée d'une section : `gmw/sections.py` (chiffres de la carte, provenance) et `scripts/gmw_section.py` (`--squelette`, `--entree`, `--essai`) : carte puis corrections, schéma, vérificateur ; erreur = fiche précédente gardée.
- Essai : Mshiris, Ferevilia et Kuilaumia générés en mode création sur Aganland, vérificateur sans erreur.

## 0.4.0 — 11/12/2026
- Faits de la carte : `gmw/faits.py`, `scripts/gmw_faits.py` → `moteur/faits.json` (schéma `faits`) : rangs, indice et catégorie de puissance, parts de cultures et religions, forces, finances, diplomatie, commerce ; contrôle de chaque champ lu.
- Règles en données : `regles.json` (seuils déduits des 23 notes d'Aganland), `gmw/regles.py`, `references/regles.md`.
- Étalon (tests seulement, jamais importé) : `gmw/etalon.py`, `scripts/gmw_etalon.py` ; 23/23 notes d'Aganland lues.
- Dépendances entre domaines : `domaines.json`, `gmw/dependances.py`, `scripts/gmw_dependances.py`.
- Corrections : `gmw/corrections.py` (valeur, verrou, chemins `[clé=valeur]`).
- Vérificateur : `gmw/verif.py`, `scripts/gmw_verifier.py`, règles V01 à V14 ; extensions de monde (`moteur/extensions/`) acceptées sans code.

## 0.3.0 — 11/12/2026
- Profils en données : `socle` (échelles de la banque, catégories de puissance et de climat, lois de base), 7 époques (antiquité → espace), genre `fantasy` empilable, univers `warhammer-40k` (vérifié sur Lexicanum, sources dans `profil.md`).
- `gmw/profils.py` et `scripts/gmw_profil.py` : `--lister`, `--resoudre ID [ID…] [--moteur DOSSIER]`, `--verifier` ; héritage, empilement, `retirer`, extensions du monde (`moteur/extensions/`).
- `format-moteur.md` : règles d'héritage et d'empilement, forme du profil résolu.

## 0.2.0 — 11/12/2026
- Contrat de `moteur/` version 1.0 : `references/format-moteur.md`, schémas `etat`, `index`, `corrections`, `profil`, validateur `gmw/schema.py` (messages en français, refus d'un MAJEUR inconnu, tolérance d'un MINEUR plus récent).

## 0.1.0 — 11/12/2026
- Squelette du plugin : plugin.json, entrée de marketplace, README, manifeste.json, construire.py (`--verifier`).
- Bibliothèque de lecture : copie de `fmg/` d'Azgaars 1.10.1 (identique, empreinte dans ORIGINE.md), modules `gmw.chemins` et `gmw.io` (carte en lecture seule, JSON et CSV du contrat).
