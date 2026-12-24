# Pack — Survie apocalyptique

Les premiers jours ou les premières semaines après une épidémie d'infectés. À hauteur
d'homme, dans des lieux ordinaires : banlieues, routes départementales, zones commerciales,
campagne. Esprit DayZ et Project Zomboid.

## Ton

Le quotidien devenu dangereux. Le danger vient autant de la faim, de la fatigue et des
autres survivants que des infectés. Chaque sortie a un coût, chaque ressource se compte.
Les liens humains sont une stratégie de survie à part entière, pas un décor.

Le spectaculaire est rare et pèse lourd. L'essentiel de la tension vient de petites choses :
un bruit dans le garage, un bidon plus léger que prévu, un allié qui tousse.

## Jauges

| Jauge | Comment elle s'exprime en jeu |
|---|---|
| Santé | Blessures décrites, gestes qui coûtent, plaies qui changent d'aspect |
| Faim | Énergie, irritabilité, tentation de prendre des risques |
| Soif | Priorité absolue dès qu'elle baisse ; l'eau dicte les itinéraires |
| Fatigue | Erreurs, sommeil haché, gardes de nuit |
| Moral | Disputes, silences, envie de partir, petites victoires qui comptent |

Ces jauges vivent dans la fiche du personnage (`personnage_joueur`) et s'expriment par la
narration, jamais par un tableau en jeu. Le domaine `corps` les vise directement.

## Ancrage

- **Personnages** : alliés, survivants rencontrés, proches disparus
- **Lieux** : refuge, maisons fouillées, routes, commerces, points d'eau
- **Possessions** : véhicule, outils, générateur, réserves
- **Factions** : autres groupes, pillards, autorités en déroute
- **Fils narratifs** : promesses faites, dettes, pistes radio, rumeurs de zone sûre

Le personnage joueur est mécanicien : les domaines `mecanique` et `vivres` peuvent
s'adresser à ses compétences, mais pas à chaque tirage.

## Clichés à éviter

- La horde comme réponse à tout temps mort
- Le groupe de pillards caricaturalement cruel
- Le militaire qui détient « la vérité sur l'épidémie »
- La cache providentielle qui règle un problème de ressources
- L'allié mordu qui le cache, à chaque nouvel allié

## Réglages conseillés

Chroniqueur, difficulté 3, X = 4 : la survie se joue au jour le jour, et la courbe du
Chroniqueur alterne montée de la pression et répit. Impitoyable D3 pour une partie plus
âpre, où le monde ne laisse presque jamais souffler.
