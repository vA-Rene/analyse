"""Kit ideas 121 to 150: sleep (121-130) and activities (131-150). Numbers are made up."""
import math
import render as R
from _common import RUN, BIKE, TRI, F

ZONE_PAT = ["white", "light", "hatched", "gray", "black"]
_clk = lambda h: "{:02d}:{:02d}".format(round(h * 60) % 1440 // 60, round(h * 60) % 60)
_ms = lambda s: R.fmt(s, "m:ss")
_mean = lambda v: sum(v) / len(v)


def _line(c, pts, width=3):
    c.d.line([(round(x), round(y)) for x, y in pts], fill=0, width=width, joint="curve")


def _rect(c, b, pat=None, width=1):
    if pat:
        c.fill(b, pat)
    c.d.rectangle([round(k) for k in b], outline=0, width=width)


def _axes(c, box, y, x, top=8, right=6, flip=False, yfmt=None, yunit=""):
    """y = (min, max, ticks), x = (min, max, [(value, label)]). Returns fx, fy, plot."""
    x0, y0, x1, y1 = box
    vmin, vmax, ticks = y
    lab = yfmt if callable(yfmt) else (lambda t: R.fmt(t, yfmt))
    labs = [lab(t) + (" " + yunit if yunit and t == ticks[-1] else "") for t in ticks]
    px0, px1, py0, py1 = x0 + max(c.tw(l) for l in labs) + 8, x1 - right, y0 + top, y1 - 26
    f = lambda v: (v - vmin) / (vmax - vmin)
    fy = lambda v: py0 + (py1 - py0) * f(v) if flip else py1 - (py1 - py0) * f(v)
    xmin, xmax, xt = x
    fx = lambda v: px0 + (px1 - px0) * (v - xmin) / (xmax - xmin)
    for t, l in zip(ticks, labs):
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, l, anchor="r")
    c.d.line((px0, py1, px1, py1), fill=0)
    for v, l in xt:
        c.d.line((fx(v), py1, fx(v), py1 + 4), fill=0)
        c.text(fx(v), py1 + 3, l, anchor="m", lo=x0, hi=x1)
    return fx, fy, (px0, py0, px1, py1)


def _area(c, pts, base, pat):
    c.fill_poly([(pts[0][0], base)] + pts + [(pts[-1][0], base)], pat)


def _tab(c, x, y, t, fill=0):
    """Small inverted name tag, returns its right edge."""
    w = c.tw(t, 18, True) + 14
    c.d.rectangle((x, y, x + w, y + 24), fill=fill)
    c.text(x + 7, y, t, 18, True, fill=255 - fill)
    return x + w


# ---------------------------------------------------------------- sleep

def el_night_heart(c, node, box):
    box = R.title(c, node, box)
    v, a, y = node["values"], node["axis"], node["y"]
    hour = lambda i: a["from"] + (a["to"] - a["from"]) * i / (len(v) - 1)
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (a["from"], a["to"], [(t, _clk(t)) for t in a["marks"]]), yunit="bpm")
    pts = [(fx(hour(i)), fy(k)) for i, k in enumerate(v)]
    _area(c, pts, p[3], "light")
    _line(c, pts)
    if node.get("resting"):
        c.hdash(p[0], p[2], fy(node["resting"]))
        c.label(p[2] - 4, fy(node["resting"]) - 25, f"daytime resting HR {node['resting']}", anchor="r")
    i = v.index(min(v))
    x, yy = pts[i]
    c.vdots(x, yy, p[3], 3)
    c.d.ellipse((x - 9, yy - 9, x + 9, yy + 9), fill=255, outline=0, width=2)
    c.d.ellipse((x - 3, yy - 3, x + 3, yy + 3), fill=0)
    c.label(x, yy + 12, f"low point {v[i]} at {_clk(hour(i))}", lo=p[0], hi=p[2], bold=True)


def el_sleep_before_after(c, node, box):
    """Two rows of dots on a duration axis, one dot per night, the mean as a thick stroke."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, groups = node["axis"], node["groups"]
    left = max(c.tw(g["name"], 18, True) for g in groups) + 16
    px0, px1, py0, py1 = x0 + left, x1 - 84, y0 + 2, y1 - 26
    fx = lambda h: px0 + (px1 - px0) * (h - a["from"]) / (a["to"] - a["from"])
    for t in a["marks"]:
        c.vdots(fx(t), py0, py1, 4)
        c.text(fx(t), py1 + 3, R.fmt(t, "h:mm") + (" h" if t == a["marks"][-1] else ""), anchor="m", lo=x0, hi=x1)
    c.d.line((px0, py1, px1, py1), fill=0)
    rh = (py1 - py0) / len(groups)
    for i, g in enumerate(groups):
        cy, m = py0 + rh * (i + 0.5), _mean(g["values"])
        c.text(x0, cy - 23, g["name"], 18, True)
        c.text(x0, cy, f"{len(g['values'])} nights")
        c.d.line((px0, cy, px1, cy), fill=0)
        for k, v in enumerate(sorted(g["values"])):
            x, yy = fx(v), cy + (k % 3 - 1) * min(11, rh * 0.2)
            c.d.ellipse((x - 5, yy - 5, x + 5, yy + 5), fill=255 if i else 0, outline=0, width=2)
        c.d.rectangle((fx(m) - 2, cy - rh * 0.42, fx(m) + 2, cy + rh * 0.42), fill=0)
        c.text(x1, cy - 17, R.fmt(m, "h:mm"), 24, True, anchor="r")


def el_weekday_sleep(c, node, box):
    """Seven bars, the shortest night black, the average as a dashed line."""
    box = R.title(c, node, box)
    v, days = node["values"], node.get("days", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    m = _mean(v)
    fx, fy, p = _axes(c, box, (0, node.get("max", 9), node.get("marks", [0, 4, 8])), (0, len(v), []), top=28, yfmt="h:mm", yunit="h")
    for i, h in enumerate(v):
        _rect(c, (fx(i + 0.17), fy(h), fx(i + 0.83), p[3]), "black" if h == min(v) else "gray")
        c.text(fx(i + 0.5), p[3] + 3, days[i], 18, h == min(v), anchor="m")
    c.d.line((p[0], fy(m), p[2], fy(m)), fill=255, width=5)
    c.hdash(p[0], p[2], fy(m))
    for i, h in enumerate(v):
        c.label(fx(i + 0.5), (fy(min(v)) + p[3]) / 2 - 10, R.fmt(h, "h:mm"), bold=h == min(v))
    R.legend(c, [("average " + R.fmt(m, "h:mm"), lambda x, yy: c.hdash(x, x + 24, yy))], box)


def el_social_jetlag(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, rows = node["axis"], node["rows"]
    left = max(c.tw(r["name"], 18, True) for r in rows) + 12
    px0, px1, py0, py1 = x0 + left, x1 - 8, y0 + 34, y1 - 26
    fx = lambda h: px0 + (px1 - px0) * (h - a["from"]) / (a["to"] - a["from"])
    for t in a["marks"]:
        c.vdots(fx(t), py0, py1, 4)
        c.text(fx(t), py1 + 3, _clk(t), anchor="m", lo=x0, hi=x1)
    c.d.line((px0, py1, px1, py1), fill=0)
    rh = (py1 - py0) / len(rows)
    mids = []
    for i, r in enumerate(rows):
        cy, mid = py0 + rh * (i + 0.5), (r["from"] + r["to"]) / 2
        c.text(x0, cy - 13, r["name"], 18, True)
        _rect(c, (fx(r["from"]), cy - rh * 0.3, fx(r["to"]), cy + rh * 0.3), "gray" if i else "black")
        c.label(fx(r["from"]) - 6, cy - 13, _clk(r["from"]), anchor="r")
        c.label(fx(r["to"]) + 6, cy - 13, _clk(r["to"]), anchor="l")
        c.d.line((fx(mid), py0 - 8, fx(mid), cy + rh * 0.3), fill=0, width=2)
        c.d.rectangle((fx(mid) - 4, cy - 4, fx(mid) + 4, cy + 4), fill=255, outline=0)
        mids.append(mid)
    xa, xb = fx(min(mids)), fx(max(mids))
    c.d.line((xa, py0 - 8, xb, py0 - 8), fill=0, width=2)
    c.label((xa + xb) / 2, y0 - 2, f"middle of sleep {R.fmt(max(mids) - min(mids), 'h:mm')} h later", lo=x0, hi=x1, bold=True)


def el_sleep_score_row(c, node, box):
    """One circle per night, filled from the bottom by the score (0-100)."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    nights = node["nights"]
    cw = (x1 - x0) / len(nights)
    r = min(cw / 2 - 8, (y1 - y0 - 58) / 2)
    cy = y0 + 32 + r
    for i, n in enumerate(nights):
        cx, s = x0 + cw * (i + 0.5), n.get("score")
        if s is None:
            c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0)
            c.text(cx, cy - 15, "?", 24, anchor="m")
        else:
            for yy in range(math.ceil(cy + r - 2 * r * s / 100), round(cy + r)):
                half = math.sqrt(max(0, r * r - (yy - cy) ** 2))
                c.d.line((cx - half, yy, cx + half, yy), fill=0)
            c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0, width=2)
            c.text(cx, y0 - 2, str(s), 24, True, anchor="m")
        c.text(cx, cy + r + 3, n["day"], 18, bool(n.get("highlight")), anchor="m")


