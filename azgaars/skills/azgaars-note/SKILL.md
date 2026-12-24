---
name: "azgaars-note"
description: "Écrit, modifie et met en page le lore d'un monde Azgaar's Fantasy Map Generator (FMG 1.163) : notes HTML riches de la carte (états, villes, provinces, cultures, religions, marqueurs, zones, voyages, régiments, événements de la Chronique), dont la composition d'une formation militaire et la note d'un État tirée du dossier moteur/ de gmworlds ; fichiers Markdown du dossier du monde (événements, chronologie, tableau de bord, instantanés). Déclencher pour « détaille la note de Ferevilia », « écris le lore de cette nation », « enregistre cet événement », « mets à jour la chronologie ». Pour seulement consulter une note ou la banque du monde, laisse la main à azgaars-lire ; notes périmées : azgaars-maj ; tours de jeu : jdr-worlds."
---

# Azgaars — notes et lore d'un monde FMG

Ce skill écrit le **lore** d'un monde FMG à deux endroits :

1. **Les notes de la carte** (`.map`) : elles décrivent **la situation actuelle** du monde. C'est le lore principal.
2. **Les fichiers Markdown du dossier du monde** : ils racontent **ce qui s'est passé** (événements datés, chronologie).

Il écrit toujours une **nouvelle carte**, jamais l'original. Les exemples et gabarits de ce fichier sont **indicatifs** : le contenu réel d'une note varie selon le contexte, l'élément et les événements. Adapte les sections, n'impose pas un plan fixe.

## 0. Convention de nommage des cartes de campagne

Carte actuelle `<Nom>.map` = seule base de travail ; sauvegardes `<Nom>-<année>[-<n°mois>].map` rangées dans `sauvegarde/`. Les scripts écrivent un nouveau fichier ; avant de le promouvoir en `<Nom>.map`, range l'ancienne carte dans `sauvegarde/` (jamais d'écrasement sans sauvegarde). Hors campagne (fichier isolé), comportement par défaut. Détails : `references/convention-cartes.md`.

## 1. Outils

Les outils sont dans `scripts/` (Python 3.10 ou plus récent, bibliothèque standard seulement ; Pillow en plus pour réduire une image). Lance-les depuis le dossier du skill ; `python` au lieu de `python3` sous Windows. Chemins entre guillemets : les noms de cartes contiennent des espaces.

| Élément | Opération | Lecture de la note actuelle |
|---|---|---|
| État, ville, province, culture, religion | `set_note(kind, id, html)` avec `kind` = `state`, `burg`, `province`, `culture`, `religion` | `fmg_extract.py CARTE states` (ou `burgs`, `provinces`, `cultures`, `religions`), champ `note` |
| Marqueur, zone, voyage, étiquette ajoutée | `set_item_note(kind, id, html)` avec `kind` = `marker`, `zone`, `journey`, `label` | `fmg_extract.py CARTE markers` (ou `zones`, `journeys`) |
| Régiment | `set_regiment_note(state_id, regiment_id, html)` | `fmg_extract.py CARTE regiments --state N` |
| Événement de l'histoire (Chronique, FMG 1.159) : guerre, bataille, alliance, vassalité, événement libre | `set_event_note(n, html)` ; nouvel événement daté : `add_event({...})` (voir `azgaars-editer`) | `fmg_extract.py CARTE events`, champ `note` |
| Toutes les notes d'un coup | — | `fmg_extract.py CARTE notes --out notes.json` |

L'état 0 (terres neutres), la culture 0 et la religion 0 acceptent aussi une note. Un `html` vide retire la note. `python3 scripts/fmg_edit.py --list` donne la signature exacte de chaque opération.

## 2. Méthode d'édition (à chaque fois)

