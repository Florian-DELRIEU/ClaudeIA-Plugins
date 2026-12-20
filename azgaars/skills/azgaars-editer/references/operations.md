# azgaars-editer : détail des opérations, refus et limites

Texte complet repris de la version précédente du SKILL.md (rien n'est retiré). Le SKILL.md garde la version courte de chaque ligne ; lis ici la section utile.

## A. Table détaillée des opérations

`kind` vaut `"burg"`, `"state"`, `"province"`, `"culture"` ou `"religion"`.

| Demande | Opération et arguments |
|---|---|
| Renommer | `rename(kind, id, nom)` — ville : l'étiquette suit ; état, province : le nom complet suit ; culture, religion : le code abrégé est recalculé |
| Couleur | `recolor(kind, id, "#a1b2c3")` — HEX seulement ; pas pour une ville |
| Nom complet | `set_full_name(kind, id, "Grand Duché de X")` — état ou province |
| Forme | `set_form("state", id, "Kingdom")` (le gouvernement suit les noms de FMG ; nom libre : 4ᵉ argument `"Monarchy"`, `"Republic"`, `"Union"`, `"Theocracy"` ou `"Anarchy"`) ; `set_form("province", id, "Duchy")` |
| Type | `set_type(kind, id, type)` — ville, état, culture : Generic, Hunting, Highland, River, Lake, Naval, Nomadic ; religion : Folk, Organized, Cult, Heresy |
| Expansionnisme | `set_expansionism(kind, id, 0 à 99)` — état, culture, religion |
| Culture d'un état | `set_state_culture(id, culture)` |
| Capitale | `set_capital(ville)` — la ville devient la capitale de **son** état ; l'ancienne redevient une ville ordinaire ; les groupes des deux sont recalculés comme dans FMG (refusé si l'un dépend du climat, absent du fichier : à faire dans FMG) ; l'histoire reçoit l'acte « X moves its capital to Y » de l'année courante |
| Population d'une ville | `set_burg_population(id, habitants)` — en **habitants** ; la lib convertit en points |
| Bâtiments | `set_burg_building(id, "citadel" \| "plaza" \| "shanty" \| "temple" \| "walls", true/false)` |
| Culture d'une ville | `set_burg_culture(id, culture)` |
| Groupe d'une ville | `set_burg_group(id, "city")` — un groupe des réglages de la carte |
| Retirer un port | `set_burg_port(id, false)` |
| Lien de plan de ville | `set_burg_link(id, "https://…")` ; `""` le retire |
| Blason | `set_emblem(kind, id, {...})` — objet `coa`, comme ceux de la carte ; ville, état, province |
| Tags (mots-clés) | `set_tags(kind, id, "port, capitale")` — normalisés comme FMG (minuscules, sans doublon). À ne pas confondre avec une étiquette posée sur la carte (`azgaars-annotations`) |
| Note | `set_note(kind, id, "<p>…</p>")` — HTML simple de l'éditeur de notes (p, strong, em, a, ul, li, img…) ; pas de script ; `""` la retire. Pour rédiger ou mettre en page une note (titres, tableaux, couleurs, images), ou tenir le lore du monde, passe à `azgaars-note` |
| Verrou | `set_locked(kind, id, true/false)` — protège de la régénération |
| Ajustements de revenu | `set_adjustments("burg", id, [{"name": "Loyers", "value": 12}])` (aussi `"state"`) — à laisser à `azgaars-economie` s'il est installé ; montants par jour hors commerce, négatifs pour une dette ; **l'économie devient à régénérer** |
| Diplomatie | `set_relation(état, autre, relation)` — Ally, Friendly, Neutral, Suspicion, Enemy, Unknown, Rival, Vassal, Suzerain ; l'autre état prend la relation inverse (Vassal ↔ Suzerain). **L'histoire suit**, comme dans FMG : `Enemy` ouvre une guerre (« X-Yian War », année courante), `Ally` une alliance, `Vassal`/`Suzerain` une vassalité ; quitter la relation la finit à l'année courante ; revenir en arrière le même jour retire l'événement généré. Une guerre de coalition ne finit que quand ses **chefs** (premiers de chaque camp) font la paix |
| Ajouter un événement à l'histoire | `add_event({"type": "custom", "name": "Traité de X", "start": "532-06-01", "end": "532-06-01", "states": [21, 6], "tags": "traité", "note": "<p>…</p>"})` → numéro. Genres : `custom`, `war`, `battle`, `alliance`, `vassalage` (champs : section « Histoire » de `references/format-1.163.md`). Dates `"532"`, `"532-06"`, `"532-06-01"`, `"532-06-01T10:00"`. Sans `end`, l'événement est **en cours** ; une guerre, alliance ou vassalité ajoutée ainsi (FMG 1.162) ne change pas la diplomatie : pour que les états soient vraiment en guerre, utilise `set_relation`, qui crée l'événement. Une bataille écrite ainsi n'a pas de rediffusion (une bataille jouée vient du simulateur, `azgaars-bataille`) |
| Modifier un événement | `update_event(n, {"name": …, "start": …, "end": …, "parent": guerre, "tags": …, "note": …, "type": …})` — `null` efface un champ ; l'événement devient celui de Florian (plus « généré ») ; une guerre, alliance ou vassalité peut être finie ou rouverte (`"end": null`) ainsi, sans changer la diplomatie : pour une vraie paix, `set_relation` ; une bataille jouée garde camps, résultat et lieu |
| Note d'un événement | `set_event_note(n, "<p>…</p>")` (mise en page riche : `azgaars-note`) |
| Retirer un événement | `remove_event(n)` — avec ses parties (les batailles d'une guerre) ; refusé tant que la diplomatie des états soutient l'événement |
| Lire l'histoire | `fmg_extract.py CARTE events` (`--state N` pour un état) |
| Capitale de province | `set_province_capital(province, ville)` — la ville doit être dans la province |
| Culture | `set_culture_ancestry(id, texte)`, `set_culture_base(id, "french")` (identifiant d'une base : `fmg_extract.py CARTE name_bases`), `set_culture_development(id, 1 à 100)` |
| Religion | `set_religion_deity(id, nom)` (`""` la retire), `set_religion_form(id, "Monotheism")`, `set_religion_expansion(id, "global" \| "state" \| "culture")` |
| Supprimer | `remove(kind, id)` — ville, province, culture, religion |

Exemple : refaire la ville 935 en capitale renommée, avec des murs et une note :

```json
[
 {"op": "rename", "args": ["burg", 935, "Ville nouvelle"]},
 {"op": "set_capital", "args": [935]},
 {"op": "set_burg_building", "args": [935, "walls", true]},
 {"op": "set_note", "args": ["burg", 935, "<p>Fondée il y a quatre siècles.</p>"]}
]
```

## B. Ce que FMG refuse, et ce qui reste dans FMG

La lib refuse comme FMG, avec un message en français : nom vide, couleur non HEX, type inconnu, culture supprimée, retrait de la plaza d'un centre de marché, capitale en terres neutres, relation d'un état avec lui-même, suppression d'une capitale ou d'un centre de marché. Elle refuse en plus la suppression d'une ville verrouillée (déverrouille-la d'abord). Elle refuse aussi `<`, `>`, `"` et les entités HTML (`&lt;`…) dans tout texte autre qu'une note (nom, nom complet, forme, divinité…) : FMG les insère tels quels dans le HTML de ses éditeurs. Propose une autre graphie à Florian (l'apostrophe et `&` seul passent).

