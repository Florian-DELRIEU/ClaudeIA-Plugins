# ClaudeIA-Plugins

Marketplace personnelle de plug-ins Claude (un seul dépôt pour tous les plug-ins).

Plug-ins : `jdr`, `azgaars`, `orbat-tools`, `gmworlds` (en cours), `rimworld` (en cours), `lore-perso` (en cours), `bilan-contexte` (en cours).

## Ajouter la marketplace dans Claude

- Plug-ins, **Ajouter**, **Ajouter depuis un dépôt**
- Saisir `Florian-DELRIEU/ClaudeIA-Plugins`
- Laisser « Synchroniser automatiquement » activé, puis cliquer sur **Synchro**

## Structure

```
ClaudeIA-Plugins/
├── .claude-plugin/
│   └── marketplace.json          ← catalogue des plug-ins (à tenir à jour)
├── CLAUDE.md                     ← consignes pour Claude (versionnage)
├── README.md
└── <nom-du-plugin>/
    ├── .claude-plugin/
    │   └── plugin.json           ← manifeste du plug-in
    └── skills/
        └── <nom-du-skill>/
            └── SKILL.md
```

## Versionnage

Format `MAJEUR.X.Y` :

- `0.X.0` : avant que la première version soit finie (bêta)
- `1.X.0` : une fois la première version finie
- X augmente de 1 pour une nouvelle fonctionnalité (`1.10.1` → `1.11.0`)
- Y augmente de 1 pour une correction ou un ajustement mineur (`1.10.0` → `1.10.1`)

## Procédure de mise à jour d'un plug-in

1. Modifier les fichiers **dans ce dépôt** (jamais dans la copie du dossier `Workspace`).
2. Incrémenter la version (X ou Y) dans `<plug-in>/.claude-plugin/plugin.json`.
3. Mettre le même numéro dans `.claude-plugin/marketplace.json` (entrée du plug-in).
4. Commit et push :

```
git add .
git commit -m "<plug-in> <version> : <description>"
git push
```

5. Dans Claude, la synchronisation automatique relit la marketplace. Sinon : Gérer les marketplaces, menu ⋯, synchroniser.
6. Le plug-in installé se met à jour vers la nouvelle version.

Sans changement de version, Claude ne met pas le plug-in à jour.

## Ajouter un plug-in

1. Créer le dossier `<nom>/` avec son `.claude-plugin/plugin.json` (version de départ `0.1.0`).
2. Ajouter l'entrée dans `.claude-plugin/marketplace.json` :

```json
{
  "name": "nom-du-plugin",
  "source": "./nom-du-plugin",
  "description": "Description courte",
  "version": "0.1.0"
}
```

3. Incrémenter `metadata.version` de la marketplace, puis commit et push.
