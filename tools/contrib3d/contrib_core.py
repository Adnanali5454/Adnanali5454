"""Pure geometry for the 3D contribution skyline. No third-party imports, so a GitHub Action can run it.
cells: list of (week, day, date, count)."""
import math, datetime as dt
BLUE, RED, TEXT, MUTED, DIM, CARD, LINE = "#247bff", "#ff354f", "#f2f5ff", "#9aa7c4", "#6a7899", "#0c1426", "#1b2744"

def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def _hx(c): c = c.lstrip("#"); return [int(c[i:i+2], 16) for i in (0, 2, 4)]
def mix(a, b, t):
    a, b = _hx(a), _hx(b); return "#%02x%02x%02x" % tuple(round(a[i] + (b[i]-a[i])*t) for i in range(3))
def shade(c, t): return mix(c, "#000000", t) if t > 0 else mix(c, "#ffffff", -t)
def mono_w(text, size, ls): return len(text) * (0.6 * size + ls)

def compute(cells, start):
    total = sum(c[3] for c in cells)
    peak = max(cells, key=lambda c: c[3])
    active = sum(1 for c in cells if c[3] > 0)
    best = cur = 0
    for c in sorted(cells, key=lambda c: c[2]):
        cur = cur + 1 if c[3] > 0 else 0
        best = max(best, cur)
    cw, ox, dy, bw = 13.6, 9.5, 11.0, 10.2
    vx, vy = ox * 0.72, -dy * 0.72
    x0, yb = 52, 342
    pk = max(peak[3], 1)
    def hgt(n): return 1.6 if n == 0 else 4 + math.sqrt(n / pk) * 150
    def base(w, d): return x0 + w * cw + (6 - d) * ox, yb + d * dy
    top_set = {(c[0], c[1]) for c in sorted([c for c in cells if c[3] > 0], key=lambda c: -c[3])[:10]}
    bars, tiles = "", ""
    for w, d, date, n in sorted(cells, key=lambda x: (x[1], x[0])):
        X, Y = base(w, d)
        if n == 0:
            tiles += f'<path d="M{X:.1f} {Y:.1f}h{bw}l{vx:.1f} {vy:.1f}h-{bw}z" class="k0"/>'; continue
        h = hgt(n); t = math.sqrt(n / pk)
        col = mix("#1a4ea8", BLUE, min(1, t * 2.2)) if t < .45 else mix(BLUE, RED, (t - .45) / .55)
        front, top, side = col, shade(col, -.28), shade(col, .38)
        delay = 0.25 + w * 0.045 + d * 0.012
        cls = ' class="kpk"' if (w, d) in top_set else ""
        bars += (f'<g class="kb" style="--d:{delay:.2f}s"><path d="M{X:.1f} {Y-h:.1f}h{bw}V{Y:.1f}h-{bw}z" fill="{front}"/>'
                 f'<path d="M{X+bw:.1f} {Y-h:.1f}l{vx:.1f} {vy:.1f}V{Y+vy:.1f}l-{vx:.1f} {-vy:.1f}z" fill="{side}"/>'
                 f'<path d="M{X:.1f} {Y-h:.1f}h{bw}l{vx:.1f} {vy:.1f}h-{bw}z" fill="{top}"{cls}/></g>')
    fx0, fy0 = base(0, 0); fx1, _ = base(52, 0); gx0, gy0 = base(0, 6)
    floor = (f'<path d="M{fx0-6:.1f} {fy0-4:.1f}L{fx1+bw+vx+6:.1f} {fy0-4:.1f}L{base(52,6)[0]+bw+vx+6:.1f} {gy0+6:.1f}L{gx0-6:.1f} {gy0+6:.1f}z" fill="url(#k-fl)" stroke="{LINE}" stroke-width="1"/>')
    ml, seen = "", None
    for w in range(53):
        dte = start + dt.timedelta(days=w * 7); key = dte.strftime("%b")
        if key != seen and (dte.day <= 7 or w == 0):
            X, Y = base(w, 6)
            ml += f'<text x="{X:.1f}" y="{Y+26:.1f}" class="mono" font-size="9.5" fill="{DIM}" letter-spacing="1.2">{key.upper()}</text>'; seen = key
    px, py = base(peak[0], peak[1]); ph = hgt(peak[3]); tx, ty = px + bw / 2 + vx / 2, py - ph + vy / 2
    lab = f"{peak[2].strftime('%b').upper()} {peak[2].day}  /  {peak[3]} CONTRIBUTIONS"
    lw = mono_w(lab, 10.5, 1.0) + 24
    lx = min(832 - lw, max(48, tx - lw / 2)); ly = ty - 58
    callout = (f'<g class="k-call"><line x1="{tx:.1f}" y1="{ty-6:.1f}" x2="{tx:.1f}" y2="{ly+24:.1f}" stroke="{RED}" stroke-width="1.4" stroke-dasharray="3 3"/>'
               f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{lw:.1f}" height="24" rx="12" fill="{CARD}" stroke="{RED}" stroke-opacity=".8"/>'
               f'<text x="{lx+lw/2:.1f}" y="{ly+16:.1f}" class="mono" font-size="10.5" fill="{TEXT}" text-anchor="middle" letter-spacing="1">{lab}</text>'
               f'<circle cx="{tx:.1f}" cy="{ty-6:.1f}" r="4" fill="{RED}" class="k-dot"/></g>')
    avg = round(total / active) if active else 0
    tdef = [(str(active), "ACTIVE DAYS", "days with a contribution", BLUE),
            (str(peak[3]), "BEST DAY", f"{peak[2].strftime('%b').upper()} {peak[2].day}, {peak[2].year}", RED),
            (str(best), "DAY STREAK", "longest run in a row", BLUE),
            (str(avg), "PER ACTIVE DAY", "average on days I ship", RED)]
    ts = ""
    for k, (num, lab2, sub, col) in enumerate(tdef):
        x = 48 + k * 200
        ts += (f'<g class="k-t{k+1}"><rect x="{x}" y="494" width="184" height="92" rx="16" fill="{CARD}" stroke="{LINE}"/>'
               f'<rect x="{x+16}" y="508" width="26" height="3" rx="1.5" fill="{col}"/>'
               f'<text x="{x+16}" y="551" class="disp" font-size="42" fill="{TEXT}">{num}</text>'
               f'<text x="{x+16}" y="568" class="mono" font-size="10.5" fill="{col}" letter-spacing="1.4">{lab2}</text>'
               f'<text x="{x+16}" y="581" class="body5" font-size="11" fill="{MUTED}" data-maxw="156">{esc(sub)}</text></g>')
    return {
        "@@CHART@@": floor + tiles + bars + ml,
        "@@CALLOUT@@": callout,
        "@@STATS@@": ts,
        "@@TOTAL@@": f"{total:,}",
        "@@DATE@@": dt.date.today().strftime("%d %b %Y").upper() if False else "",
        "@@DESC@@": f"Animated 3D skyline of {total:,} GitHub contributions over the last 12 months, one bar per day. Best day {peak[3]} contributions, {active} active days, longest streak {best} days.",
    }, total

def fill(template, repl):
    for k, v in repl.items(): template = template.replace(k, v)
    return template
