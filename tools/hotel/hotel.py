"""Draws the hotel in perspective: one window per day, a year ago far away on the left, today close on the right.
Standard library only, so a GitHub Action can run it. Colours are the ones syedaliadnan.com uses."""
import datetime as dt
W, H = 880, 600
INK, PAPER, HOT = "#171715", "#f6f4ef", "#ff6a2b"
LIT = ["#a88a5f", "#e0b57e", "#ffdf8c", "#fff6da"]
PAL = {"night": dict(sky=INK, wall="#262521", slab="#38362f", side="#1d1c19", roof="#4a473e", off="#1a1917", pane="#312f29", name=PAPER, text=PAPER, quiet="#b5b1a6", ground="#1b1a18", line="#6b6860", refl=.34, glow=.75, strip="#121210"),
       "day": dict(sky=PAPER, wall="#1f1e1b", slab="#34322c", side="#141412", roof="#1f1e1b", off="#121110", pane="#2c2a25", name=INK, text=INK, quiet="#605e57", ground="#e9e5da", line=INK, refl=.30, glow=.45, strip=PAPER)}
VX, HY, NX, TOP, BOT, K = -350.0, 392.0, 818.0, 44.0, 508.0, 1.857

def pt(u, v):
    """u: 0 = near corner (today), 1 = far end. v: 0 = roof, 1 = ground."""
    m = 1 / (1 + K * u)
    return VX + (NX - VX) * m, HY + (TOP + (BOT - TOP) * v - HY) * m, m

def poly(u0, v0, u1, v1, fill, extra="", mirror=False):
    P = []
    for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
        x, y, _ = pt(u, 2 - v if mirror else v); P.append(f"{x:.1f} {y:.1f}")
    return f'<path d="M{"L".join(P)}z" fill="{fill}"{extra}/>'

def level(n):
    return 0 if n <= 0 else 1 if n < 5 else 2 if n < 15 else 3 if n < 40 else 4

