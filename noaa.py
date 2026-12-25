"""Lädt Erdbeben, Vulkanausbrüche und Tsunamis der NOAA (NCEI Hazard Database, gemeinfrei) nach .cache/noaa_*.json"""
import concurrent.futures as cf, json, pathlib, time, urllib.request
root = pathlib.Path(__file__).parent
def seite(art, n):
    u = f"https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/{art}?itemsPerPage=200&page={n}"
    for v in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "chronoglobe-build/1.0"}), timeout=40))
        except Exception as e:
            fehler = e; time.sleep(2 * (v + 1))
    raise fehler
for art in ("earthquakes", "volcanoes", "tsunamis/events"):
    a = seite(art, 1)
    with cf.ThreadPoolExecutor(3) as p:
        items = a["items"] + [x for s in p.map(lambda n: seite(art, n), range(2, a["totalPages"] + 1)) for x in s["items"]]
    (root/".cache"/f"noaa_{art.split('/')[0]}.json").write_text(json.dumps(items)); print(art, len(items), a.get("totalItems"))
