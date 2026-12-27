"""Welcher Religion gehören die Einträge der Kategorie „Glaube“ an? Schreibt punkte/religion.json {Kennung: Kürzel}.
Aufruf nach wikidata.py: python3 religion.py"""
import json, pathlib
from abfrage import frage
root = pathlib.Path(__file__).resolve().parent
OBEN = dict(Q5043="c", Q432="i", Q9089="h", Q748="b", Q9268="j", Q9316="s", Q9601="z", Q9598="k", Q9581="k", Q812767="n")
# Wo Wikidata nichts sagt, verrät es die Art
ART = {"Moschee": "i", "Synagoge": "j", "Papst": "c", "Buddhistischer Tempel": "b", "Hindutempel": "h", "Shintō-Schrein": "n", "Gurdwara": "s"}

def stuecke(a, n):
    for i in range(0, len(a), n): yield a[i:i + n]

def werte(a): return " ".join("wd:" + q for q in a)

def main():
    eintraege = json.loads((root/"punkte/glaube.json").read_text(encoding="utf-8"))
    von = {}  # Eintrag -> Religionen laut P140
    for teil in stuecke([e[0] for e in eintraege], 300):
        r = frage("SELECT ?s ?r WHERE { VALUES ?s {%s} ?s wdt:P140 ?r }" % werte(teil))
        assert r is not None
        for z in r: von.setdefault(z["s"].rsplit("/", 1)[1], []).append(z["r"].rsplit("/", 1)[1])
    # Stufe für Stufe nach oben (Orden, Zweig, Konfession …); ein Pfad in einer Abfrage ist dem Dienst zu schwer
    eltern, offen = {}, {r for a in von.values() for r in a}
    for _ in range(7):
        offen -= set(eltern) | set(OBEN)
        if not offen: break
        for teil in stuecke(sorted(offen), 150):
            r = frage("SELECT ?r ?o WHERE { VALUES ?r {%s} ?r wdt:P279|wdt:P31|wdt:P361|wdt:P140 ?o }" % werte(teil))
            assert r is not None
            for q in teil: eltern[q] = []
            for z in r: eltern[z["r"].rsplit("/", 1)[1]].append(z["o"].rsplit("/", 1)[1])
        offen = {o for q in offen for o in eltern[q]}
    def religion(q):
        """Die nächstgelegene der großen Religionen über q."""
        stufe, gesehen = [q], set()
        while stufe:
            treffer = [o for o in OBEN if o in stufe]
            if treffer: return OBEN[treffer[0]]
            gesehen.update(stufe)
            stufe = [o for x in stufe for o in eltern.get(x, []) if o not in gesehen]
    aus = {}
    for e in eintraege:
        q, art = e[0], e[11]
        if art in ART: aus[q] = ART[art]; continue
        for r in von.get(q, []):
            k = religion(r)
            if k: aus[q] = k; break
    (root/"punkte/religion.json").write_text(json.dumps(aus, separators=(",", ":")), encoding="utf-8")
    import collections
    print(len(aus), "von", len(eintraege), collections.Counter(aus.values()).most_common())

if __name__ == "__main__":
    main()
