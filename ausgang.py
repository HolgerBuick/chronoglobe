"""Ausgang und Krieg je Schlacht: .cache/dbpedia.json (dbpedia.py) -> schlachten/ausgang.json

Quelle: Infoboxen der englischen Wikipedia über DBpedia, CC BY-SA.
{Q-Nummer: {"en": Ausgang, "de": …, "ken": Krieg, "kde": …}}; ohne "de" zeigt die App das englische Original.
"""
import collections, html, json, re

ADJ = dict(p.split("=") for p in """Roman=Römisch|Byzantine=Byzantinisch|Ottoman=Osmanisch|English=Englisch|French=Französisch|Portuguese=Portugiesisch|Bulgarian=Bulgarisch|Mongol=Mongolisch|Carthaginian=Karthagisch|Sasanian=Sassanidisch|Sassanid=Sassanidisch|Scottish=Schottisch|Ayyubid=Ayyubidisch|Macedonian=Makedonisch|Umayyad=Umayyadisch|Mamluk=Mamlukisch|Seljuk=Seldschukisch|Muslim=Muslimisch|Christian=Christlich|Castilian=Kastilisch|Polish=Polnisch|Spanish=Spanisch|Aragonese=Aragonesisch|Spartan=Spartanisch|Athenian=Athenisch|Hungarian=Ungarisch|Danish=Dänisch|Venetian=Venezianisch|Timurid=Timuridisch|Ostrogothic=Ostgotisch|Visigothic=Westgotisch|Abbasid=Abbasidisch|Albanian=Albanisch|Burgundian=Burgundisch|Swedish=Schwedisch|Norman=Normannisch|Hussite=Hussitisch|Fatimid=Fatimidisch|Zengid=Zengidisch|Swiss=Schweizerisch|Persian=Persisch|Achaemenid=Achämenidisch|Welsh=Walisisch|Almoravid=Almoravidisch|Almohad=Almohadisch|Egyptian=Ägyptisch|Greek=Griechisch|Seleucid=Seleukidisch|Gothic=Gotisch|Frankish=Fränkisch|Georgian=Georgisch|Lithuanian=Litauisch|Granadan=Granadinisch|Milanese=Mailändisch|Imperial=Kaiserlich|Habsburg=Habsburgisch|Pontic=Pontisch|Saxon=Sächsisch|German=Deutsch|Norwegian=Norwegisch|Ghurid=Ghuridisch|Livonian=Livländisch|Russian=Russisch|Soviet=Sowjetisch|Assyrian=Assyrisch|Antigonid=Antigonidisch|Armenian=Armenisch|Croatian=Kroatisch|Anglo-Saxon=Angelsächsisch|Marinid=Marinidisch|Royalist=Royalistisch|Moldavian=Moldauisch|Wallachian=Walachisch|Parthian=Parthisch|Northumbrian=Northumbrisch|Serbian=Serbisch|Catalan=Katalanisch|Gallic=Gallisch|Illyrian=Illyrisch|Germanic=Germanisch|Hunnic=Hunnisch|Vandalic=Vandalisch|Breton=Bretonisch|Samanid=Samanidisch|Asturian=Asturisch|Leonese=Leonesisch|Sicilian=Sizilianisch|Prussian=Preußisch|Genoese=Genuesisch|Bavarian=Bayerisch|Polish-Lithuanian=Polnisch-litauisch|Muscovite=Moskowitisch|Moroccan=Marokkanisch|Safavid=Safawidisch|Algerian=Algerisch|Israelite=Israelitisch|Israeli=Israelisch|Theban=Thebanisch|Jewish=Jüdisch|British=Britisch|American=Amerikanisch|Dutch=Niederländisch|Austrian=Österreichisch|Italian=Italienisch|Japanese=Japanisch|Chinese=Chinesisch|Turkish=Türkisch|Finnish=Finnisch|Romanian=Rumänisch|Ukrainian=Ukrainisch|Irish=Irisch|Mexican=Mexikanisch|Brazilian=Brasilianisch|Argentine=Argentinisch|Chilean=Chilenisch|Peruvian=Peruanisch|Bolivian=Bolivianisch|Paraguayan=Paraguayisch|Cuban=Kubanisch|Colombian=Kolumbianisch|Venezuelan=Venezolanisch|Indian=Indisch|Pakistani=Pakistanisch|Afghan=Afghanisch|Iraqi=Irakisch|Iranian=Iranisch|Syrian=Syrisch|Ethiopian=Äthiopisch|Australian=Australisch|Canadian=Kanadisch|Vietnamese=Vietnamesisch|North Vietnamese=Nordvietnamesisch|Korean=Koreanisch|Joseon=Koreanisch|Dacian=Dakisch|Samnite=Samnitisch|Rhodian=Rhodisch|Numidian=Numidisch|Mughal=Mogul|Republican=Republikanisch|Parliamentarian=Parlamentarisch|Egyptian-Ottoman=Ägyptisch-osmanisch|Franco-Spanish=Französisch-spanisch|Anglo-Dutch=Englisch-niederländisch""".split("|"))
SIEG = dict(p.split("=") for p in """Crusader=Sieg der Kreuzfahrer|Viking=Sieg der Wikinger|Rebel=Sieg der Aufständischen|Allied=Sieg der Alliierten|Union=Sieg der Union|Confederate=Sieg der Konföderierten|Berber=Sieg der Berber|Rashidun=Sieg des Raschidun-Kalifats|Rashidun Caliphate=Sieg des Raschidun-Kalifats|Yorkist=Sieg des Hauses York|Lancastrian=Sieg des Hauses Lancaster|Caesarian=Sieg Caesars|Constantinian=Sieg Konstantins|Mughal=Sieg des Mogulreichs|Teutonic=Sieg des Deutschen Ordens|Delhi Sultanate=Sieg des Sultanats von Delhi|Guelph=Sieg der Guelfen|Ghibelline=Sieg der Ghibellinen|Coalition=Sieg der Koalition|Patriot=Sieg der Patrioten|Golden Horde=Sieg der Goldenen Horde|Nationalist=Sieg der Nationalisten|Boer=Sieg der Buren|Maratha=Sieg der Marathen|Sikh=Sieg der Sikh|Viet Cong=Sieg des Vietcong|Zulu=Sieg der Zulu|Han=Sieg der Han|Song=Sieg der Song|Jin=Sieg der Jin|Qin=Sieg der Qin|Ming=Sieg der Ming|Qing=Sieg der Qing|Tang=Sieg der Tang|Chu=Sieg von Chu|Minamoto=Sieg der Minamoto|Taira=Sieg der Taira|Cao Cao=Sieg Cao Caos""".split("|"))
FEST = {"inconclusive": "Ohne klaren Sieger", "indecisive": "Unentschieden", "draw": "Unentschieden", "stalemate": "Patt", "disputed": "Umstritten",
        "siege lifted": "Belagerung aufgehoben", "tactical draw": "Taktisches Unentschieden", "tactically inconclusive": "Taktisch ohne klaren Sieger", "status quo ante bellum": "Zustand wie vor dem Krieg"}
