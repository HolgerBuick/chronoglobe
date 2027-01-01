# ChronoGlobe

Globus mit Zeitleiste: Ereignisse der Weltgeschichte in elf Kategorien, mit Bild und Text. Videos dazu zeigt der [Fernseher](https://github.com/HolgerBuick/fernseher).
Installierbar als App, als Datei herunterladbar, jedes Ereignis hat einen eigenen Link.

Live: https://holgerbuick.github.io/chronoglobe/

## Aufbau

- `index.html` – die fertige Seite (wird erzeugt, nicht von Hand ändern)
- `src/ereignisse.csv` – Jahr, Name, Koordinaten, Kategorie, Thema, Text
- `src/app.html` – Oberfläche
- `manifest.webmanifest`, `sw.js`, `icon*` – für die Installation

## Bauen

    npm ci
    python3 build.py

## Hinweise

Verwendet: [globe.gl](https://github.com/vasturiano/globe.gl) (MIT), Küsten und Ländergrenzen aus
[world-atlas](https://github.com/topojson/world-atlas) (Natural Earth).

## Die Karte
Der Globus ist eine gemalte Karte, kein Satellitenbild: Meer, Land, darauf die Reiche des Jahres (oder die Länderfarben).
Wo es kein Reich gab, bleibt die Landfläche. Küsten und heutige Länder: [world-atlas](https://github.com/topojson/world-atlas)
1:50 Mio (Natural Earth), fest in `index.html`. Herangezoomt liegt über dem Blickfeld ein eigenes Stück Kugel in
Bildschirmauflösung (`src/app.html`, „Nahbild“), so bleiben Küsten und Grenzen scharf.

## Historische Grenzen

`grenzen/` zeigt für jedes Jahr den Stand am 31. Dezember: bis 1699 aus
[Cliopatria](https://github.com/Seshat-Global-History-Databank/cliopatria) (CC BY 4.0), ab 1700 aus
[OpenHistoricalMap](https://www.openhistoricalmap.org) (CC0), Lücken dort füllt Cliopatria.
Die Daten sind vereinfacht; Kleinststaaten, die dabei wegfallen, ergänzt `zwerge.py` aus Natural Earth 1:10 Mio (Jahre von Hand gesetzt). Deutsche Namen kommen aus OpenHistoricalMap, Wikidata und `src/reiche_de.json`.
Neu erzeugen: `npm ci && pip install osmium shapely && python3 grenzen.py`.

## Völker und Kulturen

Wo die Grenzdaten kein Reich kennen, zeigt `voelker/` Völker und Kulturen, blass und gestrichelt, nur ungefähr und nur zu einzelnen Ständen
(der letzte, der nicht nach dem Jahr liegt). Quelle: [historical-basemaps](https://github.com/aourednik/historical-basemaps), **GPL-3.0**; das gilt auch für die Dateien in `voelker/`.
Neu erzeugen: `python3 voelker.py` (nach `grenzen.py`). Deutsche Namen: `src/voelker_de.json`.

## Speicher auf dem Gerät

Datendateien (`punkte/`, `ebenen/`, `grenzen/`, `voelker/`, `schlachten/`) holt die App einmal und behält sie (`sw.js`).
`build.py` schreibt den Stand jeder Datei in `index.html`; nur eine geänderte wird neu geholt. **Nach jeder Änderung an Datendateien deshalb `python3 build.py` laufen lassen**, sonst bleibt auf den Geräten der alte Stand.

## Sprachen

Deutsch und Englisch, umschaltbar in der App oder per `?lang=en`. Englische Texte: `src/ereignisse_en.csv`.

## Länderdaten und Feldzüge

`python3 daten.py` holt Bevölkerung, BIP pro Kopf, CO₂ und Strom pro Kopf nach `ebenen/`
([Our World in Data](https://github.com/owid/co2-data), [energy-data](https://github.com/owid/energy-data), CC BY 4.0; BIP aus dem Maddison-Projekt)
und die Welttemperatur ([NASA GISTEMP](https://github.com/datasets/global-temp)).
Lebenserwartung, Kindersterblichkeit, Lese- und Schreibfähigkeit, Stadtbevölkerung, Kalorien, Kinder pro Frau, Schuljahre und Körpergröße kommen aus dem Archiv [owid-datasets](https://github.com/owid/owid-datasets) (Gapminder, UN, Clio Infra u. a.).
Die Feldzüge in `src/feldzuege.json` sind grobe, von Hand gesetzte Routen.

## Oberfläche

Drei Bereiche, **Ereignisse**, **Länder** (nur die Reiche des Jahres mit ihren Namen, soweit sie hineinpassen) und **Länderdaten**, mit demselben Gerüst: eine Leiste (am Rechner links, am Handy als Blatt unten) mit einer Zeile aus Bereichsschalter (drei Zeichen) und Auswahlfeld und darunter dem Inhalt; die Zeitleiste unter dem Globus, darin auch das gewählte Jahr (Antippen: Jahr eingeben, dazu Zeitalter, Grenzstand und Welttemperatur) – über der Karte liegt kein Feld; oben rechts Suche, Konsole und Menü ⋯. Ein angetipptes Ereignis liegt an der Stelle der Liste. Ereignisse stehen als Marken auf einer eigenen Fläche über dem Globus: Was zu dicht läge, wird gebündelt (Anzahl, Ring in den Anteilen der Kategorien); Antippen eines Bündels listet alles darunter an der Stelle der Liste. Neue Funktionen in dieses Gerüst einfügen: keine weiteren Knopfreihen, keine Emojis, Zeichen als Linien-SVG.

## Zeitabschnitt und Zeitreise

Es gibt nichts einzustellen. Gezeigt wird das gewählte Jahr mit den Jahren davor und danach; wie viele, richtet sich nur nach dem Alter (`halb`): ab 1900 ±2 Jahre, ab 1800 ±5, ab 1500 ±10, ab 500 ±25, ab 500 v. Chr. ±50, davor ±100. Alle Punkte des Abschnitts sind gleich kräftig; was genau ins Jahr fällt, liegt obenauf. Die Zeitreise springt Abschnitt für Abschnitt (alle 1,2 s) und lässt den Globus, wo er steht: drehen und zoomen bleibt Sache des Betrachters. Die Pfeile gehen Jahr für Jahr.

Während der Globus gedreht oder gezoomt wird, wird nichts neu gemalt (`kugelBewegt`); Grenzen und Nahbild kommen nach, sobald er ruht.

## Länderdaten

Auswahlfeld mit allen Karten nach Themen, darunter Farbskala, Weltwert und Rangliste. Bis zu acht Länder lassen sich wählen, auf dem Globus oder in der Rangliste; die Tafel klappt dabei nicht auf. Ihre Rahmen und die Zahlen auf den Ländern liegen auf der Fläche über dem Globus (eine Auswahl malt das Erdbild nicht neu); eine Zahl steht nur da, wo das Land auf dem Bildschirm groß genug für sie ist. Die gewählten stehen mit fester Farbe im Liniendiagramm (Achsen, Werte beim Überfahren, Antippen stellt das Jahr); ein einzelnes Land zeigt dazu alle seine Kennzahlen. Der Regler reicht dann nur über die Jahre mit Daten; die Balken darüber zeigen, für wie viele Länder es je Jahr Werte gibt. Jede Karte hat eine Adresse (`#karte-geburten`, `#karte-rel_i`) und steht auch in der Suche. Neue Karte: Datei in `ebenen/`, dann in `src/app.html` in `THEMEN`, `KARTE_INFO`, `SKALEN` und `TEXTE` eintragen.

## Religionen

`src/religionen.json` gibt je heutigem Land an, ab welchem Jahr welche Religion vorherrschte und welche daneben bedeutend war, dazu Wege der Ausbreitung. Alles von Hand gesetzt und nur eine grobe Näherung. `python3 religion.py` ordnet nach jedem Lauf von `wikidata.py` die Einträge der Kategorie Glaube über Wikidata (P140) einer Religion zu (`punkte/religion.json`).

## Daten von Wikidata

Neben den ausgewählten Ereignissen (in der App mit ★) zeigt die App rund 68.000 Einträge von [Wikidata](https://www.wikidata.org) (CC0): Schlachten, Kriege, frühere Reiche, Tempel, Bands, Revolutionen, Naturkatastrophen, Expeditionen, Bauwerke, Städte, Erfindungsorte wie Universitäten und Sternwarten, Kirchen, Gemälde, Skulpturen, Raumflüge, Verträge, Attentate, Nationalparks, Bahnhöfe, Olympische Spiele und die Geburtsorte bekannter Menschen.

- `python3 wikidata.py` holt sie nach `punkte/<kategorie>.json`. Welche Arten geholt werden und wie bekannt ein Eintrag sein muss, steht oben im Skript.
- `python3 zusatz.py` holt zu den Einträgen Todesjahr und Sterbeort, Nobelpreise, UNESCO-Welterbe und den Namen des Bildes bei Wikimedia Commons nach `punkte/zusatz.json`. Nach jedem Lauf von `wikidata.py` erneut aufrufen; Vorhandenes wird übernommen.
- `abfrage.py` ist die gemeinsame Abfrage an Wikidata.
- `python3 schlachten.py` holt Beteiligte und Opferzahlen der Schlachten.
- In „Alle Kategorien“ kommen auf den Globus nur Einträge mit mindestens 10 Wikipedia-Sprachen, Geburtsorte erst ab 50; die einzelne Kategorie zeigt alle. Die Liste nimmt die bekanntesten, gerecht auf die Kategorien verteilt. Die Suche findet alle, auch unter anderen Namen („Mauerfall“). Diese Namen stehen nur in den Büchern (`synonyms.txt` in `colab-knowledge-graph/buecher`), `regal.py` bringt sie beim Bauen mit: Nach einer Änderung dort hier neu bauen.
- Beim Anklicken kommt die Einleitung direkt von Wikipedia und das Bild von Wikimedia Commons (sonst von Wikipedia). Die Bilder haben jeweils eigene Lizenzen; die App verlinkt die Seite mit Urheber und Lizenz.
- Die Daten sind nicht geprüft: Jahre und Orte können bei Wikidata falsch oder nur ungefähr sein.

## Videos und Kennungen
Hier stehen keine Videos. Sie liegen im Fernseher (`videos.json`, `videos_gefunden.json`), je Eintrag unter seiner Kennung: `buch/id` bei Ereignissen aus dem Regal, sonst `chronoglobe/` und das, was in der Adresse hinter `#` steht (`chronoglobe/pyramiden-von-gizeh`, `chronoglobe/q19024`).
ChronoGlobe meldet jeden angetippten Eintrag unter dieser Kennung an die Konsole; der Fernseher zeigt dann das Video dazu. Bei Ereignissen aus `src/ereignisse.csv` entsteht sie aus dem deutschen Namen: Wer ihn ändert, zieht die Kennung im Fernseher nach.

## Naturgewalten und Konflikte

- `python3 noaa.py` holt Erdbeben, Vulkanausbrüche und Tsunamis von [NOAA NCEI](https://www.ngdc.noaa.gov/hazard/) (gemeinfrei).
- `python3 weitere.py` macht daraus `punkte/noaa.json` und fügt Konflikte seit 1989 hinzu: `punkte/ucdp.json` und `ebenen/kriegstote.json` aus dem [UCDP Georeferenced Event Dataset](https://ucdp.uu.se/downloads/) (CC BY 4.0). Ein Punkt steht für eine Region, ein Jahr und zwei Gegner mit mindestens 100 Toten.

## Ausgang der Schlachten

`python3 dbpedia.py` liest die Infoboxen der englischen Wikipedia über [DBpedia](https://www.dbpedia.org) (CC BY-SA), langsam und in Etappen; ein neuer Aufruf macht weiter. `python3 ausgang.py` schreibt daraus `schlachten/ausgang.json` (ebenfalls CC BY-SA). Was sich nicht sicher übersetzen lässt, bleibt englisch und ist so gekennzeichnet.

## Bücher aus dem gemeinsamen Regal

Die verbundenen Ereignisse (Jahr, Ort, Thema, Text, Ursachen und Folgen, deutsch und englisch) stehen im gemeinsamen Regal,
Projekt [colab-knowledge-graph](https://github.com/HolgerBuick/colab-knowledge-graph), Ordner `buecher/` (Regeln dort in `README.md`). ChronoGlobe hat keine eigenen Bücher.
`regal.py` (läuft in `build.py` mit) trägt aus jedem Buch ein, was Jahr und Ort hat. Nach einer Änderung im Regal: dort `python3 buecher/bauen.py`, hier `python3 build.py`.
Die `id` eines Ereignisses nie ändern: Links und Lernstand hängen daran. Auf dem Globus ist sie über alle Bücher hinweg einmalig.
Ereignisse ab 1900 tragen ein Feld `radio` (Jahr oder Moment der [Radio-Zeitmaschine](https://github.com/HolgerBuick/radiotimemachine)), damit die Konsole das passende Radio dazu öffnen kann.
