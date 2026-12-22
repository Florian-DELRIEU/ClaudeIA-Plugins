# Comment ces règles ont été établies

Travail fait avec Florian le 22 déc. 2026, en cinq étapes. Distinguer toujours ce qui vient d'une source et ce qui est un choix.

## Sommaire
1. Point de départ : les paliers du jeu
2. Les 6 profils
3. L'apport de Prepare Carefully
4. L'État
5. Les mods
6. Ce qui est solide, ce qui l'est moins
7. Ajouter un mod

## 1. Les paliers du jeu

Repères du wiki RimWorld :
- Cuisine : 6 pour les repas raffinés, 8 pour les somptueux, 9 pour le risque d'intoxication minimal.
- Construction : plus aucun échec à 8.
- À partir de 10, les compétences se dégradent avec le temps.
- Apprentissage : 35 % sans flamme, 100 % avec 🔥, 150 % avec 🔥🔥.

D'où le seuil de **8 pour un point fort**. Un joueur Steam donne le même repère : environ 8 est bon, plus de 10 excellent.

## 2. Les 6 profils

**Demande de Florian :** juger les compétences dans leur ensemble, avec 5 ou 6 adjectifs, dont le spécialiste (1 ou 2 stats fortes, le reste faible), l'équilibré et l'incompétent.

**Avis de la communauté (Steam) :**
- Les polyvalents sont préférés en début de partie, les spécialistes une fois la colonie stable.
- Un joueur préfère trois niveaux 9 à un seul 15.
- Beaucoup placent les passions avant le niveau de départ : d'où un critère « potentiel » séparé.

**Calibrage par simulation :** 100 000 colons générés avec les formules de tirage du jeu (code décompilé d'une ancienne version). Les passés des colons étaient approximés. Résultats : moyenne d'environ 3,8, meilleure compétence médiane à 10.

| Profil | Fréquence simulée |
|---|---|
| Élite | < 0,1 % |
| Polyvalent | 6 % |
| Spécialiste | 32 % |
| Compétent | 39 % |
| Ordinaire | 12 % |
| Incompétent | 12 % |

**Correction faite en testant :** un colon à 5 partout sortait « Incompétent ». La règle du Polyvalent n'exige donc plus de points forts.

## 3. L'apport de Prepare Carefully

Florian a demandé d'utiliser son système de points comme second avis. Dans le code du mod (août 2025), un colon coûte sa valeur marchande + 300 + ses passions (20 points par 🔥, 60 par 🔥🔥, un peu plus au-delà de 8).

La valeur marchande part de 1750, multipliée selon la **moyenne** des compétences : 20 % à 0, 100 % à 5,5, 300 % à 20.

**Déductions :**
- Un niveau vaut environ 21 points, donc 🔥 ≈ 1 niveau et 🔥🔥 ≈ 3 niveaux. C'est l'origine du barème du potentiel (la 🔥🔥 valait 2 au départ).
- Le score « niveaux + passions » suit de près les points du mod : points ≈ 650 + 21 × score.
- Le mod ne voit que la moyenne : un spécialiste et un ordinaire à 40 niveaux coûtent tous deux 1498. Il **complète** donc les profils, sans les remplacer.

Fréquences simulées du score sur 50 000 colons, sans l'État : moins de 40, 11 % ; 40-49, 30 % ; 50-59, 33 % ; 60-74, 21 % ; 75 et plus, 4 %.

## 4. L'État

**Remarque de Florian :** la santé, le mental et les bioniques étaient mal pris en compte.

**Vérification :** le mod compte un peu la santé et certains traits (pyromane : −20 % de valeur), mais surestime les bioniques, dont il ajoute le prix (1030 par bras). Un incompétent avec deux bras bioniques y dépasse un colon Élite.

**Choix :** compter l'**effet en jeu**, pas le prix.
- 2,5 % de travail ou de manipulation = 1 point
- 5 % de déplacement = 1 point
- 1 point d'humeur ou 1 % de seuil de crise = 1 point

Le mental pèse lourd exprès : des joueurs jugent qu'on peut gérer un travail lent, mais pas une crise mentale.

**Exemples :** volatil (seuil +15 %) = −15 ; deux bras bioniques (manipulation +25 %) = +10 ; mal de dos (déplacement −30 %, manipulation −10 %) = −6 − 4 = −10.

Les traits de comportement (pyromane, drogues, douillet...) ne se convertissent pas : leurs points sont estimés.

## 5. Les mods

Fichiers lus sur l'ordinateur de Florian, en lecture seule : liste active (`ModsConfig.xml`), puis définitions de Vanilla Traits Expanded, Psychology Resurrected, Insanity, EPOE Forked, Vanilla Genetics Expanded et Android.

- **Effet chiffré** : conversion directe.
- **Trait VTE sans effet chiffré** : environ la moitié de la note que l'auteur donne dans `TraitValue.xml` (prévu pour un autre mod).
- **Désaccord entre description et fichier** : suivre le fichier. Exemple : *prodigy* annonce moins de crises, mais son seuil augmente de 20 %.
- **Désaccord avec l'auteur** : *prodigy* (+30 chez lui), *insomniac* (+20) et *perfectionist* (+10) sont notés en négatif d'après leurs effets.
- **Plafond de +30** ajouté pour que les implants n'écrasent pas les compétences.

## 6. Ce qui est solide, ce qui l'est moins

| Fiabilité | Éléments |
|---|---|
| Bonne | paliers du wiki, formule de Prepare Carefully, effets lus dans les fichiers |
| Moyenne | valeur marchande (section du wiki signalée à réécrire), avis de joueurs (surtout Steam) |
| Faible | points marqués `*`, fréquences simulées, effet réel des mods en version 1.7 (non testé en jeu) |

Non obtenus : le sujet du forum Ludeon sur la notation des colons et des fils Reddit.

## 7. Ajouter un mod

1. Vérifier qu'il est actif dans `ModsConfig.xml` (dossier `Config` de RimWorld).
2. Trouver son dossier Workshop (`294100/<numéro>`) grâce au `packageId` de `About/About.xml`.
3. Lire le dossier de la version du jeu : `TraitDefs`, `HediffDefs` (santé et implants), `GeneDefs`, `ThoughtDefs` (humeur).
4. Convertir : `WorkSpeedGlobal`, `Manipulation`, `Moving`, `MentalBreakThreshold`, `baseMoodEffect`, `partEfficiency`. Un bras compte pour moitié dans la manipulation. La conscience agit sur la manipulation et le déplacement, ce dernier restant plafonné à 100 % de conscience.
5. Marquer `*` ce qui est estimé, et montrer la ligne à Florian avant de l'ajouter.
