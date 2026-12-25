"""Holt Punkte mit Ort und Jahr von Wikidata (CC0) nach punkte/<kategorie>.json. Aufruf: python3 wikidata.py
Zwischenstände liegen in .cache/, ein neuer Lauf setzt dort fort (.cache löschen = alles neu holen)."""
import json, pathlib, time, urllib.request, urllib.parse, urllib.error
root = pathlib.Path(__file__).parent; ziel = root/"punkte"; ziel.mkdir(exist_ok=True); cache = root/".cache"; cache.mkdir(exist_ok=True)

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

# Art: (Kategorie, Wikidata-Typ, Mindestzahl Wikipedia-Sprachen, deutsch, englisch)
EREIGNIS = [
 ("macht","Q178561",3,"Schlacht","Battle"), ("macht","Q188055",3,"Belagerung","Siege"),
 ("freiheit","Q10931",5,"Revolution","Revolution"), ("freiheit","Q124734",5,"Aufstand","Rebellion"), ("freiheit","Q625298",5,"Friedensvertrag","Peace treaty"),
 ("freiheit","Q273120",10,"Protest","Protest"),
 ("natur","Q7944",4,"Erdbeben","Earthquake"), ("natur","Q7692360",2,"Vulkanausbruch","Volcanic eruption"), ("natur","Q8092",8,"Wirbelsturm","Tropical cyclone"),
 ("natur","Q8068",6,"Überschwemmung","Flood"), ("natur","Q44512",5,"Epidemie","Epidemic"), ("natur","Q8070",4,"Tsunami","Tsunami"),
 ("entdecken","Q2401485",4,"Expedition","Expedition"),
 ("sport","Q159821",5,"Olympische Sommerspiele","Summer Olympics"), ("sport","Q82414",5,"Olympische Winterspiele","Winter Olympics"), ("sport","Q19317",5,"Fußball-Weltmeisterschaft","FIFA World Cup"),
 ("technik","Q744913",8,"Flugzeugunglück","Aviation accident"), ("technik","Q1078765",4,"Eisenbahnunglück","Rail accident"), ("technik","Q906512",4,"Schiffsunglück","Shipwreck"),
]
BAU = [  # Jahr = Gründung oder Bau
 ("kunst","Q2977",8,"Kathedrale","Cathedral"), ("kunst","Q23413",10,"Burg","Castle"), ("kunst","Q16560",12,"Palast","Palace"), ("kunst","Q44539",8,"Tempel","Temple"),
 ("kunst","Q12280",12,"Brücke","Bridge"), ("kunst","Q11303",15,"Wolkenkratzer","Skyscraper"), ("kunst","Q33506",20,"Museum","Museum"), ("kunst","Q839954",15,"Ausgrabungsstätte","Archaeological site"),
 ("glaube","Q44613",5,"Kloster","Monastery"), ("glaube","Q32815",10,"Moschee","Mosque"), ("glaube","Q34627",10,"Synagoge","Synagogue"),
 ("wissen","Q3918",15,"Universität","University"), ("wissen","Q62832",8,"Sternwarte","Observatory"), ("wissen","Q7075",20,"Bibliothek","Library"),
 ("technik","Q12323",8,"Staudamm","Dam"), ("technik","Q134447",8,"Kernkraftwerk","Nuclear power plant"), ("technik","Q12284",10,"Kanal","Canal"), ("technik","Q1248784",25,"Flughafen","Airport"), ("technik","Q39715",10,"Leuchtturm","Lighthouse"),
 ("sport","Q483110",20,"Stadion","Stadium"),
 ("klang","Q24354",12,"Theater","Theatre"), ("klang","Q153562",8,"Opernhaus","Opera house"),
 ("staedte","Q515",40,"Stadt","City"), ("staedte","Q15661340",10,"Antike Stadt","Ancient city"),
]
PERSON = [  # Jahr und Ort der Geburt
 ("klang","Q36834",20,"Komponist","Composer"), ("klang","Q49757",30,"Dichter","Poet"), ("klang","Q6625963",35,"Romanautor","Novelist"), ("klang","Q214917",30,"Dramatiker","Playwright"),
 ("kunst","Q1028181",20,"Maler","Painter"), ("kunst","Q1281618",20,"Bildhauer","Sculptor"), ("kunst","Q42973",20,"Architekt","Architect"), ("kunst","Q2526255",45,"Filmregisseur","Film director"),
 ("wissen","Q169470",20,"Physiker","Physicist"), ("wissen","Q170790",20,"Mathematiker","Mathematician"), ("wissen","Q593644",20,"Chemiker","Chemist"), ("wissen","Q11063",20,"Astronom","Astronomer"),
 ("wissen","Q864503",20,"Biologe","Biologist"), ("wissen","Q205375",20,"Erfinder","Inventor"), ("wissen","Q39631",35,"Arzt","Physician"),
 ("glaube","Q4964182",25,"Philosoph","Philosopher"), ("glaube","Q1234713",20,"Theologe","Theologian"), ("glaube","Q43115",0,"Heiliger","Saint"),
 ("entdecken","Q11900058",10,"Entdecker","Explorer"), ("entdecken","Q11631",10,"Raumfahrer","Astronaut"),
 ("freiheit","Q1476215",15,"Menschenrechtler","Human rights activist"), ("freiheit","Q3242115",15,"Revolutionär","Revolutionary"),
 ("macht","Q116",30,"Monarch","Monarch"), ("macht","Q47064",25,"Militär","Military officer"),
 ("macht","Q82955",60,"Politiker","Politician"), ("klang","Q36180",50,"Schriftsteller","Writer"), ("klang","Q177220",60,"Sänger","Singer"), ("klang","Q33999",70,"Schauspieler","Actor"),
 ("sport","Q937857",60,"Fußballspieler","Footballer"), ("sport","Q11513337",30,"Leichtathlet","Athlete"), ("sport","Q10833314",40,"Tennisspieler","Tennis player"),
]

