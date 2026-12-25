# Correspondances : changement de la carte → notes à revoir

Table appliquée par `scripts/fmg_coherence.py`. Chaque ligne donne la section de note touchée, le
type de constat par défaut et le skill qui prépare la correction. Complète-la quand un usage réel
montre un cas manquant (et le script avec).

## Types de constat

| Type | Sens | Ce que tu proposes dans le changelog |
|---|---|---|
| décision | Point de canon : le script voit le fait, pas sa cause ni ce que Florian en veut | Une question fermée (« archiver la note dans celle de l'Empire ? ») ; rien n'est appliqué sans réponse |
| correction | Un nom, un réglage ou un chiffre cité à reporter tel quel | Le remplacement exact, avant → après |
| réécriture | Un passage à reformuler | Un aperçu de la section, avant et après |
| à relire | La section est concernée, mais le texte ne peut pas être jugé par le script | Rien d'office : lis la note ; propose une correction seulement si elle est fausse, sinon écarte la ligne |

## Table

| Changement détecté | Notes et sections touchées | Type | Skill |
|---|---|---|---|
| État supprimé | Sa note ; le script nomme les héritiers (états qui ont reçu ses provinces ou ses villes) | décision | azgaars-note |
| Nouvel état | Sa note (aucune référence) | à relire | azgaars-note |
| État renommé (nom, nom complet, forme, type de régime) | En-tête de sa fiche | correction | azgaars-editer, azgaars-note |
| Capitale changée | Identité de la fiche nation | correction | azgaars-note |
| Provinces ou villes gagnées ou perdues, population au-delà du seuil | Territoire et population ; correction si la note cite l'ancien chiffre | réécriture | azgaars-note |
| Provinces transférées d'un état à un autre | Territoire des deux états (liste des provinces) ; note de chaque province qui en a une | réécriture | azgaars-note |
| Formations créées ou dissoutes, effectif total au-delà du seuil | Armée de la fiche nation ; correction si la note cite l'ancien effectif | réécriture (à relire si seul l'effectif change) | azgaars-militaire, azgaars-note |
| **Une seule carte** : aucun effectif cité par la note d'État n'est à moins du seuil du total des régiments (notes de formation exclues : effectifs théoriques) | Armée de la fiche nation | correction (à relire si la note cite plusieurs effectifs) | azgaars-note, azgaars-militaire |
| Alerte de guerre modifiée | Armée | à relire | azgaars-note |
| Taxes, capitation, budget, ajustements, tarifs et embargos (réglages à la main) | Économie et finances | correction | azgaars-economie, azgaars-note |
| Trésor (recalcul de FMG) | Chiffres datés des finances | à relire | azgaars-economie |
| Culture ou religion dominante changée (pas un simple renommage) | Société | réécriture | azgaars-note |
| Diplomatie modifiée avec un événement de la Chronique qui l'explique | Diplomatie des deux états | réécriture | azgaars-note, azgaars-editer |
| Diplomatie modifiée sans événement qui l'explique | Diplomatie des deux états | décision | azgaars-note, azgaars-editer |
| Province renommée, capitale de province changée | En-tête, capitale | correction | azgaars-editer, azgaars-note |
| Ville renommée | En-tête | correction | azgaars-editer, azgaars-note |
| Ville changée d'état, devenue ou plus capitale (si elle a une note) | Appartenance, rôle | réécriture | azgaars-note |
| Culture ou religion renommée ou modifiée (type, forme, divinité) | En-tête, identité | correction | azgaars-editer, azgaars-note |
| Marqueur ou zone renommé, déplacé, masqué ou retypé | En-tête, identité | correction | azgaars-annotations, azgaars-note |
| Entité supprimée avec sa note (province, culture, religion, marqueur, zone) | La note disparaît avec elle | à relire | azgaars-note |
| Formation transférée d'un état à un autre (même nom) | Bannière et organisation (« Fait partie de… ») | à relire | azgaars-note |
| Formation dissoute avec une note | Sa note disparaît | décision | azgaars-militaire, azgaars-note |
| Nouvelle formation | Sa note (ou son absence) | à relire | azgaars-militaire, azgaars-note |
| Formation renommée | Bannière | correction | azgaars-note |
| Effectif d'une formation au-delà du seuil | Composition : **jamais corrigée** pour des pertes (effectifs théoriques) ; seulement si Florian dit que le changement est permanent | à relire | azgaars-note |
| Nouvel événement de la Chronique (pas généré par FMG) | Événements récents des états concernés ; existence d'un fichier dans `evenements/` | à relire | azgaars-note |
| Événement terminé, vainqueur changé | Note de l'événement | à relire, correction | azgaars-note |
| Nom d'une entité supprimée ou renommée encore cité dans une autre note | Mentions | à relire | azgaars-note |

## Ce que le script écarte

- Blocs 0 (date de l'en-tête) et 5 (SVG) ; géométrie, voisins, pôles, surfaces, nombre de cellules.
- Variation relative sous le seuil (5 % par défaut, `--seuil`).
- Liste des états visés par un tarif (FMG la recalcule quand un état disparaît).
- Événements générés par FMG (`auto`).
- Mention d'un ancien nom encore porté par une entité vivante (un état renommé « Sultanat de Siyah »
  dont la province s'appelle toujours « Siyah ») : le texte ne permet pas de savoir lequel est cité.
- Mention d'un nom dans la note d'une entité qui le porte dans son propre nom (la division « Rocia » cite Rocia).
