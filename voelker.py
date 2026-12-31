"""Erzeugt voelker/j<jahr>.json und voelker/abschnitte.json: Völker und Kulturen dort, wo die Grenzdaten kein Reich kennen.

Quelle: historical-basemaps von André Ourednik (https://github.com/aourednik/historical-basemaps), GPL-3.0.
Die abgeleiteten Dateien in voelker/ stehen deshalb ebenfalls unter GPL-3.0 (voelker/LICENSE).
Ein Stand gilt von seinem Jahr bis zum nächsten. Was in grenzen/ über den ganzen Stand hinweg einem Reich gehört,
ist ausgeschnitten; die App malt die Reiche des Jahres ohnehin darüber.

Aufruf (nach grenzen.py): npm ci && pip install shapely && python3 voelker.py && python3 build.py
"""
import json, pathlib, subprocess, tempfile, urllib.request
import shapely
from shapely.geometry import shape
from grenzen import flaechen, nur_flaechen, ringe

root = pathlib.Path(__file__).resolve().parent; ziel = root/"voelker"
QUELLE = "https://raw.githubusercontent.com/aourednik/historical-basemaps/master/"
AB = -3000   # hier beginnt die Zeitleiste

def hole(pfad):
    return urllib.request.urlopen(urllib.request.Request(QUELLE + pfad, headers={"User-Agent": "chronoglobe-voelker"})).read()

def land():
    with tempfile.TemporaryDirectory() as tmp:
        datei = pathlib.Path(tmp)/"land.geojson"
        subprocess.run([str(root/"node_modules/.bin/mapshaper"), "-i", str(root/"node_modules/world-atlas/land-50m.json"),
            "-o", str(datei), "format=geojson"], check=True, capture_output=True)
        roh = json.loads(datei.read_text(encoding="utf-8"))
    return shapely.union_all([shapely.make_valid(shape(g)) for g in roh.get("geometries") or [f["geometry"] for f in roh["features"]]])

abschnitte = json.loads((root/"grenzen/abschnitte.json").read_text()); dateien = {}
def reiche(j):
    a = max([x for x in abschnitte if x <= j], default=abschnitte[0])
    if a not in dateien: dateien[a] = json.loads((root/f"grenzen/ab{a}.json").read_text(encoding="utf-8"))
    return [f for f in dateien[a] if f["properties"]["v"] <= j <= f["properties"]["b"]]

def vereint(features):
    return nur_flaechen(shapely.union_all([nur_flaechen(shapely.make_valid(shape(f["geometry"]))) for f in features]))

def main():
    ziel.mkdir(exist_ok=True)
    staende = [s for s in json.loads(hole("index.json"))["years"] if s["year"] >= AB]
    erde = nur_flaechen(land())
    for alt in ziel.glob("*.json"): alt.unlink()
    for i, s in enumerate(staende):
        j = s["year"]; ende = staende[i+1]["year"] - 1 if i + 1 < len(staende) else 2024
        da = reiche(j)
        fest = nur_flaechen(vereint(da).intersection(vereint(reiche(ende)), grid_size=.01))   # gehört zu Beginn und am Ende einem Reich
        namen = {f["properties"]["n"].lower() for f in da}
        nach = {}
        for f in json.loads(hole("geojson/" + s["filename"]))["features"]:
            n = " ".join((f["properties"].get("NAME") or "").split())
            if n and f["geometry"] and n.lower() not in namen: nach.setdefault(n, []).append(shapely.make_valid(shapely.force_2d(shape(f["geometry"]))))
        fertig = []
        for n, teile in sorted(nach.items()):
            g = nur_flaechen(shapely.intersection(nur_flaechen(shapely.union_all(teile)), erde, grid_size=.01))
            rest = nur_flaechen(shapely.difference(g, fest, grid_size=.01))
            # Ränder, an denen sich beide Quellen nur knapp verfehlen, wegschneiden
            rest = nur_flaechen(shapely.intersection(rest.buffer(-.4).buffer(.4), rest, grid_size=.01))
            # Was überwiegend in einem Reich liegt, ist meist dieses Reich unter anderem Namen
            if rest.area < 4 or rest.area < .35 * g.area: continue
            rest = shapely.segmentize(shapely.simplify(rest, .1), 2)
            polys = [ringe([list(x.exterior.coords)] + [list(h.coords) for h in x.interiors]) for x in flaechen(rest) if x.area > 1]
            polys = [x for x in polys if x]
            if polys: fertig.append({"type": "Feature", "properties": {"n": n, "a": round(rest.area, 1)}, "geometry": {"type": "MultiPolygon", "coordinates": polys}})
        fertig.sort(key=lambda f: -f["properties"]["a"])
        (ziel/f"j{j}.json").write_text(json.dumps(fertig, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(j, len(fertig), round(sum(f["properties"]["a"] for f in fertig)), flush=True)
    (ziel/"abschnitte.json").write_text(json.dumps([s["year"] for s in staende]))
    (ziel/"LICENSE").write_bytes(hole("LICENSE"))

if __name__ == "__main__":
    main()
