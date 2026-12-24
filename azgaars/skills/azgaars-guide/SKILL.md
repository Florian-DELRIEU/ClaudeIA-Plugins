---
name: azgaars-guide
description: "Répond aux questions d'usage d'Azgaar's Fantasy Map Generator (FMG), l'éditeur de cartes, depuis son wiki officiel versionné (1.163.0), jamais de mémoire : interface, menus, outils, raccourcis, Omnibar, options, styles, import et export, cartes de hauteur, cultures, armées et batailles, économie, marqueurs, voyages, nouveautés, sauvegarde et chargement, même sans fichier .map. Pour « comment faire X dans Azgaar », « avec la souris », « c'est quoi l'Omnibar », « comment créer un état dans FMG ». Travail sur un fichier .map : les autres skills azgaars (lire, editer, annotations, militaire, economie, reparer) ; mise à jour du plugin : azgaars-version."
---

# Azgaars — guide de l'éditeur FMG

Ce skill répond aux questions sur l'**usage** d'Azgaar's Fantasy Map Generator (FMG) à partir de la copie fidèle de son wiki, en anglais, dans `references/wiki/` (version et commit dans `references/wiki/VERSION`, licence MIT dans `references/wiki/LICENSE`). Il ne répond **jamais de mémoire** : il lit la page avant de répondre.

## 1. Méthode

1. Trouve la page avec l'index (section 3) ; sinon cherche un mot-clé : `grep -il "ruler" references/wiki/*.md`.
2. **Lis seulement la section concernée** (en anglais) avant de répondre, avec Read (`offset`, `limit`), jamais une grosse page entière. Lignes des sections : `references/sommaires/User-Interface.md`, `references/sommaires/Economy.md`, `references/sommaires/Battle-Simulator.md`, `references/sommaires/Military-Forces.md` ; Knowledge-Base (près de 300 questions) : `grep -n -i "mot-clé"` ; autres pages : `grep -n "^#"`.
3. Réponds en français, avec les chemins de menus tels qu'ils apparaissent dans FMG (en anglais : *Tools → States*, *Options → Configure → Advanced*), et **cite la page et la section** : « (wiki FMG, Knowledge Base, *How to merge provinces?*) ».
4. Si le wiki ne répond pas, dis-le franchement et propose une piste (page voisine, Changelog, ou la communauté FMG), sans inventer de menu ni de raccourci.

Ordre des sources quand elles divergent : code de FMG (relevés dans `references/constats.md`) > wiki > Changelog > mémoire.

## 2. Version

