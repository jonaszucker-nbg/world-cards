#!/usr/bin/env python3
"""Erzeugt data/players.json aus den Listen unten.

Jede Karte hat drei unabhängige Merkmale:
  edition    -> bestimmt das Kartendesign (Basis, Rookie, Coach, Weltmeister, Legende)
  saison     -> wandelt das Design der Edition leicht ab (Farben, Richtung der Schrägen)
  seltenheit -> Rang von Bronze bis Supersonic Legend, zeigt sich nur an Rand, Abzeichen und Glanz

Quellen: Kader laut Liquipedia, abgerufen am 11.12.2026.
  - Saison 2026: RLCS 2026 World Championship (Fort Worth, 15.-20.09.2026)
  - Weltmeister und Legenden: die Siegerteams aller Weltmeisterschaften seit Season 1
Aufruf: python3 tools/build_players.py
"""
import json, pathlib, re, unicodedata
from collections import Counter

LP = "https://liquipedia.net/rocketleague/"

B, S, G, P, D, C, GC, SSL = ("Bronze", "Silber", "Gold", "Platin", "Diamant", "Champion",
                             "Grand Champion", "Supersonic Legend")
RAENGE = [B, S, G, P, D, C, GC, SSL]

# Saisons: id -> (Name, Jahr der Weltmeisterschaft, Kurzzeichen auf der Karte)
SAISONS = {
    "S1": ("Season 1", 2016, "S1"), "S2": ("Season 2", 2016, "S2"),
    "S3": ("Season 3", 2017, "S3"), "S4": ("Season 4", 2017, "S4"),
    "S5": ("Season 5", 2018, "S5"), "S6": ("Season 6", 2018, "S6"),
    "S7": ("Season 7", 2019, "S7"), "S8": ("Season 8", 2019, "S8"),
    "2021-22": ("2021–22", 2022, "21/22"), "2022-23": ("2022–23", 2023, "22/23"),
    "2024": ("2024", 2024, "24"), "2025": ("2025", 2025, "25"), "2026": ("2026", 2026, "26"),
}
AKTUELL = "2026"

EDITIONEN = [
    {"id": "Basis", "text": "Alle Spieler der Weltmeisterschaft einer Saison."},
    {"id": "Rookie", "text": "Neulinge, die zum ersten Mal bei einer Weltmeisterschaft spielen."},
    {"id": "Coach", "text": "Die Trainer der Teams."},
    {"id": "Weltmeister", "text": "Die Weltmeister jeder Saison seit 2021–22, dazu die Titel im 2v2 und 1v1."},
    {"id": "Legende", "text": "Die Weltmeister der alten Seasons 1 bis 8."},
]

