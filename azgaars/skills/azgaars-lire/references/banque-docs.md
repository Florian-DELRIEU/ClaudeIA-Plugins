# Banque du monde (`moteur/banque/`, sinon `docs/`) : consultation automatique

Un monde de campagne peut avoir, à côté de sa carte actuelle `<Nom>.map`, la **banque du monde** : le dossier `moteur/banque/` (moteur gmworlds, depuis la bascule), ou à défaut l'ancien dossier `docs/` (repli, jamais supprimé ni écrit une fois la banque copiée dans `moteur/banque/`). Elle porte ce que la carte ne sait pas : relations et attitudes entre États, fiches et liens des personnages. Ce document dit **quand** la lire sans qu'on le demande, **comment**, et **quoi faire** des cas limites. Il vaut pour tous les skills azgaars.

## 1. Contenu de la banque

| Fichier | Contenu | Lecture |
|---|---|---|
| `README.md` | Échelles et sens de lecture propres à ce monde | À lire en premier quand un niveau ou une colonne n'est pas clair |
| `relations.csv` | Relation de chaque nation envers chaque autre | Matrice **asymétrique** : ligne = vue de, colonne = vers |
| `attitudes.csv` | Attitude durable de chaque nation envers chaque autre | Même lecture |
| `liens-dirigeants.csv` | Liens entre personnages, ou entre un personnage et un groupe : nature, affinité, emprise, dates | Une ligne par lien ; `jusqu'à` vide = en vigueur |
| `personnages.md` | Fiches : caractère, statut, défend, veut, craint, limite, voix, fermeté ; nation de chacun (tableau « Vue d'ensemble ») | La fiche fait foi pour le caractère |

À ces fichiers s'ajoute le **statut diplomatique**, lu dans la carte actuelle (FMG). Les trois niveaux (statut, relation, attitude) dépendent les uns des autres sans se superposer : n'en déduis jamais un d'un autre.

## 2. Quand consulter, sans attendre qu'on le demande

Dès qu'une banque (`moteur/banque/` ou `docs/`) existe à côté de la carte de la campagne, consulte-le **avant de répondre** quand la demande touche l'un de ces cas :

| Cas | Exemples | Ce qu'il faut lire |
|---|---|---|
| Relations entre États | « quelles relations entre X et Y ? », « qui soutiendrait X ? » | Les deux sens : relation, attitude, statut |
| Événement ou scénario entre États | guerre, traité, alliance, ultimatum, intervention, « comment réagit X ? » | Relations et statut de chaque paire en jeu, **avant** d'écrire qui attaque, aide ou menace qui ; positions sur la carte si la géographie compte |
| Personnage qui parle ou décide | entrevue, négociation, dialogue, discours, « que ferait le roi ? » | Fiche de chaque personnage dans `personnages.md`, liens entre eux, relations entre leurs nations |
| Note ou lore qui mentionne des États ou des personnages | « écris la note de Ferevilia », « enregistre cet événement » | Relations et liens cités dans le texte, pour ne rien contredire |
| Bataille ou guerre | « prépare la bataille », « qui gagnerait ? », coalitions | Statut et relation des belligérants et de leurs voisins (qui peut intervenir) |
| Finances d'un État, emprunt | « peut-il payer la guerre ? », « qui lui prêterait ? » | Relations et attitudes envers les prêteurs possibles, liens financiers entre dirigeants, fiches (veut, craint, limite) ; grille de `azgaars-economie` (`references/sante-financiere.md`) |
| Changement de diplomatie | `set_relation`, traité, guerre déclarée | Cellules de relation qui deviennent fausses, liens à faire évoluer (à **proposer**, voir §6) |
| Notes à remettre à jour | `azgaars-maj` | Notes qui contredisent la banque, et l'inverse |

Ne consulte pas pour une question technique sur FMG, une liste brute ou une lecture de chiffres sans enjeu de relations ni de personnages.

## 3. Comment consulter

1. **Trouve la banque** : le dossier `moteur/banque/` (écrit par le moteur gmworlds, mêmes noms de fichiers) s'il existe, sinon `docs/`, à côté de la carte actuelle `<Nom>.map` (jamais une sauvegarde de `sauvegarde/`) ; `docs_relations.py --map` fait ce choix seul ; une matrice absente de `moteur/banque/` est lue dans `moteur/tableaux/` (générée par gmworlds depuis les fiches, jamais éditée à la main). Si la carte vient de l'ordinateur de Florian, stage les fichiers de la banque (`moteur/banque/` ou `docs/`) avec elle ; si une copie stagée date de plus de quelques minutes, revérifie sa date et restage-la si elle a changé.
2. **Lance l'outil** (dans `azgaars-lire/scripts/`) avec les nations et personnages en jeu :

   ```bash
   python3 scripts/docs_relations.py --map "CARTE.map" "Catalina II" "Keoni Kealoha"
   python3 scripts/docs_relations.py --map "CARTE.map" Monilmaria Mshiris Tseia
   python3 scripts/docs_relations.py --map "CARTE.map" Tseia --tous     # une nation face à toutes
   ```

   Il rend, pour chaque paire et dans les deux sens, relation · attitude · statut, puis les liens en vigueur entre les personnages concernés (entre nations, puis au sein d'une même nation : qui décide). `--historique` ajoute les liens terminés ; `--format json` pour un traitement. Un personnage est rattaché à sa nation automatiquement.
3. **Lis les fiches** de chaque personnage qui parle ou décide, dans `personnages.md` (section de sa nation). L'outil ne les recopie pas.
4. Sans l'outil (skill d'un autre plugin, script indisponible) : lis les CSV toi-même (séparateur `;`, encodage `utf-8-sig`), toujours les **deux** cellules A → B et B → A.

## 4. Utiliser ce qu'on a lu

- **Question de relations** : réponds, pour chaque sens, par le niveau de relation, l'attitude et le statut diplomatique. Pas d'échelle ni d'explication non demandée ; une phrase seulement si les niveaux divergent de façon notable. Ajoute les liens entre dirigeants s'ils servent la demande.
- **Scène, dialogue, négociation** : la fiche existante **fait foi**. Ne fabrique jamais une nouvelle fiche pour un personnage qui en a une ; ne lui prête ni un caractère, ni une limite, ni un lien qui contredit sa fiche ou le CSV. Si `jdr-caractere` est installé, il fait parler le personnage **depuis cette fiche**.
- **Événement, scénario** : chaque action d'un État doit être compatible avec ses relations et son statut (on n'attaque pas un État avec lequel on est seulement rival sans un acte qui change le statut). Si la scène exige un changement, dis-le comme un changement, pas comme un fait déjà acquis.
- **Lien marqué « (déduit) »** : il vient d'une fiche, pas d'un choix de Florian. Utilise-le, mais présente-le comme à confirmer si la réponse en dépend.
- Cite la source en une ligne quand un chiffre ou un niveau est important (« relations.csv », « fiche de Catalina II »), pour que Florian puisse vérifier.

