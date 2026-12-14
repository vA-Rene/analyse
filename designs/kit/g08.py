"""Kit ideas 211 to 240: weather and surroundings, text, explanation and decision."""
import math
import render as R
from _common import RUN, BIKE, TRI, F


# ---------------------------------------------------------------- helpers

def _deg(v):
    return ("−" if v < 0 else "") + f"{abs(v):.0f}°"


def _fit(c, t, w, h, sizes=(24, 18), bold=False):
    for s in sizes:
        lines = c.wrap(t, s, w, bold)
        if len(lines) * R.LINE[s] <= h + 2 and max(c.tw(l, s, bold) for l in lines) <= w:
            return s, lines
    c.warn.append(f"text does not fit: “{t[:40]}”")
    return s, lines


def _para(c, t, box, sizes=(24, 18), bold=False, fill=0, center=True, middle=True):
    """Wrapped text in a box, in the largest size that fits."""
    x0, y0, x1, y1 = box
    s, lines = _fit(c, t, x1 - x0, y1 - y0, sizes, bold)
    y = y0 + (max(0, y1 - y0 - len(lines) * R.LINE[s]) / 2 if middle else 0)
    for l in lines:
        c.text((x0 + x1) / 2 if center else x0, y, l, s, bold, anchor="m" if center else "l", fill=fill)
        y += R.LINE[s]
    return y


def _sun(c, cx, cy, s):
    r = s * 0.2
    for k in range(8):
        a, b = R.pol(cx, cy, r + s * 0.07, k * 45), R.pol(cx, cy, r + s * 0.2, k * 45)
        c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=2)
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255, outline=0, width=2)


def _cloud(c, cx, cy, s):
    for grow, fill in ((0, 0), (-2, 255)):
        for dx, dy, r in ((-0.24, 0.1, 0.19), (0.24, 0.1, 0.19), (-0.02, -0.08, 0.27)):
            rr = r * s + grow
            c.d.ellipse((cx + dx * s - rr, cy + dy * s - rr, cx + dx * s + rr, cy + dy * s + rr), fill=fill)
        c.d.rectangle((cx - 0.24 * s, cy + 0.1 * s, cx + 0.24 * s, cy + 0.29 * s + grow), fill=fill)


def _sym(c, kind, cx, cy, s):
    """Weather symbol: sun, partly, cloud, rain, snow."""
    if kind == "sun":
        _sun(c, cx, cy, s)
    elif kind == "partly":
        _sun(c, cx + 0.16 * s, cy - 0.14 * s, s * 0.8)
        _cloud(c, cx - 0.08 * s, cy + 0.1 * s, s * 0.8)
    else:
        _cloud(c, cx, cy - (0 if kind == "cloud" else 0.1 * s), s)
        for k in (-1, 0, 1):
            x = cx + k * 0.2 * s
            if kind == "rain":
                c.d.line((x + 0.04 * s, cy + 0.27 * s, x - 0.06 * s, cy + 0.47 * s), fill=0, width=2)
            elif kind == "snow":
                c.d.ellipse((x - 2, cy + 0.34 * s - 2, x + 2, cy + 0.34 * s + 2), fill=0)


def _icon(c, kind, cx, cy, s):
    """Small drawing for a step: easy, steady, hard (rising bars), heart, clock, bolt."""
    if kind in ("easy", "steady", "hard"):
        k = ("easy", "steady", "hard").index(kind) + 1
        for i, hgt in enumerate((0.35, 0.65, 0.95)):
            b = (cx + (i - 1.5) * s * 0.3 + 2, cy + s / 2 - s * hgt, cx + (i - 0.5) * s * 0.3 - 2, cy + s / 2)
            c.d.rectangle(b, fill=0 if i < k else 255, outline=0, width=2)
    elif kind == "heart":
        for dx in (-0.22, 0.22):
            c.d.ellipse((cx + (dx - 0.25) * s, cy - 0.42 * s, cx + (dx + 0.25) * s, cy + 0.08 * s), fill=0)
        c.d.polygon([(cx - 0.45 * s, cy - 0.08 * s), (cx + 0.45 * s, cy - 0.08 * s), (cx, cy + 0.48 * s)], fill=0)
    elif kind == "clock":
        r = s * 0.46
        c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0, width=3)
        c.d.line((cx, cy - r * 0.7, cx, cy, cx + r * 0.5, cy + r * 0.3), fill=0, width=3)
    else:
        c.d.polygon([(cx + px * s, cy + py * s) for px, py in
                     ((0.1, -0.5), (-0.3, 0.08), (-0.02, 0.08), (-0.12, 0.5), (0.3, -0.12), (0.02, -0.12))], fill=0)


def _sign(c, kind, cx, cy, r=11):
    """plus, minus (bars), check (in a ring), cross, next (arrow)."""
    if kind in ("plus", "minus"):
        c.d.rectangle((cx - r, cy - 2, cx + r, cy + 2), fill=0)
        if kind == "plus":
            c.d.rectangle((cx - 2, cy - r, cx + 2, cy + r), fill=0)
    elif kind == "check":
        c.d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), outline=0, width=2)
        c.check(cx - r * 0.7, cy - r * 0.7, r * 1.4)
    elif kind == "cross":
        c.d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), fill=0)
        c.d.rectangle((cx - r * 0.6, cy - 2, cx + r * 0.6, cy + 2), fill=255)
    else:
        c.d.line((cx - r - 3, cy, cx + r - 4, cy), fill=0, width=4)
        c.d.polygon([(cx + r + 4, cy), (cx + r - 9, cy - 9), (cx + r - 9, cy + 9)], fill=0)


def _bracket(c, xa, xb, y, text, lo, hi):
    c.d.line((xa, y + 6, xa, y, xb, y, xb, y + 6), fill=0, width=2)
    c.label((xa + xb) / 2, y - 24, text, lo=lo, hi=hi, bold=True)


# ---------------------------------------------------------------- weather

def el_hourly_strip(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    hrs, temp, rain = node["hours"], node["temp"], node["rain"]
    band = (x1 - x0) / len(hrs)
    yl = y1 - 24
    mid = y0 + (yl - y0) * 0.5
    lo, hi = min(temp), max(temp)
    ft = lambda v: mid - 10 - (mid - 36 - y0) * (v - lo) / ((hi - lo) or 1)
    rmax = max(max(rain), node.get("rain_max", 1.5))
    fr = lambda v: yl - (yl - mid - 24) * v / rmax
    pts = [(x0 + band * (i + 0.5), ft(v)) for i, v in enumerate(temp)]
    c.d.line(pts, fill=0, width=2)
    for i, (x, y) in enumerate(pts):
        if i:
            c.vdots(x0 + band * i, mid, yl, 4)
        c.d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=0)
        c.text(x, y - 27, _deg(temp[i]), 18, True, anchor="m")
        if rain[i] > 0:
            b = (x - band * 0.3, fr(rain[i]), x + band * 0.3, yl)
            c.fill(b, "black")
            c.text(x, b[1] - 23, f"{rain[i]:.1f}", 18, anchor="m")
        c.text(x, yl + 2, hrs[i], 18, anchor="m")
    c.d.line((x0, yl, x1, yl), fill=0, width=2)