# ───────── Saison 2026: Basis, Rookie, Coach ─────────
# Region -> Teams in Setzreihenfolge: (Team, Kürzel, Platz bei den Worlds, Spieler, Coach)
# Spieler: (Gamertag, Nation, Rang, Edition, Liquipedia-Seite)
BASIS, ROOKIE, COACH = "Basis", "Rookie", "Coach"
REGIONS = {
 "EU": [
  ("Karmine Corp", "KC", "3.-4.", [("Vatira","FR",C,BASIS,"Vatira"), ("Atow.","BE",C,BASIS,"Atow"), ("juicy","FR",C,BASIS,"Juicy_(French_Player)")], ("Extra","FR","Extra")),
  ("Gentle Mates", "M8", "7.-8.", [("Archie","GB-ENG",D,BASIS,"Archie"), ("nass","MA",D,BASIS,"Nass"), ("Oski","PL",P,BASIS,"Oski")], ("Snaski","DK","Snaski")),
  ("Team Vitality", "VIT", "9.-12.", [("zen","FR",D,BASIS,"Zen"), ("ExoTiiK","FR",P,BASIS,"ExoTiiK"), ("stizzy","ES",P,BASIS,"Stizzy")], ("Eversax","BE","Eversax")),
  ("Ninjas in Pyjamas", "NIP", "13.-16.", [("Joreuz","NL",G,BASIS,"Joreuz"), ("crr","ES",G,BASIS,"Crr"), ("oaly.","NL",S,BASIS,"Oaly")], ("LBP","AU","LBP")),
  ("Manchester City Esports", "MCE", "9.-12.", [("ejby","DK",G,BASIS,"Ejby"), ("accro","GB-ENG",G,BASIS,"Accro"), ("Seikoo","FR",G,BASIS,"Seikoo")], None),
  ("Mate y Tapa", "MYT", "17.-18.", [("ajg","AR",S,BASIS,"Ajg"), ("Dorito","ES",B,BASIS,"Dorito"), ("AtomiK","ES",B,BASIS,"AtomiK")], ("armonik","ES","Armonik")),
 ],
 "NA": [
  ("NRG", "NRG", "5.-6.", [("Atomic","US",D,BASIS,"Atomic"), ("BeastMode","US",D,BASIS,"BeastMode"), ("Daniel","US",D,BASIS,"Daniel")], ("Satthew","US","Satthew")),
  ("Shopify Rebellion", "SR", "7.-8.", [("Firstkiller","US",D,BASIS,"Firstkiller"), ("kofyr","MX",P,BASIS,"Kofyr"), ("Lj","US",P,BASIS,"Lj")], ("ViolentPanda","NL","ViolentPanda")),
  ("Spacestation Gaming", "SSG", "2.", [("zach","US",C,BASIS,"Zach"), ("diaz","BR",C,ROOKIE,"Diaz_(Brazilian_Player)"), ("reveal","US",C,BASIS,"Reveal")], ("Xpére","PT","Xpere")),
  ("Virtus.pro", "VP", "5.-6.", [("2Piece","US",D,BASIS,"2Piece"), ("Tawk","CA",P,BASIS,"Tawk"), ("Wahvey","US",P,BASIS,"Wahvey")], ("MEMORY","US","Memory")),
  ("FUT Esports", "FUT", "3.-4.", [("jstn","US",C,BASIS,"Jstn"), ("Chronic","US",D,BASIS,"Chronic"), ("CHEESE.","US",D,BASIS,"CHEESE")], ("adam_baguette","FR","Adam_baguette")),
 ],
 "MENA": [
  ("Twisted Minds", "TM", "9.-12.", [("Nwpo","SA",G,BASIS,"Nwpo"), ("M0nkey M00n","FR",P,BASIS,"M0nkey_M00n"), ("trk511","SA",P,BASIS,"Trk511")], ("Senzo","SA","Senzo")),
  ("Team Falcons", "FLCN", "1.", [("Rw9","SA",GC,BASIS,"Rw9"), ("Kiileerrz","SA",GC,BASIS,"Kiileerrz"), ("dralii","MA",GC,BASIS,"Dralii")], ("d7oom-24","SA","D7oom-24")),
  ("R8 Esports", "R8", "17.-18.", [("Abdullah","SA",B,BASIS,"Abdullah"), ("M7md","KW",B,BASIS,"M7md"), ("Ghaazi","SA",B,BASIS,"Ghaazi")], ("Zez0nix","SA","Zez0nix")),
 ],
 "SAM": [
  ("MIBR", "MIBR", "13.-16.", [("Sad","BR",S,BASIS,"Sad"), ("Reysbull","CL",G,BASIS,"Reysbull"), ("Aztrø","BR",S,BASIS,"Aztro")], ("pekitas","AR","Pekitas")),
  ("FURIA", "FUR", "9.-12.", [("yANXNZ","BR",P,BASIS,"Yanxnz"), ("Lostt","BR",G,BASIS,"Lostt"), ("swiftt","BR",G,BASIS,"Swiftt")], ("brunovisqui","BR","Brunovisqui")),
  ("Bigodes", "BIG", "13.-16.", [("nxghtt","BR",S,BASIS,"Nxghtt"), ("DRUFINHO","BR",S,BASIS,"Drufinho"), ("Bemmz","BR",S,BASIS,"Bemmz")], ("Kaoshi","BR","Kaoshi")),
 ],
 "OCE": [
  ("Wildcard", "WC", "13.-16.", [("Torsos","AU",G,BASIS,"Torsos"), ("Fever","AU",S,BASIS,"Fever"), ("Bananahead","AU",S,BASIS,"Bananahead")], ("hntr","AU","Hntr")),
 ],
 "APAC": [
  ("TSM", "TSM", "19.-20.", [("Kevin","TH",B,ROOKIE,"Kevin"), ("Catalysm","DE",B,BASIS,"Catalysm"), ("Sphinx","MY",S,BASIS,"Sphinx")], ("trill.","US","Trill.")),
 ],
 "SSA": [
  ("Five Fears", "5F", "19.-20.", [("tehqoz","ES",B,BASIS,"TehQoz"), ("Snowyy","ZA",B,BASIS,"Snowyy"), ("gunz","ZA",B,BASIS,"Gunz")], ("cpZebra","ZA","CpZebra")),
 ],
}

