# Demandes types → tâche du SKILL.md

Aiguillage indicatif, à lire en cas de doute sur la tâche à appliquer (la description du skill fait foi pour le déclenchement).

- « Fais-moi le scénario de cette bataille avec tout son déroulement » (page web, cartes) → Tâche 10, `scenario.md` ; positions par `georef.py`.
- « Place ces unités d'après cette carte » → `georef.py` (`georef.md`).
- « Combien de VAB en tout dans l'ORBAT 2023 ? » → Tâche 3, `aggregate.py --kind equipment`.
- « Lis-moi la structure de ce fichier » (JSON fourni) → Tâche 1.
- « Voici une photo de mon ORBAT, fais-en le JSON » → Tâche 2.
- « Crée une compagnie d'infanterie mécanisée à 3 sections » → Tâche 4 : **d'abord** la passe d'identification du matériel, cas litigieux soumis à Florian, **puis** le JSON.
- « C'est quoi le symbole 10031000151211005600 ? » → Tâche 6, `sidc_lookup.py --decode`.
- « Combien de munitions il reste au 2e peloton à 5h du matin ? » → Tâche 5, `aggregate.py --kind supplies --at …`.
- « Raconte-moi ce scénario » / « où est passée la 1 CO ? » → Tâche 5, `timeline.py`.
- « Condense cet ORBAT au peloton » → Tâche 7 ; « compte par escouade plutôt qu'en soldats » → Tâche 7, `--no-condense`.
- « Regroupe ces 12 compagnies en 3 bataillons » → Tâche 8.
- « Applique la visibilité par zoom » / « refais les niveaux de zoom » → Tâche 9.
- « Ce code sert à deux camps, je veux le vrai modèle sur chaque unité » → Tâche 4 étape 6, `add_local_legends.py`.
- « Vérifie que mon ORBAT colle à la source » → Règle 8, `conformite.py`.
- Classeur avec feuille `UNIT INFO`, « ODIN »/« TRADOC »/« JTDS » → `orbat-xlsx`.
- « Où est le bouton pour… » / question sur l'interface du site → `orbat-app`.
