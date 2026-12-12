# World Cards

Sammelkartenspiel im Browser mit Pro-Spielern aus allen sieben RLCS-Regionen. Privates, inoffizielles Fanprojekt ohne Verbindung zu Psyonix, Epic Games oder den Teams.

Stand: Schritt 1, die Karten. Pack-Opening, Album und die restliche Website folgen.

## Ansehen

Die Vorschau lädt die Spielerdaten per `fetch`, deshalb braucht sie einen kleinen lokalen Server:

```
npx serve .
```

Dann die angezeigte Adresse öffnen. Oben stehen die fünf Editionen, darunter die Saisons, die acht Ränge und alle Karten mit Filter.

## Die Karte: Edition, Saison, Rang

Jede Karte hat drei Merkmale, die unabhängig voneinander sind.

| Merkmal | Was es bestimmt | Werte |
| --- | --- | --- |
| Edition | Aufbau und Motiv der Karte | Basis, Rookie, Coach, Weltmeister, Legende |
| Saison | Farben und kleine Abwandlungen innerhalb der Edition | Season 1 bis 8, 2021–22, 2022–23, 2024, 2025, 2026 |
| Rang | Rand, Abzeichen mit eigener Form je Rang, Glanz beim Kippen | Bronze, Silber, Gold, Platin, Diamant, Champion, Grand Champion, Supersonic Legend |

Die Editionen:

| Edition | Wer | Design |
| --- | --- | --- |
| Basis | Alle Spieler der Weltmeisterschaft einer Saison | Flutlicht: großes Foto mit schräger Unterkante, kräftiger Balken in der zweiten Saisonfarbe, die Saisonzahl groß hinter dem Namen. Zeigt alle Angaben |
| Rookie | Neulinge bei ihrer ersten Weltmeisterschaft | Aufkleber: leuchtende Karte mit Punktraster, das Foto als schräg geklebter Sticker, Klebestreifen mit „Rookie“, Zackenstern mit der Saison |
| Coach | Trainer der Teams | Ausweis: helle Karte, Farbbalken mit dem Wort „Coach“, Schlitz für das Band, Passfoto |
| Weltmeister | Weltmeister jeder Saison seit 2021–22, dazu die Titel im 2v2 und 1v1 | Pokalnacht, die stärkste Karte: Foto bis zum Rand, Scheinwerfer, Goldregen, goldener Rahmen, Wimpel mit dem Jahr und ein Stern je Spieler im Team. Text: nur der Name |
| Legende | Weltmeister der Seasons 1 bis 8 | Medaille: elfenbeinfarbene Karte, Foto rund in zwei Tönen mit goldenem Ring und Lorbeerkranz, die Season als römische Zahl. Text: Name und Team |

- Je stärker die Edition, desto weniger Text steht auf der Karte.
- Jede Saison hat zwei Farben, und Schrägen werden je Saison gespiegelt. Bei Legenden färbt die Season Tinte und Rahmen.
- Der Rang verändert nur Rand, Abzeichen und Glanz: Bronze matt, Silber und Gold mit Lichtstreif, Platin kühl, Diamant mit Funkeln, Champion mit Regenbogenglanz, Grand Champion mit umlaufendem Lichtrand, Supersonic Legend in Perlmutt mit Funkeln. Das Abzeichen hat je Rang eine eigene Form, vom Schild bis zum Stern.
- Der Glanz liegt als weiche Farbfläche auf der Karte, ohne Linienmuster.
- Bildausschnitt: `bildFokus` an einer Karte (z. B. `"50% 20%"`) legt fest, wo im Foto das Gesicht sitzt.
- Format 5:7. Alle Maße hängen an der Kartenbreite, die Karte funktioniert von der Albumkachel bis zur Großansicht.
- Der Gamertag wird automatisch auf die Breite eingepasst (`WorldCards.fitTag`).

```js
const karte = WorldCards.render(zeileAusPlayersJson);
WorldCards.enableTilt(karte);
container.appendChild(karte);
WorldCards.fitTag(karte);
```

Neue Saison: in `css/card.css` unter „Saisons“ eine Zeile mit zwei Farben ergänzen und in `tools/build_players.py` unter `SAISONS` eintragen. Neue Edition: in `css/card.css` unter „Editionen“ einen Block anlegen, der Name der Edition in den Daten wird klein geschrieben zum Wert von `data-edition`.

## Eigene Fotos

1. In der Vorschau auf eine Karte tippen.
2. Auf „Foto wählen“ tippen und ein Bild vom Handy oder PC aussuchen.
3. Fertig. Das Foto bleibt in diesem Browser gespeichert (IndexedDB).

- Es wird nichts hochgeladen, und im Repo liegen keine Fotos.
- Ein Foto reicht für alle Karten desselben Spielers. Wer für eine einzelne Karte ein anderes Bild will, wählt es dort.
- Am PC geht auch: Bild kopieren und in der großen Ansicht mit Strg+V oder Cmd+V einfügen, oder die Bilddatei auf die Karte ziehen.
- „Foto im Internet suchen“ öffnet die Seite des Spielers (`bildQuelle` in den Daten). Diese Fotos sind urheberrechtlich geschützt: Bevor das Spiel öffentlich wird, braucht jedes Foto eine Erlaubnis.
- Große Bilder werden auf höchstens 1200 Pixel verkleinert. Freisteller als PNG behalten ihre Transparenz.
- Legenden zeigen jedes Foto einfarbig in der Tinte ihrer Season.
- Die Fotos hängen am Browser und an der Adresse der Seite. Auf einem anderen Gerät oder in einem anderen Browser einmal neu wählen.

## Aufbau

| Pfad | Inhalt |
| --- | --- |
| `css/card.css` | Die Karte: Grundgerüst, acht Ränge, Saisons, fünf Editionen |
| `css/fonts.css` | Schrift Anybody |
| `js/card.js` | Karte aus den Daten bauen, Kippen mit Maus, Finger oder Lagesensor |
| `js/photos.js` | Eigene Fotos verkleinern und im Browser speichern |
| `data/players.json` | Eine Zeile pro Karte (121 Karten), dazu die Listen der Ränge, Editionen und Saisons |
| `tools/build_players.py` | Erzeugt `data/players.json`. Kader, Ränge und Editionen hier pflegen |
| `assets/flags/` | Flaggen (flag-icons, MIT, einige selbst gezeichnet) |
| `assets/fonts/` | Anybody (SIL Open Font License) |
| `index.html` | Vorschauseite |

## Spielerdaten

Kader laut Liquipedia, abgerufen am 11.12.2026: die RLCS 2026 World Championship (58 Spieler, 2 Rookies, 19 Coaches) und die Siegerteams aller Weltmeisterschaften seit Season 1.

- `spieler` ist bei allen Karten desselben Menschen gleich (zen hat drei Karten).
- Ränge der Saison 2026 sind von Hand nach dem Abschneiden bei den Worlds verteilt.
- Weltmeister- und Legenden-Karten sind Grand Champion. Supersonic Legend ist, wer zum zweiten Mal oder öfter Weltmeister wurde, und die Weltmeister der laufenden Saison.

Zum Ändern `tools/build_players.py` anpassen und ausführen:

```
python3 tools/build_players.py
```

## Noch nicht getestet

- Das Neigen über den Lagesensor (`WorldCards.enableGyro`) konnte bisher auf keinem echten Handy geprüft werden.
- Die Foto-Auswahl ist im Browser mit Handy-Maßen getestet, nicht auf einem echten Handy. Das Einfügen aus der Zwischenablage ist nur nachgestellt getestet.
