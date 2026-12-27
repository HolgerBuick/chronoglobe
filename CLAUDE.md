# chronoglobe

## Git

- Immer direkt auf `main` arbeiten, committen und pushen: keine eigenen Zweige, kein Pull Request.
- Vor jedem Push den neuesten Stand holen (`git pull --rebase origin main`), nie Force-Push.
- Nur Getestetes pushen: `main` ist sofort live.

## Gehört zum Baukasten
**Neues gehört auch dorthin, nicht nur Umbenanntes:** Ein neues Lernpaket in `lernen/` braucht im Baukasten einen Eintrag (`katalog.json`, `pakete` bei `geschichte`, ggf. dessen Beschreibung). Danach `python3 tests/bezuege.py` (dort; mit `--hier` schon vor dem Hochladen); fertig ist die Arbeit erst, wenn er nichts mehr meldet.
Der Knopf 🧱 oben rechts (Klasse `bk-knopf`) sieht in allen Apps gleich aus und verhält sich gleich: dort `VERTRAG.md`, „Gemeinsame Bedienung“. Nicht nur hier ändern.

`HolgerBuick/baukasten` verbindet ChronoGlobe, Lern-App, HumanMed und Radio; Module sprechen nur mit ihm, nie miteinander. Architektur und Schnittstelle: dort `VERTRAG.md` (Regeln) und `UEBERGABE.md` (Gründe, Offenes); vor Änderungen am Zusammenspiel lesen.
Von hier nutzt er `#kennung` in der Adresse, die Meldung `gewaehlt` beim Antippen, `lernen/` (auch die Lern-App liest es) und die Kennungen der Ereignisse: nicht umbenennen, ohne dort mitzuändern. Nach Änderungen an Kennungen dort `python3 tests/bezuege.py`.
