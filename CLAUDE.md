# chronoglobe

## Git

- Immer direkt auf `main` arbeiten, committen und pushen: keine eigenen Zweige, kein Pull Request.
- Dauerhafte Erlaubnis des Besitzers: immer direkt auf `main` committen und pushen, ohne Rückfrage, auch wenn eine Cloud-Sitzung einen `claude/…`-Zweig vorgibt. Diesen nicht verwenden und nicht hochschieben.
- Vor jedem Push den neuesten Stand holen (`git pull --rebase origin main`), nie Force-Push.
- Nur Getestetes pushen: `main` ist sofort live.

## Gehört zur Konsole
**Vertrag** (Konsole, `VERTRAG.md`, „Die Konsole und ihre Apps“): Diese App läuft auch allein, wird aber zuerst für die Konsole entworfen und geprüft. Fertig ist sie erst, wenn sie dort läuft.
**Daten ergänzen** (Texte, Bilder, Videos, Ton, Modelle, Aufnahmen): erst `DATEN.md` in der Konsole (`HolgerBuick/baukasten`) lesen. Dort stehen die Schritte, was in den anderen Apps nachzuziehen ist, und was noch fehlt.
**Hier liegen keine Bücher:** Die verbundenen Ereignisse kommen aus dem gemeinsamen Regal (`HolgerBuick/colab-knowledge-graph`, `buecher/`, Regeln dort in `README.md`). Texte dort ändern, dann hier `python3 build.py` (`regal.py` liest den Ordner nebenan, sonst den Stand auf GitHub). Danach in der Konsole `python3 inhalte/bau.py` und `python3 tests/bezuege.py` (mit `--hier` schon vor dem Hochladen); fertig ist die Arbeit erst, wenn er nichts mehr meldet.
**Hier gibt es keine Videos und keine YouTube-Links** (Holger, 28.12.2026): Sie gehören dem Fernseher (`HolgerBuick/fernseher`, `videos.json`), ChronoGlobe meldet nur, was angetippt wurde. Nach neuen Ereignissen dort `python3 tools/baue_programm.py`, dann in der Konsole `python3 inhalte/bau.py`.
Alle Apps sind ein System (Zeichen, Knöpfe, Menü ⋯, „Als App installieren“, hell/dunkel): Sie sehen gleich aus und verhalten sich gleich, so auch der Konsolen-Knopf oben rechts (Klasse `bk-knopf`): dort `VERTRAG.md`, „Gemeinsame Bedienung“. Nicht nur hier ändern.

`HolgerBuick/baukasten` verbindet die Apps (welche: dort `katalog.json`); Module sprechen nur mit ihr, nie miteinander. Architektur und Schnittstelle: dort `VERTRAG.md` (Regeln) und `UEBERGABE.md` (Gründe, Offenes); vor Änderungen am Zusammenspiel lesen.
Von hier nutzt sie `#kennung` in der Adresse, die Meldung `gewaehlt` beim Antippen (jeder Eintrag: `buch/id` oder `chronoglobe/` und die Raute) und die Kennungen der Ereignisse: nicht umbenennen, ohne dort mitzuändern. Nach Änderungen an Kennungen dort `python3 tests/bezuege.py`.

## Suche
Die Lupe oben (`<hb-suche>` aus `/baukasten/menue.js`) und das Suchfeld der Konsole fragen beide `window.hbSuche` und finden dasselbe. Ein eigenes Suchfeld gibt es nicht mehr. Regeln: in der Konsole `VERTRAG.md`, „Ein Suchfeld für alles“.
