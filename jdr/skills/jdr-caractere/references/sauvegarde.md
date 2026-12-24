# Écriture dans `/jdr-memoire`

Ce skill ajoute des champs **optionnels** au schéma de sauvegarde `gm-memoire/1.1`. Un fichier
sans ces champs reste valide et se charge sans conversion : les valeurs absentes prennent leur
défaut, et sont écrites au premier `/save` suivant.

## Où va quoi

La section `pnj` est **entièrement affichable au joueur** ; ce qui doit rester caché va dans
`secrets_mj`. Les deux champs ci-dessous respectent cette séparation.

### `pnj[].voix` (visible)

```json
"voix": {
  "caractere": "colérique et méfiant, rancunier envers les étrangers",
  "statut": { "niveau": 3, "fonction": "capitaine de la garde" },
  "defend": "l'ordre dans la ville, l'honneur de ses hommes",
  "registre": "sec, phrases courtes, titres de grade",
  "tics": ["répète « on verra »"],
  "fermete": 3
}
```

- `caractere` : ce qui transparaît en jeu. Si le joueur a vu le personnage changer, écrire l'état actuel et garder la trace : `"... (auparavant : loyal sans réserve)"`.
- `statut` : niveau 1 à 5 et fonction. Le niveau fixe le registre (`registre.md`).
- `defend` : l'intérêt de fonction affiché.
- `fermete` : optionnel, 1 à 3 ; absent = `regles_maison.fermete`.

### `secrets_mj.voix_cachee` (jamais affiché)

Objet indexé par l'`id` du PNJ :

```json
"voix_cachee": {
  "pnj_capitaine_garde": {
    "veut": "garder son poste malgré un rival promu avant lui",
    "craint": "la honte d'une évasion",
    "croit": "tout étranger est un espion potentiel",
    "limite": "ne laisse jamais un prisonnier sans jugement",
    "agenda": "fait suivre l'équipage du joueur",
    "caractere_reel": "lâche sous ses airs de dur ; cède face à un supérieur décidé"
  }
}
```

`caractere_reel` est optionnel : seulement quand le caractère réel diffère de `voix.caractere`.

Les champs marqués `(déduit)` en jeu restent des propositions : les écrire tels quels, ajustables
à tout moment.

### `regles_maison.fermete`

Entier de 1 à 3, défaut 2. Lu par `/parametres` (entrée du registre
`jdr-basic/references/parametres.json`).

## Quand écrire

- Les champs sont écrits dans **l'état de la partie** dès qu'ils sont définis, complétés ou modifiés (fiche créée, caractère évolué, `/caractere(nom: …)`, `/fermete`). Aucune proposition séparée.
- Le **fichier** n'est écrit qu'au `/save` (règle d'or de `/jdr-memoire` : jamais d'écriture automatique du fichier, rappeler qu'il faut le redéposer dans le projet).
- Sans `/jdr-memoire` chargé, les fiches restent dans la conversation, sans sauvegarde.

## Compatibilité avec un PNJ existant

Un PNJ déjà présent dans `pnj[]` sans `voix` :

1. Lire `personnalite`, `role`, `titre`, `statut_actuel`, `allegeance`.
2. En déduire une `voix` minimale (caractère, niveau, fonction), marquée `(déduit)`, et afficher le bloc récapitulatif une fois.
3. Ne jamais supprimer ni réécrire `personnalite` : elle reste lue par `/pnj(nom)`.

## Cohérence avec les commandes de `/jdr-basic`

- `/pnj(nom)` n'affiche que ce que le joueur sait : il peut reprendre `voix.caractere`, `voix.statut` et `voix.registre`, **jamais** `secrets_mj.voix_cachee`.
- `/caractere(nom)` en partie JDR suit la même règle de visibilité.
- Une évolution de caractère met à jour `statut_actuel` (réécrit, pas accumulé) en plus de `voix.caractere`.
- Les PNJ morts ou sortis gardent leur fiche : ne pas la supprimer.
