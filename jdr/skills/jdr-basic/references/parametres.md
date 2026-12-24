# Paramètres de partie — `/parametres`

Tous les réglages du jeu, du MJ, du Narrateur et de l'oracle se consultent et se changent
au même endroit. Le registre `parametres.json` est la **source unique** : chaque paramètre
y figure avec son emplacement dans la sauvegarde, sa valeur par défaut, les valeurs
acceptées, son effet et la règle qui l'applique.

## Afficher

```bash
python3 <skills>/jdr-basic/scripts/parametres.py --campagne /mnt/project/campagne-<slug>.json
```

- Sans sauvegarde : `--univers <pack>` (sinon pack générique).
- Un seul groupe : `--groupe mj | narrateur | univers` (`/parametres(mj)`…).
- Afficher la sortie **telle quelle**, entre crochets hors-fiction, puis reprendre le jeu.

Pour chaque paramètre, la sortie donne la valeur actuelle et son **origine** :
`sauvegarde` (réglée pour cette campagne), `pack <id>` (valeur conseillée du pack),
`défaut`, `campagne` (réglage qui modifie le pack). Elle se termine par la pile de listes de
mots du JDR, les listes du projet (`mots-*.txt`) et toutes les listes disponibles.

**Les changements faits pendant la session** (non encore sauvegardés) ne sont pas dans le
fichier : les signaler sous le tableau, une ligne par changement en attente :

```
En attente du prochain /save : focale 2 → 1 · listes +themes/ville ×1
```

Sans exécution de code : lire `parametres.json` et la sauvegarde, et construire le même
tableau à la main, groupe par groupe.

## Modifier

| Syntaxe | Effet |
|---|---|
| `/parametres(nom=valeur)` | Change un paramètre (`/parametres(prose=immersive)`) |
| `/parametres(nom=defaut)` | Revient à la valeur par défaut ou à celle du pack (supprime le réglage) |
| `/parametres(listes+=ref:poids)` | Ajoute une liste de mots, ou change son poids (`listes+=genres/western:1.5`) |
| `/parametres(listes-=ref)` | Retire une liste de la pile, y compris une liste du pack |
| `/parametres(plafonds.genre=2)` | Change un plafond de mots par événement |

Les raccourcis existants restent valables et modifient les mêmes valeurs : `/focale(n)`,
`/narrateur(Nom, D, x=X)`, `/horizon(...)`, `/tirage(voir)`, `/univers(id)`.

Règles :

1. **Valider la valeur** contre « Valeurs acceptées ». Valeur refusée : le dire en une ligne
   hors-fiction, avec les valeurs possibles, et ne rien changer.
2. **Confirmer en une ligne** :
   `[focale : auto → 2 (Serré). Écrit au prochain /save.]`
3. **Appliquer immédiatement** dans la partie en cours. Les réglages de mots sont lus par le
   script de tirage dans la sauvegarde ; tant que le `/save` n'est pas fait, écrire dans
   `reglages-mots.json` l'**état complet** de `narrateur.mots` tel qu'il sera sauvegardé
   (pas seulement le changement), et le passer au tirage avec
   `--reglages-mots reglages-mots.json`. Chaque clé présente remplace celle de la sauvegarde.
4. **Écrire au prochain `/save`**, à l'emplacement indiqué par le registre.
5. Un `ref` de liste inexistant est refusé : proposer les listes disponibles les plus
   proches.

## Où vivent les réglages dans la sauvegarde

| Groupe | Emplacement |
|---|---|
| MJ & narration | `regles_maison.focale`, `.prose`, `.jets`, `.proposition_save` ; `meta.systeme`, `meta.langue` |
| Narrateur | `narrateur.archetype`, `.difficulte_evenements`, `.horizon.X`, `.horizon.etat`, `.dynamique.karma`, `.dynamique.mode_tirage` ; `monde_passif.niveau` |
| Univers & mots | `meta.pack_univers` ; `narrateur.mots` (voir ci-dessous) |

`narrateur.mots`, tous les champs facultatifs :

```json
{
  "ajouter": [{"ref": "genres/western", "poids": 1.5}],
  "retirer": ["univers/warhammer-40k"],
  "plafonds": {"genre": 2},
  "seeds_probabilite": 0.3,
  "listes_projet": true
}
```

Une `ref` d'`ajouter` déjà présente dans le pack remplace son poids. `retirer` agit aussi
sur les listes que le pack associe à un domaine.

## Ajouter un paramètre au registre

1. Ajouter une entrée dans `parametres.json` : `id`, `emplacement`, `defaut`, `accepte`
   (liste fermée) ou `accepte_texte`, `description`, `commande`, `regle`.
2. Écrire la règle qui l'applique dans le fichier indiqué par `regle`.
3. Si le script de tirage doit le lire, le brancher dans `preparer_tirage.py`.
4. Ajouter le champ au schéma de `jdr-memoire` (`schema.md`, `gabarit-vide.json`).
