# Banque du monde : tout se lit depuis `moteur/banque/`

La **banque** porte ce que la carte ne sait pas : relations (`relations.csv`), attitudes (`attitudes.csv`), liens entre personnages (`liens-dirigeants.csv`), fiches (`personnages.md`) et son `README.md`. Depuis gmworlds 0.8.0 et Azgaars 1.12.0, elle vit dans `moteur/banque/`, à côté de la carte.

## CSV générés : tous dans `moteur/tableaux/`

`finances.csv`, `puissance.csv`, `relations.csv` et `attitudes.csv` sont **générés depuis les fiches** et rangés ensemble dans `moteur/tableaux/`, régénérés après chaque écriture d'une fiche (jamais obsolètes : règle V15). Les matrices y sont produites **toujours**, banque copiée ou non. `moteur/banque/` ne contient que la banque qui fait foi (personnages, et ce qui a été copié de `docs/`).

## Ordre de lecture (gmworlds et Azgaars ≥ 1.13.0)

1. `moteur/banque/` s'il contient une matrice (`relations.csv` ou `attitudes.csv`) ;
2. sinon `docs/` à côté de la carte (**repli**, pour un monde pas encore basculé) ;
3. sinon `moteur/banque/` (personnages) : une matrice absente y est lue dans `moteur/tableaux/` ;
4. sinon pas de banque : le dire, ne rien déduire (voir `banque-docs.md` d'Azgaars).

Les noms de fichiers sont les mêmes dans les deux dossiers. `gmw_relations.py --map` et `docs_relations.py --map` (Azgaars) appliquent cet ordre seuls.

## Recopie automatique

À chaque génération (`gmworlds-moteur preparer` : création, actualisation), si `docs/` existe à côté de la carte, il est **recopié automatiquement** dans `moteur/banque/` (`banque.origine = docs`). Copie seulement : `docs/` n'est ni modifié ni supprimé, un fichier identique n'est pas réécrit, et un fichier **déjà présent et différent** dans `moteur/banque/` n'est **jamais écrasé** (avertissement : `moteur/banque/` fait foi ; recopier quand même : `gmw_migrer_docs.py --remplacer`, qui garde l'ancienne version). Sans `docs/` : la banque est générée par le moteur (matrices dans `tableaux/`, personnages dans `banque/personnages.md`).

## Basculer un monde à la main

```
python3 scripts/gmw_migrer_docs.py "<docs>" "<moteur>"
```

- **Copie seulement** : `docs/` n'est ni modifié ni supprimé, il reste comme sauvegarde.
- Un fichier déjà présent et différent dans `moteur/banque/` est refusé ; `--remplacer` garde d'abord l'ancien sous `<nom>.avant-<date>`.
- `index.json` note `banque.origine = docs` et la date.
- Après la copie, `moteur/banque/` fait foi : les écritures (avec l'accord de Florian) vont là, jamais dans `docs/`. Une divergence ultérieure entre les deux dossiers n'est pas un défaut : `docs/` est figé à la date de copie.
- Sans `docs/` : `banque.origine = moteur` ; les matrices sont celles de `moteur/tableaux/`, générées depuis les fiches.

## Écriture

- gmworlds écrit `personnages.md` (une section par État) et les matrices à la création ; un fichier déjà présent **fait foi** et un changement passe par `propositions.md`.
- Un changement de relation, d'attitude ou de lien après un événement est **proposé** à Florian (tableau numéroté) et écrit seulement avec son accord ; un lien qui évolue est fermé par `jusqu'à`, puis une nouvelle ligne est ajoutée.
- Format CSV : séparateur `;`, UTF-8 avec BOM, fins de ligne CRLF.
