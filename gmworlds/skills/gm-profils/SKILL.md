---
name: gm-profils
description: "Choisit, empile et crée les profils d'époque ou d'univers du moteur gmworlds (cartes Azgaar's Fantasy Map Generator, FMG), sans modifier la carte : antiquité, moyen âge, âge moderne, ère industrielle, guerres mondiales, contemporain, espace, genre fantasy, univers warhammer-40k ; régimes, lois, groupes d'intérêt, strates, secteurs, recrutement et échelles en données, sans code. Écrit moteur/profil.json (profil résolu) ou une extension propre au monde dans moteur/extensions/. Déclencher pour /gm-profils (ex gmworlds-profils), « quel profil pour cette carte ? », « liste les époques », « empile ère industrielle et fantasy », « ajoute une loi ou un régime à mon monde », « crée un profil steampunk », « profil Warhammer 40K », « régimes possibles ». Lancer ou actualiser toute une génération → gm-moteur ; décider le régime d'un État → gm-politique ; packs d'événements par époque → jdr:jdr-worlds."
---

# gmworlds — profils d'époque et d'univers

Un profil est un fichier de **données** (`profils/<type>/<id>/profil.json` + `profil.md` pour le ton et les conseils) : régimes, lois, groupes d'intérêt, strates, secteurs, recrutement, échelles, vocabulaire, technologie. Aucun catalogue dans le code (D17). Format et règles d'empilement : `references/format-moteur.md`, §7 et §10.

Outils : `scripts/gmw_profil.py` (Python ≥ 3.10), lancé depuis le dossier du skill.

## 1. Choisir

```
python3 scripts/gmw_profil.py --lister
```

1. **Demande de Florian** : elle gagne.
2. Sinon **déduction annoncée** en une ligne, d'après la carte (année et ère FMG, noms, cultures) et les notes du monde s'il en parle : ex. « Aganland : ère industrielle (armées en régiments, économie calculée, aucune mention de vapeur ou d'électricité contraire) ».
3. Sinon **une question** avec deux ou trois profils plausibles.

Un genre s'empile sur une époque (`ere-industrielle genres/fantasy`), un univers remplace l'époque (`warhammer-40k`). Lire le `profil.md` de chaque profil de la pile.

## 2. Résoudre (écrit `moteur/profil.json`)

```
python3 scripts/gmw_profil.py --resoudre ere-industrielle [genres/fantasy] --moteur "<dossier>/moteur"
```

En génération complète, `gmw_moteur.py preparer … --profil …` (skill `gm-moteur`) fait cette étape. Changer de profil sur un monde déjà généré = une actualisation : la Structure qui ne colle plus devient des propositions.

## 3. Étendre un monde (sans toucher au plugin)

Fichier `moteur/extensions/<nom>.json`, même format qu'un profil (`"format": "gmworlds-profil/1.0"`, `"type": "monde"`), appliqué après le profil résolu :

```json
{"format": "gmworlds-profil/1.0", "id": "aganland-lois", "type": "monde", "nom": "Lois d'Aganland",
 "lois": [{"domaine": "presse", "libelle": "Presse", "options": [{"id": "presse-des-guildes", "nom": "Presse des guildes"}]}],
 "regimes": [{"id": "serenissime", "nom": "Sérénissime république", "legislatifs": [{"id": "grand-conseil", "nom": "Grand Conseil"}]}],
 "retirer": ["regimes:theocratie"]}
```

- Ajouter : un élément de même `id` remplace l'ancien ; les options d'une loi de même domaine s'ajoutent.
- Retirer : `"id"`, `"regimes:id"`, `"lois.<domaine>:id"`.
- Clés en plus : `regles` (surcharge de `regles.json`), `domaines` (ajout ou retrait d'un domaine), `couches` (couche d'une nouvelle section).
- Contrôle : `python3 scripts/gmw_profil.py --resoudre <pile> --moteur "<moteur>"` doit passer, puis `gmw_verifier.py "<moteur>"` (une valeur inconnue n'est qu'un avertissement V11).

## 4. Créer un profil livré avec le plugin

Seulement à la demande de Florian (sinon : extension du monde). Dossier `commun/profils/<type>/<id>/` du dépôt, `herite` d'un profil existant, `profil.md` avec ton, clichés à éviter et **sources** pour un univers sous licence (ex. Lexicanum via `warhammer40k-lore` pour 40K). Puis `gmw_profil.py --verifier` et `construire.py`. Un `id` publié ne change jamais : le marquer `"obsolete": true`.
