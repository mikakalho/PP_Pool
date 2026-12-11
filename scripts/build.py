"""Laskee tilastot data/*.json -tiedostoista ja kirjoittaa index.html:n site/template.html:n pohjalta.

Käyttö:  python scripts/build.py

Ennen rakentamista tarkistetaan, että pelaajien maratontaulukon päivityspäivään asti kerätyt pelit
täsmäävät maratontaulukon summiin. Jos eivät, jäsennin on todennäköisesti rikki: build keskeytyy.
"""
import os
import sys
import datetime
import json
import collections as C
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")  # skandit Windowsin konsoliin
sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MARATHON_DATE = None  # luetaan data/meta.json:sta
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
PLAYERS = [(p["name"], p["key"]) for p in CONFIG["players"]]
NO_OPP = "Ei vastustajaa"  # pöytäkirjan tyhjä paikka, ei oikea pelaaja
TEAMS = [(t["name"], t["key"]) for t in CONFIG["teams"]]


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


# Voittoraja: mestaruussarja ja 1. divisioona viiteen voitettuun erään, 2. ja 3. divisioona neljään.
def race_to(division, season=""):
    if division.startswith(("Mestaruussarja", "1.")):
        return 5
    return 3 if season and season < "1997" else 4  # 1990-luvun puolivälissä alasarjoissa kolmeen


def check_races(players):
    """Varoittaa peleistä, joiden tulos ei vastaa sarjatason voittorajaa (luovutuksia lukuun ottamatta)."""
    bad = [(n, x["date"], x["division"], f'{x["for"]}-{x["against"]}') for n, g in players.items() for x in g
           if not x["walkover"] and max(x["for"], x["against"]) != race_to(x["division"], x["season"])]
    if bad:
        print(f"  VAROITUS: {len(bad)} peliä ei vastaa voittorajaa, esim. {bad[:3]}")
    else:
        print("  tarkistus ok: kaikki pelit päättyivät sarjatason voittorajaan")


def step_for(v):
    return 10 if v < 20 else 25 if v < 100 else 50 if v < 500 else 100


