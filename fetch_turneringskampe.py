#!/usr/bin/env python3
"""
fetch_turneringskampe.py — HØBK-spillernes kampe i individuelle turneringer (program og resultater).

For turneringer i data/turneringer.json, der slutter tidligst for 3 dage siden og starter senest om 21 dage:
- kommende: deltagerlisten (SearchRegistrationsByClass) → HØBK-spillernes tilmeldinger ("regs", højst én gang i døgnet)
- med program/resultater: SearchTournamentMatches med klubfilteret (clubid = HØBK) → kampe (kampnr., runde/pulje,
  spillere, resultat, tidspunkt). Vi gemmer kun tilmeldinger og kampe med en HØBK-spiller.

Skriver data/turneringskampe.json:
  {"updated": ISO, "club": "1151", "tournaments": [{"id", "name", "start", "end", "url", "program": bool,
     "players": [{"id","name"}], "matches": [{"ev","round","no","time","when","a":[{"id","name","club","us"}],"b":[…],
     "result","win"}]}]}
  time = "2026-12-13T13:30" (dansk tid) hvis programmet har et tidspunkt, ellers "". when = teksten fra programmet.

Samme data, som badmintonplayer.dk viser offentligt under Turneringsresultater og Program. Spillernumre
(indeholder fødselsdato) gemmes aldrig. Appen viser kampene til forældre (deres egne børn) og administratorer.
"""
import argparse
import html
import json
import os
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_holdkampe as f  # http(), cookies, headers, PAUSE

EP = f.BASE + "/SportsResults/Components/WebService1.asmx/SearchTournamentMatches"
REFERER = f.BASE + "/DBF/Turnering/VisResultater/"
EVENT_RE = re.compile(r"SelectEvent\('(\d+)','(-?\d+)','[^']*','[^']*','(\d+)','[^']*','[^']*'\);\">(.*?)</a>", re.S)
TIME_RE = re.compile(r"(\d{1,2})-(\d{1,2})-(\d{4})\s+(\d{1,2}):(\d{2})")
PNO_RE = f.PLAYERNO_RE


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(f.TAG_RE.sub(" ", s or ""))).strip()


def call(token, tid, ev, club, retries=2):
    payload = {"callbackcontextkey": token, "tournamentclassid": int(tid), "tournamenteventid": int(ev), "clubid": str(club),
               "playerid": 0, "tabnumber": 0, "groupnumber": 0, "locationnumber": 0, "clientselectfunction": ""}
    last = None
    for attempt in range(retries + 1):
        time.sleep(f.PAUSE)
        try:
            _, _, body = f.http(EP, data=json.dumps(payload).encode("utf-8"), extra_headers={
                "Content-Type": "application/json; charset=utf-8", "X-Requested-With": "XMLHttpRequest", "Referer": REFERER})
            d = json.loads(body).get("d") or {}
            return PNO_RE.sub("", d.get("Html") or "")
        except Exception as e:  # noqa — netværk/JSON: prøv igen
            last = e
            time.sleep(2 + attempt * 2)
    print(f"  fejl: turnering {tid} række {ev}: {last}", file=sys.stderr)
    return None


def side(cell):
    """Spillerne i en celle: [{"id","name","club","us"}]; pladsholdere ("Vinder af kamp 66", "Pulje 1 #1") som {"name"}."""
    out = []
    for part in re.split(r"<br\s*/?>", cell or ""):
        m = f.PLAYER_A_RE.search(part)
        if m:
            after = clean(part[m.end():]).lstrip(", ").strip()
            nm, seed = clean(m.group(2)), ""
            sm = re.match(r"^\(([^)]*)\)\s*(.*)$", nm)
            if sm:
                seed, nm = sm.group(1), sm.group(2)
            p = {"id": m.group(1), "name": nm, "club": after, "us": bool(f.US_RE.search(after))}
            if seed:
                p["seed"] = seed
            out.append(p)
        else:
            t = clean(part)
            if t:
                out.append({"name": t})
    return out


def parse_matches(fragment, ev_name):
    i = fragment.find("matchlist")
    if i < 0:
        return []
    out, rnd = [], ""
    for row in f.ROW_RE.findall(fragment[i:]):
        cells = f.CELL_RE.findall(row)
        if len(cells) == 1:
            t = clean(cells[0])
            if t.startswith("BP resultat"):
                continue
            rnd = t.split(" - ")[0].strip()
            continue
        if len(cells) < 6:
            continue
        a, b = side(cells[1]), side(cells[3])
        if not any(p.get("us") for p in a + b):
            continue   # kun kampe med en HØBK-spiller
        when = clean(cells[5])
        m = TIME_RE.search(when)
        tm = f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}T{int(m.group(4)):02d}:{m.group(5)}" if m else ""
        win = ""
        tds = re.findall(r"<td\b([^>]*)>", row)
        if len(tds) >= 4:
            win = "a" if "winner" in tds[1] else "b" if "winner" in tds[3] else ""
        out.append({"ev": ev_name, "round": rnd, "no": clean(cells[0]), "time": tm, "when": when,
                    "a": a, "b": b, "result": clean(cells[4]), "win": win})
    return out


REG_EP = f.BASE + "/SportsResults/Components/WebService1.asmx/SearchRegistrationsByClass"
H3_RE = re.compile(r"<h3>(.*?)</h3>(.*?)(?=<h3>|$)", re.S)


