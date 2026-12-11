# World Cards

Sammelkartenspiel im Browser mit Pro-Spielern aus allen sieben RLCS-Regionen. Privates, inoffizielles Fanprojekt ohne Verbindung zu Psyonix, Epic Games oder den Teams.

Stand: Schritt 1, die Karten. Pack-Opening, Album und die restliche Website folgen.

## Ansehen

Die Vorschau lädt die Spielerdaten per `fetch`, deshalb braucht sie einen kleinen lokalen Server:

```
npx serve .
```

Dann die angezeigte Adresse öffnen. Oben stehen die sieben Seltenheiten zum Kippen, darunter alle Karten der Saison.

## Eigene Fotos

In der Vorschau unter „Deine Fotos“ auf „Ordner wählen“ oder „Fotos wählen“ tippen. Jedes Bild landet automatisch auf der passenden Karte und bleibt in diesem Browser gespeichert (IndexedDB). Es wird nichts hochgeladen, und im Repo liegen keine Fotos.

So müssen die Dateien heißen:

| Dateiname | Karte |
| --- | --- |
| `zen.jpg` | Gamertag. Groß- und Kleinschreibung, Punkte und Leerzeichen sind egal (`m0nkey_m00n.png`, `Atow.jpg`) |
| `eu-007.jpg` | Kartennummer aus `data/players.json` (Feld `id`). Die sicherste Variante |
| `RLCS_2026_World_Championship_Aleksander_Jachimiak_zen.jpg` | Längere Namen gehen auch, solange der Gamertag als eigenes Wort darin steht |

- Ein neues Foto für dieselbe Karte ersetzt das alte.
- Große Bilder werden beim Einlesen auf höchstens 1200 Pixel verkleinert. Freisteller als PNG behalten ihre Transparenz und stehen dann vor dem Spielfeld-Hintergrund.
- Am Handy vergibt die Foto-Mediathek oft eigene Namen wie `IMG_1234.jpeg`. Dann die Bilder über die Dateien-App wählen, dort bleiben die Namen erhalten.
- Die Fotos hängen am Browser und an der Adresse der Seite. Auf einem anderen Gerät oder in einem anderen Browser einmal neu wählen.
- In `data/players.json` steht bei jeder Karte unter `bildQuelle` eine Seite, auf der ein passendes Foto zu finden ist. Diese Fotos sind urheberrechtlich geschützt: Bevor das Spiel öffentlich wird, braucht jedes Foto eine Erlaubnis.

## Aufbau

| Pfad | Inhalt |
| --- | --- |
| `css/card.css` | Die Karte: Aufbau, sieben Seltenheiten, Lichtreflex |
| `css/fonts.css` | Schrift Anybody |
| `js/card.js` | Karte aus den Daten bauen, Kippen mit Maus, Finger oder Lagesensor |
| `js/photos.js` | Eigene Fotos: per Dateiname zuordnen und im Browser speichern |
| `data/players.json` | Eine Zeile pro Karte (79 Karten, Kader der Worlds 2026) |
| `tools/build_players.py` | Erzeugt `data/players.json`. Seltenheiten und Editionen hier pflegen |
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

- Das Neigen über den Lagesensor (`WorldCards.enableGyro`) konnte bisher auf keinem echten Handy geprüft werden.
- „Ordner wählen“ ist nur mit einer nachgestellten Auswahl getestet, nicht mit dem echten Ordner-Dialog. „Fotos wählen“, das Speichern und das Entfernen sind im Browser getestet.