def milestone(who, kind, label, v, step=None):
    s = step or step_for(v)
    nxt = (v // s + 1) * s
    return {"who": who, "kind": kind, "label": label, "now": v, "next": nxt, "prev": nxt - s, "left": nxt - v}


def streaks(seq, key, ok):
    """Pisin putki, jossa ok(x) pätee. Palauttaa (pituus, alku, loppu, nykyinen)."""
    best, cur, start = (0, None, None), 0, None
    for x in seq:
        if ok(x):
            cur += 1
            if cur == 1:
                start = x[key]
            if cur > best[0]:
                best = (cur, start, x[key])
        else:
            cur = 0
    return {"n": best[0], "from": best[1], "to": best[2], "current": cur}


def player_stats(name, games, mar):
    g = games
    wins = sum(x["win"] for x in g)
    ef, ea = sum(x["for"] for x in g), sum(x["against"] for x in g)
    seasons = C.OrderedDict()
    for x in g:
        s = seasons.setdefault(x["season"], {"season": x["season"], "team": x["team"], "division": x["division"], "games": []})
        s["games"].append(1 if x["win"] else 0)
    opp = C.defaultdict(lambda: {"n": 0, "w": 0, "ef": 0, "ea": 0, "last": ""})
    for x in g:
        o = opp[x["opponent"]]
        o["n"] += 1; o["w"] += x["win"]; o["ef"] += x["for"]; o["ea"] += x["against"]; o["last"] = x["date"]
    olist = [{"name": k, **v} for k, v in opp.items()]
    most = sorted(olist, key=lambda o: (-o["n"], -o["w"]))[:10]
    q = [o for o in olist if o["n"] >= 3]
    best = sorted((o for o in q if o["w"] > o["n"] / 2), key=lambda o: (-o["w"] / o["n"], -o["n"], -(o["ef"] - o["ea"])))[:5]
    worst = sorted((o for o in q if o["w"] < o["n"] / 2), key=lambda o: (o["w"] / o["n"], -o["n"], o["ef"] - o["ea"]))[:5]
    scores = C.Counter(f'{x["for"]}-{x["against"]}' for x in g if not x["walkover"])
    dec = [x for x in g if abs(x["for"] - x["against"]) == 1]
    home = [x for x in g if x["home"]]
    away = [x for x in g if not x["home"]]
    old = [x for x in g if x["date"] <= MARATHON_DATE]
    races = {}
    for r in (5, 4, 3):
        rg = [x for x in g if race_to(x["division"], x["season"]) == r]
        races[r] = {"n": len(rg), "w": sum(x["win"] for x in rg), "ef": sum(x["for"] for x in rg),
                    "ea": sum(x["against"] for x in rg),
                    "dec": {"n": sum(1 for x in rg if abs(x["for"] - x["against"]) == 1),
                            "w": sum(1 for x in rg if x["for"] - x["against"] == 1)}}
    full = [s for s in seasons.values() if len(s["games"]) >= 8] or list(seasons.values())
    best_season = max(full, key=lambda s: sum(s["games"]) / len(s["games"]))
    first_win = next((x for x in g if x["win"]), None)
    return {
        "name": name, "games_n": len(g), "wins": wins, "losses": len(g) - wins, "ef": ef, "ea": ea,
        "seasons_n": mar["k"] + len({x["season"] for x in g if x["date"] > MARATHON_DATE}),
        "teams": list(dict.fromkeys(x["team"] for x in g)),
        "first": g[0], "last": g[-1],
        "first_win": first_win,
        "seasons": list(seasons.values()),
        "best_season": {"season": best_season["season"], "team": best_season["team"],
                         "w": sum(best_season["games"]), "n": len(best_season["games"])},
        "win_streak": streaks(g, "date", lambda x: x["win"]),
        "loss_streak": streaks(g, "date", lambda x: not x["win"]),
        "opponents_n": len(olist), "most": most, "best": best, "worst": worst,
        "scores": scores.most_common(),
        "decider": {"n": len(dec), "w": sum(x["win"] for x in dec)},
        "sweeps": sum(1 for x in g if x["win"] and x["against"] == 0),
        "swept": sum(1 for x in g if x["for"] == 0 and not x["walkover"]),
        "walkovers": sum(1 for x in g if x["walkover"]),
        "home": {"n": len(home), "w": sum(x["win"] for x in home)},
        "away": {"n": len(away), "w": sum(x["win"] for x in away)},
        "races": races,
        "since_marathon": {"n": len(g) - len(old), "w": wins - sum(x["win"] for x in old)},
        "marathon": mar,
        "log": [[x["date"], x["opponent"], x["for"], x["against"], 1 if x["home"] else 0, x["team"], x["season"],
                 1 if x["walkover"] else 0] for x in g],
    }


def team_stats(key, seasons):
    ms = [m for s in seasons for m in s["matches"] if m["played"]]
    res = lambda m: "W" if m["for"] > m["against"] else "D" if m["for"] == m["against"] else "L"
    rows = []
    for s in seasons:
        mm = [m for m in s["matches"] if m["played"]]
        c = C.Counter(res(m) for m in mm)
        rows.append({"season": s["season"], "name": s["team"], "division": s["division"], "p": len(mm),
                     "sched": len(s["matches"]), "w": c["W"], "d": c["D"], "l": c["L"],
                     "gf": sum(m["for"] for m in mm), "ga": sum(m["against"] for m in mm)})
    pl = C.defaultdict(lambda: {"n": 0, "w": 0, "ef": 0, "ea": 0, "seasons": set()})
    for m in ms:
        for g in m["games"]:
            if NO_OPP in (g["player"], g["opponent"]):
                continue
            r = pl[g["player"]]
            r["n"] += 1; r["w"] += g["for"] > g["against"]; r["ef"] += g["for"]; r["ea"] += g["against"]; r["seasons"].add(m["season"])
    players = sorted(({"name": k, "n": v["n"], "w": v["w"], "ef": v["ef"], "ea": v["ea"], "seasons": len(v["seasons"])}
                      for k, v in pl.items()), key=lambda p: -p["n"])
    diff = lambda m: (m["for"] - m["against"], (m.get("frames_for") or 0) - (m.get("frames_against") or 0))
    big = max((m for m in ms if not m["walkover"]), key=diff, default=None)
    c = C.Counter(res(m) for m in ms)
    opp = C.Counter(m["opponent"] for m in ms).most_common(5)
    last = seasons[-1]
    upcoming = [m for m in last["matches"] if not m["played"]]
    return {
        "key": key, "seasons": rows, "p": len(ms), "w": c["W"], "d": c["D"], "l": c["L"],
        "gw": sum(m["for"] for m in ms), "gl": sum(m["against"] for m in ms),
        "win_streak": streaks(ms, "date", lambda m: res(m) == "W"),
        "unbeaten": streaks(ms, "date", lambda m: res(m) != "L"),
        "biggest": {"date": big["date"], "opp": big["opponent"], "score": f'{big["for"]}-{big["against"]}',
                    "frames": f'{big.get("frames_for")}-{big.get("frames_against")}'} if big else None,
        "opponents": opp, "players": players[:8], "players_n": len(players),
        "roster": last["roster"],
        "all_players": sorted(pl),
        "recent": [[m["date"], m["opponent"], m["for"], m["against"], 1 if m["home"] else 0] for m in ms[-8:]],
        "next": [[m["date"], m["opponent"], 1 if m["home"] else 0] for m in upcoming[:3]],
    }


def validate(players, mar):
    """Maratontaulukon summien on täsmättävä kerättyihin peleihin taulukon päivityspäivään asti."""
    errors = []
    for name, _ in PLAYERS:
        old = [x for x in players[name] if x["date"] <= MARATHON_DATE]
        if mar[name].get("missing"):
            # Ei vielä maratontaulukossa: kelpaa vain, jos pelit ovat kaikki taulukon päivityksen jälkeen.
            if old:
                errors.append(f"{name}: {len(old)} peliä ennen {MARATHON_DATE}, mutta pelaaja puuttuu maratontaulukosta")
            else:
                print(f"  tarkistus ok: {name} ei vielä maratontaulukossa (kaikki pelit {MARATHON_DATE} jälkeen)")
            continue
        got = {"o": len(old), "v": sum(x["win"] for x in old),
               "ef": sum(x["for"] for x in old), "ea": sum(x["against"] for x in old)}
        want = {k: mar[name][k] for k in got}
        if got["v"] != want["v"] and got["v"] == want["v"] + mar[name].get("lv", 0):
            want["v"] = got["v"]  # luovutusvoitot (LV) taulukossa omana sarakkeenaan
        if got != want:
            errors.append(f"{name}: kerätty {got}, maratontaulukossa {want}")
        else:
            print(f"  tarkistus ok: {name} {got}")
    if errors:
        sys.exit("Data ei täsmää maratontaulukkoon, sivua ei rakennettu:\n  " + "\n  ".join(errors))


def family(kind):
    """liigacup + losers cup -> liigacup, 9-cup + sen losers cup -> 9cup"""
    return "9cup" if kind.startswith("9") else "liigacup"


def played(kind, year):
    """Cupin pelivuosi: liigacup tammikuussa kauden päättymisvuonna, 9-cup syksyllä edellisenä vuonna."""
    return year - 1 if kind.startswith("9") else year


def advanced(m, home):
    """Voittiko joukkue cup-ottelun: pelivoitot, tasan ollessa erät, sitten spottipallot."""
    us, them = (m["hp"], m["ap"]) if home else (m["ap"], m["hp"])
    if us != them:
        return us > them
    uf, tf = (m["hf"], m["af"]) if home else (m["af"], m["hf"])
    if uf is not None and tf is not None and uf != tf:
        return uf > tf
    sp = m.get("spot")
    if sp and None not in sp:
        return (sp[0] > sp[1]) if home else (sp[1] > sp[0])
    return False


def cup_stats(cups):
    P = {}
    for name, key in PLAYERS:
        g = cups["players"][name]
        done = [x for x in g if not x["unfinished"]]
        P[key] = {"n": len(done), "w": sum(x["for"] > x["against"] for x in done),
                  "unfinished": len(g) - len(done), "ef": sum(x["for"] for x in g), "ea": sum(x["against"] for x in g),
                  "years": len({(x["kind"].startswith("9"), x["year"]) for x in g}),
                  "by": {c: {"n": sum(1 for x in done if family(x["kind"]) == c),
                             "w": sum(x["for"] > x["against"] for x in done if family(x["kind"]) == c)}
                         for c in ("liigacup", "9cup")},
                  "log": [[x["date"], x["kind"], x["team"], x["opp_team"], x["opponent"], x["for"], x["against"],
                           1 if x["unfinished"] else 0, x["year"]] for x in g]}
    T = {}
    for name, key in TEAMS:
        # pelijärjestys: saman vuoden tammikuun liigacup ennen syksyn 9-cupia
        rows = sorted(cups["teams"][name], key=lambda r: (played(r["kind"], r["year"]), r["kind"].startswith("9"), r["kind"]))

        def best_of(kind):
            lc = [r for r in rows if r["kind"] == kind and r.get("done", True)]
            b = min(lc, key=lambda r: r["rank"]) if lc else None
            return {"rank": b["rank"], "tied": b["tied"],
                    "years": [played(kind, r["year"]) for r in lc if r["rank"] == b["rank"]]} if b else None
        lc = [r for r in rows if r["kind"] == "liigacup" and r.get("done", True)]
        T[key] = {"rows": [{"year": played(r["kind"], r["year"]), "kind": r["kind"], "name": r["name"], "rank": r["rank"],
                            "tied": r["tied"], "entrants": r["entrants"], "o": r["o"], "v": r["v"], "h": r["h"],
                            "done": r.get("done", True),
                            "matches": [[m["round"], m["away"] if m["home"] == r["name"] else m["home"],
                                         m["hp"] if m["home"] == r["name"] else m["ap"],
                                         m["ap"] if m["home"] == r["name"] else m["hp"],
                                         1 if m["unfinished"] else 0, 1 if m["wo"] else 0,
                                         1 if advanced(m, m["home"] == r["name"]) else 0] for m in r["matches"]]}
                           for r in rows],
                  "best": best_of("liigacup"), "best9": best_of("9cup"), "best9l": best_of("9loserscup"),
                  "bestl": best_of("loserscup"), "liigacups": len(lc)}

    def summary(kind):  # vain ratkenneet cupit ovat voittajalistassa
        w = cups["winners"].get(kind) or {"0": []}
        titles = C.Counter(t for y, ts in w.items() for t in ts)
        last = max(int(y) for y in w)
        return {"titles": titles.most_common(5), "last": {"year": played(kind, last), "winner": w[str(last)]},
                "since": played(kind, min(int(y) for y in w))}
    s8, s9 = summary("liigacup"), summary("9cup")
    return {"players": P, "teams": T, **s8, "nine": s9}


def normalize(datasets):
    """Lähdesivuston kirjoitusasut yhtenäisiksi: config.json:n korjaukset sekä pelaajanimien pienet alkukirjaimet
    ("Korpisaari pirkka" -> "Korpisaari Pirkka"). Yhdysviivan jälkeistä ei muuteta (Hepo-oja on oikein).
    Korvaus tehdään vain kokonaisille merkkijonoille, joten joukkueiden nimet kuten "Heikoin lenkki" säilyvät."""
    fix = dict(CONFIG.get("korjaukset", {}))
    names = set()

    def collect(o, key=None):
        if isinstance(o, dict):
            for k, v in o.items():
                collect(v, k)
        elif isinstance(o, list):
            for v in o:
                collect(v, key)
        elif isinstance(o, str) and key in ("player", "players") and o != NO_OPP:
            names.add(o)
    for d in datasets:
        collect(d)
    # pelaajasivujen ja cup-pelien vastustajat ovat pelaajia
    for pg in list(datasets[0].values()) + list(datasets[2].get("players", {}).values()):
        names.update(x["opponent"] for x in pg if x.get("opponent") and x["opponent"] != NO_OPP)
    for n in names:
        cap = " ".join(w[:1].upper() + w[1:] for w in n.split(" "))
        if cap != n and n not in fix:
            fix[n] = cap
    count = [0]

    def apply(o):
        if isinstance(o, dict):
            for k, v in list(o.items()):
                if isinstance(v, str) and v in fix:
                    o[k] = fix[v]; count[0] += 1
                else:
                    apply(v)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                if isinstance(v, str) and v in fix:
                    o[i] = fix[v]; count[0] += 1
                else:
                    apply(v)
    for d in datasets:
        apply(d)
    if count[0]:
        print(f"  kirjoitusasut: {count[0]} korjausta ({', '.join(f'{a} -> {b}' for a, b in sorted(fix.items()))})")


def crossings(events, ok):
    """Päivät, joina kumulatiivinen summa ylitti juhlittavan rajan. events = [(päivä, lisäys)]."""
    out, c = [], 0
    for d, inc in events:
        for t in range(c + 1, c + inc + 1):
            if ok(t):
                out.append((d, t))
        c += inc
    return out


ROUND = lambda t: t >= 10 and t % step_for(t - 1) == 0  # 10, 20, 25, 50, 75, 100, 150 … 500, 600 …
JUHLA_PV = int(os.environ.get("PP_JUHLA_PV", "7"))  # montako päivää juhlistus näkyy


def celebrations(P, T, teams_raw, today):
    """Viime päivinä täyttyneet merkkipaalut (juhlistus sivun yläreunaan)."""
    since = (datetime.date.fromisoformat(today) - datetime.timedelta(days=JUHLA_PV)).isoformat()
    out = []
    for key, p in P.items():
        who = " ".join(reversed(p["name"].split(" ", 1)))
        log = [(g[0], g[2], g[3]) for g in p["log"]]
        for label, ev, ok in (("peliä", [(d, 1) for d, f, a in log], ROUND),
                              ("voittoa", [(d, int(f > a)) for d, f, a in log], ROUND),
                              ("voitettua erää", [(d, f) for d, f, a in log], lambda t: t % 100 == 0)):
            out += [{"who": who, "key": key, "kind": "player", "label": label, "value": t, "date": d}
                    for d, t in crossings(ev, ok) if d > since]
    for tname, tkey in TEAMS:
        ms = sorted((m for s in teams_raw[tname] for m in s["matches"] if m["played"]), key=lambda m: m["date"])
        for label, ev, ok in (("ottelua", [(m["date"], 1) for m in ms], lambda t: t % 50 == 0),
                              ("voitettua ottelua", [(m["date"], int(m["for"] > m["against"])) for m in ms], lambda t: t % 50 == 0),
                              ("pelivoittoa", [(m["date"], m["for"]) for m in ms], lambda t: t % 100 == 0)):
            out += [{"who": T[tkey]["name"], "key": tkey, "kind": "team", "label": label, "value": t, "date": d}
                    for d, t in crossings(ev, ok) if d > since]
    return sorted(out, key=lambda c: (c["date"], c["value"]), reverse=True)


def previews(nxt, P, teams_raw):
    """Seuraavan ottelun ennakko: vastustajan kausi, aiemmat kohtaamiset ja seurattavien saldot sen pelaajia vastaan."""
    res = lambda m: "W" if m["for"] > m["against"] else "D" if m["for"] == m["against"] else "L"
    out = {}
    for tname, tkey in TEAMS:
        n = nxt.get(tname)
        if not n:
            continue
        om = sorted(n["opp_matches"], key=lambda m: m["date"])
        meet = [[m["date"], m["for"], m["against"], m["season"]] for s in teams_raw[tname] for m in s["matches"]
                if m["played"] and m["opponent"] == n["opponent"]]
        roster = [r["player"] for r in n["opp_roster"]]
        h2h = {}
        for key, p in P.items():
            rows = []
            for o in roster:
                gs = [g for g in p["log"] if g[1] == o]
                if gs:
                    rows.append([o, sum(g[2] > g[3] for g in gs), len(gs)])
            if rows:
                h2h[key] = sorted(rows, key=lambda r: -r[2])
        c = C.Counter(res(m) for m in om)
        out[tkey] = {"date": n["date"], "opponent": n["opponent"], "home": n["home"], "division": n["division"],
                     "opp": {"w": c["W"], "d": c["D"], "l": c["L"], "form": [res(m) for m in om[-5:]]},
                     "meetings": sorted(meet)[-6:], "meetings_n": len(meet),
                     "roster": [[r["player"], r["o"], r["v"]] for r in n["opp_roster"]], "h2h": h2h}
    return out


def main():
    global MARATHON_DATE
    meta = load("meta.json")
    MARATHON_DATE = meta["marathon_date"]
    marathon = load("marathon.json")
    players = load("players.json")
    teams = load("teams.json")
    cups = load("cups.json")
    nxt = load("next.json") if (DATA / "next.json").exists() else {}
    normalize([players, teams, cups, marathon, nxt])
    prev = None
    for m in marathon:  # tasasijoilla sivusto näyttää sijan vain ryhmän ensimmäiselle
        m["rank"] = prev = m["rank"] if m["rank"] is not None else prev
    mar = {m["player"]: m for m in marathon}
    for name, _ in PLAYERS:  # uusi pelaaja, jota ei vielä ole taulukossa
        mar.setdefault(name, {"rank": None, "player": name, "team": None, "k": 0, "o": 0, "v": 0, "lv": 0,
                              "h": 0, "ef": 0, "ea": 0, "missing": True})
    # Luovutukset merkitään joukkuesivulla (*); pelaajasivulla merkki puuttuu joskus.
    wo = {(m["date"], m["team"]) for ss in teams.values() for s in ss for m in s["matches"] if m["walkover"]}
    for g in players.values():
        for x in g:
            x["walkover"] = x["walkover"] or (x["date"], x["team"]) in wo
    validate(players, mar)
    check_races(players)

    P = {}
    for name, key in PLAYERS:
        P[key] = player_stats(name, players[name], mar[name])
        P[key]["key"] = key

    T = {key: team_stats(key, teams[name]) | {"name": name} for name, key in TEAMS}

    # Seurattavien pelaajien parit samassa ottelussa, joukkueittain
    for tname, tkey in TEAMS:
        duos = []
        for i, (a, ka) in enumerate(PLAYERS):
            for b, kb in PLAYERS[i + 1:]:
                both = [m for s in teams[tname] for m in s["matches"] if m["played"]
                        and {a, b} <= {g["player"] for g in m["games"]}]
                if not both:
                    continue
                gs = [g for m in both for g in m["games"] if g["player"] in (a, b)]
                duos.append({"a": ka, "b": kb, "n": len(both), "w": sum(m["for"] > m["against"] for m in both),
                             "d": sum(m["for"] == m["against"] for m in both),
                             "gw": sum(g["for"] > g["against"] for g in gs), "gn": len(gs)})
        T[tkey]["duos"] = sorted(duos, key=lambda d: -d["n"])

    # Keskinäiset pelit seurattavien pelaajien välillä
    keyof = dict(PLAYERS)
    for name, key in PLAYERS:
        h = {}
        for x in players[name]:
            k = keyof.get(x["opponent"])
            if k:
                r = h.setdefault(k, {"n": 0, "w": 0, "ef": 0, "ea": 0, "games": []})
                r["n"] += 1; r["w"] += x["win"]; r["ef"] += x["for"]; r["ea"] += x["against"]
                r["games"].append([x["date"], x["for"], x["against"]])
        P[key]["h2h"] = h

    # Merkkipaalut
    M = []
    for key, p in P.items():
        who = p["name"].split()[1] + " " + p["name"].split()[0]
        M += [milestone(who, "player", "voittoa", p["wins"]) | {"key": key},
              milestone(who, "player", "pelattua peliä", p["games_n"]) | {"key": key},
              milestone(who, "player", "voitettua erää", p["ef"]) | {"key": key},
              milestone(who, "player", "kautta liigassa", p["seasons_n"], 5) | {"key": key}]
    for key, t in T.items():
        if t["p"] >= 50:
            M += [milestone(t["name"], "team", "ottelua", t["p"]),
                  milestone(t["name"], "team", "voitettua ottelua", t["w"]),
                  milestone(t["name"], "team", "pelivoittoa", t["gw"], 100)]
        else:
            M += [milestone(t["name"], "team", "pelivoittoa", t["gw"], 10)]
    M.sort(key=lambda m: (m["left"] / (m["next"] - m["prev"]), m["left"]))  # valmistumisaste

    # Maratonsijoitukset: alkuperäinen ja arvio tänään (muut ennallaan)
    ranks = {}
    for key, p in P.items():
        m = mar[p["name"]]
        others = [x for x in marathon if x["player"] != p["name"]]
        miss = m.get("missing")
        ranks[key] = {
            "v": [m["rank"], 1 + sum(x["v"] > p["wins"] for x in others)],  # lähtösija sivuston mukaan (tasapisteet)
            "o": [None if miss else 1 + sum(x["o"] > m["o"] for x in others), 1 + sum(x["o"] > p["games_n"] for x in others)],
            "ef": [None if miss else 1 + sum(x["ef"] > m["ef"] for x in others), 1 + sum(x["ef"] > p["ef"] for x in others)],
        }
        p["ranks"] = ranks[key]
    top = [{"r": x["rank"], "name": x["player"], "team": x["team"], "k": x["k"], "o": x["o"], "v": x["v"],
            "ef": x["ef"], "ea": x["ea"]} for x in marathon[:20]]
    league = {"players": len(marathon), "games": sum(x["o"] for x in marathon) // 2,
              "v200": sum(x["v"] >= 200 for x in marathon), "o300": sum(x["o"] >= 300 for x in marathon)}

    cup = cup_stats(cups)

    as_of = max(p["last"]["date"] for p in P.values())
    # Looneysin pelaajat, jotka pelasivat aiemmin Pahattaressa
    pahatar = {g["player"] for s in teams.get("PP Pahat", []) if s["team"] == "PP Pahatar"
               for m in s["matches"] for g in m["games"]}
    if "looneys" in T:
        T["looneys"]["former_pahat"] = [r["player"] for r in T["looneys"]["roster"] if r["player"] in pahatar]
    for t in T.values():
        del t["all_players"]
    out = {"config": {"players": CONFIG["players"], "default": CONFIG["default"]}, "asOf": as_of, "scraped": meta["scraped"], "marathonDate": MARATHON_DATE,
           "currentSeason": meta["current_season"], "cup": cup, "players": P, "teams": T, "milestones": M,
           "top": top, "league": league,
           "celebrate": celebrations(P, T, teams, meta["scraped"]), "next": previews(nxt, P, teams)}
    js = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (ROOT / "site" / "template.html").read_text(encoding="utf-8").replace("__DATA__", js)
    with open(ROOT / "index.html", "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print(f"index.html kirjoitettu ({len(html) // 1024} kt), data {as_of} asti")
    for m in M[:8]:
        print("  ", m["who"], m["now"], "->", m["next"], m["label"], "puuttuu", m["left"])


if __name__ == "__main__":
    main()
