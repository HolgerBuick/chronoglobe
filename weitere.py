"""Baut punkte/noaa.json, punkte/ucdp.json und ebenen/kriegstote.json.
Vorher: npm ci, python3 noaa.py und das Archiv ged261-csv.zip von https://ucdp.uu.se/downloads/ nach .cache/ged/ entpacken.
NOAA NCEI Hazard Database: gemeinfrei. UCDP GED 26.1: CC BY 4.0."""
import collections, csv, json, math, pathlib, re, subprocess, zlib
root = pathlib.Path(__file__).parent; C = root/".cache"
js = "const c=require('i18n-iso-countries');for(const l of['de','en'])c.registerLocale(require('i18n-iso-countries/langs/'+l+'.json'));const o={};for(const[k,v]of Object.entries(c.getNames('en',{select:'all'})))for(const n of v)o[n.toLowerCase()]=[c.alpha2ToAlpha3(k),c.getName(k,'de'),v[0]];console.log(JSON.stringify(o))"
ISO = json.loads(subprocess.check_output(["node", "-e", js], cwd=root, text=True))
def iso(code, de, en): return [code, de, en]
ISO.update({"usa": iso("USA", "USA", "USA"), "united states": iso("USA", "USA", "USA"), "united states of america": iso("USA", "USA", "USA"), "usa territory": iso("USA", "USA", "USA"),
 "uk": iso("GBR", "Großbritannien", "United Kingdom"), "united kingdom": iso("GBR", "Großbritannien", "United Kingdom"), "uk territory": iso("GBR", "Großbritannien", "United Kingdom"), "scotland": iso("GBR", "Schottland", "Scotland"),
 "russia": iso("RUS", "Russland", "Russia"), "china": iso("CHN", "China", "China"), "iran": iso("IRN", "Iran", "Iran"), "syria": iso("SYR", "Syrien", "Syria"), "south korea": iso("KOR", "Südkorea", "South Korea"), "north korea": iso("PRK", "Nordkorea", "North Korea"), "korea": iso("KOR", "Korea", "Korea"),
 "taiwan": iso("TWN", "Taiwan", "Taiwan"), "vietnam": iso("VNM", "Vietnam", "Vietnam"), "laos": iso("LAO", "Laos", "Laos"), "tanzania": iso("TZA", "Tansania", "Tanzania"), "bolivia": iso("BOL", "Bolivien", "Bolivia"), "venezuela": iso("VEN", "Venezuela", "Venezuela"),
 "moldova": iso("MDA", "Moldau", "Moldova"), "czech republic": iso("CZE", "Tschechien", "Czechia"), "bosnia-herzegovina": iso("BIH", "Bosnien und Herzegowina", "Bosnia and Herzegovina"), "ivory coast": iso("CIV", "Elfenbeinküste", "Ivory Coast"), "cote d'ivoire": iso("CIV", "Elfenbeinküste", "Ivory Coast"),
 "dr congo": iso("COD", "DR Kongo", "DR Congo"), "congo, drc": iso("COD", "DR Kongo", "DR Congo"), "congo": iso("COG", "Republik Kongo", "Republic of the Congo"), "myanmar": iso("MMR", "Myanmar", "Myanmar"), "turkey": iso("TUR", "Türkei", "Turkey"),
 "north macedonia": iso("MKD", "Nordmazedonien", "North Macedonia"), "eswatini": iso("SWZ", "Eswatini", "Eswatini"), "kingdom of eswatini": iso("SWZ", "Eswatini", "Eswatini"), "holland": iso("NLD", "Niederlande", "Netherlands"), "trinidad": iso("TTO", "Trinidad", "Trinidad"),
 "solomon is.": iso("SLB", "Salomonen", "Solomon Islands"), "micronesia, fed. states of": iso("FSM", "Mikronesien", "Micronesia"), "marshall islands, rep. of": iso("MHL", "Marshallinseln", "Marshall Islands"), "st. kitts & nevis": iso("KNA", "St. Kitts und Nevis", "St. Kitts and Nevis"), "st. vincent & the grenadines": iso("VCT", "St. Vincent", "St. Vincent"), "saint vincent and the grenadines": iso("VCT", "St. Vincent", "St. Vincent"), "naoero": iso("NRU", "Nauru", "Nauru"),
 "azores": iso("PRT", "Azoren", "Azores"), "canary islands": iso("ESP", "Kanarische Inseln", "Canary Islands"), "kermadec islands": iso("NZL", "Kermadecinseln", "Kermadec Islands"), "reunion": iso("REU", "Réunion", "Réunion"), "cape verde": iso("CPV", "Kap Verde", "Cape Verde"), "south georgia and the south sandwich islands": iso("SGS", "Südgeorgien", "South Georgia"),
 "atlantic ocean": iso(None, "Atlantik", "Atlantic Ocean"), "pacific ocean": iso(None, "Pazifik", "Pacific Ocean"), "northwest pacific ocean": iso(None, "Nordwestpazifik", "Northwest Pacific"), "indian ocean": iso(None, "Indischer Ozean", "Indian Ocean"), "baltic sea": iso(None, "Ostsee", "Baltic Sea"), "north sea": iso(None, "Nordsee", "North Sea"), "bering sea": iso(None, "Beringmeer", "Bering Sea"), "dead sea": iso(None, "Totes Meer", "Dead Sea"), "east china sea": iso(None, "Ostchinesisches Meer", "East China Sea"), "irish sea": iso(None, "Irische See", "Irish Sea"), "solomon sea": iso(None, "Salomonensee", "Solomon Sea"), "tasman sea": iso(None, "Tasmansee", "Tasman Sea")})
