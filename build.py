"""Baut index.html. Aufruf: npm ci && python3 build.py"""
import base64, json, pathlib, subprocess, sys
root = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(root/"lernen")); import bauen; nm = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else root/"node_modules").resolve()
daten = []
lines = (root/"src/ereignisse.csv").read_text(encoding="utf-8").strip().split("\n")[1:]
for l in lines:
    p = l.split(";")
    # Der Text darf selbst Semikolons enthalten
    j, name, lat, lon, kat, thema, text, video = p[:6] + [";".join(p[6:-1]), p[-1]]
    daten.append(dict(jahr=int(j), name=name, lat=float(lat), lon=float(lon), kat=kat, thema=thema, text=text, video=video))
info = json.loads((root/"src/videos.json").read_text(encoding="utf-8"))
for d in daten:
    d.update(info.get(d["video"], {}))
en = {p[0]: p[1:] for p in (l.split(";", 3) for l in (root/"src/ereignisse_en.csv").read_text(encoding="utf-8").strip().split("\n")[1:])}
for d in daten:
    d["en"] = dict(zip(("name", "thema", "text"), en[d["name"]]))
ids = json.loads((root/"src/schlacht_ids.json").read_text(encoding="utf-8"))
wd = {e["q"]: e for e in json.loads((root/"schlachten/alle.json").read_text(encoding="utf-8"))}
for d in daten:
    e = wd.get(ids.get(d["name"]))
    if e:
        d.update({k: e[k] for k in ("q", "b", "t", "wde", "wen") if k in e})
# Ereignisse der Lernpakete (lernen/*.txt); die Dateien für die Lern-App entstehen gleich mit
bauen.main(); bauen.fuer_globus(daten)
# Videos: von Hand gewählt, sonst der Treffer zum Wikidata-Eintrag
hand = json.loads((root/"src/videos_en.json").read_text(encoding="utf-8"))
hand_de = json.loads((root/"src/videos_de.json").read_text(encoding="utf-8"))
auto = json.loads((root/"punkte/videos.json").read_text(encoding="utf-8"))
for d in daten:
    v = hand.get(d["name"]) or auto.get(d.get("q"), {}).get("en")
    if not d["video"] and d["name"] in hand_de: d.update(zip(("video", "titel", "kanal"), hand_de[d["name"]]))
    if not d["video"] and "de" in auto.get(d.get("q"), {}): d.update(zip(("video", "titel", "kanal"), auto[d["q"]]["de"]))
    if v:
        d["en"].update(zip(("video", "titel", "kanal"), v))
daten.sort(key=lambda d: d["jahr"])
js = "const t=require(process.argv[1]+'/topojson-client');const w=require(process.argv[1]+'/world-atlas/countries-110m.json');const c=require(process.argv[1]+'/i18n-iso-countries');c.registerLocale(require(process.argv[1]+'/i18n-iso-countries/langs/de.json'));console.log(JSON.stringify(t.feature(w,w.objects.countries).features.map(f=>{const i=c.numericToAlpha3(f.id);f.properties={en:f.properties.name,de:(i&&c.getName(i,'de'))||f.properties.name,iso:i||null};return f})))"
laender = subprocess.check_output(["node", "-e", js, str(nm)], text=True).strip()
bild = "data:image/jpeg;base64," + base64.b64encode((nm/"three-globe/example/img/earth-blue-marble.jpg").read_bytes()).decode()
lib = (nm/"globe.gl/dist/globe.gl.min.js").read_text().replace("</script", "<\\/script")
html = (root/"src/app.html").read_text(encoding="utf-8")
for k, v in (("/*DATEN*/", json.dumps(daten, ensure_ascii=False)), ("/*FELDZUEGE*/", (root/"src/feldzuege.json").read_text(encoding="utf-8")), ("/*REICHE*/", (root/"src/reiche_de.json").read_text(encoding="utf-8")), ("/*RELIGIONEN*/", (root/"src/religionen.json").read_text(encoding="utf-8")), ("/*LAENDER*/", laender), ("/*BILD*/", bild), ("/*LIB*/", lib)):
    html = html.replace(k, v, 1)
html = html.replace('<script src="menue.js"></script>', "<script>" + (root/"menue.js").read_text(encoding="utf-8") + "</script>", 1)
html = html.replace('<script src="aussehen.js"></script>', "<script>" + (root/"aussehen.js").read_text(encoding="utf-8") + "</script>", 1)
(root/"index.html").write_text(html, encoding="utf-8")
print(len(daten), "Ereignisse,", sum(bool(d["video"]) for d in daten), "mit Video,", sum(bool(d["en"].get("video")) for d in daten), "mit englischem Video")
