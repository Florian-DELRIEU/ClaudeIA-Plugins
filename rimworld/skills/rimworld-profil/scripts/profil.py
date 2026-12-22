#!/usr/bin/env python3
"""Calcule profil, potentiel, état et valeur réelle d'un colon RimWorld."""
import argparse

PLAFOND_ETAT = 30


def profil(n):
    moyenne = sum(n) / 12
    forts = sum(x >= 8 for x in n)
    faibles = sum(x <= 3 for x in n)
    if moyenne >= 8 and sum(x >= 12 for x in n) >= 3:
        nom = "🟣 Élite"
    elif moyenne >= 5 and faibles <= 4:
        nom = "🔵 Polyvalent"
    elif max(n) >= 10 and forts <= 2 and faibles >= 6:
        nom = "🎯 Spécialiste"
    elif forts >= 2 or max(n) >= 10:
        nom = "🟢 Compétent"
    elif moyenne >= 3:
        nom = "🟠 Ordinaire"
    else:
        nom = "🔴 Incompétent"
    return nom, moyenne, forts, faibles


def palier(valeur, paliers, defaut):
    return next((nom for seuil, nom in paliers if valeur >= seuil), defaut)


def nombre(x):
    return f"{x:g}"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--niveaux", required=True, help="12 niveaux séparés par des virgules (incapacité = 0)")
    p.add_argument("--simple", type=int, default=0, help="nombre de passions à une flamme")
    p.add_argument("--double", type=int, default=0, help="nombre de passions à deux flammes")
    p.add_argument("--etat", action="append", default=[], help='"Nom:points", répétable')
    p.add_argument("--sans-apprentissage", action="store_true", help="colon qui n'apprend pas : potentiel 0")
    a = p.parse_args()

    try:
        n = [int(x) for x in a.niveaux.split(",")]
    except ValueError:
        p.error("les niveaux doivent être des nombres entiers")
    if len(n) != 12:
        p.error(f"il faut 12 niveaux, {len(n)} reçus")
    if min(n) < 0 or max(n) > 20:
        p.error("chaque niveau doit être entre 0 et 20")
    if a.simple < 0 or a.double < 0 or a.simple + a.double > 12:
        p.error("nombre de passions impossible")

    etat = []
    for e in a.etat:
        nom, _, pts = e.rpartition(":")
        try:
            etat.append((nom, float(pts.replace("−", "-").replace(",", "."))))
        except ValueError:
            p.error(f'état illisible : "{e}" (attendu "Nom:points")')

    nom, moyenne, forts, faibles = profil(n)
    pot = 0 if a.sans_apprentissage else a.simple + 3 * a.double
    brut = sum(v for _, v in etat)
    tot = min(brut, PLAFOND_ETAT)
    score = sum(n) + pot + tot

    print(f"Profil       : {nom} (moyenne {moyenne:.1f}, {forts} points forts, {faibles} points faibles)")
    print("Potentiel    :", palier(pot, [(10, "🌱 Prometteur"), (5, "➖ Normal")], "🪨 Limité"), f"({pot})")
    # -15 ou moins = Handicapé ; les bornes suivent les totaux entiers du barème.
    print("État         :", palier(round(tot), [(15, "🔵 Remarquable"), (5, "🟢 Avantagé"), (-4, "⚪ Neutre"), (-14, "🟠 Fragile")], "🔴 Handicapé"),
          f"({nombre(tot)}" + (f", plafonné depuis {nombre(brut)})" if brut > tot else ")"))
    for k, v in etat:
        print(f"               {v:+g} {k}")
    print("Valeur réelle:", palier(score, [(75, "⭐⭐⭐⭐⭐ Exceptionnelle"), (60, "⭐⭐⭐⭐ Forte"), (50, "⭐⭐⭐ Correcte"), (40, "⭐⭐ Modeste")], "⭐ Faible"),
          f"({nombre(score)} = {sum(n)} niveaux + {pot} potentiel {tot:+g} état)")


if __name__ == "__main__":
    main()
