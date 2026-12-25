"""Ausgang und Krieg zu den Schlachten aus DBpedia (Wikipedia-Infoboxen, CC BY-SA) nach .cache/dbpedia.json"""
import concurrent.futures as cf, json, pathlib, time, urllib.parse, urllib.request
root = pathlib.Path(__file__).parent
a = [e for e in json.loads((root/"schlachten/alle.json").read_text()) if e.get("wen")]
def frage(teil):
    iris = {"http://dbpedia.org/resource/" + e["wen"].replace(" ", "_"): e["q"] for e in teil}
    werte = " ".join("<" + i.replace('"', "%22").replace("`", "%60") + ">" for i in iris)
    q = f"""PREFIX p: <http://dbpedia.org/property/> SELECT ?s ?k ?o WHERE {{ VALUES ?s {{{werte}}} VALUES (?p ?k) {{(p:result "r") (p:partof "w") (p:strength "m") (p:casualties "v")}} ?s ?p ?o }}"""
    d = urllib.parse.urlencode({"query": q, "format": "application/sparql-results+json"}).encode()
    for v in range(4):
        try:
            z = json.load(urllib.request.urlopen(urllib.request.Request("https://dbpedia.org/sparql", d, {"User-Agent": "chronoglobe-build/1.0"}), timeout=50))["results"]["bindings"]
            return [(iris.get(x["s"]["value"]), x["k"]["value"], x["o"]["value"].replace("http://dbpedia.org/resource/", "").replace("_", " ") if x["o"]["type"] == "uri" else x["o"]["value"]) for x in z]
        except Exception as e:
            fehler = e; time.sleep(3 * (v + 1))
    print("Fehler", fehler); return None
datei = root/".cache/dbpedia.json"
stand = json.loads(datei.read_text()) if datei.exists() else {"fertig": [], "aus": {}}
teile = [a[i:i+25] for i in range(0, len(a), 25)]; offen = [i for i in range(len(teile)) if i not in stand["fertig"]]
# In Etappen, nach jeder wird gespeichert: ein Abbruch kostet nichts
for i in range(0, len(offen), 12):
    with cf.ThreadPoolExecutor(3) as p:
        for n, r in zip(offen[i:i+12], p.map(lambda n: frage(teile[n]), offen[i:i+12])):
            if r is None: continue
            stand["fertig"].append(n)
            for q, k, o in r:
                if q and o.strip(): stand["aus"].setdefault(q, {}).setdefault(k, []).append(o.strip())
    datei.write_text(json.dumps(stand, ensure_ascii=False)); print(len(stand["fertig"]), "/", len(teile), len(stand["aus"]), flush=True)
