# Personnage d'un monde documenté (banque de fiches)

Un projet peut tenir ses personnages dans des fichiers : par exemple un dossier `docs/` à côté d'une carte Azgaar, avec `personnages.md` (fiches), `liens-dirigeants.csv` (liens entre personnes), `relations.csv` et `attitudes.csv` (relations entre nations). Avant de faire parler un personnage, **cherche s'il y a une fiche**, sans attendre qu'on le demande :

1. **La fiche existante fait foi.** Utilise-la telle quelle (caractère, statut, défend, veut, craint, limite, voix, fermeté). Ne fabrique jamais une nouvelle fiche, même « adaptée à la scène », pour un personnage qui en a une ; ne comble que les champs vides, marqués `(déduit)`.
2. **Liens entre interlocuteurs** : lis les lignes du fichier de liens entre les personnages de la scène (affinité, emprise, lignes en vigueur seulement). Une ligne marquée « (déduit) » est à confirmer. Aucun lien noté : n'en invente pas ; la relation de départ vient alors de leurs fiches et des relations entre leurs nations.
3. **Relations entre leurs nations** : lis les deux sens (relation et attitude, matrices asymétriques). Elles bornent ce qu'un personnage peut promettre ou accepter. Si le plugin azgaars est installé, son outil `docs_relations.py` (skill `azgaars-lire`) rend tout cela en une commande, statut diplomatique de la carte compris.
4. **Contradiction** entre la scène voulue et la banque (un allié qui trahit, un lien qui ne colle pas) : signale-la en une ligne hors-fiction ; ne réécris pas la fiche ni le lien en silence.
5. Un changement durable né de la scène (lien qui se noue ou se rompt, caractère qui évolue) se **propose** à Florian ; la banque ne s'écrit qu'avec son accord.

Le plugin `azgaars` (banque du monde `docs/` d'une carte Azgaar : fiches, liens, relations entre nations) fait foi sur les fiches qu'elle contient.