fehlt = collections.Counter()
def land(n, jahr=2026):
    if not n: return [None, "", ""]
    if n == "Russia (Soviet Union)" and jahr < 1992: return ["RUS", "Sowjetunion", "Soviet Union"]
    if n == "Serbia (Yugoslavia)" and jahr < 2006: return ["SRB", "Jugoslawien", "Yugoslavia"]
    k = re.sub(r"\s*\(.*", "", n).strip().lower()
    if k not in ISO: fehlt[n] += 1
    return ISO.get(k, [None, n.title() if n.isupper() else n, n.title() if n.isupper() else n])
def ort(name, l):
    """'CHINA:  S. XINJIANG, BACHU' → 'S. Xinjiang, Bachu'"""
    teile = [x.strip() for x in re.split(r":", name or "") if x.strip()]
    if len(teile) > 1: teile = teile[1:]
    s = ", ".join(teile).title().replace("'S", "'s").replace(" And ", " and ").replace(" Of", " of")
    s = ", ".join([x.strip() for x in s.split(",") if x.strip()][:3])
    return "" if s.lower() in (l[1].lower(), l[2].lower()) else s
def name(art, o, l, i):
    x = l[i]; return f"{art}: {o}" + (f" ({x})" if x and x.lower() not in o.lower() else "") if o else f"{art}: {x}"
def schreibe(ziel, d):
    (root/ziel).write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

# --- Naturgewalten
lade = lambda a: json.loads((C/f"noaa_{a}.json").read_text())
wd = [r for r in json.loads((root/"punkte/natur.json").read_text(encoding="utf-8"))]
wdjahr = collections.defaultdict(list)
for r in wd: wdjahr[r[1]].append(r)
def nah(a, b, c, d, grad): return abs(a-c) <= grad and min(abs(b-d), 360-abs(b-d)) * math.cos(math.radians(a)) <= grad
neu, zu, wo = [], {}, {}
def dazu(id_, x, arten, art, o, fakt, n, grad=2):
    if x.get("latitude") is None or x.get("longitude") is None or not -3000 <= x["year"] <= 2026: return
    l = land(x.get("country")); lat, lon = round(x["latitude"], 2), round(x["longitude"], 2)
    fakt = {k: v for k, v in fakt.items() if v}
    # Bei mehreren möglichen Wikidata-Einträgen (Serien im selben Jahr) lieber keinen anfassen
    passt = [r for r in wdjahr[x["year"]] if r[11] in arten and nah(lat, lon, r[2], r[3], grad)]
    if len(passt) == 1 and passt[0][0] not in zu:
        zu[passt[0][0]] = fakt; wo[id_] = fakt; return
    neu.append([id_, x["year"], lat, lon, n, name(art[0], o, l, 1), name(art[1], o, l, 2), 0, 0, "", "", art[0], art[1], 0, fakt]); wo[id_] = fakt
tote = lambda x: x.get("deathsTotal") or x.get("deaths") or 0
ruhm = lambda t: round(12 * math.log10(t)) if t > 1 else 0
for x in sorted(lade("earthquakes"), key=lambda x: -tote(x)):
    m = x.get("eqMagnitude") or 0
    if tote(x) or m >= 7.5:
        dazu(f"eq{x['id']}", x, ("Erdbeben", "Tsunami"), ("Erdbeben", "Earthquake"), ort(x.get("locationName"), land(x.get("country"))), {"m": m, "t": tote(x)}, max(ruhm(tote(x)), round((m-6)*12)))
