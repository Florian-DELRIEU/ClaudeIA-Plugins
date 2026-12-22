---
name: rimworld-profil
description: Décrit un colon RimWorld de Florian par 8 aspects indépendants (niveau, répartition, sommet, potentiel, mental, rendement, corps, disponibilité), mods compris. Déclencher dès que Florian tape /rimworld-profil, donne les compétences d'un colon (niveaux, flammes, traits, santé, prothèses), envoie une capture de sa fiche ou un fichier RimLore, ou demande “ ce colon est bon ? ”, “ classe mes colons ”, “ je recrute lequel ? ”, “ je le garde ? ”, “ comment tu qualifierais X ? ”, “ c'est un spécialiste ou un équilibré ? ”. Déclencher aussi pour créer un colon équilibré, ou pour expliquer, ajuster ou compléter le barème (nouveau trait, implant, gène ou mod). Ne pas utiliser pour l'histoire d'une colonie, qui relève de /rimworld-history.
---

# rimworld-profil : décrire un colon RimWorld

**Version 1.1.0** (22 déc. 2026)

Un colon se décrit par **8 aspects indépendants**, chacun avec son adjectif. Il n'y a **pas de note globale** : Florian l'a supprimée, car un talent énorme y cachait un mental désastreux. Ne pas en recalculer une.

La même grille sert aux nouveaux colons et aux anciens. Les seuils sont des choix assumés, à présenter comme tels.

## Fichiers à consulter

- `references/bareme-etat.md` : points de Mental, Rendement et Corps pour chaque trait, maladie, prothèse, implant et androïde. À lire dès qu'un colon a autre chose que des compétences.
- `references/methode.md` : comment les règles ont été établies, choix de Florian, pistes abandonnées, limites. À lire pour expliquer ou modifier le barème.
- `scripts/profil.py` : fait le calcul. Le lancer plutôt que calculer de tête, surtout pour l'écart-type.

## Déroulement

1. **Relever les données** : les 12 niveaux (Tir, Mêlée, Construction, Minage, Cuisine, Agriculture, Animaux, Artisanat, Art, Médecine, Social, Intellectuel), les flammes, les travaux refusés, les traits, la santé, les implants.
2. **Mettre à 0 toute compétence rendue inutilisable** par une incapacité, même si la fiche affiche un niveau. Exemple : « Actions violentes » met Tir et Mêlée à 0.
3. **S'il manque quelque chose** : sans les 12 niveaux, demander ceux qui manquent. Sans flammes, traits ou santé, traiter le reste et dire ce qui n'est pas évalué.
4. **Chercher les points** dans `references/bareme-etat.md`. Pour un élément absent, utiliser la conversion plus bas et signaler l'estimation.
5. **Lancer le script**, puis présenter le résultat.

```bash
python3 scripts/profil.py --niveaux 12,2,1,2,0,7,9,0,4,7,6,6 --flammes 2,0,0,0,0,1,1,0,0,1,0,0 \
  --mental "Fêtard:10" --incapacites 3
```

- `--flammes` : dans le même ordre que les niveaux, 0 (aucune), 1 (🔥) ou 2 (🔥🔥).
- `--mental`, `--rendement`, `--corps` : `"Nom:points"`, répétables.
- `--incapacites` : nombre de types de travaux refusés.
- `--sans-apprentissage` : pour un androïde de base.

## A. Les compétences

### 1. Niveau : la somme des 12 compétences

| Nom | Somme | Repère |
|---|---|---|
| Bleu | moins de 30 | 6 % des nouveaux colons |
| Novice | 30 à 44 | 44 % |
| Confirmé | 45 à 64 | 46 % |
| Vétéran | 65 à 89 | 3 %, puis courant après 1 à 5 ans |
| Expert | 90 à 119 | après 3 à 10 ans de travail intensif |
| Maître | 120 et plus | environ 10 ans intensifs, ou cas hors norme |

### 2. Répartition : l'écart-type absolu des 12 compétences

Écart-type de population, arrondi au dixième. **Seul l'écart-type compte** : ne pas le diviser par la moyenne, ne pas regarder le top 3 ni le nombre de compétences hautes.

| Nom | Écart-type | Nouveaux colons | Exemple |
|---|---|---|---|
| Homogène | moins de 1,5 | 2 % | 6, 6, 5, 5, 4, 4, 4, 4, 3, 3, 3, 3 |
| Équilibré | 1,5 à 2,4 | 17 % | 9, 8, 6, 5, 5, 4, 3, 3, 2, 2, 2, 1 |
| Orienté | 2,5 à 3,1 | 37 % | 11, 11, 5, 5, 5, 5, 5, 5, 2, 2, 2, 2 |
| Semi-spécialisé | 3,2 à 3,9 | 37 % | 12, 9, 8, 6, 4, 3, 2, 2, 2, 1, 1, 0 |
| Spécialisé | 4 à 4,9 | 6 % | 16, 12, 8, 5, 3, 3, 2, 2, 1, 1, 0, 0 |
| Très spécialisé | 5 à 5,9 | < 1 % | 18, 15, 9, 4, 3, 2, 2, 1, 1, 1, 0, 0 |
| Hyper-spécialisé | 6 à 7,4 | < 1 % | 20, 18, puis dix compétences à 1 |
| Ultra-spécialisé | 7,5 à 10 | aucun | 20, 20, 18, 3, 2, 2, 1, 1, 1, 0, 0, 0 |