1. **Lis la note actuelle** de chaque élément visé. Par défaut, **enrichis** : garde ce qui existe et ajoute ou mets à jour les sections. Ne remplace tout que si Florian le demande. Exception : une **note d'état écrite avec l'ancien plan** est reprise entièrement selon le modèle en 4 couches la première fois qu'on la touche (voir `references/notes-etats.md`, « Ancienne note »), aperçu montré avant d'écrire.
2. **Construis le HTML dans un script Python** placé dans un dossier de travail (pas dans le dossier de la carte), qui écrit un fichier d'opérations JSON : `[{"op": "set_note", "args": ["state", 5, "<h2>…</h2>…"]}]`. Jamais de HTML long tapé dans la ligne de commande : apostrophes et guillemets cassent le shell.
3. **Essai à blanc** : `python3 scripts/fmg_edit.py "CARTE" --ops ops.json --dry-run`. La première opération refusée annule tout le lot ; corrige-la et recommence.
4. **Écris** dans un nouveau fichier : `--out "CARTE-nouvelle.map"` (il ne doit pas exister).
5. **Vérifie** : relis la note dans la nouvelle carte (`fmg_extract.py`) et compare-la au HTML envoyé ; `fmg_check.py` doit dire « aucune erreur » ; `fmg_diff.py ANCIENNE NOUVELLE --blocks-only` ne doit montrer que les blocs attendus (14 `states`, 15 `burgs`, 30 `provinces`, 13 `cultures`, 29 `religions`, 56 `events`, ou ceux des annotations).
6. **Livre** la carte et dis en une phrase ce qui a changé. Le contrôle visuel final se fait dans FMG.

Carte plus récente que 1.163.0 : la lecture et l'écriture des notes fonctionnent si la carte a 57 blocs. Demande la confirmation de Florian, puis ajoute `--allow-newer` ; une fois donnée pour une carte, ne la redemande pas dans la même conversation. Propose `azgaars-version` pour mettre le plugin à jour.

**Banque du monde.** Si la banque (`moteur/banque/` du moteur gmworlds, sinon `docs/`) existe à côté de la carte, consulte-la sans attendre qu'on le demande (`docs_relations.py`, skill `azgaars-lire`) ; ne l'écris qu'avec l'accord de Florian. Détails : `references/rappel-banque.md`. Ici : avant d'écrire une note ou un fichier d'événement qui cite des États ou des personnages, lis aussi `personnages.md` de la banque pour les fiches ; le texte ne contredit ni une relation, ni une attitude, ni une fiche, ni un lien ; si l'histoire l'exige, présente-le comme un changement et propose la mise à jour de la banque. Procédure et cas limites : `references/banque-docs.md` du skill `azgaars-lire`.

## 3. Le HTML des notes

L'éditeur de notes de FMG stocke du HTML (texte enrichi, pas du Markdown). Tout ce qui suit a été testé et validé dans FMG. Liste complète, détails et briques Python (`tableau`, `encart`, `badge`, `image`) : `references/html-notes.md` (Autorisé l. 7–14, Refusé l. 15–21, Règles l. 22–31, Briques l. 32–61), à lire avant la première note de la conversation.

- **Autorisé** : `p div br hr span strong b em i u s strike a img ol ul li blockquote code h1-h6 sub sup table tbody tr td` ; attributs `href src alt title style colspan rowspan` ; toute mise en forme passe par `style`.
- **Refusé (tout le lot est rejeté)** : `th thead tfoot font mark pre details summary center figure section`, `script style iframe svg…` ; attributs `class`, `id`, `target`, `on…` ; `url(`, `expression(`, `@import` dans `style` ; images SVG, commentaires, liens `javascript:` ou `data:text/`.
- **Rédaction** : en-tête de tableau = première ligne de `td` en gras sur fond gris ; images rares, ≤ 760 px, `max-width:100%` et `alt` ; couleurs en HEX, rouge réservé aux alertes ; textes hors notes sans `<`, `>`, `"` ni entité ; échappe `&`, `<`, `>` (`html.escape(texte, quote=False)`) ; langue du monde (français par défaut).
- **Événements** : note HTML comme les autres ; écrire la note d'un événement généré le rend « à Florian » (FMG retire `auto`, il n'est plus supprimé ni réécrit). `set_chronicle_entry` n'existe plus depuis FMG 1.159.0.

Pour une note d'état, utilise les briques de `scripts/notes_etat.py` (en-tête, bandeaux, scène politique, mention « Idéologique » surlignée, barres, pastilles, encart d'événements). Pour une formation, celles de `scripts/notes_formation.py`.

