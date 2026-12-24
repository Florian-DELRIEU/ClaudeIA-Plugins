# Jets de dés demandés à Florian

Le skill ne lance rien. Quand le sort d'un événement ou d'une décision d'État est incertain, **Claude demande à Florian de lancer un dé physique**, attend le résultat, puis tranche. Ces jets s'ajoutent au tirage de mots de `/jdr-oracle` : le tirage dit *ce dont il est question*, le jet dit *si cela arrive, si l'État agit, comment cela tourne*.

## Autoriser ou interdire les jets

Les jets sont **actifs par défaut**. Florian peut les interdire en le précisant explicitement (`/jets(off)`, « pas de jets », « décide toi-même »), et les réactiver avec `/jets(on)`. L'état dure toute la conversation, jusqu'à nouvel ordre.

- **Jets interdits** : ne jamais demander de dé. Claude tranche lui-même chaque incertitude (occurrence, décision d'État, issue, intensité) en s'appuyant sur le cadre du tirage, les mots et la cohérence avec la carte, comme avant ce mécanisme. Ne pas redemander l'autorisation, ne pas rappeler que l'option existe.
- **Un seul jet refusé** (« pour celui-là, décide ») : Claude tranche ce cas, les autres jets restent demandés.

## Quand demander un jet

| Situation | Question posée au dé |
|---|---|
| **Occurrence** | Cet événement tiré a-t-il lieu ce tour ? |
| **Décision d'État** | Cet État choisit-il d'agir (guerre, traité, réforme, répression…) ou non ? |
| **Issue d'une action en cours** | Siège, négociation, expédition, réforme engagée : réussite ou échec ? |
| **Intensité** | L'événement confirmé est-il léger, moyen, grave ? |

Ne pas demander de jet quand le résultat est évident ou imposé par la carte, la chronique ou le cadre du tirage (gravité, catégorie). Un jet sert à trancher une vraie incertitude. Plafond conseillé : 3 à 5 jets par tour de monde ; au-delà, regrouper ou décider.

## Dé par défaut et variantes

- **1d100 par défaut**, sauf si un autre dé est plus naturel :
  - d6 ou d10 pour une issue à peu d'étapes (intensité en trois niveaux, pile ou face pondéré) ;
  - d20 si Florian le préfère pour un test rapide ;
  - 2d10 ou 1d100 pour une grande finesse de probabilité.
- Jamais plus d'un dé à la fois, sauf demande de Florian.

## Fixer la probabilité

Claude **estime lui-même** la probabilité d'après le contexte (puissance et stabilité de l'État, tension, carte, chronique, ton de l'époque), et l'annonce avec **une courte raison hors fiction** :

```
[Jet 1d100 — Rothamia déclare-t-elle la guerre à Norkego ? Probabilité estimée : 35 %
(armée mobilisée mais trésor vide, voisin allié à une grande puissance). Réussite si 35 ou moins.]
```

Règles :
- Annoncer **toujours** : le dé, la question, le seuil, le sens de la réussite, la raison en une ligne.
- Probabilités hors des bornes 5 % à 95 % : réserver aux cas quasi certains ou quasi impossibles (et alors, souvent, pas de jet).
- Ne pas gonfler la probabilité de l'option « spectaculaire » par réflexe. Une guerre générale n'est pas plus probable parce qu'elle est dramatique.
- Un 1d100 tombe sur 1 à 100 (00 = 100).

## Jets à plusieurs issues

Pour l'intensité ou une issue graduée, donner une petite table :

```
[Jet 1d100 — Ampleur de la disette en Norkego]
01–50 : locale (une province) · 51–85 : régionale · 86–100 : nationale
```

Avec une marge, on peut distinguer **réussite critique / simple / échec / échec grave** (par exemple ≤ 10 % du seuil : critique ; ≥ 95 sur un d100 : échec grave).

## Demander et recevoir le jet

1. Annoncer le jet (format ci-dessus), puis **s'arrêter** et attendre la réponse de Florian.
2. Plusieurs jets indépendants du même tour peuvent être demandés **en une seule fois** (liste numérotée), pour limiter les allers-retours. Si un jet dépend du précédent, les demander l'un après l'autre.
3. Florian répond avec le(s) résultat(s). Claude ne conteste ni ne relance : le résultat est intouchable, comme le cadre du tirage.
4. Claude interprète le résultat dans la fiction et poursuit (détail de l'événement, suite, suggestions pour la carte).

Si Florian ne donne pas de résultat (« tire pour moi »), Claude le signale et peut proposer un tirage simulé, **annoncé comme tel**.

## Secret

Par défaut, Florian connaît la question et le seuil du jet (il doit le lancer). La raison de la probabilité reste courte et n'expose pas les ingrédients du tirage de mots. Avec `/tirage(cacher)`, ne pas détailler la raison au-delà d'une ligne.

## Consignation

Noter dans la chronique du tour : la question, le dé, le seuil, le résultat. Cela permet de relire plus tard pourquoi un État a agi ou non.
