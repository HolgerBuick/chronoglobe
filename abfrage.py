"""Gemeinsame Abfrage an Wikidata (SPARQL), mit Wiederholung bei Überlastung."""
import json, time, urllib.request, urllib.parse, urllib.error

def frage(q):
    req = urllib.request.Request("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q, "format": "json"}).encode(),
        headers={"User-Agent": "chronoglobe-build/1.0 (https://github.com/HolgerBuick/chronoglobe)"})
    for versuch in range(3):
        try:
            with urllib.request.urlopen(req, timeout=75) as r:
                return [{k: v["value"] for k, v in z.items()} for z in json.load(r)["results"]["bindings"]]
        except urllib.error.HTTPError as e:
            print("  neu:", e.code, flush=True); time.sleep(int(e.headers.get("retry-after") or 0) or 15 * (versuch + 1))
        except Exception as e:
            print("  neu:", e, flush=True); time.sleep(15 * (versuch + 1))
    return None