## 4. Gabarits de notes (indicatifs)

Une note décrit la situation du monde, mais **pas tout au même rythme** : ce qui dure (régime, lois, société, vocation économique) ne se réécrit pas au premier événement, alors que les chiffres et les relations suivent la carte. Elle peut **citer** un événement comme cause (« depuis la guerre de l'unité tallienne… », avec un lien vers son fichier) mais ne le **raconte** pas : le récit va dans le dossier du monde. Choisis les sections qui ont du contenu ; une note courte et juste vaut mieux qu'un plan rempli de vide.

- **Nation (état)** : plan fixe en **4 couches**, **à suivre** : Structure (décennies), Dynamique politique (années), Conjoncture (mois), Événements (immédiat). **Avant d'écrire, lis `references/notes-etats.md`** (sections de chaque couche, règle d'inertie, chiffres vivants, échelle de tendance, lois et scène politique) et construis le HTML avec `scripts/notes_etat.py` (`python3 scripts/notes_etat.py --demo` montre la note validée de Mshiris). **Ne change jamais la couche Structure sans l'accord explicite de Florian.** Montre l'aperçu et n'écris rien dans la carte avant sa validation.
- **Nation avec le moteur gmworlds** : si un dossier `moteur/` est à côté de la carte, lance d'abord `scripts/notes_depuis_moteur.py --map CARTE --verifier`. Utilisable (index connu, même empreinte que la carte) : la note se construit depuis la fiche du moteur (`--etat N --out note.html`, ou `--ops ops.json` puis méthode de la section 2) ; le moteur décide du contenu, Azgaars ne fait que la mise en forme. Inutilisable (autre carte, format inconnu) : dis-le, propose d'actualiser le moteur, ne remplace rien sans l'accord de Florian. Pas de `moteur/` : méthode habituelle ci-dessus. Une note déjà écrite n'est jamais remplacée sans l'accord de Florian : si la fiche la contredit, signale l'écart. Détails : `references/notes-etats.md`, « Depuis le moteur ».
- **Culture** : origine et territoire, langue, mode de vie, valeurs, niveau de développement, rapports avec les autres peuples, figures marquantes.
- **Religion** : croyances, clergé et organisation, rites, poids politique, schismes et minorités, rapports avec l'État.
- **Ville ou province** : rôle (port, capitale, centre industriel), quartiers, économie, personnalités, situation sociale.
- **Marqueur ou zone** : ce qu'est le lieu, son histoire récente, son rôle actuel.
- **Régiment (formation militaire)** : plan fixe, **à suivre** : voir « Notes de formation » ci-dessous.

### Notes de formation (régiments FMG)

FMG appelle « régiment » toute formation militaire (division, brigade, corps, flotte…). Plan validé, **à suivre** : bannière, en-tête, Organisation (si échelon intermédiaire), Composition, Lore, Non-combattants. **Avant d'écrire, lis `references/notes-formations.md`** (contenu de chaque partie dans l'ordre, vérification de la base réelle, noms de grades, procédure) et, si la formation a des canons ou si Florian parle de répartir l'artillerie, `references/repartition-artillerie.md` ; construis le HTML avec `scripts/notes_formation.py` (`--demo` montre la note validée).

- **Renomme aussi la formation dans FMG avec son nom d'échelon réel** (`rename_regiment`) : le nom FMG d'origine (« Regiment ») ne doit pas contredire la note.
- **La note donne les effectifs théoriques : on ne la modifie jamais pour des pertes ni pour une réorganisation temporaire pendant une campagne ou un événement** (seul un changement permanent, décidé par Florian, justifie de la réécrire).
- **Montre toujours l'aperçu d'une note à Florian et n'écris rien dans la carte avant sa validation.**

Les chiffres (population, armée, trésor) viennent de la carte : lis-les avec `fmg_extract.py` ou `fmg_info.py` plutôt que de les inventer, et date-les si tu les écris dans une note (ils changent à chaque régénération dans FMG).

## 5. Le dossier du monde

