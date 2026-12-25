"""Erzeugt grenzen/<jahr>.json aus historical-basemaps (GPL-3.0). Aufruf: npm ci && python3 grenzen.py"""
import json, pathlib, re, shutil, subprocess, tarfile, tempfile, urllib.request
root = pathlib.Path(__file__).parent; ziel = root/"grenzen"; ziel.mkdir(exist_ok=True)
COMMIT = "master"
de = json.loads((root/"src/reiche_de.json").read_text(encoding="utf-8"))
def ringe(poly):
    """Außenring im Uhrzeigersinn, Löcher dagegen; zu flache Ringe weg (sonst füllt globe.gl den ganzen Globus)."""
    aus = []
    for i, r in enumerate(poly):
        a = sum(p[0]*q[1] - q[0]*p[1] for p, q in zip(r, r[1:])) / 2
        if abs(a) < 0.05:
            if i == 0: return []
            continue
        aus.append(r[::-1] if (a > 0) == (i == 0) else r)
    return aus

with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    urllib.request.urlretrieve(f"https://codeload.github.com/aourednik/historical-basemaps/tar.gz/{COMMIT}", tmp/"hb.tgz")
    with tarfile.open(tmp/"hb.tgz") as t: t.extractall(tmp/"x", filter="data")
    quelle = next((tmp/"x").iterdir())
    shutil.copy(quelle/"LICENSE", ziel/"LICENSE")
    jahre = []
    for f in (quelle/"geojson").glob("world_*.geojson"):
        m = re.fullmatch(r"world_(bc)?(\d+)", f.stem)
        jahr = int(m[2]) * (-1 if m[1] else 1)
        if jahr < -3000: continue
        aus = ziel/f"{jahr}.json"
        subprocess.run([str(root/"node_modules/.bin/mapshaper"), "-i", str(f), "-filter", "NAME != null && NAME != ''",
            "-filter-fields", "NAME,SUBJECTO", "-simplify", "interval=20000", "keep-shapes",
            "-o", str(aus), "format=geojson", "gj2008", "precision=0.01"], check=True, capture_output=True)
        features = []
        for x in json.loads(aus.read_text(encoding="utf-8"))["features"]:
            g = x["geometry"]
            if not g: continue
            polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
            polys = [p for p in map(ringe, polys) if p]
            if not polys: continue
            n = x["properties"]["NAME"].strip(); s = (x["properties"].get("SUBJECTO") or n).strip()
            features.append({"type": "Feature", "properties": {"n": de.get(n, n), "s": de.get(s, s)}, "geometry": {"type": "MultiPolygon", "coordinates": polys}})
        aus.write_text(json.dumps(features, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        jahre.append(jahr)
(ziel/"jahre.json").write_text(json.dumps(sorted(jahre)))
print(len(jahre), "Kartenstände")
