---
name: orbat-historique
description: "Organisation militaire historique réelle (ordres de bataille, organigrammes, effectifs), de 1800 à aujourd'hui, toutes nations (France, Prusse/Allemagne, Royaume-Uni, Russie/URSS, États-Unis…). Comment était organisée une division d'infanterie, de cavalerie ou d'artillerie ou tout échelon (groupe d'armées, armée, corps, brigade, régiment, bataillon, compagnie, section, escouade) selon époque et nation : armée X en [année], échelons entre compagnie et division en 1914, comparer divisions allemande et soviétique en 1943, corps napoléonien, toute question d'histoire militaire organisationnelle. Libellé, numérotation, décodage, nom d'échelon étranger → orbat-nommage ; fichier ORBAT → orbat-json."
metadata:
  version: "1.0"
---

# ORBAT Historique — guide d'organisation militaire réelle

Aider Florian à comprendre et à imaginer ou reconstituer l'organisation des armées réelles, depuis ~1800, pour toutes les nations. **C'est un guide de compréhension, pas une base de données figée** : les tableaux d'effectifs (TO&E, ordres de bataille) ont toujours varié selon la date exacte, la nation, l'arme, le théâtre, et même l'unité (pied de paix ou de guerre, unité d'élite ou de ligne…). Donner des fourchettes et des structures *typiques*, pas des chiffres gravés dans le marbre.

## Principe : repères + recherche web

- `references/` donne des repères généraux (effectifs et commandants typiques par échelon, grandes périodes, sources) : un **point de départ rapide** et un garde-fou sur les ordres de grandeur.
- Pour toute question un tant soit peu précise (nation + époque + échelon, composition exacte, unité historique nommée, dates de réforme…), **chercher sur le web plutôt que répondre de mémoire** : ces détails sont denses et très spécifiques, la mémoire seule s'y trompe facilement. Types de sources fiables et pistes de recherche par sujet : `references/sources.md`.
- Croiser idéalement 2 sources, au moins pour les chiffres précis (effectifs, dates, nombre de bataillons ou de régiments). Si elles se contredisent (fréquent), le signaler à Florian plutôt que trancher arbitrairement.
- Le **vocabulaire des échelons** (équivalents FR / US / UK / DE / RU, variantes par arme, faux amis) n'est pas tenu ici : la table de référence unique, qui fait foi, est `orbat-nommage/references/nations.md` § 1.

## Méthode de travail

1. **Cadrer la question** : nation, période (idéalement une année ou une fourchette précise : l'organisation change vite, parfois d'une année sur l'autre en guerre), échelon(s), arme (infanterie, cavalerie, artillerie, génie, train, services…). Si c'est ambigu et que ça change beaucoup la réponse, poser une question courte plutôt que deviner (« pied de paix ou pied de guerre ? », « France impériale ou Troisième République ? »).
2. **Repère rapide** : `references/echelons.md` situe l'échelon dans la hiérarchie générale (qui commande, ordre de grandeur), à ajuster selon l'époque et la nation. Pour le nom dans la langue d'origine et ses variantes par arme (escadron, batterie, *Abteilung*, *Schwadron*, *divizion*…), lire `orbat-nommage/references/nations.md` § 1. Pour situer la période (guerres napoléoniennes, réformes du XIXᵉ, 1914-1918, mécanisation, 1939-1945 par nation, Guerre froide OTAN / Pacte de Varsovie, brigade interarmes contemporaine), lire `references/epoques.md` avant de creuser.
3. **Recherche ciblée** : une ou plusieurs recherches web précises (nation + année + échelon + arme, ex. « division d'infanterie française 1914 composition régiments ») ; préférer les sources spécialisées ou primaires (`references/sources.md`) aux résumés vagues.
4. **Restituer en guide lisible**, pas en JSON ni en tableau opaque sauf demande de Florian. Pour chaque échelon traité :
   - le nom (langue d'origine + traduction si utile, d'après la table d'`orbat-nommage`) ;
   - le grade du commandant typique ;
   - l'effectif approximatif (en précisant que c'est une fourchette) ;
   - sa composition en unités subordonnées (combien, de quel échelon) ;
   - 1-2 lignes de contexte ou de nuance (évolutions, exceptions, variantes nationales) si pertinent.
5. **Citer les sources lues, avec leur URL** : chaque donnée précise (effectif, date, composition) renvoie à une source effectivement consultée. Pas d'URL inventée ou reconstituée de mémoire.
6. **Paragraphe de concordance** : finir par un court paragraphe sur l'accord ou la divergence des sources (date, pied de paix ou de guerre, effectifs théoriques ou réels…), celle retenue et pourquoi.
7. **Assumer l'incertitude** : dire quand une donnée est une approximation, varie selon la source ou n'a pas pu être vérifiée ; préférer « environ », « typiquement », « selon les sources » à des chiffres présentés comme définitifs.

**Si la recherche web est indisponible** (non chargée, refusée, erreurs répétées) : le dire en tête de réponse, répondre à partir de `references/` et des connaissances générales en marquant explicitement la réponse **« non vérifié »**, et proposer de relancer la vérification plus tard. Ne jamais présenter une réponse de mémoire comme sourcée.

## Enchaînements

- Question de **libellé** plutôt que de structure (nom ou numérotation d'une unité, décodage de `3./IR 9`, `B/1-5 IN`, `501e RCC`, nom d'un échelon dans une autre langue, nomenclature « à la manière de » une armée) : passer la main à `orbat-nommage`. Ce skill donne la structure et les effectifs, `orbat-nommage` les noms.
- **Fichier ORBAT JSON** réimportable dans orbat-mapper.app à partir d'une organisation reconstituée ici : passer la main à `orbat-json` (Tâche 4, écrire ou générer un ORBAT) en lui fournissant la structure et les échelons déterminés ici.