def el_week_forecast(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days = node["days"]
    cw = (x1 - x0) / len(days)
    s = min(cw * 0.62, y1 - y0 - 88)
    top = y0 + (y1 - y0 - 88 - s) / 2
    for i, d in enumerate(days):
        cx = x0 + cw * (i + 0.5)
        if d.get("highlight"):
            c.d.rectangle((x0 + cw * i + 3, y0, x0 + cw * (i + 1) - 3, y1), outline=0, width=3)
        elif i and not days[i - 1].get("highlight"):
            c.vdots(x0 + cw * i, y0 + 6, y1 - 6, 4)
        c.text(cx, top + 4, d["day"], 18, True, anchor="m")
        _sym(c, d["sym"], cx, top + 30 + s / 2, s)
        c.text(cx, top + 32 + s, _deg(d["high"]), 24, True, anchor="m")
        c.text(cx, top + 62 + s, _deg(d["low"]), 18, anchor="m")


def el_rain_radar_bars(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vals, step, levels = node["values"], node.get("step_min", 5), node.get("levels", [])
    left = max([c.tw(l["name"]) for l in levels] + [0]) + 10
    px0, px1, py0, py1 = x0 + left, x1 - 34, y0 + 28, y1 - 26
    vmax = max(max(vals) * 1.08, node.get("max", 3))
    fy = lambda v: py1 - (py1 - py0) * v / vmax
    band = (px1 - px0) / len(vals)
    for l in levels:
        c.hdots(px0, px1, fy(l["value"]), 4)
        c.text(px0 - 6, fy(l["value"]) - 12, l["name"], 18, anchor="r")
    run = []
    for i, v in enumerate(vals + [1]):
        if i < len(vals) and v > 0:
            c.d.rectangle((px0 + band * i + 2, fy(v), px0 + band * (i + 1) - 2, py1), fill=0)
        if v <= 0:
            run.append(i)
            continue
        if len(run) >= 3:
            xa, xb = px0 + band * run[0], px0 + band * (run[-1] + 1)
            c.fill((xa, py0, xb, py1), "light")
            _bracket(c, xa + 1, xb - 1, py0 - 4, f"dry for {len(run) * step} min", x0, x1)
        run = []
    c.d.line((px0, py1, px1, py1), fill=0, width=2)
    for i in range(0, len(vals) + 1, round(30 / step)):
        x = px0 + band * i
        c.d.line((x, py1, x, py1 + 5), fill=0, width=2)
        c.text(x, py1 + 4, "now" if i == 0 else f"+{i * step} min", 18, anchor="m", lo=x0, hi=x1)


def el_feels_like(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    lo, hi, a, f = node["min"], node["max"], node["air"], node["feels"]
    cy, bh = (y0 + y1) / 2, 28
    fx = lambda v: x0 + 24 + (x1 - x0 - 48) * (v - lo) / (hi - lo)
    c.fill((fx(min(a, f)), cy - bh / 2, fx(max(a, f)), cy + bh / 2), "hatched")
    c.d.rectangle((fx(lo), cy - bh / 2, fx(hi), cy + bh / 2), outline=0, width=2)
    for v in range(lo, hi + 1, node.get("step", 5)):
        t = _deg(v)
        w = c.tw(t)
        c.d.rectangle((fx(v) - w / 2 - 3, cy - 10, fx(v) + w / 2 + 3, cy + 11), fill=255)
        c.text(fx(v), cy - 12, t, 18, anchor="m")
    x = fx(a)
    c.d.polygon([(x - 9, cy - bh / 2 - 15), (x + 9, cy - bh / 2 - 15), (x, cy - bh / 2 - 1)], fill=0)
    c.text(x, cy - bh / 2 - 48, f"{_deg(a)} {node.get('air_text', 'air')}", 24, True, anchor="m", lo=x0, hi=x1)
    x = fx(f)
    c.d.polygon([(x - 9, cy + bh / 2 + 15), (x + 9, cy + bh / 2 + 15), (x, cy + bh / 2 + 1)], fill=0)
    c.text(x, cy + bh / 2 + 16, f"{_deg(f)} {node.get('feels_text', 'feels like')}", 24, True, anchor="m", lo=x0, hi=x1)


def el_wind_rose(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vals = node["values"]
    n = len(vals)
    r = min(x1 - x0, y1 - y0) / 2 - 22
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    vmax = node.get("max", max(vals))
    for f in (0.5, 1.0):
        for a in range(0, 360, 4):
            p = R.pol(cx, cy, r * f, a)
            c.d.point(p, fill=0)
    for a, t in ((0, "N"), (90, "E"), (180, "S"), (270, "W")):
        p, q = R.pol(cx, cy, r + 13, a), R.pol(cx, cy, r, a)
        c.d.line((cx, cy, q[0], q[1]), fill=0)
        c.text(p[0], p[1] - 13, t, 18, True, anchor="m")
    half = 360 / n * 0.36
    for i, v in enumerate(vals):
        if v <= 0:
            continue
        p = [(cx, cy)] + [R.pol(cx, cy, max(4, r * v / vmax), 360 * i / n + half * k / 4) for k in range(-4, 5)]
        c.fill_poly(p, "black" if v == max(vals) else "gray")
        c.d.polygon([(round(a), round(b)) for a, b in p], outline=0)
    c.d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=0)


def el_daylight_bar(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    up, down = node["sunrise"], node["sunset"]
    dawn, dusk = node.get("dawn", up), node.get("dusk", down)
    fx = lambda h: x0 + 4 + (x1 - x0 - 8) * h / 24
    bh = min(y1 - y0 - 58, 96)
    by0 = y0 + 30 + (y1 - y0 - 58 - bh) / 2
    by1 = by0 + bh
    for a, b, pat in ((0, dawn, "black"), (dawn, up, "gray"), (down, dusk, "gray"), (dusk, 24, "black")):
        c.fill((fx(a), by0, fx(b), by1), pat)
    c.d.rectangle((fx(0), by0, fx(24), by1), outline=0, width=2)
    my = (by0 + by1) / 2
    c.text(fx((up + down) / 2), my - 16, f"{R.fmt(down - up, 'h:mm')} h {node.get('text', 'of light')}", 24, True, anchor="m")
    for a, b in ((0, dawn), (dusk, 24)):
        if fx(b) - fx(a) > c.tw("night") + 12:
            c.text(fx((a + b) / 2), my - 13, "night", 18, anchor="m", fill=255)
    for t, name in ((up, "sunrise"), (down, "sunset")):
        c.d.line((fx(t), by0 - 6, fx(t), by1), fill=0, width=2)
        c.label(fx(t), by0 - 30, f"{name} {R.fmt(t, 'clock')}", lo=x0, hi=x1, bold=True)
    for t in (0, 6, 12, 18, 24):
        c.d.line((fx(t), by1, fx(t), by1 + 5), fill=0)
        c.text(fx(t), by1 + 5, f"{t}:00", 18, anchor="m", lo=x0, hi=x1)
    if node.get("now") is not None:
        x = fx(node["now"])
        c.d.polygon([(x - 9, by0 - 13), (x + 9, by0 - 13), (x, by0 + 1)], fill=0)
        c.label(x, by0 - 36, "now", lo=x0, hi=x1)


def el_sun_times_year(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    mon, up, down = node["months"], node["sunrise"], node["sunset"]
    n, ymin, ymax = len(mon), node.get("from", 4), node.get("to", 22)
    px0, px1, py0, py1 = x0 + 52, x1 - 6, y0 + 4, y1 - 26
    fx = lambda i: px0 + (px1 - px0) * (i + 0.5) / n
    fy = lambda h: py0 + (py1 - py0) * (h - ymin) / (ymax - ymin)
    pos = lambda m: mon.index(m["month"]) + (m["day"] - 15) / 30

    def at(vals, i):
        i = max(0, min(n - 1, i))
        k = int(i)
        return vals[k] + (vals[min(k + 1, n - 1)] - vals[k]) * (i - k)
    U = [(px0, fy(up[0]))] + [(fx(i), fy(v)) for i, v in enumerate(up)] + [(px1, fy(up[-1]))]
    D = [(px0, fy(down[0]))] + [(fx(i), fy(v)) for i, v in enumerate(down)] + [(px1, fy(down[-1]))]
    c.fill((px0, py0, px1, py1), "gray")
    c.fill_poly(U + D[::-1], "white")
    c.d.line(U, fill=0, width=3)
    c.d.line(D, fill=0, width=3)
    c.d.rectangle((px0, py0, px1, py1), outline=0)
    for t in node.get("marks", [6, 12, 18]):
        c.d.line((px0 - 5, fy(t), px0, fy(t)), fill=0)
        c.text(px0 - 8, fy(t) - 12, R.fmt(t, "clock"), 18, anchor="r")
    for i, m in enumerate(mon):
        c.text(fx(i), py1 + 3, m, 18, anchor="m")
    k = max(range(n), key=lambda i: down[i] - up[i])
    c.label(fx(k), fy(up[k]) + 6, "sunrise")
    c.label(fx(k), fy(down[k]) - 30, "sunset")
    ln = node.get("line")
    if ln:
        c.hdash(px0, px1, fy(ln["value"]))
        c.label(px1 - 8, fy(ln["value"]) - 25, ln["text"], anchor="r")
    if node.get("today"):
        x = fx(pos(node["today"]))
        c.d.line((x, py0, x, py1), fill=0, width=2)
        c.label(x + 6, fy(12) - 10, "today", anchor="l", bold=True)
    for m in node.get("events", []):
        x, y = fx(pos(m)), fy(at(down, pos(m)))
        c.d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=255, outline=0, width=3)
        c.label(x - 12, y - 30, m["text"], anchor="r", lo=x0, hi=x1, bold=True)


def el_best_window(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a = node["axis"]
    fx = lambda h: x0 + 6 + (x1 - x0 - 12) * (h - a["from"]) / (a["to"] - a["from"])
    by0 = y0 + 38
    by1 = min(y1 - 62, by0 + 84)
    names = {}
    for s in node["segments"]:
        c.fill((fx(s["from"]), by0, fx(s["to"]), by1), s.get("pattern", "white"))
        if s.get("name"):
            names[s["name"]] = s.get("pattern", "white")
    c.d.rectangle((fx(a["from"]), by0, fx(a["to"]), by1), outline=0)
    for t in a.get("marks", []):
        c.d.line((fx(t), by1, fx(t), by1 + 5), fill=0)
        c.text(fx(t), by1 + 8, R.fmt(t, "clock"), 18, anchor="m", lo=x0, hi=x1)
    for w in node["windows"]:
        b = (fx(w["from"]) - 2, by0 - 8, fx(w["to"]) + 2, by1 + 8)
        c.d.rectangle(b, outline=0, width=5 if w.get("best") else 2)
        c.label((b[0] + b[2]) / 2, y0 + 2, w["text"], lo=x0, hi=x1, bold=bool(w.get("best")))
    if node.get("now") is not None:
        x = fx(node["now"])
        c.d.polygon([(x - 8, by0 - 12), (x + 8, by0 - 12), (x, by0)], fill=0)
        c.label(x, y0 + 2, "now", lo=x0, hi=x1)
    x = x0 + 6
    for name, pat in names.items():
        c.fill((x, y1 - 20, x + 24, y1 - 4), pat)
        c.d.rectangle((x, y1 - 20, x + 24, y1 - 4), outline=0)
        c.text(x + 30, y1 - 24, name, 18)
        x += 30 + c.tw(name) + 24


def el_heat_warning(c, node, box):
    lim, vals, x = node["limit"], node["values"], node["x"]
    hot = [i for i, v in enumerate(vals) if v >= lim]
    ann = [{"type": "threshold", "value": lim, "text": node.get("limit_text", f"limit {lim}°")}]
    if hot:
        ann.append({"type": "range", "from": hot[0], "to": hot[-1], "pattern": "hatched",
                    "text": f"{node.get('text', 'too hot')}: {x[hot[0]]} to {x[hot[-1]]}"})
    lo = math.floor(min(vals) / 5) * 5
    hi = math.ceil(max(vals) / 5) * 5
    R.el_line(c, {"title": node.get("title"), "x": x, "x_show": node.get("x_show"), "series": [{"values": vals}],
                  "y": {"min": lo, "max": hi + 1, "marks": list(range(lo, hi + 1, 5)), "format": "{:.0f}°"}, "annotate": ann}, box)


def el_ice_warning(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    x, vals = node["x"], node["values"]
    px0, px1, py0, py1 = x0 + 40, x1 - 6, y0 + 30, y1 - 26
    vmin, vmax = min(vals + [0]) - 0.6, max(vals + [0]) + 0.4
    fy = lambda v: py1 - (py1 - py0) * (v - vmin) / (vmax - vmin)
    band = (px1 - px0) / len(vals)
    for t in range(math.ceil(vmin), math.floor(vmax) + 1):
        if t % node.get("step", 2) == 0:
            c.hdots(px0, px1, fy(t), 4)
            c.text(px0 - 6, fy(t) - 12, _deg(t), 18, t == 0, anchor="r")
    cold = [i for i, v in enumerate(vals) if v < 0]
    for i, v in enumerate(vals):
        b = (px0 + band * i + band * 0.14, min(fy(v), fy(0)), px0 + band * (i + 1) - band * 0.14, max(fy(v), fy(0)))
        c.fill(b, "black" if v < 0 else "light")
        c.d.rectangle([round(k) for k in b], outline=0)
        if i % node.get("every", 3) == 0:
            c.text(px0 + band * (i + 0.5), py1 + 3, x[i], 18, anchor="m")
    c.d.line((px0, fy(0), px1, fy(0)), fill=0, width=3)
    if cold:
        _bracket(c, px0 + band * cold[0], px0 + band * (cold[-1] + 1), py0 - 4,
                 f"{node.get('text', 'below zero')}: {x[cold[0]]} to {x[cold[-1]]}", x0, x1)
        low = vals.index(min(vals))
        c.label(px0 + band * (low + 0.5), fy(0) - 25, _deg(vals[low]), bold=True)


PARTS = {"head": (50, 16), "torso": (56, 66), "hands": (77, 96), "legs": (62, 140), "feet": (72, 192)}


def el_clothing_figure(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    layers = sorted(node["layers"], key=lambda l: PARTS[l["part"]][1])
    worn = {l["part"] for l in layers}
    s = (y1 - y0 - 8) / 200
    P = lambda p: (x0 + 12 + p[0] * s, y0 + 4 + p[1] * s)
    w = max(5, round(9 * s))
    for pts, part in ((((44, 104), (37, 150), (33, 190)), "legs"), (((56, 104), (63, 150), (67, 190)), "legs"),
                      (((38, 44), (24, 94)), "torso"), (((62, 44), (76, 94)), "torso")):
        c.d.line([P(p) for p in pts], fill=0, width=w if part in worn else 2, joint="curve")
    body = [P(p) for p in ((35, 38), (65, 38), (61, 108), (39, 108))]
    c.fill_poly(body, "hatched" if "torso" in worn else "white")
    c.d.line(body + [body[0]], fill=0, width=2)
    hx, hy = P((50, 18))
    c.d.ellipse((hx - 14 * s, hy - 14 * s, hx + 14 * s, hy + 14 * s), fill=255, outline=0, width=2)
    if "head" in worn:
        c.d.pieslice((hx - 14 * s, hy - 14 * s, hx + 14 * s, hy + 14 * s), 180, 360, fill=0)
    for p in ((24, 96), (76, 96)):
        q, r = P(p), (7 if "hands" in worn else 4) * max(s, 0.8)
        c.d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=0 if "hands" in worn else 255, outline=0, width=2)
    for p, d in (((33, 192), -12), ((67, 192), 12)):
        q = P(p)
        c.d.line((q[0], q[1], q[0] + d * s, q[1]), fill=0, width=w if "feet" in worn else 3)
    tx = x0 + 12 + 100 * s + 44
    rh = (y1 - y0) / len(layers)
    for k, l in enumerate(layers):
        a, ly = P(PARTS[l["part"]]), y0 + rh * (k + 0.5)
        c.d.line((a[0], a[1], tx - 34, ly, tx - 8, ly), fill=0)
        c.d.ellipse((a[0] - 4, a[1] - 4, a[0] + 4, a[1] + 4), fill=255, outline=0, width=2)
        c.text(tx, ly - 16, l["text"], 24, True, maxw=x1 - tx)
        if l.get("sub"):
            c.text(tx + c.tw(l["text"] + "  ", 24, True), ly - 10, l["sub"], 18, maxw=x1 - tx - c.tw(l["text"] + "  ", 24, True))


def el_headwind_route(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    pts, wf = node["points"], node["wind_from"]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    ax0 = x0 + 104
    s = min((x1 - ax0 - 24) / ((max(xs) - min(xs)) or 1), (y1 - y0 - 44) / ((max(ys) - min(ys)) or 1))
    ox, oy = (ax0 + x1) / 2 - s * (max(xs) + min(xs)) / 2, (y0 + y1) / 2 + 10 - s * (max(ys) + min(ys)) / 2
    P = [(ox + s * x, oy + s * y) for x, y in pts]
    c.d.line(P, fill=0, width=2, joint="curve")
    total, head, thick = 0, 0, []
    for a, b in zip(P, P[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        total += d
        if math.cos(math.radians(math.degrees(math.atan2(b[0] - a[0], a[1] - b[1])) - wf)) > 0.5:
            head += d
            thick.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
            c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=10)
            for p in (a, b):
                c.d.ellipse((p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5), fill=0)
    c.d.ellipse((P[0][0] - 8, P[0][1] - 8, P[0][0] + 8, P[0][1] + 8), fill=255, outline=0, width=3)
    c.label(P[0][0] + 14, P[0][1] - 10, node.get("start", "start"), anchor="l", lo=x0, hi=x1)
    if thick:
        m = min(thick, key=lambda p: p[1])
        c.label(m[0], m[1] - 34, f"headwind {head / total * node['km']:.0f} km", lo=ax0, hi=x1, bold=True)
    wx, wy = x0 + 44, (y0 + y1) / 2 - 14
    a, b = R.pol(wx, wy, 34, wf), R.pol(wx, wy, 20, wf + 180)
    c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=7)
    c.d.polygon([R.pol(wx, wy, 40, wf + 180), R.pol(wx, wy, 20, wf + 132), R.pol(wx, wy, 20, wf + 228)], fill=0)
    for i, l in enumerate(c.wrap(node.get("wind_text", "wind"), 18, 96)):
        c.text(x0, wy + 26 + 22 * i, l, 18, True)


def el_pace_adjust(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    bw = (x1 - x0) * 0.34
    h = min(y1 - y0, 136)
    top = y0 + (y1 - y0 - h) / 2
    for bx, d, inv in ((x0, node["plan"], False), (x1 - bw, node["adjusted"], True)):
        col = 255 if inv else 0
        c.d.rectangle((bx, top, bx + bw, top + h), fill=0 if inv else 255, outline=0, width=2)
        cy = top + (h - 110) / 2
        c.text(bx + bw / 2, cy, d["title"], 18, anchor="m", fill=col)
        c.text(bx + bw / 2, cy + 16, d["value"], 56, True, anchor="m", fill=col)
        c.text(bx + bw / 2, cy + 84, d.get("sub", ""), 18, anchor="m", fill=col, maxw=bw - 8)
    cy = top + h / 2
    c.d.line((x0 + bw + 14, cy, x1 - bw - 26, cy), fill=0, width=6)
    c.d.polygon([(x1 - bw - 8, cy), (x1 - bw - 30, cy - 14), (x1 - bw - 30, cy + 14)], fill=0)
    mx = (x0 + x1) / 2
    c.text(mx, cy - 44, node["delta"], 24, True, anchor="m")
    for i, l in enumerate(c.wrap(node.get("reason", ""), 18, x1 - x0 - 2 * bw - 28)[:2]):
        c.text(mx, cy + 16 + 22 * i, l, 18, anchor="m")


def el_rain_week_grid(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days, parts, cells = node["days"], node["parts"], node["cells"]
    pats = node.get("patterns", ["white", "hatched", "black"])
    names = node.get("levels", ["dry", "showers", "rain"])
    left = max(c.tw(p) for p in parts) + 12
    gx0, gx1, gy0 = x0 + left, x1 - max(c.tw(n) for n in names) - 58, y0 + 24
    cw, ch = (gx1 - gx0) / len(days), (y1 - gy0 - 2) / len(parts)
    for r, p in enumerate(parts):
        c.text(x0, gy0 + ch * (r + 0.5) - 13, p, 18)
        for k in range(len(days)):
            b = (gx0 + cw * k + 2, gy0 + ch * r + 2, gx0 + cw * (k + 1) - 2, gy0 + ch * (r + 1) - 2)
            c.fill(b, pats[cells[r][k]])
            c.d.rectangle([round(v) for v in b], outline=0)
    for k, d in enumerate(days):
        today = k == node.get("today")
        c.text(gx0 + cw * (k + 0.5), y0 - 2, d, 18, today, anchor="m")
        if today:
            c.d.rectangle((gx0 + cw * k - 2, gy0 - 2, gx0 + cw * (k + 1) + 2, gy0 + ch * len(parts) + 2), outline=0, width=3)
    for i, (n, p) in enumerate(zip(names, pats)):
        b = (gx1 + 22, gy0 + 4 + 30 * i, gx1 + 46, gy0 + 24 + 30 * i)
        c.fill(b, p)
        c.d.rectangle(b, outline=0)
        c.text(b[2] + 8, b[1] - 4, n, 18)


def el_air_quality(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    segs, lo, v = node["segments"], node.get("min", 0), node["value"]
    hi = segs[-1]["to"]
    fx = lambda t: x0 + 10 + (x1 - x0 - 20) * (t - lo) / (hi - lo)
    by0 = y0 + max(62, (y1 - y0) / 2 - 6)
    by1 = by0 + 34
    prev = lo
    for s in segs:
        b = (fx(prev), by0, fx(s["to"]), by1)
        c.fill(b, s.get("pattern", "white"))
        c.d.rectangle([round(k) for k in b], outline=0, width=2)
        c.text(b[0], by1 + 3, f"{prev:.0f}", 18, anchor="m", lo=x0)
        c.text((b[0] + b[2]) / 2, by1 + 3, s["name"], 18, prev <= v < s["to"], anchor="m")
        prev = s["to"]
    c.text(fx(hi), by1 + 3, f"{hi:.0f}", 18, anchor="m", hi=x1)
    x = fx(max(lo, min(hi, v)))
    c.d.polygon([(x - 10, by0 - 18), (x + 10, by0 - 18), (x, by0 - 2)], fill=0)
    t = f"{v:.0f}"
    w = c.tw(t, 32, True) + c.tw(" " + node.get("unit", ""), 18)
    tx = max(x0, min(x1 - w, x - w / 2))
    c.text(tx, by0 - 60, t, 32, True)
    c.text(tx + c.tw(t, 32, True), by0 - 47, " " + node.get("unit", ""), 18)


def el_pollen(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows, n = node["rows"], node.get("levels", 4)
    left = max(c.tw(r["name"], 24) for r in rows) + 16
    right = max(c.tw(r.get("text", ""), 18, True) for r in rows) + 14
    rh = min(58, (y1 - y0) / len(rows))
    top = y0 + (y1 - y0 - rh * len(rows)) / 2
    cw = (x1 - x0 - left - right) / n
    for i, r in enumerate(rows):
        cy = top + rh * (i + 0.5)
        strong = r["level"] >= n - 1
        c.text(x0, cy - 16, r["name"], 24, strong)
        for k in range(n):
            b = (x0 + left + cw * k, cy - rh * 0.26, x0 + left + cw * (k + 1) - 5, cy + rh * 0.26)
            c.d.rectangle([round(v) for v in b], fill=0 if k < r["level"] else 255, outline=0)
        c.text(x1 - right + 10, cy - 13, r.get("text", ""), 18, strong)


def el_uv_bar(c, node, box):
    lim, vals, x = node.get("limit", 3), node["values"], node["x"]
    ann = [{"type": "threshold", "value": lim, "text": node.get("limit_text", f"sunscreen from UV {lim}"), "legend": True}]
    w = node.get("window")
    if w:
        ann.append({"type": "range", "from": w["from"], "to": w["to"], "text": w["text"]})
    top = math.ceil(max(vals + [lim]) / 3) * 3
    R.el_bars(c, {"title": node.get("title"), "values": vals, "x": x, "x_show": node.get("x_show"),
                  "highlight": [i for i, v in enumerate(vals) if v >= lim],
                  "y": {"max": top + 1.5, "marks": list(range(0, top + 1, 3))}, "annotate": ann}, box)


def el_weather_then(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows, cols = node["rows"], node.get("columns", ["that day", "usual"])
    lw = (x1 - x0) * 0.34
    s = min(84, y1 - y0 - 52)
    _sym(c, node["sym"], x0 + s / 2, y0 + s / 2 + 2, s)
    c.text(x0 + s + 12, y0 + s / 2 - 34, node["temp"], 56, True)
    y = y0 + s + 6
    for l in c.wrap(node.get("text", ""), 18, lw)[:2]:
        c.text(x0, y, l, 18)
        y += 22
    tx0 = x0 + lw + 24
    xa, xb = tx0 + (x1 - tx0) * 0.68, x1 - 10
    c.text(xa, y0 - 2, cols[0], 18, True, anchor="r")
    c.text(xb, y0 - 2, cols[1], 18, anchor="r")
    c.d.line((tx0, y0 + 24, x1, y0 + 24), fill=0, width=2)
    rh = min(32, (y1 - y0 - 28) / len(rows))
    for i, r in enumerate(rows):
        ry = y0 + 28 + rh * i
        inv = bool(r.get("highlight"))
        if inv:
            c.d.rectangle((tx0, ry, x1, ry + rh - 2), fill=0)
        else:
            c.hdots(tx0, x1, ry + rh - 1, 3)
        ty = ry + rh / 2 - 14
        c.text(tx0 + 8, ty, r["name"], 18, fill=255 if inv else 0)
        c.text(xa, ty, r["then"], 18, True, anchor="r", fill=255 if inv else 0)
        c.text(xb, ty, r["usual"], 18, anchor="r", fill=255 if inv else 0)


# ---------------------------------------------------------------- text, explanation, decision

def el_yes_no(c, node, box):
    x0, y0, x1, y1 = box
    word = node["word"]
    cx = (x0 + x1) / 2
    lines = c.wrap(node.get("reason", ""), 24, x1 - x0 - 40)
    bh = 92
    top = y0 + max(0, (y1 - y0 - bh - 16 - 30 * len(lines)) / 2)
    bw = max(c.tw(word, 56, True) + 110, (x1 - x0) * 0.4)
    if node.get("inverted", True):
        c.d.rectangle((cx - bw / 2, top, cx + bw / 2, top + bh), fill=0)
    else:
        c.d.rectangle((cx - bw / 2, top, cx + bw / 2, top + bh), outline=0, width=5)
    c.text(cx, top + 8, word, 56, True, anchor="m", fill=255 if node.get("inverted", True) else 0)
    for i, l in enumerate(lines):
        c.text(cx, top + bh + 16 + 30 * i, l, 24, anchor="m")
    if top + bh + 16 + 30 * len(lines) > y1 + 4:
        c.warn.append("yes_no: reason does not fit")


def el_verdict_three_reasons(c, node, box):
    x0, y0, x1, y1 = box
    rs = node["reasons"]
    if len(rs) != 3:
        c.warn.append("verdict_three_reasons needs exactly three reasons")
    c.text(x0, y0 - 4, node["headline"], 32, True, maxw=x1 - x0)
    c.d.line((x0, y0 + 42, x1, y0 + 42), fill=0, width=3)
    gap = 16
    w = (x1 - x0 - gap * (len(rs) - 1)) / len(rs)
    for i, t in enumerate(rs):
        bx = x0 + (w + gap) * i
        c.d.rectangle((bx, y0 + 54, bx + 44, y1), fill=0)
        c.text(bx + 22, (y0 + 54 + y1) / 2 - 22, str(i + 1), 32, True, anchor="m", fill=255)
        c.d.rectangle((bx, y0 + 54, bx + w, y1), outline=0, width=2)
        _para(c, t, (bx + 56, y0 + 58, bx + w - 10, y1 - 4), center=False)


def el_pros_cons(c, node, box):
    x0, y0, x1, y1 = box
    mid = (x0 + x1) / 2
    c.d.line((mid, y0, mid, y1), fill=0)
    sides = ((x0, mid - 16, node["pro"], "plus"), (mid + 16, x1, node["con"], "minus"))
    size = 24 if all(sum(len(c.wrap(p, 24, b - a - 34)) for p in d["points"]) * 30 + 4 * len(d["points"]) <= y1 - y0 - 40
                     for a, b, d, _ in sides) else 18
    for a, b, d, sign in sides:
        c.text(a, y0 - 4, d.get("title", ""), 24, True)
        c.text(b, y0, str(len(d["points"])), 18, anchor="r")
        c.d.line((a, y0 + 30, b, y0 + 30), fill=0, width=3)
        y = y0 + 38
        for p in d["points"]:
            _sign(c, sign, a + 11, y + R.LINE[size] / 2 + 1, 9)
            for l in c.wrap(p, size, b - a - 34):
                if y + R.LINE[size] > y1 + 4:
                    c.warn.append("pros_cons does not fit the height")
                    break
                c.text(a + 34, y, l, size)
                y += R.LINE[size]
            y += 4


def el_decision_tree(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    steps = node["steps"]
    gap = 50
    bw = (x1 - x0 - gap * len(steps)) / (len(steps) + 1)
    qh, oh = (y1 - y0) * 0.44, (y1 - y0) * 0.3
    for i, s in enumerate(steps):
        bx = x0 + (bw + gap) * i
        c.d.rectangle((bx, y0, bx + bw, y0 + qh), outline=0, width=2)
        _para(c, s["q"], (bx + 8, y0 + 4, bx + bw - 8, y0 + qh - 4), bold=True)
        c.arrow(bx + bw + 3, y0 + qh / 2, bx + bw + gap - 3, y0 + qh / 2)
        c.text(bx + bw + gap / 2 - 3, y0 + qh / 2 - 26, "yes", 18, anchor="m")
        c.arrow(bx + bw / 2, y0 + qh + 3, bx + bw / 2, y1 - oh - 3)
        c.text(bx + bw / 2 + 10, (y0 + qh + y1 - oh) / 2 - 13, "no", 18)
        c.d.rectangle((bx, y1 - oh, bx + bw, y1), outline=0)
        c.fill((bx + 1, y1 - 7, bx + bw, y1), "gray")
        _para(c, s["no"], (bx + 8, y1 - oh + 2, bx + bw - 8, y1 - 8), sizes=(18,), bold=True)
    bx = x0 + (bw + gap) * len(steps)
    c.d.rectangle((bx, y0, bx + bw, y0 + qh), fill=0)
    _para(c, node["yes"], (bx + 8, y0 + 4, bx + bw - 8, y0 + qh - 4), bold=True, fill=255)


def el_if_then(c, node, box):
    x0, y0, x1, y1 = box
    other = node.get("otherwise")
    my1 = y1 - (40 if other else 0)
    gap = 64
    bw = (x1 - x0 - gap) / 2
    c.d.rectangle((x0, y0, x0 + bw, my1), outline=0, width=2)
    c.d.rectangle((x1 - bw, y0, x1, my1), fill=0)
    for bx, tag, t, col in ((x0, "IF", node["if"], 0), (x1 - bw, "THEN", node["then"], 255)):
        c.text(bx + 12, y0 + 4, tag, 18, True, fill=col)
        _para(c, t, (bx + 14, y0 + 28, bx + bw - 14, my1 - 8), bold=bool(col), fill=col)
    cy = (y0 + my1) / 2
    c.d.line((x0 + bw + 10, cy, x1 - bw - 26, cy), fill=0, width=6)
    c.d.polygon([(x1 - bw - 6, cy), (x1 - bw - 28, cy - 14), (x1 - bw - 28, cy + 14)], fill=0)
    if other:
        c.text(x0, y1 - 28, "OTHERWISE", 18, True)
        c.text(x0 + c.tw("OTHERWISE", 18, True) + 14, y1 - 32, other, 24, maxw=x1 - x0 - c.tw("OTHERWISE", 18, True) - 14)


def el_quote_box(c, node, box):
    x0, y0, x1, y1 = box
    c.d.rectangle(box, outline=0, width=3)

    def mark(x, y, d):
        for k in (0, 26):
            c.d.ellipse((x + k - 9, y - 9, x + k + 9, y + 9), fill=0)
            c.d.polygon([(x + k - 9 * d, y), (x + k + 3 * d, y - 24 * d), (x + k + 9 * d, y - 24 * d), (x + k + 1 * d, y - 4 * d)], fill=0)
    mark(x0 + 30, y0 + 42, 1)
    mark(x1 - 56, y1 - 42, -1)
    src = node.get("source")
    _para(c, node["text"], (x0 + 84, y0 + 14, x1 - 84, y1 - (38 if src else 14)), sizes=(32, 24), bold=True)
    if src:
        c.text((x0 + x1) / 2, y1 - 34, src, 18, anchor="m", maxw=x1 - x0 - 180)


def el_definition(c, node, box):
    x0, y0, x1, y1 = box
    split = x0 + (x1 - x0) * 0.63
    c.text(x0, y0 - 4, node["term"], 32, True)
    if node.get("kind"):
        c.text(x0 + c.tw(node["term"], 32, True) + 14, y0 + 8, node["kind"], 18)
    c.d.line((x0, y0 + 42, split - 20, y0 + 42), fill=0, width=3)
    _para(c, node["text"], (x0, y0 + 52, split - 20, y1), center=False, middle=False)
    v = node["own"]
    bx0 = split
    c.d.rectangle((bx0, y0, x1, y1), outline=0, width=3)
    cx = (bx0 + x1) / 2
    h = 24 + 62 + 24 + (23 if v.get("sub") else 0)
    y = y0 + max(4, (y1 - y0 - h) / 2)
    c.text(cx, y, v.get("title", "YOUR VALUE"), 18, anchor="m")
    c.text(cx, y + 16, v["value"], 56, True, anchor="m")
    c.text(cx, y + 84, v.get("unit", ""), 18, True, anchor="m")
    if v.get("sub"):
        c.text(cx, y + 107, v["sub"], 18, anchor="m", maxw=x1 - bx0 - 12)


def el_how_to_steps(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    steps = node["steps"]
    gap = 36
    w = (x1 - x0 - gap * (len(steps) - 1)) / len(steps)
    s = min(64, y1 - y0 - 86)
    for i, st in enumerate(steps):
        bx = x0 + (w + gap) * i
        c.d.ellipse((bx, y0 + 2, bx + 36, y0 + 38), fill=0)
        c.text(bx + 18, y0 + 4, str(i + 1), 24, True, anchor="m", fill=255)
        _icon(c, st.get("icon", "bolt"), bx + 36 + (w - 36) / 2, y0 + 4 + s / 2, s)
        c.text(bx, y0 + s + 12, st["lead"], 24, True, maxw=w)
        _para(c, st["text"], (bx, y0 + s + 44, bx + w, y1), sizes=(18,), center=False, middle=False)
        if i < len(steps) - 1:
            mx, my = bx + w + gap / 2 - 8, y0 + 4 + s / 2
            c.d.line((mx - 5, my - 10, mx + 5, my, mx - 5, my + 10), fill=0, width=3)


def el_myth_fact(c, node, box):
    x0, y0, x1, y1 = box
    gap = 28
    bw = (x1 - x0 - gap) / 2
    a, b = (x0, y0, x0 + bw, y1), (x1 - bw, y0, x1, y1)
    c.d.rectangle(a, outline=0)
    c.text(a[0] + 12, y0 + 4, node.get("myth_title", "MYTH"), 18, True)
    _para(c, node["myth"], (a[0] + 14, y0 + 30, a[2] - 14, y1 - 8))
    for p in ((a[0] + 4, a[1] + 4, a[2] - 4, a[3] - 4), (a[0] + 4, a[3] - 4, a[2] - 4, a[1] + 4)):
        c.d.line(p, fill=0, width=3)
    c.d.rectangle(b, outline=0, width=4)
    c.text(b[0] + 14, y0 + 6, node.get("fact_title", "FACT"), 18, True)
    c.check(b[2] - 36, y0 + 10, 20)
    c.check(b[2] - 36, y0 + 11, 20)
    _para(c, node["fact"], (b[0] + 16, y0 + 32, b[2] - 16, y1 - 8), bold=True)


def el_one_thing(c, node, box):
    x0, y0, x1, y1 = box
    pad = (x1 - x0) * 0.06
    _para(c, node["text"], (x0 + pad, y0, x1 - pad, y1), sizes=(56, 32, 24), bold=True)


def el_summary_three_lines(c, node, box):
    x0, y0, x1, y1 = box
    rows = (("good", "Good", "check"), ("bad", "Bad", "cross"), ("next", "Next", "next"))
    rh = (y1 - y0) / 3
    lw = max(c.tw(node.get(k + "_label", l), 24, True) for k, l, _ in rows) + 62
    for i, (key, lead, sign) in enumerate(rows):
        cy = y0 + rh * (i + 0.5)
        if i:
            c.hdots(x0, x1, y0 + rh * i, 4)
        _sign(c, sign, x0 + 18, cy, 11)
        c.text(x0 + 46, cy - 16, node.get(key + "_label", lead), 24, True)
        _para(c, node[key], (x0 + lw, cy - rh / 2 + 2, x1, cy + rh / 2 - 2), center=False)


def el_cause_chain(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    links = node["links"]
    n, gap = len(links), 40
    bw = (x1 - x0 - gap * (n - 1)) / n
    h = min(y1 - y0, 124)
    top = y0 + (y1 - y0 - h) / 2
    for i, l in enumerate(links):
        bx = x0 + (bw + gap) * i
        last = i == n - 1
        c.d.rectangle((bx, top, bx + bw, top + h), fill=0 if last else 255, outline=0, width=2)
        sub = c.wrap(l.get("sub", ""), 18, bw - 16) if l.get("sub") else []
        sh = 22 * len(sub)
        s, lines = _fit(c, l["text"], bw - 16, h - 12 - sh, (24, 18), True)
        y = top + (h - len(lines) * R.LINE[s] - sh) / 2
        for t in lines:
            c.text(bx + bw / 2, y, t, s, True, anchor="m", fill=255 if last else 0)
            y += R.LINE[s]
        for t in sub:
            c.text(bx + bw / 2, y, t, 18, anchor="m", fill=255 if last else 0)
            y += 22
        if not last:
            cy = top + h / 2
            c.d.line((bx + bw + 6, cy, bx + bw + gap - 16, cy), fill=0, width=5)
            c.d.polygon([(bx + bw + gap - 4, cy), (bx + bw + gap - 20, cy - 11), (bx + bw + gap - 20, cy + 11)], fill=0)


ELEMENTS = {"hourly_strip": el_hourly_strip, "week_forecast": el_week_forecast, "rain_radar_bars": el_rain_radar_bars,
            "feels_like": el_feels_like, "wind_rose": el_wind_rose, "daylight_bar": el_daylight_bar,
            "sun_times_year": el_sun_times_year, "best_window": el_best_window, "heat_warning": el_heat_warning,
            "ice_warning": el_ice_warning, "clothing_figure": el_clothing_figure, "headwind_route": el_headwind_route,
            "pace_adjust": el_pace_adjust, "rain_week_grid": el_rain_week_grid, "air_quality": el_air_quality,
            "pollen": el_pollen, "uv_bar": el_uv_bar, "weather_then": el_weather_then, "yes_no": el_yes_no,
            "verdict_three_reasons": el_verdict_three_reasons, "pros_cons": el_pros_cons, "decision_tree": el_decision_tree,
            "if_then": el_if_then, "quote_box": el_quote_box, "definition": el_definition, "how_to_steps": el_how_to_steps,
            "myth_fact": el_myth_fact, "one_thing": el_one_thing, "summary_three_lines": el_summary_three_lines,
            "cause_chain": el_cause_chain}


# ---------------------------------------------------------------- example specs (numbers made up)

NOV = lambda time, weather, today, upcoming, energy=62: F(time, "Friday, 20 November", weather, today, upcoming, "Week 18 / 25 km", energy)
AUG = lambda time, weather, today, upcoming, energy=48: F(time, "Tuesday, 18 August", weather, today, upcoming, "Week 3.2 / 11 h", energy)

SPECS = [
    (211, "hourly_strip", {
        "question": "What will the weather do today?", "frame": RUN("07:30", 71),
        "header": {"label": "TODAY, HOUR BY HOUR", "title": "Rain until 15:00, then dry at 7°"},
        "content": {"element": "hourly_strip", "title": "Temperature, below it rain in mm per hour",
                    "hours": ["8:00", "9:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00", "17:00", "18:00", "19:00"],
                    "temp": [4, 4, 5, 5, 6, 6, 7, 7, 6, 5, 4, 4],
                    "rain": [0.2, 0.6, 1.2, 1.4, 0.9, 0.8, 0.3, 0, 0, 0, 0, 0]},
        "sentence": "The dry window from 15:00 to 17:00 fits your 8 km."}),
    (212, "week_forecast", {
        "question": "Which day is best for the long run?", "frame": RUN("07:30", 71),
        "header": {"label": "NEXT 7 DAYS", "title": "Sunday is the day for the long run"},
        "content": {"element": "week_forecast", "days": [
            {"day": "Fri", "high": 7, "low": 2, "sym": "rain"}, {"day": "Sat", "high": 7, "low": 3, "sym": "rain"},
            {"day": "Sun", "high": 9, "low": 3, "sym": "sun", "highlight": True}, {"day": "Mon", "high": 8, "low": 4, "sym": "partly"},
            {"day": "Tue", "high": 6, "low": 1, "sym": "rain"}, {"day": "Wed", "high": 5, "low": 0, "sym": "cloud"},
            {"day": "Thu", "high": 4, "low": -1, "sym": "partly"}]},
        "sentence": "Dry, 9° and hardly any wind. Saturday brings rain all day."}),
    (213, "rain_radar_bars", {
        "question": "Can I go out right now?",
        "frame": NOV("14:35", "6°, showers, dry gap from 15:00", "Today: 8 km easy", "Best between 15:00 and 15:50"),
        "header": {"label": "RAIN, NEXT TWO HOURS", "title": "Wait 25 minutes, then 50 minutes dry"},
        "content": {"element": "rain_radar_bars", "step_min": 5,
                    "levels": [{"value": 0.5, "name": "light"}, {"value": 2.5, "name": "heavy"}],
                    "values": [1.8, 2.2, 2.6, 1.9, 0.8, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0.4, 1.1, 1.8, 2.4, 2.8, 2.1, 1.5, 1.0, 0.6]},
        "sentence": "Start at 15:00 and the 8 km fit in before the next shower."}),
    (214, "feels_like", {
        "question": "How cold does it feel?", "frame": RUN("06:40", 68),
        "header": {"label": "FELT TEMPERATURE", "title": "6° on the thermometer, feels like 1°"},
        "content": {"columns": [
            {"weight": 3, "element": "feels_like", "min": -5, "max": 15, "air": 6, "feels": 1},
            {"weight": 2, "element": "list", "size": "small", "points": [
                {"sign": "dot", "lead": "Wind:", "text": "26 km/h from the east"},
                {"sign": "dot", "lead": "Humidity:", "text": "85 %"},
                {"sign": "open", "text": "Dress for 1°, not for 6°"}]}]},
        "sentence": "The wind takes 5° away. Out of the wind it feels like 6° again."}),
    (215, "wind_rose", {
        "question": "Where does the wind come from this week?", "frame": BIKE("08:15"),
        "header": {"label": "WIND, LAST 7 DAYS", "title": "West wind on most days this week"},
        "content": {"columns": [
            {"weight": 2, "element": "wind_rose", "max": 60, "values": [6, 3, 2, 4, 9, 31, 58, 22]},
            {"weight": 3, "element": "list", "title": "Hours per direction, outer ring 60 h", "points": [
                {"sign": "dot", "lead": "West:", "text": "58 h, 19 km/h on average"},
                {"sign": "dot", "lead": "Southwest:", "text": "31 h"},
                {"sign": "dot", "lead": "Calm:", "text": "33 of 168 h"},
                {"sign": "open", "text": "Ride out west, come home with the wind"}]}]}}),
    (216, "daylight_bar", {
        "question": "How long is it light?", "frame": RUN("12:10"),
        "header": {"label": "DAYLIGHT TODAY", "title": "8:53 h of light, sunset at 16:31"},
        "content": {"element": "daylight_bar", "dawn": 7.05, "sunrise": 7.6333, "sunset": 16.5167, "dusk": 17.1, "now": 12.1667},
        "sentence": "Start before 15:30 and you finish the 8 km in daylight."}),
    (217, "sun_times_year", {
        "question": "When can I run after work in daylight again?", "frame": RUN("17:45", 54),
        "header": {"label": "SUNRISE AND SUNSET OVER THE YEAR", "title": "Light after 18:00 again from early March"},
        "content": {"element": "sun_times_year",
                    "months": ["Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"],
                    "sunrise": [6.83, 7.58, 7.42, 8.08, 8.17, 7.5, 6.58, 6.5, 5.67, 5.17, 5.42, 6.08],
                    "sunset": [19.5, 18.42, 16.58, 16.25, 16.75, 17.58, 18.33, 20.17, 20.92, 21.5, 21.33, 20.58],
                    "line": {"value": 18, "text": "after work, 18:00"},
                    "today": {"month": "Nov", "day": 20}, "events": [{"month": "Mar", "day": 3, "text": "3 March"}]},
        "sentence": "Until then the after-work run needs a head torch."}),
    (218, "best_window", {
        "question": "When should I train today?",
        "frame": NOV("06:20", "6°, overcast, dry from 15:00", "Today: 8 km easy", "Best between 15:00 and 16:30"),
        "header": {"label": "TODAY'S WINDOWS", "title": "Run between 15:00 and 16:30"},
        "content": {"element": "best_window", "axis": {"from": 6, "to": 22, "marks": [6, 9, 12, 15, 18, 21]}, "now": 6.3333,
                    "segments": [{"from": 6, "to": 7.4, "pattern": "black", "name": "dark"},
                                 {"from": 9, "to": 15, "pattern": "hatched", "name": "rain"},
                                 {"from": 16.6, "to": 22, "pattern": "black"}],
                    "windows": [{"from": 15, "to": 16.5, "text": "best: dry and light", "best": True},
                                {"from": 7.5, "to": 9, "text": "also fine"}]},
        "sentence": "Dry from 15:00, dark from 16:35. 7:30 to 9:00 works too."}),
    (219, "heat_warning", {
        "question": "When is it too hot?",
        "frame": AUG("07:05", "33° today, sunny, dry", "Today: 10 km easy", "Before 10:00 or after 20:00"),
        "header": {"label": "HEAT TODAY", "title": "28° or more from 11:00 to 19:00"},
        "content": {"element": "heat_warning", "limit": 28, "limit_text": "limit 28°",
                    "x": [f"{h}:00" for h in range(6, 23)],
                    "values": [19, 20, 22, 24, 26, 28, 30, 31, 32, 33, 33, 32, 31, 29, 27, 25, 23]},
        "sentence": "Run before 10:00 or after 20:00 and take water with you."}),
    (220, "ice_warning", {
        "question": "Will it be slippery tomorrow morning?",
        "frame": NOV("21:10", "3°, clear night ahead", "Today: 8 km easy", "Tomorrow 7:00: 12 km easy", 58),
        "header": {"label": "TONIGHT, HOUR BY HOUR", "title": "Frost from 1:00 to 8:00, down to −3°"},
        "content": {"element": "ice_warning",
                    "x": ["18:00", "19:00", "20:00", "21:00", "22:00", "23:00", "0:00", "1:00", "2:00", "3:00", "4:00", "5:00",
                          "6:00", "7:00", "8:00", "9:00"],
                    "values": [4, 3, 3, 2, 2, 1, 0.5, -0.5, -1, -2, -2.5, -3, -3, -2, -0.5, 1]},
        "sentence": "At 7:00 it is −2° after a wet day: bridges will be icy."}),
    (221, "clothing_figure", {
        "question": "What do I wear?", "frame": RUN("15:05"),
        "header": {"label": "CLOTHING FOR 6° AND WIND", "title": "Long sleeve, vest and gloves"},
        "content": {"columns": [
            {"weight": 4, "element": "clothing_figure", "layers": [
                {"part": "head", "text": "Headband", "sub": "thin, over the ears"},
                {"part": "torso", "text": "Long sleeve + vest", "sub": "east wind"},
                {"part": "hands", "text": "Thin gloves", "sub": "off after 2 km"},
                {"part": "legs", "text": "Long tights"}]},
            {"weight": 1, "element": "number", "title": "Feels like", "value": "1°", "sub": "air 6°"}]},
        "sentence": "You will be warm after ten minutes, so leave the jacket."}),
    (222, "headwind_route", {
        "question": "Where will the wind hit me?", "frame": BIKE("09:20"),
        "header": {"label": "TODAY'S 82 KM LOOP", "title": "Headwind on the way out, tailwind home"},
        "content": {"columns": [
            {"weight": 3, "element": "headwind_route", "wind_from": 270, "wind_text": "West 22 km/h", "km": 82,
             "points": [[10, 5], [8, 4.2], [6, 4.5], [4, 3.5], [2, 3.8], [0.5, 5], [1, 7], [3, 8], [5, 7.4], [7, 8.2], [9, 7.5], [10, 5]]},
            {"weight": 2, "element": "list", "size": "small", "points": [
                {"sign": "dot", "lead": "Thick:", "text": "into the wind"},
                {"sign": "dot", "lead": "Out:", "text": "stay low, ride by feel"},
                {"sign": "dot", "lead": "Home:", "text": "wind from behind"}]}]},
        "sentence": "The first half costs about 4 km/h. You get it back after the turn."}),
    (223, "pace_adjust", {
        "question": "How much slower in this heat?",
        "frame": AUG("17:40", "29°, sunny, humid", "Today: 6 × 1 km at tempo", "Start 18:30"),
        "header": {"label": "PACE IN THE HEAT", "title": "At 29° run each kilometre 14 s slower"},
        "content": {"element": "pace_adjust", "delta": "+14 s/km", "reason": "29° and humid: about 5 % slower",
                    "plan": {"title": "Planned", "value": "4:40", "sub": "min/km at 15°"},
                    "adjusted": {"title": "Today", "value": "4:54", "sub": "min/km at 29°"}},
        "sentence": "Same effort, same training effect. Go by heart rate today."}),
    (224, "rain_week_grid", {
        "question": "When is it dry this week?", "frame": RUN("07:20", 71),
        "header": {"label": "RAIN, NEXT 7 DAYS", "title": "Dry on Sunday and Wednesday"},
        "content": {"element": "rain_week_grid", "today": 0,
                    "days": ["Fri", "Sat", "Sun", "Mon", "Tue", "Wed", "Thu"], "parts": ["Morning", "Midday", "Evening", "Night"],
                    "cells": [[2, 2, 0, 0, 1, 0, 0], [2, 2, 0, 0, 2, 0, 1], [0, 2, 0, 1, 2, 0, 0], [0, 1, 0, 0, 1, 0, 0]]},
        "sentence": "Today it stops at 15:00. Move Saturday's run to Sunday."}),
    (225, "air_quality", {
        "question": "Is the air good enough for a run?",
        "frame": F("08:10", "Saturday, 6 June", "24°, sunny, ozone rising", "Today: 10 km easy", "Best before 11:00", "Week 22 / 35 km", 64),
        "header": {"label": "AIR QUALITY", "title": "Moderate: fine for an easy run"},
        "content": {"columns": [
            {"weight": 3, "element": "air_quality", "value": 62, "unit": "index",
             "segments": [{"to": 50, "name": "good", "pattern": "white"}, {"to": 100, "name": "moderate", "pattern": "hatched"},
                          {"to": 150, "name": "poor", "pattern": "black"}]},
            {"weight": 2, "element": "list", "size": "small", "points": [
                {"sign": "warn", "text": "Ozone peaks around 16:00"},
                {"sign": "check", "text": "Fine dust is low"},
                {"sign": "open", "text": "Run before 11:00"}]}]},
        "sentence": "Keep hard intervals for a morning, ozone is lower then."}),
    (226, "pollen", {
        "question": "How bad is the pollen today?",
        "frame": F("07:45", "Sunday, 26 April", "16°, sunny, rain tonight", "Today: 14 km long run", "Start 9:00", "Week 21 / 32 km", 66),
        "header": {"label": "POLLEN TODAY", "title": "Birch pollen is very high today"},
        "content": {"columns": [
            {"weight": 3, "element": "pollen", "levels": 4, "rows": [
                {"name": "Birch", "level": 4, "text": "very high"}, {"name": "Ash", "level": 2, "text": "medium"},
                {"name": "Grasses", "level": 1, "text": "low"}]},
            {"weight": 2, "element": "list", "size": "small", "points": [
                {"sign": "open", "text": "Sunglasses on"},
                {"sign": "open", "text": "Shower and change right after"},
                {"sign": "check", "text": "Rain tonight clears the air"}]}]},
        "sentence": "If birch is your problem, tomorrow morning is the better run."}),
    (227, "uv_bar", {
        "question": "Do I need sunscreen for the ride?", "frame": BIKE("09:10"),
        "header": {"label": "UV INDEX TODAY", "title": "Yes: UV reaches 8 during your ride"},
        "content": {"element": "uv_bar", "limit": 3, "limit_text": "sunscreen from UV 3",
                    "x": [f"{h}:00" for h in range(8, 20)], "values": [1, 2, 4, 6, 7, 8, 8, 7, 5, 3, 2, 1],
                    "window": {"from": "10:00", "to": "12:00", "text": "your ride, 10:00 to 13:00"}},
        "sentence": "Put it on before the start. UV stays at 3 or more until 18:00."}),
    (228, "weather_then", {
        "question": "Was it the heat that slowed me down?", "frame": TRI("20:15"),
        "header": {"label": "LONG RUN ON SUNDAY, 16 AUGUST", "title": "Yes: 29° instead of your usual 17°"},
        "content": {"element": "weather_then", "sym": "sun", "temp": "29°", "text": "sunny, 14:00 to 15:50, 18 km",
                    "columns": ["that day", "your usual"], "rows": [
                        {"name": "Temperature", "then": "29°", "usual": "17°", "highlight": True},
                        {"name": "Humidity", "then": "71 %", "usual": "60 %"},
                        {"name": "Pace", "then": "5:52 /km", "usual": "5:31 /km"},
                        {"name": "Heart rate", "then": "158", "usual": "151"}]},
        "sentence": "21 s/km slower at a higher heart rate is what 12° more costs."}),
    (229, "yes_no", {
        "question": "Should I train today?", "frame": RUN("07:10", 74),
        "header": {"label": "SHOULD I TRAIN TODAY?"},
        "content": {"element": "yes_no", "word": "YES", "reason": "Resting HR 48 and 7:20 h of sleep: both normal."},
        "sentence": "Keep it to the 8 km easy that are planned."}),
    (230, "verdict_three_reasons", {
        "question": "Why do you say that?", "frame": RUN("17:20", 38),
        "header": {"label": "WHY I SAY THAT"},
        "content": {"element": "verdict_three_reasons", "headline": "Skip the tempo run today",
                    "reasons": ["Resting HR 55, that is 7 above normal", "Two nights with less than 6 h of sleep",
                                "Hard intervals only 36 hours ago"]},
        "sentence": "An easy 5 km is fine if you want to move."}),
    (231, "pros_cons", {
        "question": "What speaks for and against the race?", "frame": RUN("19:30", 57),
        "header": {"label": "HALF MARATHON ON SUNDAY", "title": "Three for, two against: start, but not all out"},
        "content": {"element": "pros_cons",
                    "pro": {"title": "For", "points": ["Six weeks of steady training", "Long run of 19 km went well", "Cool and dry on Sunday"]},
                    "con": {"title": "Against", "points": ["Calf tight since Tuesday", "Only 6:10 h of sleep this week"]}},
        "sentence": "Start at 5:10 pace and decide at km 12 whether to push."}),
    (232, "decision_tree", {
        "question": "How do I decide tomorrow morning?", "frame": RUN("21:00", 49),
        "header": {"label": "TOMORROW MORNING", "title": "Three checks before the long run"},
        "content": {"element": "decision_tree", "yes": "Run 16 km",
                    "steps": [{"q": "Resting HR below 52?", "no": "Rest day"},
                              {"q": "Slept over 6:30 h?", "no": "30 min easy"},
                              {"q": "Calf fine on the stairs?", "no": "Bike instead"}]}}),
    (233, "if_then", {
        "question": "What if my heart rate is still up tomorrow?", "frame": RUN("20:40", 41),
        "header": {"label": "TOMORROW'S INTERVALS", "title": "One number decides tomorrow"},
        "content": {"element": "if_then", "if": "Resting HR is still above 54 tomorrow morning",
                    "then": "No intervals: 40 min easy or a rest day", "otherwise": "Intervals as planned, 5 × 1 km"},
        "sentence": "Today it was 57. Your normal is 48 to 50."}),
    (234, "quote_box", {
        "question": "Give me one thing to remember.", "frame": RUN("20:10"),
        "header": {"label": "ONE THING TO REMEMBER"},
        "content": {"element": "quote_box", "text": "Keep the easy days easy, so the hard days can be hard.",
                    "source": "Your rule for this training block"}}),
    (235, "definition", {
        "question": "What is cadence?", "frame": RUN("19:15"),
        "header": {"label": "EXPLAINED"},
        "content": {"element": "definition", "term": "Cadence", "kind": "running",
                    "text": "The number of steps you take per minute. Shorter, quicker steps put less load on knees and shins.",
                    "own": {"value": "168", "unit": "steps per minute", "sub": "your last 10 runs"}},
        "sentence": "Most runners are between 160 and 180. You are in the middle."}),
    (236, "how_to_steps", {
        "question": "How does a tempo run work?", "frame": RUN("16:30"),
        "header": {"label": "HOW TO", "title": "Tempo run: 20 minutes comfortably hard"},
        "content": {"element": "how_to_steps", "steps": [
            {"icon": "easy", "lead": "Warm up", "text": "15 min easy jog"},
            {"icon": "hard", "lead": "Tempo", "text": "20 min at 4:55 /km"},
            {"icon": "heart", "lead": "Check", "text": "HR 160 to 170"},
            {"icon": "clock", "lead": "Cool down", "text": "10 min jog home"}]},
        "sentence": "You should manage short sentences, but not a chat."}),
    (237, "myth_fact", {
        "question": "Is it true that I should stretch before running?", "frame": RUN("16:50"),
        "header": {"label": "TRUE OR NOT?", "title": "Not true: warm up instead"},
        "content": {"element": "myth_fact", "myth": "Stretch before running to prevent injuries.",
                    "fact": "Holding stretches before a run prevents nothing. Jog easy for 10 min."},
        "sentence": "Stretch after the run or in the evening if it feels good."}),
    (238, "one_thing", {
        "question": "What matters most today?", "fullscreen": True, "frame": RUN("06:55", 44),
        "content": {"element": "one_thing", "text": "Go to bed before 22:30 tonight."}}),
    (239, "summary_three_lines", {
        "question": "Sum up my week.", "frame": F("19:50", "Sunday, 22 November", "5°, clear", "Today: rest", "Tomorrow: 6 km easy", "Week 31 / 25 km", 52),
        "header": {"label": "YOUR WEEK IN THREE LINES", "title": "A strong week on too little sleep"},
        "content": {"element": "summary_three_lines", "good": "4 runs, 31 km: the most since September",
                    "bad": "Only 6:05 h of sleep per night", "next": "Two early nights, then 6 km easy"}}),
    (240, "cause_chain", {
        "question": "Why am I so tired?", "frame": RUN("07:05", 31),
        "header": {"label": "WHY YOU ARE TIRED", "title": "It starts with going to bed late"},
        "content": {"element": "cause_chain", "links": [
            {"text": "Late nights", "sub": "4 times after 0:30"}, {"text": "Short sleep", "sub": "5:50 h on average"},
            {"text": "Resting HR up", "sub": "54 instead of 49"}, {"text": "Tired", "sub": "Energy 31 this morning"}]},
        "sentence": "Two nights in bed before 23:00 and the chain should reverse."}),
]