def registrations(token, tid, retries=2):
    """Deltagerlisten: HØBK-spillernes tilmeldinger [{"ev", "players": [{id,name,club,us}]}]. None ved fejl.
    "Tilmeldt af" (brugernavne) gemmes ikke."""
    payload = {"callbackcontextkey": token, "tournamentclassid": int(tid), "clientselectfunction": ""}
    last = None
    for attempt in range(retries + 1):
        time.sleep(f.PAUSE)
        try:
            _, _, body = f.http(REG_EP, data=json.dumps(payload).encode("utf-8"), extra_headers={
                "Content-Type": "application/json; charset=utf-8", "X-Requested-With": "XMLHttpRequest", "Referer": REFERER})
            h = PNO_RE.sub("", (json.loads(body).get("d") or {}).get("Html") or "")
            break
        except Exception as e:  # noqa
            last = e
            time.sleep(2 + attempt * 2)
    else:
        print(f"  fejl: deltagerliste {tid}: {last}", file=sys.stderr)
        return None
    out = []
    for ev, part in H3_RE.findall(h):
        for row in f.ROW_RE.findall(part):
            cells = f.CELL_RE.findall(row)
            if not cells:
                continue
            ps = [p for p in side(cells[0]) if p.get("id")]
            if any(p["us"] for p in ps):
                out.append({"ev": clean(ev), "players": ps})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--club", default="1151")
    ap.add_argument("--data", default="data")
    ap.add_argument("--back", type=int, default=3, help="Dage bagud (turneringer der sluttede for nylig — resultater)")
    ap.add_argument("--ahead", type=int, default=21, help="Dage frem (programmet kommer typisk ca. en uge før, nogle tidligere)")
    ap.add_argument("--reg-hours", type=float, default=20, help="Deltagerlister hentes højst så ofte (timer) — de ændrer sig sjældent")
    ap.add_argument("--only", default="", help="Kun disse turnerings-id'er (kommasepareret) — til test")
    opts = ap.parse_args()

    tpath = os.path.join(opts.data, "turneringer.json")
    out_path = os.path.join(opts.data, "turneringskampe.json")
    tours = (json.load(open(tpath, encoding="utf-8")).get("tournaments") or []) if os.path.exists(tpath) else []
    old = None
    if os.path.exists(out_path):
        try:
            old = json.load(open(out_path, encoding="utf-8"))
        except Exception:  # noqa
            old = None
    old_t = {t["id"]: t for t in (old or {}).get("tournaments") or []}
    today = date.today()
    lo, hi = (today - timedelta(days=opts.back)).isoformat(), (today + timedelta(days=opts.ahead)).isoformat()
    only = [x.strip() for x in opts.only.split(",") if x.strip()]
    links = lambda t: t.get("links") or []
    if only:
        window = [t for t in tours if t["id"] in only]
    else:
        window = [t for t in tours if (t.get("end") or t.get("start") or "") >= lo and (t.get("start") or "") <= hi
                  and not f.is_abroad(t.get("organiser", ""))]
    print(f"{len(window)} turneringer mellem {lo} og {hi}")

    token = f.token_from(f.http(REFERER, extra_headers={"Accept": "text/html"})[2])
    now = datetime.now(timezone.utc)
    result = []
    for t in sorted(window, key=lambda x: (x.get("start") or "", x["id"])):
        prev = old_t.get(t["id"]) or {}
        upcoming = (t.get("start") or "") >= today.isoformat()
        # 1) tilmeldte HØBK-spillere (kommende turneringer) — genbrug, hvis hentet for nylig
        regs, reg_at = prev.get("regs") or [], prev.get("regAt") or ""
        if upcoming:
            fresh = False
            try:
                fresh = reg_at and (now - datetime.fromisoformat(reg_at.replace("Z", "+00:00"))).total_seconds() < opts.reg_hours * 3600
            except ValueError:
                fresh = False
            if not fresh:
                r = registrations(token, t["id"])
                if r is not None:
                    regs, reg_at = r, now.strftime("%Y-%m-%dT%H:%M:%SZ")
        # 2) programmet (kun når arrangøren har lagt program/resultater ud)
        players, matches = [], []
        if "program" in links(t) or "resultater" in links(t):
            first = call(token, t["id"], 0, opts.club)
            if first is not None:
                for pid, txt in re.findall(r"<option value=\"(\d+)\">(.*?)</option>", first, re.S):
                    nm = clean(txt)
                    if f.US_RE.search(nm) and pid != "0":
                        players.append({"id": pid, "name": re.sub(r"\s*\([^)]*\)\s*$", "", nm)})
                if players:
                    evs = []
                    for tid, ev, tab, label in EVENT_RE.findall(first):
                        if tab == "0" and int(ev) > 0 and ev not in [e[0] for e in evs]:
                            evs.append((ev, clean(label)))
                    for ev, label in evs:
                        frag = call(token, t["id"], ev, opts.club)
                        if frag:
                            matches += parse_matches(frag, label)
            else:
                players, matches = prev.get("players") or [], prev.get("matches") or []   # fejl: behold det gamle
        if not regs and not matches and not players:
            continue
        print(f"  {t['id']} {t.get('organiser','')}: {len(regs)} HØBK-tilmeldinger, {len(players)} i programmet, {len(matches)} kampe")
        urls = t.get("urls") or {}
        result.append({"id": t["id"], "name": t.get("organiser", ""), "start": t.get("start", ""), "end": t.get("end", ""),
                       "deadline": t.get("deadline", ""), "links": links(t),
                       "url": urls.get("program") or urls.get("resultater") or "",
                       "regUrl": urls.get("deltagere") or f.BASE + "/DBF/Turnering/DeltagerListe/" + t["id"],
                       "program": any(m["time"] or m["result"] for m in matches), "players": players, "matches": matches,
                       "regs": regs, "regAt": reg_at})

    if old and old.get("tournaments") == result:
        print("Ingen ændringer.")
        return
    data = {"updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "club": opts.club, "tournaments": result}
    tmp = out_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, out_path)
    print(f"Skrev {out_path}: {len(result)} turneringer med HØBK-spillere")


if __name__ == "__main__":
    main()
