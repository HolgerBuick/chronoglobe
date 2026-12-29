"""Trägt aus dem gemeinsamen Regal (Projekt colab-knowledge-graph, Ordner buecher/) jedes Ereignis mit Jahr und Ort auf den Globus ein.
Kein Buch wird hier beim Namen genannt: Ein neues Buch mit Jahren und Orten erscheint nach dem nächsten Bau von selbst.
Gelesen wird das Regal nebenan (../colab-knowledge-graph/buecher), sonst das veröffentlichte."""
import json, pathlib, sys, urllib.request
NEBENAN = pathlib.Path(__file__).resolve().parent.parent/"colab-knowledge-graph/buecher"
NETZ = "https://raw.githubusercontent.com/HolgerBuick/colab-knowledge-graph/main/buecher/"
def lies(datei):
    if (NEBENAN/"index.json").exists(): return json.loads((NEBENAN/datei).read_text(encoding="utf-8"))
    with urllib.request.urlopen(NETZ + datei, timeout=60) as r: return json.load(r)
def eintragen(daten):
    nach_name = {d["name"]: d for d in daten}; fach = lies("index.json"); da = {}
    for buch in fach["datasets"]:
        en = lies(buch["file"])
        if not any("geo" in n and "year" in n for n in en["nodes"]): continue
        de = lies(buch["de"]["file"]); lp = buch["file"].removesuffix(".json"); zahl = 0
        E, D = ({n["id"]: n for n in x["nodes"]} for x in (en, de))
        for i, n in D.items():
            if "geo" not in n or "year" not in n: continue
            if i in da: sys.exit(f"Kennung {i} doppelt: {da[i]} und {lp}")
            da[i] = lp; zahl += 1; e = E[i]; thema = n
            while thema["parent"]: thema = D[thema["parent"]]
            kat = n.get("kat") or thema.get("kat") or sys.exit(f"{lp}/{i}: kat fehlt (zeit_ort.txt)")
            d = nach_name.get(n["name"])
            if not d:
                d = dict(name=n["name"], kat=kat, thema=thema["name"], text=n["function"], en=dict(name=e["name"], thema=E[thema["id"]]["name"], text=e["function"]))
                daten.append(d)
            elif d["jahr"] != n["year"]: sys.exit(f"{lp}/{i}: Jahr anders als in src/ereignisse.csv")
            d.update(jahr=n["year"], lat=n["geo"][0], lon=n["geo"][1], id=i, lp=lp); d["en"]["name"] = e["name"]
            for ziel, x in ((d, n), (d["en"], e)):   # die anderen Namen, für die Suche („Mauerfall“)
                if x.get("synonyms"): ziel["auch"] = x["synonyms"]
            if n.get("q"): d.setdefault("q", n["q"])
            for l, x in (("de", n), ("en", e)): d.setdefault("w" + l, x.get("wiki"))
            for feld, a, b in (("ursachen", "to", "from"), ("folgen", "from", "to")):
                if x := [k[b] for k in en["edges"] if k[a] == i and "year" in E[k[b]]]: d[feld] = x
        print(f"{lp}: {zahl} Ereignisse")
