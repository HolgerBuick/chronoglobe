"""Prüft die Quelle lernen/*.txt und schreibt die Lernpakete für die Lern-App (englisch und deutsch) samt index.json.
Aufruf: python3 lernen/bauen.py   (danach build.py, damit der Globus dieselben Ereignisse zeigt)"""
import hashlib, json, pathlib, re, sys
HIER = pathlib.Path(__file__).resolve().parent
SEITE = "https://holgerbuick.github.io/chronoglobe/"
PAKETE = {"weltgeschichte-1347-1789": {
    "titel": "World History 1347–1789",
    "en": ("World History 1347–1789", "English", "From the Black Death to the French Revolution: {n} events with place, year, causes and consequences."),
    "de": ("Weltgeschichte 1347–1789", "Deutsch", "Von der Pest bis zur Französischen Revolution: {n} Ereignisse mit Ort, Jahr, Ursachen und Folgen."),
}, "weltgeschichte-1900-1991": {
    "titel": "World History 1900–1991",
    "en": ("World History 1900–1991", "English", "From the last tsar to the end of the Soviet Union: {n} events with place, year, causes and consequences."),
    "de": ("Weltgeschichte 1900–1991", "Deutsch", "Vom letzten Zaren bis zum Ende der Sowjetunion: {n} Ereignisse mit Ort, Jahr, Ursachen und Folgen."),
}, "feldzuege": {
    "titel": "Great Campaigns",
    "en": ("Great Campaigns", "English", "Alexander, Hannibal, the First Crusade and Napoleon in Russia: {n} stops with place, year, causes and consequences."),
    "de": ("Große Feldzüge", "Deutsch", "Alexander, Hannibal, Erster Kreuzzug und Napoleon in Russland: {n} Stationen mit Ort, Jahr, Ursachen und Folgen."),
}}
RADIO = range(1900, 1991)  # Jahre, die es in der Radio-Zeitmaschine gibt
# Wörter, mit denen die Lern-App fragt und beschriftet ({a}, {b} = Einträge, {c} = Verbindung)
WOERTER = {
    "en": {"top": "Main topic", "about": "What happened", "how": "How it came about", "consists": "Contains", "links": "Causes & consequences", "out": "Led to", "in": "Caused by",
           "link": "Cause and consequence", "qlinkcard": "What caused what here, and how?", "which": "Which event is this?",
           "qpic": "Which event is shown in this image?", "qname": "Which event is described here?", "qpart": "Which topic does {a} belong to?",
           "qlink": "How did {a} contribute to {b}?", "qto": "{a} → {c}: what did this contribute to?", "qfrom": "{c}: which event contributed to {a} in this way?"},
    "de": {"top": "Hauptthema", "about": "Was geschah", "how": "Wie es dazu kam", "consists": "Enthält", "links": "Ursachen & Folgen", "out": "Führte zu", "in": "Ursachen",
           "link": "Ursache und Folge", "qlinkcard": "Was hat hier was bewirkt, und wie?", "which": "Welches Ereignis ist das?",
           "qpic": "Welches Ereignis zeigt dieses Bild?", "qname": "Welches Ereignis wird hier beschrieben?", "qpart": "Zu welchem Thema gehört {a}?",
           "qlink": "Wie trug {a} zu {b} bei?", "qto": "{a} → {c}: Wozu trug das bei?", "qfrom": "{c}: Welches Ereignis trug so zu {a} bei?"},
}

def lesen(datei):
    """Liefert (themen, ereignisse, folgen); bricht mit allen gefundenen Fehlern ab."""
    themen, ereignisse, folgen, fehler, ids, jetzt = [], [], [], [], {}, None
    for nr, z in enumerate(datei.read_text(encoding="utf-8").split("\n"), 1):
        z = z.strip()
        if not z or z.startswith("#"): continue
        def f(t): fehler.append(f"Zeile {nr}: {t}")
        if z[:3] in ("de ", "en "):
            s = [x.strip() for x in z[3:].split(" | ")]
            felder = ("name", "ort", "wiki", "text") if jetzt and "jahr" in jetzt else ("name", "text")
            if not jetzt or z[:2] in jetzt or len(s) != len(felder) or not all(s): f("Sprachzeile passt nicht"); continue
            jetzt[z[:2]] = dict(zip(felder, s)); continue
        if m := re.fullmatch(r"\* ([\w-]+) \| (\w+)", z):
            jetzt = {"id": m[1], "kat": m[2]}; themen.append(jetzt)
        elif m := re.fullmatch(r"(-?\d+) ([\w-]+) \| (-?[\d.]+) (-?[\d.]+) \| ([\w-]+)(?: \| (Q\d+))?(?: \| radio ([\w-]+))?", z):
            jetzt = {"id": m[2], "jahr": int(m[1]), "lat": float(m[3]), "lon": float(m[4]), "thema": m[5], "q": m[6], "radio": m[7] or (m[1] if int(m[1]) in RADIO else None)}; ereignisse.append(jetzt)
        elif m := re.fullmatch(r"([\w-]+) > ([\w-]+)", z):
            jetzt = {"von": m[1], "nach": m[2]}; folgen.append(jetzt); continue
        else: f("nicht verstanden: " + z[:60]); continue
        if jetzt["id"] in ids: f("id doppelt: " + jetzt["id"])
        ids[jetzt["id"]] = jetzt
    kat = {t["id"]: t["kat"] for t in themen}; paare = set(); verbunden = set()
    for x in themen + ereignisse + folgen:
        wer = x.get("id") or f"{x['von']} > {x['nach']}"
        for l in ("de", "en"):
            if l not in x: fehler.append(f"{wer}: {l} fehlt"); continue
            if "jahr" in x and str(abs(x["jahr"])) in x[l]["name"] + x[l]["text"]: fehler.append(f"{wer}: das Jahr steht im Text ({l}) und verrät die Antwort")
        if "von" in x:
            a, b = ids.get(x["von"]), ids.get(x["nach"])
            if not a or not b or "jahr" not in a or "jahr" not in b: fehler.append(f"{wer}: Ereignis unbekannt"); continue
            if a is b or a["jahr"] > b["jahr"]: fehler.append(f"{wer}: die Ursache liegt nach der Wirkung")
            if (x["von"], x["nach"]) in paare: fehler.append(f"{wer}: doppelt")
            paare.add((x["von"], x["nach"])); verbunden |= {x["von"], x["nach"]}
        elif "jahr" in x:
            if x["thema"] not in kat: fehler.append(f"{wer}: Thema unbekannt")
            else: x["kat"] = kat[x["thema"]]
            if abs(x["lat"]) > 90 or abs(x["lon"]) > 180: fehler.append(f"{wer}: Ort ungültig")
    fehler += [f"{e['id']}: ohne Ursache und Folge" for e in ereignisse if e["id"] not in verbunden]
    for l in ("de", "en"):
        for art, liste in (("Name", themen + ereignisse), ("Folge", folgen)):
            n = [x[l]["name"] for x in liste if l in x]
            fehler += [f"{art} doppelt ({l}): {t}" for t in sorted({t for t in n if n.count(t) > 1})]
    if fehler: sys.exit("\n".join(["FEHLER in " + datei.name] + fehler))
    return themen, ereignisse, folgen

