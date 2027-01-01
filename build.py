"""Baut index.html. Aufruf: npm ci && python3 build.py"""
import hashlib, json, pathlib, re, subprocess, sys, unicodedata
import regal
root = pathlib.Path(__file__).resolve().parent; nm = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else root/"node_modules").resolve()
daten = []
lines = (root/"src/ereignisse.csv").read_text(encoding="utf-8").strip().split("\n")[1:]
for l in lines:
    j, name, lat, lon, kat, thema, text = l.split(";", 6)   # der Text darf selbst Semikolons enthalten
    daten.append(dict(jahr=int(j), name=name, lat=float(lat), lon=float(lon), kat=kat, thema=thema, text=text))
en = {p[0]: p[1:] for p in (l.split(";", 3) for l in (root/"src/ereignisse_en.csv").read_text(encoding="utf-8").strip().split("\n")[1:])}
for d in daten:
    d["en"] = dict(zip(("name", "thema", "text"), en[d["name"]]))
ids = json.loads((root/"src/schlacht_ids.json").read_text(encoding="utf-8"))
wd = {e["q"]: e for e in json.loads((root/"schlachten/alle.json").read_text(encoding="utf-8"))}
for d in daten:
    e = wd.get(ids.get(d["name"]))
    if e:
        d.update({k: e[k] for k in ("q", "b", "t", "wde", "wen") if k in e})
# Ereignisse aus dem gemeinsamen Regal
regal.eintragen(daten)
# Jedes Ereignis hat eine feste Kennung: Unter ihr steht es in der Adresse, und unter ihr kennen es Konsole und Fernseher
def kennung(n):
    n = n.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")): n = n.replace(a, b)
    return re.sub("[^a-z0-9]+", "-", "".join(c for c in unicodedata.normalize("NFD", n) if not unicodedata.combining(c))).strip("-")
for d in daten: d.setdefault("id", kennung(d["name"]))
if len({d["id"] for d in daten}) != len(daten): sys.exit("Kennung doppelt")
daten.sort(key=lambda d: d["jahr"])
js = "const t=require(process.argv[1]+'/topojson-client');const w=require(process.argv[1]+'/world-atlas/countries-50m.json');const c=require(process.argv[1]+'/i18n-iso-countries');c.registerLocale(require(process.argv[1]+'/i18n-iso-countries/langs/de.json'));console.log(JSON.stringify(t.feature(w,w.objects.countries).features.map(f=>{const i=c.numericToAlpha3(f.id);f.properties={en:f.properties.name,de:(i&&c.getName(i,'de'))||f.properties.name,iso:i||null};return f})))"
# Die heutigen Länder in 1:50 Mio: fein genug auch nah, mit den Kleinststaaten
laender = json.loads(subprocess.check_output(["node", "-e", js, str(nm)], text=True))
def gerundet(x): return [gerundet(v) for v in x] if isinstance(x, list) else round(x, 3)
for f in laender:
    f["geometry"]["coordinates"] = gerundet(f["geometry"]["coordinates"])
    if f["properties"]["en"] == "Ashmore and Cartier Is.": f["properties"]["iso"] = None  # trägt sonst Australiens Kürzel
laender = json.dumps(laender, ensure_ascii=False, separators=(",", ":"))
# Stand jeder Datendatei nach ihrem Inhalt: Die App holt eine Datei nur dann neu, wenn er sich ändert
stand = {f.relative_to(root).as_posix(): hashlib.sha1(f.read_bytes()).hexdigest()[:10]
         for o in ("punkte", "ebenen", "grenzen", "voelker", "schlachten") for f in sorted((root/o).glob("*.json"))}
namen = {**json.loads((root/"src/voelker_de.json").read_text(encoding="utf-8")), **json.loads((root/"src/reiche_de.json").read_text(encoding="utf-8"))}
lib = (nm/"globe.gl/dist/globe.gl.min.js").read_text().replace("</script", "<\\/script")
html = (root/"src/app.html").read_text(encoding="utf-8")
for k, v in (("/*DATEN*/", json.dumps(daten, ensure_ascii=False)), ("/*FELDZUEGE*/", (root/"src/feldzuege.json").read_text(encoding="utf-8")), ("/*REICHE*/", json.dumps(namen, ensure_ascii=False)), ("/*VOELKERWIKI*/", json.dumps(json.loads((root/"src/voelker_wiki.json").read_text(encoding="utf-8")), ensure_ascii=False, separators=(",", ":"))), ("/*REICHEWIKI*/", json.dumps(json.loads((root/"src/reiche_wiki.json").read_text(encoding="utf-8")), ensure_ascii=False, separators=(",", ":"))), ("/*STAND*/", json.dumps(stand, separators=(",", ":"))), ("/*RELIGIONEN*/", (root/"src/religionen.json").read_text(encoding="utf-8")), ("/*LAENDER*/", laender), ("/*LIB*/", lib)):
    html = html.replace(k, v, 1)
(root/"index.html").write_text(html, encoding="utf-8")
print(len(daten), "Ereignisse")