ART = {"": "", "decisive": "entscheidend", "strategic": "strategisch", "tactical": "taktisch", "pyrrhic": "Pyrrhus"}
KRIEG = dict(p.split("=") for p in """Reconquista=Reconquista|Crusades=Kreuzzüge|Second Punic War=Zweiter Punischer Krieg|First Punic War=Erster Punischer Krieg|Third Punic War=Dritter Punischer Krieg|Hundred Years' War=Hundertjähriger Krieg|Arab–Byzantine wars=Arabisch-byzantinische Kriege|Byzantine–Bulgarian wars=Byzantinisch-bulgarische Kriege|Peloponnesian War=Peloponnesischer Krieg|Genpei War=Gempei-Krieg|Wars of the Roses=Rosenkriege|Viking invasions of England=Wikingereinfälle in England|First Crusade=Erster Kreuzzug|Third Crusade=Dritter Kreuzzug|Gallic Wars=Gallischer Krieg|Hussite Wars=Hussitenkriege|Thirty Years' War=Dreißigjähriger Krieg|Eighty Years' War=Achtzigjähriger Krieg|Seven Years' War=Siebenjähriger Krieg|Great Northern War=Großer Nordischer Krieg|War of the Spanish Succession=Spanischer Erbfolgekrieg|War of the Austrian Succession=Österreichischer Erbfolgekrieg|American Civil War=Amerikanischer Bürgerkrieg|American Revolutionary War=Amerikanischer Unabhängigkeitskrieg|Napoleonic Wars=Napoleonische Kriege|French Revolutionary Wars=Revolutionskriege|World War I=Erster Weltkrieg|First World War=Erster Weltkrieg|World War II=Zweiter Weltkrieg|Second World War=Zweiter Weltkrieg|Pacific War=Pazifikkrieg|Vietnam War=Vietnamkrieg|Korean War=Koreakrieg|Crimean War=Krimkrieg|Franco-Prussian War=Deutsch-Französischer Krieg|Austro-Prussian War=Deutscher Krieg|Spanish Civil War=Spanischer Bürgerkrieg|Russian Civil War=Russischer Bürgerkrieg|Chinese Civil War=Chinesischer Bürgerkrieg|English Civil War=Englischer Bürgerkrieg|First English Civil War=Erster Englischer Bürgerkrieg|Italian Wars=Italienische Kriege|French Wars of Religion=Hugenottenkriege|Peninsular War=Napoleonischer Krieg auf der Iberischen Halbinsel|War of 1812=Britisch-Amerikanischer Krieg 1812|Russo-Japanese War=Russisch-Japanischer Krieg|Second Sino-Japanese War=Zweiter Japanisch-Chinesischer Krieg|Second Boer War=Zweiter Burenkrieg|Greco-Persian Wars=Perserkriege|Greek War of Independence=Griechische Revolution|Syrian civil war=Syrischer Bürgerkrieg|Russo-Ukrainian War=Russisch-Ukrainischer Krieg|Russian invasion of Ukraine=Russischer Überfall auf die Ukraine|Wars of Alexander the Great=Alexanderfeldzüge|Mexican–American War=Mexikanisch-Amerikanischer Krieg|War of the Pacific=Salpeterkrieg|Paraguayan War=Tripel-Allianz-Krieg|Winter War=Winterkrieg|Yom Kippur War=Jom-Kippur-Krieg|Six-Day War=Sechstagekrieg|Iraq War=Irakkrieg|War of the First Coalition=Erster Koalitionskrieg|War of the Second Coalition=Zweiter Koalitionskrieg|War of the Third Coalition=Dritter Koalitionskrieg|Great Turkish War=Großer Türkenkrieg|Mongol invasion of Europe=Mongolensturm""".split("|"))