def muster(art, typ, n):
    if typ in ("Q159821", "Q82414", "Q19317"):  # Sportturniere: Austragungsort, sonst Gastgeberland
        return f"?s wdt:P31|wdt:P179|wdt:P3450 wd:{typ}; wikibase:sitelinks ?n. FILTER(?n>={n}) OPTIONAL {{?s wdt:P276/wdt:P625 ?k1}} OPTIONAL {{?s wdt:P17/wdt:P625 ?k2}} BIND(COALESCE(?k1,?k2) AS ?c) OPTIONAL {{?s wdt:P585 ?d1}} OPTIONAL {{?s wdt:P580 ?d2}} BIND(COALESCE(?d1,?d2) AS ?d)"
    ort = "OPTIONAL {?s wdt:P625 ?k1} OPTIONAL {?s wdt:P276/wdt:P625 ?k2} BIND(COALESCE(?k1,?k2) AS ?c)"
    if art == "e":
        return f"?s wdt:P31/wdt:P279* wd:{typ}; wikibase:sitelinks ?n. FILTER(?n>={n}) {ort} OPTIONAL {{?s wdt:P585 ?d1}} OPTIONAL {{?s wdt:P580 ?d2}} BIND(COALESCE(?d1,?d2) AS ?d)"
    if art == "b":
        return f"?s wdt:P31/wdt:P279* wd:{typ}; wikibase:sitelinks ?n; wdt:P625 ?c; wdt:P571 ?d. FILTER(?n>={n})"
    if typ == "Q43115":  # Heilige: kein Beruf, sondern Heiligsprechung
        return f"?s wdt:P411 wd:{typ}; wikibase:sitelinks ?n; wdt:P569 ?d; wdt:P19/wdt:P625 ?c. FILTER(?n>=15)"
    return f"?s wdt:P106 wd:{typ}; wikibase:sitelinks ?n. FILTER(?n>={n}) ?s wdt:P569 ?d; wdt:P19/wdt:P625 ?c."

# Jüngere Bauarten: ältere Jahreszahlen sind Fehler bei Wikidata (z. B. ein Stadion von 1770)
FRUEHESTENS = {"Q483110": 1800, "Q1248784": 1900, "Q134447": 1950, "Q11303": 1880}

