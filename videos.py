"""Ordnet Videos bekannter Doku-Kanäle den Einträgen zu -> punkte/videos.json. Aufruf: python3 videos.py
Liest die ganzen Upload-Listen (1 Einheit je 50 Videos statt 100 je Suche). Zwischenstand in .cache/."""
import json, pathlib, re, unicodedata, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
root = pathlib.Path(__file__).parent; cache = root/".cache"; cache.mkdir(exist_ok=True)
KANAELE = {  # Reihenfolge = Vorrang
 "de": "TerraXHistory MrWissen2goGeschichte ARTEde TerraXLeschundCo DWDoku kurzgesagtDE SWRDoku WDRDoku NDRDoku ZDF WELTDoku 100SekundenPhysik Kommandokunst Geschichtsfenster MrWissen2go PlanetSchule deutschesmuseum Doktorwhatson BayerischerRundfunk",
 "en": "KingsandGenerals EpicHistoryTV TEDEd HistoriaCivilis OverSimplified HistoryMarche ExtraHistory DWDocumentary TheGreatWar WorldWarTwo RealTimeHistory FallofCivilizations kurzgesagt veritasium crashcourse TimelineChannel RealEngineering HISTORY BazBattles SandRhomanHistory HistoryHit InvictaHistory thearmchairhistorian TheOperationsRoom Biographics geographicstravel ToldinStone HistoryTime Voicesofthepast FeatureHistory Knowledgia SimpleHistory MarkFeltonProductions AmericanBattlefieldTrust ReligionForBreakfast LetsTalkReligion greatartexplained CuriousMuse TheB1M PracticalEngineeringChannel NativLang smithsonianchannel BritishMuseum metmuseum tate UNESCO DeutscheGrammophon NatGeo"}

def api(pfad, **p):
    req = urllib.request.Request(f"https://www.googleapis.com/youtube/v3/{pfad}?{urllib.parse.urlencode(p)}")
    for versuch in range(3):
        try: return json.load(urllib.request.urlopen(req, timeout=60))
        except TimeoutError:
            if versuch == 2: raise

def uploads(handle):
    datei = cache/f"kanal_{handle}.json"
    if datei.exists(): return json.loads(datei.read_text())
    c = api("channels", part="snippet,contentDetails", forHandle=handle)["items"][0]
    liste, seite = [], ""
    for _ in range(300):
        s = api("playlistItems", part="snippet", playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=50, pageToken=seite)
        liste += [[i["snippet"]["resourceId"]["videoId"], i["snippet"]["title"], c["snippet"]["title"]] for i in s["items"]]
        seite = s.get("nextPageToken")
        if not seite: break
    datei.write_text(json.dumps(liste, ensure_ascii=False)); print(handle, len(liste), flush=True)
    return liste

def worte(s):
    s = s.lower().replace("ß", "ss")
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue")): s = s.replace(a, b)
    s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
    w = " ".join(re.findall(r"[a-z0-9]+", s))
    w = re.sub(r"\b(schlacht|belagerung) (bei|von|um|am|an der|an den|in der|im|auf dem|auf den) ", r"\1 ", w)
    w = re.sub(r"\b(battle|siege) (of|at|for) (the )?", r"\1 ", w)
    return w.split()

# Namen, die als Wort in Titeln zu oft etwas anderes meinen
ZU_ALLGEMEIN = set("revolution tsunami erdbeben freiheit frieden liberty america europa africa national universal titanic phoenix atlantis pompeii genesis aurora olympia cornelius franziskus elisabeth".split()) - {"titanic", "pompeii", "atlantis"}

NICHT = {"Q1427503", "Q707008"}  # Goldenes Tor (Kiew) und Rapper Jim Jones: Titel meinen anderes

# Einwortnamen, bei denen die Titel jemand oder etwas anderes meinen
NICHT_SO = {"de": "Johannes Christina Victoria Madonna Babylon Königsberg", "en": "Victoria Madonna Martial Clement Ferdowsi Solomon Persepolis Ctesiphon Pergamon Ptolemy Taranto D’Angelo Palenque"}

