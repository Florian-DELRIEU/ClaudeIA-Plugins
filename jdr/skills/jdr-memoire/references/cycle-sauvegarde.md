# Cycle de sauvegarde

## Le circuit réel

Le conteneur d'exécution est réinitialisé entre les sessions. Claude ne peut donc pas
écrire un fichier qui persiste tout seul. Le circuit complet est :

```
1. Claude génère campagne-<slug>.json et campagne-<slug>.md
2. Claude les envoie à Florian
3. Florian télécharge le JSON
4. Florian remplace l'ancien fichier dans son projet Claude.ai
5. Session suivante : Claude lit le fichier depuis /mnt/project/
```

L'étape 4 est manuelle et **c'est le maillon faible**. Si Florian oublie, la session
suivante repart d'un état périmé sans que personne ne s'en aperçoive immédiatement.

Deux conséquences pratiques :

- Rappeler l'étape 4 à chaque `/save`, en une ligne, sans en faire un discours.
- Vérifier `meta.revision` au chargement. Une révision inférieure à celle connue en
  contexte signale un fichier périmé. Le dire tout de suite.

## Quand écrire

Si `regles_maison.proposition_save` vaut `non`, ne jamais proposer de `/save` : la section
« Proposer sans imposer » ci-dessous ne s'applique pas. L'écriture sur demande reste
inchangée.


**Jamais automatiquement.** Consigne explicite de Florian.

Sur `/save` ou sur demande claire (« sauvegarde », « on s'arrête là », « je veux
pouvoir reprendre »), écrire. Sinon, ne pas écrire.

### Proposer sans imposer

À un jalon qui justifie une sauvegarde, ajouter **une ligne** en fin de réponse,
hors-fiction, entre crochets. Puis passer à autre chose.

```
[Bon moment pour un /save si tu veux figer l'état.]
```

Règles d'usage :

- Une seule proposition, jamais répétée deux tours de suite.
- Jamais au milieu d'une scène, seulement à la fin d'une réponse.
- Jamais de justification longue du type « il serait prudent de sauvegarder car... ».
- Si Florian ignore la proposition, ne pas y revenir avant le jalon suivant.

### Jalons qui justifient une proposition

| Jalon | Raison |
|---|---|
| Fin de conseil ou de réunion importante | Beaucoup de décisions consignables d'un coup |
| Résolution d'une intrigue | Changement de statut structurant |
| Changement chiffré majeur | Trésorerie, coque, moral, points de destin |
| Recrutement, mort ou trahison d'un PNJ notable | Modifie `pnj` et souvent `conseils` |
| Arrivée dans un nouveau lieu | Ajout à `lieux`, changement de `temps.position` |
| Fin de session annoncée | Le cas le plus important |
| Avance rapide de plus de 3 jours de jeu | Tirage du Narrateur, avancement des comptes à rebours |

## Procédure d'écriture

1. **Écrire le fichier complet.** Jamais un patch, jamais une section isolée.
   L'écriture intégrale est ce qui garantit qu'aucune section ne diverge des autres.
2. Incrémenter `meta.revision`. Mettre à jour `meta.derniere_sauvegarde`.
   Incrémenter `meta.sessions_jouees` si une session s'achève.
3. **Valider que le JSON parse** avant de le présenter. Un fichier corrompu est pire
   qu'une absence de fichier, parce qu'il donne un faux sentiment de sécurité.
4. Générer le digest Markdown depuis le JSON, pas depuis la mémoire.
5. Présenter les deux fichiers, JSON en premier.
6. Rappeler en une ligne de redéposer le JSON dans le projet.

### Validation

```bash
python3 -c "import json; json.load(open('campagne-<slug>.json')); print('valide')"
```

Contrôles de cohérence utiles avant de présenter :

- `temps.jour_courant` est cohérent avec `narrateur.horizon.fenetre_active`
- `narrateur.horizon.pas` vaut bien `X/2`, et `X` est pair (ou les deux à `null` avant le
  premier tirage : réglage du pack)
- `narrateur.dynamique` est la copie exacte du dernier `etat_suivant` (s'il y a eu un
  tirage depuis le dernier `/save`)
- `meta.pack_univers` désigne un pack existant de `/jdr-univers`
- `secrets_mj.journal_tirages` ne garde que les vingt derniers tirages
- Tous les `id` référencés dans `information_compartimentee.ne_doit_JAMAIS_etre_su_par`
  existent dans `pnj` ou `factions`
