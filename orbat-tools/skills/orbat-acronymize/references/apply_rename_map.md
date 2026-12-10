# `apply_rename_map.py` : ce que fait le script (étape 6)

À lire pour un cas de convergence, une question sur les légendes ou les titres, ou un script copié hors du plugin. Commande et options : `SKILL.md`, étape 6.

## a. Renommage et propagation

Renomme les entrées de catalogue (en conservant l'ancien nom en tête de leur `description`, `orbat-json/references/naming.md` Règle 5) et propage le renommage à toutes les références de l'arbre : `equipment[].name` / `personnel[].name` **et** les `update`/`diff` des timelines `state[]`.

**Convergence gérée** : si plusieurs noms d'origine partent vers le même code (deux camions → `VU-LOG`), le script fusionne lui-même : une entrée de catalogue (`"Camion A / Camion B"`), une ligne par unité à quantité cumulée, timelines réexprimées en deltas pour que les quantités restent exactes à toute date. Il affiche la liste des codes fusionnés.

## b. Légendes

Annote la `description` de chaque échelon avec la légende canonique (`**CODE : Désignation réelle**`, Équipement / Personnel séparés, module `orbat-json/scripts/legends.py`) des codes présents dans son sous-arbre. Un échelon ne cite que les désignations **réellement présentes** chez lui : un groupe qui n'a que des VAB affiche `**VBTT : VAB**`, même si `VBTT` couvre aussi des VBL ailleurs. La phrase de contexte déjà présente dans la `description` est conservée. `--no-legend` : pas de légendes.

## c. Titres enrichis — seulement avec `--titres`

Opt-in, sur demande de Florian ; désactivés par défaut depuis le 2026-10-10, cohérent avec `orbat-json/references/naming.md` § 7.6 qui réserve `name` au libellé lisible de l'unité. Si un échelon ne porte, EN PROPRE, qu'un seul type de véhicule (`equipment`, jamais `personnel`), son `name` est complété avec le nom réel du véhicule, ex. `"Escadron"` → `"Escadron de VAB"`. Sans effet sur un échelon mixte ou purement organisationnel. `--no-titles` reste accepté, sans effet.

## d. Validation

Valide le résultat (mêmes contrôles que `orbat-json/scripts/validate.py`) et affiche le rapport ; code de sortie 1 s'il reste une erreur.

## Autres comportements

- **Idempotent** : relancer le script sur un fichier déjà traité ne duplique ni les légendes ni les suffixes de titre.
- Il importe les modules partagés du skill `orbat-json` (même plugin), localisés automatiquement ; `ORBAT_TOOLS_ROOT` = racine du plugin s'il a été copié ailleurs.
- **Écrase le fichier d'origine par défaut** (comportement voulu) : `--dry-run` pour un aperçu, `--output` pour une copie séparée. Détail : `--help`.
