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

## Quand le secret doit être solide

Pour un complot important : un gardien des secrets, que la discussion interroge sans connaître l'intrigue, après l'accord de Florian. Voir `agents.md`.
