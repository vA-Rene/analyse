"""Kit ideas 61 to 90: distributions (61-68) and calendars (69-90). All numbers are made up."""
import math
import render as R
from _common import RUN, BIKE, TRI, F

WD = ("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")
MON = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


# ---------------------------------------------------------------- private helpers

def _kde(vals, lo, hi, bw, n=96):
    xs = [lo + (hi - lo) * i / n for i in range(n + 1)]
    return xs, [sum(math.exp(-0.5 * ((x - v) / bw) ** 2) for v in vals) / len(vals) for x in xs]


def _median(vals):
    return sorted(vals)[len(vals) // 2]


def _dotted(c, pts, gap=6):
    for a, b in zip(pts, pts[1:]):
        steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / gap))
        for s in range(steps):
            x, y = a[0] + (b[0] - a[0]) * s / steps, a[1] + (b[1] - a[1]) * s / steps
            c.d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=0)


def _dotcircle(c, cx, cy, r, step=15):
    _dotted(c, [R.pol(cx, cy, r, a) for a in range(0, 361, step)], 5)


def _dashrect(c, b, on=5, off=4):
    x0, y0, x1, y1 = [round(v) for v in b]
    for x in range(x0, x1, on + off):
        c.d.line((x, y0, min(x + on, x1), y0), fill=0)
        c.d.line((x, y1, min(x + on, x1), y1), fill=0)
    for y in range(y0, y1, on + off):
        c.d.line((x0, y, x0, min(y + on, y1)), fill=0)
        c.d.line((x1, y, x1, min(y + on, y1)), fill=0)


def _vdash(c, x, y0, y1):
    for y in range(round(y0), round(y1), 8):
        c.d.line((x, y, x, min(y + 4, y1)), fill=0, width=2)


def _sym(c, kind, cx, cy, r, col=0):
    """One symbol per sport: run disc, bike ring, swim waves, strength square, race flag, rest dash."""
    d = c.d
    if kind == "run":
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    elif kind == "bike":
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=max(2, round(r * 0.3)))
    elif kind == "swim":
        for k in (-0.5, 0.5):
            d.line([(cx - r + 2 * r * i / 4, cy + k * r + (r * 0.28 if i % 2 else -r * 0.28)) for i in range(5)],
                   fill=col, width=max(2, round(r * 0.25)))
    elif kind == "strength":
        d.rectangle((cx - r * 0.85, cy - r * 0.85, cx + r * 0.85, cy + r * 0.85), fill=col)
    elif kind == "race":
        d.line((cx - r * 0.6, cy - r, cx - r * 0.6, cy + r), fill=col, width=max(2, round(r * 0.2)))
        d.polygon([(cx - r * 0.6, cy - r), (cx + r, cy - r * 0.45), (cx - r * 0.6, cy + r * 0.1)], fill=col)
    else:
        d.line((cx - r * 0.5, cy, cx + r * 0.5, cy), fill=col, width=2)


def _key(c, items, x, y):
    for kind, name in items:
        _sym(c, kind, x + 9, y + 12, 7)
        c.text(x + 24, y, name)
        x += 24 + c.tw(name) + 24


