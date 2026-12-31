"""Erzeugt grenzen/ab<jahr>.json und grenzen/abschnitte.json.

Bis 1699: Cliopatria (CC BY 4.0). Ab 1700: OpenHistoricalMap (CC0); wo dort in einem Jahr
Gebiete fehlen, füllt Cliopatria die Lücke. Jedes Gebiet gilt von Jahr `v` bis Jahr `b`;
maßgeblich ist der Stand am 31. Dezember.

Aufruf: npm ci && pip install osmium shapely && python3 grenzen.py [--ohm planet.osm.pbf]
Lädt ohne --ohm den neuesten Abzug (rund 1,5 GB); Laufzeit einige Minuten.
"""
import datetime, io, json, pathlib, re, subprocess, sys, tempfile, urllib.parse, urllib.request, zipfile
import osmium, shapely
import zwerge
from shapely.geometry import mapping, shape

root = pathlib.Path(__file__).resolve().parent; ziel = root/"grenzen"
CLIO = "https://raw.githubusercontent.com/Seshat-Global-History-Databank/cliopatria/main/cliopatria.geojson.zip"
S3 = "https://s3.amazonaws.com/planet.openhistoricalmap.org/?list-type=2&prefix=planet/planet-"
OHM_AB, ENDE = 1700, 9999
# Namen, die auf der Karte anders heißen sollen als in OpenHistoricalMap
DEUTSCH = {"Ostdeutschland": "DDR"}

def hole(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "chronoglobe-grenzen"})).read()

def neuester_abzug(tmp):
    kurz = f"{datetime.date.today():%y}"
    namen = re.findall(r"<Key>planet/(planet-\d{6}_\d{4}\.osm\.pbf)</Key>", hole(S3 + kurz).decode())
    ziel_datei = tmp/"planet.osm.pbf"
    subprocess.run(["curl", "-sSfL", "-o", str(ziel_datei), "https://planet.openhistoricalmap.org/planet/" + sorted(namen)[-1]], check=True)
    return ziel_datei

def vereinfacht(features, tmp, name):
    """Gemeinsam vereinfachen, damit geteilte Grenzen deckungsgleich bleiben."""
    ein, aus = tmp/f"{name}.geojson", tmp/f"{name}-s.geojson"
    ein.write_text(json.dumps({"type": "FeatureCollection", "features": features}), encoding="utf-8")
    subprocess.run([str(root/"node_modules/.bin/mapshaper-xl"), "8gb", "-i", str(ein), "-simplify", "interval=20000", "keep-shapes",
        "-o", str(aus), "format=geojson", "precision=0.01"], check=True, capture_output=True)
    return [(x["properties"], shapely.make_valid(shape(x["geometry"]))) for x in json.loads(aus.read_text(encoding="utf-8"))["features"] if x["geometry"]]

def cliopatria(tmp):
    with zipfile.ZipFile(io.BytesIO(hole(CLIO))) as z:
        roh = json.loads(z.read("cliopatria.geojson"))["features"]
    aus = []
    for f in roh:
        p = f["properties"]
        # Namen in Klammern sind Sammeleinträge (Reich samt Vasallen); die Teile stehen einzeln da
        if p["Type"] != "POLITY" or p["Name"].startswith("("): continue
        herr = (p["MemberOf"] or "").split(";")[0].strip("() ")
        aus.append({"type": "Feature", "geometry": f["geometry"], "properties": {
            "n": p["Name"], "s": herr or p["Name"], "q": p["Wikidata"] or "", "v": p["FromYear"], "b": p["ToYear"]}})
    return vereinfacht(aus, tmp, "clio")

def jahr(datum):
    m = re.match(r"(-?\d+)(?:-(\d\d)(?:-(\d\d))?)?", datum.strip())
    return (int(m[1]), m[2], m[3]) if m else None

