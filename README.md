# ChronoGlobe

Globus mit Zeitleiste: Ereignisse der Weltgeschichte in elf Kategorien, mit passendem YouTube-Video.
Installierbar als App, als Datei herunterladbar, jedes Ereignis hat einen eigenen Link.

Live: https://holgerbuick.github.io/chronoglobe/

## Kino
Das Fenster zu einem Eintrag lässt sich auf die ganze Fläche ziehen (⛶ oder „Im Kino ansehen“): großes Video, daneben Jahr, Titel, Bild und Texte, darunter das „Programm“ der Videos aus der Liste, auf Wunsch nacheinander. `?ansicht=kino#kennung` öffnet gleich so (ohne Vollbild); so zeigt es der Baukasten.

## Aufbau

- `index.html` – die fertige Seite (wird erzeugt, nicht von Hand ändern)
- `src/ereignisse.csv` – Jahr, Name, Koordinaten, Kategorie, Thema, Text, Video-ID
- `src/videos.json` – Titel (und Kanal, falls bekannt) je Video
- `src/app.html` – Oberfläche
- `manifest.webmanifest`, `sw.js`, `icon*` – für die Installation

## Bauen

    npm ci
    python3 build.py

## Neue Videos suchen

`suche.py` schreibt Kandidaten nach `kandidaten.json`. Dafür braucht es einen Schlüssel
für die YouTube Data API v3 in der Umgebungsvariable `YT_KEY`. Schlüssel nie einchecken.

## Hinweise

Die Videos sind nach Titel und Kanal bzw. Suchtreffer ausgewählt und nicht inhaltlich geprüft.
Sie gehören ihren jeweiligen Urhebern.