# ───────── Weltmeister im 3v3: (Saison, Team, Kürzel, Region, Spieler) ─────────
# Spieler: (Gamertag, Nation, Liquipedia-Seite). Nur wer bei der WM gespielt hat, keine Ersatzspieler ohne Einsatz.
CHAMPIONS = [
 ("S1", "iBUYPOWER", "iBP", "NA", [("Kronovi","US","Kronovi"), ("Lachinio","CA","Lachinio"), ("0ver Zer0","US","0ver_Zer0")]),
 ("S2", "FlipSid3 Tactics", "F3", "EU", [("Markydooda","GB-SCT","Markydooda"), ("kuxir97","IT","Kuxir97"), ("gReazymeister","NO","GReazymeister")]),
 ("S3", "Northern Gaming", "NG", "EU", [("remkoe","NL","Remkoe"), ("Deevo","GB-ENG","Deevo"), ("Turbopolsa","SE","Turbopolsa")]),
 ("S4", "Gale Force eSports", "GFE", "EU", [("Kaydop","FR","Kaydop"), ("Turbopolsa","SE","Turbopolsa"), ("ViolentPanda","NL","ViolentPanda")]),
 ("S5", "Team Dignitas", "DIG", "EU", [("ViolentPanda","NL","ViolentPanda"), ("Kaydop","FR","Kaydop"), ("Turbopolsa","SE","Turbopolsa")]),
 ("S6", "Cloud9", "C9", "NA", [("SquishyMuffinz","CA","SquishyMuffinz"), ("Torment","US","Torment"), ("Gimmick","US","Gimmick")]),
 ("S7", "Renault Vitality", "RV", "EU", [("Fairy Peak!","FR","Fairy_Peak!"), ("Scrub Killa","GB-SCT","Scrub_Killa"), ("Kaydop","FR","Kaydop")]),
 ("S8", "NRG Esports", "NRG", "NA", [("GarrettG","US","GarrettG"), ("jstn.","US","Jstn"), ("Turbopolsa","SE","Turbopolsa")]),
 ("2021-22", "Team BDS", "BDS", "EU", [("M0nkey M00n","FR","M0nkey_M00n"), ("Extra","FR","Extra"), ("Seikoo","FR","Seikoo")]),
 ("2022-23", "Team Vitality", "VIT", "EU", [("Alpha54","FR","Alpha54"), ("Radosin","FR","Radosin"), ("zen","FR","Zen")]),
 ("2024", "Team BDS", "BDS", "EU", [("M0nkey M00n","FR","M0nkey_M00n"), ("dralii","MA","Dralii"), ("ExoTiiK","FR","ExoTiiK")]),
 ("2025", "NRG", "NRG", "NA", [("Atomic","US","Atomic"), ("BeastMode","US","BeastMode"), ("Daniel","US","Daniel")]),
 ("2026", "Team Falcons", "FLCN", "MENA", [("Rw9","SA","Rw9"), ("Kiileerrz","SA","Kiileerrz"), ("dralii","MA","Dralii")]),
]
LEGENDEN_BIS = "S8"   # Seasons 1 bis 8 erscheinen als Legenden, alles danach als Weltmeister-Karten

