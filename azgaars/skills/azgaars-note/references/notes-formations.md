# Notes de formation (régiments FMG)

Méthode validée avec Florian le 20 novembre 2026, sur la 2e Brigade « Caranololia » de Castefia et la 3e Division « Feno » de Fiupia. Elle décrit **ce que contient** la note d'une formation et **comment la mettre en page**. Les briques HTML sont dans `scripts/notes_formation.py`.

## 1. Ce qu'est une « formation » dans FMG

FMG appelle « régiment » **toute formation militaire** : division, brigade, corps, régiment, flotte… Le nom réel de l'échelon dépend de l'époque, de l'armée de l'état, de la taille et de la culture. Un « régiment » FMG de 12 955 hommes est une division ; un de 4 635 hommes est une brigade mixte. Le nom FMG d'origine (« 2nd (Caranololia) Regiment ») n'est **pas** écrit dans la note : la note donne le nom réel de la formation.

**Le nom réel est aussi écrit dans FMG.** Quand tu écris les notes, renomme chaque formation avec son nom d'échelon réel (opération `rename_regiment(état, régiment, nom)`, ou l'outil `rename` du connecteur) : « 1re Brigade « Al Nafhana » », « 2e Escadre « Salsiyah ». Une formation dont la note dit « brigade » ne doit jamais s'appeler « Regiment » dans FMG. Le nom FMG est le titre de la note sans l'organisation supérieure.

## 1 bis. Une description d'effectifs THÉORIQUES

La note décrit la formation **telle qu'elle est organisée en temps normal** : effectifs théoriques, chefs titulaires, composition réglementaire. Elle n'est **jamais** modifiée selon les pertes, les renforts, les détachements ou les réorganisations temporaires d'une campagne ou d'un événement. Si une bataille réduit un régiment FMG à 3 000 hommes, la note garde ses chiffres d'origine : l'état réel se lit dans FMG (carte, simulateur de bataille) et dans le récit des événements du dossier du monde, pas dans la note. Ne la réécris que si l'organisation **permanente** change (réforme de l'armée, création ou dissolution de la formation, nouveau commandant titulaire) et sur décision de Florian. De même, `set_regiment_units` (azgaars-militaire) ne s'accompagne pas d'une mise à jour de la note.

## 2. Vérifier avant d'écrire

- **Base réelle** : lis `bx`, `by` (la base), jamais `x`, `y` (la position actuelle, qui bouge). `fmg_extract.py` ne les donne pas : lis-les dans la carte avec la lib (`m = FmgMap.load(chemin)` puis `etat = next(s for s in m.get("states") if isinstance(s, dict) and s.get("i") == N)` ; `etat["military"][i]` contient `bx`, `by`, `u`, `name`). Le nom FMG « Nième (Province) Regiment » vient de la province de la base. Trouve la ville la plus proche de `bx`, `by` parmi `entities.burgs(m)` (champs `x`, `y`, `name`, `population`) ; si elle est loin (plusieurs dizaines de pixels), la base est « en rase campagne » et la note le dit. Une province porte `name`, `fullName`, `burg` (sa capitale) et `color` ; un état porte `color`, `form`, `fullName`, `capital`.
- `fmg_extract.py CARTE regiments` donne les effectifs en hommes par type d'unité (`ligne`, `tirailleurs`, `cavalerie`, `artillerie`, `marine`). Les types d'unités d'une carte sont ceux de ses réglages (`fmg_extract.py CARTE units`) : n'écris **que** ces noms de troupes (pas de grenadiers, voltigeurs, etc.).
- **Artillerie** : le nombre FMG est un nombre de **canons**. Les servants (8 par canon) sont déjà dans les statistiques FMG ; le total de la formation reste le total FMG.
- **Marine** : une flotte n'a pas ce plan de note (pas de compagnies). Elle demande un gabarit à part, à valider avec Florian avant écriture.

## 3. Contenu, dans l'ordre