## 5. Cas limites : signaler, ne jamais combler

| Situation | Conduite |
|---|---|
| Ni `moteur/banque/` ni `docs/` | Réponds avec la carte seule et dis que relations, attitudes et liens ne sont pas disponibles |
| Fichier absent, cellule vide | Dis-le. Ne devine pas une relation à partir du statut, ni une attitude à partir d'une relation |
| Nom inconnu (ni nation, ni personnage) | Signale-le ; vérifie l'orthographe dans la carte et dans `personnages.md` |
| Aucun lien noté entre deux personnages | Dis « aucun lien noté », n'en invente pas |
| Contradiction (statut de la carte ≠ relation du CSV, fiche ≠ lien du CSV, note ≠ banque) | Signale-la avec les deux valeurs ; ne choisis pas seul laquelle est juste |
| Lien avec un groupe | Admis dans le CSV sous le nom du groupe ; l'outil le range à part (« avec un groupe ») |
| Nom du CSV des liens absent des fiches | Groupe, ou faute de frappe : l'outil le liste ; vérifie avant de t'en servir |
| Lien avec une personne sans fiche | Il reste dans la fiche, hors du CSV |
| Fichier ouvert dans Excel (`saveBackBlocked`) | La lecture marche. Une écriture échouera : demande de fermer le fichier, ou propose d'écrire sous un autre nom dans le même dossier |
| Copie stagée ancienne | Revérifie la date du fichier sur l'ordinateur, restage s'il a changé |
| Carte d'une version plus récente que le plugin | La banque se lit quand même ; seul le statut diplomatique dépend de la lecture de la carte |

## 6. Faire évoluer la banque

Les skills lisent la banque ; ils ne la modifient **jamais** sans l'accord de Florian.

- Quand un événement change une relation, une attitude ou un lien, **propose** les changements dans un petit tableau numéroté (fichier, ligne ou cellule, avant → après, cause) et attends sa validation.
- Lien qui évolue : on n'écrase pas la ligne. On remplit son `jusqu'à` et on ajoute une nouvelle ligne (`depuis`, `cause`).
- Attitude : disposition durable. Un événement ponctuel change la relation ou le statut, rarement l'attitude ; propose un changement d'attitude seulement s'il est durable.
- **Où écrire** : dans la banque lue (`moteur/banque/` si elle existe, sinon `docs/`) ; jamais dans `docs/` quand `moteur/banque/` existe. Basculer : `gmw_migrer_docs.py` du plugin gmworlds (copie seulement).
- Format à respecter à l'écriture : séparateur `;`, UTF-8 avec BOM, fins de ligne CRLF (Excel en français), aucun `;` dans un texte, noms exacts de `personnages.md`.
- Une nouvelle colonne, un nouveau niveau d'échelle : à documenter d'abord dans le `README.md` de la banque, avec l'accord de Florian.
