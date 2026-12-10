# ClaudeIA-Plugins

Marketplace personnelle de plug-ins Claude (un seul dépôt pour tous les plug-ins).

## Ajouter la marketplace dans Claude

- Ouvrir **Ajouter une marketplace**
- Saisir `Florian-DELRIEU/ClaudeIA-Plugins`
- Laisser « Synchroniser automatiquement » activé, puis cliquer sur **Synchro**

## Structure

```
ClaudeIA-Plugins/
├── .claude-plugin/
│   └── marketplace.json          ← liste des plug-ins (à tenir à jour à la main)
├── README.md
└── <nom-du-plugin>/
    ├── .claude-plugin/
    │   └── plugin.json           ← manifeste du plug-in
    └── skills/
        └── <nom-du-skill>/
            └── SKILL.md
```

## Ajouter un plug-in

- Créer le dossier `<nom-du-plugin>/` avec son `.claude-plugin/plugin.json`
- Ajouter une entrée dans la liste `plugins` de `.claude-plugin/marketplace.json` :

```json
{
  "name": "nom-du-plugin",
  "source": "./nom-du-plugin",
  "description": "Description courte",
  "version": "0.1.0"
}
```

- Commit puis push sur `main`

## Mettre à jour un plug-in

- Toute modification d'un plug-in doit **incrémenter sa version** (dans `plugin.json` et dans `marketplace.json`)
- Versionnage : `0.X` tant que la première version n'est pas finie, puis `1.X`
