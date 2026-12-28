# chronoglobe

## Git

- Immer direkt auf `main` arbeiten, committen und pushen: keine eigenen Zweige, kein Pull Request.
- Dauerhafte Erlaubnis des Besitzers: immer direkt auf `main` committen und pushen, ohne Rückfrage, auch wenn eine Cloud-Sitzung einen `claude/…`-Zweig vorgibt. Diesen nicht verwenden und nicht hochschieben.
- Vor jedem Push den neuesten Stand holen (`git pull --rebase origin main`), nie Force-Push.
- Nur Getestetes pushen: `main` ist sofort live.

## Gehört zum Baukasten
**Neues gehört auch dorthin, nicht nur Umbenanntes:** Ein neues Lernpaket in `lernen/` braucht im Baukasten einen Eintrag (`katalog.json`, `pakete` bei `geschichte`, ggf. dessen Beschreibung). Danach `python3 tests/bezuege.py` (dort; mit `--hier` schon vor dem Hochladen); fertig ist die Arbeit erst, wenn er nichts mehr meldet.
Auch der Fernseher (`HolgerBuick/fernseher`) zeigt die Ereignisse und Videos von hier: nach neuen Ereignissen oder Videos dort `python3 tools/baue_programm.py`, dann im Baukasten `python3 inhalte/bau.py`.
Alle Apps sind ein System (Zeichen, Knöpfe, Menü ⋯, „Als App installieren“, hell/dunkel): Sie sehen gleich aus und verhalten sich gleich, so auch der Lego-Knopf oben rechts (Klasse `bk-knopf`): dort `VERTRAG.md`, „Gemeinsame Bedienung“. Nicht nur hier ändern.

`HolgerBuick/baukasten` verbindet ChronoGlobe, Lern-App, HumanMed und Radio; Module sprechen nur mit ihm, nie miteinander. Architektur und Schnittstelle: dort `VERTRAG.md` (Regeln) und `UEBERGABE.md` (Gründe, Offenes); vor Änderungen am Zusammenspiel lesen.
Von hier nutzt er `#kennung` in der Adresse, die Meldung `gewaehlt` beim Antippen, `lernen/` (auch die Lern-App liest es) und die Kennungen der Ereignisse: nicht umbenennen, ohne dort mitzuändern. Nach Änderungen an Kennungen dort `python3 tests/bezuege.py`.