1. **Bannière** : nom de la formation, suivi de « - » et de l'organisation supérieure **seulement si c'est un échelon intermédiaire qui regroupe plusieurs formations** (« 2e Brigade « Caranololia » - 1re Division »). **Jamais** l'armée ou la marine globale de l'état : « 3e Division « Feno » » reste sans suffixe. Pas de sous-titre. Pas de nom FMG ni d'effectif dans la bannière.
2. **En-tête** (tableau étiquette / valeur) : **Lieu d'origine** (province, capitale avec sa population, et la base réelle), **Recrutement** (seulement s'il est particulier d'après le lore), **Uniforme**, **Commandant** (grade selon la taille).
3. **Organisation** (seulement si la formation fait partie d'un échelon intermédiaire qui regroupe plusieurs formations : division, corps, brigade… ; **pas** pour l'armée ou la marine globale de l'état) : un encadré avec la ligne d'en-tête « Organisation — grade nom (effectif) », puis :
   - **Brigades** (ou Divisions…) : toutes les formations de l'organisation, celle-ci comprise, séparées par « | », **sans** commandants ni effectifs ;
   - **Artillerie** : les formations d'artillerie **nommées**, séparées par « | » (batteries organiques de la division et de ses brigades ; la réserve d'artillerie de l'armée n'en fait pas partie, c'est une formation à part) ;
   - **Hors effectif** : ce que l'organisation possède en plus des formations FMG (génie, pontonniers, train, état-major, intendance, prévôté…), concis, sans lieu.
4. **Composition** : tableau Unité / Effectif jusqu'aux compagnies, escadrons et batteries.
   - Nomme le chef de la formation et de chaque sous-formation jusqu'au régiment et au bataillon. Les capitaines de compagnie, d'escadron et de batterie ne sont pas nommés (à proposer à Florian).
   - Les effectifs des unités peuvent varier ; leur somme est **exactement** le total FMG du type (`repartir` du module).
   - **Expérience** à la Hearts of Iron : *bleue*, *aguerrie*, *vétérane*, *d'élite*, en couleur. Une unité régulière n'est jamais qualifiée.
   - **Artillerie** : la répartition des batteries suit `repartition-artillerie.md` (à lire avant d'écrire une note qui contient des canons). Une partie des batteries est organique : une par régiment d'infanterie (dans la note de la brigade, en bataillon d'artillerie) et une batterie divisionnaire (dans la note de la division). Le reste forme la **réserve d'artillerie de l'armée**, une formation FMG à part (surtout des canons, avec éventuellement quelques troupes de protection rapprochée), dont la note liste les groupes puis les batteries. Pas de batterie à cheval. La colonne Effectif indique les canons.
   - Une ligne commençant par `EXT:` signale un élément de la formation situé hors du reste. Texte court (« EXT: Artillerie : 32 canons — artillerie de la 1re Division »).
5. **Lore** : l'histoire, les actes, les faits d'armes. Pas de mouvements actuels : la position vit sur la carte. Pas de pertes ni de réorganisation temporaire : voir « Une description d'effectifs théoriques ».
6. **Non-combattants** : après le lore. Génie, pontonniers, train, services, état-major, ambulance, vétérinaires, aumôniers… Ils dépendent de la culture, de l'armée et de la taille. Ils ne sont pas dans l'effectif FMG ; on les écrit « hors effectif ». Tous les échelons d'une formation sont réputés proches : pas de lieux.

## 4. Noms de grades et d'unités

Choisis une école de nommage par état, en t'aidant de `orbat-tools:orbat-nommage` et d'une recherche web si l'armée réelle est hors du corpus (marque alors « non vérifié »). Repères vers 1848, à confirmer :

| Échelon | École sarde (Fiupia) | École française (Castefia) |
|---|---|---|
| Armée | général d'armée | général d'armée |
| Division | lieutenant général | général de division |
| Brigade | maggior generale | général de brigade |
| Régiment | colonel | colonel |
| Bataillon | major | chef de bataillon |
| Compagnie, escadron, batterie | capitaine (non nommé) | capitaine (non nommé) |

L'école française met l'ordinal devant (« 2e Régiment d'Infanterie ») et donne le numéro d'une brigade à son bataillon d'artillerie (« 2e Bataillon d'Artillerie » dans la 2e Brigade).

## 5. Mise en page

Utilise les briques de `scripts/notes_formation.py` : `banniere`, `tableau_entete`, `bloc_organisation`, `ligne_composition`, `detail_unites`, `ligne_ext`, `tableau_composition`, `paragraphe_lore`, `paragraphe_non_combattants`, assemblées par `note_formation`. `python3 scripts/notes_formation.py --demo` produit la note validée de la 2e Brigade.

- La couleur de la bannière et des titres est dérivée de la couleur de l'**état** (`teintes`).
- Tout passe par les styles que l'éditeur de FMG accepte : `color`, `background-color`, `font-size`, `font-weight`, `text-align`, `margin-left`, `padding`, `border`, `border-collapse`, `width`. Pas de `margin`, `border-top`, `font-style` ni `vertical-align` : l'éditeur peut les retirer. L'italique passe par `<em>`, les séparateurs par `border` sur les cellules.
- Un aperçu dans le chat (widget) peut utiliser d'autres styles que FMG ; seul FMG fait foi pour le rendu final.

## 6. Procédure

1. Lis la carte et le dossier du monde (structure des divisions et brigades dans l'ORBAT, lore de l'état).
2. Prépare **une** note, montre l'aperçu à Florian et itère sur le contenu puis sur la mise en page. **N'écris rien dans la carte avant sa validation.**
3. Pour toutes les formations : un script de travail (hors du dossier de la carte) qui lit les données FMG, construit chaque note avec les briques et écrit un fichier d'opérations `set_regiment_note`. Essai à blanc, écriture dans un **nouveau** `.map`, relecture et contrôles (méthode de `SKILL.md`, section 2).
4. Signale à Florian ce qui est **inventé** (noms de chefs, uniformes, faits d'armes, effectifs des non-combattants, niveaux d'expérience) : ce sont des propositions à relire.
5. Propose de ranger l'ancienne carte dans `sauvegarde/` et de renommer la nouvelle (convention de nommage de `SKILL.md`, section 0).