Chaque monde vit dans un dossier chez Florian : `monde.md` (tableau de bord), `chronologie.md`, `evenements/`, `<Monde>.map`, `moteur/` (avec `moteur/banque/`), `docs/` (ancienne banque, repli), `sauvegarde/`. Avant de créer ou d'écrire un de ces fichiers, lis `references/dossier-monde.md` : structure et règles (l. 5–25), gabarit d'événement ponctuel (l. 26–38), d'événement long ou capital (l. 39–55), entrée de chronologie (l. 56–62).

- **`monde.md` ne résume pas le lore** (le lore est dans la carte) : date actuelle, carte de référence, événements en cours, conventions du monde.
- **Fichiers d'événements** : `AAAA-MM-libelle.md` (ponctuel), `libelle.md` (long) ; minuscules, tirets, sans accents.

## 6. Quand un événement change la situation

1. Écris ou complète le **fichier d'événement**.
2. Ajoute la ligne dans **`chronologie.md`**.
3. Mets à jour les **notes de la carte** concernées, avec l'événement cité comme cause. Pour une **note d'état**, applique la règle d'inertie (`references/notes-etats.md`) : Conjoncture et Événements tout de suite ; Dynamique politique par la tendance et de petits glissements de poids ; Structure seulement si la situation s'est installée, et après accord de Florian. Exception : la note d'une **formation militaire** (effectifs théoriques) ne change pas ; l'événement va dans son fichier, pas dans la note.
3 bis. **Inscris l'événement dans l'histoire de la carte** (Chronique, FMG 1.159) quand il est daté et nomme des états : `add_event` (événement libre, ou guerre, alliance, vassalité **passée**, avec sa fin) avec une note courte qui résume et renvoie au fichier Markdown (lien relatif). Une guerre, une alliance ou une vassalité **en cours** passe par la diplomatie (`set_relation`), qui crée l'événement elle-même : n'en ajoute pas un second ; mets plutôt sa note avec `set_event_note`. Une bataille jouée dans le simulateur s'inscrit seule (voir `azgaars-bataille`).
3 ter. Si l'événement change une relation, une attitude ou un lien entre personnages, **propose** la mise à jour de la banque (`moteur/banque/`, sinon `docs/` ; tableau numéroté, lien fermé par `jusqu'à` : `references/rappel-banque.md`) et attends l'accord de Florian.
4. Si l'événement change aussi les données (diplomatie, régiments, économie…), renvoie vers `azgaars-editer`, `azgaars-militaire` ou `azgaars-economie`, et rappelle de régénérer l'économie dans FMG si elle est touchée.
5. Pour un événement majeur, propose un **instantané** dans `sauvegarde/`.
6. Mets à jour **`monde.md`** (date, fils en cours).

## 7. Livraison

- Si l'ordinateur de Florian est relié (outils `mcp__remote-devices__…`), écris les fichiers dans le dossier du monde et dis où ils sont. Sinon, envoie-les (carte et `.md`) et indique où les ranger.
- Une carte modifiée se livre toujours sous un **nouveau nom** ; un instantané suit le nom de sauvegarde de la section 0.

## 8. Hors du périmètre de ce skill

| Demande | Skill |
|---|---|
| Lire, résumer, chiffres, comparer deux cartes ; seulement consulter une note, une fiche ou la banque (`moteur/banque/`, sinon `docs/`) | `azgaars-lire` |
| Noms, formes, capitales, diplomatie, suppression | `azgaars-editer` |
| Créer ou déplacer marqueurs, zones, voyages, légendes, calques | `azgaars-annotations` |
| Régiments (effectifs, création) | `azgaars-militaire` |
| Taxes, biens, budget | `azgaars-economie` |
| Carte qui ne charge plus | `azgaars-reparer` |
| Faire avancer le monde par tours et jets de dés | `jdr-worlds` |
| Usage de l'éditeur FMG sans carte | `azgaars-guide` |
| Repérer et corriger les notes devenues fausses après une modification de la carte | `azgaars-maj` |

Si le skill visé n'est pas installé, dis comment le faire dans FMG.
