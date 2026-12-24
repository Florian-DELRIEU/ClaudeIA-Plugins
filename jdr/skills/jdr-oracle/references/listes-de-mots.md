# Listes de mots de l'oracle

À lire pour trouver une liste, écrire une liste de la campagne ou vérifier des listes. Les plafonds de mots par événement sont dans le `SKILL.md` (section « Listes de mots »).

| Liste | Emplacement |
|---|---|
| Générique (neutre, 200 mots par nature) | `jdr-oracle/assets/mots/generique.txt` |
| Genres, univers, thèmes | `jdr-univers/mots/` |
| Fiches d'époque du monde (type `monde`) | `jdr-worlds/epoques/<id>/mots.txt` |
| Listes de la campagne | fichiers `mots-*.txt` dans le projet Claude, chargés automatiquement |

Format d'une liste du projet :

```
#! nom: Ruche de Vaelor
#! type: theme            generique | genre | epoque | univers | theme
#! poids: 1
#! domaines: groupe, lieu (facultatif : restreint la liste à ces domaines)
[concret]
mot
[dynamique]
mot
[abstrait]
mot
```

Pour vérifier une liste : `python3 jdr-oracle/scripts/tirage.py verifier <listes…>`.
