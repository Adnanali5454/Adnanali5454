#!/usr/bin/env python3
"""Refresh assets/contrib-3d.svg from the public GitHub contribution calendar.
Usage: python3 tools/contrib3d/make.py [--html saved.html]
Exits non-zero (and writes nothing) if the calendar cannot be read, so a layout change never breaks the profile."""
import re, sys, datetime as dt, urllib.request
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import contrib_core as CC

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
    days = parse(fetch())
    today = dt.datetime.now(dt.timezone.utc).date()
    days = [x for x in days if x[0] <= today]
    if len(days) < 300:
        sys.exit(f"Only {len(days)} calendar days parsed; leaving the graph unchanged.")
    start = min(d for d, _ in days)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)  # back to Sunday
    cells = [((d - start).days // 7, (d.weekday() + 1) % 7, d, n) for d, n in sorted(days)]
    repl, total = CC.compute(cells, start)
    if total <= 0:
        sys.exit("Total is zero; leaving the graph unchanged.")
    repl["@@DATE@@"] = today.strftime("%d %b %Y").upper().lstrip("0")
    out = CC.fill((HERE / "template.svg").read_text(encoding="utf-8"), repl)
    (ROOT / "assets" / "contrib-3d.svg").write_text(out, encoding="utf-8")
    # keep the engineering banner's contribution tile in step
    state = HERE / "total.txt"
    old = state.read_text().strip() if state.exists() else None
    bl = ROOT / "assets" / "build-log.svg"
    if old and old != repl["@@TOTAL@@"] and bl.exists():
        bl.write_text(bl.read_text(encoding="utf-8").replace(f">{old}<", f">{repl['@@TOTAL@@']}<", 1), encoding="utf-8")
    state.write_text(repl["@@TOTAL@@"] + "\n")
    print("updated", repl["@@TOTAL@@"], "contributions,", len(days), "days")

if __name__ == "__main__":
    main()
