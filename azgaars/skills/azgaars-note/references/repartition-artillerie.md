# Répartition de l'artillerie d'une armée (batteries de combat et réserve)

Méthode validée avec Florian le 20 novembre 2026, sur les armées de Fiupia et de Castefia (monde Aganland, vers 1848). Elle règle **où sont rattachées les batteries** dans les formations FMG. Elle ne change jamais le nombre total de canons ni le nombre de canons par batterie.

## 1. Principe

Historiquement, l'artillerie de campagne n'est pas répartie uniformément : une partie des batteries est rattachée aux formations de combat, le reste forme une **réserve d'artillerie** sous un commandement unique. Repères vers 1848-1855 :

- France (Crimée) : deux batteries par division (une par brigade), six pièces chacune ; les batteries de réserve portent les pièces de 12 et les obusiers.
- Autriche (armée de Radetzky, juillet 1848) : deux batteries par division, et une réserve de deux ou trois batteries par corps (un tiers à deux cinquièmes des batteries du corps).
- Bavière : trois batteries à pied et une à cheval par division, six batteries à pied de réserve par corps (43 % des batteries), le tout en batteries de huit pièces.
- Russie : une « division d'artillerie » par corps, en brigades de 3 à 4 batteries (14 batteries en tout).

Sources : Engels, *The Armies of Europe* (1855) ; blog « Siege of Sebastopol », artillerie française en Crimée ; ordre de bataille autrichien de juillet 1848 (austro-hungarian-army.co.uk). Les trois ne datent pas de la même année (une seule est de 1848) : à signaler à Florian si la question porte sur un autre pays ou une autre date.

## 2. Règles à appliquer

1. **Rien ne change dans les chiffres** : total de canons de l'armée et nombre de canons de chaque batterie restent exactement ceux de la carte. Seul le rattachement change. Vérifie par calcul que les sommes sont conservées (canons et batteries).
2. **Pas de batterie à cheval** : FMG n'a que des « canons ». Aucune batterie n'est qualifiée « à cheval », et la cavalerie n'a pas d'artillerie propre.
3. **Batteries de combat** (sous les formations de combat) :
   - **1 batterie par régiment d'infanterie**, rattachée à la brigade qui le contient (dans la note de la brigade : bataillon d'artillerie nommé) ;
   - **1 batterie divisionnaire** par division, sous le commandement de la division.
4. **Réserve d'artillerie** : toutes les autres batteries, regroupées en **groupes de 3 à 4 batteries** sous un commandant unique. La réserve est une **formation FMG à part** (faite de canons, avec éventuellement quelques troupes de protection rapprochée), par armée. Sa note suit le plan de `notes-formations.md` ; la composition liste les groupes puis les batteries. Sa base (lieu) est à décider avec Florian ; propose un nœud ferroviaire ou la capitale.
5. **Choix des batteries** : la carte ne donne pas les calibres. Convention : dans chaque division, la plus petite batterie devient la batterie divisionnaire, les suivantes (les plus petites restantes) vont aux régiments d'infanterie, et les plus fortes vont à la réserve (les pièces lourdes allaient à la réserve). Les batteries d'une même taille sont interchangeables : annonce la règle et laisse Florian la changer.
6. **Part de la réserve** : 40 à 55 % des batteries, ce qui correspond aux armées citées ci-dessus. Si le total de canons est très élevé par rapport à l'infanterie, la réserve prend le surplus : ne retire jamais de canons.
7. **Groupes de la réserve** : compose-les pour qu'ils soient d'effectif voisin (somme de canons équilibrée) ; une batterie de 5 canons peut côtoyer des batteries de 6.
8. **Notes** : la note d'une brigade ou d'une division liste ses batteries organiques. La note de la réserve liste ses groupes. Les effectifs sont théoriques (voir « Une description d'effectifs THÉORIQUES » dans `notes-formations.md`). La ligne « Artillerie » du bloc Organisation de la division nomme les formations d'artillerie, réserve comprise si elle appartient à cet ensemble.
9. **Dans FMG** : les canons passent par `set_regiment_units` (type `artillerie`, nombre de **canons**) ; la réserve se lève avec `add_regiment` (azgaars-militaire). Montre d'abord le résultat en `--dry-run`, **n'écris rien avant la validation de Florian**, et écris dans un **nouveau** `.map`.

## 3. Calcul

Pour chaque division : trie ses batteries par taille croissante. La première est la batterie divisionnaire, les `n` suivantes (`n` = nombre de régiments d'infanterie de la division) sont les batteries de régiment, le reste va à la réserve. Si une division a moins de batteries que `1 + n`, toutes restent à la division. Vérifie : somme des canons et nombre de batteries avant et après sont égaux.

## 4. Exemple validé (Aganland, vers 1848)

Fiupia : 157 canons, 27 batteries (22 de 6 canons, 5 de 5 canons). Divisions de 4, 4 et 2 régiments d'infanterie.

```
Formations de combat : 73 canons (13 batteries)
├─ 1re Division « Rocia » : 29  (divisionnaire 5 ; 1er, 2e, 3e, 4e Régiments : 6 chacun)
├─ 2e Division « Fiupi » : 26   (divisionnaire 5 ; 5e Rgt 5, 6e Rgt 5, 7e Rgt 5, 8e Rgt 6)
└─ 3e Division « Feno » : 18    (divisionnaire 6 ; 9e et 10e Régiments : 6 chacun)
Réserve d'artillerie : 84 canons (14 batteries de 6)
└─ 4 groupes de 4, 4, 3 et 3 batteries = 24, 24, 18, 18 canons
```

Castefia : 303 canons, 21 batteries (de 13 à 16 canons, sauf une de 6). Divisions de 2 brigades, un régiment d'infanterie par brigade.

```
Formations de combat : 167 canons (12 batteries)
├─ 1re Division : 38  (divisionnaire 6 ; 2e Brigade « Caranololia » 16 ; 3e Brigade « Bolia » 16)
├─ 2e Division : 44   (divisionnaire 14 ; 5e Brigade « Vicenda » 15 ; 6e Brigade « Panicalnuo » 15)
├─ 3e Division : 45   (divisionnaire 15 ; 4e Brigade « Vicenda » 15 ; 7e Brigade « Valalentia » 15)
└─ 4e Division : 40   (divisionnaire 13 ; 1re Brigade « Vicenda » 14 ; 8e Brigade « Vicenda » 13)
Réserve d'artillerie : 136 canons (9 batteries)
└─ 3 groupes de 3 batteries (16·15·14 = 45 ; 16·15·15 = 46 ; 15·15·15 = 45)
```

Les batteries de Castefia (13 à 16 canons) sont deux à trois fois la batterie historique (6 à 8 pièces) : Florian a demandé de ne pas changer le nombre de canons par batterie. Signale-le s'il demande un jour de revoir l'armée de Castefia.