def openhistoricalmap(pbf, tmp):
    fabrik, aus = osmium.geom.GeoJSONFactory(), []
    filt = osmium.filter.TagFilter(("admin_level", "2"))
    # Erst die Ländergrenzen samt Wegen und Punkten herausziehen: der ganze Abzug sprengt den Speicher
    klein = tmp/"grenzen.osm.pbf"
    with osmium.BackReferenceWriter(str(klein), ref_src=str(pbf), overwrite=True) as raus:
        for r in osmium.FileProcessor(str(pbf), osmium.osm.RELATION).with_filter(filt):
            if r.tags.get("boundary") == "administrative": raus.add_relation(r)
    for o in osmium.FileProcessor(str(klein)).with_areas(filt):
        if not o.is_area() or o.from_way(): continue
        t = o.tags
        if t.get("boundary") != "administrative" or t.get("admin_level") != "2": continue
        if t.get("license") not in (None, "CC0", "CC0-1.0"): continue
        start, ende = jahr(t.get("start_date", "")), jahr(t.get("end_date", ""))
        if not start: continue
        # Stand am 31.12.: im Jahr des Endes zählt das Gebiet nur, wenn es bis Silvester bestand
        bis = ENDE if not ende else ende[0] if ende[1:] == ("12", "31") else ende[0] - 1
        if bis < max(start[0], OHM_AB): continue
        try: geo = fabrik.create_multipolygon(o)
        except RuntimeError: continue
        # Sofort grob ausdünnen (rund 2 km), sonst passen alle Grenzen zusammen nicht in den Speicher
        geo = mapping(shapely.simplify(shapely.from_geojson(geo), .02, preserve_topology=True))
        name = t.get("name:en") or t.get("name")
        if not name: continue
        deutsch = t.get("name:de") or ""
        aus.append({"type": "Feature", "geometry": geo, "properties": {
            "n": name, "s": name, "d": DEUTSCH.get(deutsch, deutsch), "v": max(start[0], OHM_AB), "b": bis}})
    # OHM rechnet Hoheitsgewässer mit; auf dem Globus zählt nur das Land
    land_datei = tmp/"land.geojson"
    subprocess.run([str(root/"node_modules/.bin/mapshaper"), "-i", str(root/"node_modules/world-atlas/land-50m.json"),
        "-o", str(land_datei), "format=geojson"], check=True, capture_output=True)
    roh = json.loads(land_datei.read_text(encoding="utf-8"))
    teile = [shapely.make_valid(shape(g)) for g in roh.get("geometries") or [f["geometry"] for f in roh["features"]]]
    land = shapely.get_parts(teile)
    baum = shapely.STRtree(land)
    beschnitten = []
    for p, g in vereinfacht(aus, tmp, "ohm"):
        nah = land[baum.query(g, predicate="intersects")]
        stuecke = shapely.intersection(nah, g)
        g = shapely.union_all(stuecke)
        if not g.is_empty: beschnitten.append((p, g))
    return beschnitten

def flaechen(g):
    return [x for x in shapely.get_parts(shapely.get_parts(g)) if x.geom_type == "Polygon"]

def nur_flaechen(g):
    """Linien und Punkte weg, die beim Verschneiden übrig bleiben."""
    return shapely.union_all(flaechen(g))

def luecken(clio, ohm):
    """Cliopatria-Gebiete ab 1700, abzüglich dessen, was OHM im selben Jahr zeigt."""
    geos = [g for _, g in ohm]
    baum = shapely.STRtree(geos)
    heute = max(p["b"] for p, _ in clio)
    fertig, aus = {}, []
    for p, g in clio:
        if p["b"] < OHM_AB: continue
        beruehrt = baum.query(g, predicate="intersects").tolist()
        lauf = None
        for j in range(max(p["v"], OHM_AB), p["b"] + 1):
            aktiv = tuple(sorted(i for i in beruehrt if ohm[i][0]["v"] <= j <= ohm[i][0]["b"]))
            if lauf and lauf[0] == aktiv: lauf[2] = j
            else:
                if lauf: aus.append((p, g, *lauf))
                lauf = [aktiv, j, j]
        if lauf: aus.append((p, g, *lauf))
    ergebnis = []
    for p, g, aktiv, v, b in aus:
        rest = g
        if aktiv:
            rest = nur_flaechen(shapely.make_valid(g.difference(shapely.union_all([geos[i] for i in aktiv]))))
            # Ränder, an denen sich beide Quellen nur knapp verfehlen, wegschneiden
            # Im Raster von 0,01° rechnen, sonst scheitert GEOS an fast deckungsgleichen Rändern
            rest = shapely.intersection(rest.buffer(-.4).buffer(.4), rest, grid_size=.01)
            gross = [x for x in flaechen(rest) if x.area > 8]
            if not gross: continue
            rest = shapely.union_all(gross)
        # Cliopatria endet 2024; was dann noch bestand, gilt weiter
        ergebnis.append(({**p, "v": v, "b": ENDE if b == heute else b}, rest))
    return ergebnis

