"""Kit ideas 151 to 180: activities (end), routes, body (start)."""
import math
import render as R
from _common import RUN, BIKE, TRI, F


# ---------------------------------------------------------------- helpers

def _bar(c, b, pat="black"):
    c.fill(b, pat)
    c.d.rectangle([round(v) for v in b], outline=0)


def _dot(c, x, y, r, fill=0):
    c.d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=0, width=2)


def _fit(pts, box, pad=12):
    """Scales data points into a box, keeping the aspect ratio."""
    x0, y0, x1, y1 = box
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    s = min((x1 - x0 - 2 * pad) / ((max(xs) - min(xs)) or 1), (y1 - y0 - 2 * pad) / ((max(ys) - min(ys)) or 1))
    ox = (x0 + x1) / 2 - s * (max(xs) + min(xs)) / 2
    oy = (y0 + y1) / 2 - s * (max(ys) + min(ys)) / 2
    return [(ox + s * x, oy + s * y) for x, y in pts], s


def _house(c, x, y, s=9):
    c.d.polygon([(x - s - 2, y), (x, y - s - 2), (x + s + 2, y)], fill=0)
    c.d.rectangle((x - s * 0.75, y, x + s * 0.75, y + s * 0.9), fill=0)


def _hms(sec):
    sec = round(sec)
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}" if sec >= 3600 else f"{sec // 60}:{sec % 60:02d}"


def _dash(c, a, b, on=8, off=5, width=2):
    d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    t = 0
    while t < d:
        e = min(t + on, d)
        c.d.line((a[0] + (b[0] - a[0]) * t / d, a[1] + (b[1] - a[1]) * t / d,
                  a[0] + (b[0] - a[0]) * e / d, a[1] + (b[1] - a[1]) * e / d), fill=0, width=width)
        t += on + off


def _swatch(c, pat):
    def draw(x, yy):
        _bar(c, (x + 4, yy - 7, x + 24, yy + 7), pat)
    return draw


# ---------------------------------------------------------------- 151 to 158: activities

def el_race_segments(c, node, box):
    """One bar for the whole race, divided by discipline and transition."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    segs = node["segments"]
    total = sum(s["sec"] for s in segs)
    bh = max(24, min(56, y1 - y0 - 106))
    by0 = y0 + 56 + (y1 - y0 - 106 - bh) / 2
    by1 = by0 + bh
    x = x0
    for s in segs:
        w = (x1 - x0) * s["sec"] / total
        _bar(c, (x, by0, x + w, by1), s.get("pattern", "white"))
        cx, t = x + w / 2, _hms(s["sec"])
        long = f"{t}  ({round(100 * s['sec'] / total)} %)"
        if w > max(c.tw(s["name"], 24, True), c.tw(long)) + 8:
            c.text(cx, by0 - 32, s["name"], 24, True, anchor="m")
            c.text(cx, by1 + 3, long, 18, anchor="m")
        else:
            c.d.line((cx, by0 - 30, cx, by0), fill=0)
            c.d.line((cx, by1, cx, by1 + 28), fill=0)
            c.text(cx, by0 - 54, s["name"], 18, True, anchor="m", lo=x0, hi=x1)
            c.text(cx, by1 + 27, t, 18, anchor="m", lo=x0, hi=x1)
        x += w


def el_effort_vs_plan(c, node, box):
    """Two rows of blocks on one time axis: width is duration, height is intensity."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    step = node.get("step", 10)
    left = max(max(c.tw(r["name"], 24, True), c.tw(r.get("sub", ""))) for r in rows) + 16
    total = max(sum(p["min"] for p in r["parts"]) for r in rows)
    rh = (y1 - 26 - y0) / len(rows)
    fx = lambda m: x0 + left + (x1 - x0 - left - 4) * m / total
    for m in range(0, int(total) + 1, step):
        c.vdots(fx(m), y0, y1 - 26, 6)
        c.text(fx(m), y1 - 23, f"{m} min" if m + step > total else str(m), anchor="m", lo=x0, hi=x1)
    for i, r in enumerate(rows):
        base, top = y0 + rh * (i + 1) - 3, y0 + rh * i + 5
        c.text(x0, base - 52, r["name"], 24, True)
        c.text(x0, base - 24, r.get("sub", ""), 18)
        m = 0
        for p in r["parts"]:
            hgt = (base - top) * p["height"]
            _bar(c, (fx(m), base - hgt, fx(m + p["min"]), base), "black" if p["height"] > 0.75 else "gray" if p["height"] > 0.45 else "light")
            m += p["min"]
        c.d.line((fx(0), base, fx(total), base), fill=0, width=2)


def el_fastest_kilometre(c, node, box):
    """Splits as columns (taller is faster): the fastest black with its pace, the others faded."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v = node["splits"]
    best, lo, hi = v.index(min(v)), min(v), max(v)
    py0, py1 = y0 + 32, y1 - 26
    band = (x1 - x0) / len(v)
    for i, s in enumerate(v):
        cx = x0 + band * (i + 0.5)
        top = py1 - (py1 - py0) * (0.3 + 0.7 * (hi - s) / ((hi - lo) or 1))
        b = (cx - band * 0.36, top, cx + band * 0.36, py1)
        if i == best:
            _bar(c, b, "black")
            c.text(cx, top - 32, R.fmt(s, "m:ss"), 24, True, anchor="m", lo=x0, hi=x1)
        else:
            c.fill(b, "light")
            c.hdots(b[0], b[2], top, 2)
        c.text(cx, py1 + 3, str(i + 1), 18, i == best, anchor="m")
    c.d.line((x0, py1, x1, py1), fill=0)


def el_finishing_kick(c, node, box):
    """The whole run as a thin strip, its last kilometre enlarged below in 100 m steps."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    n, last, avg = len(node["splits"]), node["last"], node["average"]
    sw = (x1 - x0) / n
    for i in range(n):
        _bar(c, (x0 + sw * i, y0, x0 + sw * (i + 1), y0 + 14), "black" if i == n - 1 else "white")
    py0, py1 = y0 + 66, y1 - 26
    for a, b in (((x1 - sw, y0 + 14), (x0, y0 + 38)), ((x1, y0 + 14), (x1, y0 + 38))):
        _dash(c, a, b, 3, 4, 1)
    lo, hi = min(last), max(last + [avg])
    fy = lambda s: py1 - (py1 - py0) * (0.25 + 0.75 * (hi - s) / ((hi - lo) or 1))
    band = (x1 - x0) / len(last)
    best = last.index(lo)
    for i, s in enumerate(last):
        _bar(c, (x0 + band * i + 4, fy(s), x0 + band * (i + 1) - 4, py1), "black" if s < avg else "gray")
    c.text(x0 + band * (best + 0.5), fy(lo) - 26, R.fmt(lo, "m:ss"), 18, True, anchor="m", lo=x0, hi=x1)
    c.hdash(x0, x1, fy(avg))
    c.label(x0 + 4, min(fy(avg), fy(last[0]), fy(last[1])) - 27, f"run average {R.fmt(avg, 'm:ss')}", anchor="l")
    c.d.line((x0, py1, x1, py1), fill=0)
    for j in (0, len(last) // 2, len(last)):
        c.text(x0 + band * j, py1 + 3, f"{n - 1 + j / len(last):.1f} km", anchor="m", lo=x0, hi=x1)


def el_fatigue_curve(c, node, box):
    """Time per repetition with a line fitted to the reps that held; the break is found and marked."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v = node["values"]
    n = len(v)

    def fit(k):
        mx, my = (k - 1) / 2, sum(v[:k]) / k
        b = sum((i - mx) * (v[i] - my) for i in range(k)) / sum((i - mx) ** 2 for i in range(k))
        return lambda i: my + b * (i - mx)

    k = next((i for i in range(3, n) if v[i] - fit(i)(i) > node.get("tolerance", 5)), n)
    f = fit(k)
    lo, hi = min(v) - 4, max(v + [f(n - 1)]) + 4
    px0, px1, py0, py1 = x0 + 52, x1 - 10, y0 + 6, y1 - 26
    fx = lambda i: px0 + 20 + (px1 - px0 - 40) * i / (n - 1)
    fy = lambda s: py0 + (py1 - py0) * (s - lo) / (hi - lo)          # faster is higher
    for t in (min(v), max(v)):
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, R.fmt(t, "m:ss"), anchor="r")
    c.d.line((px0, py1, px1, py1), fill=0)
    _dash(c, (fx(0), fy(f(0))), (fx(n - 1), fy(f(n - 1))))
    for i, s in enumerate(v):
        _dot(c, fx(i), fy(s), 6, 0 if i < k else 255)
        c.text(fx(i), py1 + 3, str(i + 1), 18, i == k, anchor="m")
    if k < n:
        x, y = fx(k), fy(v[k])
        c.d.ellipse((x - 13, y - 13, x + 13, y + 13), outline=0, width=2)
        c.label(x - 20, y - 12, f"rep {k + 1}: {round(v[k] - f(k))} s off the line", anchor="r", lo=px0, bold=True)


def el_heart_rate_recovery(c, node, box):
    """Heart rate after stopping, with the drop after each full minute."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v, step = node["values"], node.get("step", 10)
    n = len(v)
    px0, px1, py0, py1 = x0 + 46, x1 - 12, y0 + 8, y1 - 26
    lo, hi = min(v) - 14, max(v) + 4
    fx = lambda i: px0 + (px1 - px0) * i / (n - 1)
    fy = lambda s: py1 - (py1 - py0) * (s - lo) / (hi - lo)
    P = [(fx(i), fy(s)) for i, s in enumerate(v)]
    c.fill_poly([(px0, py1)] + P + [(px1, py1)], "light")
    for t in (v[0], v[-1]):
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, str(t), anchor="r")
    c.d.line(P, fill=0, width=3, joint="curve")
    c.d.line((px0, py1, px1, py1), fill=0)
    for i in range(0, n, max(1, 30 // step)):
        c.d.line((fx(i), py1, fx(i), py1 + 4), fill=0)
        c.text(fx(i), py1 + 3, R.fmt(i * step, "m:ss"), anchor="m", lo=x0, hi=x1)
    for sec in node.get("marks", [60, 120]):
        i = sec // step
        c.vdots(fx(i), fy(v[i]), py1, 3)
        _dot(c, fx(i), fy(v[i]), 6, 255)
        c.label(fx(i) + 6, fy(v[i]) - 32, f"−{v[0] - v[i]} after {sec // 60} min", anchor="l", hi=x1, bold=True)


def el_session_compare_same_route(c, node, box):
    """Gap to the reference run on the same route, kilometre by kilometre: above the line is ahead."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    g = node["gap"]
    n = len(g)
    px0, px1, py0, py1 = x0 + 76, x1 - 84, y0 + 4, y1 - 26
    mn, mx = min(0, min(g)), max(0, max(g))
    fx = lambda i: px0 + (px1 - px0) * i / (n - 1)
    fy = lambda s: py0 + 8 + (py1 - py0 - 16) * (s - mn) / ((mx - mn) or 1)
    zy = fy(0)
    for i in range(n - 1):
        a, b = g[i], g[i + 1]
        cuts = [0, a / (a - b), 1] if a * b < 0 else [0, 1]
        for t0, t1 in zip(cuts, cuts[1:]):
            va, vb = a + (b - a) * t0, a + (b - a) * t1
            c.fill_poly([(fx(i + t0), zy), (fx(i + t0), fy(va)), (fx(i + t1), fy(vb)), (fx(i + t1), zy)],
                        "gray" if va + vb < 0 else "hatched")
    c.d.line((x0, zy, px1, zy), fill=0)
    c.d.line([(fx(i), fy(s)) for i, s in enumerate(g)], fill=0, width=3, joint="curve")
    if mn < 0:
        c.text(x0, zy - 26, "ahead", 18)
    if mx > 0:
        c.text(x0, zy + 3, "behind", 18)
    for i in range(n):
        c.text(fx(i), py1 + 3, f"{i} km" if i == n - 1 else str(i), anchor="m")
    c.d.line((px0, py1, px1, py1), fill=0)
    end = g[-1]
    _dot(c, fx(n - 1), fy(end), 6)
    c.text(x1, min(max(fy(end) - 16, y0), py1 - 30), ("+" if end > 0 else "−") + R.fmt(abs(end), "m:ss"), 24, True, anchor="r")


def el_weekly_long_run(c, node, box):
    """One column per week, only the longest run; the newest black, the target as a dashed line."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v, tg = node["values"], node.get("target")
    vmax = max(v + ([tg["value"]] if tg else [])) * 1.04
    py0, py1 = y0 + (26 if tg else 22), y1 - 26
    band = (x1 - x0) / len(v)
    fy = lambda s: py1 - (py1 - py0) * s / vmax
    for i, s in enumerate(v):
        cx = x0 + band * (i + 0.5)
        if s:
            _bar(c, (cx - band * 0.34, fy(s), cx + band * 0.34, py1), "black" if i == len(v) - 1 else "gray")
            c.text(cx, fy(s) - 23, R.fmt(s, node.get("format")), 18, i == len(v) - 1, anchor="m")
        c.text(cx, py1 + 3, node["x"][i], 18, anchor="m")
    c.d.line((x0, py1, x1, py1), fill=0)
    if tg:
        c.hdash(x0, x1, fy(tg["value"]))
        c.label(x0 + 2, fy(tg["value"]) - 25, tg["text"], anchor="l")


# ---------------------------------------------------------------- 159 to 170: routes

def el_route_with_elevation(c, node, box):
    """Route on top, elevation outline below; lettered points link the two."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    pts, e = node["points"], node["elevation"]
    split = y0 + (y1 - y0) * 0.56
    P, _ = _fit(pts, (x0, y0, x1, split), 18)
    c.d.line(P, fill=0, width=3, joint="curve")
    _dot(c, P[0][0], P[0][1], 7, 255)
    d = [0]
    for a, b in zip(pts, pts[1:]):
        d.append(d[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    lo, hi, km = min(e), max(e), node["km"]
    px0, px1, py0, py1 = x0 + 62, x1 - 8, split + 44, y1 - 26
    fx = lambda i: px0 + (px1 - px0) * d[i] / d[-1]
    fy = lambda s: py1 - (py1 - py0) * (s - lo + (hi - lo) * 0.2) / ((hi - lo) * 1.2)
    E = [(fx(i), fy(s)) for i, s in enumerate(e)]
    c.fill_poly([(px0, py1)] + E + [(px1, py1)], "gray")
    c.d.line(E, fill=0, width=2, joint="curve")
    for t in (lo, hi):
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, f"{t} m", anchor="r")
    c.d.line((px0, py1, px1, py1), fill=0)
    for k in range(0, int(km) + 1, node.get("step", 10)):
        x = px0 + (px1 - px0) * k / km
        c.d.line((x, py1, x, py1 + 4), fill=0)
        c.text(x, py1 + 3, f"{k} km" if k + node.get("step", 10) > km else str(k), anchor="m", lo=x0, hi=x1)
    for j, m in enumerate(node.get("marks", [])):
        i, letter = m["at"], "ABCDEF"[j]
        ex, ey = E[i][0], E[i][1] - 20
        c.d.line((ex, ey, ex, E[i][1]), fill=0)
        for x, y in (P[i], (ex, ey)):
            _dot(c, x, y, 12, 255)
            c.text(x, y - 13, letter, 18, True, anchor="m")
        side = 1 if P[i][0] >= (x0 + x1) / 2 else -1
        c.label(P[i][0] + 22 * side, P[i][1] - 12, m["text"], anchor="l" if side > 0 else "r", lo=x0, hi=x1, bold=True)
        c.label(ex - 18, ey - 12, f"km {km * d[i] / d[-1]:.0f}, {e[i]} m", anchor="r", lo=x0, hi=x1)


def el_route_pace_shaded(c, node, box):
    """Route whose line is thicker where the pace was faster."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    P, _ = _fit(node["points"], (x0, y0, x1, y1 - 26), 16)
    p = node["pace"]
    lo, hi = min(p), max(p)
    wd = lambda s: 2 + 10 * (hi - s) / ((hi - lo) or 1)
    for a, b, s in zip(P, P[1:], p):
        c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=round(wd(s)))
        r = wd(s) / 2 - 0.5
        c.d.ellipse((b[0] - r, b[1] - r, b[0] + r, b[1] + r), fill=0)
    _dot(c, P[0][0], P[0][1], 8, 255)
    i = p.index(lo)
    mx, my = (P[i][0] + P[i + 1][0]) / 2, (P[i][1] + P[i + 1][1]) / 2
    cx, cy = sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P)
    dd = math.hypot(cx - mx, cy - my) or 1                       # label inside the loop, towards its centre
    c.label(mx + (cx - mx) * 16 / dd, my + (cy - my) * 30 / dd - 12, f"fastest {R.fmt(lo, 'm:ss')}", lo=x0, hi=x1, bold=True)
    x = x0
    for s in (hi, lo):
        c.d.line((x, y1 - 11, x + 30, y1 - 11), fill=0, width=round(wd(s)))
        c.text(x + 38, y1 - 23, R.fmt(s, "m:ss") + " /km", 18)
        x += 38 + c.tw(R.fmt(s, "m:ss") + " /km") + 24


def el_out_and_back(c, node, box):
    """Way out and way back as two parallel lines; the same spot is at the same x."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    out, back = node["out"], node["back"]
    n = len(out)
    r = min(40, (y1 - y0 - 60) / 2)
    cy = (y0 + y1) / 2
    ya, yb = cy - r, cy + r
    xa, xb = x0 + 124, x1 - r - 8
    seg = (xb - xa) / n
    for i in range(n):
        o, b = out[i], back[n - 1 - i]
        sx, mid = xa + seg * i, xa + seg * (i + 0.5)
        c.d.line((sx, ya, sx + seg, ya), fill=0, width=6 if o <= b else 2)
        c.d.line((sx, yb, sx + seg, yb), fill=0, width=6 if b < o else 2)
        for y in (ya, yb):
            c.d.line((sx, y - 7, sx, y + 7), fill=0, width=2)
        c.text(mid, ya - 30, R.fmt(o, "m:ss"), 18, o <= b, anchor="m")
        c.text(mid, yb + 7, R.fmt(b, "m:ss"), 18, b < o, anchor="m")
        c.text(mid, cy - 12, ("+" if b >= o else "−") + f"{abs(b - o)} s", 18, anchor="m")
    c.d.arc((xb - r, ya, xb + r, yb), -90, 90, fill=0, width=2)
    c.d.polygon([(xa - 4, ya - 9), (xa - 4, ya + 9), (xa + 9, ya)], fill=0)
    c.d.polygon([(xa + 4, yb - 9), (xa + 4, yb + 9), (xa - 9, yb)], fill=0)
    for y, name, vals in ((ya, "Out", out), (yb, "Back", back)):
        c.text(x0, y - 26, name, 18)
        c.text(x0, y - 6, _hms(sum(vals)), 24, True)


def el_start_points(c, node, box):
    """Schematic map: one dot per starting place, sized by how often."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    pl = node["places"]
    P, s = _fit([(p["x"], p["y"]) for p in pl], (x0, y0, x1 - 100, y1 - 22), 30)
    for (x, y), p in sorted(zip(P, pl), key=lambda t: -t[1]["count"]):
        r = 4 + 3.2 * math.sqrt(p["count"])
        _dot(c, x, y, r)
        if p.get("home"):
            c.d.ellipse((x - r - 5, y - r - 5, x + r + 5, y + r + 5), outline=0, width=2)
            r += 5
        c.label(x + r + 6, y - 23, p["name"], anchor="l", hi=x1, bold=True)
        c.text(x + r + 6, y, f"{p['count']} starts", 18, hi=x1)
    km = node.get("scale", 2)
    c.d.line((x0, y1 - 14, x0, y1 - 6, x0 + s * km, y1 - 6, x0 + s * km, y1 - 14), fill=0, width=2)
    c.text(x0 + s * km + 8, y1 - 22, f"{km} km", 18)


def el_distance_circle(c, node, box):
    """Circle around home with the furthest distance reached as its radius, places for scale."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rad = node["radius"]
    r = min((y1 - y0) / 2 - 3, (x1 - x0) / 2 - 90)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    k = r / rad
    c.fill_poly([R.pol(cx, cy, r, a) for a in range(0, 360, 4)], "light")
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0, width=2)
    tip = R.pol(cx, cy, r, node["bearing"])
    c.d.line((cx, cy, tip[0], tip[1]), fill=0, width=3)
    for p in node.get("places", []):
        q = R.pol(cx, cy, p["km"] * k, p["bearing"])
        far = p["km"] == rad
        _dot(c, q[0], q[1], 6 if far else 4, 0 if far else 255)
        side = 1 if q[0] >= cx else -1
        c.label(q[0] + 10 * side, q[1] - 12, p["name"], anchor="l" if side > 0 else "r", lo=x0, hi=x1, bold=far)
    mid = R.pol(cx, cy, r * 0.5, node["bearing"])
    c.label(mid[0] + 12, mid[1] - 4, f"{rad} km", anchor="l", bold=True)
    c.d.ellipse((cx - 14, cy - 15, cx + 14, cy + 13), fill=255)
    _house(c, cx, cy)


def el_loop_counter(c, node, box):
    """The loop drawn once, the number of rounds large beside it, one small column per lap."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    lb = (x0, y0, x0 + (x1 - x0) * 0.42, y1)
    P, _ = _fit(node["points"], lb, 14)
    c.d.line(P + [P[0]], fill=0, width=4, joint="curve")
    _dot(c, P[0][0], P[0][1], 8, 255)
    a, b = P[len(P) // 3], P[len(P) // 3 + 1]
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    c.d.polygon([(b[0] + 12 * math.cos(ang), b[1] + 12 * math.sin(ang))] +
                [(b[0] + 11 * math.cos(ang + t), b[1] + 11 * math.sin(ang + t)) for t in (2.4, -2.4)], fill=0)
    tx = lb[2] + 20
    big = f"{node['rounds']} ×"
    c.text(tx, y0 - 10, big, 56, True)
    c.text(tx + c.tw(big, 56, True) + 16, y0 + 18, node.get("text", ""), 24)
    laps = node.get("laps", [])
    if laps:
        lo, hi = min(laps), max(laps)
        py0, py1 = y0 + 86, y1 - 26
        band = (x1 - tx) / len(laps)
        for i, s in enumerate(laps):
            cx = tx + band * (i + 0.5)
            top = py1 - (py1 - py0) * (0.3 + 0.7 * (hi - s) / ((hi - lo) or 1))
            _bar(c, (cx - band * 0.3, top, cx + band * 0.3, py1), "black" if s == lo else "gray")
            c.text(cx, top - 23, R.fmt(s, "m:ss"), 18, s == lo, anchor="m")
            c.text(cx, py1 + 3, f"lap {i + 1}", 18, anchor="m")
        c.d.line((tx, py1, x1, py1), fill=0)


def el_pool_lanes(c, node, box):
    """Every length is one stroke across the lane, turns join them; a gap is a rest between sets."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    sets, pool = node["sets"], node.get("pool", 25)
    total = sum(s["lengths"] for s in sets)
    py0, py1 = y0 + 2, y1 - 44
    gap = 16
    dx = (x1 - x0 - 20 - gap * (len(sets) - 1)) / total
    for y in (py0, py1):
        c.d.line((x0, y, x1, y), fill=0, width=3)
    x, i = x0 + 10, 0
    for s in sets:
        xs, w = x, 5 if s.get("main") else 2
        for j in range(s["lengths"]):
            cx = x + dx / 2
            c.d.line((cx, py0 + 9, cx, py1 - 9), fill=0, width=w)
            if j < s["lengths"] - 1:
                yy = py0 + 9 if i % 2 == 0 else py1 - 9
                c.d.line((cx, yy, cx + dx, yy), fill=0, width=w)
            x += dx
            i += 1
        c.d.line((xs + 2, py1 + 6, xs + 2, py1 + 13, x - 2, py1 + 13, x - 2, py1 + 6), fill=0, width=2)
        c.text((xs + x) / 2, py1 + 17, f"{s['lengths']} × {pool} m {s['name']}", 18, bool(s.get("main")), anchor="m", lo=x0, hi=x1)
        x += gap


def el_track_oval(c, node, box):
    """400 m oval: full laps as tally strokes in the infield, the started lap drawn on the track."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    laps = node["laps"]
    h = min(y1 - y0, (x1 - x0) / 2.2)
    ro = h / 2 - 1
    lw = max(14, h * 0.13)
    rc = ro - lw / 2
    s = min(2.31 * rc, x1 - x0 - 2 * ro - 2)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for g in (0, lw):
        c.d.rounded_rectangle((cx - s / 2 - ro + g, cy - ro + g, cx + s / 2 + ro - g, cy + ro - g), radius=ro - g, outline=0, width=2)

    def at(t):                       # 0..1 along the lane, from the finish line, anticlockwise
        d = t * (2 * s + 2 * math.pi * rc)
        if d < math.pi * rc:
            return (cx + s / 2 + rc * math.sin(d / rc), cy + rc * math.cos(d / rc))
        d -= math.pi * rc
        if d < s:
            return (cx + s / 2 - d, cy - rc)
        d -= s
        if d < math.pi * rc:
            return (cx - s / 2 - rc * math.sin(d / rc), cy - rc * math.cos(d / rc))
        return (cx - s / 2 + d - math.pi * rc, cy + rc)

    frac = laps % 1
    if frac:
        c.d.line([at(frac * i / 80) for i in range(81)], fill=0, width=round(lw - 8), joint="curve")
        e = at(frac)
        _dot(c, e[0], e[1], lw / 2 + 3, 255)
    c.d.line((cx + s / 2, cy + ro - lw - 6, cx + s / 2, cy + ro + 1), fill=0, width=4)
    full = int(laps)
    groups = math.ceil(full / 5)
    tx, ty, th = cx - (groups * 50 - 16) / 2, cy - (ro - lw) * 0.78, (ro - lw) * 0.5
    for j in range(full):
        g, k = divmod(j, 5)
        gx = tx + g * 50
        if k < 4:
            c.d.line((gx + k * 9, ty, gx + k * 9, ty + th), fill=0, width=3)
        else:
            c.d.line((gx - 6, ty + th - 4, gx + 33, ty + 4), fill=0, width=3)
    c.text(cx, ty + th + 6, f"{laps:g} laps", 24, True, anchor="m")
    c.text(cx, ty + th + 36, f"{laps * node.get('lap_m', 400):,.0f} m", 18, anchor="m")


def el_climb_list(c, node, box):
    """One triangle per climb on a shared scale: width is length, height is metres gained."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    cl = node["climbs"]
    band = (x1 - x0) / len(cl)
    base, top = y1 - 70, y0 + 26
    gm, lm = max(k["gain"] for k in cl), max(k["km"] for k in cl)
    for i, k in enumerate(cl):
        w, h = band * 0.78 * k["km"] / lm, (base - top) * k["gain"] / gm
        cx = x0 + band * (i + 0.5)
        pts = [(cx - w / 2, base), (cx + w / 2, base - h), (cx + w / 2, base)]
        c.fill_poly(pts, "black" if k["gain"] == gm else "gray")
        c.d.line(pts + [pts[0]], fill=0, width=2)
        c.text(cx + w / 2, base - h - 25, f"+{k['gain']} m", 18, True, anchor="m", lo=x0 + band * i, hi=x0 + band * (i + 1))
        c.text(cx, base + 3, k["name"], 18, True, anchor="m", maxw=band - 4)
        c.text(cx, base + 25, f"{k['km']} km, {k['gain'] / k['km'] / 10:.1f} %", 18, anchor="m")
        c.text(cx, base + 47, f"at km {k['at']}", 18, anchor="m")
    c.d.line((x0, base, x1, base), fill=0)


def el_as_the_crow_flies(c, node, box):
    """The total distance as a straight line between two cities, with where I was on the way."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    km = node["km"]
    ly = y0 + (y1 - y0) * 0.62
    xa, xb = x0 + 12, x1 - 12
    c.text((x0 + x1) / 2, ly - 96, f"{km:,} km", 56, True, anchor="m")
    c.text(x0, ly - 46, node["from"], 24, True)
    c.text(x1, ly - 46, node["to"], 24, True, anchor="r")
    c.d.line((xa, ly, xb, ly), fill=0, width=4)
    for m in node.get("marks", []):
        x = xa + (xb - xa) * m["km"] / km
        c.d.line((x, ly - 9, x, ly + 9), fill=0, width=2)
        c.text(x, ly + 12, m["text"], 18, True, anchor="m")
        c.text(x, ly + 34, f"{m['km']:,} km", 18, anchor="m")
    _dot(c, xa, ly, 10, 255)
    _dot(c, xb, ly, 10)


def el_route_thumbnail_row(c, node, box):
    """The last routes as small outlines side by side."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rs = node["routes"]
    cw = (x1 - x0) / len(rs)
    for i, r in enumerate(rs):
        bx = x0 + cw * i
        P, _ = _fit(r["points"], (bx, y0, bx + cw, y1 - 50), 14)
        c.d.line(P, fill=0, width=3, joint="curve")
        _dot(c, P[0][0], P[0][1], 6, 255)
        c.text(bx + cw / 2, y1 - 48, r["name"], 18, True, anchor="m", maxw=cw - 6)
        c.text(bx + cw / 2, y1 - 25, r["text"], 18, anchor="m", maxw=cw - 6)
        if i:
            c.vdots(bx, y0, y1, 4)


def el_turnaround_marker(c, node, box):
    """Route with the point furthest from home found by the code and flagged."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    pts = node["points"]
    dist = lambda p: math.hypot(p[0] - pts[0][0], p[1] - pts[0][1])
    far = max(range(len(pts)), key=lambda i: dist(pts[i]))
    right = pts[far][0] >= pts[0][0]
    P, _ = _fit(pts, (x0 + 30, y0 + 24, x1 - 220, y1) if right else (x0 + 220, y0 + 24, x1 - 30, y1), 12)
    R_ = [(a[0] + (b[0] - a[0]) * t / 10, a[1] + (b[1] - a[1]) * t / 10) for a, b in ((P[0], P[far]),) for t in range(11)]
    for q in R_[1:-1]:
        c.d.ellipse((q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2), fill=0)
    c.d.line(P, fill=0, width=3, joint="curve")
    c.d.ellipse((P[0][0] - 15, P[0][1] - 16, P[0][0] + 15, P[0][1] + 13), fill=255)
    _house(c, P[0][0], P[0][1])
    fx, fy = P[far]
    c.d.line((fx, fy, fx, fy - 30), fill=0, width=3)
    c.d.polygon([(fx, fy - 30), (fx + 18 * (1 if right else -1), fy - 23), (fx, fy - 16)], fill=0)
    _dot(c, fx, fy, 5, 255)
    tx = fx + (28 if right else -28)
    c.text(tx, fy - 28, node.get("text", "Turnaround"), 18, True, anchor="l" if right else "r")
    c.text(tx, fy - 5, f"{dist(pts[far]) * node.get('km_per_unit', 1):.1f} km from home", 18, anchor="l" if right else "r")


# ---------------------------------------------------------------- 171 to 180: body

def el_resting_hr_band(c, node, box):
    """My own normal band on a value axis, the last mornings as dots, today as a pointer."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    b, t, hist = node["band"], node["today"], node.get("history", [])
    lo, hi = min(hist + [t, b["from"]]) - 2, max(hist + [t, b["to"]]) + 2
    ya = y1 - 28
    top = ya - 74
    fx = lambda v: x0 + 10 + (x1 - x0 - 20) * (v - lo) / (hi - lo)
    _bar(c, (fx(b["from"]), top, fx(b["to"]), ya), "light")
    c.d.line((x0, ya, x1, ya), fill=0, width=2)
    for v in range(math.ceil(lo), int(hi) + 1):
        c.d.line((fx(v), ya, fx(v), ya + 5), fill=0)
        if v % 2 == 0:
            c.text(fx(v), ya + 5, f"{v} {node.get('unit', '')}" if v + 2 > hi else str(v), anchor="m", lo=x0, hi=x1)
    stack = {}
    dy = min(13, (ya - top - 16) / max(1, max(hist.count(v) for v in hist) - 1)) if hist else 13
    for v in hist:
        k = stack.get(v, 0)
        _dot(c, fx(v), ya - 9 - dy * k, 5 if dy >= 11 else 4)
        stack[v] = k + 1
    c.label((fx(b["from"]) + fx(b["to"])) / 2, top - 25, f"your normal {b['from']} to {b['to']}", lo=x0, hi=x1)
    x = fx(t)
    c.d.line((x, top - 36, x, ya), fill=0, width=2)
    c.d.polygon([(x - 9, ya - 16), (x + 9, ya - 16), (x, ya - 1)], fill=0)
    c.text(x, top - 68, f"today {t}", 24, True, anchor="m", lo=x0, hi=x1)


def el_sick_check(c, node, box):
    """One tile per measure with today's value, my usual range and a mark: check or warning."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    ms = node["measures"]
    gap = 14
    w = (x1 - x0 - gap * (len(ms) - 1)) / len(ms)
    size = 56 if y1 - y0 >= 150 else 32
    for i, m in enumerate(ms):
        bx = x0 + (w + gap) * i
        warn = m.get("state") == "warn"
        c.d.rectangle((bx, y0, bx + w, y1), outline=0, width=3 if warn else 1)
        c.text(bx + 14, y0 + 8, m["name"], 24, maxw=w - 86)
        c.text(bx + 14, y0 + 36, m["value"], size, True)
        c.text(bx + 14 + c.tw(m["value"], size, True) + 8, y0 + 36 + (R.LINE[size] - 34), m.get("unit", ""), 18)
        yy = y0 + 40 + R.LINE[size]
        c.text(bx + 14, yy, m.get("normal", ""), 18, maxw=w - 20)
        c.text(bx + 14, yy + 23, m.get("text", ""), 18, True, maxw=w - 20)
        ix, iy = bx + w - 36, y0 + 34
        if warn:
            c.d.polygon([(ix, iy - 22), (ix - 24, iy + 18), (ix + 24, iy + 18)], fill=0)
            c.d.rectangle((ix - 2, iy - 6, ix + 2, iy + 6), fill=255)
            c.d.rectangle((ix - 2, iy + 10, ix + 2, iy + 14), fill=255)
        else:
            c.d.ellipse((ix - 21, iy - 21, ix + 21, iy + 21), outline=0, width=2)
            c.d.line((ix - 10, iy + 1, ix - 3, iy + 9, ix + 11, iy - 9), fill=0, width=4)


_STRESS = (("rest", 25, "white"), ("low", 50, "light"), ("medium", 75, "gray"), ("high", 101, "black"))


def el_stress_day(c, node, box):
    """Stress over the day as columns; the fill gets darker with the level."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v = node["values"]
    px0, px1, py0, py1 = x0 + 4, x1 - 4, y0 + 28, y1 - 26
    band = (px1 - px0) / len(v)
    for hh in node.get("marks", [0, 6, 12, 18, 24]):
        x = px0 + (px1 - px0) * hh / 24
        c.vdots(x, py0, py1, 5)
        c.text(x, py1 + 3, f"{hh}:00", anchor="m", lo=x0, hi=x1)
    for i, s in enumerate(v):
        if s is not None:
            pat = next(p for _, t, p in _STRESS if s < t)
            _bar(c, (px0 + band * i + 1, py1 - (py1 - py0) * s / 100, px0 + band * (i + 1) - 1, py1), pat)
    c.d.line((px0, py1, px1, py1), fill=0)
    R.legend(c, [(name, _swatch(c, p)) for name, _, p in _STRESS], box)


def el_stress_vs_rest(c, node, box):
    """Two thick bars on one hour scale: time under stress against time at rest."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    left = max(c.tw(r["name"], 24, True) for r in rows) + 16
    vmax = max(sum(p["min"] for p in r["parts"]) for r in rows)
    rh = (y1 - y0 - 26) / len(rows)
    bh = min(48, rh * 0.64)
    fx = lambda m: x0 + left + (x1 - x0 - left - 110) * m / vmax
    for hh in range(0, int(vmax // 60) + 1):
        c.vdots(fx(hh * 60), y0, y1 - 26, 5)
        c.text(fx(hh * 60), y1 - 23, f"{hh} h", anchor="m")
    for i, r in enumerate(rows):
        cy = y0 + rh * (i + 0.5)
        c.text(x0, cy - 16, r["name"], 24, True)
        m = 0
        for p in r["parts"]:
            b = (fx(m), cy - bh / 2, fx(m + p["min"]), cy + bh / 2)
            _bar(c, b, p.get("pattern", "black"))
            if p.get("name") and c.tw(p["name"]) < b[2] - b[0] - 10:
                c.label((b[0] + b[2]) / 2, cy - 13, p["name"])
            m += p["min"]
        c.text(fx(m) + 10, cy - 16, R.fmt(m / 60, "h:mm") + " h", 24, True)


def el_energy_ledger(c, node, box):
    """Two columns on one scale: what was charged and what was spent, each split by cause."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    cols = (("Charged", "+", node["charged"]), ("Spent", "−", node["spent"]))
    vmax = max(sum(p["value"] for p in ps) for _, _, ps in cols)
    py0, py1 = y0 + 34, y1 - 3
    half = (x1 - x0) / 2
    bw = min(84, half * 0.32)
    for k, (name, sign, ps) in enumerate(cols):
        bx = x0 + half * k + 4
        c.text(bx, y0 - 2, f"{name} {sign}{sum(p['value'] for p in ps)}", 24, True)
        y, ly = py1, py1 + 22
        for p in ps:
            hgt = (py1 - py0) * p["value"] / vmax
            _bar(c, (bx, y - hgt, bx + bw, y), p.get("pattern", "gray"))
            ty = min(y - hgt / 2 - 12, ly - 23)
            c.d.line((bx + bw, y - hgt / 2, bx + bw + 10, ty + 13), fill=0)
            c.text(bx + bw + 14, ty, f"{p['name']} {sign}{p['value']}", 18, maxw=half - bw - 22)
            ly, y = ty, y - hgt
        c.d.line((bx - 4, py1, bx + bw + 4, py1), fill=0, width=2)


def el_weight_trend(c, node, box):
    """Daily weights as dots, the 7-day mean as a line, and the rate per week worked out from it."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v = node["values"]
    n = len(v)
    sm = []
    for i in range(n):
        w = [s for s in v[max(0, i - 6):i + 1] if s is not None]
        sm.append(sum(w) / len(w) if w else None)
    weeks = node.get("rate_weeks", 4)
    rate = (sm[-1] - sm[-1 - 7 * weeks]) / weeks
    real = [s for s in v if s is not None]
    lo, hi = math.floor(min(real)), math.ceil(max(real))
    px0, px1, py0, py1 = x0 + 56, x1 - 150, y0 + 6, y1 - 26
    fx = lambda i: px0 + 6 + (px1 - px0 - 12) * i / (n - 1)
    fy = lambda s: py1 - (py1 - py0) * (s - lo) / (hi - lo)
    for t in range(lo, hi + 1):
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, f"{t} kg" if t == hi else str(t), anchor="r")
    c.d.line((px0, py1, px1, py1), fill=0)
    for i, s in enumerate(v):
        if s is not None:
            c.d.ellipse((fx(i) - 3, fy(s) - 3, fx(i) + 3, fy(s) + 3), outline=0)
    c.d.line([(fx(i), fy(s)) for i, s in enumerate(sm) if s is not None], fill=0, width=4, joint="curve")
    for i, name in node.get("x_marks", []):
        c.d.line((fx(i), py1, fx(i), py1 + 4), fill=0)
        c.text(fx(i), py1 + 3, name, anchor="m", lo=x0, hi=x1)
    ey = min(max(fy(sm[-1]), y0 + 40), y1 - 60)
    tx = px1 + 22
    d = 1 if rate > 0.05 else -1 if rate < -0.05 else 0
    if d:
        c.d.polygon([(tx, ey - 30 + 6 * d), (tx + 18, ey - 30 + 6 * d), (tx + 9, ey - 30 - 8 * d)], fill=0)
    else:
        c.d.rectangle((tx, ey - 32, tx + 18, ey - 28), fill=0)
    c.text(tx + 26, ey - 46, ("+" if rate > 0 else "−") + f"{abs(rate):.1f} kg", 24, True)
    c.text(tx, ey - 14, "per week", 18)
    c.text(tx, ey + 9, f"mean now {sm[-1]:.1f}", 18)


_SPOTS = dict(R.BODY, lower_back=(50, 90), calf_l=(36, 170), calf_r=(64, 170), hamstring_l=(41, 128), hamstring_r=(59, 128),
              chest=(50, 56), achilles_l=(36, 186), achilles_r=(64, 186))
_LIMBS = (((31, 44), (21, 98), 9), ((69, 44), (79, 98), 9), ((42, 100), (37, 150), 14), ((37, 150), (35, 192), 11),
          ((58, 100), (63, 150), 14), ((63, 150), (65, 192), 11))
_TORSO = ((30, 38), (70, 38), (64, 106), (36, 106))


def _figure(c, ox, oy, s, back):
    """Outlined figure. Back view: dark head and a spine. Front view: face."""
    f = lambda p: (ox + (p[0] - 50) * s, oy + p[1] * s)
    for grow, col in ((2, 0), (0, 255)):
        t = [f(p) for p in _TORSO]
        c.d.polygon(t, fill=col)
        if grow:
            c.d.line(t + [t[0]], fill=0, width=5, joint="curve")
        for a, b, w in _LIMBS:
            wd = max(4, w * s) + 2 * grow
            a, b = f(a), f(b)
            c.d.line((a[0], a[1], b[0], b[1]), fill=col, width=round(wd))
            for q in (a, b):
                c.d.ellipse((q[0] - wd / 2, q[1] - wd / 2, q[0] + wd / 2, q[1] + wd / 2), fill=col)
    hx, hy = f((50, 18))
    r = 14 * s
    c.d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=0 if back else 255, outline=0, width=2)
    if back:
        c.vdots(ox, oy + 42 * s, oy + 102 * s, 4)
    else:
        for dx in (-5, 5):
            c.d.ellipse((hx + dx * s - 2, hy - 3, hx + dx * s + 2, hy + 1), fill=0)


def el_body_front_back(c, node, box):
    """Front and back view side by side, a ring on the marked spot."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    s = (y1 - y0 - 28) / 198
    for k, side in enumerate(("front", "back")):
        ox = x0 + (x1 - x0) * (0.2 + 0.5 * k)
        _figure(c, ox, y0, s, side == "back")
        c.text(ox, y1 - 24, side.capitalize(), 18, anchor="m")
        for m in node.get("marks", []):
            if m["side"] != side:
                continue
            px, py = _SPOTS[m["part"]]
            if side == "front":
                px = 100 - px              # seen from the front, the left leg is on the right
            x, y, r = ox + (px - 50) * s, y0 + py * s, max(11, 14 * s)
            c.d.ellipse((x - r, y - r, x + r, y + r), outline=0, width=3)
            tx = ox + 44 * s + 16
            c.d.line((x + r, y, tx - 6, y), fill=0)
            c.text(tx, y - 24, m["text"], 18, True, maxw=x1 - tx)
            if m.get("sub"):
                c.text(tx, y - 1, m["sub"], 18, maxw=x1 - tx)


def el_pain_log(c, node, box):
    """One dot per day, its size is the pain I reported; small squares below mark run days."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    d, runs, top = node["days"], node.get("runs", []), node.get("scale", 10)
    left = max(c.tw(node.get(k, "")) for k in ("days_text", "runs_text")) + 14
    x0 += left
    band = (x1 - x0) / len(d)
    rmax = min(band / 2 - 1, (y1 - y0 - 26 - 24 - (22 if runs else 0)) / 2)
    cy = y0 + 24 + rmax + (y1 - y0 - 26 - 24 - 2 * rmax - (22 if runs else 0)) / 2
    c.hdots(x0, x1, cy, 4)
    c.text(x0 - left, cy - 12, node.get("days_text", ""), 18)
    real = [s for s in d if s is not None]
    show = {d.index(max(real)), len(d) - 1 - d[::-1].index(real[-1])}
    for i, s in enumerate(d):
        cx = x0 + band * (i + 0.5)
        if s is None:
            c.d.line((cx - 4, cy, cx + 4, cy), fill=0, width=3)
            continue
        r = max(3, rmax * math.sqrt(s / top))
        _dot(c, cx, cy, r, 0 if s else 255)
        if i in show:
            c.text(cx, cy - r - 25, str(s), 18, True, anchor="m")
        if i in runs:
            c.d.rectangle((cx - 6, cy + rmax + 6, cx + 6, cy + rmax + 18), fill=0)
    if runs:
        c.text(x0 - left, cy + rmax + 1, node.get("runs_text", ""), 18)
    for i, name in node.get("x_marks", []):
        c.text(x0 + band * (i + 0.5), y1 - 23, name, anchor="m", lo=x0, hi=x1)


def el_injury_timeline(c, node, box):
    """Weekly training columns with the reported injury period shaded behind them."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v, inj = node["values"], node["injury"]
    py0, py1 = y0 + 30, y1 - 26
    band = (x1 - x0) / len(v)
    vmax = max(v) * 1.22
    fy = lambda s: py1 - (py1 - py0) * s / vmax
    xa, xb = x0 + band * inj["from"], x0 + band * (inj["to"] + 1)
    c.fill((xa, py0 - 4, xb, py1), "hatched")
    c.d.line((xa, py0 + 4, xa, py0 - 4, xb, py0 - 4, xb, py0 + 4), fill=0, width=2)
    c.label((xa + xb) / 2, y0 - 2, inj["text"], lo=x0, hi=x1, bold=True)
    peak = max(range(inj["from"]), key=lambda i: v[i]) if inj["from"] else None
    for i, s in enumerate(v):
        cx = x0 + band * (i + 0.5)
        inside = inj["from"] <= i <= inj["to"]
        _bar(c, (cx - band * 0.34, fy(s), cx + band * 0.34, py1), "white" if inside else "black" if i == peak else "gray")
        c.label(cx, fy(s) - 25, R.fmt(s, node.get("format")), bold=i == peak)
        c.text(cx, py1 + 3, node["x"][i], 18, anchor="m")
    c.d.line((x0, py1, x1, py1), fill=0)


def el_steps_day(c, node, box):
    """Steps per hour as columns; the dashed line is the hourly rate that reaches the daily goal."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v, goal = node["values"], node["goal"]
    line = goal / node.get("awake_hours", 16)
    top = max([s or 0 for s in v] + [line])
    px0, px1, py0, py1 = x0 + 58, x1 - 4, y0 + 30, y1 - 26
    band = (px1 - px0) / 24
    fy = lambda s: py1 - (py1 - py0) * s / top
    c.text(px0 - 6, fy(top) - 12, f"{top:,.0f}", anchor="r")
    c.hdots(px0, px1, fy(top))
    c.text(px0 - 6, py1 - 14, "0", anchor="r")
    for i, s in enumerate(v):
        if s:
            _bar(c, (px0 + band * i + 2, fy(s), px0 + band * (i + 1) - 2, py1), "black" if s >= line else "gray")
    c.d.line((px0, py1, px1, py1), fill=0)
    c.hdash(px0, px1, fy(line))
    for hh in node.get("marks", [0, 6, 12, 18, 24]):
        x = px0 + band * hh
        c.d.line((x, py1, x, py1 + 4), fill=0)
        c.text(x, py1 + 3, f"{hh}:00", anchor="m", lo=x0, hi=x1)
    R.legend(c, [(f"{line:,.0f} per hour reaches {goal:,}", lambda x, yy: c.hdash(x, x + 24, yy))], box)


ELEMENTS = {"race_segments": el_race_segments, "effort_vs_plan": el_effort_vs_plan, "fastest_kilometre": el_fastest_kilometre,
            "finishing_kick": el_finishing_kick, "fatigue_curve": el_fatigue_curve, "heart_rate_recovery": el_heart_rate_recovery,
            "session_compare_same_route": el_session_compare_same_route, "weekly_long_run": el_weekly_long_run,
            "route_with_elevation": el_route_with_elevation, "route_pace_shaded": el_route_pace_shaded,
            "out_and_back": el_out_and_back, "start_points": el_start_points, "distance_circle": el_distance_circle,
            "loop_counter": el_loop_counter, "pool_lanes": el_pool_lanes, "track_oval": el_track_oval, "climb_list": el_climb_list,
            "as_the_crow_flies": el_as_the_crow_flies, "route_thumbnail_row": el_route_thumbnail_row,
            "turnaround_marker": el_turnaround_marker, "resting_hr_band": el_resting_hr_band, "sick_check": el_sick_check,
            "stress_day": el_stress_day, "stress_vs_rest": el_stress_vs_rest, "energy_ledger": el_energy_ledger,
            "weight_trend": el_weight_trend, "body_front_back": el_body_front_back, "pain_log": el_pain_log,
            "injury_timeline": el_injury_timeline, "steps_day": el_steps_day}


# ---------------------------------------------------------------- example data (made up)

def _shape(n, rx, ry, k=3, wob=0.18, ph=0.0, closed=True):
    """A wobbly loop as route points (x to the right, y down)."""
    ts = [2 * math.pi * i / n for i in range(n + (1 if closed else 0))]
    return [[round(rx * math.cos(t) * (1 + wob * math.sin(k * t + ph)), 2), round(ry * math.sin(t) * (1 + wob * math.cos((k - 1) * t + ph)), 2)] for t in ts]


def _there_and_back(n, length, wave, off=0.12):
    out = [[round(length * i / n, 2), round(wave * math.sin(4.5 * i / n), 2)] for i in range(n + 1)]
    return out + [[x, round(y + off, 2)] for x, y in reversed(out[:-1])]


_EIGHT = [[round(3 * math.sin(2 * math.pi * i / 40), 2), round(2 * math.sin(4 * math.pi * i / 40), 2)] for i in range(41)]
_ELEV = [round(180 + 22 * math.sin(i / 5) + 205 * math.exp(-((i - 28) / 3.5) ** 2) + 140 * math.exp(-((i - 40) / 2.5) ** 2)) for i in range(49)]
_PACE = [342, 338, 330, 318, 306, 300, 298, 301, 304, 312, 330, 340, 345, 350, 356, 368, 376, 380, 372, 358, 348, 344, 340, 338]
_WEIGHT = [round(75.6 - 0.045 * i + 0.35 * math.sin(i * 1.9) + 0.2 * math.cos(i * 0.7), 1) for i in range(42)]
_WEIGHT[9] = _WEIGHT[23] = _WEIGHT[24] = None
_STRESS_DAY = ([12, 10, 14, 11, 9, 12, 15, 10, 13, 11, 12, 16, 14] + [32, 38, 45, 41, 48] + [78, 84, 90, 86, 81, 88, 79] + [42, 38] +
               [58, 64, 70, 61, 55, 66, 62, 57] + [None, None] + [36, 30, 24, 22, 20, 23] + [None] * 5)
_STEPS = [0, 0, 0, 0, 0, 0, 120, 640, 410, 180, 90, 150, 1480, 310, 110, 140, 260, 720, 2650, 1240, 310, 130, None, None]

SPECS = [
    (151, "race_segments", {
        "question": "Where did my race time go?", "frame": TRI("19:10", 22),
        "header": {"label": "OLYMPIC TRIATHLON, 16 AUGUST", "title": "2:47:45, almost half of it on the bike"},
        "content": {"element": "race_segments", "segments": [
            {"name": "Swim", "sec": 1900, "pattern": "hlines"}, {"name": "T1", "sec": 190, "pattern": "black"},
            {"name": "Bike", "sec": 4710, "pattern": "light"}, {"name": "T2", "sec": 125, "pattern": "black"},
            {"name": "Run", "sec": 3140, "pattern": "gray"}]},
        "sentence": "The two transitions cost 5:15 together."}),
    (152, "effort_vs_plan", {
        "question": "Did I do what was planned?", "frame": RUN("19:40", 34),
        "header": {"label": "INTERVALS: PLAN AGAINST DONE", "title": "Four of five reps done, the fifth cut short"},
        "content": {"element": "effort_vs_plan", "step": 10, "rows": [
            {"name": "Plan", "sub": "5 × 4 min", "parts": [{"min": 15, "height": 0.35}] + [{"min": 4, "height": 0.9}, {"min": 2, "height": 0.25}] * 5 + [{"min": 10, "height": 0.35}]},
            {"name": "Done", "sub": "4 × 4 min", "parts": [{"min": 15, "height": 0.35}] + [{"min": 4, "height": 0.9}, {"min": 2, "height": 0.25}] * 4 + [{"min": 2, "height": 0.9}, {"min": 14, "height": 0.3}]}]},
        "sentence": "Rep five ended after 2 minutes, the cool-down was longer."}),
    (153, "fastest_kilometre", {
        "question": "What was my fastest kilometre?", "frame": RUN("18:50", 40),
        "header": {"label": "TODAY'S RUN, 10 KM IN 52:55", "title": "Kilometre 9 was your fastest: 4:52"},
        "content": {"columns": [
            {"weight": 3, "element": "fastest_kilometre", "title": "pace per kilometre, taller is faster",
             "splits": [328, 324, 326, 321, 319, 322, 315, 310, 292, 318]},
            {"element": "number", "title": "Average", "value": "5:18", "unit": "/km", "sub": "26 s slower than km 9"}]},
        "sentence": "You sped up from km 7 and eased off on the last one."}),
    (154, "finishing_kick", {
        "question": "Did I have a finish left?", "frame": RUN("18:50", 40),
        "header": {"label": "THE LAST KILOMETRE OF 10", "title": "Yes: the last 300 m at 4:35 pace"},
        "content": {"element": "finishing_kick", "splits": [320, 318, 319, 317, 318, 320, 319, 316, 314, 297],
                    "last": [320, 318, 315, 310, 302, 295, 288, 280, 275, 271], "average": 316},
        "sentence": "The last kilometre took 4:57, 19 s faster than your average."}),
    (155, "fatigue_curve", {
        "question": "At which repetition did I break?", "frame": RUN("19:40", 30),
        "header": {"label": "8 × 1000 M ON THE TRACK", "title": "Six reps around 4:03, then it broke at rep 7"},
        "content": {"columns": [
            {"weight": 3, "element": "fatigue_curve", "title": "time per rep, dashed: the trend of the reps that held",
             "values": [242, 241, 243, 242, 244, 245, 254, 261]},
            {"element": "number", "title": "Rep 8", "value": "4:21", "sub": "19 s behind rep 1"}]},
        "sentence": "Next time stop after six reps or start 3 s slower."}),
    (156, "heart_rate_recovery", {
        "question": "How quickly did I recover?", "frame": RUN("19:40", 30),
        "header": {"label": "AFTER THE LAST INTERVAL", "title": "Down 33 beats in the first minute: good"},
        "content": {"columns": [
            {"weight": 3, "element": "heart_rate_recovery", "step": 10, "marks": [60, 120],
             "values": [172, 168, 161, 154, 148, 143, 139, 136, 133, 131, 129, 128, 127]},
            {"element": "number", "title": "After 2 min", "value": "127", "unit": "bpm", "sub": "45 below the peak"}]},
        "sentence": "A drop of more than 20 in the first minute is a good sign."}),
    (157, "session_compare_same_route", {
        "question": "Was I faster than usual here?", "frame": RUN("18:50", 40),
        "header": {"label": "RIVER LOOP, 10 KM", "title": "Ahead until km 5, then you lost 42 s"},
        "content": {"element": "session_compare_same_route", "title": "gap to your best run here (12 September, 51:28)",
                    "gap": [0, -4, -7, -9, -6, -2, 5, 14, 25, 34, 42]},
        "sentence": "Today 52:10 against 51:28: the second half cost the time."}),
    (158, "weekly_long_run", {
        "question": "Are my long runs growing?", "frame": RUN("19:40"),
        "header": {"label": "LONGEST RUN OF EACH WEEK", "title": "From 9 to 16 km in twelve weeks"},
        "content": {"element": "weekly_long_run", "values": [9, 10, 11, 8, 12, 13, 14, 10, 14, 15, 16, 16],
                    "x": [f"W{w}" for w in range(36, 48)], "target": {"value": 21.1, "text": "half marathon 21.1 km"}},
        "sentence": "Every fourth week was shorter, as planned. 5 km to go."}),
    (159, "route_with_elevation", {
        "question": "Where on the route were the climbs?", "frame": BIKE("16:20", 35), "fullscreen": True,
        "header": {"label": "SATURDAY RIDE, 62 KM", "title": "Two climbs, both in the second half"},
        "content": {"element": "route_with_elevation", "points": _shape(48, 10, 2.6, 3, 0.16, 0.6), "elevation": _ELEV, "km": 62, "step": 10,
                    "marks": [{"at": 28, "text": "Steinberg"}, {"at": 40, "text": "Vineyard ramp"}]},
        "sentence": "The first 30 km were almost flat, then came the Steinberg."}),
    (160, "route_pace_shaded", {
        "question": "Where was I fast?", "frame": RUN("18:50", 40),
        "header": {"label": "TODAY'S RUN, 8.4 KM", "title": "Fast along the river, slow up the hill"},
        "content": {"columns": [
            {"weight": 3, "element": "route_pace_shaded", "points": _shape(24, 5.2, 2.3, 3, 0.2, 0.4), "pace": _PACE},
            {"weight": 2, "element": "list", "points": [
                {"sign": "dot", "lead": "River:", "text": "around 5:00"},
                {"sign": "dot", "lead": "Hill:", "text": "above 6:00"},
                {"sign": "check", "text": "Even on the way home"}]}]},
        "sentence": "The line is thicker where you ran faster."}),
    (161, "out_and_back", {
        "question": "Was the way back slower?", "frame": RUN("18:50", 40),
        "header": {"label": "OUT AND BACK ALONG THE CANAL, 10 KM", "title": "The way back was 1:35 slower"},
        "content": {"element": "out_and_back", "title": "pace per kilometre: out on top, back below, between them the difference",
                    "out": [318, 315, 312, 314, 311], "back": [322, 328, 333, 338, 344]},
        "sentence": "You lost the most on the final kilometre home: 26 s."}),
    (162, "start_points", {
        "question": "Where do I usually start?", "frame": RUN("19:40"),
        "header": {"label": "WHERE YOUR 64 ACTIVITIES STARTED", "title": "Mostly from home, 14 times from work"},
        "content": {"columns": [
            {"weight": 3, "element": "start_points", "scale": 2, "places": [
                {"name": "Home", "x": 0, "y": 0, "count": 38, "home": True}, {"name": "Work", "x": 3.4, "y": -1.2, "count": 14},
                {"name": "Track", "x": -2.6, "y": 1.3, "count": 7}, {"name": "Lake", "x": 6.4, "y": 1.5, "count": 5}]},
            {"element": "number", "title": "From home", "value": "59", "unit": "%", "sub": "38 of 64 starts"}]},
        "sentence": "The bigger the dot, the more often you started there."}),
    (163, "distance_circle", {
        "question": "How far did I get?", "frame": BIKE("16:20", 35),
        "header": {"label": "TODAY'S RIDE, 84 KM", "title": "36 km from home: as far as Schweinfurt"},
        "content": {"columns": [
            {"weight": 3, "element": "distance_circle", "radius": 36, "bearing": 42, "places": [
                {"name": "Schweinfurt", "km": 36, "bearing": 42}, {"name": "Kitzingen", "km": 17, "bearing": 105},
                {"name": "Ochsenfurt", "km": 16, "bearing": 165}, {"name": "Karlstadt", "km": 23, "bearing": 325},
                {"name": "Marktheidenfeld", "km": 27, "bearing": 262}]},
            {"element": "number", "title": "Furthest point", "value": "36", "unit": "km", "sub": "reached after 1:35 h"}]},
        "sentence": "Everything inside the circle is closer than your turning point."}),
    (164, "loop_counter", {
        "question": "How many laps did I run?", "frame": RUN("18:50", 40),
        "header": {"label": "PARK LOOPS", "title": "Six laps of 1.7 km make 10.2 km"},
        "content": {"element": "loop_counter", "points": _shape(36, 4, 2.2, 2, 0.2, 1.0, closed=False), "rounds": 6, "text": "1.7 km each, 10.2 km",
                    "laps": [552, 548, 545, 547, 541, 530]},
        "sentence": "The last lap was the fastest: 8:50."}),
    (165, "pool_lanes", {
        "question": "How many lengths was that?", "frame": TRI("20:05", 36),
        "header": {"label": "SWIM IN THE 25 M POOL", "title": "40 lengths: 1,000 m in three sets"},
        "content": {"element": "pool_lanes", "pool": 25, "sets": [
            {"name": "easy", "lengths": 8}, {"name": "steady", "lengths": 24, "main": True}, {"name": "easy", "lengths": 8}]},
        "sentence": "Each stroke is one length, the thick ones are the main set."}),
    (166, "track_oval", {
        "question": "How far on the track?", "frame": RUN("19:40", 34),
        "header": {"label": "TRACK SESSION", "title": "12.5 laps: exactly 5 km"},
        "content": {"columns": [
            {"weight": 3, "element": "track_oval", "laps": 12.5, "lap_m": 400},
            {"element": "number", "title": "Time", "value": "24:10", "sub": "1:56 per lap on average"}]},
        "sentence": "You stopped on the far side, half a lap after the line."}),
    (167, "climb_list", {
        "question": "Which climbs were in there?", "frame": BIKE("16:20", 35),
        "header": {"label": "TODAY'S RIDE, 86 KM", "title": "Four climbs, 890 m of climbing in total"},
        "content": {"element": "climb_list", "climbs": [
            {"name": "Steinberg", "gain": 310, "km": 4.2, "at": 23}, {"name": "Mill hill", "gain": 140, "km": 2.1, "at": 38},
            {"name": "Forest road", "gain": 260, "km": 5.6, "at": 52}, {"name": "Vineyard ramp", "gain": 180, "km": 1.9, "at": 71}]},
        "sentence": "The steepest came last: 9.5 % over 1.9 km."}),
    (168, "as_the_crow_flies", {
        "question": "How far have I run this year?", "frame": RUN("19:40"),
        "header": {"label": "YOUR RUNNING YEAR SO FAR", "title": "As far as from Munich to Barcelona"},
        "content": {"element": "as_the_crow_flies", "from": "Munich", "to": "Barcelona", "km": 1060, "marks": [
            {"km": 250, "text": "end of March"}, {"km": 540, "text": "end of June"}, {"km": 850, "text": "end of September"}]},
        "sentence": "At this rate you reach about 1,180 km by New Year."}),
    (169, "route_thumbnail_row", {
        "question": "Which routes did I run?", "frame": RUN("19:40"),
        "header": {"label": "YOUR LAST FIVE RUNS", "title": "Five runs on four different routes"},
        "content": {"element": "route_thumbnail_row", "routes": [
            {"name": "Thu 12 Nov", "text": "River, 8.2 km", "points": _shape(30, 3, 2, 3, 0.2, 0.4)},
            {"name": "Sat 14 Nov", "text": "Canal, 14.0 km", "points": _there_and_back(14, 6, 1.2, 0.25)},
            {"name": "Mon 16 Nov", "text": "Park, 5.1 km", "points": _shape(30, 2.2, 2.2, 2, 0.12, 2.0)},
            {"name": "Wed 18 Nov", "text": "River, 8.2 km", "points": _shape(30, 3, 2, 3, 0.2, 0.4)},
            {"name": "Thu 19 Nov", "text": "Hills, 9.6 km", "points": _EIGHT}]},
        "sentence": "Thursday last week and Wednesday were the same river loop."}),
    (170, "turnaround_marker", {
        "question": "Where did I turn around?", "frame": RUN("12:30", 44),
        "header": {"label": "SUNDAY LONG RUN, 11.6 KM", "title": "You turned around 5.4 km from home"},
        "content": {"element": "turnaround_marker", "points": _there_and_back(16, 7, 0.9, 0.14), "km_per_unit": 0.762, "text": "Turnaround at the weir"},
        "sentence": "That is the straight line. The route was 5.8 km each way."}),
    (171, "resting_hr_band", {
        "question": "Is my resting heart rate normal?", "frame": RUN("07:05", 58),
        "header": {"label": "RESTING HEART RATE", "title": "55 today: 4 above your normal range"},
        "content": {"element": "resting_hr_band", "title": "each dot is one of the last 30 mornings",
                    "band": {"from": 46, "to": 51}, "today": 55, "unit": "bpm",
                    "history": [48, 47, 49, 48, 50, 46, 48, 49, 47, 48, 51, 49, 48, 47, 50, 49, 48, 46, 47, 49, 50, 48, 49, 47, 52, 48, 49, 50, 51, 53]},
        "sentence": "One high morning is no alarm. Look again tomorrow."}),
    (172, "sick_check", {
        "question": "Am I getting ill?", "frame": RUN("07:05", 41),
        "header": {"label": "INFECTION CHECK", "title": "Two of three signs are raised: rest today"},
        "content": {"element": "sick_check", "measures": [
            {"name": "Resting pulse", "value": "55", "unit": "bpm", "normal": "usual 46 to 51", "text": "4 above", "state": "warn"},
            {"name": "Breathing", "value": "15.8", "unit": "/min", "normal": "usual 13.0 to 14.5", "text": "1.3 above", "state": "warn"},
            {"name": "Sleep", "value": "7:10", "unit": "h", "normal": "usual 6:45 to 7:45", "text": "normal", "state": "ok"}]},
        "sentence": "If both are still high tomorrow, skip the tempo run too."}),
    (173, "stress_day", {
        "question": "When was I stressed today?", "frame": RUN("21:30", 28),
        "header": {"label": "STRESS TODAY", "title": "High from 9:00 to 12:30, calm in the evening"},
        "content": {"element": "stress_day", "values": _STRESS_DAY},
        "sentence": "The gap at 17:30 is your run: no stress is measured then."}),
    (174, "stress_vs_rest", {
        "question": "Did I get any rest today?", "frame": RUN("21:30", 28),
        "header": {"label": "STRESS AGAINST REST, AWAKE HOURS", "title": "6:10 h stressed, only 1:35 h at rest"},
        "content": {"element": "stress_vs_rest", "rows": [
            {"name": "Stressed", "parts": [{"name": "low", "min": 150, "pattern": "light"}, {"name": "medium", "min": 130, "pattern": "gray"},
                                           {"name": "high", "min": 90, "pattern": "black"}]},
            {"name": "Resting", "parts": [{"min": 95, "pattern": "hlines"}]}]},
        "sentence": "Four times more stress than rest. Keep the evening calm."}),
    (175, "energy_ledger", {
        "question": "Where did my energy go?", "frame": RUN("21:30", 31),
        "header": {"label": "ENERGY LEDGER", "title": "Charged 62, spent 48: 31 left tonight"},
        "content": {"columns": [
            {"weight": 3, "element": "energy_ledger",
             "charged": [{"name": "Sleep", "value": 55, "pattern": "black"}, {"name": "Nap", "value": 7, "pattern": "gray"}],
             "spent": [{"name": "Work", "value": 19, "pattern": "light"}, {"name": "Run", "value": 22, "pattern": "hatched"},
                       {"name": "Evening", "value": 7, "pattern": "dots"}]},
            {"element": "number", "title": "Energy now", "value": "31", "sub": "17 last night + 62 − 48"}]},
        "sentence": "The run was the biggest single cost today."}),
    (176, "weight_trend", {
        "question": "Am I gaining or losing?", "frame": RUN("07:05", 58),
        "header": {"label": "WEIGHT, LAST SIX WEEKS", "title": "Losing about 0.3 kg per week"},
        "content": {"element": "weight_trend", "values": _WEIGHT, "rate_weeks": 4,
                    "x_marks": [[0, "10 Oct"], [14, "24 Oct"], [28, "7 Nov"], [41, "20 Nov"]]},
        "sentence": "Dots are single mornings, the line is the 7-day mean."}),
    (177, "body_front_back", {
        "question": "Where does it hurt?", "frame": RUN("19:40", 34),
        "header": {"label": "YOU SAID: MY LEFT CALF HURTS", "title": "Is this the spot?"},
        "content": {"columns": [
            {"weight": 3, "element": "body_front_back", "marks": [{"side": "back", "part": "calf_l", "text": "left calf", "sub": "back side"}]},
            {"weight": 2, "element": "buttons", "options": [{"button": 1, "text": "Yes, save it", "highlight": True}, {"button": 2, "text": "Other spot"}]}]},
        "sentence": "Press 1 to save it or 2 to choose another spot."}),
    (178, "pain_log", {
        "question": "Is my shin getting better?", "frame": RUN("19:40"),
        "header": {"label": "SHIN PAIN, LAST THREE WEEKS", "title": "Yes: from 6 down to 1 in two weeks"},
        "content": {"element": "pain_log", "title": "dot size is the pain you reported (0 to 10), a dash means no report",
                    "days": [2, 3, None, 5, 6, 6, 5, None, 4, 4, 3, 3, None, 3, 2, 2, 2, None, 1, 1, 1], "scale": 10,
                    "runs": [0, 1, 3, 15, 18], "runs_text": "runs", "days_text": "pain",
                    "x_marks": [[0, "31 Oct"], [7, "7 Nov"], [14, "14 Nov"], [20, "20 Nov"]]},
        "sentence": "The two easy runs this week did not make it worse."}),
    (179, "injury_timeline", {
        "question": "What led up to it?", "frame": RUN("19:40"),
        "header": {"label": "BEFORE THE SHIN PAIN", "title": "From 26 to 40 km in two weeks, then the pain"},
        "content": {"element": "injury_timeline", "title": "kilometres per week", "values": [24, 26, 25, 26, 34, 40, 41, 18, 8, 10, 15, 18],
                    "x": [f"W{w}" for w in range(36, 48)], "injury": {"from": 6, "to": 9, "text": "shin pain reported"}},
        "sentence": "The jump of 54 % came right before the first report."}),
    (180, "steps_day", {
        "question": "When did I move today?", "frame": RUN("21:30", 28),
        "header": {"label": "STEPS TODAY", "title": "8,940 steps: lunch walk and a long evening walk"},
        "content": {"element": "steps_day", "values": _STEPS, "goal": 10000, "awake_hours": 16},
        "sentence": "A ten-minute walk now would close the gap to 10,000."}),
]
