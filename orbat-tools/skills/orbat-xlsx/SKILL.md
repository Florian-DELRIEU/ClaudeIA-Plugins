---
name: orbat-xlsx
description: "Lit, analyse, crée, édite, valide et convertit en JSON orbat-mapper.app les ORBAT en tableur xlsx ODIN / JTDS (TRADOC G2) : classeur avec feuille `UNIT INFO` et feuilles template (pas le XML JTDS OBSV4.2). Pour /orbat-xlsx, un `.xlsx` avec `UNIT INFO`, « ODIN », « TRADOC », « JTDS », un « ORBAT en tableur ODIN », compter le matériel ou le personnel d'une unité : « lis ce classeur ODIN », « combien de BMP 2 dans la 171 IFV BDE ? », « convertis cet ORBAT ODIN pour orbat-mapper ». Export XLSX du site (sans `UNIT INFO`) → orbat-app ; ORBAT JSON → orbat-json."
metadata:
  version: "1.0"
---

# ORBAT xlsx ODIN — lecture, écriture, édition, conversion (format ODIN/JTDS)

Un `.json` avec `type: "ORBAT-mapper"` relève d'`orbat-json`, pas de ce skill.
Origine du skill (scission d'`orbat_maker`) : `references/xlsx_format.md` § 9.

**L'export XLSX du site orbat-mapper.app n'est pas un classeur ODIN/JTDS** (pas de
feuille `UNIT INFO`) : ce skill ne le lit pas — `xlsx_orbat.py load` lève alors
`ValueError`. Pour ce cas, demander à Florian l'export JSON du site et passer à
`orbat-json` (questions sur les exports du site : `orbat-app`).

## Avant tout : connaître le format

**Lire `references/xlsx_format.md` avant de toucher au fichier.** Tout passe par
`scripts/xlsx_orbat.py` — ne jamais parser le classeur à la main.

> `UNIT INFO` = l'ossature (1 ligne par unité ; `T` = composition prise dans la
> feuille template nommée, `U` = conteneur dont les enfants sont d'autres lignes
> de `UNIT INFO`). Les feuilles template décrivent la composition avec 5 types de
> lignes : `U` unité, `E` plateforme, `W` remorqué, `M` emport, `P` personnel
> (rôle `C` équipage / `P` passager).

## Outils fournis (`scripts/`)

- **`xlsx_orbat.py`** — `read`, `tree`, `agg`, `validate`, `tojson`. En bibliothèque :
  `load`, `expand`, `save`, `add_unit`, `remove_unit`, `TemplateBuilder`, `validate`,
  `to_mapper_json`.
- **`validate.py`** — raccourci vers le validateur unique
  `orbat-json/scripts/validate.py`, pour revalider un JSON retouché après `tojson`
  (qui se valide déjà tout seul).
- `orbat_lib.py` / `new_orbat.py` ne sont pas copiés ici : `xlsx_orbat.py` les importe
  du skill `orbat-json` du même plugin (variable `ORBAT_TOOLS_ROOT` si le plugin a été
  déplacé).
- **Limite connue :** le XML JTDS (`OBSV4.2`) n'est **pas** lu. Si Florian fournit le
  XML, le dire et demander l'xlsx.

### Deux pièges à erreurs silencieuses (détail : `xlsx_format.md` § 4)

1. **Les noms d'unités ne sont pas uniques dans une feuille.** Résolution
   **séquentielle** : un nom désigne la définition `U` la plus récente. Indexer par
   nom fusionne les homonymes et sur-compte le matériel sans erreur. `xlsx_orbat.py`
   le gère — raison de plus de ne pas parser à la main.
2. **`ECHELON` et l'échelon du code 2525C divergent volontairement.** Ne jamais
   « corriger » l'un d'après l'autre ; `ECHELON` fait autorité.

### Lire / analyser

```bash
python3 scripts/xlsx_orbat.py read     F.xlsx            # compteurs après expansion
python3 scripts/xlsx_orbat.py tree     F.xlsx --depth 3
python3 scripts/xlsx_orbat.py agg      F.xlsx --unit "171 IFV BDE" --what equipment
```

### Créer / éditer

> 🔴 **Tout acronyme vient de `orbat-tools:acronyme`** (nom d'unité, échelon, code de
> matériel). Règle complète : `../orbat-json/SKILL.md`, § « Source unique des
> acronymes » ; code inexistant : `../orbat-json/references/naming.md` Règle 7 § 7.2.

`new_workbook()`, `add_unit()`, `remove_unit(cascade=True)` pour l'ossature ;
`TemplateBuilder` pour une feuille template (numérotation séquentielle des IDs,
partagée entre `E`/`W`/`M`/`P`). **Toujours finir par `validate`** (0 problème
attendu) puis `save`.

> 🔴 **Contrôle de conformité à la source avant livraison — obligatoire.** `validate`
> ne contrôle que la structure du classeur, jamais les chiffres. Dès qu'un travail est
> réputé terminé, confronter le classeur à la source : totaux (`xlsx_orbat.py read` /
> `agg`), effectifs et matériel des unités feuilles, complétude structurelle, échelons.
> **Corriger d'office** les écarts trouvés, rejouer le contrôle, puis livrer avec
> `present_files` **accompagné du rapport en 3 blocs** — ✅ vérifié / ⚠️ corrigé /
> 🔴 non résolu (procédure complète : `../orbat-json/references/naming.md` Règle 8).
> Un silence sur un point non vérifié vaut affirmation de conformité : tout ce qui n'a
> pas pu être contrôlé va dans le bloc 🔴.

### Convertir vers orbat-mapper

```bash
python3 scripts/xlsx_orbat.py tojson F.xlsx OUT.json --side "NOM"
# valide le JSON produit dans la foulée (0 erreur attendue, code de sortie 1 sinon)
```

- Le camp reçoit l'identité **majoritaire des unités converties** (hostile pour un
  ORBAT OPFOR) sauf `--identity` explicite.
- Les entrées de catalogue commencent par la classe ODIN, qui est la désignation
  réelle (`BMP 2 IFV — classe d'entité ODIN…`, Règle 5) : `add_legends.py` marche
  directement sur le résultat. Une entité sans classe est signalée par `validate` et
  convertie en `(classe vide)`.
- Conversion **lossy par construction** (rôle équipage/passager et liens
  porteur → remorque perdus ; UIC, unit class, 2525C, échelon ODIN partent en
  `description`) : `xlsx_format.md` § 7.
- `tojson` **liste les function ID 2525C non mappés** (entité générique `000000`) :
  les signaler à Florian plutôt que de les passer sous silence, et compléter
  `FUNCTION_MAP` s'il donne le code. Couverture, chars (`UCA---` → `120500`) et cas
  douteux : `xlsx_format.md` § 7.

Une fois la conversion faite et validée, tout travail sur le JSON résultant
(agrégation, restructuration, timeline, légendes…) relève d'`orbat-json`.