### 3. Sommet : la meilleure compétence

| Nom | Niveau | Nouveaux colons |
|---|---|---|
| Débutant | 0 à 4 | 1 % |
| Amateur | 5 à 7 | 10 % |
| Professionnel | 8 à 10 | 38 % |
| Doué | 11 à 13 | 44 % |
| Virtuose | 14 à 16 | 6 % |
| Légendaire | 17 à 20 | 1 % |

### 4. Potentiel : les flammes

1 point par 🔥, 3 par 🔥🔥. **Ignorer les compétences déjà à 15 ou plus** : elles n'ont presque plus de marge.

| Nom | Points | Nouveaux colons |
|---|---|---|
| Figé | 0 à 2 | 3 % |
| Limité | 3 à 5 | 23 % |
| Normal | 6 à 9 | 63 % |
| Prometteur | 10 et plus | 11 % |

Un colon qui n'apprend pas (androïde de base) est toujours Figé.

## B. Les bonus et malus

Trois totaux séparés, jamais additionnés entre eux :

| Points | 5. Mental | 6. Rendement | 7. Corps |
|---|---|---|---|
| −15 ou moins | Explosif | Très lent | Infirme |
| −14 à −5 | Fragile | Lent | Diminué |
| −4 à +4 | Stable | Normal | Sain |
| +5 à +14 | Serein | Efficace | Résistant |
| +15 et plus | Imperturbable | Infatigable | Surhumain |

- **Mental** : humeur, crises, addictions, comportements dangereux.
- **Rendement** : vitesse de travail et manipulation (usage des mains).
- **Corps** : déplacement, douleur, résistance aux blessures.

**8. Disponibilité** : nombre de types de travaux refusés. Complet (0), Restreint (1), Contraint (2), Bloqué (3 et plus).

**Conversion pour un élément absent du barème :**
- **Mental** : 1 point par point d'humeur, ou par 1 % de seuil de crise (un seuil qui **monte** est un malus)
- **Rendement** : 1 point par 2,5 % de vitesse de travail ou de manipulation
- **Corps** : 1 point par 5 % de déplacement

Un même élément peut compter dans plusieurs aspects, chacun pour son effet propre.

**Marques à ajouter :** 🔧 réparable (soin ou prothèse), 🚩 alerte (pyromane, volatil, démence, forte toxicomanie, noyau d'IA non entretenu).

Ne pas compter deux fois un bonus de compétence donné par un trait : il est déjà dans les niveaux affichés.

## Présenter le résultat

Réponse courte, en français. Pour un seul colon :

> **Nikita : Confirmée, Semi-spécialisée, Douée, potentiel Normal · Sereine, rendement Normal, Saine, Bloquée**
> - **Chiffres :** somme 56, écart-type 3,6, meilleure compétence Tir 12
> - **Points forts :** Tir 12 🔥🔥, Animaux 9 🔥
> - **À surveiller :** refuse le ménage, l'artisanat et la cuisine
> - **Verdict :** garder ou non, et à quel poste

Accorder les adjectifs avec le genre du colon. Pour plusieurs colons : un tableau, une ligne par colon, puis les compétences que personne ne couvre.

## Interpréter

- **Croiser Niveau et Répartition.** L'écart-type dit à quel point les compétences sont contrastées, pas combien de métiers le colon possède. Hyper-spécialisé + Maître = fort presque partout, avec des trous. Hyper-spécialisé + Novice = un ou deux métiers, rien d'autre.
- **Croiser Répartition et Sommet.** Le Sommet dit si le meilleur métier est vraiment excellent.
- **Un seul sommet plafonne** : 20 et onze zéros donnent 5,5, donc Très spécialisé.
- **Les anciens montent dans l'échelle de Répartition**, car ils progressent surtout dans leur métier. C'est voulu.
- **Le Mental vient des traits et de la santé, pas de l'historique.** Si des crises passées sont connues, les signaler à côté.
- **Regarder les manques de la colonie** avant de conseiller de refuser un colon.

## Créer un colon équilibré

- Somme entre **40 (faible) et 60 (fort)**
- Écart-type entre **1,5 et 2,4**, donc des forces vers 8 ou 9 plutôt que 11
- Environ la moitié des compétences vers 5, le reste plus bas pour compenser
- Une incapacité au maximum

Exemple à 50 : 9, 8, 6, 5, 5, 4, 3, 3, 2, 2, 2, 1. Vérifier avec le script.

## Faire évoluer le barème

Pour ajouter un mod, suivre `references/methode.md`, puis proposer la ligne à Florian avant de l'ajouter. Toute mise à jour augmente la version du skill et celle du plugin.
