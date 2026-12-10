# Import, export, partage et travail en équipe

Sources : `user-docs/guide/import-data.md`, `export-data.md`, `sharing-scenarios.md` du dépôt (3 nov. 2026), composants `ImportLoadStep.vue`, `ImportOrbatMapperStep.vue`, `ExportScenarioModal.vue`, `ExportSettingsOrbatMapper.vue`, CHANGELOG jusqu'à nov. 2026.

## 1. Import (*File* > *Import data…*, ou glisser-déposer un fichier sur la carte)

Le dialogue demande d'abord **la provenance** : *Local file*, *URL*, *Browser* (un scénario stocké dans le navigateur), *Paste text*. Le format est en général détecté ; sinon *Override format* puis *Load*. Option *keep dialog open* pour enchaîner plusieurs imports.

Formats : **ORBAT Mapper** (scénario, chiffré ou non), **MilX**, **GeoJSON**, **GPX**, **Spatial Illusions ORBAT builder**, **Order of Battle Generator**, **KML/KMZ**, **XLSX**, **CSV/TSV**, images (calque image), DATE World (xlsx DRAGON, détecté automatiquement).

### 1.1 Depuis un autre scénario ORBAT Mapper — l'import le plus puissant

Choisir ce qu'on importe : **Side**, **Group**, **Equipment**, **Personnel**, **Statuses**, **Supply**, **Symbols** (symboles personnalisés), **Layers**.

**Side / Group** (mise à jour d'un camp ou d'un groupe depuis un fichier) :
- Action **Update included units** (défaut) : appariement **par ID**, pas par nom. Ajouter une position à une unité existante la met à jour sans doublon. Les unités absentes du fichier gardent leurs champs et leur parent.
- **Replace entire side/group** : le fichier fait foi ; les unités et groupes absents **sont supprimés** (vérifier la liste des suppressions).
- **Import as a separate copy** : nouveaux ID, hiérarchie remappée.
- Portée des données : **Units only** (garde l'historique existant), **Units with state** (importe aussi l'historique), **State only** (ne touche que l'historique des unités sélectionnées, sans en créer). Historique : *Replace* (un historique vide l'efface) ou *Append* (ignore les entrées à ou avant le dernier horodatage existant ; une entrée déplacée plus tard dans le fichier est listée comme ignorée).
- Une unité **retirée de la carte** ne revient pas : ses déplacements prévus par l'équipe sont écartés et listés dans l'aperçu (oct. 2026).
- Tableau à cases à cocher (lignes dépliables), colonne **Changes**, *Show changed entries only*, résumé (mises à jour / ajouts / suppressions / inchangés), *Review changes* (ex. « Location added »), *Advanced details* (ID, avant/après). Les références vers des unités hors portée bloquent l'import (sauf rattachement daté vers une unité d'un autre camp — correctif oct. 2026).
- **Layers in this file** (oct. 2026) : les calques du fichier sont listés et importés avec les unités, en une seule étape d'undo. Calque de même ID que chez soi = **Replace existing layer** (présélectionné s'il a changé) ou copie ; calque nouveau = ajouté. ⚠️ Si le fichier modifie **plusieurs** calques existants, rien n'est présélectionné et un avertissement s'affiche : un fichier tiré du scénario complet contient des copies de tous les calques, les remplacer tous écraserait des calques plus récents.
- Aperçu et annulation laissent le scénario intact ; **Undo juste après l'import annule tout** (unités + calques).

**Layers** seul : importer des calques sans unités ; remplacement d'un calque de même ID (aperçu ajouts / modifs / suppressions / inchangés) ou copie avec remappage sûr des ID.

### 1.2 Autres sources