for x in sorted(lade("volcanoes"), key=lambda x: -(x.get("vei") or 0)):
    v = x.get("vei") or 0
    dazu(f"vo{x['id']}", x, ("Vulkanausbruch",), ("Vulkanausbruch", "Volcanic eruption"), re.sub(r"^([^,]+), (.+)$", r"\2 \1", x["name"]), {"v": v, "t": tote(x)}, max(ruhm(tote(x)), v*10), 1)
for x in sorted(lade("tsunamis"), key=lambda x: -tote(x)):
    h = x.get("maxWaterHeight") or 0
    # Der Auslöser ist schon dabei: nur die Wellenhöhe ergänzen
    auslöser = wo.get(f"eq{x.get('earthquakeEventId')}") or wo.get(f"vo{x.get('volcanoEventId')}")
    if auslöser is not None:
        if h: auslöser["h"] = h
        continue
    if (x.get("eventValidity") or 0) >= 3 and (tote(x) or h >= 2):
        dazu(f"ts{x['id']}", x, ("Tsunami", "Erdbeben"), ("Tsunami", "Tsunami"), ort(x.get("locationName"), land(x.get("country"))), {"h": h, "t": tote(x)}, max(ruhm(tote(x)), round(min(h, 40))))
neu.sort(key=lambda r: -r[4])
schreibe("punkte/noaa.json", {"neu": neu, "zu": zu})
print("NOAA:", len(neu), "neue,", len(zu), "zu Wikidata,", collections.Counter(r[11] for r in neu))

# --- Bewaffnete Konflikte seit 1989
def seite(s, j):
    if s == "Civilians": return "Zivilisten", "civilians"
    m = re.findall(r"Government of ([^,]+)", s)
    if not m: return s, s
    return tuple("Regierung" * (i == 1) + "Government" * (i == 2) + " (" + ", ".join(land(x, j)[i] for x in m) + ")" for i in (1, 2))
def region(s):
    return re.sub(r"\s+(province|state|governorate|oblast|district|region|department|prefecture|county|division|republic)$", "", s or "", flags=re.I)
g, L = {}, collections.defaultdict(lambda: collections.Counter())
ARTEN = {"1": ("Bewaffneter Konflikt", "Armed conflict"), "2": ("Kampf nichtstaatlicher Gruppen", "Non-state conflict"), "3": ("Gewalt gegen Zivilisten", "Violence against civilians")}
with open(next((C/"ged").glob("GEDEvent*.csv")), encoding="utf-8") as f:
    for z in csv.DictReader(f):
        b = int(z["best"]); j = int(z["year"])
        if not b: continue
        L[land(z["country"])[0]][j] += b
        e = g.setdefault((z["dyad_new_id"], z["country"], z["adm_1"], j), {"t": 0, "n": 0, "orte": collections.Counter(), "z": z})
        e["t"] += b; e["n"] += 1; e["orte"][(z["latitude"], z["longitude"])] += b
aus = []
for (dyad, l, adm, j), e in g.items():
    if e["t"] < 100: continue
    z = e["z"]; a, b = seite(z["side_a"], j), seite(z["side_b"], j); r = region(adm); ln = land(l, j)
    # Punkt: der Ort mit den meisten Opfern, nicht ein errechneter Mittelpunkt
    lat, lon = max(e["orte"], key=e["orte"].get)
    n = [f"{a[i]} {'gegen' if i == 0 else 'vs.' if z['type_of_violence'] != '3' else 'against'} {b[i]}: {r + ', ' if r else ''}{ln[i+1]}" for i in (0, 1)]
    aus.append([f"uc{zlib.crc32(f'{dyad}|{l}|{adm}|{j}'.encode())}", j, round(float(lat), 2), round(float(lon), 2), round(11 * math.log10(e["t"])), *n, 0, 0, "", "", *ARTEN[z["type_of_violence"]], 0, {"u": e["t"], "e": e["n"]}])
aus.sort(key=lambda r: -r[4]); assert len({r[0] for r in aus}) == len(aus)
schreibe("punkte/ucdp.json", aus)
schreibe("ebenen/kriegstote.json", {k: [[j, v[j]] for j in sorted(v)] for k, v in sorted(L.items(), key=lambda x: str(x[0])) if k})
print("UCDP:", len(aus), "| Länder:", len(L), "| ohne Übersetzung:", dict(fehlt))
import random; random.seed(3)
for r in random.sample(neu, 14) + random.sample(aus, 14): print(r)