# Weitere Weltmeistertitel 2026: (Saison, Modus, Teamzeile, Kürzel, Region, Spieler)
WEITERE_TITEL = [
 ("2026", "2v2", "Duo mit Atow.", "VIT", "EU", ("zen","FR","Zen")),
 ("2026", "2v2", "Duo mit zen", "KC", "EU", ("Atow.","BE","Atow")),
 ("2026", "1v1", "Gentle Mates", "M8", "EU", ("nass","MA","Nass")),
]

# Fotos, deren Dateiseite schon herausgesucht ist (Urheber steht auf der Seite).
FOTO = {
 "zen": ("File:RLCS_2026_World_Championship_Aleksander_Jachimiak_zen.jpg", "Aleksander Jachimiak"),
 "Rw9": ("File:RLCS_2026_World_Championship_Aleksander_Jachimiak_Rw9.jpg", "Aleksander Jachimiak"),
 "BeastMode": ("File:RLCS_2026_World_Championship_Aleksander_Jachimiak_Beastmode.jpg", "Aleksander Jachimiak"),
 "yANXNZ": ("File:RLCS_2026_World_Championship_Aleksander_Jachimiak_yANXNZ.jpg", "Aleksander Jachimiak"),
 "Torsos": ("File:RLCS_2026_World_Championship_Aleksander_Jachimiak_Torsos.jpg", "Aleksander Jachimiak"),
 "Sphinx": ("File:RLCS_2026_World_Championship_Aleksander_Jachimiak_Sphinx.jpg", "Aleksander Jachimiak"),
 "gunz": ("File:Gunz_Esports_World_Cup_2026_Rocket_League.jpg", ""),
}


def spieler_key(tag):
    """Derselbe Mensch auf mehreren Karten bekommt denselben Schlüssel (jstn. und jstn, Atow. und Atow)."""
    t = tag.lower().replace("ø", "o")
    t = unicodedata.normalize("NFD", t)
    return re.sub(r"[^a-z0-9]", "", t)


def karte(cid, nummer, tag, nation, region, team, kuerzel, rang, edition, etext, saison, slug, aktuell_foto=True, **extra):
    name, jahr, kurz = SAISONS[saison]
    foto = FOTO.get(tag) if aktuell_foto else None
    row = {
        "id": cid,
        "nummer": nummer,
        "gamertag": tag,
        "spieler": spieler_key(tag),
        "nation": nation,
        "region": region,
        "team": team,
        "teamKuerzel": kuerzel,
        "seltenheit": rang,
        "edition": edition,
        "editionText": etext,
        "saison": saison,
        "saisonKurz": kurz,
        "saisonJahr": jahr,
        "bild": "",
        "bildQuelle": LP + (foto[0] if foto else slug),
        "bildUrheber": foto[1] if foto else "",
    }
    row.update(extra)
    return row


cards = []

# Saison 2026 nach Regionen (IDs und Nummern wie bisher, damit gespeicherte Fotos ihre Karte behalten)
for region, teams in REGIONS.items():
    rows = []
    for team, kuerzel, platz, players, coach in teams:
        for tag, nation, rang, edition, slug in players:
            rows.append((tag, nation, rang, edition, slug, team, kuerzel, platz))
    for team, kuerzel, platz, players, coach in teams:
        if coach:
            tag, nation, slug = coach
            rows.append((tag, nation, S, COACH, slug, team, kuerzel, platz))
    total = len(rows)
    for i, (tag, nation, rang, edition, slug, team, kuerzel, platz) in enumerate(rows, 1):
        etext = {"Basis": "Saison 2026", "Rookie": "Rookie 2026", "Coach": "Coach 2026"}[edition]
        cards.append(karte(f"{region.lower()}-{i:03d}", f"{region} {i:03d}/{total:03d}", tag, nation, region,
                           team, kuerzel, rang, edition, etext, AKTUELL, slug, worlds2026=platz))