def el_wind_down(c, node, box):
    box = R.title(c, node, box)
    v, m, y = node["values"], node["minutes"], node["y"]
    xt = [(-t, f"−{t} min") for t in range(m, 0, -node.get("step", 15))] + [(0, "bed " + node["bed"])]
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (-m, 0, xt), top=26, right=10)
    pts = [(fx(-m + m * i / (len(v) - 1)), fy(k)) for i, k in enumerate(v)]
    _area(c, pts, p[3], "light")
    _line(c, pts)
    c.d.line((p[2], p[1], p[2], p[3]), fill=0, width=3)
    if node.get("calm"):
        c.hdash(p[0], p[2], fy(node["calm"]))
        c.label(p[0] + 6, fy(node["calm"]) + 2, f"calm below {node['calm']}", anchor="l")
    for e in node.get("events", []):
        x = fx(-e["before"])
        c.vdots(x, p[1], p[3], 3)
        c.d.polygon([(x - 5, p[1] - 6), (x + 5, p[1] - 6), (x, p[1] + 1)], fill=0)
        c.label(x, p[1] - 28, e["text"], lo=box[0], hi=box[2], bold=True)


def el_sleep_target_window(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, bed, wake, now = node["axis"], node["bed"], node["wake"], node.get("now")
    fx = lambda h: x0 + 10 + (x1 - x0 - 20) * (h - a["from"]) / (a["to"] - a["from"])
    by1 = y1 - 32
    by0 = max(y0 + 66, by1 - 54)
    cy = (by0 + by1) / 2
    c.d.line((fx(a["from"]), by1 + 4, fx(a["to"]), by1 + 4), fill=0)
    for t in a["marks"]:
        c.d.line((fx(t), by1 + 4, fx(t), by1 + 9), fill=0)
        c.text(fx(t), by1 + 9, _clk(t), anchor="m", lo=x0, hi=x1)
    c.d.rectangle((fx(bed), by0, fx(wake), by1), fill=0)
    c.text((fx(bed) + fx(wake)) / 2, cy - 16, R.fmt(wake - bed, "h:mm") + " h of sleep", 24, True, anchor="m", fill=255)
    for h, name in ((bed, "Bed"), (wake, "Alarm")):
        c.text(fx(h), by0 - 64, name, 18, anchor="m", lo=x0, hi=x1)
        c.text(fx(h), by0 - 44, _clk(h), 32, True, anchor="m", lo=x0, hi=x1)
    if now is not None and now < bed:
        for x in range(round(fx(now)), round(fx(bed)), 7):
            c.d.rectangle((x, cy - 1, x + 2, cy + 1), fill=0)
        c.d.ellipse((fx(now) - 7, cy - 7, fx(now) + 7, cy + 7), fill=0)
        c.text(fx(now), cy - 32, "now", 18, anchor="m", lo=x0)
        c.text((fx(now) + fx(bed)) / 2 + 6, cy + 3, "in " + R.fmt(bed - now, "h:mm") + " h", 18, anchor="m")


def el_first_cycle(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    names, m, marks = node["stages"], node.get("minutes", 90), node.get("marks", [])
    pats = node.get("pattern", ["white", "hatched", "gray", "black"])
    px0, px1, py0, py1 = x0 + max(c.tw(n) for n in names) + 10, x1 - 8, y0 + (28 if marks else 2), y1 - 26
    rh = (py1 - py0) / len(names)
    fx = lambda v: px0 + (px1 - px0) * v / m
    for i, n in enumerate(names):
        c.text(x0, py0 + rh * (i + 0.5) - 13, n)
        c.hdots(px0, px1, py0 + rh * (i + 0.5), 6)
    for t in range(0, m + 1, 15):
        c.d.line((fx(t), py1, fx(t), py1 + 4), fill=0)
        c.text(fx(t), py1 + 3, f"{t} min" if t == m else str(t), anchor="m", lo=x0, hi=x1)
    c.d.line((px0, py1, px1, py1), fill=0)
    last = None
    for s in node["spans"]:
        cy = py0 + rh * (s["stage"] + 0.5)
        b = (fx(s["from"]), cy - rh * 0.38, fx(s["to"]), cy + rh * 0.38)
        if last is not None:
            c.d.line((b[0], last, b[0], cy), fill=0, width=2)
        _rect(c, b, pats[s["stage"] % len(pats)])
        if b[2] - b[0] > 60 and rh > 30:
            c.label((b[0] + b[2]) / 2, cy - 13, f"{s['to'] - s['from']} min")
        last = cy
    for k in marks:
        x = fx(k["at"])
        c.vdots(x, py0, py1, 3)
        c.d.polygon([(x - 5, py0 - 6), (x + 5, py0 - 6), (x, py0 + 1)], fill=0)
        c.label(x, py0 - 28, k["text"], lo=x0, hi=x1, bold=True)


def el_breathing_night(c, node, box):
    box = R.title(c, node, box)
    v, a, y, band = node["values"], node["axis"], node["y"], node["band"]
    hour = lambda i: a["from"] + (a["to"] - a["from"]) * i / (len(v) - 1)
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (a["from"], a["to"], [(t, _clk(t)) for t in a["marks"]]), top=26, yunit="/min")
    c.fill((p[0], fy(band["to"]), p[2], fy(band["from"])), "light")
    for e in (band["from"], band["to"]):
        c.hdots(p[0], p[2], fy(e), 2)
    pts = [(fx(hour(i)), fy(k)) for i, k in enumerate(v)]
    _line(c, pts)
    i = max(range(len(v)), key=lambda k: max(v[k] - band["to"], band["from"] - v[k]))
    if not band["from"] <= v[i] <= band["to"]:
        x, yy = pts[i]
        c.d.ellipse((x - 10, yy - 10, x + 10, yy + 10), outline=0, width=2)
        c.label(x + 16, yy - 14, f"{v[i]:.1f} at {_clk(hour(i))}", anchor="l", hi=p[2], bold=True)
    R.legend(c, [(f"your usual {band['from']:.1f} to {band['to']:.1f}", lambda x, yy: _rect(c, (x + 2, yy - 7, x + 24, yy + 7), "light"))], box)


def el_sleep_month_ribbon(c, node, box):
    """One thin vertical bar per night, from bedtime (top) to wake-up on a clock axis."""
    box = R.title(c, node, box)
    nights, a, weekend = node["nights"], node["axis"], node.get("weekend", [])
    n = len(nights)
    fx, fy, p = _axes(c, box, (a["from"], a["to"], a["marks"]), (-0.7, n - 0.3, [(i, t) for i, t in node.get("x", [])]),
                      top=26 if weekend else 6, flip=True, yfmt=_clk)
    bw = max(3, (p[2] - p[0]) / n * 0.62)
    for i, night in enumerate(nights):
        if night is None:
            c.text(fx(i), (p[1] + p[3]) / 2 - 12, "?", anchor="m")
            continue
        _rect(c, (fx(i) - bw / 2, fy(night[0]), fx(i) + bw / 2, fy(night[1])), "gray" if i in weekend else "black")
    if weekend:
        sw = lambda pat: lambda x, yy: _rect(c, (x + 8, yy - 8, x + 20, yy + 8), pat)
        R.legend(c, [("before a workday", sw("black")), ("before a day off", sw("gray"))], box)


# ---------------------------------------------------------------- activities

def _km_ticks(marks):
    return [(t, R.fmt(t) + (" km" if t == marks[-1] else "")) for t in marks]


def el_elevation_profile(c, node, box):
    box = R.title(c, node, box)
    h, km, y = node["heights"], node["km"], node["y"]
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (0, km, _km_ticks(node["x_marks"])), top=30, yunit="m")
    pts = [(fx(km * i / (len(h) - 1)), fy(v)) for i, v in enumerate(h)]
    _area(c, pts, p[3], "gray")
    _line(c, pts)
    i = h.index(max(h))
    x, yy = pts[i]
    c.d.polygon([(x - 6, yy - 12), (x + 6, yy - 12), (x, yy - 3)], fill=0)
    c.label(x, yy - 36, f"{h[i]} m at km {km * i / (len(h) - 1):.1f}", lo=p[0], hi=p[2], bold=True)
    for k in node.get("marks", []):
        x = fx(k["km"])
        j = min(len(h) - 1, round(k["km"] / km * (len(h) - 1)))
        c.d.line((x, fy(h[j]) - 4, x, fy(h[j]) - 16), fill=0, width=2)
        c.label(x, fy(h[j]) - 40, k["text"], lo=p[0], hi=p[2])


