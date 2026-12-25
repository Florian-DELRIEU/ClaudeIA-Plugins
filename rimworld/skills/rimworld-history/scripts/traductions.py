#!/usr/bin/env python3
"""traductions.py — noms français des noms internes du jeu.

Deux couches : de petites tables intégrées, et le fichier traductions.json du dossier de la partie,
construit depuis les fichiers de langue du jeu et des mods (prioritaire). Un nom inconnu reste tel quel.

Construire le fichier :
  traductions.py DOSSIER_DU_JEU [DOSSIER_DES_MODS ...] --out DOSSIER_DE_LA_PARTIE
Sont lus : les dossiers « Languages/French*/DefInjected » et les archives « French*.tar ».
"""
import argparse, json, os, re, sys, tarfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

QUADRUMS = {"Aprimay": "avrimai", "Jugust": "juilloût", "Septober": "septobre", "Decembary": "décembre"}
INTERACTIONS = {
    "Chitchat": "bavardage", "Conversation": "début de conversation", "EndConversation": "conversation",
    "DeepTalk": "discussion profonde", "KindWords": "mots gentils", "Slight": "affront", "Insult": "insulte",
    "RR_ScienceTalk": "discussion scientifique", "VSIE_Teaching": "enseignement", "VSIE_Vent": "se confie",
    "Nuzzle": "câlin d'un animal", "AnimalChat": "parle à un animal", "Speech_AcceptRole": "discours de rôle",
    "SnapOut_CalmDownInteraction": "tentative d'apaisement", "InhumanRambling": "propos inhumains",
    "RomanceAttempt": "tentative de séduction", "VRE_FlirtingAttempt": "flirt",
    "MarriageProposal": "demande en mariage", "Breakup": "rupture",
    "ReduceWill": "affaiblit la volonté d'un prisonnier", "EnslaveAttempt": "tentative d'asservissement",
    "RecruitAttempt": "tentative de recrutement", "ConvertIdeoAttempt": "tentative de conversion",
    "BuildRapport": "gagne la confiance d'un prisonnier",
}
# récits du jeu titrés en anglais ou en nom interne : (modèle, deux personnages obligatoires)
RECITS = {
    "Wounded": ("{a} a été blessé{e} par {b}", True), "Downed": ("{a} a été mis{e} à terre par {b}", True),
    "KilledCapacity": ("{a} a tué {b}", True), "Hunted": ("{a} a abattu {b} à la chasse", True),
    "KilledBy": ("{a} a été tué{e} par {b}", True), "KilledColonyAnimal": ("{a} a tué {b}, animal de la colonie", True),
    "VSIE_WeHadNiceChat": ("Bonne discussion : {noms}", False), "VSIE_CuredMyFriend": ("Soin d'un ami : {noms}", False),
    "VSIE_SavedMeFromMyWounds": ("{a} a été sauvé{e} de ses blessures", False),
    "VSIE_WasBadlyInjured": ("{a} a été grièvement blessé{e}", False),
    "VSIE_ArrestedMe": ("Arrestation : {noms}", False),
    "VSIE_HideInRoom": ("{a} s'est caché{e} dans sa chambre", False),
    "TradedWith": ("{a} a commercé avec {b}", True), "Raid": ("Raid : {a}", False),
}
# titres écrits en anglais par le jeu ou Colony History : (motif, remplacement)
TITRES = [
    (r"^Décès — (.+)$", r"Décès de \1"), (r"^Arrivée \(Arrived\) — (.+)$", r"Arrivée de \1"),
    (r"^Relation \(Fiance\) — (.+)$", r"Fiançailles : \1"), (r"^Relation \(Spouse\) — (.+)$", r"Mariage : \1"),
    (r"^Departure \(Left\) — (.+)$", r"Départ de \1"), (r"^Palier \(Wealth\) : ", "Palier de richesse : "),
    (r"^(\d+) items will be hauled urgently\.$", r"\1 objets à transporter d'urgence."),
    (r"^Cured my friend: ", "Soin d'un ami : "), (r"^Saved me from my wounds: ", "Sauvé de ses blessures : "),
    (r"^Was badly injured: ", "Grièvement blessé : "), (r"^Arrested me: ", "Arrestation : "),
    (r"^Was hiding in their room: ", "S'est caché dans sa chambre : "), (r"^We had a nice chat: ", "Bonne discussion : "),
    (r"\(capturer\)", "(capteur)"), (r"\(prisoner\)", "(prisonnier)"), (r"\(digger\)", "(fossoyeur)"),
    (r"\(corpse\)", "(défunt)"), (r"\(seller\)", "(vendeur)"), (r"\(buyer\)", "(acheteur)"),
    (r"\(taker\)", "(preneur)"), (r"\(stripped\)", "(déshabillé)"), (r"\(initiator\)", "(à l'origine)"),
    (r"\(responder\)", "(en face)"),
]
COMPETENCES = {"Shooting": "Tir", "Melee": "Mêlée", "Construction": "Construction", "Mining": "Minage",
               "Cooking": "Cuisine", "Plants": "Agriculture", "Animals": "Animaux", "Crafting": "Artisanat",
               "Artistic": "Art", "Medicine": "Médecine", "Social": "Sociabilité", "Intellectual": "Intellectuel"}
