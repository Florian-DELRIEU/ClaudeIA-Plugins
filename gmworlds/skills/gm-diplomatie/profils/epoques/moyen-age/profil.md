# Profil — Moyen Âge

Type : époque · hérite de `socle` · inspiration : Crusader Kings. Source de départ : pack `jdr:jdr-worlds` `epoques/moyen-age/pack.md` (ton et clichés repris, listes écrites pour le moteur).

## Ton
Une société d'ordres, de serments et de lignages : le pouvoir se partage entre le roi, les grands vassaux, l'Église et les villes. Rien n'est centralisé, tout se négocie ; les grandes affaires se règlent par des mariages et des morts.

## Conseils de jugement
- Un grand État a des vassaux puissants : la loi « pouvoir des vassaux » rarement centralisée.
- Villes nombreuses et commerce : chartes de franchise, bourgeoisie et guildes pèsent.
- La religion d'État est la règle ; le pluralisme demande une raison (frontière religieuse, conquête récente).

## Clichés à éviter
- Le chevalier uniformément noble, ou uniformément brute
- L'Église uniformément corrompue, ou uniformément sage
- Un Moyen Âge de boue et de bûchers seulement : il y a des foires, des universités, des chartes
- Le roi tout-puissant qui commande à toutes les provinces

## Contenu (gmworlds 0.11.0)
10 régimes, 14 organes législatifs décrits (`legislatifs` : nature, composition, désignation, rôle dans les lois), 7 domaines de lois propres à l'époque (plus ceux du socle), 13 groupes d'intérêt, un `glossaire` ; nombre de groupes d'une scène ajusté de -1 (`regles.richesse`).

## Partis et mouvements (gmworlds 0.12.0)
Factions de cour seulement ; 7 types de mouvements (barons, parti du roi, communes, jacquerie, réforme religieuse, Église, prétendant). Chaque régime dit ses modes de partis possibles (`regimes[].partis`) ; les mouvements citent les lois qu'ils veulent et refusent.
