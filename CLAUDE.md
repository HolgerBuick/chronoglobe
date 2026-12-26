# chronoglobe

## Git

- Immer direkt auf `main` arbeiten, committen und pushen: keine eigenen Zweige, kein Pull Request.
- Vor jedem Push den neuesten Stand holen (`git pull --rebase origin main`), nie Force-Push.
- Nur Getestetes pushen: `main` ist sofort live.

## Gehört zum Baukasten

`HolgerBuick/baukasten` verbindet ChronoGlobe, Lern-App, HumanMed und Radio; Module sprechen nur mit ihm, nie miteinander. Architektur und Schnittstelle: dort `VERTRAG.md` (Regeln) und `UEBERGABE.md` (Gründe, Offenes); vor Änderungen am Zusammenspiel lesen.
Von hier nutzt er `#kennung` in der Adresse, die Meldung `gewaehlt` beim Antippen, `lernen/` (auch die Lern-App liest es) und die Kennungen der Ereignisse: nicht umbenennen, ohne dort mitzuändern. Nach Änderungen an Kennungen dort `python3 tests/bezuege.py`.
