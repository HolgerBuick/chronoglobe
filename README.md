# ChronoGlobe

Globus mit Zeitleiste: Schlachten der Weltgeschichte mit passendem YouTube-Video.

## Aufbau

- `index.html` – die fertige Seite (wird erzeugt, nicht von Hand ändern)
- `src/schlachten.csv` – Jahr, Name, Koordinaten, Krieg, Text, Video-ID
- `src/videos.json` – Titel und Kanal je Video
- `src/app.html` – Oberfläche

## Bauen

    npm ci
    python3 build.py

## Neue Videos suchen

`suche.py` schreibt Kandidaten nach `kandidaten.json`. Dafür braucht es einen Schlüssel
für die YouTube Data API v3 in der Umgebungsvariable `YT_KEY`. Schlüssel nie einchecken.

## Hinweise

Die Videos sind nach Titel und Kanal ausgewählt und nicht inhaltlich geprüft.
Sie gehören ihren jeweiligen Urhebern.

Verwendet: [globe.gl](https://github.com/vasturiano/globe.gl) (MIT), Erdtextur aus
[three-globe](https://github.com/vasturiano/three-globe), Ländergrenzen aus
[world-atlas](https://github.com/topojson/world-atlas) (Natural Earth).
