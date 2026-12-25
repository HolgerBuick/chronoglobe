"""Holt die Länderwerte (Our World in Data, NASA GISTEMP). Aufruf: npm ci && python3 daten.py"""
import csv, io, json, pathlib, urllib.request
root = pathlib.Path(__file__).parent; ziel = root/"ebenen"; ziel.mkdir(exist_ok=True)
def lade(url):
    with urllib.request.urlopen(url) as r:
        return list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))
co2 = lade("https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv")
strom = lade("https://raw.githubusercontent.com/owid/energy-data/master/owid-energy-data.csv")
temp = lade("https://raw.githubusercontent.com/datasets/global-temp/main/data/annual.csv")
def zahl(z, k):
    try: return float(z[k])
    except (ValueError, KeyError): return None
def ebene(name, zeilen, wert):
    w = {}
    for z in zeilen:
        v = wert(z) if len(z["iso_code"]) == 3 else None
        if v is not None:
            w.setdefault(z["iso_code"], []).append([int(z["year"]), float(f"{v:.3g}")])
    (ziel/f"{name}.json").write_text(json.dumps(w, separators=(",", ":")))
    jahre = [j for r in w.values() for j, _ in r]
    print(name, len(w), "Länder", min(jahre), "-", max(jahre))
ebene("bevoelkerung", co2, lambda z: zahl(z, "population"))
ebene("wirtschaft", co2, lambda z: zahl(z, "gdp") / zahl(z, "population") if zahl(z, "gdp") and zahl(z, "population") else None)
ebene("co2", co2, lambda z: zahl(z, "co2_per_capita"))
ebene("strom", strom, lambda z: zahl(z, "per_capita_electricity"))
t = {int(z["Year"][:4]): float(z["Mean"]) for z in temp if z["Source"].lower() == "gistemp"}
(ziel/"temperatur.json").write_text(json.dumps(t, separators=(",", ":")))
print("temperatur", min(t), "-", max(t))
