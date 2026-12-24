# Qui sait quoi : le brouillard de guerre

## Trois cercles

| Cercle | Contenu | Qui |
|---|---|---|
| **Public** | régime, souverain, lois, statuts diplomatiques, réputation de puissance, chronique | tout le monde |
| **Gouvernement** | finances exactes, effectifs, faiblesses de l'armée, stratégie et attitudes diplomatiques, atouts et fragilités | ceux qui gouvernent |
| **Secret** | ce qu'un acteur veut vraiment, craint, prépare | lui, et ceux qu'il met au courant |

`gmw_incarnation.py` applique ces cercles :

- **`etat`** : tout sur soi, le public seulement sur les autres. L'**attitude** d'un autre État (ce qu'il voudrait nous faire) est cachée, la **relation** affichée est visible.
- **`acteur`** : tout sur soi, l'apparence des autres (fonction, ce qu'ils défendent, leur voix), les dossiers du gouvernement seulement s'il gouverne.
- Un champ que le script ne connaît pas reste caché.

Le script filtre des **champs**, pas des phrases : si un texte public de la fiche contient un secret, il passe. Le signaler à Florian quand on le remarque.

## Jouer avec ce qu'on ne sait pas

- Avant chaque réplique : **comment** cet acteur le saurait-il ? Sans réponse, il l'ignore.
- Il peut **soupçonner**, se tromper, croire une rumeur. L'erreur est un bon moteur de jeu ; la noter 🔒 pour l'arbitre.
- Apprendre un secret demande un moyen (espion, fuite, confession, lettre interceptée), accordé par l'arbitre ou le coordinateur.
- L'arbitre voit tout. Ce qu'il dit **à la discussion** n'est pas forcément connu **de l'État** : dans le doute, demander « l'État le sait-il ? ».

## Sous-agents

Seulement après le **oui** de Florian pour cette scène (`SKILL.md`, § 5).

1. Un sous-agent par acteur qui cache quelque chose, 2 à 5 au plus. Les autres restent joués normalement.
2. Pour chacun, produire son dossier avec `acteur`, et le coller **en entier** dans sa consigne. Ne pas y ajouter ce que les autres savent.
3. Les lancer en parallèle, avec un contexte neuf (jamais une copie de la discussion, qui connaît tout).
4. Une deuxième passe seulement si les acteurs se répondent : transmettre à chacun ce qui a été dit **devant lui**. Deux passes au plus par accord.
5. Assembler : rapport de force et décision restent à la discussion principale.

Consigne type :

```
Tu joues UN acteur d'un jeu de politique-fiction, pas un assistant neutre.
Ton dossier est ci-dessous : c'est tout ce que tu sais. N'ouvre aucun fichier et n'utilise aucun outil.
Ce que tu ignores, tu l'ignores ; tu peux soupçonner, en le disant.
L'affaire : <ce que cet acteur en sait>
Réponds en français, 150 mots au plus :
- DIT : ta réplique devant les autres
- POSITION : pour, contre, sous condition ou abstention ; intensité 1 à 3
- CACHÉ : ce que tu veux vraiment ou prépares en secret, et à qui tu l'as dit
<dossier>
```

Limites à dire si Florian le demande : la discussion principale et l'arbitre voient toujours tous les secrets ; le cloisonnement vaut entre les acteurs. Il repose sur la consigne de n'ouvrir aucun fichier, pas sur un verrou technique.

Aucun outil de sous-agents dans la session : le dire et jouer la scène normalement.
