"""Sucht je Schlacht YouTube-Kandidaten (Schlüssel fügt der Proxy bzw. YT_KEY hinzu)."""
import csv, json, os, pathlib, urllib.parse, urllib.request
root = pathlib.Path(__file__).parent; cache = root/"kandidaten.json"
def api(pfad, **p):
    req = urllib.request.Request(f"https://www.googleapis.com/youtube/v3/{pfad}?{urllib.parse.urlencode(p)}")
    if os.environ.get("YT_KEY"): req.add_header("X-Goog-Api-Key", os.environ["YT_KEY"])
    return json.load(urllib.request.urlopen(req, timeout=30))
alle = json.loads(cache.read_text()) if cache.exists() else {}
for l in (root/"src/ereignisse.csv").read_text(encoding="utf-8").strip().split("\n")[1:]:
    jahr, name = l.split(";")[:2]
    if name in alle: continue
    zusatz = f" {abs(int(jahr))}" + (" v. Chr." if int(jahr) < 0 else "")
    s = api("search", part="id", type="video", q=f"{name}{zusatz} Doku", maxResults=15,
            videoEmbeddable="true", relevanceLanguage="de", regionCode="DE")
    ids = ",".join(i["id"]["videoId"] for i in s["items"])
    d = api("videos", part="snippet,contentDetails,statistics,status", id=ids)["items"] if ids else []
    alle[name] = [dict(id=v["id"], titel=v["snippet"]["title"], kanal=v["snippet"]["channelTitle"],
        dauer=v["contentDetails"]["duration"], views=int(v["statistics"].get("viewCount", 0)),
        sprache=v["snippet"].get("defaultAudioLanguage", ""), embed=v["status"]["embeddable"],
        gesperrt=v["contentDetails"].get("regionRestriction", {})) for v in d]
    cache.write_text(json.dumps(alle, ensure_ascii=False, indent=1))
print(len(alle), "Ereignisse durchsucht")
