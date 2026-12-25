---
name: gm-moteur
description: "Orchestre le moteur gmworlds sur une carte Azgaar's Fantasy Map Generator (FMG), sans modifier la carte : crée, reprend après coupure, actualise (carte changée) ou recalcule (correction de Florian) le dossier moteur/ placé à côté de la carte, État par État et domaine par domaine, puis vérifie, archive la génération précédente, tient index.json, propositions.md, la banque (relations, attitudes) et les tableaux CSV. Déclencher pour /gm-moteur (ex gmworlds-moteur), « génère le moteur d'Aganland », « décris tous les États », « reprends la génération », « la carte a changé, actualise », « j'ai corrigé le régime de Mshiris, recalcule », « propositions en attente », « accepte la proposition 3 », « relations entre Lisa et Huban », « tableaux de puissance ». Un seul domaine d'un État → skill gm-{domaine} ; choisir ou créer un profil → gm-profils ; écrire les notes HTML dans la carte → Azgaars ; tirer des événements → jdr:jdr-worlds."
---

# gmworlds — orchestrer une génération du moteur

Le moteur lit la carte (jamais modifiée) et écrit `moteur/` à côté d'elle. Ce skill enchaîne les domaines ; chaque domaine se décide avec la méthode de son skill (`gm-politique`, `-economie`, `-societe`, `-culture`, `-militaire`, `-diplomatie`, `-partis`, `-personnages`, `-synthese`) et de `references/jugement.md`.

Outils : `scripts/` (Python ≥ 3.10, bibliothèque standard), lancés depuis le dossier du skill ; `python` sous Windows ; chemins entre guillemets. Contrat des fichiers : `references/format-moteur.md`.

## 1. Préparer (choisit le mode)

```
python3 scripts/gmw_moteur.py preparer "<carte>.map" --profil <id> [<id>…]
```

- **Profil** : obligatoire en création. Demande de Florian ; sinon déduction évidente annoncée en une ligne ; sinon une question (skill `gm-profils`).
- Le script décide seul du mode :
  - pas de `index.json` → **création** : tous les États × tous les domaines à faire ;
  - carte inchangée (empreinte) et génération terminée → **aucun changement** : rien n'est écrit, le dire à Florian ;
  - carte inchangée, génération inachevée → **reprise** : continuer la liste ;
  - carte changée → **actualisation** : génération archivée dans `archives/<n>-<date>/`, chiffres de la carte recalculés dans toutes les fiches (finances, forces, statuts diplomatiques, puissance, parts), domaines à revoir listés pour les États touchés (diplomatie, scène, synthèse), avec des **indices** (nouvelle guerre, vassalité, forme…).
- `--etats 5 16 24` limite à quelques États (essai).
- **Ligne « Version : … »** : des fiches ont été créées par une version du plugin qui ignorait une source (avant la 0.29.0 : les notes de la carte). Une actualisation ne les corrige pas, la Structure étant gardée. Le dire à Florian et proposer de recréer ; **ne jamais le lancer seul**.
- `--recreer` (accord de Florian) : nouvelle création, tous les domaines. Les anciennes fiches sont archivées, puis retirées de `etats/` ; `corrections.json` et la banque restent. Les personnages déjà dans `banque/personnages.md` font toujours foi : demander à Florian s'il veut aussi les refaire. Un État n'a plus de fiche jusqu'à l'écriture de sa première section : ne pas le jouer pendant ce temps. Essayer d'abord sur un ou deux États avec `--etats`.

## 2. Boucle de travail (État par État)

```
python3 scripts/gmw_moteur.py suivant "<moteur>"      # « 24 economie » ou « rien : lancer terminer »
python3 scripts/gmw_moteur.py etat "<moteur>"         # avancement, reste à faire, indices, propositions
```

1. Prendre le travail donné par `suivant` ; lire le `SKILL.md` du domaine (une fois par session) et ses entrées.
2. Décider, écrire la décision dans un fichier hors de `moteur/`, puis `gmw_section.py "<moteur>" <ETAT> <domaine> --entree decision.json`.
3. Le script retire le travail de `index.json` (`autres.aFaire`) : une coupure se reprend avec `suivant`. **Écrire après chaque domaine**, jamais en fin de lot.
4. Recommencer jusqu'à « rien ». Les personnages s'ajoutent à `banque/personnages.md` (section `## <État>`).

Volume : 23 États × 10 domaines ≈ 230 écritures. Textes courts ; ne pas relire les fiches déjà faites sauf pour la cohérence entre domaines d'un même État.

