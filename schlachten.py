"""Holt Schlachten und Belagerungen von Wikidata (CC0). Aufruf: python3 schlachten.py"""
import json, pathlib, time, urllib.request, urllib.parse
root = pathlib.Path(__file__).parent; ziel = root/"schlachten"; ziel.mkdir(exist_ok=True)
def frage(q):
    req = urllib.request.Request("https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"}),
        headers={"User-Agent": "chronoglobe-build/1.0 (https://github.com/HolgerBuick/chronoglobe)"})
    for versuch in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return [{k: v["value"] for k, v in z.items()} for z in json.load(r)["results"]["bindings"]]
        except Exception as e:
            print("neu:", e); time.sleep(20 * (versuch + 1))
    raise SystemExit("Wikidata antwortet nicht")
# 1. Kandidaten: Ort und Jahr, mindestens 3 Wikipedia-Sprachen
alle = {}
for typ in ("Q178561", "Q188055"):
    for z in frage(f"""SELECT ?s ?c ?d ?n WHERE {{ ?s wdt:P31/wdt:P279* wd:{typ}; wikibase:sitelinks ?n. FILTER(?n >= 3)
        OPTIONAL {{?s wdt:P625 ?k1}} OPTIONAL {{?s wdt:P276/wdt:P625 ?k2}} BIND(COALESCE(?k1,?k2) AS ?c)
        OPTIONAL {{?s wdt:P585 ?d1}} OPTIONAL {{?s wdt:P580 ?d2}} BIND(COALESCE(?d1,?d2) AS ?d) FILTER(BOUND(?c) && BOUND(?d)) }}"""):
        q = z["s"].rsplit("/", 1)[1]
        try:
            lon, lat = map(float, z["c"][6:-1].split()); d = z["d"]
            jahr = int(d[:d.index("-", 1)]); jahr -= jahr <= 0  # Wikidata zählt v. Chr. mit Jahr 0
        except ValueError:
            continue
        if not z["c"].startswith("Point(") or not -3500 <= jahr <= 2026: continue
        alle.setdefault(q, dict(q=q, j=jahr, lat=round(lat, 2), lon=round(lon, 2), n=int(z["n"])))
    print(typ, len(alle))
ids = list(alle)
# 2. Namen, Artikel, Beteiligte, Sieger, Tote
for i in range(0, len(ids), 300):
    werte = " ".join("wd:" + q for q in ids[i:i+300])
    for sp in ("de", "en"):
        for z in frage(f"""SELECT ?s ?l ?a WHERE {{ VALUES ?s {{{werte}}} OPTIONAL {{?s rdfs:label ?l FILTER(LANG(?l)="{sp}")}}
            OPTIONAL {{?a schema:about ?s; schema:isPartOf <https://{sp}.wikipedia.org/>}} }}"""):
            e = alle[z["s"].rsplit("/", 1)[1]]
            if "l" in z: e[sp] = z["l"]
            if "a" in z: e["w"+sp] = urllib.parse.unquote(z["a"].split("/wiki/", 1)[1])
    for feld, muster in (("b", "?s wdt:P710 ?x."), ("s", "?s wdt:P1346 ?x.")):
        for z in frage(f"""SELECT ?s ?de ?en WHERE {{ VALUES ?s {{{werte}}} {muster}
            OPTIONAL {{?x rdfs:label ?de FILTER(LANG(?de)="de")}} OPTIONAL {{?x rdfs:label ?en FILTER(LANG(?en)="en")}} }}"""):
            e = alle[z["s"].rsplit("/", 1)[1]]
            paar = [z.get("de") or z.get("en"), z.get("en") or z.get("de")]
            if paar[0] and paar not in e.setdefault(feld, []) and len(e[feld]) < 8: e[feld].append(paar)
    for z in frage(f"SELECT ?s (MAX(?t) AS ?tote) WHERE {{ VALUES ?s {{{werte}}} ?s wdt:P1120 ?t. FILTER(isNumeric(?t)) }} GROUP BY ?s"):
        alle[z["s"].rsplit("/", 1)[1]]["t"] = int(float(z["tote"]))
    print(i + 300, "/", len(ids), flush=True); time.sleep(1)
aus = sorted((e for e in alle.values() if ("de" in e or "en" in e) and ("wde" in e or "wen" in e)), key=lambda e: (e["j"], e["q"]))
(ziel/"alle.json").write_text(json.dumps(aus, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(aus), "Schlachten;", sum("b" in e for e in aus), "mit Beteiligten,", sum("s" in e for e in aus), "mit Sieger,", sum("t" in e for e in aus), "mit Toten")
