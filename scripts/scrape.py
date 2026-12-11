"""Kerää Pirkanmaan Pool-liigan otteludatan valituille pelaajille ja joukkueille.

Lähteet (www.pirkanmaanpool.fi):
- maratonranking.shtml           -> maratontaulukko (yhteissummat + päivityspäivä)
- cgi-bin/haku.cgi               -> pelaajan/joukkueen kaudet (hakuindeksi on jäljessä 1-2 kautta)
- rankinglistat.shtml            -> kuluva kausi; ?pva=01&kk=06&vuosi=Y -> kauden (Y-1)-Y loppuranking.
                                    Näistä löytyvät kaudet, joita hakuindeksi ei vielä tunne.
- cgi-bin/pelaaja.cgi            -> pelaajan runkosarjapelit kaudelta
- cgi-bin/joukkue.cgi?tiedot=1   -> joukkueen ottelut + yksittäiset pelit kaudelta

Välimuisti (data/raw/): vain päättyneiden kausien sivut. Kuluva kausi, haku, kuluva ranking ja
maratontaulukko haetaan aina uudelleen.

Käyttö:  python scripts/scrape.py             (normaali päivitys)
         python scripts/scrape.py --refresh   (ohita koko välimuisti)
Tulos:   data/players.json, data/teams.json, data/marathon.json, data/meta.json
"""
import datetime
import json
import re
import sys
import time
import hashlib
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")  # skandit Windowsin konsoliin
sys.stderr.reconfigure(encoding="utf-8")

BASE = "https://www.pirkanmaanpool.fi"
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (pool-stats hobby script)"}
REFRESH = "--refresh" in sys.argv

CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
PLAYERS = [p["name"] for p in CONFIG["players"]]
# Seurattava joukkue -> nimet, joilla se on pelannut (vanhin ensin)
TEAMS = {t["name"]: t["aliases"] for t in CONFIG["teams"]}
DIVISIONS = {"mestis": "Mestaruussarja", "1divari": "1. divisioona", "2divari": "2. divisioona", "3divari": "3. divisioona"}
CURRENT = None  # kuluvan kauden alkuvuosi, asetetaan main():ssa
INDEX_MAX = None  # hakuindeksin uusimman kauden alkuvuosi
_MEMO = {}  # saman ajon aikana haetut sivut


def season_year(sarja):
    return int(re.search(r"(\d{4})$", sarja).group(1))


def fetch(url, data=None, cache=True):
    """Hakee sivun. cache=True: sivu ei enää muutu (päättynyt kausi tai cup), joten se tallennetaan
    välimuistiin ja luetaan sieltä jatkossa. cache=False: haetaan aina verkosta eikä tallenneta, jottei
    kesken olevan kauden vanha kopio jää välimuistiin kauden päätyttyä."""
    key = hashlib.sha1((url + "|" + (data or "")).encode()).hexdigest()[:16]
    if key in _MEMO:
        return _MEMO[key]
    f = RAW / f"{key}.final.html"
    if cache and not REFRESH and f.exists():
        _MEMO[key] = f.read_text(encoding="utf-8")
        return _MEMO[key]
    req = urllib.request.Request(url, data=data.encode("latin-1") if data else None, headers=UA)
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                txt = r.read().decode("latin-1")
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(3)
    if cache:
        f.write_text(txt, encoding="utf-8")
    _MEMO[key] = txt
    time.sleep(0.4)
    return txt


def finished(sarja):
    return season_year(sarja) < CURRENT


