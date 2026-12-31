"""Ergänzt in grenzen/ die Kleinststaaten: Beim Vereinfachen der Quellen fallen sie unter die Mindestgröße
(Andorra, Liechtenstein, Malta …). Umrisse aus Natural Earth (world-atlas 10m). Läuft am Ende von grenzen.py,
allein: python3 zwerge.py (mehrmals aufrufbar)."""
import json, pathlib, subprocess
root = pathlib.Path(__file__).resolve().parent
ENDE = 9999
# Name in Natural Earth: (deutsch, [(von, bis), …]): die Jahre, an deren Ende der Staat für sich bestand
STAATEN = {
    "Andorra": ("Andorra", [(1278, ENDE)]), "Liechtenstein": ("Liechtenstein", [(1719, ENDE)]),
    "San Marino": ("San Marino", [(1291, ENDE)]), "Monaco": ("Monaco", [(1297, 1792), (1814, ENDE)]),
    "Vatican": ("Vatikanstadt", [(1929, ENDE)]), "Malta": ("Malta", [(1964, ENDE)]), "Singapore": ("Singapur", [(1965, ENDE)]),
    "Bahrain": ("Bahrain", [(1971, ENDE)]), "Maldives": ("Malediven", [(1965, ENDE)]), "Seychelles": ("Seychellen", [(1976, ENDE)]),
    "São Tomé and Principe": ("São Tomé und Príncipe", [(1975, ENDE)]), "Barbados": ("Barbados", [(1966, ENDE)]),
    "Grenada": ("Grenada", [(1974, ENDE)]), "Saint Lucia": ("St. Lucia", [(1979, ENDE)]),
    "St. Vin. and Gren.": ("St. Vincent und die Grenadinen", [(1979, ENDE)]), "St. Kitts and Nevis": ("St. Kitts und Nevis", [(1983, ENDE)]),
    "Antigua and Barb.": ("Antigua und Barbuda", [(1981, ENDE)]), "Kiribati": ("Kiribati", [(1979, ENDE)]),
    "Marshall Is.": ("Marshallinseln", [(1986, ENDE)]), "Micronesia": ("Mikronesien", [(1986, ENDE)]),
    "Palau": ("Palau", [(1994, ENDE)]), "Nauru": ("Nauru", [(1968, ENDE)]), "Tonga": ("Tonga", [(1970, ENDE)]),
}
VOLL = {"Vatican": "Vatican City", "St. Vin. and Gren.": "Saint Vincent and the Grenadines", "Antigua and Barb.": "Antigua and Barbuda",
        "Marshall Is.": "Marshall Islands", "Micronesia": "Federated States of Micronesia", "São Tomé and Principe": "São Tomé and Príncipe"}

def umrisse():
    js = ("const t=require('topojson-client'),w=require('world-atlas/countries-10m.json');"
          "console.log(JSON.stringify(t.feature(w,w.objects.countries).features))")
    return {f["properties"]["name"]: f["geometry"] for f in json.loads(subprocess.check_output(["node", "-e", js], cwd=root))}

def flaeche(r):
    return sum(p[0]*q[1] - q[0]*p[1] for p, q in zip(r, r[1:])) / 2

def vereinfache(g):
    """Die größten Teile, auf rund 100 m gerundet; Außenring im Uhrzeigersinn wie in grenzen.py."""
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    aus = []
    for p in sorted(polys, key=lambda p: -abs(flaeche(p[0])))[:12]:
        r = [[round(x, 3), round(y, 3)] for x, y in p[0]]
        r = [q for k, q in enumerate(r) if not k or q != r[k-1]]
        if len(r) >= 4: aus.append([r[::-1] if flaeche(r) > 0 else r])
    return aus

def main():
    ziel = root/"grenzen"
    anfaenge = json.loads((ziel/"abschnitte.json").read_text())
    geo = umrisse()
    neu = []
    for name, (de, zeiten) in STAATEN.items():
        polys = vereinfache(geo[name])
        a = round(sum(abs(flaeche(p[0])) for p in polys), 3)
        n = VOLL.get(name, name)
        for v, b in zeiten:
            eig = {"n": n, "s": n, "v": v, "b": b, "a": a, "z": 1}
            if de != n: eig["d"] = de
            neu.append({"type": "Feature", "properties": eig, "geometry": {"type": "MultiPolygon", "coordinates": polys}})
    namen = {f["properties"]["n"] for f in neu} | set(STAATEN)
    for i, a in enumerate(anfaenge):
        e = anfaenge[i+1] - 1 if i + 1 < len(anfaenge) else ENDE
        datei = ziel/f"ab{a}.json"
        alt = json.loads(datei.read_text(encoding="utf-8"))
        dazu = [f for f in neu if f["properties"]["v"] <= e and f["properties"]["b"] >= a]
        # Was die Quellen im selben Zeitraum selbst unter diesem Namen haben, bleibt stehen; eigene Einträge werden ersetzt
        alt = [f for f in alt if not f["properties"].get("z")]
        schon = [f["properties"] for f in alt if f["properties"]["n"] in namen]
        for f in list(dazu):
            p = f["properties"]
            for s in schon:
                if s["n"] == p["n"] and s["v"] <= p["b"] and s["b"] >= p["v"]:
                    print(f"  ab{a}: {p['n']} steht schon da ({s['v']}–{s['b']})"); dazu.remove(f); break
        datei.write_text("[" + ",".join(json.dumps(f, ensure_ascii=False, separators=(",", ":")) for f in alt + dazu) + "]", encoding="utf-8")
    print(len(STAATEN), "Kleinststaaten")

if __name__ == "__main__":
    main()
