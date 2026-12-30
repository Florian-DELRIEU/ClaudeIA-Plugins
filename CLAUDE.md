# ClaudeIA-Plugins — consignes pour Claude

Ce dépôt est la marketplace personnelle de plug-ins Claude de Florian (un seul dépôt pour tous les plug-ins).
Plug-ins actuels : `jdr` (0.X, en cours), `azgaars` (1.X), `orbat-tools` (1.X), `gmworlds` (0.X, en cours), `rimworld` (0.X, en cours), `lore-perso` (0.X, en cours : contenu créatif de Florian, voir son SKILL.md avant d'y écrire), `bilan-contexte` (0.X, en cours).

## Versionnage (règle de Florian)

Format `MAJEUR.X.Y`, par exemple `0.10.0`, `1.10.0` ou `1.10.1`.

- **MAJEUR = 0** : tout ce qui est commité avant que la première version du plug-in soit finie (comme une bêta).
- **MAJEUR = 1** : une fois la première version finie. Seul Florian décide qu'elle est finie : ne jamais passer de 0 à 1 de ta propre initiative, demande-le.
- **X** : augmente de 1 pour une **nouvelle fonctionnalité ou un ajout notable** (`1.10.1` → `1.11.0`), le dernier chiffre revient à 0.
- **Y** (dernier chiffre) : augmente de 1 pour une **correction ou un ajustement mineur** (`1.10.0` → `1.10.1`).
- Passage de la bêta à la première version : `0.X.Y` → `1.0.0` (sur demande de Florian uniquement).

## Procédure à chaque modification d'un plug-in

À faire sans qu'on te le demande, dès que tu modifies, ajoutes ou supprimes un fichier dans le dossier d'un plug-in :

1. Incrémente la version (X ou Y, voir règle ci-dessus) dans `<plug-in>/.claude-plugin/plugin.json` (champ `version`).
2. Mets le **même numéro** dans `.claude-plugin/marketplace.json` (champ `version` de l'entrée du plug-in).
3. Si le plug-in a un `CHANGELOG.md`, ajoute une ligne pour la nouvelle version.
4. Ne change que la version des plug-ins réellement modifiés.
5. Fais le commit et le push sur `main` toi-même (autorisation permanente, voir ci-dessous).
6. Termine en donnant : les versions changées (ancienne → nouvelle) et le message de commit.

Sans changement de version, Claude ne met pas le plug-in à jour chez Florian.

## Autorisation permanente de Florian

Florian autorise Claude, une fois pour toutes, à modifier les plug-ins de ce dépôt et à pousser sur `main` **sans lui redemander** :

- Message de commit : `<plug-in> <nouvelle version> : <description du changement>`.
- Pousser directement sur `main` (pas de branche ni de pull request).
- Cette autorisation couvre uniquement les modifications de plug-ins demandées par Florian et les fichiers de ce dépôt. Elle ne couvre ni la suppression de fichiers, ni le passage d'un plug-in de 0.X à 1.X, ni un changement hors de ce dépôt.

### Depuis une discussion qui n'a pas le dépôt
- Attacher le dépôt `Florian-DELRIEU/ClaudeIA-Plugins` avec accès en écriture (outil `add_repo`, `access: push`).
- Cloner, modifier, versionner, commit, push, sans passer par des fichiers zip.
- Ne jamais demander à Florian de renvoyer les fichiers d'un plug-in à la main.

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