def draw(mode, days, sign, font):
    """days: list of (date, count). sign: outlined name in two lines."""
    c = PAL[mode]
    last = max(d for d, _ in days); end = last + dt.timedelta(days=(5 - last.weekday()) % 7)      # Saturday of this week
    total, active, best = sum(n for _, n in days), sum(1 for _, n in days if n), max(days, key=lambda x: x[1])
    du, v0, dv = 1 / 54.0, .062, .1035
    off, lit, glow, refl, months, peak, seen = [], {}, [], [], "", "", None
    for d, n in sorted(days):
        w, r, L = (end - d).days // 7, (d.weekday() + 1) % 7, level(n)
        a, b = (w + .72) * du, (w + 1.40) * du                       # near edge, far edge
        t, q = v0 + r * dv + .017, v0 + (r + 1) * dv - .016
        off.append(poly(a, t, b, q, c["off"]))                       # the reveal: a window set back into the wall
        a2, t2 = a + du * .10, t + .008
        col = HOT if d == best[0] else LIT[L - 1] if L else c["pane"]
        pane = poly(a2, t2, b, q, col)
        if L:
            x, y, m = pt((a2 + b) / 2, (t2 + q) / 2)
            if m > .5:                                               # a transom, and now and then someone still at work
                pane += poly(a2, t2 + .017, b, t2 + .021, c["wall"], ' fill-opacity=".55"')
                if d == best[0] or (L == 4 and (w * 7 + r) % 3 == 0) or (L == 3 and (w * 7 + r) % 11 == 0):
                    xb, yb, _ = pt((a2 + b) / 2, q); s = 15 * m
                    pane += f'<path d="M{xb-s*.78:.1f} {yb-.2:.1f}q{s*.04:.1f} {-s*.52:.1f} {s*.55:.1f} {-s*.58:.1f}h{s*.46:.1f}q{s*.51:.1f} {s*.06:.1f} {s*.55:.1f} {s*.58:.1f}z" fill="{INK}"/><ellipse cx="{xb:.1f}" cy="{yb-s*.86:.1f}" rx="{s*.25:.1f}" ry="{s*.31:.1f}" fill="{INK}"/>'
            if d == best[0]: peak = poly(a - du*.12, t - .008, b + du*.12, q + .008, HOT, ' class="pk"') + pane
            else: lit[w] = lit.get(w, "") + pane
            glow.append(poly(a2, t2, b, q, col)); refl.append(poly(a2, t2, b, q, col, "", True))
        else: off.append(pane)
        if r == 0 and d.day <= 7 and d.strftime("%b") != seen:
            seen = d.strftime("%b"); x, y, m = pt((w + 1.35) * du, .8265)
            if m > .43:
                sl = (pt(0, .8265)[1] - pt(1, .8265)[1]) / (pt(0, .8265)[0] - pt(1, .8265)[0])
                months += f'<text transform="matrix({m*m*1.12:.3f} {m*m*1.12*sl:.3f} 0 {m:.3f} {x:.1f} {y:.1f})" class="t" font-size="19" fill="#c9c4b6">{seen}</text>'
    s = []; A = s.append
    A(f'<rect width="{W}" height="{H}" fill="{c["sky"]}"/>')
    A(f'<circle cx="574" cy="146" r="104" fill="{HOT}" class="sun"/>')
    gx, gy, _ = pt(1, 1); nx, ny, _ = pt(0, 1)
    A(f'<path d="M0 {gy-1:.1f}H{W}V{H}H0z" fill="{c["ground"]}"/><path d="M0 {gy-1:.1f}H{gx:.1f}" stroke="{c["line"]}" stroke-width="1.5"/>')
    # wet pavement: the same windows, upside down
    lob = [((k * .0535 + .012), (k * .0535 + .047)) for k in range(18)]; door = (3, 4)
    lobby = lambda mir: "".join(poly(a, .878, b, .985, "#ffdf8c" if k not in door else "#fff6da", "", mir) for k, (a, b) in enumerate(lob))
    A(f'<g mask="url(#fade)" filter="url(#wet)" opacity="{c["refl"]}">{poly(0,0,1,1,c["wall"],"",True) if mode=="day" else ""}{"".join(refl)}{lobby(True)}</g>')
    # the near side of the building, turning the corner
    A(f'<path d="M{NX} {TOP}L{W} {TOP+30}V{BOT-10}L{NX} {BOT}z" fill="{c["side"]}"/>')
    for r in range(7):
        y0, y1 = TOP + (BOT-TOP)*(v0+r*dv+.017), TOP + (BOT-TOP)*(v0+(r+1)*dv-.016)
        for k, on in ((0, r in (1, 4)), (1, r in (2, 5))):
            xa = NX + 14 + k*25; f = lambda x, y: y + (x-NX)*(30*(1-(y-TOP)/(BOT-TOP)) - 10*((y-TOP)/(BOT-TOP)))/62
            A(f'<path d="M{xa} {f(xa,y0):.1f}L{xa+15} {f(xa+15,y0):.1f}V{f(xa+15,y1):.1f}L{xa} {f(xa,y1):.1f}z" fill="{"#a88a5f" if on else c["pane"]}"/>')
    # facade, floor slabs, cornice
    A(poly(0, 0, 1, 1, c["wall"]))
    for r in range(8): A(poly(0, v0 + r*dv - .0035, 1, v0 + r*dv + .0035, c["slab"]))
    A(poly(-.004, -.014, 1.01, .020, c["roof"]) + f'<path d="M{NX+3} {pt(0,-.014)[1]:.1f}L{W} {TOP+23}V{TOP+38}L{NX+3} {pt(0,.02)[1]:.1f}z" fill="{c["side"]}"/>')
    A("".join(off))
    A(f'<g filter="url(#gl)" opacity="{c["glow"]}">{"".join(glow)}{lobby(False)}</g>')
    A("".join(f'<g class="on" style="animation-delay:{.3+(53-w)*.04:.2f}s">{v}</g>' for w, v in sorted(lit.items(), reverse=True)) + peak + months)
    # lobby
    A(poly(0, .850, 1, .856, c["slab"]) + lobby(False))
    for k, (a, b) in enumerate(lob):
        A("".join(poly(a+(b-a)*z-.0009, .878, a+(b-a)*z+.0009, .985, c["wall"]) for z in ((.25, .5, .75) if k in door else (.5,))))
        if k not in door: A(poly(a, .905, b, .909, c["wall"]))
    a, b = lob[door[0]][0] - .008, lob[door[1]][1] + .008
    p1, p2 = pt(a, .862), pt(b, .862); q1, q2 = pt(a - .012, .902), pt(b + .004, .902)
    A(f'<path d="M{p1[0]:.1f} {p1[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}L{q2[0]-6:.1f} {q2[1]+4:.1f}L{q1[0]-10:.1f} {q1[1]+7:.1f}z" fill="{HOT}"/><path d="M{q2[0]-6:.1f} {q2[1]+4:.1f}L{q1[0]-10:.1f} {q1[1]+7:.1f}v7L{q2[0]-6:.1f} {q2[1]+9:.1f}z" fill="#c94a14"/>')
    A(f'<path d="M{gx:.1f} {gy:.1f}L{nx:.1f} {ny:.1f}L{W} {BOT-10}" fill="none" stroke="{c["line"]}" stroke-width="2"/>')
    # the name, in the open sky
    A(f'<g class="neon"><g transform="translate(46,96)"><path d="{sign["l1"]}" fill="{c["name"]}"/></g><g transform="translate(46,172)"><path d="{sign["l2"]}" fill="{c["name"]}"/><path d="{sign["dot"]}" fill="{HOT}"/></g></g>')
    # numbers
    b_ = lambda v: f'<tspan class="b">{v}</tspan>'
    A(f'<rect y="552" width="{W}" height="48" fill="{c["strip"]}"/>')
    A(f'<text x="48" y="582" class="t" font-size="16" fill="{c["quiet"]}">{b_(f"{total:,}")} contributions in 12 months</text><text x="440" y="582" class="t" font-size="16" fill="{c["quiet"]}" text-anchor="middle">{b_(active)} nights with a light on</text>')
    A(f'<rect x="672" y="569" width="11" height="16" rx="1" fill="{HOT}"/><text x="691" y="582" class="t" font-size="16" fill="{c["quiet"]}">Best day {best[0].day} {best[0]:%b}, {b_(best[1])}</text>')
    css = font + f""".t{{font-family:'FS',Arial,sans-serif;font-weight:500}}.b{{font-weight:700;font-family:'FB',Arial,sans-serif;fill:{c["text"]}}}
@keyframes on{{from{{opacity:0}}to{{opacity:1}}}}.on{{animation:on .5s ease-out both}}
@keyframes su{{from{{transform:translateY(150px)}}to{{transform:none}}}}.sun{{animation:su 2.4s cubic-bezier(.2,.8,.2,1) both}}
@keyframes pk{{0%,100%{{opacity:.2}}50%{{opacity:.75}}}}.pk{{opacity:.4;animation:pk 2.8s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"""
    desc = f"A hotel seen from the street corner, with one window for each day of the last year. Today is closest. {active} windows are lit, one for each day Syed Ali Adnan shipped code. {total:,} contributions in total."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>Syed Ali Adnan</title><desc>{desc}</desc><defs><style>{css}</style>'
            f'<clipPath id="r"><rect width="{W}" height="{H}" rx="20"/></clipPath><filter id="gl" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="6"/></filter><filter id="wet" x="-2%" y="-2%" width="104%" height="104%"><feGaussianBlur stdDeviation="1.6 3.2"/></filter>'
            f'<linearGradient id="fg" gradientUnits="userSpaceOnUse" x1="440" y1="{(gy+ny)/2:.0f}" x2="419" y2="{(gy+ny)/2+150:.0f}"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="fade"><rect width="{W}" height="{H}" fill="url(#fg)"/></mask></defs>'
            f'<g clip-path="url(#r)">{"".join(s)}</g></svg>')