def deutsche_namen(features):
    """Deutsche Namen zu den Wikidata-Kennungen der Cliopatria-Gebiete."""
    ids = sorted({p["q"] for p, _ in features if re.fullmatch(r"Q\d+", p.get("q", ""))})
    namen = {}
    for i in range(0, len(ids), 200):
        abfrage = ('SELECT ?q ?l WHERE { VALUES ?q {%s} ?q rdfs:label ?l FILTER(LANG(?l)="de") }'
                   % " ".join("wd:" + q for q in ids[i:i+200]))
        r = json.loads(hole("https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(abfrage)))
        for z in r["results"]["bindings"]:
            namen[z["q"]["value"].rsplit("/", 1)[1]] = z["l"]["value"]
    return namen

def ringe(poly):
    """Außenring im Uhrzeigersinn, Löcher dagegen; zu flache Ringe weg (sonst füllt globe.gl den ganzen Globus)."""
    aus = []
    for i, r in enumerate(poly):
        r = [[round(x, 2), round(y, 2)] for x, y in r]
        r = [q for k, q in enumerate(r) if not k or q != r[k-1]]
        a = sum(p[0]*q[1] - q[0]*p[1] for p, q in zip(r, r[1:])) / 2
        if abs(a) < 0.05:
            if i == 0: return []
            continue
        aus.append(r[::-1] if (a > 0) == (i == 0) else r)
    return aus

def ohne_kleinkram(g):
    """Inselchen und Löcher unter rund 2000 km² weg; das größte Stück bleibt immer."""
    teile = [shapely.Polygon(x.exterior, [h for h in x.interiors if shapely.Polygon(h).area > .2]) for x in flaechen(g)]
    groesstes = max(teile, key=lambda x: x.area, default=None)
    return shapely.union_all([x for x in teile if x.area > .2 or x is groesstes])

def zusammengefasst(features):
    """Aufeinanderfolgende Fassungen eines Gebiets, die auf dem Globus gleich aussehen, werden eine."""
    letzte, aus = {}, []
    for p, g in sorted(features, key=lambda x: (x[0]["v"], x[0]["b"])):
        key = (p["n"], p["s"])
        alt = letzte.get(key)
        # Höchstens ein halbes Quadratgrad Unterschied: Gebietswechsel wie Elsass-Lothringen bleiben sichtbar
        grenze = min(.02 * g.area, .5)
        if alt and p["v"] <= alt[0]["b"] + 1 and abs(alt[1].area - g.area) < grenze \
                and alt[1].symmetric_difference(g, grid_size=.01).area < grenze:
            alt[0]["b"] = max(alt[0]["b"], p["b"])
            continue
        letzte[key] = neu = (dict(p), g)
        aus.append(neu)
    return aus

def ohne_jahreszahl(name):
    """Aus „Frankreich (1947-1971)“ wird „Frankreich“; das Jahr wählt man ohnehin selbst."""
    return re.sub(r"\s*\(\s*\d{3,4}[^)]*\)$", "", name)

def schreibe(features):
    features = zusammengefasst([(p, k) for p, g in features if not (k := ohne_kleinkram(g)).is_empty])
    namen = deutsche_namen([x for x in features if "d" not in x[0]])
    fertig = []
    for p, g in features:
        # Lange Kanten unterteilen: auf der Kugel wölben sie sich sonst zum Pol und kreuzen den Umriss
        g = shapely.segmentize(g, 2)
        polys = [ringe([list(x.exterior.coords)] + [list(h.coords) for h in x.interiors]) for x in flaechen(g)]
        polys = [x for x in polys if x]
        if not polys: continue
        n, d = ohne_jahreszahl(p["n"]), ohne_jahreszahl(p.get("d") or namen.get(p.get("q"), ""))
        eig = {"n": n, "s": ohne_jahreszahl(p["s"]), "v": p["v"], "b": p["b"], "a": round(g.area, 1)}
        if d and d != n: eig["d"] = d
        text = json.dumps({"type": "Feature", "properties": eig, "geometry": {"type": "MultiPolygon", "coordinates": polys}},
                          ensure_ascii=False, separators=(",", ":"))
        fertig.append((p["v"], p["b"], text))
    # Abschnitte so wählen, dass keine Datei viel größer als nötig wird: ein Gebiet steht in jedem Abschnitt, den es berührt
    heute = max(v for v, _, _ in fertig)
    marken = sorted({v for v, _, _ in fertig})
    groesse = lambda a, e: sum(len(t) for v, b, t in fertig if v <= e and b >= a)
    anfaenge, a = [marken[0]], marken[0]
    for m in marken[1:]:
        schon = sum(len(t) for v, b, t in fertig if v <= a <= b)  # Grundstock zu Beginn des Abschnitts
        if groesse(a, m) > max(1_500_000, 2 * schon):
            a = m; anfaenge.append(a)
    for alt in ziel.glob("*.json"): alt.unlink()
    for i, a in enumerate(anfaenge):
        e = anfaenge[i+1] - 1 if i + 1 < len(anfaenge) else ENDE
        (ziel/f"ab{a}.json").write_text("[" + ",".join(t for v, b, t in fertig if v <= e and b >= a) + "]", encoding="utf-8")
    (ziel/"abschnitte.json").write_text(json.dumps(anfaenge))
    print(len(fertig), "Gebiete in", len(anfaenge), "Abschnitten")

def main():
    ziel.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        pbf = pathlib.Path(sys.argv[sys.argv.index("--ohm") + 1]) if "--ohm" in sys.argv else neuester_abzug(tmp)
        clio = cliopatria(tmp); print("Cliopatria:", len(clio), flush=True)
        ohm = openhistoricalmap(pbf, tmp); print("OpenHistoricalMap:", len(ohm), flush=True)
        frueh = [({**p, "b": min(p["b"], OHM_AB - 1)}, g) for p, g in clio if p["v"] < OHM_AB]
        fuell = luecken(clio, ohm); print("Lückenfüller:", len(fuell), flush=True)
    schreibe(frueh + ohm + fuell)
    zwerge.main()

if __name__ == "__main__":
    main()