alle, fehlt = {}, []
for art, liste in (("e", EREIGNIS), ("b", BAU), ("p", PERSON)):
    for kat, typ, n, de, en in liste:
        datei = cache/f"{typ}.json"
        if datei.exists():
            zeilen = json.loads(datei.read_text())
        else:
            zeilen = frage(f"SELECT ?s ?c ?d ?n WHERE {{ {muster(art, typ, n)} FILTER(BOUND(?c) && BOUND(?d)) }}")
            if zeilen is None:
                fehlt.append(en); print("FEHLT", en, flush=True); continue
            datei.write_text(json.dumps(zeilen)); time.sleep(1)
        neu = 0
        for z in zeilen:
            q = z["s"].rsplit("/", 1)[1]
            if not z["c"].startswith("Point("): continue
            if q in alle:
                if art == "p" and alle[q]["person"]: alle[q]["auch"].append((kat, de, en))  # weiterer Beruf
                continue
            try:
                lon, lat = map(float, z["c"][6:-1].split()); d = z["d"]; jahr = int(d[:d.index("-", 1)])
            except ValueError:
                continue
            jahr -= jahr <= 0  # Wikidata zählt v. Chr. mit Jahr 0
            if not FRUEHESTENS.get(typ, -3500) <= jahr <= 2026: continue
            alle[q] = dict(q=q, kat=kat, j=jahr, lat=round(lat, 2), lon=round(lon, 2), n=int(z["n"]), art=[de, en], person=art == "p", auch=[]); neu += 1
        print(en, neu, "gesamt", len(alle), flush=True)

# Namen, Kurzbeschreibung und Wikipedia-Artikel
texte = cache/"texte.json"
t = json.loads(texte.read_text()) if texte.exists() else {}
offen = [q for q in alle if q not in t]
for i in range(0, len(offen), 400):
    teil = offen[i:i+400]
    zeilen = frage("""SELECT ?s ?de ?en ?xde ?xen ?wde ?wen WHERE { VALUES ?s {%s}
      OPTIONAL {?s rdfs:label ?de FILTER(LANG(?de)="de")} OPTIONAL {?s rdfs:label ?en FILTER(LANG(?en)="en")}
      OPTIONAL {?s schema:description ?xde FILTER(LANG(?xde)="de")} OPTIONAL {?s schema:description ?xen FILTER(LANG(?xen)="en")}
      OPTIONAL {?wde schema:about ?s; schema:isPartOf <https://de.wikipedia.org/>} OPTIONAL {?wen schema:about ?s; schema:isPartOf <https://en.wikipedia.org/>} }""" % " ".join("wd:" + q for q in teil))
    if zeilen is None: continue
    for z in zeilen:
        for k in ("wde", "wen"):
            if k in z: z[k] = urllib.parse.unquote(z[k].split("/wiki/", 1)[1]).replace("_", " ")
        t[z.pop("s").rsplit("/", 1)[1]] = z
    if i % 8000 < 400 or i + 400 >= len(offen): texte.write_text(json.dumps(t, ensure_ascii=False)); print("Namen", i + len(teil), "/", len(offen), flush=True)
    time.sleep(.3)

aus = {}
for q, e in alle.items():
    x = t.get(q, {})
    name = x.get("de") or x.get("en")
    if not name or not ("wde" in x or "wen" in x): continue
    if e["auch"]:  # Beruf nehmen, der in der Kurzbeschreibung zuerst steht ("deutscher Philosoph")
        texte_ = (x.get("xde", "").lower(), x.get("xen", "").lower())
        wo = [(min([i for i in (texte_[0].find(d.lower()), texte_[1].find(a.lower())) if i >= 0], default=999), k, d, a) for k, d, a in [(e["kat"], *e["art"])] + e["auch"]]
        _, e["kat"], *e["art"] = min(wo, key=lambda w: w[0])
    kurz = lambda w, l: 1 if x.get(w) == x.get(l) and w in x else x.get(w, 0)
    aus.setdefault(e["kat"], []).append([q, e["j"], e["lat"], e["lon"], e["n"], name, x.get("en") or 0, kurz("wde", "de"), kurz("wen", "en"),
        x.get("xde", "")[:90], x.get("xen", "")[:90], e["art"][0], e["art"][1], int(e["person"])])
zahlen = {}
for kat, zeilen in aus.items():
    zeilen.sort(key=lambda z: -z[4])  # bekannteste zuerst
    (ziel/f"{kat}.json").write_text(json.dumps(zeilen, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    zahlen[kat] = len(zeilen)
print(zahlen, sum(zahlen.values()), "Punkte; nicht geholt:", fehlt)
