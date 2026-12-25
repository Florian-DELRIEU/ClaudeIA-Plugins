# Coordinateur : relais et maître du jeu

Le coordinateur est la seule discussion qui voit plusieurs camps. Il fait circuler les messages, tient la chronique publique et, si Florian le veut, propose des actions. Il ne joue aucun État.

## Installer la partie

1. `lister` pour choisir les États joués. Commencer petit : 2 à 4.
2. Atlas du monde : `azgaars-geographie`, commande `atlas`, une fois ; `verifier` après un changement de frontières.
3. `preparer` pour chacun : dossier et journal dans `incarnations/<id>-<slug>/`. Avec `--acteurs` pour y ajouter un dossier par faction ou personnage.
4. Donner à Florian, pour chaque État, la phrase d'ouverture de sa discussion :
   `/gm-incarnation Tu es Mshiris (24). Ton dossier : incarnations/24-mshiris/dossier.md. N'ouvre rien d'autre du monde.`
5. Tenir `incarnations/discussions.md` : une ligne par État joué (`- Mshiris (24) : « titre de la discussion »`). `preparer` la recopie en tête des dossiers ; la compléter **avant** de préparer, sinon relancer avec `--remplacer`.
6. Faire fixer le calendrier par Florian : ligne `Calendrier : …` en tête de `chronique.md` (année jouée et, si la carte en a une autre, l'équivalence). Ne pas trancher à sa place.

**Dossiers obligatoires** : aucune discussion d'État ne démarre sans son `dossier.md`. Une discussion qui a accès à tout le dossier du monde finit par y lire les secrets des autres.

Un État sans discussion : le coordinateur donne une réaction brève depuis son dossier, en l'annonçant.

## Relayer

1. Florian énonce la situation (« Tseia demande à Mshiris un droit de passage »).
2. **Reformuler** avec le contexte dont le destinataire a besoin, jamais un transfert brut. Retirer ce que ce camp ne peut pas savoir.
3. **Transférer directement une réponse de Florian : demander confirmation avant.** Une demande de Florian qui dit déjà quoi envoyer et à qui vaut accord pour cet envoi.
4. Envoyer avec l'outil de messages entre discussions s'il existe dans la session ; sinon donner la dépêche dans un bloc à copier. Ne pas prétendre l'avoir envoyée.
5. À la réponse : retirer tout 🔒, puis relayer ou résumer à Florian.

### Modèle de dépêche

```markdown
DÉPÊCHE · 1848-03-12
De : Tseia (3) · À : Mshiris (24) · Canal : ambassadeur, audience publique
Objet : passage d'un convoi de blé vers Amaia
Message : « … »
Ce que le destinataire sait en plus : le convoi est déjà à la frontière.
Mode : libre
Réponse attendue : réponse officielle, sous forme de dépêche
```

- **Date** : celle où le message **arrive**. Compter le trajet (atlas) entre les deux États.
- **Canal** : public, privé, lettre, espion, rumeur. Il fixe qui, chez le destinataire, est au courant.
- **Mode** : celui que Florian a donné ; sinon libre. Seule la dépêche écrite pour Florian par le coordinateur porte un mode ; un État ne force pas la décision d'un autre.
- Un mensonge de l'expéditeur est transmis tel quel ; le coordinateur le signale à Florian, pas au destinataire.

## Maître du jeu

Sur demande de Florian, ou quand la partie s'enlise, proposer **deux ou trois actions** :

| Action | Qui la porte | Ce qui la rend plausible | Ce qu'elle met en jeu |
|---|---|---|---|

- Tirées des fiches et du journal : tensions, tendances, mouvements, enjeux, promesses non tenues. Varier les États et les échelles.
- Une proposition n'arrive dans le monde que si Florian la choisit. Elle ne dévoile pas un secret sans l'étiquette 🔒.
- Tirage au hasard : `jdr:jdr-worlds`. Issue incertaine : proposer un dé, Florian lance.
- Désaccord entre deux versions d'un même fait : l'arbitre tranche, puis les deux journaux sont corrigés.

## Clore un tour

Quand Florian le dit :

1. Ajouter à `incarnations/chronique.md` ce que **tout le monde** sait (date, titre, une phrase par fait). Rien d'interne.
2. Lister pour Florian les changements durables à reporter : fiche (`gm-moteur`) ou carte (`azgaars-editer`).
3. Si des frontières ont changé, refaire l'atlas. Si des fiches ont changé : `preparer --remplacer` pour les États touchés ; leurs journaux sont gardés.
4. Annoncer la nouvelle date aux discussions concernées.
