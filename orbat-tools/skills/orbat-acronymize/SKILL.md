---
name: orbat-acronymize
description: "Convertit un ORBAT JSON entier (format orbat-mapper.app) des noms réels de matériel et de personnel vers les codes /acronyme V4 : renomme les catalogues `equipment`/`personnel`, propage dans l'arbre et les timelines, pose les légendes. Déclencher IMPÉRATIVEMENT pour /orbat-acronymize ou un ORBAT JSON dont il faut convertir, renommer ou remplacer les noms de véhicules ou de troupes par leurs acronymes : « convertis cet ORBAT en acronymes v4 », « acronymise ce fichier », « remplace les noms de matériel par leurs codes », « renomme les unités de ce JSON avec le système d'acronymes ». Un code isolé → acronyme ; noms d'unités du fichier → orbat-json."
metadata:
  version: "1.0"
---

# Acronymisation d'un ORBAT existant

Dans un ORBAT JSON (`orbat-mapper.app`, format : `orbat-json/references/format.md`), remplacer les **noms** des catalogues `equipment` (matériel) et `personnel` (troupes) par leur code `/acronyme` V4, et propager partout où ils sont référencés.

Seuls les catalogues et leurs références changent. Les noms d'unités (`Unit.name` / `Unit.shortName`) relèvent d'`orbat-json/references/naming.md`, sauf demande explicite de Florian (y compris les titres enrichis de l'étape 6, désactivés par défaut).

> 🔴 **Aucun code n'entre au lexique sans Florian** (arbitrage du 2026-10-10, aligné sur `orbat-json/references/naming.md` §§ 7.1-7.2). Composer un code à partir d'éléments **déjà attestés** (Type, rôle, suffixes, gabarit, notation numérique documentés) reste permis. Mais **tout code absent de `lexique.json` / `lexique-40k.json` est signalé à Florian** comme tel, et n'est écrit dans un lexique **qu'après sa validation explicite**. Pas d'élément de vocabulaire nouveau, pas de code forgé via `METHODE.md` et appliqué sans validation, pas d'écriture automatique dans le lexique.

## Pipeline

1. **Fichier** : sans chemin donné, demander l'ORBAT JSON à traiter.

2. **Lire les catalogues racine** `equipment` et `personnel` (listes de `{name, description}`, `orbat-json/references/format.md`, section « Enveloppe (racine) ») : ce sont leurs `name` qu'on convertit, pas les noms d'unités. Ne jamais remettre dans le mapping une entrée qui porte déjà un code v4 valide.

3. **Brouillon automatique** :
   ```
   python3 scripts/draft_mapping.py <orbat.json> [-o mapping_brouillon.json] [--40k]
   ```
   Il propose un code pour chaque nom **trouvé dans le lexique** (`lexique.json`, ou `lexique-40k.json` avec `--40k` pour un univers fictif) et range les autres dans `_a_valider` ; il n'invente jamais.

4. **Résoudre `_a_valider`** avec le skill `acronyme` (à invoquer) ; ne jamais deviner sans ces fichiers (coder « à l'oreille » trahit souvent le principe du châssis : une plateforme garde son Type à travers ses variantes).
   - **Matériel réel ou univers fictif** (Warhammer 40,000, Cosmotter…) : chercher dans le lexique **de l'univers de la source** (`acronyme/identification/lexique.json` ou `lexique-40k.json`) et réutiliser le code d'un même matériel ou châssis (cohérence inter-fichiers, règle P5 de `METHODE.md`). Les deux lexiques sont un choix d'organisation, **pas** une différence de sens : un code signifie la même chose partout (règle cardinale n°4 de `acronyme/SKILL.md` ; `VB` = véhicule blindé chenillé dans les deux). Seule la doctrine d'emploi peut faire choisir un Type plutôt qu'un autre (`chassis-types.md`, « VBCI vs VB — rôle combattant vs soutien »).
   - Sinon, le pipeline en 6 étapes de `acronyme/identification/METHODE.md` (châssis → Type via `identification/chassis-types.md`, rôle/armement → suffixes, gabarit, fusions, décisions établies) sert à **proposer** un code d'éléments attestés, jamais à l'adopter seul : il est marqué « hors lexique, à valider » à l'étape 5.
   - **Châssis partagé combat/soutien** (plusieurs dérivés d'un même transport de troupes) : la variante qui combat réellement aux côtés d'une escouade garde le Type de combat complet (`VBCI`/`VBTT`) ; les variantes de soutien non combattantes (sanitaire, dépannage, génie/logistique, artillerie, mortier, AA automoteur) dégradent vers `VB` générique (`chassis-types.md`). Jamais le Type de combat sur une variante de soutien par réflexe de châssis.
   - Personnel : `acronyme/identification/personnel.md` (échelon escouade/équipe/binôme + rôle dominant).
   - Aucun code défendable → garder le nom d'origine et le signaler (`naming.md` § 7.2), plutôt qu'approximer.

5. **Présenter le mapping** `{nom_original: code_v4}` en tableau (nom d'origine → code → source *lexique* / *hors lexique, composé* → justification brève) **avant toute écriture**. Signaler les cas ambigus (plusieurs codes défendables) au lieu de trancher en silence. Florian valide, corrige ou écarte chaque ligne hors lexique.

6. **Appliquer le mapping validé** : l'écrire sans la clé `_a_valider` dans un fichier temporaire, puis
   ```
   python3 scripts/apply_rename_map.py <orbat.json> <mapping.json>
   ```
   Le script **écrase le fichier d'origine par défaut** (voulu) : `--dry-run` aperçu, `--output` copie séparée, `--no-legend` sans légendes, `--titres` titres enrichis (opt-in) ; détail : `--help`. Il renomme les catalogues (ancien nom gardé en tête de `description`), propage aux unités et aux timelines, **fusionne lui-même les codes convergents**, pose les légendes par échelon et valide le résultat (code 1 s'il reste une erreur). Pour le comportement précis (convergence, légendes, `--titres`, idempotence, `ORBAT_TOOLS_ROOT`), lis `references/apply_rename_map.md`.

7. **Lexique — uniquement les codes validés** : proposer à Florian les paires désignation réelle ↔ code **qu'il a explicitement validées** à l'étape 5 et qui manquent ; ne les écrire dans `acronyme/identification/lexique.json` (réel) ou `lexique-40k.json` (fictif) qu'après son accord, pour que les ORBAT suivants réutilisent les mêmes codes (P5). Rien n'est journalisé automatiquement.

8. **Rapport de validation** (affiché à l'étape 6) : 0 erreur attendue. Toute retouche manuelle se revalide avec `python3 ../orbat-json/scripts/validate.py <orbat.json>`.

   > 🔴 **La convergence de codes reste le piège n°1** (deux modèles de camion → `VU-LOG`). `apply_rename_map.py` fusionne lui-même lignes et catalogue ; mais une correction **à la main** après coup peut réintroduire deux lignes du même code, ce que `validate.py` détecte. **Ne jamais livrer une conversion sans rapport de validation à 0 erreur.**

9. **Résumer** : entrées renommées, références propagées, codes hors lexique validés (et ceux en attente ou écartés), ajouts au lexique faits avec son accord, résultat de la validation.

## Points d'attention

- Un `name` de catalogue peut être référencé par de nombreuses unités : le renommage passe toujours par le script, jamais unité par unité à la main.
- Ne jamais renommer une entrée qui porte déjà un code v4 valide : motif simple (séparateurs `-` `/` `.` typiques) et, au besoin, `../acronyme/references/INDEX.md`.
- Convertir aussi les noms d'unités (`Unit.name`, `shortName`) sort du périmètre par défaut (renommage d'échelon, pas de matériel) : renvoyer vers `orbat-json/references/naming.md` (Règle 4 pour les mots d'échelon, § 7.5 et `orbat-json/scripts/short_names.py` pour les `shortName`, § 7.6 pour `name`) et vers `orbat-nommage` pour le vocabulaire réel des échelons.