class Rows(HTMLParser):
    """Palauttaa jokaisen <tr>:n solut tekstinä + linkit (sisäkkäiset taulut erikseen)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []  # [{cells:[], cur:None}]
        self.rows = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.stack.append({"cells": [], "cur": None})
        elif tag in ("td", "th") and self.stack:
            self.stack[-1]["cur"] = ""
        elif tag == "br" and self.stack and self.stack[-1]["cur"] is not None:
            self.stack[-1]["cur"] += " "

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.stack and self.stack[-1]["cur"] is not None:
            row = self.stack[-1]
            row["cells"].append(re.sub(r"\s+", " ", row["cur"].replace("\xa0", " ")).strip())
            row["cur"] = None
        elif tag == "tr" and self.stack:
            row = self.stack.pop()
            if row["cells"]:
                self.rows.append(row["cells"])

    def handle_data(self, data):
        if self.stack and self.stack[-1]["cur"] is not None:
            self.stack[-1]["cur"] += data


def rows_of(html):
    p = Rows()
    p.feed(html)
    return p.rows


DATE = re.compile(r"^(\d{2})\.(\d{2})\.(\d{4}):?$")
SCORE = re.compile(r"^(\d+)-(\d+)(?:\s*\((\d+)-(\d+)\))?$")


def iso(d):
    m = DATE.match(d)
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}"


def season_label(sarja):
    y = int(re.search(r"(\d{4})$", sarja).group(1))
    return f"{y}-{y + 1}"


def division(sarja, lohko):
    d = DIVISIONS[re.match(r"^[a-z0-9]+?(?=\d{4}$)", sarja).group(0)]
    return d + (f" ({lohko}-lohko)" if lohko else "")


def search(q):
    data = urllib.parse.urlencode({"pmpool_hakusanat": q, "x": 1, "y": 1}, encoding="latin-1")
    return fetch(BASE + "/cgi-bin/haku.cgi", data, cache=False)


def parse_qs_link(link):
    return {k: v[0] if v else "" for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(link.replace("&amp;", "&")).query, keep_blank_values=True, encoding="latin-1").items()}


def links(html, script):
    """Kaikkien sivun pelaaja.cgi- tai joukkue.cgi-linkkien parametrit."""
    return [parse_qs_link("x?" + q) for q in re.findall(rf'href="[^"]*?{script}\.cgi\?([^"]+)"', html)]


# ---------------------------------------------------------------- kausien löytäminen
def discover():
    """Palauttaa (kuluva kausi, rankinglistojen pelaajalinkit kausilta, joita hakuindeksi ei kata)."""
    global CURRENT, INDEX_MAX
    cur_html = fetch(BASE + "/rankinglistat.shtml", cache=False)
    cur_links = links(cur_html, "pelaaja")
    CURRENT = max(season_year(l["sarja"]) for l in cur_links)
    # Hakuindeksin uusin kausi
    indexed = [season_year(l["sarja"]) for p in PLAYERS for l in links(search(p), "pelaaja")]
    from_year = (max(indexed) if indexed else CURRENT - 3)
    INDEX_MAX = from_year
    found = list(cur_links)
    for vuosi in range(from_year + 1, CURRENT + 1):  # kevään ranking vuosi=Y -> kausi (Y-1)-Y
        html = fetch(f"{BASE}/rankinglistat.shtml?lohko=&pva=01&kk=06&vuosi={vuosi}", cache=vuosi <= CURRENT)
        found += links(html, "pelaaja")
    print(f"kuluva kausi {CURRENT}-{CURRENT + 1}, hakuindeksi kattaa kaudet {from_year}-{from_year + 1} asti")
    return found


def uniq_sorted(items, key):
    seen, out = set(), []
    for it in items:
        k = key(it)
        if k not in seen:
            seen.add(k); out.append(it)
    return out


# ---------------------------------------------------------------- pelaajat
def player_seasons(name, ranking_links):
    out = [(l["sarja"], l.get("lohko", ""), l["joukkue"]) for l in links(search(name), "pelaaja") if l.get("nimi") == name]
    out += [(l["sarja"], l.get("lohko", ""), l["joukkue"]) for l in ranking_links if l.get("nimi") == name]
    return sorted(uniq_sorted(out, lambda s: (s[0], s[2])), key=lambda s: season_year(s[0]))


def player_games(name, sarja, lohko, team):
    url = BASE + "/cgi-bin/pelaaja.cgi?" + urllib.parse.urlencode(
        {"sarja": sarja, "lohko": lohko, "nimi": name, "joukkue": team}, encoding="latin-1")
    games = []
    for c in rows_of(fetch(url, cache=finished(sarja))):
        c = [x for x in c]
        if len(c) >= 5 and DATE.match(c[1]) and SCORE.match(c[4]):
            home, away = c[2], c[3].lstrip("- ").strip()
            a, b = map(int, SCORE.match(c[4]).groups()[:2])
            me_home = home == name
            if not me_home and away != name:
                continue
            opp = away if me_home else home
            ef, ea = (a, b) if me_home else (b, a)
            mark = c[5] if len(c) > 5 else ""
            games.append({
                "date": iso(c[1]), "season": season_label(sarja), "division": division(sarja, lohko),
                "team": team, "opponent": opp, "home": me_home, "for": ef, "against": ea,
                "win": ef > ea, "walkover": "*" in mark,
            })
    return games


# ---------------------------------------------------------------- joukkueet
def team_seasons(key, ranking_links):
    names = TEAMS[key]
    out = []
    for n in names:
        out += [(n, l["sarja"], l.get("lohko", "")) for l in links(search(n), "joukkue") if l.get("nimi") == n]
    out += [(l["joukkue"], l["sarja"], l.get("lohko", "")) for l in ranking_links if l.get("joukkue") in names]
    return sorted(uniq_sorted(out, lambda t: t[1]), key=lambda t: season_year(t[1]))


def team_matches(team, sarja, lohko):
    url = BASE + "/cgi-bin/joukkue.cgi?" + urllib.parse.urlencode(
        {"nimi": team, "sarja": sarja, "lohko": lohko, "tiedot": 1}, encoding="latin-1")
    html = fetch(url, cache=finished(sarja))
    rows = rows_of(html)
    # HTMLParser emittoi sisäkkäiset rivit (yksittäiset pelit) ennen ulompaa? Ei: sisäkkäiset
    # taulut ovat erillisessä <tr>:ssä ottelurivin JÄLKEEN, joten järjestys säilyy.
    matches, roster, cur, cols = [], [], None, {}
    for c in rows:
        if len(c) >= 4 and DATE.match(c[0]):
            home, away = c[1], c[2].lstrip("- ").strip()
            m = SCORE.match(c[3])
            us_home = home == team
            cur = {"date": iso(c[0]), "season": season_label(sarja), "division": division(sarja, lohko),
                   "team": team, "opponent": away if us_home else home, "home": us_home,
                   "played": bool(m), "walkover": "*" in (c[4] if len(c) > 4 else ""), "games": []}
            if m:
                a, b, fa, fb = [int(x) if x else None for x in m.groups()]
                cur.update({"for": a if us_home else b, "against": b if us_home else a,
                            "frames_for": (fa if us_home else fb), "frames_against": (fb if us_home else fa)})
            matches.append(cur)
        elif cur and len(c) >= 4 and c[0] == "" and c[2].startswith("-") and SCORE.match(c[3]):
            p1, p2 = c[1], c[2].lstrip("- ").strip()
            a, b = map(int, SCORE.match(c[3]).groups()[:2])
            ours, theirs, f, ag = (p1, p2, a, b) if cur["home"] else (p2, p1, b, a)
            cur["games"].append({"player": ours, "opponent": theirs, "for": f, "against": ag})
        elif "Pelaaja" in c and "O" in c and "V" in c:
            cols = {h: i for i, h in enumerate(c)}  # kokoonpanon sarakkeet vaihtelevat kausittain
        elif len(c) >= 7 and re.match(r"^\d+\.$", c[0]) and re.match(r"^\d+$", c[2] or ""):
            col = lambda h, d: int(c[cols[h]]) if h in cols and re.match(r"^\d+$", c[cols[h]]) else d
            roster.append({"player": c[1], "o": col("O", int(c[2])), "v": col("V", int(c[3])),
                           "h": col("H", int(c[4])), "ef": col("+E", int(c[5])), "ea": col("-E", int(c[6]))})
    return {"team": team, "season": season_label(sarja), "division": division(sarja, lohko),
            "sarja": sarja, "lohko": lohko, "matches": matches, "roster": roster}


def next_opponents(teams):
    """Seurattavien joukkueiden seuraavien vastustajien kuluvan kauden sivut (kokoonpano ja tulokset) ennakkoa varten."""
    today = datetime.date.today().isoformat()
    out = {}
    for t, seasons in teams.items():
        if not seasons:
            continue
        last = seasons[-1]
        nxt = next((m for m in last["matches"] if not m["played"] and m["date"] >= today), None)
        if not nxt or not last.get("sarja"):
            continue
        try:
            o = team_matches(nxt["opponent"], last["sarja"], last.get("lohko", ""))
        except Exception as e:  # ennakko on lisätieto: virhe ei saa estää päivitystä
            print(f"  ennakko: {nxt['opponent']} ei saatu ({e})")
            continue
        out[t] = {"date": nxt["date"], "opponent": nxt["opponent"], "home": nxt["home"],
                  "division": last["division"], "opp_matches": [m for m in o["matches"] if m["played"]],
                  "opp_roster": o["roster"]}
        print(f"  ennakko: {t} {nxt['date']} vs {nxt['opponent']}: {len(o['roster'])} pelaajaa")
    return out


# ---------------------------------------------------------------- maratontaulukko
def marathon():
    html = fetch(BASE + "/maratonranking.shtml", cache=False)
    m = re.search(r"päivitetty\s+(\d{1,2})\.(\d{1,2})\.(\d{4})", html)
    date = f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    out = []
    for c in rows_of(html):
        if len(c) >= 10 and re.match(r"^\d+$", c[3] or "") and c[1]:
            rank = c[0].rstrip(". ").strip()
            out.append({"rank": int(rank) if rank.isdigit() else None, "player": c[1], "team": c[2],
                        "k": int(c[3]), "o": int(c[4]), "v": int(c[5]), "lv": int(c[6]), "h": int(c[7]),
                        "ef": int(c[8]), "ea": int(c[9])})
    return date, out


# ---------------------------------------------------------------- liigacup ja losers cup
CUP_SCORE = re.compile(r"^(\d+)-(\d+)(?:\s*\((\d+)-(\d+)(?:,\s*(\d+)-(\d+))?\))?$")
CUPS = {"liigacup": "liigacup.shtml", "loserscup": "loserscup.shtml", "9cup": "9cup.shtml",
        "9loserscup": "9loserscup.shtml"}
CUP_CGI = {"liigacup": "cuppeli.cgi", "loserscup": "cuppeli.cgi", "9cup": "9cuppeli.cgi",
           "9loserscup": "loserscuppeli_9cup.cgi"}
# Vuosi = kauden päättymisvuosi kaikissa cupeissa. Liigacup ja losers cup pelataan tammikuussa,
# 9-cup syksyllä: 9cup.shtml?vuosi=2027 on syksyn 2026 cup, jonka pöytäkirjat ovat tiedostossa 9cup2026.dat.
CUP_FILE = re.compile(r"^(liigacup|loserscup|9cup|9loserscup)(\d{4})\.dat$")


CUP_LINK = r"(?:losers|9)?cuppeli(?:_9cup)?"


def cup_kind_year(tiedosto):
    kind, y = CUP_FILE.match(tiedosto).groups()
    return kind, int(y) + (1 if kind.startswith("9") else 0)
FINAL_ROUNDS = {"Semifinaali": 90, "Pronssiottelu": 91, "Loppuottelu": 92}


def cup_years():
    """Vuodet liigacup-sivun valikoista: {"liigacup": [2002, ...], "loserscup": [...]}. Vuosi = cupin pelivuosi."""
    html = fetch(BASE + "/liigacup.shtml", cache=False) + fetch(BASE + "/9cup.shtml", cache=False)
    # 9-cupin sivulla on lomake sekä 9cup.shtml:lle että 9loserscup.shtml:lle
    out = {}
    for kind, page in CUPS.items():
        m = re.search(rf'<form action="{re.escape(page)}".*?</form>', html, re.S)
        out[kind] = sorted(int(y) for y in re.findall(r'<option value="(\d{4})"', m.group(0)))
    return out


def cup_year(kind, year):
    """Vuoden loppusijoitukset ja ottelut kierroksittain."""
    html = fetch(f"{BASE}/{CUPS[kind]}?vuosi={year}", cache=False)
    standings, matches, rnd, rank = [], [], 0, None
    for c in rows_of(html):
        if len(c) == 1 and c[0].startswith("Kierros"):
            rnd = int(re.sub(r"\D", "", c[0]) or 0)
        elif len(c) == 1 and c[0] in FINAL_ROUNDS:
            rnd = FINAL_ROUNDS[c[0]]
        elif len(c) >= 10 and all(re.match(r"^\d+$", x) for x in c[2:10]):
            if c[0].rstrip(". ").isdigit():
                rank = int(c[0].rstrip(". "))
            standings.append({"rank": rank, "team": c[1], "o": int(c[2]), "v": int(c[3]), "h": int(c[4]),
                              "pf": int(c[5]), "pa": int(c[6]), "ef": int(c[7]), "ea": int(c[8])})
        elif rnd and len(c) >= 3 and c[1].startswith("-") and CUP_SCORE.match(c[2]):
            g = [int(x) if x else None for x in CUP_SCORE.match(c[2]).groups()]
            matches.append({"round": rnd, "home": c[0], "away": c[1].lstrip("- ").strip(), "hp": g[0], "ap": g[1],
                            "hf": g[2], "af": g[3], "spot": g[4:] if g[4] is not None else None,
                            "unfinished": "K" in (c[3] if len(c) > 3 else ""), "wo": "W.O." in c[1]})
    links_ = [l for l in links(html, CUP_LINK) if CUP_FILE.match(l.get("tiedosto", ""))]
    # Kuluvan kauden cup on ratkennut vasta, kun loppuottelulla on tulos (keskeytettykin loppuottelu
    # on ratkennut). Aiempien kausien cupit ovat päättyneet, vaikka sivulta puuttuisi otteluluettelo.
    done = year <= CURRENT or any(m["round"] == FINAL_ROUNDS["Loppuottelu"] for m in matches)
    return {"kind": kind, "year": year, "season": f"{year - 1}-{year}", "standings": standings,
            "matches": matches, "links": links_, "done": done}


def cup_match(tiedosto, koti, vieras):
    """Ottelusivun yksittäiset pelit. tiedosto esim. liigacup2020.dat, loserscup2020.dat tai 9cup2026.dat."""
    kind, year = cup_kind_year(tiedosto)
    url = BASE + f"/cgi-bin/{CUP_CGI[kind]}?" + urllib.parse.urlencode(
        {"tiedosto": tiedosto, "koti": koti, "vieras": vieras}, encoding="latin-1")
    html = fetch(url, cache=year <= CURRENT)
    d = re.search(r"\((\d{2}\.\d{2}\.\d{4})\)", html)
    games = []
    for c in rows_of(html):
        if len(c) >= 4 and c[0] == "" and c[2].startswith("-") and re.match(r"^\d+-\d+$", c[3]):
            a, b = map(int, c[3].split("-"))
            games.append({"home": c[1], "away": c[2].lstrip("- ").strip(), "hf": a, "af": b,
                          "unfinished": "K" in (c[4] if len(c) > 4 else "")})
    return {"date": iso(d.group(1)) if d else f"{year}-01-01", "koti": koti, "vieras": vieras, "games": games}


def cups(years):
    out = {"players": {p: [] for p in PLAYERS}, "teams": {t: [] for t in TEAMS}, "winners": {}}
    aliases = {n: key for key, names in TEAMS.items() for n in names}
    seen = set()
    match_keys = set()  # (tiedosto, koti, vieras) joista pelaajien pelit haetaan
    for p in PLAYERS:  # hakuindeksin tuntemat vuodet
        for l in links(search(p), CUP_LINK):
            if CUP_FILE.match(l.get("tiedosto", "")):
                match_keys.add((l["tiedosto"], l["koti"], l["vieras"]))
    for kind, ys in years.items():
        out["winners"][kind] = {}
        for y in ys:
            cy = cup_year(kind, y)
            if cy["standings"] and cy["done"]:
                out["winners"][kind][y] = [s["team"] for s in cy["standings"] if s["rank"] == 1]
            for s in cy["standings"]:
                if s["team"] in aliases:
                    key = aliases[s["team"]]
                    ms = [m for m in cy["matches"] if s["team"] in (m["home"], m["away"])]
                    out["teams"][key].append({"kind": kind, "year": y, "season": cy["season"], "name": s["team"],
                                              "entrants": len(cy["standings"]),
                                              "tied": sum(x["rank"] == s["rank"] for x in cy["standings"]),
                                              "done": cy["done"],
                                              **s, "matches": ms})
            if y > INDEX_MAX + 1:  # hakuindeksi ei tunne tätä cupia: käydään kaikki ottelut läpi
                for l in cy["links"]:
                    match_keys.add((l["tiedosto"], l["koti"], l["vieras"]))
    for key in sorted(match_keys):
        m = cup_match(*key)
        kind, year = cup_kind_year(key[0])
        for g in m["games"]:
            for p in PLAYERS:
                if p in (g["home"], g["away"]) and (key, g["home"], g["away"]) not in seen:
                    seen.add((key, g["home"], g["away"]))
                    home = g["home"] == p
                    out["players"][p].append({
                        "date": m["date"], "kind": kind, "year": year,
                        "team": m["koti"] if home else m["vieras"], "opp_team": m["vieras"] if home else m["koti"],
                        "opponent": g["away"] if home else g["home"], "for": g["hf"] if home else g["af"],
                        "against": g["af"] if home else g["hf"], "unfinished": g["unfinished"]})
    for p in PLAYERS:
        out["players"][p].sort(key=lambda g: g["date"])
    return out


def write_json(name, obj):
    with open(ROOT / "data" / name, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")


def main():
    m_date, m = marathon()
    write_json("marathon.json", m)
    print(f"maraton: {len(m)} pelaajaa, päivitetty {m_date}")
    if len(m) < 1000:
        sys.exit("Maratontaulukon jäsennys epäonnistui (alle 1000 riviä): sivun rakenne on ehkä muuttunut.")

    ranking_links = discover()

    players = {}
    for p in PLAYERS:
        games = []
        for s in player_seasons(p, ranking_links):
            g = player_games(p, *s)
            print(f"  {p} {season_label(s[0])} {s[2]}: {len(g)} peliä")
            games += g
        games.sort(key=lambda g: g["date"])
        players[p] = games
    write_json("players.json", players)

    teams = {}
    for t in TEAMS:
        seasons = []
        for name, sarja, lohko in team_seasons(t, ranking_links):
            s = team_matches(name, sarja, lohko)
            print(f"  {t} {s['season']} ({name}, {s['division']}): {len(s['matches'])} ottelua, "
                  f"{sum(len(x['games']) for x in s['matches'])} peliä")
            seasons.append(s)
        teams[t] = seasons
    write_json("teams.json", teams)
    write_json("next.json", next_opponents(teams))

    years = cup_years()
    c = cups(years)
    for p, g in c["players"].items():
        print(f"  cup: {p} {len(g)} peliä")
    for t, rows in c["teams"].items():
        print(f"  cup: {t} {len(rows)} osallistumista")
    write_json("cups.json", c)
    write_json("meta.json", {"marathon_date": m_date, "current_season": f"{CURRENT}-{CURRENT + 1}",
                             "scraped": datetime.date.today().isoformat()})


if __name__ == "__main__":
    sys.exit(main())
