#!/usr/bin/env python3
"""Orchestre une génération du moteur gmworlds : modes, archives, avancement, propositions, fin.

Usage :
    python gmw_moteur.py preparer CARTE.map [--profil ID …] [--moteur DOSSIER] [--etats 5 16 24] [--recreer]
    python gmw_moteur.py etat MOTEUR             avancement, prochain travail, indices d'actualisation
    python gmw_moteur.py suivant MOTEUR          prochain (État, domaine) à traiter, une ligne
    python gmw_moteur.py terminer MOTEUR [--carte CARTE.map]   banque, tableaux, README, vérification, index final
    python gmw_moteur.py recalculer MOTEUR       applique corrections.json ; liste les domaines à refaire
    python gmw_moteur.py propositions MOTEUR     liste les propositions en attente
    python gmw_moteur.py accepter MOTEUR N       la proposition N devient une correction (puis recalculer)
    python gmw_moteur.py refuser MOTEUR N

`preparer` choisit le mode : pas d'index → création ; carte changée (empreinte) → actualisation
(archive de la génération précédente, chiffres recalculés, domaines à revoir listés) ; carte inchangée
et génération terminée → « aucun changement », rien n'est écrit ; génération inachevée → reprise.
`--recreer` refait les fiches de zéro (anciennes archivées) : seulement si Florian l'a demandé.
Codes de sortie : 0 succès · 1 erreur · 3 génération inachevée (terminer).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_ICI = Path(__file__).resolve().parent
for _chemin in (_ICI, _ICI.parent / "lib"):   # skill livré : scripts/gmw ; dépôt : commun/lib/gmw
    if (_chemin / "gmw").is_dir():
        sys.path.insert(0, str(_chemin))
        break

from gmw import chemins, io, moteur  # noqa: E402


def version_plugin() -> str:
    for parent in Path(__file__).resolve().parents:
        p = parent / ".claude-plugin" / "plugin.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            return f"{d.get('name', 'gmworlds')} {d.get('version', '0.0.0')}"
    return "gmworlds 0.0.0"


def afficher_etat(m: chemins.Moteur) -> None:
    index = moteur.lire_index(m)
    if not index:
        print(f"{m.dossier} : pas de index.json (aucune génération).")
        return
    av = moteur.avancement(index)
    autres = index.get("autres") or {}
    print(f"Génération {index['generation']} · mode {index['mode']} · profils {' + '.join(index['profils'])} · "
          f"{av['faits']}/{av['total']} travaux faits · {'terminée' if autres.get('termine') else 'en cours'}")
    restes = moteur.a_faire(index)
    if restes:
        noms = {e["id"]: e["nom"] for e in index.get("etats", [])}
        for cle, doms in list(restes.items())[:30]:
            print(f"- État {cle} {noms.get(int(cle), '')} : {', '.join(doms)}")
        s = moteur.suivant(m)
        print(f"Prochain : État {s[0]}, domaine {s[1]}")
    for cle, indices in (autres.get("indices") or {}).items():
        print(f"Indices (État {cle}) : {' ; '.join(indices)}")
    for avis in moteur.avis_version(m, index, version_plugin()):
        print(f"Version : {avis}")
    attente = [p for p in moteur.lire_propositions(m) if p["statut"] == "en attente"]
    if attente:
        print(f"{len(attente)} proposition(s) en attente dans propositions.md.")


def main(argv: list[str] | None = None) -> int:
    chemins.amorcer()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sous = parser.add_subparsers(dest="commande", required=True)
    p = sous.add_parser("preparer")
    p.add_argument("carte")
    p.add_argument("--profil", nargs="+", help="profils à empiler (création ou changement de profil)")
    p.add_argument("--moteur", help="dossier moteur/ (défaut : à côté de la carte)")
    p.add_argument("--etats", nargs="+", type=int, help="limiter la génération à ces États (essai)")
    p.add_argument("--recreer", action="store_true",
                   help="refaire les fiches de zéro, anciennes archivées (accord de Florian obligatoire)")
    for nom in ("etat", "suivant", "recalculer", "propositions"):
        sous.add_parser(nom).add_argument("moteur")
    t = sous.add_parser("terminer")
    t.add_argument("moteur")
    t.add_argument("--carte", help="carte actuelle (chiffres et empreinte contrôlés)")
    for nom in ("accepter", "refuser"):
        q = sous.add_parser(nom)
        q.add_argument("moteur")
        q.add_argument("n", type=int)
    args = parser.parse_args(argv)

    try:
        if args.commande == "preparer":
            m = chemins.Moteur(args.moteur) if args.moteur else chemins.Moteur.pour_carte(args.carte)
            c = moteur.preparer(args.carte, m, args.profil, version_plugin(), args.etats, recreer=args.recreer)
            if c["rien"]:
                print(f"Carte inchangée et génération {c['generation']} terminée : aucun changement, rien n'est écrit.")
                for avis in moteur.avis_version(m, moteur.lire_index(m), version_plugin()):
                    print(f"Version : {avis}")
                return 0
            if c["archive"]:
                print(f"Génération précédente archivée : {c['archive']}")
            for a in c["avertissements"]:
                print(f"Avertissement : {a}")
            afficher_etat(m)
            return 0
        m = chemins.Moteur(args.moteur)
        if args.commande == "etat":
            afficher_etat(m)
        elif args.commande == "suivant":
            s = moteur.suivant(m)
            print("rien : lancer terminer" if s is None else f"{s[0]} {s[1]}")
        elif args.commande == "recalculer":
            c = moteur.recalculer(m)
            print(f"Recalcul : génération {c['generation']}, archive {c['archive']}.")
            for a in c.get("avertissements", []):
                print(f"Avertissement : {a}")
            afficher_etat(m)
        elif args.commande == "propositions":
            for p in moteur.lire_propositions(m):
                print(f"P{p['n']} [{p['statut']}] {p['nom']} ({p['etat']}) {p['champ']} : "
                      f"{json.dumps(p.get('actuel'), ensure_ascii=False)[:80]} → "
                      f"{json.dumps(p.get('propose'), ensure_ascii=False)[:80]}")
        elif args.commande in ("accepter", "refuser"):
            p = moteur.decider_proposition(m, args.n, args.commande == "accepter")
            print(f"P{p['n']} {p['statut']}." + (" Correction ajoutée : lancer `recalculer`." if args.commande == "accepter" else ""))
        elif args.commande == "terminer":
            c = moteur.terminer(m, args.carte)
            for chemin in c["produits"]:
                print(f"Écrit : {chemin}")
            print(c["rapport"].texte())
            return 1 if c["rapport"].erreurs else 0
    except moteur.ErreurMoteur as e:
        print(f"ERREUR : {e}")
        return 3 if "inachevée" in str(e) else 1
    except (io.ErreurCarte, ValueError, OSError) as e:
        print(f"ERREUR : {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
