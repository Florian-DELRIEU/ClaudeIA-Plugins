# Comment ces règles ont été établies

Travail fait avec Florian le 22 déc. 2026. Distinguer toujours ce qui vient d'une source, ce que Florian a décidé et ce qui est estimé.

## Sommaire
1. Première version (1.0.0) : 6 profils et une note
2. Pourquoi 8 aspects
3. Données de calibrage
4. La Répartition : le chemin vers l'écart-type absolu
5. Les autres aspects
6. Les bonus et malus
7. Fiabilité
8. Ajouter un mod

## 1. Première version (1.0.0) : 6 profils et une note

Le jeu n'a aucun classement officiel des colons. Repères retenus :
- **Wiki** : cuisine sûre à 9, construction sans échec à 8, dégradation des compétences à partir de 10 ; apprentissage à 35 % sans flamme, 100 % avec 🔥, 150 % avec 🔥🔥.
- **Joueurs (Steam)** : environ 8 est bon, plus de 10 excellent ; les passions comptent souvent plus que le niveau de départ.
- **Prepare Carefully** (code d'août 2025) : 20 points par 🔥, 60 par 🔥🔥, environ 21 points par niveau. D'où 🔥 = 1 et 🔥🔥 = 3. Ce mod ne voit que la moyenne des compétences.

Cette version donnait 6 profils (Élite, Polyvalent, Spécialiste, Compétent, Ordinaire, Incompétent) et une valeur en étoiles.

## 2. Pourquoi 8 aspects

- **Niveau et forme étaient mélangés.** Remarque de Florian : un équilibré et un spécialiste peuvent avoir la même somme.
- **La note globale trompait.** Megumi Holloway (somme 149) obtenait 5 étoiles malgré un état mental désastreux et 6 crises en 11 jours. Chaque aspect est donc jugé seul, et la note a été supprimée avec l'accord de Florian.
- **Une seule grille pour tous.** Les nouveaux colons et les anciens doivent se lire de la même façon.

## 3. Données de calibrage

- **414 personnages adultes réels**, tirés de deux sauvegardes de Florian (jeu 1.7, avec ses mods) : colons, factions, visiteurs. Megumi en est exclue. Somme médiane 44, maximum 77.
- **Vieillissement simulé** sur 1, 3, 5 et 10 ans, en rythme modéré ou intensif, avec l'expérience, les passions et la dégradation du wiki. Florian n'avait pas de vieille partie. Simulation simplifiée, sans doute optimiste pour les meilleures compétences.

Somme médiane simulée : 55 après 1 an modéré, 74 après 5 ans, 83 après 10 ans ; en intensif, 93 après 3 ans et 124 après 10 ans.

## 4. La Répartition : le chemin vers l'écart-type absolu

| Piste | Pourquoi elle a été abandonnée |
|---|---|
| Part des 3 meilleures compétences | Ignore les 9 autres (objection de Florian) |
| Écart-type ÷ moyenne | Donne la même valeur à 0-1-2 et à 0-10-20 (objection de Florian) |
| Écart-type + nombre de compétences hautes | Florian ne veut que l'écart-type |

**Règle retenue, décidée par Florian :** l'écart-type absolu seul. Un colon entre 0 et 2 et un colon entre 18 et 20 ont la même valeur (0,8). Un colon aux compétences hautes a plus de chances d'avoir un écart-type élevé, ce qui correspond à sa spécialisation.

Le maximum possible est 10 (six compétences à 20, six à 0). L'échelle va jusque-là, avec 8 noms, pour que les Hyper-spécialisés restent rares.

**Conséquences acceptées :** Megumi (6,9) est Hyper-spécialisée malgré 8 compétences à 15 ou plus ; une seule compétence à 20 plafonne à 5,5.

## 5. Les autres aspects

- **Niveau** : le seuil de Maître était à 76, trop bas face à Megumi. Il passe à 120, soit une moyenne de 10.
- **Sommet** : séparé de la Répartition, pour savoir si le meilleur métier est vraiment excellent.
- **Potentiel** : une flamme sur une compétence déjà à 15 ou plus ne compte pas, car il reste peu de marge.
- **Incapacités** : la compétence compte 0, et leur nombre donne la Disponibilité.

## 6. Les bonus et malus

Florian trouvait la santé, le mental et les bioniques mal pris en compte. On compte l'**effet en jeu**, pas le prix de l'objet. L'ancien total « État » est séparé en trois (Mental, Rendement, Corps), pour qu'un bras bionique ne compense pas une dépression. Le plafond de +30 a disparu, devenu inutile.

**Sources des points :**
- **Effet chiffré** (wiki ou fichier de mod) : conversion directe.
- **Trait VTE sans effet chiffré** : environ la moitié de la note que l'auteur donne dans `TraitValue.xml`.
- **Description et fichier en désaccord** : suivre le fichier. Exemple : *prodigy* annonce moins de crises, mais son seuil augmente de 20 %.

Exemple de séparation : le mal de dos (déplacement −30 %, manipulation −10 %) donne Corps −6 et Rendement −4.

## 7. Fiabilité

| Fiabilité | Éléments |
|---|---|
| Bonne | effets lus dans les fichiers des mods, fréquences des nouveaux colons |
| Moyenne | paliers du wiki, avis de joueurs (surtout Steam) |
| Faible | points marqués `*`, repères de durée des anciens (simulation), effets non testés en jeu |

## 8. Ajouter un mod

1. Vérifier qu'il est actif dans `ModsConfig.xml` (dossier `Config` de RimWorld).
2. Trouver son dossier Workshop (`294100/<numéro>`) grâce au `packageId` de `About/About.xml`.
3. Lire le dossier de la version du jeu : `TraitDefs`, `HediffDefs` (santé et implants), `GeneDefs`, `ThoughtDefs` (humeur).
4. Convertir : `MentalBreakThreshold` et `baseMoodEffect` vers Mental ; `WorkSpeedGlobal`, `Manipulation` et `partEfficiency` d'un bras vers Rendement ; `Moving`, `MoveSpeed` et `IncomingDamageFactor` vers Corps. Un bras compte pour moitié dans la manipulation. La conscience agit sur la manipulation et le déplacement, ce dernier restant plafonné à 100 % de conscience.
5. Marquer `*` ce qui est estimé, et montrer la ligne à Florian avant de l'ajouter.