Ces opérations **ne se font pas ici**, car elles demandent la géométrie des cellules, absente du fichier. Dis-le à Florian, donne-lui le chemin dans FMG, puis demande-lui de renvoyer la carte. Les chemins viennent du wiki de FMG (page *Knowledge Base*) ; pour une ligne marquée « guide », ou pour plus de détail, passe par `azgaars-guide` s'il est installé, qui cite le wiki.

| Demande | Pourquoi | Dans FMG |
|---|---|---|
| Créer une ville | FMG en tire la cellule, l'élément géographique, le port et les routes | *Tools → Add → Burg* (Maj + 1), puis clic sur la carte |
| Déplacer une ville | idem | guide |
| Faire d'une ville un port | le plan d'eau vient de la géométrie | guide |
| Créer un état | il faut peindre des cellules | *Tools → States*, bouton d'ajout en bas de l'éditeur, puis clic sur la carte |
| Créer une province, une culture, une religion | il faut peindre des cellules | l'éditeur correspondant (*Tools → Provinces*, *Cultures*, *Religions*) ; détail : guide |
| Supprimer un état | FMG recalcule les statistiques de tous les états à partir des surfaces | *Tools → States* ; détail : guide |
| Changer les frontières, donner une province à un autre état | peinture des cellules | ouvre l'éditeur (*Tools → States*, *Provinces*…), bouton pinceau, peins les cellules, puis confirme |

## C. Pièges rares

- Renommer un état dont le nom complet ne contient pas l'ancien nom reconstruit ce nom complet à partir de la forme (« Kingdom of X », « Xan Empire ») : préviens Florian.
- **Ancienne chronique** : `set_chronicle_entry` n'existe plus depuis FMG 1.159.0 (refusé avec un renvoi aux événements). Sur une carte migrée, l'ancienne chronique est l'événement libre « Relations history », qu'on lit, modifie ou découpe comme les autres.
- Année de l'histoire : celle du calendrier de la carte (`settings.lore.calendar.year`). Une guerre ouverte par `set_relation` porte cette année ; pour une autre date, modifie ensuite `start` avec `update_event`.
- Contrôle final : dans le dépôt de développement, le banc `tools/reload_check.mjs --baseline` fait le contrôle de rechargement dans FMG.
