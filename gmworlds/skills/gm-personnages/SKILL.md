---
name: gm-personnages
description: "Décide les personnages qui comptent dans un État d'une carte Azgaar's Fantasy Map Generator (FMG) pour le moteur gmworlds, sans modifier la carte : souverain, chef du gouvernement de fait et figures des groupes d'intérêt, avec fiche au format de jdr:jdr-caractere (caractère, niveau 1 à 5, fonction, défend, veut, craint, limite, voix, fermeté 1 à 3) dans moteur/banque/personnages.md, et liste des fiches liées dans la section personnages de moteur/etats/{id}-{slug}.json. Déclencher pour /gm-personnages (ex gmworlds-personnages), « dirigeants de tel État », « qui gouverne ? », « crée les fiches des dirigeants », « personnages de la fiche », domaine personnages de gmworlds. Faire parler ou jouer un personnage → jdr:jdr-caractere ; PNJ de passage à improviser → jdr:jdr-generateur ; sauvegarde de campagne → jdr:jdr-memoire."
---

# gmworlds — personnages d'un État

Domaine `personnages` (ordre 80) : section `personnages` (Structure, banque) et fiches dans `moteur/banque/personnages.md`. Dépend de la banque, du régime, du souverain, du gouvernement et de la scène.

Outils : `scripts/` (Python ≥ 3.10), lancés depuis le dossier du skill ; `python` sous Windows. Lire d'abord `references/jugement.md`.

## Entrées

La fiche de l'État (politique : souverain, gouvernement, législatif ; scène : groupes, porteurs, positions ; partis : chefs et plateformes ; mouvements : chefs, soutien, radicalisme ; militaire ; diplomatie), culture dominante (pour les noms), `profil.md` (ton), et `moteur/banque/personnages.md` s'il existe.

## Méthode

1. **Banque existante** : si une fiche du personnage existe déjà dans `banque/personnages.md`, elle **fait foi** : la citer telle quelle, ne pas la réécrire ; un changement va dans `moteur/propositions.md`.
2. **Qui** : 2 à 4 personnages par État : le souverain (nom de la section politique), qui gouverne de fait s'il est différent, et une figure pour le groupe d'opposition ou montant le plus lourd (ou le chef de l'armée si l'État est en guerre) ; si la fiche a des partis ou des mouvements, reprendre tel quel le nom du `chef` d'un parti ou d'un mouvement majeur plutôt qu'en inventer un autre. Petit État : 2 suffisent.
3. **Fiche** (format de `jdr:jdr-caractere`) :
   - **Caractère** : 2 traits, **dont un défaut** qui se voit ; « Réel » seulement s'il diffère.
   - **Niveau** 1 à 5 = pouvoir **réel**, pas le titre (souverain dominé par son ministre → 4 ; ministre qui décide tout → 4 ou 5 ; souverain d'un protectorat → 2 ou 3).
   - **Fonction**, **Défend** (ce qu'il affiche), **Veut**, **Craint**, **Limite** (ce qu'il ne fera jamais), **Voix** (registre, un tic), **Fermeté** 1 à 3.
   - Chaque fiche rattachée à un fait : la guerre, la dette, une minorité, un protecteur, un groupe de la scène.
   - Noms dans la langue de la culture dominante, cohérents avec ceux déjà écrits (souverain de la section politique).
4. **Écrire la banque** (création) : `moteur/banque/personnages.md`, une section `## <État>` par État, une sous-section `### <Nom> — <fonction>` par personnage, champs en liste à puces. Ne jamais effacer la section d'un autre État. En-tête du fichier (s'il est créé) : titre, une ligne « Format : fiche du skill jdr:jdr-caractere ; valeurs initiales du moteur gmworlds, à corriger ».
5. **Section de la fiche** : seulement la liste des noms et rôles (`fiches`), identiques aux titres de la banque.
6. **Liens** entre personnages : notés dans la fiche du personnage (« Veut », « Craint ») ; si `moteur/banque/liens-dirigeants.csv` existe (banque copiée de `docs/`), elle fait foi : la lire, ne pas la réécrire ; un lien à changer va dans `moteur/propositions.md` (voir `references/banque.md`).

### Modèle de fiche (banque)

```markdown
### Nom — Fonction
- **Caractère** : trait, défaut
- **Niveau** : 4 · **Fonction** : …
- **Défend** : … · **Veut** : … · **Craint** : … · **Limite** : …
- **Voix** : … · **Fermeté** : 2
```

## Sortie (domaine `personnages`)

```json
{"personnages": {"fiches": [{"nom": "…", "role": "Souverain"}, {"nom": "…", "role": "Chef du gouvernement"}]}}
```

```
python3 scripts/gmw_section.py "<moteur>" <ETAT> personnages --entree decision.json
```

Provenance : `banque` dès que `banque/personnages.md` existe (les fiches y vivent) ; en création, ajouter `meta.note` « valeurs initiales du moteur ».