def _month(c, node, box, cell, extra=0, foot=0):
    """Month grid; cell(day, (x0, y0, x1, y1)) draws the inside of one day."""
    x0, y0, x1, y1 = box
    start, n = node["start_weekday"], node["days"]
    rows = math.ceil((start + n) / 7)
    cw, ch = (x1 - x0 - extra) / 7, (y1 - y0 - 22 - foot) / rows
    for i, t in enumerate(WD):
        c.text(x0 + cw * (i + 0.5), y0 - 3, t, 18, anchor="m")
    for day in range(1, n + 1):
        k = start + day - 1
        b = (round(x0 + cw * (k % 7)), round(y0 + 22 + ch * (k // 7)), round(x0 + cw * (k % 7 + 1)), round(y0 + 22 + ch * (k // 7 + 1)))
        cell(day, b)
        c.d.rectangle(b, outline=0)
    return cw, ch, rows


def _num(c, b, day, fill=0, bold=False):
    c.text(b[0] + 5, (b[1] + b[3]) / 2 - 13, str(day), 18, bold, fill=fill)


# ---------------------------------------------------------------- 61-68 distributions

def el_percentile_marker(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, vals, t = node["axis"], node["values"], node["today"]
    px0, px1, py0, py1 = x0 + 8, x1 - 8, y0 + 52, y1 - 26
    fx = lambda v: px0 + (px1 - px0) * (v - a["min"]) / (a["max"] - a["min"])
    bw = (a["max"] - a["min"]) / 16
    xs, ds = _kde(vals, a["min"], a["max"], bw)
    top = max(ds)
    fy = lambda d: py1 - (py1 - py0) * d / top
    pts = [(fx(x), fy(d)) for x, d in zip(xs, ds)]
    x = fx(t)
    dt = _kde(vals, t, t, bw, 1)[1][0]
    c.fill_poly([(px0, py1)] + [p for p in pts if p[0] < x] + [(x, fy(dt)), (x, py1)], "gray")
    c.d.line(pts, fill=0, width=3, joint="curve")
    c.d.line((px0, py1, px1, py1), fill=0)
    for i, m in enumerate(a["marks"]):
        c.d.line((fx(m), py1, fx(m), py1 + 4), fill=0)
        c.text(fx(m), py1 + 3, R.fmt(m, a.get("format")) + (" " + a["unit"] if a.get("unit") and i == len(a["marks"]) - 1 else ""),
               anchor="m", lo=x0, hi=x1)
    c.d.line((x, y0 + 26, x, py1), fill=0, width=2)
    c.d.polygon([(x - 7, y0 + 24), (x + 7, y0 + 24), (x, y0 + 35)], fill=0)
    c.label(x, y0 - 2, node.get("text", R.fmt(t, a.get("format"))), lo=x0, hi=x1, bold=True)
    low = round(100 * sum(v < t for v in vals) / len(vals))
    words = node.get("words", ["lower", "higher"])
    c.text(x - 14, y0 + 22, f"{low} % {words[0]}", anchor="r", lo=x0)
    c.text(x + 14, y0 + 22, f"{100 - low} % {words[1]}", hi=x1)


def el_cumulative_share(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vals = sorted(node["values"], reverse=True)
    n, total, mark, unit = len(vals), sum(vals), node.get("mark", 0.5), node.get("unit", "")
    lw = c.tw(f"{vals[0]:.0f} {unit}") + 8
    px0, px1, py0, py1 = x0 + lw, x1 - 56, y0 + 12, y1 - 26
    band = (px1 - px0) / n
    fx = lambda i: px0 + band * (i + 0.5)
    fv = lambda v: py1 - (py1 - py0) * v / vals[0]
    fp = lambda p: py1 - (py1 - py0) * p
    cum = [sum(vals[:i + 1]) / total for i in range(n)]
    k = next(i for i, p in enumerate(cum) if p >= mark)
    for i, v in enumerate(vals):
        b = (fx(i) - band * 0.36, fv(v), fx(i) + band * 0.36, py1)
        c.fill(b, "gray" if i <= k else "white")
        c.d.rectangle([round(q) for q in b], outline=0)
    c.d.line((px0, py1, px1, py1), fill=0)
    c.text(px0 - 6, py0 - 12, f"{vals[0]:.0f} {unit}", anchor="r")
    c.text(px0 - 6, py1 - 22, "0", anchor="r")
    for p in (0.5, 1):
        c.text(px1 + 6, fp(p) - 12, f"{p * 100:.0f} %")
    c.hdash(fx(k), px1, fp(mark))
    line = [(fx(i), fp(p)) for i, p in enumerate(cum)]
    c.d.line(line, fill=255, width=9, joint="curve")
    c.d.line(line, fill=0, width=3, joint="curve")
    for x, y in line:
        c.d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=0)
    c.d.ellipse((fx(k) - 10, fp(cum[k]) - 10, fx(k) + 10, fp(cum[k]) + 10), outline=0, width=2)
    c.label(px1 - 4, fp(mark) + 6, f"{k + 1} of {n} {node.get('noun', 'items')}: {cum[k] * 100:.0f} %", anchor="r", bold=True)


def el_bee_swarm(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, vals, r = node["axis"], node["values"], node.get("radius", 6)
    hi = {h["index"]: h["text"] for h in node.get("highlight", [])}
    px0, px1, py1 = x0 + 12, x1 - 12, y1 - 26
    top = y0 + (26 if hi else 0)
    cy = (top + py1) / 2
    fx = lambda v: px0 + (px1 - px0) * (v - a["min"]) / (a["max"] - a["min"])
    placed = {}
    for i in sorted(range(len(vals)), key=lambda i: vals[i]):
        x = fx(vals[i])
        free = lambda dy: all((x - q[0]) ** 2 + (dy - q[1]) ** 2 >= (2 * r + 2) ** 2 for q in placed.values())
        dy = next(d for s in range(400) for d in (s, -s) if free(d))
        placed[i] = (x, dy)
    if max(abs(q[1]) for q in placed.values()) + r > (py1 - top) / 2:
        c.warn.append("bee_swarm: swarm is higher than the field")
    c.d.line((px0, py1, px1, py1), fill=0)
    for k, m in enumerate(a["marks"]):
        c.vdots(fx(m), top, py1, 5)
        c.text(fx(m), py1 + 3, R.fmt(m, a.get("format")) + (" " + a["unit"] if a.get("unit") and k == len(a["marks"]) - 1 else ""),
               anchor="m", lo=x0, hi=x1)
    for i, t in hi.items():
        c.d.line((placed[i][0], y0 + 22, placed[i][0], cy + placed[i][1]), fill=0, width=2)
        c.label(placed[i][0], y0 - 2, t, lo=x0, hi=x1, bold=True)
    for i, (x, dy) in placed.items():
        c.d.ellipse((x - r, cy + dy - r, x + r, cy + dy + r), fill=0 if i in hi else 255, outline=0, width=2)


def el_two_humps(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, rows = node["axis"], node["series"]
    px0, px1, py0, py1 = x0 + 8, x1 - 8, y0 + 58, y1 - 26
    fx = lambda v: px0 + (px1 - px0) * (v - a["min"]) / (a["max"] - a["min"])
    curves = [_kde(r["values"], a["min"], a["max"], (a["max"] - a["min"]) / 14) for r in rows[:2]]
    top = max(max(ds) for _, ds in curves)
    P = [[(fx(x), py1 - (py1 - py0) * d / top) for x, d in zip(xs, ds)] for xs, ds in curves]
    meds = [_median(r["values"]) for r in rows[:2]]
    c.fill_poly([(px0, py1)] + P[1] + [(px1, py1)], "light")
    _dotted(c, P[0], 5)
    c.d.line(P[1], fill=0, width=3, joint="curve")
    c.d.line((px0, py1, px1, py1), fill=0)
    for k, m in enumerate(a["marks"]):
        c.d.line((fx(m), py1, fx(m), py1 + 4), fill=0)
        c.text(fx(m), py1 + 3, R.fmt(m, a.get("format")) + (" " + a["unit"] if a.get("unit") and k == len(a["marks"]) - 1 else ""),
               anchor="m", lo=x0, hi=x1)
    for k, m in enumerate(meds):
        c.vdots(fx(m), y0 + 46, py1, 3 if k == 0 else 1)
        c.label(fx(m), y0 + 22, R.fmt(m, a.get("format")), bold=k == 1)
    if abs(fx(meds[0]) - fx(meds[1])) > 24:
        s = 1 if meds[1] > meds[0] else -1
        c.arrow(fx(meds[0]) + 4 * s, y0 + 52, fx(meds[1]) - 4 * s, y0 + 52)
    if node.get("text"):
        c.text(x0, y0 - 2, node["text"], 18, True)

    def dots(x, y):
        _dotted(c, [(x, y), (x + 24, y)], 5)
    R.legend(c, [(rows[0]["name"], dots), (rows[1]["name"], lambda x, y: c.d.line((x, y, x + 24, y), fill=0, width=3))], box)


def el_bucket_table(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    total, top = sum(r["count"] for r in rows), max(r["count"] for r in rows)
    rh = min(46, (y1 - y0) / len(rows))
    size = 24 if rh >= 30 else 18
    nw = max(c.tw(r["name"], size, True) for r in rows) + 16
    cw = max(c.tw(str(r["count"]), size, True) for r in rows) + 22
    bx0, bx1 = x0 + nw + cw, x1 - 66
    for i, r in enumerate(rows):
        cy = y0 + rh * (i + 0.5)
        strong = bool(r.get("highlight"))
        c.text(x0, cy - R.LINE[size] / 2 - 1, r["name"], size, strong)
        c.text(bx0 - 10, cy - R.LINE[size] / 2 - 1, str(r["count"]), size, True, anchor="r")
        b = (bx0, cy - rh * 0.28, bx0 + (bx1 - bx0) * r["count"] / top, cy + rh * 0.28)
        c.fill(b, "black" if strong else "gray")
        c.d.rectangle([round(q) for q in b], outline=0)
        c.text(x1, cy - 13, f"{100 * r['count'] / total:.0f} %", 18, strong, anchor="r")
        if i:
            c.hdots(x0, x1, y0 + rh * i, 3)
    c.d.line((bx0, y0, bx0, y0 + rh * len(rows)), fill=0)


def el_share_strip(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    parts = node["parts"]
    total = sum(p["value"] for p in parts)
    h = max(10, min(node.get("height", 22), y1 - y0 - 50))
    x = x0
    for p in parts:
        w = (x1 - x0) * p["value"] / total
        c.fill((x, y0, x + w, y0 + h), p.get("pattern", "white"))
        c.d.rectangle((round(x), y0, round(x + w), y0 + h), outline=0)
        sub = p.get("text", f"{100 * p['value'] / total:.0f} %")
        if max(c.tw(p["name"], 18, True), c.tw(sub)) > w - 6:
            c.warn.append(f"share_strip: no room for “{p['name']}”")
        else:
            c.text(x + 2, y0 + h + 3, p["name"], 18, True)
            c.text(x + 2, y0 + h + 25, sub)
        x += w


def el_quadrant(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    xa, ya = node["x_axis"], node["y"]
    yl = {v: R.fmt(v) + (" " + ya["unit"] if ya.get("unit") and v == ya["max"] else "") for v in (ya["min"], ya["split"], ya["max"])}
    px0, py0, px1, py1 = x0 + max(c.tw(t) for t in yl.values()) + 8, y0 + 4, x1 - 6, y1 - 26
    fx = lambda v: px0 + 8 + (px1 - px0 - 16) * (v - xa["min"]) / (xa["max"] - xa["min"])
    fy = lambda v: py1 - 6 - (py1 - py0 - 12) * (v - ya["min"]) / (ya["max"] - ya["min"])
    sx, sy = fx(xa["split"]), fy(ya["split"])
    c.d.rectangle((px0, py0, px1, py1), outline=0)
    c.hdash(px0, px1, sy)
    _vdash(c, sx, py0, py1)
    for v, t in yl.items():
        c.text(px0 - 6, min(max(fy(v) - 12, y0 - 4), py1 - 22), t, anchor="r")
    for v in (xa["min"], xa["split"], xa["max"]):
        c.text(fx(v), py1 + 3, R.fmt(v) + (" " + xa["unit"] if xa.get("unit") and v == xa["max"] else ""), anchor="m", lo=x0, hi=x1)
    count = {}
    for x, y in node["points"]:
        key = ("t" if y >= ya["split"] else "b") + ("r" if x >= xa["split"] else "l")
        count[key] = count.get(key, 0) + 1
        c.d.ellipse((fx(x) - 5, fy(y) - 5, fx(x) + 5, fy(y) + 5), fill=0)
    best = max(count, key=count.get)
    for key, name in node["fields"].items():
        left = key[1] == "l"
        c.label(px0 + 8 if left else px1 - 8, py0 + 3 if key[0] == "t" else py1 - 26, f"{name}: {count.get(key, 0)}",
                anchor="l" if left else "r", bold=key == best)


def el_heat_table(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows, cols, vals = node["rows"], node["columns"], node["values"]
    lw = max(c.tw(r) for r in rows) + 12
    cw, ch = (x1 - x0 - lw) / len(cols), (y1 - y0 - 24) / len(rows)
    top = max(max(r) for r in vals)
    for j, name in enumerate(cols):
        c.text(x0 + lw + cw * (j + 0.5), y0 - 2, name, 18, anchor="m")
    for i, name in enumerate(rows):
        cy = y0 + 24 + ch * (i + 0.5)
        c.text(x0, cy - 13, name)
        for j, v in enumerate(vals[i]):
            b = (round(x0 + lw + cw * j), round(y0 + 24 + ch * i), round(x0 + lw + cw * (j + 1)), round(y0 + 24 + ch * (i + 1)))
            lvl = 0 if not v else 1 + min(3, int(4 * (v - 0.001) / top))
            c.fill(b, ("white", "light", "hatched", "gray", "black")[lvl])
            c.d.rectangle(b, outline=0)
            if v:
                cx, w = (b[0] + b[2]) / 2, c.tw(str(v), 18, True)
                if lvl < 4:
                    c.d.rectangle((cx - w / 2 - 5, cy - 11, cx + w / 2 + 5, cy + 11), fill=255)
                c.text(cx, cy - 13, str(v), 18, True, anchor="m", fill=255 if lvl == 4 else 0)


# ---------------------------------------------------------------- 69-90 calendars

def _daybox(c, b, d, planned=False):
    x0, y0, x1, y1 = b
    if planned:
        _dashrect(c, b)
    else:
        c.d.rectangle(b, outline=0, width=4 if d.get("today") else 1)
    cx = (x0 + x1) / 2
    c.text(cx, y0 + 4, d["day"], 18, True, anchor="m")
    r = min((x1 - x0) * 0.3, (y1 - y0 - 56) * 0.42)
    _sym(c, d.get("kind", "rest"), cx, y0 + 28 + (y1 - y0 - 56) / 2, r)
    if d.get("text"):
        c.text(cx, y1 - 26, d["text"], 18, anchor="m", maxw=x1 - x0 - 4)


def el_week_strip(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days, gap = node["days"], 8
    cw = (x1 - x0 + gap) / len(days)
    for i, d in enumerate(days):
        _daybox(c, (round(x0 + cw * i), y0, round(x0 + cw * (i + 1) - gap), y1), d, d.get("planned"))


def el_two_week_strip(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days = node["days"]
    split = node.get("split", len(days) // 2)
    mid, gap = 34, 4
    cw = (x1 - x0 - mid + gap) / len(days)
    for i, d in enumerate(days):
        bx = x0 + cw * i + (mid if i >= split else 0)
        _daybox(c, (round(bx), y0 + 28, round(bx + cw - gap), y1), d, i >= split)
    mx = x0 + cw * split - gap / 2 + mid / 2
    c.d.line((mx, y0 + 16, mx, y1), fill=0, width=4)
    c.d.polygon([(mx - 9, y0 + 4), (mx + 9, y0 + 4), (mx, y0 + 18)], fill=0)
    cap = node.get("captions", ["", ""])
    c.text(x0, y0, cap[0], 18, True)
    c.text(x1, y0, cap[1], 18, True, anchor="r")
    c.text(mx - 16, y0, node.get("now", "today"), 18, anchor="r")


def el_year_ring(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vals = node["values"]
    n, top = len(vals), max(v for v in vals if v is not None)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r1 = min(x1 - x0, y1 - y0) / 2 - 30
    r0 = r1 * 0.42
    for i, v in enumerate(vals):
        a0, a1 = 360 * i / n + 0.9, 360 * (i + 1) / n - 0.9
        if v is None:
            p = R.pol(cx, cy, r0 + 6, (a0 + a1) / 2)
            c.d.rectangle((p[0] - 1, p[1] - 1, p[0] + 1, p[1] + 1), fill=0)
            continue
        p = R.sector(cx, cy, r0, r0 + max(3, (r1 - r0) * v / top), a0, a1)
        c.fill_poly(p, "black" if v >= top * node.get("strong", 0.8) else "gray")
        c.d.polygon([(round(x), round(y)) for x, y in p], outline=0)
    c.d.ellipse((cx - r0, cy - r0, cx + r0, cy + r0), outline=0, width=2)
    for m, name in enumerate(node.get("months", MON)):
        a, b = R.pol(cx, cy, r1 + 3, 30 * m), R.pol(cx, cy, r1 + 10, 30 * m)
        c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=2)
        p = R.pol(cx, cy, r1 + 18, 30 * m + 15)
        c.text(p[0], p[1] - 12, name, 18, anchor="m")
    if node.get("today") is not None:
        a = 360 * (node["today"] + 0.5) / n
        c.d.polygon([R.pol(cx, cy, r0 - 4, a), R.pol(cx, cy, r0 - 18, a - 9), R.pol(cx, cy, r0 - 18, a + 9)], fill=0)
    if node.get("center"):
        c.text(cx, cy - (28 if node.get("sub") else 16), node["center"], 24, True, anchor="m")
    if node.get("sub"):
        c.text(cx, cy + 2, node["sub"], 18, anchor="m")


def el_weekday_wheel(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vals, names = node["values"], node.get("labels", WD)
    n, top, f = len(vals), max(vals), node.get("format", "{:.1f}")
    r = min((y1 - y0) / 2 - 27, (x1 - x0) / 2 - 100)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 4
    _dotcircle(c, cx, cy, r, 6)
    for i, v in enumerate(vals):
        a = 360 * i / n
        p = R.sector(cx, cy, 5, max(9, r * v / top), a - 150 / n, a + 150 / n)
        c.fill_poly(p, "black" if v == top else "gray")
        c.d.polygon([(round(x), round(y)) for x, y in p], outline=0)
        q = R.pol(cx, cy, r + 8, a)
        anchor = "m" if abs(q[0] - cx) < 8 else ("l" if q[0] > cx else "r")
        dy = 24 if q[1] < cy - r * 0.8 else 2 if q[1] > cy + r * 0.8 else 12
        c.text(q[0], q[1] - dy, f"{names[i]} {f.format(v)}", 18, v == top, anchor=anchor)
    c.d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=0)


def el_hour_grid(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days = node["days"]
    px0, px1, py0, py1 = x0 + max(c.tw(d["name"]) for d in days) + 10, x1 - 10, y0 + 2, y1 - 26
    rh, fx = (py1 - py0) / len(days), lambda h: px0 + (px1 - px0) * h / 24
    for h in range(25):
        if h % 6 == 0:
            c.d.line((fx(h), py0, fx(h), py1 + 4), fill=0)
        else:
            c.vdots(fx(h), py0, py1, 4)
    for h in node.get("marks", [0, 6, 12, 18, 24]):
        c.text(fx(h), py1 + 3, f"{h}:00", anchor="m", lo=x0, hi=x1)
    for i, d in enumerate(days):
        y = py0 + rh * i
        c.d.line((px0, y, px1, y), fill=0)
        c.text(x0, y + rh / 2 - 13, d["name"], 18, bool(d.get("highlight")))
        for a, b in d.get("spans", []):
            c.d.rectangle((round(fx(a)), round(y + 3), round(fx(b)), round(y + rh - 3)), fill=0)
    c.d.line((px0, py1, px1, py1), fill=0)


def el_streak_chain(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days = node["days"]
    n = len(days)
    per = n if n <= 14 else math.ceil(n / 2)
    nrow = math.ceil(n / per)
    pitch, rh = (x1 - x0) / per, (y1 - y0) / nrow
    r = min(pitch * 0.4, rh * 0.42, 24)
    cur = n
    while cur > 0 and days[cur - 1][1]:
        cur -= 1
    pos = lambda i: (x0 + pitch * (i % per + 0.5), y0 + rh * (i // per + 0.5))
    for i in range(n - 1):
        if days[i][1] and days[i + 1][1]:
            a, b, w = pos(i), pos(i + 1), 9 if i >= cur else 3
            if (i + 1) % per:
                c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=w)
            else:
                c.d.line((a[0], a[1], x1, a[1]), fill=0, width=w)
                c.d.line((x0, b[1], b[0], b[1]), fill=0, width=w)
    for i, (t, done) in enumerate(days):
        x, y = pos(i)
        live = done and i >= cur
        c.d.ellipse((x - r, y - r, x + r, y + r), fill=0 if live else 255, outline=0 if done else 255, width=3)
        if not done:
            _dotcircle(c, x, y, r - 2, 20)
        c.text(x, y - 13, str(t), 18, bool(done), anchor="m", fill=255 if live else 0)


def el_rest_day_marks(c, node, box):
    box = R.title(c, node, box)
    rest, st = set(node["rest"]), node.get("stretch")

    def cell(day, b):
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if day in rest:
            c.d.rectangle(b, fill=0)
        elif st and st[0] <= day <= st[1]:
            c.fill((b[0], b[3] - 7, b[2], b[3]), "gray")
        c.text(cx, cy - 14, str(day), 18, day in rest, anchor="m", fill=255 if day in rest else 0)
    _month(c, node, box, cell)


def el_sport_calendar(c, node, box):
    box = R.title(c, node, box)
    marks = node["marks"]

    def cell(day, b):
        _num(c, b, day)
        kinds = marks.get(str(day), [])
        kinds = [kinds] if isinstance(kinds, str) else kinds
        r = min((b[3] - b[1]) / 2 - 5, 9)
        cx = (b[0] + 30 + b[2]) / 2 - (len(kinds) - 1) * (r + 5)
        for k, kind in enumerate(kinds):
            _sym(c, kind, cx + k * (2 * r + 10), (b[1] + b[3]) / 2, r)
    _month(c, node, box, cell, foot=28)
    _key(c, [(l["kind"], l["name"]) for l in node["legend"]], box[0], box[3] - 23)


def el_load_calendar(c, node, box):
    box = R.title(c, node, box)
    loads = node["loads"]
    top = node.get("max", max(loads.values()))

    def cell(day, b):
        _num(c, b, day)
        v = loads.get(str(day), 0)
        if v:
            s = max(2, ((b[3] - b[1]) / 2 - 2) * v / top)
            cx, cy = (b[0] + 28 + b[2]) / 2, (b[1] + b[3]) / 2
            c.d.rectangle((cx - s, cy - s, cx + s, cy + s), fill=0)
    _month(c, node, box, cell)


def el_countdown_calendar(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days, done, per, gap = node["days"], node["done"], node.get("per_row", 7), 6
    nrow = math.ceil(len(days) / per)
    cw, ch = (x1 - x0 + gap) / per, (y1 - y0 + gap) / nrow
    for i, t in enumerate(days):
        b = (round(x0 + cw * (i % per)), round(y0 + ch * (i // per)), round(x0 + cw * (i % per + 1) - gap), round(y0 + ch * (i // per + 1) - gap))
        last = i == len(days) - 1
        if last:
            c.d.rectangle(b, fill=0)
        else:
            c.d.rectangle(b, outline=0, width=4 if i == done else 1)
        c.text(b[0] + 7, b[1] + 2, str(t), 18, i >= done, fill=255 if last else 0)
        if i < done:
            c.d.line((b[0], b[1], b[2], b[3]), fill=0, width=2)
            c.d.line((b[0], b[3], b[2], b[1]), fill=0, width=2)
        note = node.get("goal") if last else node.get("now", "today") if i == done else None
        if note and c.tw(note) < b[2] - b[0] - 36:
            c.text(b[2] - 7, b[3] - 25, note, 18, last, anchor="r", fill=255 if last else 0)
        elif last:
            _sym(c, "race", b[2] - 16, (b[1] + b[3]) / 2, 9, 255)


def el_season_bar(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    fx = lambda m: x0 + 4 + (x1 - x0 - 8) * m / 12
    bh = max(16, min(72, y1 - y0 - 34 - 52))
    by0 = y0 + 34 + (y1 - y0 - 34 - 52 - bh) / 2
    by1 = by0 + bh
    for p in node["phases"]:
        b = (round(fx(p["from"])), round(by0), round(fx(p["to"])), round(by1))
        c.fill(b, p.get("pattern", "white"))
        c.d.rectangle(b, outline=0, width=2)
        c.d.line((b[0], by1, b[0], by1 + 24), fill=0)
        if c.tw(p["name"], 18, True) < b[2] - b[0] - 8:
            c.text((b[0] + b[2]) / 2, by1 + 2, p["name"], 18, True, anchor="m")
    for m in range(12):
        c.text(fx(m + 0.5), by1 + 26, MON[m], 18, anchor="m")
        c.d.line((fx(m), by1 + 30, fx(m), by1 + 44), fill=0)
    for e in node.get("events", []):
        x = fx(e["at"])
        c.d.line((x, by0 - 14, x, by0), fill=0, width=2)
        c.d.polygon([(x, by0 - 16), (x + 11, by0 - 11), (x, by0 - 6)], fill=0)
        c.label(x, by0 - 40, e["text"], lo=x0, hi=x1)
    if node.get("today") is not None:
        x = fx(node["today"])
        c.d.rectangle((x - 5, by0 - 5, x + 5, by1 + 5), fill=255)
        c.d.rectangle((x - 2, by0 - 5, x + 2, by1 + 5), fill=0)
        c.d.polygon([(x - 8, by0 - 15), (x + 8, by0 - 15), (x, by0 - 4)], fill=0)
        c.label(x, by0 - 40, node.get("now", "today"), lo=x0, hi=x1, bold=True)


def el_bedtime_calendar(c, node, box):
    box = R.title(c, node, box)
    times, late_after = node["times"], node.get("late_after", 23.5)

    def cell(day, b):
        _num(c, b, day)
        t = times.get(str(day))
        if t is None:
            return
        r = min((b[3] - b[1]) / 2 - 3, 14)
        cx, cy = (b[0] + 28 + b[2]) / 2, (b[1] + b[3]) / 2
        late = (t + 24 if t < 12 else t) > late_after
        c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=0 if late else 255, outline=0, width=2)
        p = R.pol(cx, cy, r - 2, (t % 12) * 30)
        c.d.line((cx, cy, p[0], p[1]), fill=255 if late else 0, width=3)
        c.d.line((cx, cy - r, cx, cy - r + 3), fill=255 if late else 0)
    _month(c, node, box, cell)


def el_weekend_compare(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vals, start, unit = node["values"], node["start_weekday"], node.get("unit", "")
    sw, sums = (x1 - x0) * 0.13, {}

    def cell(day, b):
        k, v = start + day - 1, vals.get(str(day))
        _num(c, b, day)
        if v:
            c.text(b[2] - 7, (b[1] + b[3]) / 2 - 13, R.fmt(v), 18, True, anchor="r")
            sums[(k // 7, k % 7 >= 5)] = sums.get((k // 7, k % 7 >= 5), 0) + v
    cw, ch, rows = _month(c, node, box, cell, extra=2 * sw + 14)
    gx = x0 + 7 * cw
    for j, name in enumerate(node.get("sum_names", ["Mo to Fr", "Sa + Su"])):
        sx = gx + 14 + sw * j
        c.text(sx + sw / 2, y0 - 3, name, 18, j == 1, anchor="m")
        for r in range(rows):
            c.text(sx + sw - 10, y0 + 22 + ch * (r + 0.5) - 13, f"{sums.get((r, j == 1), 0):.0f} {unit}", 18, j == 1, anchor="r")
    for r in range(rows):
        ya, yb = round(y0 + 22 + ch * r) + 2, round(y0 + 22 + ch * (r + 1)) - 2
        c.d.rectangle((round(x0 + 5 * cw) + 2, ya, round(gx) - 2, yb), outline=0, width=3)
        c.d.rectangle((gx + 14 + sw, ya, x1, yb), outline=0, width=3)


def el_month_columns(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    months = node["months"]
    gx0, py0, py1 = x0 + 30, y0 + 26, y1 - 28
    cw, rh = (x1 - gx0) / len(months), (py1 - py0) / 31
    for d in node.get("day_marks", [1, 10, 20, 31]):
        c.text(x0 + 22, py0 + rh * (d - 0.5) - 13, str(d), 18, anchor="r")
        c.hdots(gx0, x1, py0 + rh * (d - 0.5), 8)
    for m, col in enumerate(months):
        cx = gx0 + cw * (m + 0.5)
        c.text(cx, y0 - 2, MON[m], 18, anchor="m")
        c.d.line((gx0 + cw * m, py0, gx0 + cw * m, py1), fill=0)
        for d, lvl in enumerate(col):
            cy = py0 + rh * (d + 0.5)
            if lvl is not None:
                w, s = (1.5, cw * 0.14, cw * 0.36)[lvl], (1.5, rh * 0.36, rh * 0.42)[lvl]
                c.d.rounded_rectangle((cx - w, cy - s, cx + w, cy + s), radius=s, fill=0)
        if any(l is not None for l in col):
            c.text(cx, py1 + 4, str(sum(1 for l in col if l)), 18, True, anchor="m")
    c.d.line((x1, py0, x1, py1), fill=0)
    c.d.line((gx0, py1, x1, py1), fill=0)


def el_longest_gap(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days, a, b = sorted(node["days"]), node["from"], node["to"]
    fx = lambda d: x0 + 6 + (x1 - x0 - 12) * (d - a) / (b - a)
    py0, py1 = y0 + 62, y1 - 28
    g0, g1 = max(zip(days, days[1:]), key=lambda p: p[1] - p[0])
    c.fill((fx(g0) + 3, py0, fx(g1) - 2, py1), "hatched")
    for d in days:
        c.d.line((fx(d), py0, fx(d), py1), fill=0, width=2)
    c.d.line((x0, py1, x1, py1), fill=0, width=2)
    for d, name in node.get("marks", []):
        c.d.line((fx(d), py1, fx(d), py1 + 6), fill=0)
        c.text(fx(d) + 4, py1 + 4, name, 18)
    if node.get("today"):
        x = fx(node["today"])
        c.d.polygon([(x - 7, py0 - 12), (x + 7, py0 - 12), (x, py0 - 1)], fill=0)
        c.text(x, py0 - 36, node.get("now", "today"), 18, anchor="m", hi=x1)
    xa, xb, yb = fx(g0) + 3, fx(g1) - 2, py0 - 8
    c.d.line((xa, yb + 6, xa, yb, xb, yb, xb, yb + 6), fill=0, width=2)
    c.label((xa + xb) / 2, y0 - 2, f"{g1 - g0 - 1} {node.get('unit', 'days')}", lo=x0, hi=x1, bold=True)
    if node.get("text"):
        c.label((xa + xb) / 2, y0 + 22, node["text"], lo=x0, hi=x1)


def el_first_last(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    cards, change = node["cards"], node.get("change")
    gap = 130 if change else 40
    w = (x1 - x0 - gap) / 2
    for k, cd in enumerate(cards[:2]):
        bx = x0 + (w + gap) * k
        c.d.rectangle((bx, y0, bx + w, y1), outline=0, width=3 if k else 1)
        c.d.rectangle((bx, y0, bx + w, y0 + 27), fill=0 if k else 255, outline=0)
        c.text(bx + 10, y0 + 1, cd["caption"], 18, True, fill=255 if k else 0)
        c.text(bx + w - 10, y0 + 1, cd["date"], 18, anchor="r", fill=255 if k else 0)
        c.text(bx + 10, y0 + 28, cd["value"], 32, True)
        c.text(bx + 10 + c.tw(cd["value"], 32, True), y0 + 36, " " + cd.get("unit", ""), 24)
        y = y0 + 72
        for name, v in cd.get("rows", []):
            if y + 23 > y1:
                c.warn.append("first_last: rows do not fit the card")
                break
            c.text(bx + 10, y, name)
            c.text(bx + w - 10, y, v, 18, True, anchor="r")
            c.hdots(bx + 10, bx + w - 10, y + 23, 4)
            y += 25
    if change:
        cy = (y0 + y1) / 2
        c.arrow(x0 + w + 16, cy, x0 + w + gap - 16, cy)
        for i, l in enumerate(change[:2]):
            c.text(x0 + w + gap / 2, cy - 28 if i == 0 else cy + 6, l, 18, i == 0, anchor="m", maxw=gap - 8)


def _leaf(c, x, y, w, h, top, day, strong):
    c.d.rectangle((x, y, x + w, y + h), outline=0, width=3 if strong else 1)
    c.d.rectangle((x, y, x + w, y + 27), fill=0 if strong else 255, outline=0)
    c.text(x + w / 2, y + 1, top, 18, True, anchor="m", fill=255 if strong else 0)
    c.text(x + w / 2, y + 27 + (h - 27 - 62) / 2 - 8, day, 56, True, anchor="m")


def el_anniversary(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows, lw = node["rows"], 124
    lh = min(y1 - y0 - 26, 120)
    ly = y0 + (y1 - y0 - 26 - lh) / 2
    for k, (side, x) in enumerate(((node["then"], x0), (node["now"], x1 - lw))):
        _leaf(c, x, ly, lw, lh, side["month"], side["day"], k == 1)
        c.text(x + lw / 2, ly + lh + 3, side["caption"], 18, k == 1, anchor="m")
    mx0, mx1, cx = x0 + lw + 28, x1 - lw - 28, (x0 + x1) / 2
    rh = min(42, (y1 - y0) / len(rows))
    oy = y0 + (y1 - y0 - rh * len(rows)) / 2
    for i, r in enumerate(rows):
        cy = oy + rh * (i + 0.5)
        c.text(cx, cy - 13, r["name"], 18, anchor="m")
        c.text(mx0, cy - 16, r["then"], 24)
        c.text(mx1 - 26, cy - 16, r["now"], 24, True, anchor="r")
        ax, t = mx1 - 9, r.get("trend")
        if t == "up":
            c.d.polygon([(ax, cy - 8), (ax - 8, cy + 6), (ax + 8, cy + 6)], fill=0)
        elif t == "down":
            c.d.polygon([(ax, cy + 8), (ax - 8, cy - 6), (ax + 8, cy - 6)], fill=0)
        if i:
            c.hdots(mx0, mx1, oy + rh * i, 4)


def el_rhythm_bars(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vals, rhy, names = node["values"], node["rhythm"], node.get("labels", "MTWTFSS")
    n, p, top = len(vals), len(node["rhythm"]), max(node["values"] + node["rhythm"])
    px0, px1, py0, py1 = x0 + 4, x1 - 4, y0 + 62, y1 - 26
    band = (px1 - px0) / n
    bw, fy = band * 0.6, lambda v: py1 - (py1 - py0) * v / top
    for i, v in enumerate(vals):
        e, cx = rhy[i % p], px0 + band * (i + 0.5)
        if i % p == 0:
            if i:
                c.vdots(px0 + band * i, y0 + 24, py1 + 22, 3)
            if node.get("periods"):
                c.text(px0 + band * i + 6, y0 + 22, node["periods"][i // p], 18)
        if v:
            b = (round(cx - bw / 2), round(fy(v)), round(cx + bw / 2), py1)
            c.fill(b, "black" if e else "hatched")
            c.d.rectangle(b, outline=0)
        if e:
            _dashrect(c, (cx - bw / 2 - 3, fy(e), cx + bw / 2 + 3, py1), 4, 3)
        if bool(e) != bool(v):
            ty = fy(max(e, v)) - 14
            c.d.polygon([(cx - 7, ty), (cx + 7, ty), (cx, ty + 10)], fill=0)
        c.text(cx, py1 + 3, names[i % p], 18, anchor="m")
    c.d.line((px0, py1, px1, py1), fill=0, width=2)
    R.legend(c, [(node.get("plan_name", "usual"), lambda x, y: _dashrect(c, (x + 4, y - 8, x + 22, y + 8), 4, 3)),
                 (node.get("break_name", "break"), lambda x, y: c.d.polygon([(x + 8, y - 6), (x + 22, y - 6), (x + 15, y + 6)], fill=0))], box)


def el_time_of_day_dots(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, times, step = node["axis"], node["times"], node.get("bin", 0.5)
    px0, px1, py0, py1 = x0 + 10, x1 - 10, y0 + 30, y1 - 26
    fx = lambda h: px0 + (px1 - px0) * (h - a["from"]) / (a["to"] - a["from"])
    stacks = {}
    for t in times:
        k = int((t - a["from"]) / step)
        stacks[k] = stacks.get(k, 0) + 1
    r = min(8, (py1 - py0 - 6) / (2 * max(stacks.values())) - 1, (fx(a["from"] + step) - px0) / 2 - 1)
    for k, cnt in stacks.items():
        x = fx(a["from"] + step * (k + 0.5))
        for j in range(cnt):
            y = py1 - 5 - r - j * (2 * r + 2)
            c.d.ellipse((x - r, y - r, x + r, y + r), fill=0)
    c.d.line((px0, py1, px1, py1), fill=0, width=2)
    for m in a["marks"]:
        c.d.line((fx(m), py1, fx(m), py1 + 5), fill=0)
        c.text(fx(m), py1 + 3, R.fmt(m, "clock"), anchor="m", lo=x0, hi=x1)
    lo, secs = a["from"], node.get("sections", [])
    counts = [sum(1 for t in times if (secs[i - 1]["to"] if i else lo) <= t < s["to"]) for i, s in enumerate(secs)]
    for s, cnt in zip(secs, counts):
        c.text((fx(lo) + fx(s["to"])) / 2, y0 - 2, f"{s['name']}: {cnt}", 18, cnt == max(counts), anchor="m")
        if s["to"] < a["to"]:
            _vdash(c, fx(s["to"]), y0, py1)
        lo = s["to"]


def el_week_number_ladder(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    weeks = node["weeks"]
    n, px0, px1, ry0, ry1 = len(weeks), x0 + 12, x1 - 12, y0 + 22, y1 - 34
    pitch = (px1 - px0) / n
    for i, w in enumerate(weeks):
        cx = px0 + pitch * (i + 0.5)
        b = (round(cx - pitch * 0.3), ry0, round(cx + pitch * 0.3), ry1)
        if w is None:
            c.vdots(cx, ry0, ry1, 5)
        elif w == "open":
            c.fill(b, "hatched")
            c.d.rectangle(b, outline=0)
            c.d.polygon([(cx - 8, ry0 - 20), (cx + 8, ry0 - 20), (cx, ry0 - 8)], fill=0)
        elif w:
            c.d.rectangle(b, fill=0)
        else:
            c.d.rectangle(b, outline=0)
        if i == 0 or (i + 1) % node.get("label_every", 4) == 0:
            c.text(cx, ry1 + 9, str(i + 1), 18, anchor="m")
    for y in (ry0 - 6, ry1):
        c.d.rectangle((x0, y, x1, y + 6), fill=0)


def el_holiday_gap(c, node, box):
    box = R.title(c, node, box)
    vals, until = node["values"], node.get("until", node["days"])

    def cell(day, b):
        v, cy = vals.get(str(day)), (b[1] + b[3]) / 2
        if v is None and day <= until:
            c.fill(b, "hatched")
            c.d.rectangle((b[0] + 3, cy - 11, b[0] + 8 + c.tw(str(day)), cy + 11), fill=255)
        _num(c, b, day)
        if v is not None:
            c.text(b[2] - 7, cy - 13, R.fmt(v, node.get("format")), 18, True, anchor="r")
    _month(c, node, box, cell, foot=28)
    x, y = box[0], box[3] - 23
    c.fill((x, y + 4, x + 24, y + 20), "hatched")
    c.d.rectangle((x, y + 4, x + 24, y + 20), outline=0)
    c.text(x + 32, y, node.get("missing_text", "no data"))
    if node.get("value_text"):
        c.text(box[2], y, node["value_text"], 18, True, anchor="r")


def el_moon_week(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days = node["days"]
    cw = (x1 - x0) / len(days)
    r = min(cw / 2 - 8, (y1 - y0 - 54) / 2)
    cy = (y0 + y1) / 2
    A = [math.radians(-90 + 6 * i) for i in range(31)]
    for i, d in enumerate(days):
        cx, v = x0 + cw * (i + 0.5), d.get("value")
        c.text(cx, y0 - 2, d["day"], 18, bool(d.get("today")), anchor="m")
        if v is None:
            _dotcircle(c, cx, cy, r, 10)
            continue
        f = max(0.0, min(1.0, v))
        if f > 0:
            c.fill_poly([(cx - r * math.cos(t), cy + r * math.sin(t)) for t in A] +
                        [(cx + r * math.cos(t) * (2 * f - 1), cy + r * math.sin(t)) for t in reversed(A)], "black")
        c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0, width=2)
        c.text(cx, y1 - 24, d.get("text", f"{f * 100:.0f} %"), 18, f >= 1, anchor="m")


ELEMENTS = {"percentile_marker": el_percentile_marker, "cumulative_share": el_cumulative_share, "bee_swarm": el_bee_swarm,
            "two_humps": el_two_humps, "bucket_table": el_bucket_table, "share_strip": el_share_strip, "quadrant": el_quadrant,
            "heat_table": el_heat_table, "week_strip": el_week_strip, "two_week_strip": el_two_week_strip, "year_ring": el_year_ring,
            "weekday_wheel": el_weekday_wheel, "hour_grid": el_hour_grid, "streak_chain": el_streak_chain,
            "rest_day_marks": el_rest_day_marks, "sport_calendar": el_sport_calendar, "load_calendar": el_load_calendar,
            "countdown_calendar": el_countdown_calendar, "season_bar": el_season_bar, "bedtime_calendar": el_bedtime_calendar,
            "weekend_compare": el_weekend_compare, "month_columns": el_month_columns, "longest_gap": el_longest_gap,
            "first_last": el_first_last, "anniversary": el_anniversary, "rhythm_bars": el_rhythm_bars,
            "time_of_day_dots": el_time_of_day_dots, "week_number_ladder": el_week_number_ladder, "holiday_gap": el_holiday_gap,
            "moon_week": el_moon_week}


# ---------------------------------------------------------------- made-up example data

OCT = {"start_weekday": 3, "days": 31}          # October 2026 starts on a Thursday
_wd = lambda day: (3 + day - 1) % 7             # weekday of an October day, Monday = 0

SLEEP = [round(7.2 + 0.55 * math.sin(i * 1.7) + 0.35 * math.sin(i * 0.63 + 1) + 0.2 * math.cos(i * 2.9), 2) for i in range(86)] + [5.4, 5.6, 5.9, 6.0]
LAST_NIGHT = 5.75
_shorter = round(100 * sum(v < LAST_NIGHT for v in SLEEP) / len(SLEEP))

RUN_KM = [8, 5, 21.1, 6, 10, 7, 15, 5, 6, 18, 4, 8, 14, 5, 7, 16, 6, 10, 5, 8]

PACES = [round(336 + 12 * math.sin(i * 1.3) + 8 * math.cos(i * 2.1) + (i % 3) * 4) for i in range(44)] + [285, 288, 292, 296, 300, 279, 305, 290, 348]
_mid = sum(1 for v in PACES if 315 <= v <= 360)

EASY_A = [round(372 + 9 * math.sin(i * 1.9) + 5 * math.cos(i * 0.7)) for i in range(18)]
EASY_B = [round(358 + 8 * math.sin(i * 1.7 + 1) + 5 * math.cos(i * 0.9)) for i in range(18)]
_ma, _mb = _median(EASY_A), _median(EASY_B)

QUAD = [[4, 132], [5, 138], [5.2, 141], [6, 135], [6, 144], [6.5, 139], [7, 146], [7.2, 137], [8, 142], [8, 133], [8.5, 147], [9, 140],
        [5, 168], [6, 162], [6.5, 171], [7, 158], [8, 165], [8.5, 160], [12, 141], [14, 144], [15, 138], [16, 146], [18, 143], [21.1, 163]]

YEAR_H = [None if i >= 47 else 0.4 if i in (9, 10, 11) else
          round(3.2 + 3.6 * math.exp(-((i - 29) / 7) ** 2) + 0.7 * math.sin(i * 1.9) + 1.2 * math.exp(-((i - 15) / 4) ** 2), 1) for i in range(52)]

STREAK = [[d, d not in (25, 1, 11)] for d in list(range(24, 32)) + list(range(1, 21))]

SPORTS = {}
for _d in range(1, 32):
    _k = {0: "swim", 1: "run", 2: "bike", 3: ["run", "strength"], 5: "bike", 6: "run"}.get(_wd(_d))
    if _k and _d != 19:
        SPORTS[str(_d)] = _k

LOADS = {str(k): v for k, v in {1: 75, 3: 90, 4: 105, 5: 30, 6: 60, 8: 70, 10: 85, 11: 140, 12: 25, 13: 55, 15: 80, 17: 70, 18: 100,
                                20: 60, 22: 65, 24: 150, 25: 125, 26: 20, 27: 50, 29: 70, 31: 95}.items()}

BEDTIMES = {str(d): (0.2 + ((d * 7) % 5) * 0.2 if _wd(d) in (4, 5) else 22.5 + ((d * 3) % 4) * 0.2) for d in range(1, 32)}

WEEKEND_KM = {str(k): v for k, v in {1: 7, 3: 10, 4: 16, 6: 6, 8: 7, 10: 12, 11: 18, 13: 6, 15: 8, 17: 10, 18: 20, 20: 5, 22: 7,
                                     24: 12, 25: 21, 27: 6, 29: 7, 31: 11}.items()}
_we = sum(v for k, v in WEEKEND_KM.items() if _wd(int(k)) >= 5)
_we_share = round(100 * _we / sum(WEEKEND_KM.values()))

DIM = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
TODAY_DOY = 324                                  # 20 November
GAP = (62, 80)                                   # 3 to 21 March


def _active(rate):
    return [d for d in range(1, TODAY_DOY + 1) if d in (GAP[0] - 1, GAP[1] + 1) or (not GAP[0] <= d <= GAP[1] and (d * 37 + d // 7 * 11) % 100 < rate)]


_act = set(_active(66))
YEAR_COLS, _doy = [], 0
for _n in DIM:
    YEAR_COLS.append([None if _doy + d > TODAY_DOY else 0 if _doy + d not in _act else 2 if (_doy + d + 2) % 7 == 6 else 1 for d in range(1, _n + 1)])
    _doy += _n
RUN_DAYS = _active(42)
MONTH_MARKS = [[1 + sum(DIM[:m]), MON[m]] for m in range(12)]

RHYTHM = [0, 6, 0, 8, 0, 5, 14]
RHYTHM_KM = [0, 6, 0, 8, 0, 5, 14, 0, 6, 0, 0, 0, 5, 15, 5, 6, 0, 8, 0, 5, 14, 0, 7, 0, 8, 0, 0, 16]

TIMES = [6.3, 6.6, 6.8, 7.1, 7.2, 7.6, 8.4, 12.2, 12.6, 13.1, 17.1, 17.3, 17.4, 17.6, 17.7, 17.8, 17.8, 18.0, 18.1, 18.1, 18.2, 18.2,
         18.3, 18.3, 18.4, 18.6, 18.6, 18.7, 18.8, 18.8, 19.1, 19.2, 19.3, 19.6, 19.7, 20.2]

LADDER = [0 if w in (1, 9, 10, 11, 12, 17, 23, 24, 30, 33, 36, 40, 41, 44, 45) else 1 for w in range(1, 47)] + ["open"] + [None] * 5
_met = sum(1 for w in LADDER if w == 1)

RHR = {str(d): (46 + (d * 5) % 3 if d > 18 else 48 + (d * 5) % 4) for d in range(1, 32) if not 10 <= d <= 18 and d != 27}

SUNDAY = F("20:10", "Sunday, 22 November", "4°, clear, light frost overnight", "Today: rest day", "Next: Monday 6 km easy", "Week 32 / 30 km", 58)
DONE = F("20:30", "Friday, 20 November", "6°, overcast, dry", "Done: 8 km easy", "Tomorrow: rest day", "Week 26 / 25 km", 41)


SPECS = [
    (61, "percentile_marker", {
        "question": "How unusual was last night?", "frame": RUN("07:05", 44),
        "header": {"label": "LAST NIGHT AGAINST YOUR 90 NIGHTS", "title": f"5:45 h: shorter than {100 - _shorter} % of your nights"},
        "content": {"element": "percentile_marker", "values": SLEEP, "today": LAST_NIGHT, "text": "last night 5:45", "words": ["shorter", "longer"],
                    "axis": {"min": 5, "max": 9, "marks": [5, 6, 7, 8, 9], "format": "h:mm", "unit": "h"}},
        "sentence": f"Your usual night is around {R.fmt(_median(SLEEP), 'h:mm')} h. One short night is no problem."}),
    (62, "cumulative_share", {
        "question": "Do a few long runs make up most of my kilometres?", "frame": RUN("19:40"),
        "header": {"label": "20 RUNS SINCE SEPTEMBER, LONGEST FIRST", "title": "Six long runs make up half your kilometres"},
        "content": {"columns": [
            {"weight": 4, "element": "cumulative_share", "values": RUN_KM, "unit": "km", "noun": "runs", "mark": 0.5},
            {"weight": 1, "rows": [{"element": "number", "title": "Total", "value": f"{sum(RUN_KM):.0f}", "unit": "km"},
                                   {"element": "number", "title": "Longest", "value": "21.1", "unit": "km"}]}]},
        "sentence": "The other 14 runs together add the second half."}),
    (63, "bee_swarm", {
        "question": "Show every run by pace.", "frame": RUN("19:40"),
        "header": {"label": f"ALL {len(PACES)} RUNS SINCE JUNE", "title": f"{_mid} of {len(PACES)} runs between 5:15 and 6:00 per km"},
        "content": {"element": "bee_swarm", "radius": 8, "values": PACES, "highlight": [{"index": len(PACES) - 1, "text": "Thursday 5:48"}],
                    "axis": {"min": 270, "max": 370, "marks": [280, 300, 320, 340, 360], "format": "m:ss", "unit": "/km"}},
        "sentence": "The small group on the left are your eight tempo runs."}),
    (64, "two_humps", {
        "question": "Has my easy pace shifted?", "frame": RUN("19:40"),
        "header": {"label": "EASY RUNS, 18 IN EACH PERIOD", "title": f"Easy pace moved from {R.fmt(_ma, 'm:ss')} to {R.fmt(_mb, 'm:ss')}"},
        "content": {"element": "two_humps", "text": f"{_ma - _mb} s per km faster",
                    "series": [{"name": "Aug to Sep", "values": EASY_A}, {"name": "Oct to Nov", "values": EASY_B}],
                    "axis": {"min": 335, "max": 395, "marks": [340, 350, 360, 370, 380, 390], "format": "m:ss", "unit": "/km"}},
        "sentence": "The whole hump moved, not just a few fast days."}),
    (65, "bucket_table", {
        "question": "How many runs under 5, 5 to 10, over 10 km?", "frame": RUN("19:40"),
        "header": {"label": "RUNS BY DISTANCE SINCE AUGUST", "title": "Half of your 42 runs are 5 to 10 km"},
        "content": {"columns": [
            {"weight": 4, "element": "bucket_table", "rows": [
                {"name": "under 5 km", "count": 9}, {"name": "5 to 10 km", "count": 21, "highlight": True},
                {"name": "10 to 15 km", "count": 8}, {"name": "over 15 km", "count": 4}]},
            {"weight": 1, "element": "number", "title": "Runs", "value": "42", "sub": "since 1 August"}]},
        "sentence": "Only four runs went beyond 15 km."}),
    (66, "share_strip", {
        "question": "What was last week made of?", "frame": TRI("07:30"),
        "header": {"label": "LAST WEEK", "title": "Almost half of it was running"},
        "content": {"rows": [
            {"element": "text", "size": "huge", "bold": True, "content": "6:40 h"},
            {"element": "share_strip", "parts": [
                {"name": "Run", "value": 190, "text": "3:10 h", "pattern": "black"}, {"name": "Bike", "value": 120, "text": "2:00 h", "pattern": "gray"},
                {"name": "Strength", "value": 50, "text": "0:50 h", "pattern": "hatched"}, {"name": "Swim", "value": 40, "text": "0:40 h", "pattern": "white"}]}]},
        "sentence": "Swimming got the least time, 40 minutes."}),
    (67, "quadrant", {
        "question": "Hard and long, or easy and short?", "frame": RUN("19:40"),
        "header": {"label": "24 RUNS BY DISTANCE AND AVERAGE HEART RATE", "title": "Mostly easy and short, one run hard and long"},
        "content": {"element": "quadrant", "points": QUAD,
                    "x_axis": {"min": 2, "split": 10, "max": 22, "unit": "km"}, "y": {"min": 115, "split": 150, "max": 185, "unit": "bpm"},
                    "fields": {"tl": "hard and short", "tr": "hard and long", "bl": "easy and short", "br": "easy and long"}},
        "sentence": "The one hard long run was the half marathon test."}),
    (68, "heat_table", {
        "question": "Which weekday and hour do I train most?", "frame": RUN("19:40"),
        "header": {"label": "SESSIONS IN THE LAST 12 WEEKS BY START TIME", "title": "Thursday and Tuesday evening are your slots"},
        "content": {"element": "heat_table", "columns": list(WD), "rows": ["5 to 9", "9 to 13", "13 to 17", "17 to 21"],
                    "values": [[1, 0, 2, 0, 1, 6, 9], [0, 0, 0, 0, 0, 4, 3], [0, 1, 0, 0, 2, 1, 1], [5, 10, 3, 11, 2, 0, 0]]},
        "sentence": "At the weekend you train early, never in the evening."}),
    (69, "week_strip", {
        "question": "What did I do this week?", "frame": RUN("19:40"),
        "header": {"label": "THIS WEEK", "title": "Three runs and one strength session so far"},
        "content": {"element": "week_strip", "days": [
            {"day": "Mo", "kind": "run", "text": "6 km"}, {"day": "Tu", "kind": "strength", "text": "30 min"},
            {"day": "We", "kind": "run", "text": "8 km"}, {"day": "Th", "kind": "run", "text": "4 km"},
            {"day": "Fr", "kind": "run", "text": "8 km", "today": True}, {"day": "Sa", "kind": "rest", "text": "rest", "planned": True},
            {"day": "Su", "kind": "bike", "text": "1:30 h", "planned": True}]},
        "sentence": "Disc is a run, square is strength, ring is a ride."}),
    (70, "two_week_strip", {
        "question": "What is behind me and what is ahead?", "frame": SUNDAY,
        "header": {"label": "LAST WEEK AND NEXT WEEK", "title": "32 km done, 38 km planned"},
        "content": {"element": "two_week_strip", "captions": ["Done: 32 km in 4 runs", "Planned: 38 km in 4 runs"], "days": [
            {"day": "Mo", "kind": "run", "text": "6"}, {"day": "Tu", "kind": "strength"}, {"day": "We", "kind": "run", "text": "8"},
            {"day": "Th", "kind": "rest"}, {"day": "Fr", "kind": "run", "text": "8"}, {"day": "Sa", "kind": "rest"},
            {"day": "Su", "kind": "run", "text": "10"},
            {"day": "Mo", "kind": "run", "text": "6"}, {"day": "Tu", "kind": "strength"}, {"day": "We", "kind": "run", "text": "9"},
            {"day": "Th", "kind": "rest"}, {"day": "Fr", "kind": "run", "text": "8"}, {"day": "Sa", "kind": "rest"},
            {"day": "Su", "kind": "run", "text": "15"}]},
        "sentence": "Numbers are kilometres. The long run grows from 10 to 15 km."}),
    (71, "year_ring", {
        "question": "When was I most active?", "frame": RUN("19:40"), "fullscreen": True,
        "header": {"label": "TRAINING HOURS PER WEEK, 2026", "title": "Most active in July, almost nothing in March"},
        "content": {"columns": [
            {"weight": 3, "element": "year_ring", "values": YEAR_H, "today": 46, "center": "2026", "sub": "h per week"},
            {"weight": 2, "rows": [
                {"element": "number", "title": "Best week", "value": f"{max(v for v in YEAR_H if v is not None):.1f}", "unit": "h", "sub": "6 to 12 July"},
                {"element": "number", "title": "Typical week", "value": f"{_median([v for v in YEAR_H if v is not None]):.1f}", "unit": "h"},
                {"element": "list", "size": "small", "points": [
                    {"sign": "dot", "lead": "Black:", "text": "weeks above 80 % of the best"},
                    {"sign": "dot", "lead": "March:", "text": "three weeks off with a cold"}]}]}]},
        "sentence": "The year runs clockwise from the top, the marker inside is today."}),
    (72, "weekday_wheel", {
        "question": "Which is my strongest day?", "frame": RUN("19:40"),
        "header": {"label": "AVERAGE KILOMETRES PER WEEKDAY, 12 WEEKS", "title": "Sunday is your strongest day by far"},
        "content": {"columns": [
            {"weight": 3, "element": "weekday_wheel", "values": [4.1, 6.8, 2.2, 7.4, 3.0, 5.2, 11.6], "format": "{:.1f} km"},
            {"weight": 2, "rows": [
                {"element": "number", "title": "Sunday average", "value": "11.6", "unit": "km"},
                {"element": "text", "size": "small", "content": "Tuesday and Thursday carry the week, Wednesday is the quietest day."}]}]}}),
    (73, "hour_grid", {
        "question": "At what times do I train?", "frame": SUNDAY,
        "header": {"label": "LAST WEEK, EVERY SESSION BY TIME OF DAY", "title": "Weekdays after 17:30, weekends in the morning"},
        "content": {"element": "hour_grid", "days": [
            {"name": "Mo", "spans": [[18.0, 18.7]]}, {"name": "Tu", "spans": [[6.5, 7.0], [18.2, 19.0]]}, {"name": "We", "spans": [[17.8, 18.8]]},
            {"name": "Th", "spans": []}, {"name": "Fr", "spans": [[17.5, 18.4]]}, {"name": "Sa", "spans": [[9.0, 10.5]]},
            {"name": "Su", "spans": [[8.5, 10.6]]}]},
        "sentence": "Only Tuesday had a second session before work."}),
    (74, "streak_chain", {
        "question": "How long is my streak?", "frame": RUN("19:40"),
        "header": {"label": "DAYS WITH 8,000 STEPS, 24 OCTOBER TO TODAY", "title": "Nine days in a row, your best run this autumn"},
        "content": {"columns": [
            {"weight": 1, "element": "number", "title": "Current streak", "value": "9", "unit": "days", "sub": "since 12 November"},
            {"weight": 4, "element": "streak_chain", "days": STREAK}]},
        "sentence": "Three days broke the chain: 25 October, 1 and 11 November."}),
    (75, "rest_day_marks", {
        "question": "Do I rest often enough?", "frame": RUN("19:40"),
        "header": {"label": "REST DAYS IN OCTOBER", "title": "Six rest days, but ten days without one"},
        "content": {"columns": [
            {"weight": 3, "element": "rest_day_marks", **OCT, "rest": [3, 8, 13, 16, 27, 30], "stretch": [17, 26]},
            {"weight": 2, "element": "list", "size": "small", "points": [
                {"sign": "dot", "lead": "6", "text": "rest days, the black fields"},
                {"sign": "warn", "lead": "10 days", "text": "without rest, 17 to 26 October (grey bar)"}]}]},
        "sentence": "One rest day inside that block would have been better."}),
    (76, "sport_calendar", {
        "question": "How did I mix the sports?", "frame": RUN("19:40"),
        "header": {"label": "OCTOBER BY SPORT", "title": "13 runs, 9 rides, 3 swims, 5 strength sessions"},
        "content": {"element": "sport_calendar", **OCT, "marks": SPORTS,
                    "legend": [{"kind": "run", "name": "run"}, {"kind": "bike", "name": "bike"}, {"kind": "swim", "name": "swim"},
                               {"kind": "strength", "name": "strength"}]},
        "sentence": "Fridays stayed free, swimming was skipped once."}),
    (77, "load_calendar", {
        "question": "Where were the heavy days?", "frame": RUN("19:40"),
        "header": {"label": "TRAINING LOAD PER DAY, OCTOBER", "title": "Heavy days: 11 October and the weekend 24/25"},
        "content": {"columns": [
            {"weight": 3, "element": "load_calendar", **OCT, "loads": LOADS},
            {"weight": 2, "element": "list", "size": "small", "points": [
                {"sign": "dot", "lead": "24 Oct:", "text": "load 150, long ride"},
                {"sign": "dot", "lead": "11 Oct:", "text": "load 140, 18 km run"},
                {"sign": "dot", "lead": "25 Oct:", "text": "load 125, 21 km run"},
                {"sign": "check", "text": "An easy day followed each one"}]}]},
        "sentence": "The side of each square grows with the load of the day."}),
    (78, "countdown_calendar", {
        "question": "How many days until the race?", "frame": RUN("19:40"),
        "header": {"label": "HALF MARATHON ON SUNDAY, 13 DECEMBER", "title": "23 days to go, four weeks of the plan left"},
        "content": {"columns": [
            {"weight": 1, "element": "number", "title": "Days left", "value": "23", "sub": "4 crossed off"},
            {"weight": 3, "element": "countdown_calendar", "days": [str(d) for d in list(range(16, 31)) + list(range(1, 14))], "done": 4, "goal": "race"}]},
        "sentence": "Each row is one week, Monday to Sunday."}),
    (79, "season_bar", {
        "question": "Where in the season am I?", "frame": RUN("19:40"),
        "header": {"label": "SEASON 2026", "title": "Off-season, eight weeks after the marathon"},
        "content": {"element": "season_bar", "today": 10.63,
                    "phases": [{"name": "Base", "from": 0, "to": 3.5, "pattern": "light"}, {"name": "Build", "from": 3.5, "to": 7, "pattern": "gray"},
                               {"name": "Peak", "from": 7, "to": 8.87, "pattern": "black"}, {"name": "Rest", "from": 8.87, "to": 9.6, "pattern": "white"},
                               {"name": "Off-season", "from": 9.6, "to": 12, "pattern": "hatched"}],
                    "events": [{"at": 4.3, "text": "10 km race, 10 May"}, {"at": 8.87, "text": "Marathon, 27 Sep"}]},
        "sentence": "Easy running until the new base phase starts in January."}),
    (80, "bedtime_calendar", {
        "question": "How regular are my bedtimes?", "frame": RUN("19:40"),
        "header": {"label": "BEDTIME EVERY NIGHT IN OCTOBER", "title": "Weekends push bedtime past midnight"},
        "content": {"columns": [
            {"weight": 3, "element": "bedtime_calendar", **OCT, "times": BEDTIMES, "late_after": 23.75},
            {"weight": 2, "rows": [
                {"weight": 2, "element": "number", "title": "Nights after 23:45", "value": "10"},
                {"weight": 3, "element": "text", "size": "small", "content": "Black dials are the late nights, all Fr and Sa. The hand points to the hour as on a wall clock."}]}]},
        "sentence": "The weekend shifts your night by about 90 minutes."}),
    (81, "weekend_compare", {
        "question": "Do I overdo the weekends?", "frame": RUN("19:40"),
        "header": {"label": "RUNNING KILOMETRES IN OCTOBER", "title": f"{_we_share} % of your kilometres fall on weekends"},
        "content": {"element": "weekend_compare", **OCT, "values": WEEKEND_KM, "unit": "km"},
        "sentence": f"{_we} of {sum(WEEKEND_KM.values())} km on Saturday and Sunday: add a third weekday run."}),
    (82, "month_columns", {
        "question": "Show me the whole year at once.", "frame": RUN("19:40"), "fullscreen": True,
        "header": {"label": "EVERY DAY OF 2026", "title": f"{len(_act)} active days so far, one hole in March"},
        "content": {"element": "month_columns", "months": YEAR_COLS},
        "sentence": "Short mark: active day. Long mark: long Sunday session. Below: active days per month."}),
    (83, "longest_gap", {
        "question": "What was my longest pause?", "frame": RUN("19:40"),
        "header": {"label": f"ALL {len(RUN_DAYS)} RUNS OF 2026", "title": "Longest pause: 19 days in March"},
        "content": {"element": "longest_gap", "days": RUN_DAYS, "from": 1, "to": 365, "today": TODAY_DOY, "marks": MONTH_MARKS,
                    "text": "3 to 21 March, a cold"},
        "sentence": "Since then you never paused for more than two days."}),
    (84, "first_last", {
        "question": "How did the year begin, where am I now?", "frame": RUN("19:40"),
        "header": {"label": "FIRST AND LATEST RUN OF 2026", "title": "Same distance, 50 seconds per km faster"},
        "content": {"element": "first_last", "change": ["50 s faster", "17 bpm lower"], "cards": [
            {"caption": "First run", "date": "Sat, 3 January", "value": "4.2", "unit": "km",
             "rows": [["Pace", "6:48 /km"], ["Average HR", "158 bpm"], ["Time", "28:34"]]},
            {"caption": "Latest run", "date": "Thu, 19 November", "value": "4.0", "unit": "km",
             "rows": [["Pace", "5:58 /km"], ["Average HR", "141 bpm"], ["Time", "23:52"]]}]},
        "sentence": "Faster and with a lower heart rate: that is real fitness."}),
    (85, "anniversary", {
        "question": "What did I do a year ago?", "frame": DONE,
        "header": {"label": "20 NOVEMBER, THEN AND NOW", "title": "A year ago 5 km was the long run"},
        "content": {"element": "anniversary",
                    "then": {"month": "NOV 2025", "day": "20", "caption": "a year ago"}, "now": {"month": "NOV 2026", "day": "20", "caption": "today"},
                    "rows": [{"name": "Run", "then": "5.0 km", "now": "8.0 km", "trend": "up"},
                             {"name": "Pace per km", "then": "6:35", "now": "5:55", "trend": "down"},
                             {"name": "Resting HR", "then": "56", "now": "49", "trend": "down"},
                             {"name": "Week total", "then": "14 km", "now": "26 km", "trend": "up"}]},
        "sentence": "Today's easy 8 km would have been your longest run then."}),
    (86, "rhythm_bars", {
        "question": "Do I keep my rhythm?", "frame": RUN("19:40"),
        "header": {"label": "RUNS PER DAY, FOUR WEEKS TO 15 NOVEMBER", "title": "Rhythm kept on 25 of 28 days, three breaks"},
        "content": {"element": "rhythm_bars", "values": RHYTHM_KM, "rhythm": RHYTHM, "periods": ["19 Oct", "26 Oct", "2 Nov", "9 Nov"],
                    "plan_name": "your usual week", "break_name": "break"},
        "sentence": "Two runs skipped, one extra run on a Monday."}),
    (87, "time_of_day_dots", {
        "question": "Am I a morning or evening runner?", "frame": RUN("19:40"),
        "header": {"label": "START TIME OF 36 RUNS", "title": "Evening runner: 26 of 36 runs after 17:00"},
        "content": {"element": "time_of_day_dots", "times": TIMES, "axis": {"from": 5, "to": 22, "marks": [6, 8, 10, 12, 14, 16, 18, 20, 22]},
                    "sections": [{"name": "Morning", "to": 11}, {"name": "Midday", "to": 16}, {"name": "Evening", "to": 22}]},
        "sentence": "Most starts fall between 18:00 and 18:30."}),
    (88, "week_number_ladder", {
        "question": "In how many weeks did I reach my goal?", "frame": RUN("19:40"),
        "header": {"label": "WEEKLY GOAL 25 KM, WEEKS 1 TO 52", "title": f"Goal reached in {_met} of 46 weeks"},
        "content": {"columns": [
            {"weight": 1, "element": "number", "title": "Goal met", "value": str(_met), "sub": "of 46, black rungs"},
            {"weight": 5, "element": "week_number_ladder", "weeks": LADDER}]},
        "sentence": "Week 47 (marked) is still open, 7 km are missing."}),
    (89, "holiday_gap", {
        "question": "For which days is there no data?", "frame": RUN("19:40"),
        "header": {"label": "RESTING HEART RATE IN OCTOBER", "title": "No data on 10 days: 10 to 18 and 27 October"},
        "content": {"columns": [
            {"weight": 3, "element": "holiday_gap", **OCT, "values": RHR, "missing_text": "watch not worn", "value_text": "resting HR"},
            {"weight": 2, "element": "list", "size": "small", "points": [
                {"sign": "dot", "lead": "Before:", "text": "48 to 51 bpm"},
                {"sign": "dot", "lead": "After:", "text": "46 to 48 bpm"},
                {"sign": "warn", "text": "What happened in between is unknown"}]}]},
        "sentence": "Lower after the holiday, but the days in between are missing."}),
    (90, "moon_week", {
        "question": "How complete was each day?", "frame": RUN("19:40"),
        "header": {"label": "DAILY STEP GOAL THIS WEEK", "title": "Two full days, Thursday only 40 %"},
        "content": {"element": "moon_week", "days": [
            {"day": "Mo", "value": 1.0}, {"day": "Tu", "value": 0.75}, {"day": "We", "value": 1.0}, {"day": "Th", "value": 0.4},
            {"day": "Fr", "value": 0.6, "today": True, "text": "60 % so far"}, {"day": "Sa", "value": None}, {"day": "Su", "value": None}]},
        "sentence": "A short walk tonight fills the fifth circle."}),
]