def el_pace_profile(c, node, box):
    """Pace per kilometre as steps, faster is higher. The slowest kilometre is named."""
    box = R.title(c, node, box)
    v, y = node["values"], node["y"]
    n, avg = len(v), _mean(v)
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (0, n, _km_ticks(node["x_marks"])), top=26, flip=True, yfmt="m:ss", yunit="/km")
    pts = [q for i, k in enumerate(v) for q in ((fx(i), fy(k)), (fx(i + 1), fy(k)))]
    _area(c, pts, p[3], "light")
    _line(c, pts)
    c.hdash(p[0], p[2], fy(avg))
    c.label(p[0] + 6, fy(avg) + 2, "average " + _ms(avg), anchor="l")
    i = v.index(max(v))
    x, yy = fx(i + 0.5), fy(v[i])
    c.d.polygon([(x - 6, yy + 14), (x + 6, yy + 14), (x, yy + 5)], fill=0)
    c.label(x, yy + 15, f"slowest: km {i + 1}, {_ms(v[i])}", lo=p[0], hi=p[2], bold=True)


def el_pace_and_elevation(c, node, box):
    box = R.title(c, node, box)
    h, v, y = node["heights"], node["pace"], node["y"]
    n = len(v)
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (0, n, _km_ticks(node["x_marks"])), top=26, right=58, flip=True, yfmt="m:ss", yunit="/km")
    lo, hi = min(h), max(h)
    fe = lambda m: p[3] - (p[3] - p[1]) * 0.6 * (m - lo + (hi - lo) * 0.15) / ((hi - lo) * 1.15)
    hp = [(fx(n * i / (len(h) - 1)), fe(m)) for i, m in enumerate(h)]
    _area(c, hp, p[3], "light")
    _line(c, hp, 1)
    for m in (lo, hi):
        c.d.line((p[2], fe(m), p[2] + 5, fe(m)), fill=0)
        c.text(p[2] + 8, fe(m) - 12, f"{m} m")
    pts = [(fx(i + 0.5), fy(k)) for i, k in enumerate(v)]
    _line(c, pts)
    for x, yy in pts:
        c.d.ellipse((x - 4, yy - 4, x + 4, yy + 4), fill=0)
    R.legend(c, [("pace per km", lambda x, yy: c.d.line((x, yy, x + 24, yy), fill=0, width=3)),
                 ("elevation", lambda x, yy: _rect(c, (x + 2, yy - 7, x + 24, yy + 7), "light"))], box)


