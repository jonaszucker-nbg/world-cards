#!/usr/bin/env python3
"""Erzeugt data/players.json aus der Liste unten.
Stand: RLCS 2026 World Championship (Fort Worth, 15.-20.09.2026), Kader laut Liquipedia.
Seltenheit von Hand nach dem Abschneiden bei den Worlds 2026 verteilt.
Aufruf: python3 tools/build_players.py
"""
import json, pathlib

LP = "https://liquipedia.net/rocketleague/"
# Region -> Teams in Setzreihenfolge: (Team, Kürzel, Platz bei den Worlds, Spieler, Coach)
# Spieler: (Gamertag, Nation, Seltenheit, Edition, Editionstext, Liquipedia-Seite)
B, S, G, P, D, C, GC = "Bronze", "Silber", "Gold", "Platin", "Diamant", "Champion", "Grand Champion"
BASIS = ("Basis", "Saison 2026")
WM = ("Special", "Weltmeister 2026")
WM2 = ("Special", "2v2-Weltmeister 2026")
WM1 = ("Special", "1v1-Weltmeister 2026")
ROOKIE = ("Rookie", "Rookie 2026")
COACH = ("Coach", "Coach 2026")

REGIONS = {
 "EU": [
  ("Karmine Corp", "KC", "3.-4.", [("Vatira","FR",C,BASIS,"Vatira"), ("Atow.","BE",GC,WM2,"Atow"), ("juicy","FR",C,BASIS,"Juicy_(French_Player)")], ("Extra","FR","Extra")),
  ("Gentle Mates", "M8", "7.-8.", [("Archie","GB-ENG",D,BASIS,"Archie"), ("nass","MA",GC,WM1,"Nass"), ("Oski","PL",P,BASIS,"Oski")], ("Snaski","DK","Snaski")),
  ("Team Vitality", "VIT", "9.-12.", [("zen","FR",GC,WM2,"Zen"), ("ExoTiiK","FR",P,BASIS,"ExoTiiK"), ("stizzy","ES",P,BASIS,"Stizzy")], ("Eversax","BE","Eversax")),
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
  ("Team Falcons", "FLCN", "1.", [("Rw9","SA",GC,WM,"Rw9"), ("Kiileerrz","SA",GC,WM,"Kiileerrz"), ("dralii","MA",GC,WM,"Dralii")], ("d7oom-24","SA","D7oom-24")),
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

cards = []
for region, teams in REGIONS.items():
    rows = []
    for team, kuerzel, platz, players, coach in teams:
        for tag, nation, rarity, (edition, etext), slug in players:
            rows.append((tag, nation, rarity, edition, etext, slug, team, kuerzel, platz))
    for team, kuerzel, platz, players, coach in teams:
        if coach:
            tag, nation, slug = coach
            rows.append((tag, nation, S, COACH[0], COACH[1], slug, team, kuerzel, platz))
    total = len(rows)
    for i, (tag, nation, rarity, edition, etext, slug, team, kuerzel, platz) in enumerate(rows, 1):
        cid = f"{region.lower()}-{i:03d}"
        foto = FOTO.get(tag)
        cards.append({
            "id": cid,
            "nummer": f"{region} {i:03d}/{total:03d}",
            "gamertag": tag,
            "nation": nation,
            "region": region,
            "team": team,
            "teamKuerzel": kuerzel,
            "seltenheit": rarity,
            "edition": edition,
            "editionText": etext,
            "bild": f"assets/photos/{cid}.jpg",
            "bildQuelle": LP + (foto[0] if foto else slug),
            "bildUrheber": foto[1] if foto else "",
            "saison": 2026,
            "worlds2026": platz,
        })

out = {
    "stand": "RLCS 2026 World Championship, Kader laut Liquipedia (abgerufen am 11.12.2026)",
    "hinweis": "bild zeigt auf assets/photos/<id>.jpg. Fehlt die Datei, zeigt die Karte den Spielfeld-Hintergrund. bildQuelle ist die Seite, auf der ein passendes Foto zu finden ist. Fotos sind urheberrechtlich geschützt: nur privat nutzen, für eine Veröffentlichung Erlaubnis einholen oder tauschen.",
    "karten": cards,
}
path = pathlib.Path(__file__).resolve().parent.parent / "data" / "players.json"
path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
from collections import Counter
print(len(cards), "Karten", dict(Counter(c["seltenheit"] for c in cards)))
for tag in ["Rw9","Vatira","BeastMode","yANXNZ","Torsos","Sphinx","gunz","zen"]:
    c = next(c for c in cards if c["gamertag"]==tag); print(c["id"], c["nummer"], tag, c["seltenheit"], c["editionText"])