La copie du wiki correspond à FMG **1.163.0**. Si Florian dit utiliser une version plus récente, ou si une carte jointe est plus récente (`python3 scripts/fmg_info.py "CARTE"`) : réponds avec le wiki présent en le signalant (« d'après le wiki de la 1.163.0 »). Ne propose `azgaars-version` que si Florian le demande ou si l'écart est notable (structure de carte non reconnue, ou Changelog touchant le format de sauvegarde) ; sinon ne parle pas de mise à jour du plugin.

## 3. Index : quelle page pour quelle question

Pages `references/wiki/<Page>.md` :

- Quick-Start-Tutorial : premiers pas, se déplacer, calques, styles, sauvegarder.
- User-Interface : fenêtres, tableaux, boutons, menu, onglets, export, sauvegarde, chargement, calques, styles.
- Knowledge-Base : questions fréquentes (plus d'une centaine) : terres, taille de carte, autosauvegarde, annuler, créer un état, fusionner des provinces, frontières, glace, montagnes, icônes, bataille, noms personnalisés, partage…
- Q-and-A, Reporting-bugs-and-ideas, Performance-settings : problèmes, performance, carte qui ne marche plus, bugs.
- Hotkeys : raccourcis clavier. Omnibar : chercher sur la carte, lancer une commande.
- Advanced-options : options avancées (taille, grille, autosauvegarde, débogage).
- Scale-and-distance : échelle, distances, unités, altitude, température, population.
- Heightmap-customization, Heightmap-template-editor, Heightmap-image-overlay : carte de hauteur (éditeur, pinceaux, modèles, image superposée).
- Coastline-Editor, River-Editor, Wrap-Tool : côtes, rivières, déformer la carte.
- Geographical-Features-Overview : éléments géographiques (îles, lacs, océans).
- Climate : climat (vents, courants, saisons, moussons, anomalies), éditeur de climat, classes de Köppen, biomes et leurs règles, éditeur du monde.
- Names : noms de lieux porteurs de sens, bases de noms, éditeur de bases, sens d'un nom.
- Culture-sets, Culture-types : jeux de cultures, types de culture.
- Military-Forces : armées (types d'unités, levée, éditeur de régiments).
- Battle-Simulator : simulateur de batailles (terrain, bataillons, généraux, tactiques, météo, ordres, exports, résultat) ; les règles en détail : passer aussi par `azgaars-bataille`.
- Chronicle : histoire de la carte (Chronique, guerres, batailles enregistrées, rediffusions, éditeur d'événements).
- Economy : biens, marchés, journée économique, taxes, budget, prospérité, répartition des gisements (« Deposits and distributions »).
- Development : développement des cellules et des cultures.
- Markers : marqueurs. Journeys : voyages. Emblems : blasons (Armoria, image). Icons : jeux d'icônes, émojis, icônes personnalisées.
- Map-embellishments : habillage (hachures, vagues, relief illustré, étiquettes).
- Data-import : importer des tableaux CSV, du texte, des images. GIS-data-export : exporter vers un SIG (QGIS). URL-parameters : paramètres d'adresse (URL).
- Working-offline, Run-FMG-locally, Install-with-Nix : hors ligne, en local, application de bureau, Nix.
- Assistant, Ollama-text-generation, Policy : assistant intégré, texte par IA (Ollama), confidentialité.
- Changelog : nouveautés d'une version, historique (section « Current version », puis « Releases »). Home : présentation générale.

## 4. Faits vérifiés à connaître

- **Régénérer l'Économie ne touche pas aux régiments ; régénérer les États ou le Militaire les recrée tous.** Depuis la 1.158, valider l'éditeur des types d'unités garde les régiments (un dialogue propose *Update*, *Regenerate* ou *Keep*). (Code de FMG, voir `references/constats.md`, « Régénérations ».)
- L'économie est la photographie d'une journée type : elle ne change que lorsqu'on la régénère (Tools → Regenerate → Economy).
- Une carte d'une ancienne version est mise au format par FMG quand il l'ouvre : il suffit de la ré-enregistrer. Depuis la 1.159, c'est ainsi qu'une carte gagne son histoire (Chronique) et que ses types d'unités reçoivent attack, defense, speed, range et morale ; depuis la 1.163, que ses biens, ses types d'unités et ses groupes de villes passent des biomes aux climats de Köppen (les cellules gardent leur biome).

## 5. Hors du périmètre : quand renvoyer vers un autre skill

Le guide explique comment faire **dans FMG**. Si Florian joint une carte et veut que la modification soit faite pour lui (demande sur un fichier .map) :

- Lire, résumer, extraire, comparer, diagnostiquer : `azgaars-lire`.
- Renommer, capitale, diplomatie, supprimer une entité : `azgaars-editer`.
- Voisins, distances et trajets entre États : `azgaars-geographie`.
- Marqueurs, zones, voyages, légendes, calques : `azgaars-annotations`.
- Rédiger ou mettre en page des notes, tenir le lore et les événements du monde : `azgaars-note`.
- Régiments, types d'unités : `azgaars-militaire`.
- Préparer, résoudre, raconter une bataille ; rapport de force : `azgaars-bataille`.
- Taxes, budget, biens, gisements : `azgaars-economie`.
- Carte qui ne charge plus : `azgaars-reparer`.
- Nouvelle version de FMG : `azgaars-version`.
- Notes à remettre à jour après une modification : `azgaars-maj`.

Si le skill visé n'est pas installé, explique comment faire dans FMG.
