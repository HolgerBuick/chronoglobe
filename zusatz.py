"""Ergänzt Einträge um Lebensende, Nobelpreis, Welterbe-Status und Bild (Wikidata, CC0) → punkte/zusatz.json
Form: {Q: {d: Todesjahr, o: [Sterbeort de, en], p: [[Nobelpreis de, en, Jahr]], w: Welterbe seit (0 = Jahr unbekannt), b: Commons-Datei}}
Aufruf nach wikidata.py: python3 zusatz.py (setzt aus .cache/zusatz.json fort)"""
import json, pathlib, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from abfrage import frage
root = pathlib.Path(__file__).parent; lager = root/".cache/zusatz.json"
D = {z[0]: z for f in sorted((root/"punkte").glob("*.json")) if f.stem not in ("videos", "noaa", "ucdp", "zusatz") for z in json.loads(f.read_text(encoding="utf-8"))}
for q in set(json.loads((root/"src/schlacht_ids.json").read_text()).values()): D.setdefault(q, [q, 0, 0, 0, 99] + [0] * 9)
jahr = lambda d: (lambda j: j - (j <= 0))(int(d[:d.index("-", 1)]))
t = json.loads(lager.read_text()) if lager.exists() else {}
offen = [q for q in D if q not in t]; teile = [offen[i:i+300] for i in range(0, len(offen), 300)]
def hole(teil):
    z = frage("""SELECT ?s (MIN(?t) AS ?d) (SAMPLE(?ode) AS ?de) (SAMPLE(?oen) AS ?en) (SAMPLE(?p) AS ?b) WHERE { VALUES ?s {%s}
      OPTIONAL {?s wdt:P570 ?t} OPTIONAL {?s wdt:P18 ?p} OPTIONAL {?s wdt:P20 ?o. OPTIONAL {?o rdfs:label ?ode FILTER(LANG(?ode)="de")} OPTIONAL {?o rdfs:label ?oen FILTER(LANG(?oen)="en")}} } GROUP BY ?s""" % " ".join("wd:" + q for q in teil))
    if z is None: return 0
    t.update({q: {} for q in teil}); t.update({x.pop("s").rsplit("/", 1)[1]: x for x in z}); return len(teil)
with ThreadPoolExecutor(3) as p:
    for i, n in enumerate(p.map(hole, teile)):
        if i % 15 == 14 or i == len(teile) - 1: lager.write_text(json.dumps(t, ensure_ascii=False)); print(i + 1, "/", len(teile), flush=True)
preise = frage("""SELECT ?s ?de ?en ?d WHERE { ?p wdt:P279*|wdt:P31 wd:Q7191. ?s p:P166 ?x. ?x ps:P166 ?p; pq:P585 ?d. ?s wdt:P31 wd:Q5.
  ?p rdfs:label ?de FILTER(LANG(?de)="de") ?p rdfs:label ?en FILTER(LANG(?en)="en") }""") or []
erbe = frage("SELECT ?s (MIN(?t) AS ?d) WHERE { ?s p:P1435 ?x. ?x ps:P1435 wd:Q9259. OPTIONAL {?x pq:P580 ?t} } GROUP BY ?s") or []
aus = {}
for q, x in t.items():
    if q not in D: continue
    e = {}
    if "d" in x and D[q][13] and x["d"][:1] in "-0123456789":
        e["d"] = jahr(x["d"])
        if "de" in x or "en" in x: e["o"] = [x.get("de") or x["en"], x.get("en") or x["de"]]
        if e["d"] < D[q][1] or e["d"] - D[q][1] > 125: e = {}  # Daten widersprechen sich
    if "b" in x and D[q][4] >= 12 and x["b"].lower().endswith((".jpg", ".jpeg", ".png")): e["b"] = urllib.parse.unquote(x["b"].split("FilePath/", 1)[1])
    if e: aus[q] = e
for x in preise:
    q = x["s"].rsplit("/", 1)[1]
    if q in D and [x["de"], x["en"], jahr(x["d"])] not in aus.setdefault(q, {}).setdefault("p", []): aus[q]["p"].append([x["de"], x["en"], jahr(x["d"])])
for x in erbe:
    q = x["s"].rsplit("/", 1)[1]
    if q in D: aus.setdefault(q, {})["w"] = jahr(x["d"]) if "d" in x else 0
(root/"punkte/zusatz.json").write_text(json.dumps(aus, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(aus), "Einträge |", {k: sum(k in e for e in aus.values()) for k in "dopwb"}, "| Lücken:", len([q for q in D if q not in t]))
