"""Erzeugt src/reiche_wiki.json: zu jedem Namen in grenzen/ der Wikipedia-Artikel auf Deutsch und Englisch.

Der englische Titel kommt aus Cliopatria (Feld „Wikipedia“), sonst gilt der Name selbst, wenn es den Artikel gibt
und er keine Begriffsklärung ist. Der deutsche folgt dem Sprachverweis, sonst dem deutschen Namen.
Aufruf nach grenzen.py: python3 reiche_wiki.py
"""
import glob, io, json, pathlib, time, urllib.error, urllib.parse, urllib.request, zipfile
root = pathlib.Path(__file__).resolve().parent
CLIO = "https://raw.githubusercontent.com/Seshat-Global-History-Databank/cliopatria/main/cliopatria.geojson.zip"

def hole(url, daten=None):
    for versuch in range(8):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data=daten, headers={"User-Agent": "chronoglobe-build/1.0"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503): raise
            time.sleep(int(e.headers.get("retry-after") or 15) + 5 * versuch)
    raise SystemExit("Wikipedia antwortet nicht")

def artikel(sprache, titel, ziel=None):
    """{gefragter Titel: (Titel des Artikels, Titel in der Sprache `ziel`)}, ohne Fehlende und Begriffsklärungen."""
    aus, titel = {}, sorted({t for t in titel if t and not set("#<>[]{}|") & set(t)})
    for i in range(0, len(titel), 50):
        teil, seiten, weiter, wege = titel[i:i+50], {}, {}, {}
        while True:
            p = dict(action="query", format="json", formatversion=2, redirects=1, titles="|".join(teil), prop="pageprops" + ("|langlinks" if ziel else ""), ppprop="disambiguation", **weiter)
            if ziel: p.update(lllang=ziel, lllimit="max")
            a = json.loads(hole(f"https://{sprache}.wikipedia.org/w/api.php", urllib.parse.urlencode(p).encode()))
            for s in ("normalized", "redirects"):
                for x in a["query"].get(s, []): wege[x["from"]] = x["to"]
            for s in a["query"]["pages"]: seiten.setdefault(s["title"], {}).update(s)
            if "continue" not in a: break
            weiter = a["continue"]
        for t in teil:
            z = t
            for _ in range(4): z = wege.get(z, z)
            s = seiten.get(z)
            if not s or s.get("missing") or s.get("invalid") or "disambiguation" in s.get("pageprops", {}): continue
            aus[t] = (z, (s.get("langlinks") or [{}])[0].get("title"))
        time.sleep(1)
        print(sprache, i + len(teil), "/", len(titel), flush=True)
    return aus

namen = {}
for f in glob.glob(str(root/"grenzen/ab*[0-9].json")):
    for x in json.loads(pathlib.Path(f).read_text(encoding="utf-8")):
        p = x["properties"]; namen.setdefault(p["n"], p.get("d"))
deutsch = json.loads((root/"src/reiche_de.json").read_text(encoding="utf-8"))
with zipfile.ZipFile(io.BytesIO(hole(CLIO))) as z:
    clio = {p["Name"]: p.get("Wikipedia") for p in (f["properties"] for f in json.loads(z.read("cliopatria.geojson"))["features"])}
en = artikel("en", [clio.get(n) or n for n in namen], "de")
aus = {}
for n in namen:
    a = en.get(clio.get(n) or n)
    if a: aus[n] = {"en": a[0], **({"de": a[1]} if a[1] else {})}
offen = {n: deutsch.get(n) or d or n for n, d in namen.items() if "de" not in aus.get(n, {})}
de = artikel("de", offen.values(), "en")
for n, t in offen.items():
    if t in de:
        aus.setdefault(n, {})["de"] = de[t][0]
        if de[t][1]: aus[n].setdefault("en", de[t][1])
(root/"src/reiche_wiki.json").write_text(json.dumps(dict(sorted(aus.items())), ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
print(len(namen), "Namen,", len(aus), "mit Artikel,", sum("de" in v for v in aus.values()), "davon auf Deutsch")
