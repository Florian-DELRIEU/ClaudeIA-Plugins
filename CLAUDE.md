# ClaudeIA-Plugins — consignes pour Claude

Ce dépôt est la marketplace personnelle de plug-ins Claude de Florian (un seul dépôt pour tous les plug-ins).
Plug-ins actuels : `jdr` (0.X, en cours), `azgaars` (1.X), `orbat-tools` (1.X).

## Versionnage (règle de Florian)

Format `MAJEUR.X.0`, par exemple `0.10.0` ou `1.10.0`.

- **MAJEUR = 0** : tout ce qui est commité avant que la première version du plug-in soit finie (comme une bêta).
- **MAJEUR = 1** : une fois la première version finie. Seul Florian décide qu'elle est finie : ne jamais passer de 0 à 1 de ta propre initiative, demande-le.
- **X** : augmente de 1 à **chaque mise à jour** du plug-in (`0.10.0` → `0.11.0`, `1.10.0` → `1.11.0`). Le dernier chiffre reste `0`.
- Passage de la bêta à la première version : `0.X.0` → `1.0.0` (sur demande de Florian uniquement), puis `1.1.0`, `1.2.0`, etc.

## Procédure à chaque modification d'un plug-in

À faire sans qu'on te le demande, dès que tu modifies, ajoutes ou supprimes un fichier dans le dossier d'un plug-in :

1. Incrémente X dans `<plug-in>/.claude-plugin/plugin.json` (champ `version`).
2. Mets le **même numéro** dans `.claude-plugin/marketplace.json` (champ `version` de l'entrée du plug-in).
3. Si le plug-in a un `CHANGELOG.md`, ajoute une ligne pour la nouvelle version.
4. Ne change que la version des plug-ins réellement modifiés.
5. Termine en donnant : les versions changées (ancienne → nouvelle), le message de commit proposé et les commandes `git`.

Commandes à donner à Florian (ne pas pousser toi-même sauf demande explicite) :

```
git add .
git commit -m "<plug-in> <nouvelle version> : <description du changement>"
git push
```

Sans changement de version, Claude ne met pas le plug-in à jour chez Florian.

## Si la marketplace elle-même change

- Si tu ajoutes ou retires un plug-in dans `marketplace.json`, incrémente aussi `metadata.version` (X + 1).

## Ajouter un nouveau plug-in

- Créer `<nom>/.claude-plugin/plugin.json` (`name`, `version` à `0.1.0`, `description`, `author`).
- Ajouter l'entrée dans `.claude-plugin/marketplace.json` avec `"source": "./<nom>"` et la même version.
- Incrémenter `metadata.version`.

## Rappel après le push

- Si la synchronisation automatique est désactivée, resynchroniser la marketplace dans Claude (Gérer les marketplaces, menu ⋯).

## À ne pas faire

- Ne modifie pas la copie des plug-ins dans le dossier `Workspace` (OneDrive) : elle n'est pas liée à la marketplace.
- Ne supprime jamais de fichiers sans demande explicite.