- La somme des mouvements de `ressources.historique_tresorerie` aboutit au solde courant
- Les membres listés dans `conseils` existent dans `pnj`

## Anti-perte et anti-doublon

**Les `id` sont stables.** Ne jamais renommer, ne jamais réutiliser. Une entité
renommée garde son `id` d'origine ; c'est ce qui permet de la suivre à travers les
révisions.

**Écriture intégrale.** Interdit les divergences partielles entre sections.

**`revision` monotone.** Le seul garde-fou contre le retour en arrière silencieux.

**Ne jamais supprimer une entité.** Un PNJ mort, une intrigue résolue, un événement
joué restent dans le fichier avec un statut qui le dit. La suppression casse les
références croisées et fait perdre l'historique. Le fichier grossit, ce n'est pas un
problème : sa taille reste négligeable devant sa valeur.

**En cas de doute sur un fait**, préférer `"non établi"` à une reconstitution. Une
invention silencieuse écrite dans le fichier devient du canon au chargement suivant,
et le joueur n'a aucun moyen de savoir qu'elle sort de nulle part.

## Plusieurs campagnes

Un fichier par campagne, nommé `campagne-<slug>.json`. Le `slug` vit dans `meta`.

Au chargement, si plusieurs `campagne-*.json` sont disponibles :

```
[Trois sauvegardes disponibles :
  · vaelor      — Rogue Trader · J8 · rév. 4
  · thal        — D&D 5e · J112 · rév. 11
  · nuit-rouge  — Cyberpunk · J3 · rév. 1
Laquelle on charge ?]
```

Ne jamais deviner, même si une seule paraît récente. Deux campagnes du même joueur
peuvent partager des noms de PNJ ou de lieux, et un mauvais chargement produit des
incohérences difficiles à diagnostiquer ensuite.

Ne jamais fusionner deux sauvegardes. Si Florian veut faire se croiser deux campagnes,
c'est une décision narrative qui se traite en jeu, pas une opération de fichier.

## Chargement

1. Chercher `campagne-*.json` dans `/mnt/project/`, puis dans les pièces jointes.
2. Zéro fichier : demander s'il faut reprendre (réclamer le fichier) ou démarrer une
   campagne neuve depuis `assets/gabarit-vide.json`.
3. Plusieurs fichiers : demander lequel.
4. Lire **intégralement**, y compris `secrets_mj` et
   `erreurs_de_mj_corrigees_par_le_joueur`.
5. Vérifier `meta.schema`. `gm-memoire/1.0` : charger normalement, les champs 1.1 absents
   prennent leur valeur par défaut. Version inconnue : le signaler, charger quand même en
   mode dégradé, ne pas refuser. Un nom de skill en `gm-…` dans une ancienne sauvegarde désigne le
   même skill en `jdr-…`.
6. Afficher l'accusé de reprise.
7. **Attendre le feu vert avant toute narration.**

Le point 7 n'est pas négociable. Reprendre une campagne sur un état approximatif coûte
plus cher qu'une question posée.

## Conflit fichier / conversation

Le fichier fait foi, sauf mention explicite contraire de Florian.

Signaler l'écart une seule fois, brièvement, et appliquer le fichier :

```
[Le fichier indique 66 050 Thrones, la conversation parlait de 58 000.
Je pars sur 66 050, dis-moi si c'est l'inverse.]
```

Ne pas argumenter, ne pas enquêter sur l'origine de l'écart. Signaler, appliquer,
continuer. Si Florian tranche dans l'autre sens, corriger le fichier au prochain
`/save`.

## Session en cours, fichier périmé

Après une commande qui modifie l'état (`/narrateur`, `/horizon`, `/tirage`, `/univers`,
un tirage du Narrateur, ou tout événement consignable), le fichier en mémoire devient
périmé.

Pour les tirages, le script `jdr-basic/scripts/preparer_tirage.py` lit la sauvegarde, qui ne connaît pas
encore les tirages de la session. Lui passer `--jour` et, dès le deuxième tirage,
`--etat etat-narrateur.json` : il enchaîne ainsi correctement jusqu'au `/save`.

Ne pas l'annoncer sur le moment. Le noter, et laisser le mécanisme normal de
proposition faire son travail au jalon suivant.