- **MilX** (`.milxlyz` compressé, `.milxly` brut) depuis map.army : unités (direction et tous les amplificateurs texte conservés ; choix de leur position : position initiale, heure courante ou un événement du scénario) et **graphismes tactiques** → mesures de coordination (voir `mesures-de-coordination.md`). ⚠️ map.army utilise des SIDC alphabétiques 2525C/APP-6C ; la conversion vers 2525D/APP-6D peut échouer.
- **GeoJSON** : features et mesures de coordination ; **coller** du GeoJSON directement sur la carte (`Ctrl/Cmd+V`) dans le calque actif ; assigner une ligne comme trajet d'une unité.
- **GPX** : pistes converties, association piste ↔ unité.
- **KML/KMZ** : calques **temporaires** (badge *Temp*, non sauvegardés), option *Extract KML styles*, sélection des dossiers, plusieurs fichiers à la fois ; clic sur un objet = détails en lecture seule.
- **XLSX / CSV** : écran de correspondance des colonnes. *Name* obligatoire ; *Icon* = SIDC complet (15, 20 ou 30 caractères) **ou** nom lisible (« Infantry ») ; *Echelon* (« Company »…). Hiérarchie : mapper *ID field* et *Parent ID*. Une ligne sans nom ou dont le SIDC ne peut être construit est écartée. Mapping de champs personnalisé possible (fév. 2026).
- **DATE World / ODIN** : sur le site DATE World, bouton d'export de l'unité → format **DRAGON (Agnostic)** → `.xlsx`. Options : unité parente, *Expand templates*, *Include equipment*, *Include personnel*. ⚠️ Des milliers d'unités possibles : importer par morceaux.
- **Spatial Illusions ORBAT Builder**, **Order of Battle Generator** : JSON simples, bien pris en charge.
- **PMTiles** : pas un import de scénario mais un fond de carte ou une source d'élévation (voir `apercu-site.md` § hors-ligne).

## 2. Export (*File* > *Export scenario data…*)