# Titel zählen: wer zum zweiten Mal oder öfter Weltmeister wird, ist Supersonic Legend
titel = Counter()
rang_3v3 = {}
for saison, team, kuerzel, region, players in CHAMPIONS:
    for tag, nation, slug in players:
        titel[spieler_key(tag)] += 1
        n = titel[spieler_key(tag)]
        rang_3v3[(saison, tag)] = (SSL if n >= 2 or saison == AKTUELL else GC, n)

seasons = list(SAISONS)
alt = seasons[: seasons.index(LEGENDEN_BIS) + 1]

# Weltmeister (ab 2021–22) und weitere Titel
wm = []
for saison, team, kuerzel, region, players in CHAMPIONS:
    if saison in alt:
        continue
    for tag, nation, slug in players:
        rang, n = rang_3v3[(saison, tag)]
        wm.append((tag, nation, region, team, kuerzel, rang, f"Weltmeister {SAISONS[saison][0]}", saison, slug, "3v3", n))
for saison, modus, team, kuerzel, region, (tag, nation, slug) in WEITERE_TITEL:
    wm.append((tag, nation, region, team, kuerzel, GC, f"{modus}-Weltmeister {SAISONS[saison][0]}", saison, slug, modus, 0))
for i, (tag, nation, region, team, kuerzel, rang, etext, saison, slug, modus, n) in enumerate(wm, 1):
    extra = {"modus": modus}
    if n:
        extra["titelNr"] = n
    cards.append(karte(f"wm-{i:03d}", f"WM {i:02d}/{len(wm):02d}", tag, nation, region, team, kuerzel, rang,
                       "Weltmeister", etext, saison, slug, aktuell_foto=(saison == AKTUELL), **extra))

# Legenden (Seasons 1 bis 8)
leg = []
for saison, team, kuerzel, region, players in CHAMPIONS:
    if saison not in alt:
        continue
    for tag, nation, slug in players:
        rang, n = rang_3v3[(saison, tag)]
        leg.append((tag, nation, region, team, kuerzel, rang, f"Legende · {SAISONS[saison][0]}", saison, slug, n))
for i, (tag, nation, region, team, kuerzel, rang, etext, saison, slug, n) in enumerate(leg, 1):
    cards.append(karte(f"leg-{i:03d}", f"LEG {i:02d}/{len(leg):02d}", tag, nation, region, team, kuerzel, rang,
                       "Legende", etext, saison, slug, aktuell_foto=False, modus="3v3", titelNr=n))

# Prüfungen
ids = [c["id"] for c in cards]
assert len(ids) == len(set(ids)), "doppelte Karten-ID"
nat = {}
for c in cards:
    assert nat.setdefault(c["spieler"], c["nation"]) == c["nation"], f"gleicher Schlüssel, andere Nation: {c['gamertag']}"

out = {
    "stand": "Kader laut Liquipedia, abgerufen am 11.12.2026",
    "hinweis": "Fotos wählt man in der Vorschau direkt an der Karte aus. Sie bleiben nur im Browser gespeichert, bild bleibt leer. bildQuelle ist die Seite, auf der ein passendes Foto zu finden ist. spieler ist bei allen Karten desselben Menschen gleich.",
    "raenge": RAENGE,
    "editionen": EDITIONEN,
    "saisons": [{"id": k, "name": v[0], "jahr": v[1], "kurz": v[2]} for k, v in SAISONS.items()],
    "karten": cards,
}
path = pathlib.Path(__file__).resolve().parent.parent / "data" / "players.json"
path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

print(len(cards), "Karten")
print(" Editionen:", dict(Counter(c["edition"] for c in cards)))
print(" Ränge:", {r: sum(1 for c in cards if c["seltenheit"] == r) for r in RAENGE})
print(" Nationen:", sorted({c["nation"] for c in cards}))
for c in cards:
    if c["edition"] in ("Weltmeister", "Legende"):
        print(" ", c["id"], c["nummer"], c["gamertag"], "|", c["editionText"], "|", c["team"], "|", c["seltenheit"])
