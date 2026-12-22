---
name: rimworld-profil
description: Classe et note les colons RimWorld de Florian selon 4 critères (profil, potentiel, état, valeur réelle), mods compris. Déclencher dès que Florian tape /rimworld-profil, donne les compétences d'un colon (niveaux, flammes, traits, santé, prothèses) ou envoie une capture de sa fiche, ou demande “ ce colon est bon ? ”, “ classe mes colons ”, “ je recrute lequel ? ”, “ je le garde ? ”, “ c'est un spécialiste ou un polyvalent ? ”, “ combien vaut ce colon ? ”. Déclencher aussi pour expliquer, ajuster ou compléter le barème (nouveau trait, implant, gène ou mod). Ne pas utiliser pour l'histoire d'une colonie, qui relève de /rimworld-history.
---

# rimworld-profil : classer un colon RimWorld

**Version 1.0.0** (22 déc. 2026)

Un colon se décrit par **4 critères** : profil, potentiel, état, valeur réelle. Le jeu n'a aucun classement officiel : les seuils sont un choix assumé, à présenter comme tel.

## Fichiers à consulter

- `references/bareme-etat.md` : points de chaque trait, maladie, prothèse, implant et androïde (jeu de base et mods de Florian). À lire dès qu'un colon a autre chose que des compétences.
- `references/methode.md` : comment les règles ont été établies, sources, limites. À lire pour expliquer, contester ou modifier le barème.
- `scripts/profil.py` : fait le calcul. Le lancer plutôt que compter de tête.

## Déroulement

1. **Relever les données** : les 12 niveaux (Tir, Mêlée, Construction, Minage, Cuisine, Plantes, Animaux, Artisanat, Art, Médecine, Social, Intellectuel), les flammes, les incapacités, les traits, la santé, les implants. Une incapacité compte 0.
2. **S'il manque quelque chose** : sans les 12 niveaux, le profil n'est pas calculable, donc demander ceux qui manquent. Sans flammes, traits ou santé, calculer le reste et dire ce qui n'est pas compté.
3. **Chercher les points d'état** dans `references/bareme-etat.md`. Pour un élément absent, appliquer la conversion ci-dessous et signaler que c'est une estimation.
4. **Lancer le script**, puis présenter le résultat au format prévu plus bas.

```bash
python3 scripts/profil.py --niveaux 14,11,4,3,2,2,2,1,1,0,0,0 --simple 1 --double 2 \
  --etat "Volatil:-15" --etat "Mal de dos:-10"
```

`--simple` = nombre de 🔥, `--double` = nombre de 🔥🔥, `--sans-apprentissage` pour un androïde de base.

## 1. Profil

Mesures : **moyenne** des 12 niveaux, **points forts** (8 ou plus), **points faibles** (3 ou moins). Lire de haut en bas et garder le premier profil qui correspond.

| Profil | Critères |
|---|---|
| 🟣 Élite | Moyenne ≥ 8 et au moins 3 compétences à 12+ |
| 🔵 Polyvalent | Moyenne ≥ 5 et 4 points faibles maximum |
| 🎯 Spécialiste | Une compétence à 10+, 2 points forts maximum, au moins 6 points faibles |
| 🟢 Compétent | Au moins 2 points forts, ou une compétence à 10+ |
| 🟠 Ordinaire | Moyenne ≥ 3 |
| 🔴 Incompétent | Tout le reste |

## 2. Potentiel

1 point par 🔥, 3 par 🔥🔥.

- 🌱 **Prometteur** : 10 ou plus
- ➖ **Normal** : 5 à 9
- 🪨 **Limité** : 0 à 4, et toujours pour un colon qui n'apprend pas (0 point)

## 3. État

Somme des points de `references/bareme-etat.md`, **plafonnée à +30** pour que les implants n'écrasent pas les compétences.

| Total | Verdict |
|---|---|
| −15 ou moins | 🔴 Handicapé |
| −14 à −5 | 🟠 Fragile |
| −4 à +4 | ⚪ Neutre |
| +5 à +14 | 🟢 Avantagé |
| +15 ou plus | 🔵 Remarquable |

**Conversion pour un élément absent du barème** (trait, gène, implant) :
- 1 point par 2,5 % de vitesse de travail ou de manipulation (usage des mains)
- 1 point par 5 % de déplacement
- 1 point par point d'humeur, ou par 1 % de seuil de crise mentale (un seuil qui **monte** est un malus)

**Marques à ajouter à côté :**
- 🔧 **Réparable** : le malus peut être soigné ou remplacé.
- 🚩 **Alerte** : cas grave (pyromane, volatil, démence, noyau d'IA non entretenu), même si le total est bon.

Ne pas compter deux fois : un bonus de compétence donné par un trait est déjà dans les niveaux affichés.

## 4. Valeur réelle

**Total des 12 niveaux + points de potentiel + État**

| Score | Valeur |
|---|---|
| Moins de 40 | ⭐ Faible |
| 40-49 | ⭐⭐ Modeste |
| 50-59 | ⭐⭐⭐ Correcte |
| 60-74 | ⭐⭐⭐⭐ Forte |
| 75 et plus | ⭐⭐⭐⭐⭐ Exceptionnelle |

## Présenter le résultat

Réponse courte, en français. Pour un seul colon :

> **Nom : 🎯 Spécialiste · ➖ Normal · 🔴 Handicapé · ⭐ Faible (22)**
> - **Calcul :** 40 (niveaux) + 7 (potentiel) − 25 (état)
> - **Points forts :** Médecine 14, Tir 11
> - **À surveiller :** volatil 🚩, mal de dos 🔧
> - **Verdict :** garder ou non, et à quel poste

Pour plusieurs colons : un tableau, une ligne par colon, suivi de la légende des icônes utilisées et des compétences que personne ne couvre.

## Interpréter

- **Le profil passe avant la note.** Il dit quel poste donner ; la valeur réelle départage surtout deux colons du même profil.
- **La note sous-estime les spécialistes.** Un 14 en médecine peut être vital si personne d'autre ne soigne. Regarder les manques de la colonie avant de conseiller de refuser quelqu'un.
- **Les seuils visent des colons à l'arrivée.** Après plusieurs années de jeu, les scores montent : le dire si la colonie est avancée.
- **Le niveau 8 en gros = bon, 10+ = excellent.** Au-delà de 10, les compétences se dégradent sans pratique.

## Faire évoluer le barème

Pour ajouter un mod, lire ses fichiers (méthode dans `references/methode.md`), convertir les effets, puis proposer la ligne à Florian avant de l'ajouter. Toute mise à jour du skill augmente son numéro de version.
