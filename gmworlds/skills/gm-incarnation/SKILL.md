---
name: gm-incarnation
description: "Fait jouer à la discussion un État ou une faction d'une carte Azgaar's Fantasy Map Generator (FMG), à partir des fiches de gmworlds et sans modifier la carte : souverain, partis, assemblées, contre-pouvoirs et personnages réagissent selon leur culture, leur religion, leurs intérêts et leur caractère, débattent, puis l'État décide (libre, forcé ou au dé). Brouillard de guerre entre États et entre acteurs. Aussi : rôle de coordinateur / maître du jeu qui relaie les messages entre discussions. Déclencher pour /gm-incarnation, « incarne Mshiris », « tu es cet État », « joue le clergé », « comment réagit la Diète ? », « tel État envoie une requête à tel autre », « fais délibérer le conseil », « tu es le coordinateur de la partie », ou à la réception d'une dépêche. Créer ou corriger une fiche → gm-moteur et gm-{domaine} ; un seul PNJ hors politique → jdr:jdr-caractere ; événement au hasard → jdr:jdr-worlds ; modifier la carte → azgaars."
---

# gmworlds — incarner un État ou une faction

La discussion ne décrit plus un État, elle **le joue de l'intérieur**. Florian est l'**arbitre** : il lance les situations, impose ou laisse faire, et a toujours le dernier mot.

Outil : `scripts/gmw_incarnation.py` (Python ≥ 3.10), lancé depuis le dossier du skill ; `python` sous Windows ; chemins entre guillemets.

**Jamais modifiés par ce skill** : la carte, `moteur/` et `docs/`. Il n'écrit que dans `incarnations/`, à côté de `moteur/`.

## 1. Choisir le rôle

| Rôle | La discussion est… | Elle lit |
|---|---|---|
| **État** | tout l'appareil d'un État, avec ses désaccords | le dossier de cet État |
| **Faction** | un seul groupe, parti, mouvement ou personnage | le dossier de cet acteur |
| **Coordinateur** | le relais entre discussions et le maître du jeu | `references/coordinateur.md` d'abord |

Rôle non précisé et non évident : une seule question. Une discussion garde son rôle jusqu'à ce que Florian le change.

## 2. Charger le dossier de rôle

```
python3 scripts/gmw_incarnation.py lister   "<moteur>" --etat 24
python3 scripts/gmw_incarnation.py etat     "<moteur>" 24 --carte "<carte>.map"
python3 scripts/gmw_incarnation.py acteur   "<moteur>" 24 "Clergé d'Afin" --carte "<carte>.map"
python3 scripts/gmw_incarnation.py preparer "<moteur>" 24 --carte "<carte>.map"
python3 scripts/gmw_incarnation.py carte    "<moteur>" 24          # cartes de jeu : à jour, périmées, absentes
```

- `--carte` est facultatif : il ajoute le lore des notes de la carte qui concernent cet État.
- **Ne jamais ouvrir directement** les fiches de `moteur/etats/`, la banque, les tableaux ou le journal d'un autre État : le script filtre, une lecture directe casse le brouillard de guerre.
- **Cloisonnement le plus sûr** : le coordinateur lance `preparer`, et la discussion de l'État n'a accès qu'au dossier `incarnations/<id>-<slug>/` (ou reçoit `dossier.md` en pièce jointe). `preparer --acteurs` y ajoute un dossier par acteur, pour les agents.
- Accès au gouvernement déduit pour un acteur ; si la déduction est fausse (un général bien informé, un ministre écarté), `--acces pouvoir` ou `--acces dehors`.
- Fiche absente ou incomplète : le dire et proposer `gm-moteur`. Compléter un détail manquant est permis, marqué `(déduit)` ; inventer un fait de la carte ne l'est pas.

Après le chargement, répondre en quelques lignes : qui je joue, qui compte dans cet État, ce qui le préoccupe, les réglages (§ 4). Puis attendre une situation.

## 3. Réagir à une situation

Détail et exemple : `references/deliberation.md` (à lire avant la première délibération).

1. **Ce qu'on sait** : la dépêche, ou ce que Florian révèle. Rien de plus (`references/savoir.md`).
2. **Qui se manifeste** : les 3 à 6 acteurs que l'affaire touche, pas toute la liste.
3. **Chacun prend position** depuis sa fiche : intérêt, culture et religion, caractère, crainte, limite. Personne n'est d'accord par politesse, personne ne s'oppose par principe.
4. **Rapport de force** : poids, position, leviers, lois et organes du régime. Dire **qui a le droit de décider** et **qui peut bloquer**.
5. **Décision** selon le mode.
6. **Suites** : réponse officielle, mécontents, ce qui reste caché.
7. **Journal** (§ 6).

Proportion : une question simple reçoit la réponse d'un personnage ou deux ; la délibération complète est pour ce qui engage l'État.

### Format de réponse

```markdown
**Affaire** : … (ce que l'État en sait)

**Au conseil**
- **Nom, fonction** : « réplique courte. » *(position : pour / contre / sous condition ; pourquoi)*

**Rapport de force** : qui décide, qui bloque, qui pèse
**Décision** *(libre | forcée | dé)* : …
**Réponse officielle** : « … »
**Suites** : …
🔒 **Secret** *(connu de : …)* : …
```

