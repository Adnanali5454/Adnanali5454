#!/usr/bin/env python3
"""Relight the hotel from the public GitHub contribution calendar.
Usage: python3 tools/hotel/make.py [--html saved.html]
Writes nothing if the calendar cannot be read, so a GitHub layout change never breaks the profile."""
import re, sys, json, datetime as dt, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import hotel

USER = "Adnanali5454"

def fetch():
    if "--html" in sys.argv:
        return Path(sys.argv[sys.argv.index("--html") + 1]).read_text(encoding="utf-8")
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "profile-graph-refresh"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

def attr(tag, name):
    m = re.search(rf'\b{name}="([^"]*)"', tag)
    return m.group(1) if m else None

def parse(html):
    tips = {}
    for m in re.finditer(r"<tool-tip\b([^>]*)>([^<]*)</tool-tip>", html):
        fid = attr(m.group(1), "for"); txt = m.group(2).strip()
        if fid:
            n = re.match(r"(\d[\d,]*) contribution", txt)
            tips[fid] = int(n.group(1).replace(",", "")) if n else 0
    days = []
    for m in re.finditer(r"<td\b([^>]*)>", html):
        t = m.group(1); d = attr(t, "data-date"); i = attr(t, "id")
        if d and i and i in tips:
            days.append((dt.date.fromisoformat(d), tips[i]))
    return days

def main():
    today = dt.datetime.now(dt.timezone.utc).date()
    days = [x for x in parse(fetch()) if x[0] <= today]
    if len(days) < 300 or not sum(n for _, n in days):
        sys.exit(f"Only {len(days)} usable calendar days; leaving the hotel unchanged.")
    parts = json.loads((HERE / "parts.json").read_text())
    for mode in ("night", "day"):
        (ROOT / "assets" / f"hotel-{mode}.svg").write_text(hotel.draw(mode, days, parts["sign"], parts["font"]), encoding="utf-8")
    print("relit", sum(n for _, n in days), "contributions,", len(days), "days")

if __name__ == "__main__":
    main()