## 3. Actualisation et recalcul : inertie

- **Conjoncture** (finances, forces, diplomatie, synthèse) : recalculée librement ; décider relation et attitude des nouveaux statuts (guerre…), revoir climat, atouts et fragilités.
- **Dynamique** (scène, partis, mouvements) : tendances libres ; poids de la scène : glissement de 5 points au plus par groupe (`regles.json` → `inertie`), aucun groupe ajouté ni retiré ; partis : ni parti ajouté ou retiré ni changement du mode des partis ; mouvements : ni ajouté ni retiré, soutien de 5 points au plus et radicalisme d'un palier au plus. Au-delà, le changement va dans `propositions.md` et la section est gardée.
- **Structure** (identité, politique, société, économie, culture, militaire, personnages) : **ne change jamais seule**. Si les indices le justifient (guerre → presse ; vassalité → régime), soumettre la décision avec `gmw_section.py` comme d'habitude : l'écart est écrit dans `propositions.md` (une entrée par champ ou par loi, raison = `meta.note` de la section) et la fiche reste inchangée.
- Propositions : `gmw_moteur.py propositions "<moteur>"` ; Florian décide ; `accepter N` en fait une correction, `refuser N` la classe. Puis :

```
python3 scripts/gmw_moteur.py recalculer "<moteur>"   # applique corrections.json, archive, liste les domaines dépendants
```

  et reprendre la boucle (§ 2). Les corrections de Florian gagnent toujours.

## 4. Terminer

```
python3 scripts/gmw_moteur.py terminer "<moteur>" --carte "<carte>.map"
```

Refuse si des travaux restent (code 3). Sinon : tous les CSV générés dans `tableaux/` (`puissance.csv`, `finances.csv`, `relations.csv`, `attitudes.csv`, et `partis.csv`, `mouvements.csv` si les fiches ont ces sections), `README.md`, vérification complète (V01 à V27), `index.json` final (`verification`, `autres.termine`). **0 erreur exigée** ; corriger puis relancer sinon.

## 5. Banque et tableaux

- **Bascule de la banque** : tout se lit depuis `moteur/banque/`, avec repli sur `docs/` (voir `references/banque.md`) ; qui fait quoi entre gmworlds, Azgaars et `jdr:jdr-worlds` : `references/frontieres.md`.
- **Banque `docs/`** : recopiée **automatiquement** dans `moteur/banque/` à chaque `preparer` si elle existe à côté de la carte (copie seulement ; un fichier déjà présent et différent n'est jamais écrasé : avertissement, `moteur/banque/` fait foi). Sans `docs/`, la banque est générée par le moteur. À la main : `python3 scripts/gmw_migrer_docs.py "<docs>" "<moteur>"` (`--remplacer` garde l'ancienne version). Elle fait alors foi.
- Relations et liens : `python3 scripts/gmw_relations.py --map "<carte>.map" Lisa Huban` (ou `--moteur`, `Tseia --tous`, `--historique`, `--format json`) ; lit `moteur/banque/` (matrice absente : `moteur/tableaux/`), sinon `docs/`.
- **Tableaux** : tous les CSV générés sont dans `tableaux/` (finances, puissance, relations, attitudes, partis, mouvements) et **suivent les fiches automatiquement** (régénérés après chaque `gmw_section.py`, `preparer`, `recalculer`, `terminer`, `gmw_faits.py`). Après une retouche manuelle d'une fiche : `python3 scripts/gmw_tableaux.py "<moteur>"`. V15 signale tout CSV obsolète. CSV `;`, UTF-8 avec BOM, virgule décimale (Excel en français). Fichier ouvert dans Excel : le fermer et relancer.
- **`solde`** (finances) = revenu net d'une période type, pas une réserve : négatif = déficit, faible ≠ ruine (`references/jugement.md`).

## 6. Comparer à une carte de référence (tests)

```
python3 scripts/gmw_comparer.py "<carte de référence>.map" "<moteur>" --rapport comparaison.md
```

Met les fiches côte à côte avec les notes d'État déjà écrites de la carte (critère M1) : richesse par rubrique, mots, chiffres de la carte, cohérence interne. Pour un tel test, les fiches comparées s'écrivent sans lire les notes (D10) ; en usage normal elles se lisent (`references/jugement.md`, §3). Le rapport ne va jamais dans `moteur/`.

## 7. Compte rendu à Florian

Mode, génération, nombre de fiches, erreurs et avertissements, propositions en attente, fichiers à relire. Jamais les fiches entières dans le chat.