RELATIONS = {"Parent": "Parent", "Spouse": "Conjoint", "Lover": "Amant", "Fiance": "Fiancé", "Bond": "Lien",
             "ExSpouse": "Ancien conjoint", "ExLover": "Ancien amant", "Overseer": "Superviseur"}
METEO = {"Clear": "ciel clair", "Rain": "pluie", "FoggyRain": "pluie et brouillard", "Fog": "brouillard",
         "RainyThunderstorm": "orage", "DryThunderstorm": "orage sec", "SnowGentle": "neige légère",
         "SnowHard": "neige forte"}
_SANTE = {"insolation": "coup de chaleur", "BloodLoss": "perte de sang", "Anxiety": "anxiété",
          "WearingGasMask": "masque à gaz porté", "Malnutrition": "malnutrition"}
_JEU = {}  # defName -> libellé français, depuis traductions.json


def charger(dossier):
    _JEU.clear()
    f = os.path.join(dossier, "traductions.json")
    if os.path.exists(f):
        with open(f, encoding="utf-8") as h:
            _JEU.update(json.load(h))


def defn(nom, *types):
    for t in types:
        if f"{t}/{nom}" in _JEU:
            return _JEU[f"{t}/{nom}"]
    return None


def objet(nom):
    return defn(nom, "ThingDef", "TerrainDef") or nom


def race(nom):
    return defn(nom, "ThingDef", "PawnKindDef") or re.sub(r"^[A-Z]{2,6}_", "", nom or "")


def trait(nom, degre=None):
    if not nom:
        return nom
    return (defn(f"{nom}.{degre}", "TraitDef") if degre else None) or defn(nom, "TraitDef") or nom


def sante(texte):
    if not texte:
        return texte
    m = re.match(r"^([\w.-]+)(.*)$", texte)
    if not m:
        return texte
    base, reste = m.groups()
    fr = defn(base, "HediffDef") or _SANTE.get(base)
    return (fr + reste) if fr else texte


# ----------------------------------------------------------------- construction depuis le jeu
def _lire_xml(donnees, type_def, table):
    import rimworld_history as R
    try:
        racine = R.ET.fromstring(donnees)
    except Exception:
        return
    for el in racine:
        if not isinstance(el.tag, str) or not el.text:
            continue
        morceaux = el.tag.split(".")
        texte = el.text.strip()
        if len(morceaux) == 2 and morceaux[1] == "label":
            table[f"{type_def}/{morceaux[0]}"] = texte
        elif type_def == "TraitDef" and len(morceaux) == 4 and morceaux[1] == "degreeDatas" and morceaux[3] == "label":
            # <Nom.degreeDatas.libelle_anglais.label> : le premier sert de libellé par défaut
            table.setdefault(f"{type_def}/{morceaux[0]}", texte)


def construire(racines):
    table = {}
    for racine in racines:
        for dp, _, fichiers in os.walk(racine):
            chemin = dp.replace("\\", "/")
            m = re.search(r"/Languages/French[^/]*/DefInjected/([^/]+)", chemin)
            for f in fichiers:
                complet = os.path.join(dp, f)
                if m and f.lower().endswith(".xml"):
                    with open(complet, "rb") as h:
                        _lire_xml(h.read(), m.group(1), table)
                elif re.match(r"French.*\.tar$", f):
                    with tarfile.open(complet) as t:  # lu en mémoire, rien n'est extrait sur le disque
                        for membre in t.getmembers():
                            mm = re.search(r"DefInjected/([^/]+)/[^/]+\.xml$", membre.name)
                            if mm and membre.isfile():
                                _lire_xml(t.extractfile(membre).read(), mm.group(1), table)
    return table


def main(argv=None):
    ap = argparse.ArgumentParser(description="Construit traductions.json depuis le jeu et les mods.")
    ap.add_argument("racines", nargs="+")
    ap.add_argument("--out", required=True, help="dossier de la partie")
    a = ap.parse_args(argv)
    table = construire(a.racines)
    if not table:
        print("Aucun fichier de langue française trouvé.", file=sys.stderr)
        return 2
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "traductions.json"), "w", encoding="utf-8") as h:
        json.dump(table, h, ensure_ascii=False, sort_keys=True)
    print(f"{len(table)} noms français enregistrés")
    return 0


if __name__ == "__main__":
    sys.exit(main())
