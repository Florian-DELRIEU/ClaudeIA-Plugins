# Convention de nommage des cartes de campagne

Source unique (commun/). Texte repris sans perte des sections « 0. Convention de nommage des cartes de campagne » de la v15 (7 skills, avec deux variantes : lecture et écriture).

Quand Florian travaille sur un monde de campagne (dossier de projet contenant une carte `.map`), applique cette convention :

- **Carte actuelle** : `<Nom>.map`, sans date dans le nom. C'est **la seule** carte sur laquelle tu te bases pour décider et modifier.
- **Sauvegarde** : la carte est renommée `<Nom>-<année>-<n°mois>.map` (par exemple `Aganland-1848-03.map`). L'année est celle de la campagne. Le numéro du mois est **optionnel** : on l'omet s'il n'y a qu'une sauvegarde dans l'année, et on le garde (ou on le précise) quand plusieurs sauvegardes tombent la même année ou pour marquer un événement précis ; en cas de doute, demande.
- **Rangement** : toutes les cartes **sauf l'actuelle** vont dans le dossier `sauvegarde/` du projet.
- **Lecture** (skill qui ne modifie pas, `azgaars-lire`) : ouvre toujours `<Nom>.map`, jamais une sauvegarde de `sauvegarde/`, sauf demande explicite de comparaison (`fmg_diff.py`) ou de restauration.
- **Écriture** (skills qui modifient) : les scripts écrivent toujours un nouveau fichier (`<nom>_edit-…map` par défaut, ou `--out`) et n'écrasent jamais la source. Une fois le résultat relu et contrôlé, **propose** à Florian de rendre la nouvelle carte actuelle : d'abord ranger l'ancienne `<Nom>.map` dans `sauvegarde/` sous son nom de sauvegarde, puis renommer le nouveau fichier en `<Nom>.map`. N'écrase et ne supprime jamais `<Nom>.map` sans cette sauvegarde préalable.
- Hors campagne (aucune convention connue, fichier isolé), garde le comportement par défaut du skill.
