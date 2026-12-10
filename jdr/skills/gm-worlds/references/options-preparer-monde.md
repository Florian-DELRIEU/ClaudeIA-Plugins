# Options de `preparer_monde.py`

À lire pour un tirage qui sort de l'appel courant (`--epoque`, `--ancre`, `--etat`, `--voir`) : nombre d'événements, difficulté, accent sur un domaine, pile de mots modifiée.

| Option | Effet |
|---|---|
| `--epoque <id>` | Époque (obligatoire hors `--liste` et `--info`) |
| `--n <k>` | Nombre d'événements (défaut 2, un par « sujet » du tour) |
| `--difficulte <1-5>` · `--chaos <x>` | Poids des catégories et gravité (défaut : réglage de l'époque) |
| `--accent <domaines…>` · `--exclure <domaines…>` | Privilégie (×2) ou écarte des domaines |
| `--ancre <type:Libellé…>` · `--ancrages <fichier.json>` | Éléments de la carte auxquels ancrer |
| `--ajouter <ref[:poids]…>` · `--retirer <ref…>` | Modifie la pile de mots (`genres/fantasy`, `@moyen-age:2`) |
| `--mots-monde <k>` | Plafond de mots de la fiche d'époque par événement (défaut 2) |
| `--etat etat-monde.json` | État du tirage précédent, pour ne pas répéter domaines, ancrages, mots et seeds |
| `--voir` | Affichage lisible (sinon JSON) |
| `--liste` · `--info <id>` | Époques disponibles · détail d'une époque (sortie de `/monde`) |