def rein(s):
    s = html.unescape(html.unescape(s))
    s = re.sub(r"<(ref|small)[^>]*>.*?</\1>|<[^>]+>|\{\{.*?\}\}", " ", s, flags=re.S)
    s = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", s).replace("'''", "").replace("''", "")
    z = [re.sub(r"\s+", " ", x).strip(" *•:;,.") for x in s.split("\n")]
    return next((x for x in z if x), "")

brauchbar = lambda s: 2 < len(s) <= 130 and not re.search(r"[\[\]{}|<>=]|^see |^unknown$|^\W|^\d+$", s, re.I)

def deutsch(s):
    if s.lower() in FEST: return FEST[s.lower()]
    m = re.fullmatch(r"(?:(decisive|strategic|tactical|pyrrhic) )?(.+?) (?:(decisive|strategic|tactical|pyrrhic) )?victory", s, re.I)
    if not m: return ""
    art, wer = ART[(m[1] or m[3] or "").lower()], m[2]
    if wer in SIEG:
        rest = SIEG[wer][5:]
        return ("Pyrrhussieg " if art == "Pyrrhus" else art.capitalize() + "er Sieg " if art else "Sieg ") + rest
    if wer not in ADJ: return ""
    return f"{ADJ[wer]}er " + ("Pyrrhussieg" if art == "Pyrrhus" else (art + "er Sieg" if art else "Sieg"))

aus, offen = {}, collections.Counter()
for q, v in json.load(open(".cache/dbpedia.json"))["aus"].items():
    r = next((x for x in map(rein, v.get("r", [])) if brauchbar(x)), "")
    w = next((x for x in map(rein, v.get("w", [])) if brauchbar(x)), "")
    r = re.sub(r" Victory$", " victory", r); r = r[:1].upper() + r[1:]
    w = re.sub(r"^[Tt]he ", "", w); w = w[:1].upper() + w[1:]
    e = {}
    if r:
        e["en"] = r
        if deutsch(r): e["de"] = deutsch(r)
        else: offen[r] += 1
    if w:
        e["ken"] = w
        if w in KRIEG: e["kde"] = KRIEG[w]
    if e: aus[q] = e
json.dump(aus, open("schlachten/ausgang.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(aus), "Schlachten,", sum("en" in e for e in aus.values()), "mit Ausgang,", sum("de" in e for e in aus.values()), "deutsch,", sum("kde" in e for e in aus.values()), "Kriege deutsch")
print(offen.most_common(40))
