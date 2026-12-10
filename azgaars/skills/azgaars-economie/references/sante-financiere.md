# Juger la situation financière d'un État

Le trésor seul ne dit presque rien. Pour dire si un État peut tenir, financer une guerre ou une politique, passe par la grille ci-dessous. Elle croise trois sources : la **carte** (faits chiffrés), la **banque du monde** `docs/` (relations, attitudes, fiches, liens) et le **lore** (notes des États, fiches des dirigeants, fichiers d'événements).

## 0. Ce que la carte sait, et ce qu'elle ne sait pas

- Le « trésor » d'un État dans FMG (`economy.treasury`, « Balance ») est le **solde d'une journée type** : recettes − dépenses − corruption. Ce n'est **pas une réserve accumulée**. Un solde positif dit que l'État dégage un excédent chaque jour, pas qu'il a des coffres pleins.
- **Réserves accumulées, dette déjà contractée, créanciers** : absents de la carte. Ils viennent du lore (« endetté », « trésor vide », « ses créanciers », banques nommées). Rien dans le lore : dis que c'est inconnu.
- La **stabilité** réelle de FMG n'est pas enregistrée dans le fichier (FMG la calcule à l'affichage : éditeur des États → Stability). L'indice du plugin n'en est qu'une estimation grossière.
- Économie non calculée : tout est absent, pas nul. Dis-le et renvoie à Tools → Regenerate → Economy.

## 1. Rassembler

```bash
python3 scripts/fmg_finances.py "CARTE" Mshiris                    # un ou plusieurs États
python3 scripts/fmg_finances.py "CARTE" Mshiris --avant "sauvegarde/Aganland-1848.map"   # surcoût de guerre mesuré
python3 scripts/fmg_finances.py "CARTE" --tous                     # tous les États, du plus fragile au plus solide
```

Puis, si la banque `docs/` existe : `docs_relations.py` (skill `azgaars-lire`) sur l'État et ses prêteurs possibles. Lis aussi la note de l'État et la fiche de ses dirigeants (`docs/personnages.md`).

## 2. La grille : huit questions

| # | Question | Où regarder | Ce qui compte |
|---|---|---|---|
| 1 | **Le solde est-il positif ou négatif, et de combien ?** | `fmg_finances.py` : solde, solde / recettes, budget voté total | Le signe, puis l'ampleur rapportée aux recettes (seuils ci-dessous). Un budget voté au-delà de 100 % est un déficit choisi |
| 2 | **Que sait-on des réserves et des dettes déjà là ?** | Note de l'État, fiches, événements | « Endetté », « créanciers », « trésor vide » pèsent plus que le solde du jour. Rien de noté : inconnu |
| 3 | **D'où vient le déficit ?** | Surcoût militaire estimé et solde sans surcoût ; corruption ; taxes contre médiane ; embargos | Déficit **de guerre** (disparaît avec la paix ou la démobilisation) ou **structurel** (corruption, taxes basses, budget trop lourd hors armée, commerce coupé). Souvent les deux : chiffre la part de chacun |
| 4 | **Quelles marges en interne ?** | Taxes contre médiane ; corruption et administration ; budget hors armée ; villes excédentaires | Monter une taxe basse ; payer l'administration pour réduire la corruption ; couper cour ou infrastructure (au prix de la stabilité et de la prospérité). Chaque levier a un coût : dis lequel |
| 5 | **Peut-il emprunter chez lui ?** | Villes excédentaires (soldes, produit, capitale, ports) ; régime ; lore (banques, maisons de négoce, chambres de commerce) | Des villes riches ou des maisons de négoce peuvent prêter ou payer une contribution exceptionnelle. Une capitale très excédentaire est une réserve de fait |
| 6 | **Peut-il emprunter dehors, et auprès de qui ?** | `docs_relations.py` : alliés, partenaires, attitudes ; soldes des autres États (`--tous`) ; liens financiers entre dirigeants ; lore | Un prêteur doit avoir **les moyens** (solde nettement positif), **l'envie** (relation et attitude favorables, intérêt à la victoire de l'emprunteur) et **un prix** (concession, port, alignement, tutelle). Un prêteur hostile ou lui-même en déficit n'est pas une option |
| 7 | **Peut-il les convaincre ?** | Fiches (veut, craint, limite) du prêteur et de l'emprunteur ; liens entre dirigeants ; qui décide (liens internes) | L'argument doit toucher ce que le prêteur **veut** ou **craint**. Une limite de fiche (« ne livrera jamais… ») ferme une contrepartie. Une emprise ou une affinité entre dirigeants ouvre ou ferme la porte |
| 8 | **La ferveur peut-elle financer l'exceptionnel ?** | Guerre défensive ou d'agression ; cohésion (cultures et religions dominantes) ; régime ; lore (ferveur, adhésion, contestation) ; stabilité dans FMG | Emprunt patriotique, souscription, dons, impôt de guerre accepté. Fort pour une guerre de survie d'un peuple uni ; faible pour une guerre lointaine, dans un État divisé ou contesté. La ferveur s'use avec la durée et les défaites |

### Seuils du solde (convention du plugin, à présenter comme telle)

| Solde / recettes | Lecture |
|---|---|
| ≥ +10 % | Confortable : finance un effort supplémentaire |
| 0 à +10 % | Juste : à l'équilibre, sans marge |
| 0 à −10 % | Déficit léger : tenable si des réserves ou un crédit existent |
| −10 à −25 % | Déficit lourd : il faut un financement (emprunt, impôt, aide) |
| < −25 % | Grave : intenable sans aide extérieure ou coupes profondes |

## 3. Conclure

Donne un **verdict** et un **horizon**, chacun avec sa raison principale :

| Verdict | Sens |
|---|---|
| **Saine** | Excédent, pas de dette connue ; peut financer un effort |
| **Tendue** | À l'équilibre ou léger déficit, des marges existent |
| **Fragile** | Déficit qui demande un financement, sources incertaines |
| **Critique** | Déficit lourd ou dette connue, sans prêteur sûr ni ferveur suffisante |

- **Horizon** : en mots (« quelques mois », « tant que la ferveur tient », « une campagne »), jamais en jours calculés depuis le solde du jour sans réserve connue.
- **Leviers** : les deux ou trois plus réalistes, chacun avec son coût et qui doit l'accepter (Florian, un prêteur, la population).
- Sépare toujours **fait** (carte), **lore** (notes, fiches) et **estimation** (surcoût, seuils, ferveur).

## 4. Forme de la réponse

1. Un tableau court des faits utiles (solde, part de l'armée, surcoût estimé, villes excédentaires, prêteurs possibles).
2. Les questions de la grille qui pèsent **dans ce cas**, une ou deux lignes chacune ; omets celles qui ne changent rien.
3. Le verdict, l'horizon, les leviers.

Ne recopie pas la grille ni les seuils dans la réponse, sauf demande.

## 5. Pièges

- Ne conclus jamais « peut financer la guerre » sur un solde positif seul, ni « ruiné » sur un solde négatif seul.
- Un excédent faible d'un grand État peut valoir plus, en valeur, que l'excédent fort d'un petit : regarde les montants **et** les pourcentages.
- Un allié n'est pas un prêteur par défaut : il faut ses moyens, son envie et un prix (question 6).
- La corruption est une dépense réelle : un État très corrompu a une marge cachée (réforme de l'administration), mais lente.
- Les modifications de taxes ou de budget ne changent le solde **qu'après** régénération de l'économie dans FMG : propose, ne promets pas un chiffre.
