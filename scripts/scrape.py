"""Kerää Pirkanmaan Pool-liigan otteludatan valituille pelaajille ja joukkueille.

Lähteet (www.pirkanmaanpool.fi):
- maratonranking.shtml           -> maratontaulukko (yhteissummat 1990-2025)
- cgi-bin/haku.cgi               -> pelaajan/joukkueen kaudet (hakuindeksi kattaa kaudet ..2024-25)
- cgi-bin/pelaaja.cgi            -> pelaajan runkosarjapelit kaudelta
- cgi-bin/joukkue.cgi?tiedot=1   -> joukkueen ottelut + yksittäiset pelit kaudelta

Käyttö:  python scripts/scrape.py
Tulos:   data/raw/*.html (välimuisti), data/players.json, data/teams.json, data/marathon.json
"""
import json
import re
import sys
import time
import hashlib
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

BASE = "https://www.pirkanmaanpool.fi"
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (pool-stats hobby script)"}

PLAYERS = ["Kalho Mika", "Lunden Marko"]
# Kaudet, joita hakuindeksi ei vielä tunne (lisätty käsin rankinglistoista)
EXTRA_PLAYER_SEASONS = {
    "Kalho Mika": [("1divari2025", "", "PPP 2"), ("2divari2026", "", "PP Pool Looneys")],
    "Lunden Marko": [("1divari2025", "", "PPP 2"), ("2divari2026", "", "PP Pool Looneys")],
}
EXTRA_TEAM_SEASONS = {
    "PPP 2": [("1divari2025", ""), ("mestis2026", "")],
    "PP Pool Looneys": [("2divari2026", "")],
    # PP Pahatar -> PP Pahat (nimenmuutos kaudelle 2026-27)
    "PP Pahat": [("PP Pahatar", "2divari2024", "A"), ("PP Pahatar", "3divari2025", ""), ("PP Pahat", "3divari2026", "")],
}
DIVISIONS = {"mestis": "Mestaruussarja", "1divari": "1. divisioona", "2divari": "2. divisioona", "3divari": "3. divisioona"}


def fetch(url, data=None):
    key = hashlib.sha1((url + "|" + (data or "")).encode()).hexdigest()[:16]
    f = RAW / f"{key}.html"
    if f.exists():
        return f.read_text(encoding="utf-8")
    req = urllib.request.Request(url, data=data.encode("latin-1") if data else None, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        txt = r.read().decode("latin-1")
    f.write_text(txt, encoding="utf-8")
    time.sleep(0.4)
    return txt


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
    return fetch(BASE + "/cgi-bin/haku.cgi", data)


def parse_qs_link(link):
    return {k: v[0] if v else "" for k, v in urllib.parse.parse_qs(urllib.parse.urlparse(link).query, keep_blank_values=True, encoding="latin-1").items()}


# ---------------------------------------------------------------- pelaajat
def player_seasons(name):
    html = search(name)
    links = re.findall(r'href="(/cgi-bin/pelaaja\.cgi\?[^"]+)"', html)
    out = []
    for l in links:
        q = parse_qs_link(l.replace("&amp;", "&"))
        if q.get("nimi") == name:
            out.append((q["sarja"], q.get("lohko", ""), q["joukkue"]))
    out += EXTRA_PLAYER_SEASONS.get(name, [])
    seen, uniq = set(), []
    for s in out:
        if s[0] not in seen:
            seen.add(s[0]); uniq.append(s)
    return sorted(uniq, key=lambda s: season_label(s[0]))


def player_games(name, sarja, lohko, team):
    url = BASE + "/cgi-bin/pelaaja.cgi?" + urllib.parse.urlencode(
        {"sarja": sarja, "lohko": lohko, "nimi": name, "joukkue": team}, encoding="latin-1")
    games = []
    for c in rows_of(fetch(url)):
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
def team_seasons(name):
    out = []
    if name == "PPP 2":
        for l in re.findall(r'href="(/cgi-bin/joukkue\.cgi\?[^"]+)"', search(name)):
            q = parse_qs_link(l.replace("&amp;", "&"))
            if q.get("nimi") == name:
                out.append((name, q["sarja"], q.get("lohko", "")))
    for t in EXTRA_TEAM_SEASONS[name]:
        out.append(t if len(t) == 3 else (name, *t))
    seen, uniq = set(), []
    for t in out:
        if t[1] not in seen:
            seen.add(t[1]); uniq.append(t)
    return sorted(uniq, key=lambda t: season_label(t[1]))


def team_matches(team, sarja, lohko):
    url = BASE + "/cgi-bin/joukkue.cgi?" + urllib.parse.urlencode(
        {"nimi": team, "sarja": sarja, "lohko": lohko, "tiedot": 1}, encoding="latin-1")
    html = fetch(url)
    rows = rows_of(html)
    # HTMLParser emittoi sisäkkäiset rivit (yksittäiset pelit) ennen ulompaa? Ei: sisäkkäiset
    # taulut ovat erillisessä <tr>:ssä ottelurivin JÄLKEEN, joten järjestys säilyy.
    matches, roster, cur = [], [], None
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
        elif len(c) >= 7 and re.match(r"^\d+\.$", c[0]) and re.match(r"^\d+$", c[2] or ""):
            roster.append({"player": c[1], "o": int(c[2]), "v": int(c[3]), "h": int(c[4]),
                           "ef": int(c[5]), "ea": int(c[6])})
    return {"team": team, "season": season_label(sarja), "division": division(sarja, lohko),
            "sarja": sarja, "matches": matches, "roster": roster}


# ---------------------------------------------------------------- maratontaulukko
def marathon():
    out = []
    for c in rows_of(fetch(BASE + "/maratonranking.shtml")):
        if len(c) >= 10 and re.match(r"^\d+$", c[3] or "") and c[1]:
            rank = c[0].rstrip(". ").strip()
            out.append({"rank": int(rank) if rank.isdigit() else None, "player": c[1], "team": c[2],
                        "k": int(c[3]), "o": int(c[4]), "v": int(c[5]), "lv": int(c[6]), "h": int(c[7]),
                        "ef": int(c[8]), "ea": int(c[9])})
    return out


def main():
    data_dir = ROOT / "data"
    m = marathon()
    (data_dir / "marathon.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"maraton: {len(m)} pelaajaa")

    players = {}
    for p in PLAYERS:
        games = []
        for s in player_seasons(p):
            g = player_games(p, *s)
            print(f"  {p} {season_label(s[0])} {s[2]}: {len(g)} peliä")
            games += g
        games.sort(key=lambda g: g["date"])
        players[p] = games
    (data_dir / "players.json").write_text(json.dumps(players, ensure_ascii=False, indent=1), encoding="utf-8")

    teams = {}
    for t in ["PPP 2", "PP Pool Looneys", "PP Pahat"]:
        seasons = []
        for name, sarja, lohko in team_seasons(t):
            s = team_matches(name, sarja, lohko)
            print(f"  {t} {s['season']} ({name}, {s['division']}): {len(s['matches'])} ottelua, "
                  f"{sum(len(x['games']) for x in s['matches'])} peliä")
            seasons.append(s)
        teams[t] = seasons
    (data_dir / "teams.json").write_text(json.dumps(teams, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