def register(sprache):
    namen = {}
    for datei in (root/"punkte").glob("*.json"):
        if datei.stem in ("videos", "staedte", "noaa", "ucdp", "zusatz", "religion"): continue
        for z in json.loads(datei.read_text(encoding="utf-8")):
            q, jahr, n, person = z[0], z[1], z[4], z[13]
            if q in NICHT: continue
            name = z[5] if sprache == "de" else (z[6] or z[5])
            if name in NICHT_SO[sprache].split(): continue
            w = worte(re.sub(r"\(.*?\)", "", name))
            if not w: continue
            if len(w) == 1 and (len(w[0]) < 6 or n < (80 if person else 50) or w[0] in ZU_ALLGEMEIN): continue
            if sum(map(len, w)) < 7 or (len(w) == 1 and z[11] == "Heiliger"): continue
            namen.setdefault(tuple(w), []).append((n, q))
    aus = {}
    for w, l in namen.items():  # gleichnamige nur, wenn einer klar der bekannteste ist
        l.sort(reverse=True)
        if len(l) == 1 or l[0][0] >= 3 * l[1][0]: aus[w] = l[0][1]
    return aus

with ThreadPoolExecutor(6) as p:  # Listen gleichzeitig laden, danach aus dem Zwischenstand
    list(p.map(uploads, " ".join(KANAELE.values()).split()))

kandidaten = {}  # (sprache, q) -> [(wert, id, titel, kanal)]
for sprache, handles in KANAELE.items():
    reg = register(sprache); laengste = max(map(len, reg))
    for vorrang, handle in enumerate(handles.split()):
        for vid, titel, kanal in uploads(handle):
            if re.search(r"#shorts|trailer|teaser|livestream|\blive\b|podcast|running wild|#sponsor$|online battle|total war:|kunst \+ krempel|zaungespräche", titel, re.I): continue
            w = worte(titel); i = 0
            while i < len(w):
                for l in range(min(laengste, len(w) - i), 0, -1):
                    q = reg.get(tuple(w[i:i+l]))
                    if q and i and w[i-1] in ("uss", "hms", "ss"): q = None  # Schiffe, nicht Personen
                    if q:  # früh im Titel = Hauptthema
                        kandidaten.setdefault((sprache, q), []).append(((i > 6, vorrang, i), vid, titel, kanal)); i += l - 1; break
                i += 1

# nur abspielbare, einbettbare Videos ab drei Minuten
ids = sorted({k[1] for l in kandidaten.values() for k in sorted(l)[:4]})
gut = set()
for i in range(0, len(ids), 50):
    for v in api("videos", part="contentDetails,status", id=",".join(ids[i:i+50]))["items"]:
        d = v["contentDetails"]; m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", d["duration"])
        sek = sum(int(x or 0) * f for x, f in zip(m.groups(), (3600, 60, 1))) if m else 0
        r = d.get("regionRestriction", {})
        if v["status"]["embeddable"] and v["status"]["privacyStatus"] == "public" and sek >= 180 and "DE" not in r.get("blocked", []) and ("allowed" not in r or "DE" in r["allowed"]):
            gut.add(v["id"])
aus = {}
for (sprache, q), l in kandidaten.items():
    for _, vid, titel, kanal in sorted(l):
        if vid in gut:
            aus.setdefault(q, {})[sprache] = [vid, titel, kanal]; break
# von Hand aus der YouTube-Suche ausgewählt (deutsch), hat Vorrang vor der automatischen Zuordnung
for q, v in json.loads((root/"src/videos_wikidata.json").read_text(encoding="utf-8")).items():
    aus.setdefault(q, {})["de"] = v
(root/"punkte"/"videos.json").write_text(json.dumps(aus, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(aus), "Einträge mit Video,", sum("de" in v for v in aus.values()), "deutsch,", sum("en" in v for v in aus.values()), "englisch")