Formats : **ORBAT Mapper**, **GeoJSON**, **KML**, **KMZ** (avec icônes d'unités), **XLSX**, **CSV/TSV**, **MilX**, **Spatial Illusions ORBAT builder**.

### 2.1 ORBAT Mapper (export partiel, « fichier destinataire »)

Pensé pour le **jeu à plusieurs équipes** (un fichier par participant) :
- Cocher les **sides / groupes** à inclure (*Include side* pour un camp sans groupe) et les **calques**. Les calques partent **tous décochés** à chaque ouverture (*Select all layers*, *Clear layers*), pour qu'un fichier d'équipe ne contienne que ses calques.
- Nom de scénario et de fichier suggérés depuis la sélection (ex. « Northern Exercise — Blue », `northern-exercise-blue.json`), suffixe *Layers* pour un export de calques seuls ; on peut ajouter un libellé de tour (« Turn 3 »).
- **Include scenario events** (désactivé par défaut) ; avec lui, *Leave out later events* écarte les événements postérieurs à l'heure du snapshot.
- **Snapshot** (case sous un groupe sélectionné, oct. 2026) — montrer à un camp **ce qu'il a détecté** de l'ennemi : le groupe ne contient que nom, short name, symbole, position et (option) statut de ses unités **visibles à l'heure du snapshot**. Pas d'historique, de plans, de descriptions, d'équipement, de range rings ni de chaîne de commandement (subordonnés à plat). Unités masquées ou hors carte écartées.
  - *Change snapshot time* / *Use current time* ;
  - **Include unit status** (défaut activé ; décocher pour cacher le résultat d'une frappe) ;
  - **Show units only from the snapshot time** (défaut activé) : position et statut écrits comme une seule entrée datée, donc l'unité n'apparaît qu'à partir de l'heure d'observation et reste à sa dernière position connue ensuite ; décoché = visible à toute heure.
  - Côté destinataire : le fichier s'ouvre **à l'heure du dernier snapshot** ; un import **refuse** les groupes snapshot (ils ne peuvent pas écraser de vraies unités), **sauf rafraîchissement** : un side ou groupe qui ne contient que des groupes snapshot est remplacé en bloc par le snapshot plus récent.
- **Export presets** : enregistrer la sélection (groupes, sides vides, calques, choix de snapshot, options, noms) sous un nom (« Blue contacts update ») ; *Saved preset*, *Update preset*, *Save as new preset*, *Delete preset*. Stockés **dans ce navigateur, pour ce scénario** (pas dans le fichier) ; les nouveaux groupes/calques ne s'y ajoutent pas tout seuls.
- **Preview recipient data** : contenu exact du fichier (même fonction que l'export). ⚠️ Descriptions, événements, catalogues, réglages et historiques peuvent révéler des informations non voulues : relire avant d'envoyer. Les unités/calques masqués sont inclus si leur groupe/calque est coché. Le fichier reçoit un **nouvel ID** et un horodatage d'export ; il est écrit comme *Download scenario* (sans champs internes, heures dans le fuseau du scénario).

**Boucle de jeu type** : l'arbitre a le scénario maître → exporte pour chaque camp ses propres groupes + snapshot des ennemis détectés + calques du camp (preset par camp) → chaque camp joue ses ordres et renvoie son fichier → l'arbitre réimporte par *Group* (*Update included units*, *Units with state*, *Append*) + *Layers in this file* → nouveau tour.

### 2.2 Autres formats

- **GeoJSON** : unités et features (mesures de coordination incluses).
- **KML / KMZ** (Google Earth) : dossiers par camp, un dossier par événement (*multiple events*), contour du symbole, échelle icône/étiquette, amplificateurs, dossiers imbriqués sides/groupes, unités sélectionnées seulement, icônes personnalisées ; mesures de coordination stylées (étiquettes *Native* ou *Rendered* en KMZ). Unités masquées exclues.
- **XLSX** : *One sheet per side* ; attributs au choix (id, name, sidc, shortName, description, url, location, parent ID, side ID, side name) ; format de coordonnées : `[lon, lat]`, `lat, lon`, `lon, lat`, MGRS, DMS, degrés décimaux.
- **CSV/TSV** : séparateur configurable.
- **MilX** : expérimental, conversion 2525D → 2525C approximative.
- **Spatial Illusions** : JSON compatible.
- **Copy as GeoJSON** : menu d'un calque, d'une feature ou panneau de détails (cercles exportés en polygones).
- **Export map as image** (*File* ou onglet *Tools*) : viewfinder, ratios prédéfinis, zone de sécurité, résolution, échelle / nord / attribution, copie directe dans le presse-papier ; exports géoréférencés rendus sans relief.
- **Symboles** (page `/symbol-browser`) : PNG ou SVG.
- **Chart mode** : PNG / SVG de l'organigramme (voir `interface.md` § 8).

## 3. Sauvegarde et partage

- *Save scenario* (stockage du navigateur, IndexedDB) ; *Download scenario* (fichier `.json`) ; *Download encrypted scenario…*. Le stockage navigateur n'est pas une sauvegarde : télécharger régulièrement.
- **Share scenario online…** : envoi vers un service cloud d'ORBAT Mapper → lien (**valide 90 jours**, limite d'envois par heure, taille max). Option **Encrypt scenario** + mot de passe (AES-GCM 256, clé PBKDF2-SHA-256, chiffrement côté client ; ⚠️ la **description n'est pas chiffrée**).
- **Share scenario as URL…** : tout le scénario compressé dans l'URL, sans serveur ; réservé aux petits scénarios (limite 2 000 à 8 000 caractères selon navigateurs et messageries).
- À l'ouverture d'un lien : aperçu (nom, description, nombre d'unités et de camps), mot de passe si chiffré, puis *Load Scenario*, ou si un scénario de même ID existe : *Overwrite* ou *Create Copy* (« (copy) »).
- *File* > *Recently shared* : historique des liens ; ce sous-menu **n'apparaît qu'après un premier partage** depuis ce navigateur.
- Auto-hébergement : paramètre d'URL `?loadScenarioURL=<url du .json>` (ex. GitHub Pages, dépôt `orbat-mapper/scenario-hosting-test`).