def el_heart_rate_zones_strip(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    segs = node["segments"]
    total = sum(s["min"] for s in segs)
    fx = lambda t: x0 + 4 + (x1 - x0 - 8) * t / total
    sy0, sy1 = y0 + 26, y1 - 58
    t = 0
    for s in segs:
        b = (fx(t), sy0, fx(t + s["min"]), sy1)
        _rect(c, b, ZONE_PAT[s["zone"] - 1])
        if b[2] - b[0] > 30:
            c.text((b[0] + b[2]) / 2, y0, f"Z{s['zone']}", 18, s["zone"] >= 4, anchor="m")
        t += s["min"]
    c.d.rectangle((fx(0), sy0, fx(total), sy1), outline=0, width=2)
    for k in range(0, total + 1, node.get("step", 10)):
        c.d.line((fx(k), sy1, fx(k), sy1 + 5), fill=0)
        c.text(fx(k), sy1 + 5, f"{k} min" if k + node.get("step", 10) > total else str(k), anchor="m", lo=x0, hi=x1)
    x = x0 + 4
    for z in range(1, 6):
        m = sum(s["min"] for s in segs if s["zone"] == z)
        _rect(c, (x, y1 - 20, x + 22, y1 - 4), ZONE_PAT[z - 1])
        x = c.text(x + 28, y1 - 24, f"Z{z}  {m} min")[0] + c.tw(f"Z{z}  {m} min") + 26


def _blocks_table(c, box, n, head, row):
    """Rows in one or two blocks side by side. head(bx, bw, y), row(i, bx, bw, y, rh)."""
    x0, y0, x1, y1 = box
    blocks = 2 if n > 6 else 1
    per = math.ceil(n / blocks)
    bw = (x1 - x0 - 36 * (blocks - 1)) / blocks
    rh = min(28, (y1 - y0 - 27) / per)
    if rh < 23:
        c.warn.append("table rows too tight")
    for b in range(blocks):
        bx = x0 + b * (bw + 36)
        head(bx, bw, y0 - 2)
        c.d.line((bx, y0 + 24, bx + bw, y0 + 24), fill=0, width=2)
        for r in range(per):
            i = b * per + r
            if i < n:
                yy = y0 + 27 + rh * r
                row(i, bx, bw, yy, rh)
                c.hdots(bx, bx + bw, yy + rh - 1, 3)


def el_split_table(c, node, box):
    box = R.title(c, node, box)
    s = node["splits"]
    lo, hi = min(k[0] for k in s), max(k[0] for k in s)
    fast = [k[0] for k in s].index(lo)

    def head(bx, bw, y):
        c.text(bx + 6, y, "km")
        c.text(bx + bw * 0.32, y, "pace", anchor="r")
        c.text(bx + bw * 0.37, y, "faster is longer")
        c.text(bx + bw - 6, y, "HR", anchor="r")

    def row(i, bx, bw, y, rh):
        inv = i == fast
        col = 255 if inv else 0
        if inv:
            c.d.rectangle((bx, y, bx + bw, y + rh - 2), fill=0)
        c.text(bx + 6, y + rh / 2 - 13, str(i + 1), 18, True, fill=col)
        c.text(bx + bw * 0.32, y + rh / 2 - 13, _ms(s[i][0]), 18, inv, anchor="r", fill=col)
        w = bw * 0.42 * (0.2 + 0.8 * (hi - s[i][0]) / ((hi - lo) or 1))
        c.d.rectangle((bx + bw * 0.37, y + rh / 2 - 6, bx + bw * 0.37 + w, y + rh / 2 + 5), fill=col)
        c.text(bx + bw - 6, y + rh / 2 - 13, str(s[i][1]), 18, inv, anchor="r", fill=col)

    _blocks_table(c, box, len(s), head, row)


def el_negative_split(c, node, box):
    """Two bars on a cut axis, the gap between their ends is the answer."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    hv, base = node["halves"], node["from"]
    secs = [k["seconds"] for k in hv]
    left = max(max(c.tw(k["name"], 18, True), c.tw(k["text"])) for k in hv) + 22
    px0, px1, py0, py1 = x0 + left, x1 - 170, y0 + 4, y1 - 26
    fx = lambda v: px0 + (px1 - px0) * (v - base) / (max(secs) - base)
    rh = (py1 - py0) / 2
    for t in node["marks"]:
        c.vdots(fx(t), py0, py1, 4)
        c.text(fx(t), py1 + 3, _ms(t), anchor="m")
    for i, k in enumerate(hv):
        cy = py0 + rh * (i + 0.5)
        c.text(x0, cy - 24, k["name"], 18, True)
        c.text(x0, cy - 1, k["text"])
        _rect(c, (px0, cy - rh * 0.32, fx(k["seconds"]), cy + rh * 0.32), "black" if k["seconds"] == min(secs) else "gray")
        for d in (5, 12):                                    # the axis does not start at zero
            c.d.line((px0 + d - 5, cy + rh * 0.32 + 4, px0 + d + 3, cy - rh * 0.32 - 4), fill=255, width=3)
        c.label(fx(k["seconds"]) - 8, cy - 12, _ms(k["seconds"]), anchor="r", bold=True)
    i = secs.index(min(secs))
    cy = py0 + rh * (i + 0.5)
    xa, xb = fx(min(secs)), fx(max(secs))
    for yy in range(round(py0), round(py1), 8):
        c.d.line((xb, yy, xb, yy + 4), fill=0, width=2)
    _rect(c, (xa, cy - rh * 0.32, xb, cy + rh * 0.32), "hatched")
    c.text(xb + 12, cy - 17, _ms(max(secs) - min(secs)) + " faster", 24, True)


def el_interval_bars(c, node, box):
    """Width is the duration, height the pace (faster is taller), rests are the gaps."""
    box = R.title(c, node, box)
    reps, rest, y = node["reps"], node["rest"], node["y"]
    avg = _mean(reps)
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (0, sum(reps) + rest * (len(reps) - 1), []), top=28, flip=True, yfmt="m:ss", yunit="/km")
    t = 0
    for i, s in enumerate(reps):
        b = (fx(t), fy(s), fx(t + s), p[3])
        _rect(c, b, "black" if s == max(reps) and node.get("mark_slowest", True) else "gray")
        c.text((b[0] + b[2]) / 2, p[3] + 3, str(i + 1), anchor="m")
        t += s
        if i < len(reps) - 1:
            c.hdots(fx(t) + 3, fx(t + rest) - 2, p[3] - 10, 3)
            c.hdots(fx(t) + 3, fx(t + rest) - 2, p[3] - 9, 3)
            t += rest
    c.d.line((p[0], fy(avg), p[2], fy(avg)), fill=255, width=5)
    c.hdash(p[0], p[2], fy(avg))
    t = 0
    for s in reps:
        c.label(fx(t + s / 2), (fy(max(reps)) + p[3]) / 2 - 8, _ms(s), bold=True)
        t += s + rest

    def dots(x, yy):
        c.hdots(x, x + 24, yy, 3)
        c.hdots(x, x + 24, yy + 1, 3)
    R.legend(c, [("average " + _ms(avg), lambda x, yy: c.hdash(x, x + 24, yy)), (f"rest {rest} s", dots)], box)


def el_cadence_line(c, node, box):
    """Cadence over the run, with the mean of the first and of the last part drawn in."""
    box = R.title(c, node, box)
    v, m, y = node["values"], node["minutes"], node["y"]
    k = max(2, round(len(v) * node.get("part", 0.25)))
    part = round(m * (k - 1) / (len(v) - 1))
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (0, m, [(t, f"{t} min" if t == m else str(t)) for t in range(0, m + 1, 15)]), top=8, yunit="spm")
    pts = [(fx(m * i / (len(v) - 1)), fy(s)) for i, s in enumerate(v)]
    _line(c, pts, 2)
    a, b = round(_mean(v[:k])), round(_mean(v[-k:]))
    c.d.line((pts[0][0], fy(a), pts[k - 1][0], fy(a)), fill=0, width=5)
    c.d.line((pts[-k][0], fy(b), pts[-1][0], fy(b)), fill=0, width=5)
    c.hdash(pts[k - 1][0], pts[-1][0], fy(a), 3, 4)
    c.label(pts[0][0] + 4, fy(a) + 6, f"first {part} min: {a}", anchor="l", bold=True)
    c.label(pts[-1][0] - 4, fy(b) + 6, f"last {part} min: {b}", anchor="r", bold=True)
    x = pts[-1][0] - 14
    c.arrow(x, fy(a) + 3, x, fy(b) - 5)
    c.label(x - 10, (fy(a) + fy(b)) / 2 - 12, f"−{a - b}" if a > b else f"+{b - a}", anchor="r", bold=True)


def el_drift(c, node, box):
    box = R.title(c, node, box)
    v, m, y = node["hr"], node["minutes"], node["y"]
    n = len(v)
    k = sum((i - (n - 1) / 2) * (s - _mean(v)) for i, s in enumerate(v)) / sum((i - (n - 1) / 2) ** 2 for i in range(n))
    a = _mean(v) - k * (n - 1) / 2
    b = a + k * (n - 1)
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (0, m, [(t, f"{t} min" if t + 10 > m else str(t)) for t in range(0, m + 1, 10)]),
                      top=28, right=118, yunit="bpm")
    for q in range(0, 40, 2):                                # the trend, dashed and sloped
        c.d.line((fx(m * q / 40), fy(a + (b - a) * q / 40), fx(m * (q + 1) / 40), fy(a + (b - a) * (q + 1) / 40)), fill=0, width=2)
    _line(c, [(fx(m * i / (n - 1)), fy(s)) for i, s in enumerate(v)])
    x = p[2] + 14
    c.hdots(p[0], x + 6, fy(a), 3)
    c.d.line((p[2], fy(b), x + 6, fy(b)), fill=0)
    c.arrow(x, fy(a), x, fy(b) + 2)
    c.text(x + 12, (fy(a) + fy(b)) / 2 - 17, f"+{round(b - a)} bpm", 24, True)
    c.d.line((p[0] + 4, box[1] + 11, p[0] + 44, box[1] + 11), fill=0, width=2)
    c.text(p[0] + 52, box[1] - 2, node["pace"])


def el_effort_blocks(c, node, box):
    """One block per session: width is duration, height is intensity, so the area is the load."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    ss = node["sessions"]
    gap = node.get("gap", 34)
    sc = (x1 - x0 - gap * (len(ss) - 1)) / sum(s["min"] for s in ss)
    py0, py1 = y0 + 26, y1 - 48
    load = [s["min"] * s["intensity"] for s in ss]
    c.d.line((x0, py1, x1, py1), fill=0)
    x = x0
    for s, l in zip(ss, load):
        w = s["min"] * sc
        b = (x, py1 - (py1 - py0) * s["intensity"], x + w, py1)
        _rect(c, b, "black" if l == max(load) else "gray")
        mid = x + w / 2
        c.text(mid, b[1] - 25, R.fmt(l), 18, True, anchor="m")
        c.text(mid, py1 + 3, s["day"], 18, True, anchor="m", lo=x0, hi=x1)
        c.text(mid, py1 + 24, f"{s['name']}, {s['min']} min", 18, anchor="m", lo=x0, hi=x1, maxw=w + gap - 6)
        x += w + gap


def el_session_card(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    c.d.rectangle(box, outline=0, width=3)
    x = _tab(c, x0 + 12, y0 + 12, node["sport"].upper())
    c.text(x + 12, y0 + 9, node["name"], 24, True)
    c.text(x1 - 14, y0 + 12, node["when"], 18, anchor="r")
    c.d.line((x0, y0 + 46, x1, y0 + 46), fill=0)
    by, bh = y0 + 46, y1 - y0 - 46
    wv = c.tw(node["distance"], 56, True)
    c.text(x0 + 18, by + bh / 2 - 40, node["distance"], 56, True)
    c.text(x0 + 18 + wv, by + bh / 2 - 8, " " + node["unit"], 24)
    fx0 = x0 + 18 + wv + c.tw(" " + node["unit"], 24) + 30
    facts, trace = node["facts"], node.get("trace")
    fx1 = x1 - (240 if trace else 12)
    cols = math.ceil(len(facts) / 2)
    for i, (name, value) in enumerate(facts):
        fx, fy = fx0 + (fx1 - fx0) * (i % cols) / cols, by + bh / 2 - 54 + 56 * (i // cols)
        c.text(fx, fy, name, 18)
        c.text(fx, fy + 20, value, 24, True)
    if trace:
        tx0, tx1, ty0, ty1 = x1 - 226, x1 - 16, by + 34, y1 - 14
        c.text(tx0, by + 8, node.get("trace_name", ""), 18)
        lo, hi = min(trace), max(trace)
        pts = [(tx0 + (tx1 - tx0) * i / (len(trace) - 1), ty1 - (ty1 - ty0) * (v - lo) / ((hi - lo) or 1)) for i, v in enumerate(trace)]
        _area(c, pts, ty1, "light")
        _line(c, pts, 2)
        c.d.line((tx0, ty1, tx1, ty1), fill=0)


def el_session_stack(c, node, box):
    """Activities as cards on top of each other, the newest on top with a thick border."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    ss = node["sessions"]
    rh = (y1 - y0 + 4) / len(ss)
    size = 24 if rh >= 38 else 18
    if rh < 30:
        c.warn.append("session_stack: cards too tight")
    tabw = max(c.tw(s["sport"].upper(), 18, True) for s in ss) + 14
    for i, s in enumerate(ss):
        b = (x0, y0 + rh * i, x1, y0 + rh * (i + 1) - 4)
        c.d.rectangle(b, outline=0, width=3 if i == 0 else 1)
        cy, x = (b[1] + b[3]) / 2, b[0] + 10
        _tab(c, x, cy - 12, s["sport"].upper(), 0 if i == 0 else 255)
        if i:
            c.d.rectangle((x, cy - 12, x + c.tw(s["sport"].upper(), 18, True) + 14, cy + 12), outline=0)
        c.text(x + tabw + 12, cy - 12, s["when"], 18)
        c.text(x + tabw + 130, cy - LINE_MID[size], s["name"], size, i == 0)
        c.text(b[2] - 210, cy - LINE_MID[size], s.get("distance", ""), size, True, anchor="r")
        c.text(b[2] - 110, cy - LINE_MID[size], s["time"], size, anchor="r")
        _rect(c, (b[2] - 94, cy - 7, b[2] - 12, cy + 7))
        c.d.rectangle((b[2] - 94, cy - 7, b[2] - 94 + 82 * s.get("load", 0), cy + 7), fill=0)


LINE_MID = {18: 13, 24: 17}


def el_lap_table(c, node, box):
    """Pool lengths: time and one dot per stroke, the slowest length inverted."""
    box = R.title(c, node, box)
    L = node["lengths"]
    slow = max(range(len(L)), key=lambda i: L[i][0])
    most = max(k[1] for k in L)

    def head(bx, bw, y):
        c.text(bx + 6, y, "no.")
        c.text(bx + 104, y, "time", anchor="r")
        c.text(bx + 122, y, "strokes")

    def row(i, bx, bw, y, rh):
        inv = i == slow
        col = 255 if inv else 0
        if inv:
            c.d.rectangle((bx, y, bx + bw, y + rh - 2), fill=0)
        c.text(bx + 6, y + rh / 2 - 13, str(i + 1), 18, True, fill=col)
        c.text(bx + 104, y + rh / 2 - 13, f"{L[i][0]:.1f} s", 18, inv, anchor="r", fill=col)
        step = min(10, (bw - 122 - 40) / most)
        for k in range(L[i][1]):
            x = bx + 124 + step * k
            c.d.ellipse((x, y + rh / 2 - 4, x + 6, y + rh / 2 + 2), fill=col)
        c.text(bx + bw - 6, y + rh / 2 - 13, str(L[i][1]), 18, True, anchor="r", fill=col)

    _blocks_table(c, box, len(L), head, row)


def el_swim_pace_bars(c, node, box):
    """One bar per 100 m on a time axis: rests are real gaps, sets are bracketed below."""
    box = R.title(c, node, box)
    sets, y = node["sets"], node["y"]
    total = sum(sum(s["paces"]) + s.get("rest", 0) * (len(s["paces"]) - 1) + s.get("rest_after", 0) for s in sets)
    fx, fy, p = _axes(c, (box[0], box[1], box[2], box[3] - 4), (y["min"], y["max"], y["marks"]), (0, total, []), top=26, flip=True, yfmt="m:ss", yunit="/100 m")
    t = 0
    for s in sets:
        t0 = t
        for i, v in enumerate(s["paces"]):
            _rect(c, (fx(t), fy(v), fx(t + v), p[3]), s.get("pattern", "gray"))
            t += v + (s.get("rest", 0) if i < len(s["paces"]) - 1 else 0)
        c.d.line((fx(t0), p[3] + 10, fx(t0), p[3] + 5, fx(t), p[3] + 5, fx(t), p[3] + 10), fill=0, width=2)
        c.text((fx(t0) + fx(t)) / 2, p[3] + 8, s["name"], anchor="m", lo=box[0], hi=box[2])
        if s.get("rest_after"):
            xa, xb = fx(t), fx(t + s["rest_after"])
            c.vdots((xa + xb) / 2, p[1], p[3], 3)
            c.label((xa + xb) / 2, box[1] - 2, f"rest {s['rest_after']} s", lo=box[0], hi=box[2])
            t += s["rest_after"]


def el_power_curve(c, node, box):
    """Best power over duration on a logarithmic time axis, chosen durations circled."""
    box = R.title(c, node, box)
    pts, y, lg = node["points"], node["y"], math.log
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (lg(pts[0][0]), lg(pts[-1][0]), [(lg(t), l) for t, l in node["x_marks"]]),
                      top=8, right=14, yunit="W")
    P = [(fx(lg(t)), fy(w)) for t, w in pts]
    _area(c, P, p[3], "light")
    _line(c, P)
    for t, w in pts:
        if t in node.get("highlight", []):
            x, yy = fx(lg(t)), fy(w)
            c.vdots(x, yy, p[3], 3)
            c.d.ellipse((x - 9, yy - 9, x + 9, yy + 9), fill=255, outline=0, width=3)
            c.label(x, yy - 36, f"{w} W", hi=p[2], bold=True)


def _bike(c, cx, cy, s):
    P = lambda x, y: (cx + x * s, cy + y * s)
    for wx in (-1.5, 1.5):
        x, y = P(wx, 0.5)
        c.d.ellipse((x - s, y - s, x + s, y + s), outline=0, width=4)
        c.d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=0)
    A, Fw, B, S, Hd = P(-1.5, 0.5), P(1.5, 0.5), P(-0.25, 0.5), P(-0.65, -0.7), P(1.0, -0.7)
    for a, b in ((A, B), (B, S), (S, Hd), (B, Hd), (A, S), (Hd, Fw), (S, P(-0.7, -0.9)), (Hd, P(0.93, -1.0))):
        c.d.line(a + b, fill=0, width=4)
    c.d.line(P(-0.98, -0.92) + P(-0.42, -0.92), fill=0, width=7)
    c.d.line(P(0.93, -1.0) + P(1.32, -1.0), fill=0, width=5)
    c.d.ellipse((B[0] - 7, B[1] - 7, B[0] + 7, B[1] + 7), fill=0)


def _shoe(c, cx, cy, s):
    P = lambda x, y: (cx + x * s, cy + y * s)
    pts = [P(-2, 0.5), P(-2, -0.55), P(-1.55, -0.8), P(-1.05, -0.6), P(-0.5, -0.1), P(0.8, 0.05), P(1.7, 0.2), P(2.05, 0.5)]
    c.d.line(pts + [pts[0]], fill=0, width=4, joint="curve")
    c.d.rectangle(P(-2.08, 0.5) + P(2.1, 0.78), fill=0)
    for k in range(3):
        c.d.line(P(-0.55 + k * 0.42, -0.02 + k * 0.05) + P(-0.3 + k * 0.42, -0.42 + k * 0.08), fill=0, width=3)


def el_gear_of_the_day(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    pw = min((x1 - x0) * 0.36, (y1 - y0) * 2.0)
    s = min(pw / 5.2, (y1 - y0) / 2.75)
    (_shoe if node.get("kind") == "shoe" else _bike)(c, x0 + pw / 2, (y0 + y1) / 2 - (0.2 * s if node.get("kind") != "shoe" else 0), s)
    tx = x0 + pw + 28
    y = y0 + max(0, (y1 - y0 - 156) / 2)
    c.text(tx, y, node["name"], 32, True, maxw=x1 - tx)
    c.text(tx, y + 44, node["today"], 24, maxw=x1 - tx)
    f = min(1, node["total"] / node["limit"])
    b = (tx, y + 88, x1 - 4, y + 110)
    _rect(c, b)
    c.d.rectangle((b[0], b[1], b[0] + (b[2] - b[0]) * f, b[3]), fill=0)
    c.text(tx, y + 114, f"{node['total']:,} km in total", 18, True)
    c.text(x1 - 4, y + 114, f"{node['limit_text']} {node['limit']:,} km", 18, anchor="r")
    c.d.line((b[2], b[1] - 6, b[2], b[3] + 4), fill=0, width=2)


def el_warmup_main_cooldown(c, node, box):
    box = R.title(c, node, box)
    parts, v, y = node["parts"], node["values"], node["y"]
    total = sum(k["min"] for k in parts)
    cuts = [sum(k["min"] for k in parts[:i]) for i in range(len(parts) + 1)]
    fx, fy, p = _axes(c, box, (y["min"], y["max"], y["marks"]), (0, total, [(t, f"{t} min" if t == total else str(t)) for t in cuts]), top=54, yunit="bpm")
    at = lambda t: min(len(v) - 1, round(t / total * (len(v) - 1)))
    for i, k in enumerate(parts):
        xa, xb = fx(cuts[i]), fx(cuts[i + 1])
        if i % 2:
            c.fill((xa, p[1], xb, p[3]), "light")
        c.d.line((xa + 3, p[1] - 2, xa + 3, p[1] - 8, xb - 3, p[1] - 8, xb - 3, p[1] - 2), fill=0, width=2)
        avg = round(_mean(v[at(cuts[i]):at(cuts[i + 1]) + 1]))
        c.text((xa + xb) / 2, box[1] - 2, k["name"], 18, True, anchor="m", lo=box[0], hi=box[2])
        c.text((xa + xb) / 2, box[1] + 20, f"{k['min']} min, {avg} bpm", 18, anchor="m", lo=box[0], hi=box[2])
        if i:
            c.d.line((xa, p[1] - 8, xa, p[3]), fill=0, width=2)
    _line(c, [(fx(total * i / (len(v) - 1)), fy(s)) for i, s in enumerate(v)])


def el_time_in_zone_bars(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    zs = node["zones"]
    total = sum(z["min"] for z in zs)
    top = max(z["min"] for z in zs)
    left = max(c.tw(z["name"], 18, True) + 10 + c.tw(z["range"]) for z in zs) + 14
    px0, px1 = x0 + left, x1 - 124
    rh = (y1 - y0) / len(zs)
    if rh < 24:
        c.warn.append("time_in_zone_bars: rows too tight")
    for i, z in enumerate(zs):
        cy, strong = y0 + rh * (i + 0.5), z["min"] == top
        nx = c.text(x0, cy - 13, z["name"], 18, True)
        c.text(x0 + c.tw(z["name"], 18, True) + 10, cy - 13, z["range"])
        c.vdots(px0, cy - rh / 2, cy + rh / 2, 2)
        xe = px0 + (px1 - px0) * z["min"] / top
        if z["min"]:
            _rect(c, (px0, cy - rh * 0.34, xe, cy + rh * 0.34), ZONE_PAT[z["zone"] - 1], 2 if strong else 1)
        c.text(xe + 8, cy - 13, f"{z['min']} min", 18, strong)
        c.text(x1, cy - 13, f"{round(100 * z['min'] / total)} %", 18, strong, anchor="r")


def el_stop_marks(c, node, box):
    """The activity on a clock axis: thick where moving, a gap where standing."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    segs, start = node["segments"], node["start"]
    total = sum(s.get("min", 0) + s.get("stop", 0) for s in segs)
    end = start + total / 60
    fx = lambda h: x0 + 8 + (x1 - x0 - 16) * (h - start) / (end - start)
    by1 = y1 - 34
    by0 = max(y0 + 54, by1 - 44)
    cy = (by0 + by1) / 2
    c.hdots(fx(start), fx(end), cy, 3)
    t = start
    for s in segs:
        if "min" in s:
            c.d.rectangle((fx(t), by0, fx(t + s["min"] / 60), by1), fill=0)
            t += s["min"] / 60
        else:
            xa, xb = fx(t), fx(t + s["stop"] / 60)
            c.d.line((xa, by0 - 8, xa, by0 - 14, xb, by0 - 14, xb, by0 - 8), fill=0, width=2)
            c.label((xa + xb) / 2, by0 - 40, f"{s['stop']} min", lo=x0, hi=x1, bold=True)
            if s.get("text"):
                c.text((xa + xb) / 2, by0 - 62, s["text"], 18, anchor="m", lo=x0, hi=x1)
            t += s["stop"] / 60
    c.d.line((fx(start), by1 + 5, fx(end), by1 + 5), fill=0)
    marks = [start] + [h / 2 for h in range(math.ceil(start * 2 + 0.6), math.floor(end * 2 - 0.6) + 1)] + [end]
    for h in marks:
        c.d.line((fx(h), by1 + 5, fx(h), by1 + 10), fill=0)
        c.text(fx(h), by1 + 10, _clk(h), 18, h in (start, end), anchor="m", lo=x0, hi=x1)


def el_brick(c, node, box):
    """Two activities as joined blocks, the changeover as a narrow hatched block between them."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    parts = node["parts"]
    cw = max([c.tw(k["name"]) for k in parts if "sport" not in k] + [60]) + 44
    acts = [k for k in parts if "sport" in k]
    sc = (x1 - x0 - cw * (len(parts) - len(acts))) / sum(k["min"] for k in acts)
    x = x0
    for k in parts:
        if "sport" in k:
            w = k["min"] * sc
            c.d.rectangle((x, y0, x + w, y1), outline=0, width=3)
            _tab(c, x + 12, y0 + 12, k["sport"].upper())
            c.text(x + 12 + c.tw(k["sport"].upper(), 18, True) + 26, y0 + 12, k.get("distance", ""), 18)
            c.text(x + 12, y0 + 42, k["time"], 32, True)
            for i, l in enumerate(k.get("lines", [])):
                c.text(x + 12, y0 + 88 + 24 * i, l, 18, maxw=w - 20)
        else:
            w = cw
            _rect(c, (x, y0 + 14, x + w, y1 - 14), "hatched")
            mid, cy = x + w / 2, (y0 + y1) / 2
            c.d.rectangle((mid - w / 2 + 12, cy - 36, mid + w / 2 - 12, cy + 36), fill=255, outline=0)
            c.text(mid, cy - 34, k["name"], 18, anchor="m")
            c.text(mid, cy - 14, k["change"], 32, True, anchor="m")
        x += w


ELEMENTS = {"night_heart": el_night_heart, "sleep_before_after": el_sleep_before_after, "weekday_sleep": el_weekday_sleep,
            "social_jetlag": el_social_jetlag, "sleep_score_row": el_sleep_score_row, "wind_down": el_wind_down,
            "sleep_target_window": el_sleep_target_window, "first_cycle": el_first_cycle, "breathing_night": el_breathing_night,
            "sleep_month_ribbon": el_sleep_month_ribbon, "elevation_profile": el_elevation_profile, "pace_profile": el_pace_profile,
            "pace_and_elevation": el_pace_and_elevation, "heart_rate_zones_strip": el_heart_rate_zones_strip, "split_table": el_split_table,
            "negative_split": el_negative_split, "interval_bars": el_interval_bars, "cadence_line": el_cadence_line, "drift": el_drift,
            "effort_blocks": el_effort_blocks, "session_card": el_session_card, "session_stack": el_session_stack, "lap_table": el_lap_table,
            "swim_pace_bars": el_swim_pace_bars, "power_curve": el_power_curve, "gear_of_the_day": el_gear_of_the_day,
            "warmup_main_cooldown": el_warmup_main_cooldown, "time_in_zone_bars": el_time_in_zone_bars, "stop_marks": el_stop_marks,
            "brick": el_brick}


# ---------------------------------------------------------------- example data (made up)

NIGHT_HR = [63, 62, 60, 59, 57, 56, 55, 53, 52, 52, 51, 50, 49, 50, 49, 48, 48, 47, 47, 48, 47, 46, 46, 47, 46, 45, 46, 45, 45, 44,
            45, 45, 46, 46, 47, 46, 47, 48, 48, 49, 48, 49, 50, 51, 50, 52, 53]                     # 23:00 to 06:40, every 10 min
BREATH = [14.6, 14.2, 14.0, 13.8, 13.6, 13.9, 13.5, 13.7, 14.1, 15.2, 16.4, 15.0, 13.8, 13.6, 13.4, 13.7, 13.5, 13.9, 13.6, 13.8,
          14.0, 14.3, 14.1, 14.5]                                                                # 23:00 to 06:40, every 20 min
WEEKEND = [2, 3, 9, 10, 16, 17, 23, 24]                                                           # nights from 21 Oct on
MONTH = [[round((24.5 if i in WEEKEND else 23.2) + 0.35 * math.sin(i * 2.3), 2),
          round((32.4 if i in WEEKEND else 30.6) + 0.3 * math.sin(i * 1.7 + 1), 2)] for i in range(30)]
HILL = [round(210 + 132 * math.exp(-((0.4 * i - 7.2) / 2.2) ** 2) + 46 * math.exp(-((0.4 * i - 2.4) / 0.9) ** 2) + 5 * math.sin(i * 0.9)) for i in range(32)]
HM_PACE = [305, 302, 300, 299, 301, 300, 298, 300, 299, 301, 300, 302, 301, 303, 305, 308, 312, 318, 325, 322, 315]
ROLL = [182, 184, 188, 196, 210, 228, 244, 252, 248, 236, 220, 206, 196, 192, 196, 208, 222, 226, 214, 196, 184]
CADENCE = [171, 172, 173, 172, 172, 173, 172, 171, 172, 172, 171, 172, 171, 170, 171, 170, 169, 170, 169, 168, 168, 167, 167, 166,
           166, 165, 165, 164, 164, 163, 162]
DRIFT = [round(141 + 9 * i / 28 + 1.3 * math.sin(i * 1.7)) for i in range(29)]
TEMPO_HR = [118, 131, 139, 144, 149, 152, 155, 157, 158, 160, 159, 161, 162, 161, 163, 164, 163, 165, 166, 168, 160, 149]
SESSION_HR = ([round(104 + 31 * i / 13 + 2 * math.sin(i)) for i in range(14)] + [round(158 + 8 * math.sin(i * 0.83)) for i in range(38)]
              + [round(150 - 32 * i / 9) for i in range(10)])

SPECS = [
    (121, "night_heart", {"question": "When did my body calm down?", "frame": RUN("07:10", 78),
        "header": {"label": "HEART RATE LAST NIGHT", "title": "Lowest at 03:50, almost five hours in"},
        "content": {"columns": [
            {"weight": 4, "element": "night_heart", "values": NIGHT_HR, "resting": 48,
             "axis": {"from": 23, "to": 30 + 40 / 60, "marks": [23, 25, 27, 29]}, "y": {"min": 34, "max": 66, "marks": [40, 50, 60]}},
            {"element": "number", "title": "Night average", "value": "50", "unit": "bpm", "sub": "usual 49"}]},
        "sentence": "A late low point: the tempo run at 18:00 kept your pulse up."}),

    (122, "sleep_before_after", {"question": "Do I sleep worse after hard days?", "frame": RUN("20:30"),
        "header": {"label": "SLEEP, LAST 21 NIGHTS", "title": "44 minutes less sleep after hard days"},
        "content": {"element": "sleep_before_after", "axis": {"from": 5.5, "to": 8.5, "marks": [6, 7, 8]}, "groups": [
            {"name": "After hard days", "values": [6.4, 6.9, 6.1, 6.7, 7.0, 6.5, 6.3, 6.8, 6.6]},
            {"name": "After rest days", "values": [7.2, 7.5, 7.0, 7.6, 7.3, 7.1, 7.8, 7.4, 6.9, 7.3, 7.5, 7.2]}]},
        "sentence": "Yes. Hard sessions end after 19:00, and you fall asleep later."}),

    (123, "weekday_sleep", {"question": "Which night is my shortest?", "frame": RUN("20:30"),
        "header": {"label": "SLEEP BY NIGHT, 8 WEEKS", "title": "Sunday night is your shortest: 6:12"},
        "content": {"columns": [
            {"weight": 4, "element": "weekday_sleep", "values": [7.1, 7.0, 6.8, 7.2, 7.6, 8.1, 6.2]},
            {"element": "number", "title": "Sun against Sat", "value": "−1:54", "unit": "h"}]},
        "sentence": "You go to bed late on Sunday, but the alarm stays at 06:30."}),

    (124, "social_jetlag", {"question": "How far do my weekends shift?", "frame": RUN("20:30"),
        "header": {"label": "SLEEP WINDOW, 4 WEEKS", "title": "Weekends shift your night by 1:50 h"},
        "content": {"element": "social_jetlag", "axis": {"from": 21, "to": 34, "marks": [22, 24, 26, 28, 30, 32, 34]}, "rows": [
            {"name": "Mon to Fri", "from": 23 + 10 / 60, "to": 30 + 40 / 60}, {"name": "Sat, Sun", "from": 24 + 50 / 60, "to": 32 + 40 / 60}]},
        "sentence": "Like flying two time zones west every Friday and back on Monday."}),

    (125, "sleep_score_row", {"question": "How were my last seven nights?", "frame": RUN("07:10", 78),
        "header": {"label": "SLEEP QUALITY, 7 NIGHTS", "title": "Five good nights, two weak ones"},
        "content": {"element": "sleep_score_row", "nights": [
            {"day": "Sat", "score": 81}, {"day": "Sun", "score": 64}, {"day": "Mon", "score": 77}, {"day": "Tue", "score": 85},
            {"day": "Wed", "score": 58}, {"day": "Thu", "score": 72}, {"day": "last night", "score": 88, "highlight": True}]},
        "sentence": "Both weak nights followed evenings with a late dinner."}),

    (126, "wind_down", {"question": "Do I calm down before bed?", "frame": RUN("07:10", 78),
        "header": {"label": "STRESS BEFORE BED, YESTERDAY", "title": "Calm only 15 minutes before bed"},
        "content": {"columns": [
            {"weight": 4, "element": "wind_down", "values": [58, 61, 55, 57, 52, 49, 44, 38, 35, 29, 26, 22, 20], "minutes": 60, "bed": "22:45",
             "calm": 30, "events": [{"before": 30, "text": "screen off 22:15"}], "y": {"min": 0, "max": 70, "marks": [0, 30, 60]}},
            {"element": "number", "title": "At bedtime", "value": "20", "sub": "an hour earlier 58"}]},
        "sentence": "Stress fell once the screen was off. Try 21:45 tonight."}),

    (127, "sleep_target_window", {"question": "When should I go to bed?", "frame": RUN("20:15", 34),
        "header": {"label": "TONIGHT", "title": "In bed by 22:30 for eight hours"},
        "content": {"element": "sleep_target_window", "now": 20.25, "bed": 22.5, "wake": 30.5,
                    "axis": {"from": 19.5, "to": 32, "marks": [20, 22, 24, 26, 28, 30, 32]}},
        "sentence": "You are 50 minutes short this week, and the long run is tomorrow."}),

    (128, "first_cycle", {"question": "Did I fall asleep quickly?", "frame": RUN("07:10", 78),
        "header": {"label": "FIRST 90 MINUTES OF THE NIGHT", "title": "Asleep after 9 minutes, deep after 24"},
        "content": {"element": "first_cycle", "stages": ["Awake", "REM", "Light", "Deep"], "minutes": 90,
                    "marks": [{"at": 9, "text": "asleep after 9 min"}],
                    "spans": [{"stage": 0, "from": 0, "to": 9}, {"stage": 2, "from": 9, "to": 24}, {"stage": 3, "from": 24, "to": 58},
                              {"stage": 2, "from": 58, "to": 71}, {"stage": 1, "from": 71, "to": 84}, {"stage": 2, "from": 84, "to": 90}]},
        "sentence": "Yes. 34 minutes of deep sleep in the first cycle is a strong start."}),

    (129, "breathing_night", {"question": "Was my breathing normal?", "frame": RUN("07:10", 78),
        "header": {"label": "BREATHING RATE LAST NIGHT", "title": "Normal, except for a rise at 02:20"},
        "content": {"columns": [
            {"weight": 4, "element": "breathing_night", "values": BREATH, "band": {"from": 12.5, "to": 15.5},
             "axis": {"from": 23, "to": 30 + 40 / 60, "marks": [23, 25, 27, 29]}, "y": {"min": 11, "max": 18, "marks": [12, 14, 16, 18]}},
            {"element": "number", "title": "Night average", "value": "14.1", "sub": "breaths per minute"}]},
        "sentence": "One short rise fits a restless phase. Nothing to worry about."}),

    (130, "sleep_month_ribbon", {"question": "Show me a month of nights.", "frame": RUN("07:10", 78),
        "header": {"label": "30 NIGHTS", "title": "Steady on workdays, an hour later on days off"},
        "content": {"element": "sleep_month_ribbon", "nights": MONTH, "weekend": WEEKEND,
                    "axis": {"from": 22, "to": 33.5, "marks": [22, 25, 28, 31]}, "x": [[0, "21 Oct"], [11, "1 Nov"], [20, "10 Nov"], [29, "19 Nov"]]},
        "sentence": "Bedtime moves, the length stays: about 7:30 h every night."}),

    (131, "elevation_profile", {"question": "How hilly was it?", "frame": RUN("12:40", 35),
        "header": {"label": "TODAY'S TRAIL RUN, 12.4 KM", "title": "One big climb in the middle, 155 m in total"},
        "content": {"columns": [
            {"weight": 4, "element": "elevation_profile", "heights": HILL, "km": 12.4, "x_marks": [0, 3, 6, 9, 12],
             "y": {"min": 180, "max": 380, "marks": [200, 300]}},
            {"element": "number", "title": "Ascent", "value": "155", "unit": "m"}]},
        "sentence": "Hilly for you: twice the climbing of your usual Friday loop."}),

    (132, "pace_profile", {"question": "Where did I slow down?", "frame": RUN("13:05", 22),
        "header": {"label": "HALF MARATHON, PACE PER KM", "title": "Even until km 15, then 25 s slower"},
        "content": {"element": "pace_profile", "values": HM_PACE, "x_marks": [0, 5, 10, 15, 20],
                    "y": {"min": 285, "max": 352, "marks": [290, 310, 330]}},
        "sentence": "The last 6 km cost you about 100 seconds against an even race."}),

    (133, "pace_and_elevation", {"question": "Did the hills cost me pace?", "frame": RUN("18:55", 38),
        "header": {"label": "TODAY'S RUN, 10 KM", "title": "Each climb cost you about 30 s per km"},
        "content": {"element": "pace_and_elevation", "heights": ROLL, "pace": [302, 312, 334, 322, 292, 288, 300, 320, 304, 290],
                    "x_marks": [0, 2, 4, 6, 8, 10], "y": {"min": 270, "max": 350, "marks": [280, 300, 320, 340]}},
        "sentence": "Yes, but you won it back downhill: 5:06 on average, as planned."}),

    (134, "heart_rate_zones_strip", {"question": "When was I in which zone?", "frame": RUN("18:55", 38),
        "header": {"label": "TODAY'S RUN, 60 MINUTES", "title": "Three clean blocks in zone 4"},
        "content": {"element": "heart_rate_zones_strip", "segments": [
            {"min": 6, "zone": 1}, {"min": 14, "zone": 2}, {"min": 6, "zone": 3}, {"min": 5, "zone": 4}, {"min": 3, "zone": 2},
            {"min": 5, "zone": 4}, {"min": 3, "zone": 2}, {"min": 5, "zone": 4}, {"min": 3, "zone": 2}, {"min": 4, "zone": 3}, {"min": 6, "zone": 2}]},
        "sentence": "Your pulse came down to zone 2 in every break, as it should."}),

    (135, "split_table", {"question": "Give me my splits.", "frame": RUN("18:55", 38),
        "header": {"label": "TODAY'S RUN, 10 KM IN 50:20", "title": "Faster every kilometre, the last in 4:49"},
        "content": {"element": "split_table", "splits": [[312, 142], [308, 148], [305, 151], [306, 153], [303, 154], [301, 156], [302, 157],
                                                         [298, 159], [296, 162], [289, 168]]},
        "sentence": "A textbook progression run."}),

    (136, "negative_split", {"question": "Did I run the second half faster?", "frame": RUN("13:05", 22),
        "header": {"label": "HALF MARATHON IN 1:44:08", "title": "Yes: the second half was 1:12 faster"},
        "content": {"element": "negative_split", "from": 2880, "marks": [2880, 3000, 3120], "halves": [
            {"name": "First half", "seconds": 3160, "text": "5:00 /km"}, {"name": "Second half", "seconds": 3088, "text": "4:53 /km"}]},
        "sentence": "You held back early and had enough left for the last 5 km."}),

    (137, "interval_bars", {"question": "Were my intervals even?", "frame": RUN("19:20", 36),
        "header": {"label": "6 × 1000 M", "title": "Five even repetitions, the last one faded"},
        "content": {"element": "interval_bars", "reps": [242, 240, 241, 243, 245, 249], "rest": 90,
                    "y": {"min": 225, "max": 265, "marks": [230, 240, 250, 260]}},
        "sentence": "Within 5 seconds until the fifth. Rest two minutes next time."}),

    (138, "cadence_line", {"question": "Did my cadence drop when I got tired?", "frame": RUN("11:50", 33),
        "header": {"label": "CADENCE, 60 MINUTE RUN", "title": "From 172 down to 164 steps per minute"},
        "content": {"element": "cadence_line", "values": CADENCE, "minutes": 60, "y": {"min": 158, "max": 176, "marks": [160, 165, 170, 175]}},
        "sentence": "Yes, from minute 30 on. Shorter, quicker steps help when you tire."}),

    (139, "drift", {"question": "Did my heart rate drift?", "frame": RUN("11:50", 33),
        "header": {"label": "HEART RATE, 70 MINUTES AT ONE PACE", "title": "Up 9 beats at the same pace"},
        "content": {"element": "drift", "hr": DRIFT, "minutes": 70, "pace": "pace steady at 5:30 /km", "y": {"min": 138, "max": 154, "marks": [140, 145, 150]}},
        "sentence": "A drift of 6 % is normal for 70 minutes. Drink a little earlier."}),

    (140, "effort_blocks", {"question": "Which session was the heaviest?",
        "frame": F("19:10", "Sunday, 22 November", "4°, clear, dry all day", "Today: done", "Next run on Tuesday", "Week 42 / 40 km", 41),
        "header": {"label": "THIS WEEK, LOAD PER SESSION", "title": "Saturday's long run was the heaviest"},
        "content": {"element": "effort_blocks", "title": "width: duration, height: intensity, number: load", "sessions": [
            {"day": "Mon", "name": "Easy", "min": 40, "intensity": 0.5}, {"day": "Wed", "name": "Intervals", "min": 50, "intensity": 0.9},
            {"day": "Thu", "name": "Easy", "min": 35, "intensity": 0.55}, {"day": "Sat", "name": "Long run", "min": 95, "intensity": 0.65},
            {"day": "Sun", "name": "Jog", "min": 25, "intensity": 0.4}]},
        "sentence": "Wednesday was harder per minute, Saturday cost more in total."}),

    (141, "session_card", {"question": "What was my last session?", "frame": RUN("07:10", 78),
        "header": {"label": "LAST SESSION", "title": "Yesterday's tempo run, right on target"},
        "content": {"element": "session_card", "sport": "Run", "name": "Tempo run by the river", "when": "Thu 19 Nov, 17:42",
                    "distance": "10.2", "unit": "km", "trace": TEMPO_HR, "trace_name": "heart rate",
                    "facts": [["Time", "51:36"], ["Pace", "5:04 /km"], ["Heart rate", "156 bpm"], ["Ascent", "84 m"]]},
        "sentence": "Target pace was 5:05. Your heart rate stayed under the threshold."}),

    (142, "session_stack", {"question": "What did I do lately?", "frame": RUN("07:10", 78),
        "header": {"label": "LAST FIVE SESSIONS", "title": "Three runs, one ride, one strength session"},
        "content": {"element": "session_stack", "sessions": [
            {"sport": "Run", "when": "Thu 19 Nov", "name": "Tempo run", "distance": "10.2 km", "time": "0:52 h", "load": 0.8},
            {"sport": "Run", "when": "Tue 17 Nov", "name": "Easy run", "distance": "7.8 km", "time": "0:46 h", "load": 0.35},
            {"sport": "Bike", "when": "Sun 15 Nov", "name": "Easy spin", "distance": "32 km", "time": "1:22 h", "load": 0.3},
            {"sport": "Run", "when": "Sat 14 Nov", "name": "Long run", "distance": "18.0 km", "time": "1:44 h", "load": 0.75},
            {"sport": "Gym", "when": "Thu 12 Nov", "name": "Core and legs", "time": "0:30 h", "load": 0.4}]}}),

    (143, "lap_table", {"question": "How even were my lengths?",
        "frame": F("19:45", "Tuesday, 18 August", "24°, sunny, dry", "Today: swim done", "Tomorrow: bike 2 h easy", "Week 4.0 / 11 h", 44),
        "header": {"label": "250 M TEST, 25 M POOL, 4:24", "title": "Each length slower, five more strokes"},
        "content": {"element": "lap_table", "lengths": [[24.8, 17], [25.1, 17], [25.4, 18], [25.9, 18], [26.2, 19], [26.4, 19], [26.9, 20],
                                                        [27.3, 21], [27.8, 21], [28.4, 22]]},
        "sentence": "Your stroke shortens as you tire: from 17 strokes to 22."}),

    (144, "swim_pace_bars", {"question": "How did my swim go?",
        "frame": F("19:45", "Tuesday, 18 August", "24°, sunny, dry", "Today: swim done", "Tomorrow: bike 2 h easy", "Week 4.0 / 11 h", 44),
        "header": {"label": "SWIM, 1.5 KM, PACE PER 100 M", "title": "Main set faded from 1:48 to 1:55"},
        "content": {"element": "swim_pace_bars", "y": {"min": 95, "max": 140, "marks": [100, 120, 140]}, "sets": [
            {"name": "Warm-up 400 m", "paces": [125, 123, 122, 122], "rest_after": 60},
            {"name": "Main set 8 × 100 m, 20 s rest", "paces": [108, 107, 108, 109, 110, 112, 113, 115], "rest": 20, "rest_after": 45, "pattern": "black"},
            {"name": "Cool-down 300 m", "paces": [128, 130, 131]}]},
        "sentence": "The first four were even. Take 30 s rest to hold 1:48 for all eight."}),

    (145, "power_curve", {"question": "What can I hold for 20 minutes?", "frame": BIKE("17:30", 40),
        "header": {"label": "BEST POWER, THIS SEASON", "title": "248 W for 20 minutes, 221 W for an hour"},
        "content": {"element": "power_curve", "highlight": [1200, 3600],
                    "points": [[5, 820], [15, 690], [30, 560], [60, 430], [120, 360], [300, 300], [600, 268], [1200, 248], [1800, 238],
                               [3600, 221], [7200, 196], [10800, 178]],
                    "x_marks": [[5, "5 s"], [30, "30 s"], [60, "1 min"], [300, "5 min"], [1200, "20 min"], [3600, "1 h"], [10800, "3 h"]],
                    "y": {"min": 100, "max": 900, "marks": [200, 400, 600, 800]}},
        "sentence": "Your sprint peaks at 820 W. The 20 minute value sets your zones."}),

    (146, "gear_of_the_day", {"question": "What did I ride today?", "frame": BIKE("14:30", 38),
        "header": {"label": "TODAY'S RIDE", "title": "The gravel bike: 620 km until the chain is due"},
        "content": {"element": "gear_of_the_day", "kind": "bike", "name": "Gravel bike", "today": "Today 68 km in 3:02 h",
                    "total": 4380, "limit": 5000, "limit_text": "new chain at"},
        "sentence": "About five weeks at your pace. I will remind you at 4,800 km."}),

    (147, "warmup_main_cooldown", {"question": "How long was my warm-up?", "frame": RUN("19:20", 36),
        "header": {"label": "TODAY'S SESSION, 61 MINUTES", "title": "14 minutes of warm-up, 38 of work"},
        "content": {"element": "warmup_main_cooldown", "values": SESSION_HR, "y": {"min": 95, "max": 175, "marks": [100, 130, 160]},
                    "parts": [{"name": "Warm-up", "min": 14}, {"name": "Main part", "min": 38}, {"name": "Cool-down", "min": 9}]},
        "sentence": "The warm-up is fine. Give the cool-down five more minutes."}),

    (148, "time_in_zone_bars", {"question": "How hard was that?", "frame": RUN("11:20", 24),
        "header": {"label": "10 KM RACE, 50 MINUTES", "title": "Hard: 33 of 50 minutes in zones 4 and 5"},
        "content": {"columns": [
            {"weight": 3, "element": "time_in_zone_bars", "zones": [
                {"zone": 5, "name": "Z5", "range": "over 172", "min": 6}, {"zone": 4, "name": "Z4", "range": "158 to 172", "min": 27},
                {"zone": 3, "name": "Z3", "range": "144 to 157", "min": 12}, {"zone": 2, "name": "Z2", "range": "126 to 143", "min": 4},
                {"zone": 1, "name": "Z1", "range": "under 126", "min": 1}]},
            {"element": "number", "title": "Average", "value": "163", "unit": "bpm", "sub": "max 178"}]},
        "sentence": "That is what a race should look like. Two easy days now."}),

    (149, "stop_marks", {"question": "How long did I stand still?", "frame": BIKE("14:10", 36),
        "header": {"label": "TODAY'S RIDE, 10:00 TO 13:29", "title": "34 minutes standing, 22 of them at the café"},
        "content": {"columns": [
            {"weight": 4, "element": "stop_marks", "start": 10, "segments": [
                {"min": 48}, {"stop": 4, "text": "level crossing"}, {"min": 55}, {"stop": 22, "text": "café"}, {"min": 40},
                {"stop": 8, "text": "photo stop"}, {"min": 32}]},
            {"element": "number", "title": "Moving", "value": "2:55", "unit": "h", "sub": "of 3:29 h"}]},
        "sentence": "Moving average 25.4 km/h. With the stops it comes to 21.3."}),

    (150, "brick", {"question": "How was my transition?", "frame": TRI("12:15", 30),
        "header": {"label": "BRICK SESSION", "title": "Off the bike and running in 1:48"},
        "content": {"element": "brick", "parts": [
            {"sport": "Bike", "distance": "40 km", "min": 74.3, "time": "1:14:20", "lines": ["32.3 km/h", "142 bpm on average"]},
            {"name": "Changeover", "change": "1:48"},
            {"sport": "Run", "distance": "10 km", "min": 49.8, "time": "49:50", "lines": ["4:59 /km", "158 bpm on average"]}]},
        "sentence": "20 s quicker than in July. First run km in 5:12, then steady."}),
]