Verwendet: [globe.gl](https://github.com/vasturiano/globe.gl) (MIT), Erdtextur aus
[three-globe](https://github.com/vasturiano/three-globe), Ländergrenzen aus
[world-atlas](https://github.com/topojson/world-atlas) (Natural Earth).

## Historische Grenzen

`grenzen/` zeigt für jedes Jahr den Stand am 31. Dezember: bis 1699 aus
[Cliopatria](https://github.com/Seshat-Global-History-Databank/cliopatria) (CC BY 4.0), ab 1700 aus
[OpenHistoricalMap](https://www.openhistoricalmap.org) (CC0), Lücken dort füllt Cliopatria.
Die Daten sind vereinfacht. Deutsche Namen kommen aus OpenHistoricalMap, Wikidata und `src/reiche_de.json`.
Neu erzeugen: `npm ci && pip install osmium shapely && python3 grenzen.py`.

## Sprachen

Deutsch und Englisch, umschaltbar in der App oder per `?lang=en`. Englische Texte: `src/ereignisse_en.csv`.

## Länderdaten und Feldzüge

`python3 daten.py` holt Bevölkerung, BIP pro Kopf, CO₂ und Strom pro Kopf nach `ebenen/`
([Our World in Data](https://github.com/owid/co2-data), [energy-data](https://github.com/owid/energy-data), CC BY 4.0; BIP aus dem Maddison-Projekt)
und die Welttemperatur ([NASA GISTEMP](https://github.com/datasets/global-temp)).
Lebenserwartung, Kindersterblichkeit, Lese- und Schreibfähigkeit, Stadtbevölkerung, Kalorien, Kinder pro Frau, Schuljahre und Körpergröße kommen aus dem Archiv [owid-datasets](https://github.com/owid/owid-datasets) (Gapminder, UN, Clio Infra u. a.).
Die Feldzüge in `src/feldzuege.json` sind grobe, von Hand gesetzte Routen.

## Religionen

`src/religionen.json` gibt je heutigem Land an, ab welchem Jahr welche Religion vorherrschte und welche daneben bedeutend war, dazu Wege der Ausbreitung. Alles von Hand gesetzt und nur eine grobe Näherung. `python3 religion.py` ordnet nach jedem Lauf von `wikidata.py` die Einträge der Kategorie Glaube über Wikidata (P140) einer Religion zu (`punkte/religion.json`).

## Daten von Wikidata

Neben den ausgewählten Ereignissen (mit Video, in der App mit ★) zeigt die App rund 68.000 Einträge von [Wikidata](https://www.wikidata.org) (CC0): Schlachten, Kriege, frühere Reiche, Tempel, Bands, Revolutionen, Naturkatastrophen, Expeditionen, Bauwerke, Städte, Erfindungsorte wie Universitäten und Sternwarten, Kirchen, Gemälde, Skulpturen, Raumflüge, Verträge, Attentate, Nationalparks, Bahnhöfe, Olympische Spiele und die Geburtsorte bekannter Menschen.

- `python3 wikidata.py` holt sie nach `punkte/<kategorie>.json`. Welche Arten geholt werden und wie bekannt ein Eintrag sein muss, steht oben im Skript.
- `python3 zusatz.py` holt zu den Einträgen Todesjahr und Sterbeort, Nobelpreise, UNESCO-Welterbe und den Namen des Bildes bei Wikimedia Commons nach `punkte/zusatz.json`. Nach jedem Lauf von `wikidata.py` erneut aufrufen; Vorhandenes wird übernommen.
- `abfrage.py` ist die gemeinsame Abfrage an Wikidata.
- `python3 schlachten.py` holt Beteiligte und Opferzahlen der Schlachten.
- Auf dem Globus erscheinen die bekanntesten Einträge des gewählten Zeitraums, gerecht auf die Kategorien verteilt. Die Suche findet alle.
- Beim Anklicken kommt die Einleitung direkt von Wikipedia und das Bild von Wikimedia Commons (sonst von Wikipedia). Die Bilder haben jeweils eigene Lizenzen; die App verlinkt die Seite mit Urheber und Lizenz.
- Die Daten sind nicht geprüft: Jahre und Orte können bei Wikidata falsch oder nur ungefähr sein.

## Videos zu den Wikidata-Einträgen
`python3 videos.py` liest die Uploadlisten bekannter Doku-Kanäle über die YouTube Data API (1 Einheit je 50 Videos) und ordnet Titel den Einträgen zu. Ergebnis: `punkte/videos.json`. Die Zuordnung ist automatisch, einzelne Treffer können danebenliegen. Von Hand gewählte englische Videos der ausgewählten Ereignisse stehen in `src/videos_en.json`, deutsche für die Ereignisse der Lernpakete in `src/videos_de.json`.

## Naturgewalten und Konflikte

- `python3 noaa.py` holt Erdbeben, Vulkanausbrüche und Tsunamis von [NOAA NCEI](https://www.ngdc.noaa.gov/hazard/) (gemeinfrei).
- `python3 weitere.py` macht daraus `punkte/noaa.json` und fügt Konflikte seit 1989 hinzu: `punkte/ucdp.json` und `ebenen/kriegstote.json` aus dem [UCDP Georeferenced Event Dataset](https://ucdp.uu.se/downloads/) (CC BY 4.0). Ein Punkt steht für eine Region, ein Jahr und zwei Gegner mit mindestens 100 Toten.

## Ausgang der Schlachten

`python3 dbpedia.py` liest die Infoboxen der englischen Wikipedia über [DBpedia](https://www.dbpedia.org) (CC BY-SA), langsam und in Etappen; ein neuer Aufruf macht weiter. `python3 ausgang.py` schreibt daraus `schlachten/ausgang.json` (ebenfalls CC BY-SA). Was sich nicht sicher übersetzen lässt, bleibt englisch und ist so gekennzeichnet.

## Lernpakete

`lernen/*.txt` ist die Quelle der verbundenen Ereignisse (Jahr, Ort, Thema, Text, Ursachen und Folgen, deutsch und englisch).
`lernen/bauen.py` (läuft in `build.py` mit) macht daraus zweierlei: Einträge auf dem Globus und die Dateien `lernen/*.json`
für die [Lern-App](https://github.com/HolgerBuick/colab-knowledge-graph), die `lernen/index.json` als Katalog liest.
Die `id` eines Ereignisses nie ändern: Links und Lernstand hängen daran. Sie ist über alle Pakete hinweg einmalig.
Ereignisse ab 1900 tragen ein Feld `radio` (Jahr oder Moment der [Radio-Zeitmaschine](https://github.com/HolgerBuick/radiotimemachine)), damit der Baukasten das passende Radio dazu öffnen kann.
