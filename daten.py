"""Holt die Länderwerte (Our World in Data, NASA GISTEMP). Aufruf: npm ci && python3 daten.py"""
import csv, io, json, pathlib, urllib.parse, urllib.request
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

# Lange Reihen aus dem OWID-Archiv: dort stehen Ländernamen statt Kürzel
iso = {z["country"]: z["iso_code"] for z in co2 if len(z["iso_code"]) == 3}
iso.update({"Czech Republic": "CZE", "Czechia": "CZE", "Macedonia": "MKD", "Swaziland": "SWZ", "Cape Verde": "CPV", "Democratic Republic of Congo": "COD", "Timor": "TLS", "East Timor": "TLS", "Cote d'Ivoire": "CIV"})
def archiv(name, titel, spalte=2, bis=2023):
    zeilen = lade(
        "https://raw.githubusercontent.com/owid/owid-datasets/master/datasets/%s/%s.csv" % ((urllib.parse.quote(titel),) * 2))
    k = list(zeilen[0])[spalte]
    ebene(name, [{"iso_code": iso.get(z["Entity"], ""), "year": z["Year"], "w": z[k]} for z in zeilen if int(z["Year"]) <= bis], lambda z: zahl(z, "w"))
archiv("lebenserwartung", "Life expectancy - Riley (2005), Clio Infra (2015), and UN (2019)")
archiv("kindersterblichkeit", "Child Mortality Rates (Selected Gapminder, v10) (2017)")
archiv("alphabetisierung", "Cross-country literacy rates - World Bank, CIA World Factbook, and other sources")
archiv("verstaedterung", "Urbanization in the long run - OWID based on the UN World Urbanization Prospects 2018 and others", bis=2020)
archiv("kalorien", "Daily supply of calories per person (OWID based on UN FAO & historical sources)")
archiv("geburten", "Fertility Rate (Selected Gapminder, v12) (2017)", bis=2015)
archiv("schuljahre", "Years of Schooling - based on Lee-Lee (2016), Barro-Lee (2018); and UNDP (2018)")
archiv("groesse", "Human Height - University of Tuebingen (2015)")
