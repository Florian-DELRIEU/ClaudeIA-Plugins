# Banque du monde (`docs/`) : rappel commun

Source unique (commun/). Résume ce que répètent `azgaars-editer` (règle 6), `azgaars-bataille` (§ 1), `azgaars-note` (§ 2), `azgaars-maj` (§ 2) et `azgaars-economie` (§ 2 bis). La procédure complète, les cas limites et les règles d'écriture sont dans `references/banque-docs.md` du skill `azgaars-lire`.

- **Quoi** : le dossier `docs/` à côté de la carte actuelle. Il porte ce que la carte ne sait pas : relations (`relations.csv`), attitudes (`attitudes.csv`), liens entre personnages (`liens-dirigeants.csv`), fiches (`personnages.md`) et son `README.md`. Le statut diplomatique, lui, est dans la carte.
- **Où (Azgaars 1.11)** : si le moteur gmworlds a écrit `moteur/banque/` à côté de la carte, c'est la banque (mêmes noms de fichiers) ; sinon `docs/`. `docs_relations.py --map` choisit seul, dans cet ordre.
- **Quand** : s'il existe, consulte-le **sans attendre qu'on le demande**, avant de répondre ou d'écrire, dès que la demande touche des relations entre États, un événement entre États, un personnage qui parle ou décide, une note qui cite des États ou des personnages, une guerre ou une bataille, un emprunt, un changement de diplomatie.
- **Comment** : `docs_relations.py --map CARTE noms…` (nations ou personnages ; outil du dossier `scripts/` du skill `azgaars-lire`) : relation, attitude et statut dans les deux sens, plus les liens en vigueur. Ne déduis jamais un niveau d'un autre, ne suppose aucune symétrie.
- **Signaler, ne pas combler** : fichier absent, cellule vide, nom inconnu, contradiction : dis-le.
- **Écriture** : la banque ne s'écrit jamais sans l'accord de Florian. Propose un tableau numéroté (fichier, cellule ou ligne, avant → après, cause) et attends. Un lien qui évolue garde sa ligne, fermée par `jusqu'à`, et en reçoit une nouvelle.
- **Texte et carte** : ce que tu écris (note, événement, bataille) ne contredit ni relation, ni attitude, ni fiche, ni lien ; si l'histoire l'exige, présente-le comme un changement et propose la mise à jour.