def paket(name, l, themen, ereignisse, folgen):
    p = PAKETE[name]; label, sprache, text = p[l]; en = lambda x: {"en": x["en"]["name"]} if l == "de" else {}
    meta = {"title": p["titel"], **({"label": label} if l == "de" else {}), "language": sprache, "description": text.format(n=len(ereignisse)), "words": WOERTER[l],
            "open": {"name": "Show on the globe" if l == "en" else "Auf dem Globus zeigen", "url": SEITE + "?lang=" + l + "#{id}"}}
    leer = {"etymology": "", "function": ""}
    nodes = [{"id": "thema-" + t["id"], "name": t[l]["name"], "parent": None, **leer, "function": t[l]["text"], **en(t)} for t in themen]
    nodes += [{"id": e["id"], "name": e[l]["name"], "parent": "thema-" + e["thema"], **leer, "function": e[l]["text"], "year": e["jahr"], "place": e[l]["ort"], "geo": [e["lat"], e["lon"]], **({"radio": e["radio"]} if e["radio"] else {}), **en(e)}
              for e in sorted(ereignisse, key=lambda e: e["jahr"])]
    edges = [{"id": f"{k['von']}--{k['nach']}", "from": k["von"], "to": k["nach"], "name": k[l]["name"], **leer, "function": k[l]["text"], **en(k)} for k in folgen]
    return {"meta": meta, "nodes": nodes, "edges": edges}

def fuer_globus(daten):
    """Trägt die Ereignisse der Lernpakete in die Liste des Globus ein: feste id, Lernpaket, Ursachen und Folgen."""
    nach_name = {d["name"]: d for d in daten}
    for name in PAKETE:
        themen, ereignisse, folgen = lesen(HIER / (name + ".txt")); t = {x["id"]: x for x in themen}
        for e in ereignisse:
            d = nach_name.get(e["de"]["name"])
            if not d:
                d = dict(name=e["de"]["name"], kat=e["kat"], thema=t[e["thema"]]["de"]["name"], text=e["de"]["text"], video="", en=dict(name=e["en"]["name"], thema=t[e["thema"]]["en"]["name"], text=e["en"]["text"]))
                daten.append(d)
            elif d["jahr"] != e["jahr"]: sys.exit(f"{e['id']}: Jahr anders als in src/ereignisse.csv")
            d.update(jahr=e["jahr"], lat=e["lat"], lon=e["lon"], id=e["id"], lp=name); d["en"]["name"] = e["en"]["name"]
            if e["q"]: d.setdefault("q", e["q"])
            for l in ("de", "en"): d.setdefault("w" + l, e[l]["wiki"])
            for feld, a, b in (("ursachen", "nach", "von"), ("folgen", "von", "nach")):
                if x := [k[b] for k in folgen if k[a] == e["id"]]: d[feld] = x
    ids = [d["id"] for d in daten if "id" in d]
    if len(ids) != len(set(ids)): sys.exit("id doppelt über mehrere Lernpakete: " + ", ".join(sorted({i for i in ids if ids.count(i) > 1})))

def main():
    liste = []
    for name in PAKETE:
        teile = lesen(HIER / (name + ".txt")); eintrag = {}
        for l, datei in (("en", name + ".json"), ("de", "de/" + name + ".json")):
            d = paket(name, l, *teile); z = HIER / datei; z.parent.mkdir(exist_ok=True)
            z.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); roh = z.read_bytes()
            x = {"file": datei, "language": d["meta"]["language"], "description": d["meta"]["description"], "bytes": len(roh), "sha1": hashlib.sha1(roh).hexdigest()[:12]}
            if l == "en": eintrag = {"title": d["meta"]["title"], **x, "structures": len(d["nodes"]), "connections": len(d["edges"])}
            else: eintrag["de"] = {**x, "label": d["meta"]["label"]}
        liste.append(eintrag); print(f"{name}: {len(teile[1])} Ereignisse, {len(teile[0])} Themen, {len(teile[2])} Folgen")
    (HIER / "index.json").write_text(json.dumps({"version": 1, "name": "ChronoGlobe", "about": {"icon": "🌍", "name": "History", "de": "Geschichte"}, "datasets": liste}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
if __name__ == "__main__": main()
