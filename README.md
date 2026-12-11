# World Cards

Sammelkartenspiel im Browser mit Pro-Spielern aus allen sieben RLCS-Regionen. Privates, inoffizielles Fanprojekt ohne Verbindung zu Psyonix, Epic Games oder den Teams.

Stand: Schritt 1, die Karten. Pack-Opening, Album und die restliche Website folgen.

## Ansehen

Die Vorschau lädt die Spielerdaten per `fetch`, deshalb braucht sie einen kleinen lokalen Server:

```
npx serve .
```

Dann die angezeigte Adresse öffnen. Oben stehen die sieben Seltenheiten zum Kippen, darunter alle Karten der Saison.

## Aufbau

| Pfad | Inhalt |
| --- | --- |
| `css/card.css` | Die Karte: Aufbau, sieben Seltenheiten, Lichtreflex |
| `css/fonts.css` | Schrift Anybody |
| `js/card.js` | Karte aus den Daten bauen, Kippen mit Maus, Finger oder Lagesensor |
| `data/players.json` | Eine Zeile pro Karte (79 Karten, Kader der Worlds 2026) |
| `tools/build_players.py` | Erzeugt `data/players.json`. Seltenheiten und Editionen hier pflegen |
| `assets/photos/` | Spielerfotos, benannt nach Karten-ID |
| `assets/flags/` | Flaggen (flag-icons, MIT) |
| `assets/fonts/` | Anybody (SIL Open Font License) |
| `index.html` | Vorschauseite |

## Die Karte

- Format 5:7. Alle Maße hängen an der Kartenbreite, die Karte funktioniert von der Albumkachel bis zur Großansicht.
- Seltenheit erkennt man am Material des Rahmens und am Licht: Bronze matt, Silber gebürstet, Gold glänzend, Platin kühl, Diamant mit Glitzer, Champion mit Holo, das beim Kippen wandert, Grand Champion mit animiertem Rahmen und leuchtendem Bild.
- Die Balken oben links zeigen die Stufe zusätzlich als Zahl von eins bis sieben, damit man sie auch ohne Farbe erkennt.
- Das Holo ist ein Gradnetz aus Längen- und Breitenkreisen, passend zu „World“.
- Das Bildfenster hat die Form eines Spielfelds. Ohne Foto sieht man Mittellinie und Mittelkreis.
- Der Gamertag wird automatisch auf die Breite eingepasst (`WorldCards.fitTag`).

```js
const karte = WorldCards.render(zeileAusPlayersJson);
WorldCards.enableTilt(karte);
container.appendChild(karte);
WorldCards.fitTag(karte);
```

## Spielerdaten

Kader der RLCS 2026 World Championship laut Liquipedia, abgerufen am 11.12.2026. Die Seltenheit ist von Hand nach dem Abschneiden bei den Worlds verteilt. Zum Ändern `tools/build_players.py` anpassen und ausführen:

```
python3 tools/build_players.py
```

## Noch nicht getestet

Das Neigen über den Lagesensor (`WorldCards.enableGyro`) konnte bisher auf keinem echten Handy geprüft werden.