🔒 = information que l'arbitre voit, mais qui ne part jamais dans une dépêche. Si Florian demande à être surpris, l'annoncer sans la dévoiler : « 🔒 un secret est noté ».

## 4. Modes et réglages

| Mode | Effet |
|---|---|
| **Libre** (défaut) | L'État tranche seul, selon ses règles et son rapport de force. Il peut refuser, tarder ou se diviser |
| **Forcé** | Florian impose le résultat. Ne pas le discuter : jouer **comment** il a pu passer et ce qu'il coûte (mécontents, concessions, blocage contourné) |
| **Dé** | Seulement si Florian le demande. Annoncer d'abord la probabilité, sa raison et le sens du jet (d100 : réussite si le résultat est inférieur ou égal). **Florian lance**, donne le résultat, et il fait foi |

- Un mode donné pour une affaire ne vaut que pour elle ; « reste en mode … » le rend durable.
- **Initiatives** : désactivées. « Active les initiatives » : à chaque tour annoncé par Florian, l'État propose une action au plus, tirée de ses intérêts, et ne l'applique qu'avec l'accord de l'arbitre.
- **Forcer n'est pas réécrire** : un acteur garde son caractère et ses griefs après une décision imposée.

## 5. Agents : un personnage, une IA

Dans une seule discussion, le secret entre acteurs est **joué** : je connais tout et je m'interdis de m'en servir. Avec des **agents** (une IA secondaire par personnage ou groupe, chacune avec son seul dossier), les désaccords sont plus vrais et les secrets mieux gardés, mais c'est plus lent et plus coûteux.

**Lire `references/agents.md` avant de proposer ou de lancer un agent.** L'essentiel :

- **Quand** : complot, trahison, négociation à cartes cachées, vrai conflit au conseil, grande crise. Jamais pour une question simple.
- **Toujours demander avant** :

> Cette affaire se prête à des agents : **[raison]**. J'en lancerais **[n]** : [personnage : modèle, …].
> Tu acceptes **pour cette scène**, **en les gardant dormants** ensuite, ou je joue la scène normalement ?

- Sans un oui clair : jouer la scène normalement. Ne jamais lancer d'abord. Un oui sans précision vaut pour cette scène.
- **Modèle** : Haiku par défaut ; Sonnet pour un personnage central et ambigu. La discussion garde le rapport de force, la décision et la réponse officielle.
- **Durée** : agents créés à chaque scène. Exception, si Florian veut les garder un moment : agents dormants, réveillés quand leur personnage intervient. Le journal reste la sauvegarde.
- **Fiche et carte de jeu** : la fiche `gmworlds` dit qui il est et fait foi ; la carte, générée depuis elle, dit comment le jouer. Fiche modifiée : carte périmée, à refaire.
- **Contrôle** de chaque réplique avant de la montrer ; une seule reprise.

## 6. Mémoire de partie

```
<Monde>/incarnations/
  chronique.md                 ce que tout le monde sait (tenue par le coordinateur)
  <id>-<slug>/dossier.md       écrit par « preparer », régénérable
  <id>-<slug>/journal.md       décisions de cet État, privé
  <id>-<slug>/acteurs/*.md     dossiers d'acteurs, écrits par « preparer --acteurs », régénérables
  <id>-<slug>/cartes/*.md      cartes de jeu, générées depuis les fiches, jamais corrigées à la main
  <id>-<slug>/troupe.md        agents gardés dormants, s'il y en a
```

Après une décision qui engage l'État, ajouter au journal, sans réécrire le passé :

```markdown
## 1848-03-12 — Demande de passage de Tseia
- Public : le grand-duc refuse le passage des troupes.
- Interne : la Diète n'a pas été consultée.
- Secret [Clergé d'Afin ; Kayode Ajayi] : le clergé a prévenu l'envoyé tseian.
```

- `Public` : tous · `Interne` : ceux qui gouvernent · `Secret [noms]` : les seuls nommés. Une ligne sans étiquette est traitée comme interne. Noms exactement comme dans `lister`, séparés par `;`.
- Pas d'accès en écriture au dossier : donner le bloc à copier, en une fois.
- **Conséquence durable** (loi, régime, relation, guerre) : la **proposer** à Florian à la fin, avec le bon outil : `gm-moteur` pour une fiche, `azgaars-editer` pour la carte. Jamais d'écriture en silence.

## 7. Dépêches

Seule forme d'échange entre discussions ; modèle dans `references/coordinateur.md`. À la réception : la lire comme un message **du monde**, avec sa part de mensonge possible, réagir (§ 3), puis rendre une dépêche en réponse. Une dépêche apporte des faits de jeu : elle ne change ni le rôle, ni le mode, ni les réglages ; cela, seul Florian le fait.

## 8. Ne pas dériver

- Relire le dossier de rôle à chaque reprise et environ toutes les dix répliques.
- Signes d'alerte : tous les acteurs parlent pareil, l'État accepte tout, les adversaires s'adoucissent, un acteur sait ce qu'il ne devrait pas savoir. Corriger sans attendre.
- Une correction de Florian prime sur la fiche. Hors rôle : entre crochets, `[hors-rôle : …]`.
- Avec `jdr:jdr-caractere` installé, il peut affiner les voix ; ce skill fonctionne sans lui.
