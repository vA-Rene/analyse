"""Kit ideas 1 to 30: time series and trends (1-28), first comparisons (29-30). Numbers are made up."""
import datetime
import math

import render as R
from _common import RUN, BIKE, TRI, F

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ---------------------------------------------------------------- private helpers

def _line(c, pts, w=3):
    if len(pts) > 1:
        c.d.line(pts, fill=0, width=w, joint="curve")


def _dotted(c, pts, step=5):
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for s in range(n):
            x, y = a[0] + (b[0] - a[0]) * s / n, a[1] + (b[1] - a[1]) * s / n
            c.d.rectangle((x, y, x + 1, y + 1), fill=0)


def _dot(c, x, y, r=4, hollow=False):
    c.d.ellipse((x - r, y - r, x + r, y + r), fill=255 if hollow else 0, outline=0, width=2)


def _axes(c, node, box, vals, n, top=8, bars=False, right=0, xl=True):
    """Y axis with ticks, baseline and x labels. Returns the plot box, fx(index) and fy(value)."""
    y = node.get("y", {})
    span = (max(vals) - min(vals)) or 1
    vmin, vmax = y.get("min", min(vals) - span * 0.1), y.get("max", max(vals) + span * 0.1)
    ticks, labels, (px0, py0, px1, py1) = R.y_axis(c, y, vmin, vmax, box, top)
    px1 -= right
    if bars:
        fx = lambda i: px0 + (px1 - px0) * (i + 0.5) / n
    else:
        fx = lambda i: px0 + 6 + (px1 - px0 - 12) * (i / (n - 1) if n > 1 else 0.5)
    fy = lambda v: py1 - (py1 - py0) * (v - vmin) / (vmax - vmin)
    for t, l in zip(ticks, labels):
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, l, anchor="r")
    c.d.line((px0, py1, px1, py1), fill=0)
    names = node.get("x") if xl else None
    for i in R.pick_labels(c, names, node.get("x_show"), fx, n):
        if not bars:
            c.d.line((fx(i), py1, fx(i), py1 + 4), fill=0)
        c.text(fx(i), py1 + 3, names[i], anchor="m", lo=px0 - 4, hi=box[2])
    return (px0, py0, px1, py1), fx, fy


def _key(c, kind):
    def draw(x, y):
        if kind == "dotted":
            _dotted(c, [(x, y), (x + 24, y)])
        elif kind == "dash":
            c.hdash(x, x + 24, y)
        elif kind in ("thick", "thin"):
            c.d.line((x, y, x + 24, y), fill=0, width=3 if kind == "thick" else 1)
        elif kind in ("dot", "circle"):
            _dot(c, x + 14, y, 5, kind == "circle")
        else:
            c.fill((x + 2, y - 7, x + 24, y + 7), kind)
            c.d.rectangle((x + 2, y - 7, x + 24, y + 7), outline=0)
    return draw


def _legend(c, items, box):
    R.legend(c, [(name, _key(c, kind)) for name, kind in items], box)


def _pts(vals, fx, fy):
    return [(fx(i), fy(v)) for i, v in enumerate(vals) if v is not None]


def _mean(v):
    return sum(v) / len(v)


def _signed(v, f=None):
    return ("+" if v >= 0 else "−") + R.fmt(abs(v), f)


# ---------------------------------------------------------------- 1 to 10

def el_sparkline(c, node, box):
    """A sentence with tiny lines inside it: parts are strings, {"text", "bold"} or {"values"}."""
    x0, y0, x1, y1 = box = R.title(c, node, box)
    size = R.SIZE[node.get("size", "normal")]
    cy = (y0 + y1) / 2
    h = min(R.LINE[size] * 0.8, y1 - y0 - 6)
    x = x0
    for p in node["parts"]:
        if isinstance(p, str):
            p = {"text": p}
        if "values" in p:
            v, w = p["values"], p.get("width", 4) * R.LINE[size]
            lo, hi = min(v), max(v)
            pts = [(x + 4 + (w - 12) * i / (len(v) - 1), cy + h / 2 - h * (k - lo) / ((hi - lo) or 1)) for i, k in enumerate(v)]
            _line(c, pts, 2)
            _dot(c, pts[-1][0], pts[-1][1], 4)
            x += w + c.tw(" ", size)
        else:
            c.text(x, cy - R.LINE[size] / 2, p["text"], size, bool(p.get("bold")))
            x += c.tw(p["text"] + " ", size, bool(p.get("bold")))
    if x > x1 + 6:
        c.warn.append("sparkline: sentence too wide")


def el_dual_axis_line(c, node, box):
    x0, y0, x1, y1 = box = R.title(c, node, box)
    A, B = node["left"], node["right"]
    n = len(A["values"])
    lab = lambda s: [R.fmt(v, s.get("format")) + (" " + s["unit"] if s.get("unit") and v == s["marks"][-1] else "") for v in s["marks"]]
    px0, px1 = x0 + max(c.tw(t) for t in lab(A)) + 8, x1 - max(c.tw(t) for t in lab(B)) - 10
    py0, py1 = y0 + 34, y1 - 26
    fx = lambda i: px0 + 10 + (px1 - px0 - 20) * i / (n - 1)
    fy = lambda s, v: py1 - (py1 - py0) * (v - s["marks"][0]) / (s["marks"][-1] - s["marks"][0])
    for v, t in zip(A["marks"], lab(A)):
        c.hdots(px0, px1, fy(A, v))
        c.text(px0 - 6, fy(A, v) - 12, t, anchor="r")
    for v, t in zip(B["marks"], lab(B)):
        c.d.line((px1, fy(B, v), px1 + 4, fy(B, v)), fill=0)
        c.text(px1 + 8, fy(B, v) - 12, t)
    c.d.line((px0, py0, px0, py1, px1, py1, px1, py0), fill=0)
    _line(c, [(fx(i), fy(A, v)) for i, v in enumerate(A["values"])])
    pb = [(fx(i), fy(B, v)) for i, v in enumerate(B["values"])]
    _line(c, pb, 1)
    for p in pb:
        _dot(c, p[0], p[1], 4, True)
    c.d.line((x0, y0 + 10, x0 + 24, y0 + 10), fill=0, width=3)
    c.text(x0 + 30, y0 - 2, A["name"])
    w = c.tw(B["name"])
    c.text(x1 - w, y0 - 2, B["name"])
    c.d.line((x1 - w - 34, y0 + 10, x1 - w - 8, y0 + 10), fill=0)
    _dot(c, x1 - w - 21, y0 + 10, 4, True)
    for i in R.pick_labels(c, node.get("x"), node.get("x_show"), fx, n):
        c.text(fx(i), py1 + 3, node["x"][i], anchor="m", lo=x0, hi=x1)


def el_range_line(c, node, box):
    box = R.title(c, node, box)
    lo, hi, mid = node["low"], node["high"], node["values"]
    n = len(mid)
    _, fx, fy = _axes(c, node, box, lo + hi, n, top=30)
    pat = node.get("pattern", "light")
    c.fill_poly(_pts(hi, fx, fy) + _pts(lo, fx, fy)[::-1], pat)
    for row in (lo, hi):
        _line(c, _pts(row, fx, fy), 1)
    _line(c, _pts(mid, fx, fy))
    _legend(c, [(node.get("name", "average"), "thick"), (node.get("range_name", "lowest to highest"), pat)], box)


def el_rolling_average(c, node, box):
    box = R.title(c, node, box)
    vals, k = node["values"], node.get("window", 7)
    n = len(vals)
    avg = [_mean(vals[i - k + 1:i + 1]) if i >= k - 1 else None for i in range(n)]
    _, fx, fy = _axes(c, node, box, vals, n, top=30, right=46)
    for p in _pts(vals, fx, fy):
        _dot(c, p[0], p[1], 3)
    pts = _pts(avg, fx, fy)
    _line(c, pts)
    f = node.get("y", {}).get("format")
    _dot(c, pts[0][0], pts[0][1], 6, True)
    _dot(c, pts[-1][0], pts[-1][1], 6, True)
    c.label(pts[0][0], pts[0][1] + 8, R.fmt(avg[k - 1], f), bold=True)
    c.label(pts[-1][0] + 12, pts[-1][1] - 12, R.fmt(avg[-1], f), anchor="l", bold=True)
    _legend(c, [(node.get("name", "each day"), "dot"), (f"{k}-day average", "thick")], box)


def el_step_line(c, node, box):
    box = R.title(c, node, box)
    vals = node["values"]
    n = len(vals)
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, vals, n, top=26, bars=True)
    band = (px1 - px0) / n
    pts = []
    for i, v in enumerate(vals):
        pts += [(px0 + band * i, fy(v)), (px0 + band * (i + 1), fy(v))]
    c.d.line(pts, fill=0, width=3)
    for i, v in enumerate(vals):
        if i == 0 or v != vals[i - 1]:
            x = px0 + band * i
            if i:
                c.vdots(x, fy(v), py1, 3)
                _dot(c, x, fy(v), 6)
            c.label(x + 8, fy(v) - 27, R.fmt(v, node.get("y", {}).get("format")), anchor="l", bold=True)


def el_slope_chart(c, node, box):
    """Rows with a value then and now; the line rises when the measure got better."""
    x0, y0, x1, y1 = box = R.title(c, node, box)
    rows = node["rows"]
    f = lambda r, v: R.fmt(v, r.get("format")) + (" " + r["unit"] if r.get("unit") else "")
    pct = [(r["to"] - r["from"]) / r["from"] * 100 for r in rows]
    right = [f(r, r["to"]) for r in rows]
    xa = x0 + max(c.tw(r["name"]) for r in rows) + max(c.tw(f(r, r["from"]), 18, True) for r in rows) + 34
    xb = x1 - max(c.tw(t, 18, True) for t in right) - max(c.tw(_signed(p) + " %") for p in pct) - 30
    c.text(xa, y0 - 2, node["from"], 18, True, anchor="m")
    c.text(xb, y0 - 2, node["to"], 18, True, anchor="m")
    c.text((xa + xb) / 2, y0 - 2, node.get("note", "rising line: better"), 18, anchor="m")
    rh = (y1 - y0 - 30) / len(rows)
    for i, r in enumerate(rows):
        ya = y0 + 30 + rh * (i + 0.5)
        good = (pct[i] < 0) == (r.get("better") == "down")
        yb = ya - (1 if good else -1) * rh * 0.42 * abs(pct[i]) / max(abs(p) for p in pct)
        c.text(x0, ya - 13, r["name"])
        c.text(xa - 12, ya - 13, f(r, r["from"]), 18, True, anchor="r")
        if good:
            c.d.line((xa, ya, xb, yb), fill=0, width=3)
        else:
            _dotted(c, [(xa, ya), (xb, yb)], 6)
        _dot(c, xa, ya, 5, True)
        _dot(c, xb, yb, 5)
        tx, w = c.label(xb + 12, yb - 13, right[i], anchor="l", bold=True)
        c.text(tx + w + 10, yb - 13, _signed(pct[i]) + " %")


def el_bump_chart(c, node, box):
    x0, y0, x1, y1 = box = R.title(c, node, box)
    S = node["series"]
    n = len(S[0]["ranks"])
    k = max(r for s in S for r in s["ranks"])
    side = max(c.tw(s["name"], 18, True) for s in S) + 24
    px0, px1, py0, py1 = x0 + side, x1 - side, y0 + 14, y1 - 40
    fx = lambda i: px0 + (px1 - px0) * i / (n - 1)
    fy = lambda r: py0 + (py1 - py0) * (r - 1) / max(1, k - 1)
    for i, name in enumerate(node.get("x", [])):
        c.text(fx(i), y1 - 24, name, anchor="m")
    for s in sorted(S, key=lambda s: bool(s.get("highlight"))):
        strong = bool(s.get("highlight"))
        pts = [(fx(i), fy(r)) for i, r in enumerate(s["ranks"])]
        _line(c, pts, 6 if strong else 2)
        for (x, y), r in zip(pts, s["ranks"]):
            c.d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=0 if strong else 255, outline=0, width=2)
            c.text(x, y - 13, str(r), 18, True, anchor="m", fill=255 if strong else 0)
        c.text(pts[0][0] - 20, pts[0][1] - 13, s["name"], 18, strong, anchor="r")
        c.text(pts[-1][0] + 20, pts[-1][1] - 13, s["name"], 18, strong)


def _stack(c, layers, fx, ya, scale):
    """Stacked polygons. ya(i) is the upper start per column, scale(i) the pixels per unit."""
    n = len(layers[0]["values"])
    base = [0.0] * n
    for l in layers:
        top = [base[i] + l["values"][i] for i in range(n)]
        poly = [(fx(i), ya(i) + base[i] * scale(i)) for i in range(n)] + [(fx(i), ya(i) + top[i] * scale(i)) for i in range(n - 1, -1, -1)]
        c.fill_poly(poly, l.get("pattern", "white"))
        c.d.line(poly + [poly[0]], fill=0, width=2)
        base = top


def el_stream(c, node, box):
    x0, y0, x1, y1 = box = R.title(c, node, box)
    L = node["layers"]
    n = len(L[0]["values"])
    tot = [sum(l["values"][i] for l in L) for i in range(n)]
    px0, px1, py0, py1 = x0 + 8, x1 - 8, y0 + 50, y1 - 26
    cy, sc = (py0 + py1) / 2, (py1 - py0) / max(tot)
    fx = lambda i: px0 + (px1 - px0) * i / (n - 1)
    c.hdots(px0, px1, cy, 6)
    _stack(c, L, fx, lambda i: cy - tot[i] / 2 * sc, lambda i: sc)
    for i, name in enumerate(node.get("x", [])):
        c.text(fx(i), py1 + 3, name, anchor="m", lo=x0, hi=x1)
    for i in {tot.index(max(tot)), tot.index(min(tot))}:
        c.label(fx(i), cy - tot[i] / 2 * sc - 25, R.fmt(tot[i]) + " " + node.get("unit", ""), lo=x0, hi=x1, bold=True)
    _legend(c, [(l["name"], l.get("pattern", "white")) for l in L], box)


def el_stacked_area(c, node, box):
    box = R.title(c, node, box)
    L = node["layers"]
    n = len(L[0]["values"])
    tot = [sum(l["values"][i] for l in L) for i in range(n)]
    node = {"y": {"min": 0, "max": 100, "marks": [0, 50, 100], "unit": "%"}, **node}
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, [0, 100], n, top=30, right=50)
    _stack(c, L[::-1], fx, lambda i: py0, lambda i: (py1 - py0) / tot[i])
    for i, x, anchor in ((0, fx(0) + 10, "l"), (n - 1, px1 + 6, "l")):
        acc = 0
        for l in L:
            v = l["values"][i] / tot[i] * 100
            if fy(0) - fy(v) >= 24:
                c.label(x, fy(acc + v / 2) - 12, f"{v:.0f} %", anchor=anchor, bold=True)
            acc += v
    _legend(c, [(l["name"], l.get("pattern", "white")) for l in L], box)


def el_candle_days(c, node, box):
    box = R.title(c, node, box)
    D = node["days"]
    n = len(D)
    node = {**node, "x": [d["name"] for d in D]}
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, [d["low"] for d in D] + [d["high"] for d in D], n, top=30, bars=True)
    bw = min((px1 - px0) / n * 0.36, 30)
    for i, d in enumerate(D):
        x = fx(i)
        c.d.line((x, fy(d["low"]), x, fy(d["high"])), fill=0, width=2)
        for k in ("low", "high"):
            c.d.line((x - 6, fy(d[k]), x + 6, fy(d[k])), fill=0, width=2)
        b = (x - bw / 2, fy(d["avg"]), x + bw / 2, fy(d["rest"]))
        c.fill(b, "black" if d.get("highlight") else "gray")
        c.d.rectangle([round(v) for v in b], outline=0)
        c.text(x + 10, fy(d["high"]) - 6, R.fmt(d["high"]), 18, bool(d.get("highlight")))
    _legend(c, [("lowest to highest", "thin"), ("resting to average", "gray")], box)


# ---------------------------------------------------------------- 11 to 20

def el_horizon(c, node, box):
    x0, y0, x1, y1 = box = R.title(c, node, box)
    rows = node["rows"]
    pats = ("light", "gray", "black")
    left = max(c.tw(r["name"]) for r in rows) + 10
    px0, px1, py0, py1 = x0 + left, x1 - 2, y0 + 28, y1 - 24
    rh = (py1 - py0) / len(rows)
    sh = min(rh - 8, 64)
    n = len(rows[0]["values"])
    fx = lambda i: round(px0 + (px1 - px0) * i / n)
    for k, r in enumerate(rows):
        vmax = r.get("max", max(r["values"]))
        yb = py0 + rh * k + (rh + sh) / 2
        for i, v in enumerate(r["values"]):
            lvl = v / vmax * 3
            for b in range(3):
                f = min(1.0, max(0.0, lvl - b))
                if f > 0:
                    c.fill((fx(i), yb - sh * f, max(fx(i) + 1, fx(i + 1)), yb), pats[b])
        c.d.rectangle((px0, round(yb - sh), px1, round(yb)), outline=0)
        c.text(x0, yb - sh / 2 - 12, r["name"])
    for i, name in node.get("x", []):
        c.d.line((fx(i), py1 - 4, fx(i), py1 + 2), fill=0)
        c.text(fx(i) + 3, py1 + 1, name)
    _legend(c, list(zip(node.get("band_names", ["low", "medium", "high"]), pats)), box)


def el_cumulative_race(c, node, box):
    box = R.title(c, node, box)
    cum = lambda v: [sum(v[:i + 1]) for i in range(len(v))]
    A, B = cum(node["this"]["values"]), cum(node["last"]["values"])
    n, i = len(B), len(A) - 1
    name_w = max(c.tw(node[k]["name"], 18, True) for k in ("this", "last")) + 14
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, [0] + A + B, n, top=10, right=name_w)
    _line(c, _pts(B, fx, fy), 1)
    _line(c, _pts(A, fx, fy))
    x = fx(i)
    c.d.line((x, fy(A[i]), x, fy(B[i])), fill=0, width=2)
    for v in (A[i], B[i]):
        c.d.line((x - 6, fy(v), x + 6, fy(v)), fill=0, width=2)
    _dot(c, x, fy(A[i]), 6)
    c.label(x - 12, fy(A[i]) - 26, _signed(A[i] - B[i]) + " " + node.get("unit", ""), anchor="r", bold=True)
    c.label(x + 12, fy(A[i]) - 22, node["this"]["name"], anchor="l", bold=True)
    c.text(fx(n - 1) + 10, fy(B[-1]) - 12, node["last"]["name"])


def el_year_overlay(c, node, box):
    box = R.title(c, node, box)
    S = node["series"]
    n = max(len(s["values"]) for s in S)
    vals = [v for s in S for v in s["values"] if v is not None]
    _, fx, fy = _axes(c, node, box, vals, n, top=12, right=50)
    ends = []
    for k, s in enumerate(S):
        pts = _pts(s["values"], fx, fy)
        last = k == len(S) - 1
        if last:
            _line(c, pts, 4)
            _dot(c, pts[-1][0], pts[-1][1], 6)
        elif k == len(S) - 2:
            _line(c, pts, 1)
        else:
            _dotted(c, pts)
        ends.append((pts[-1][1] - (12 if last else 0), pts[-1][0], s["name"], last))
    prev = None
    for y, x, name, last in sorted(ends, reverse=True):       # from the bottom up, keep labels apart
        if prev and abs(x - prev[1]) < 60 and y > prev[0] - 22:
            y = prev[0] - 22
        c.label(x + 10, y - 12, name, anchor="l", bold=last, hi=box[2])
        prev = (y, x)


def el_before_after_line(c, node, box):
    box = R.title(c, node, box)
    vals, cut = node["values"], node["cut"]
    n = len(vals)
    f = node.get("y", {}).get("format")
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, vals, n, top=30)
    xc = (fx(cut - 1) + fx(cut)) / 2
    _line(c, _pts(vals, fx, fy), 2)
    names = node.get("names", ["before", "after"])
    for seg, xa, xb, name in ((vals[:cut], px0, xc, names[0]), (vals[cut:], xc, px1, names[1])):
        m = _mean(seg)
        c.hdash(xa + 6, xb - 6, fy(m))
        c.d.line((xa + 6, fy(m) + 1, xb - 6, fy(m) + 1), fill=0)
        c.label((xa + xb) / 2, min(fy(v) for v in seg) - 27, f"{name}: {R.fmt(m, f)}", bold=True)
    c.d.line((xc, py0 - 6, xc, py1), fill=0, width=3)
    c.label(xc, py0 - 30, node.get("cut_text", ""), lo=box[0], hi=box[2])


def el_anomaly_line(c, node, box):
    box = R.title(c, node, box)
    vals, k = node["values"], node.get("sigma", 2)
    n, m = len(vals), _mean(vals)
    sd = math.sqrt(_mean([(v - m) ** 2 for v in vals]))
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, vals, n, top=30)
    c.fill((px0, fy(m + k * sd), px1, fy(m - k * sd)), "light")
    _line(c, _pts(vals, fx, fy), 2)
    for i, v in enumerate(vals):
        if abs(v - m) > k * sd:
            c.d.ellipse((fx(i) - 9, fy(v) - 9, fx(i) + 9, fy(v) + 9), outline=0, width=3)
            _dot(c, fx(i), fy(v), 4)
            name = node["x"][i] + ": " if node.get("x") else ""
            c.label(fx(i) + 14, fy(v) - 12, name + R.fmt(v, node.get("y", {}).get("format")), anchor="l", hi=box[2], bold=True)
    _legend(c, [(node.get("band_name", "usual range"), "light")], box)


def el_trend_arrow_row(c, node, box):
    x0, y0, x1, y1 = box = R.title(c, node, box)
    items = node["items"]
    cw = (x1 - x0) / len(items)
    ay = (y0 + 28 + y1 - 60) / 2
    L = min(cw * 0.3, (y1 - 60 - y0 - 28) / 2)
    for i, it in enumerate(items):
        cx = x0 + cw * (i + 0.5)
        if i:
            c.vdots(x0 + cw * i, y0, y1, 3)
        c.text(cx, y0 - 2, it["name"], 18, anchor="m", maxw=cw - 6)
        a = math.radians(max(-1, min(1, it["slope"])) * 60)
        ux, uy = math.cos(a), -math.sin(a)
        tip = (cx + L * ux, ay + L * uy)
        neck = (tip[0] - 22 * ux, tip[1] - 22 * uy)
        c.d.line((cx - L * ux, ay - L * uy, neck[0], neck[1]), fill=0, width=9)
        c.d.polygon([tip, (neck[0] - 15 * uy, neck[1] + 15 * ux), (neck[0] + 15 * uy, neck[1] - 15 * ux)], fill=0)
        c.text(cx, y1 - 56, it["value"], 24, True, anchor="m")
        c.text(cx, y1 - 24, it.get("sub", ""), 18, anchor="m", maxw=cw - 6)


def el_week_shape(c, node, box):
    box = R.title(c, node, box)
    vals, lo, hi = node["values"], node.get("low"), node.get("high")
    node = {"x": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], **node}
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, [0] + (hi or vals), 7, top=30, bars=True)
    bw = min((px1 - px0) / 7 * 0.5, 56)
    best = vals.index(max(vals))
    for i, v in enumerate(vals):
        b = (fx(i) - bw / 2 - 8, fy(v), fx(i) + bw / 2 - 8, py1)
        c.fill(b, "black" if i == best else "gray")
        c.d.rectangle([round(k) for k in b], outline=0)
        if lo and hi:
            x = b[2] + 10
            c.d.line((x, fy(lo[i]), x, fy(hi[i])), fill=0, width=2)
            for k in (lo[i], hi[i]):
                c.d.line((x - 5, fy(k), x + 5, fy(k)), fill=0, width=2)
        c.text(fx(i) - 8, fy(v) - 23, R.fmt(v, node.get("y", {}).get("format")), 18, i == best, anchor="m")
    _legend(c, [(node.get("name", "average"), "gray")] + ([(node.get("range_name", "least to most"), "thin")] if lo and hi else []), box)


def el_day_shape(c, node, box):
    box = R.title(c, node, box)
    vals = node["values"]
    n = len(vals)
    lo, hi = node.get("low"), node.get("high")
    (px0, py0, px1, py1), _, fy = _axes(c, node, box, vals + (lo or []) + (hi or []), n, top=30, xl=False)
    fx = lambda h: px0 + (px1 - px0) * h / 24
    wrap = lambda v: [(fx(i * 24 / n), fy(k)) for i, k in enumerate(v + v[:1])]
    if lo and hi:
        c.fill_poly(wrap(hi) + wrap(lo)[::-1], "light")
    _line(c, wrap(vals))
    for h in node.get("hours", [0, 6, 12, 18, 24]):
        c.d.line((fx(h), py1, fx(h), py1 + 4), fill=0)
        c.text(fx(h), py1 + 3, f"{h}:00", anchor="m", lo=box[0], hi=box[2])
    i = vals.index(min(vals))
    x, y = fx(i * 24 / n), fy(vals[i])
    c.vdots(x, py0, py1, 3)
    c.d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=0, width=3)
    c.label(x, (fy(hi[i]) if hi else y) - 32, f"{node.get('min_text', 'lowest')}: {R.fmt(vals[i])} at {round(i * 24 / n)}:00", hi=box[2], bold=True)
    _legend(c, [(node.get("name", "average day"), "thick")] + ([(node.get("range_name", "usual range"), "light")] if lo and hi else []), box)


def el_lag_pair(c, node, box):
    """Bars for the first measure; the second is drawn shifted left by `lag` so that pairs line up."""
    x0, y0, x1, y1 = box = R.title(c, node, box)
    A, B, lag, hl = node["first"], node["second"], node.get("lag", 1), node.get("highlight", [])
    n = len(A["values"])
    px0, px1, py0, py1 = x0 + max(c.tw(s["name"]) for s in (A, B)) + 12, x1 - 6, y0 + 22, y1 - 26
    mid = (py0 + py1) / 2 - 4
    band = (px1 - px0) / n
    fx = lambda i: px0 + band * (i + 0.5)
    fa = lambda v: mid - (mid - py0) * v / max(A["values"])
    bl, bh = min(B["values"]), max(B["values"])
    fb = lambda v: py1 - 8 - (py1 - mid - 30) * (v - bl) / ((bh - bl) or 1)
    c.text(x0, (py0 + mid) / 2 - 12, A["name"])
    c.text(x0, (mid + py1) / 2, B["name"])
    c.d.line((px0, mid, px1, mid), fill=0)
    c.d.line((px0, py1, px1, py1), fill=0)
    pts = [(fx(j - lag), fb(B["values"][j])) for j in range(lag, n)]
    for i in hl:
        c.vdots(fx(i), mid, pts[i][1] if i < len(pts) else py1, 3)
    _line(c, pts, 2)
    for i, v in enumerate(A["values"]):
        b = (fx(i) - band * 0.3, fa(v), fx(i) + band * 0.3, mid)
        c.fill(b, "black" if i in hl else "gray")
        c.d.rectangle([round(k) for k in b], outline=0)
        if i in hl:
            c.text(fx(i), fa(v) - 23, R.fmt(v, A.get("format")), 18, True, anchor="m")
        c.text(fx(i), py1 + 3, node["x"][i], anchor="m")
    for i, (x, y) in enumerate(pts):
        _dot(c, x, y, 6 if i in hl else 4, i not in hl)
        if i in hl:
            c.label(x + 12, y - 14, R.fmt(B["values"][i + lag], B.get("format")), anchor="l", bold=True)


def el_plateau_marker(c, node, box):
    box = R.title(c, node, box)
    vals, tol, need = node["values"], node["tolerance"], node.get("min_len", 4)
    n = len(vals)
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, vals, n, top=30)
    s = 0
    while s < n:
        e = s
        while e + 1 < n and max(vals[s:e + 2]) - min(vals[s:e + 2]) <= tol:
            e += 1
        if e - s + 1 >= need:
            c.fill((fx(s), py0, fx(e), py1), node.get("pattern", "hatched"))
            c.d.line((fx(s), py0 + 6, fx(s), py0 - 4, fx(e), py0 - 4, fx(e), py0 + 6), fill=0, width=2)
            c.label((fx(s) + fx(e)) / 2, py0 - 29, f"{node.get('text', 'flat')}: {e - s + 1} {node.get('unit', 'weeks')}", lo=box[0], hi=box[2], bold=True)
            s = e + 1
        else:
            s += 1
    pts = _pts(vals, fx, fy)
    c.d.line(pts, fill=255, width=9, joint="curve")
    _line(c, pts)


# ---------------------------------------------------------------- 21 to 30

def el_best_stretch(c, node, box):
    box = R.title(c, node, box)
    vals, k = node["values"], node["window"]
    n = len(vals)
    means = [_mean(vals[i:i + k]) for i in range(n - k + 1)]
    s = means.index(min(means) if node.get("best") == "low" else max(means))
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, vals, n, top=30)
    b = (fx(s) - 8, py0, fx(s + k - 1) + 8, py1)
    c.fill(b, "light")
    c.d.rectangle([round(v) for v in b], outline=0, width=3)
    _line(c, _pts(vals, fx, fy))
    text = f"{node.get('text', 'best stretch')}: {R.fmt(means[s], node.get('format'))}"
    c.label((b[0] + b[2]) / 2, py0 - 28, text, lo=box[0], hi=box[2], bold=True)


def el_min_max_labels(c, node, box):
    box = R.title(c, node, box)
    vals = node["values"]
    n = len(vals)
    _, fx, fy = _axes(c, node, box, vals, n, top=30)
    _line(c, _pts(vals, fx, fy))
    unit = " " + node["unit"] if node.get("unit") else ""
    for v, dy in ((max(vals), -32), (min(vals), 10)):
        i = vals.index(v)
        _dot(c, fx(i), fy(v), 7, True)
        c.label(fx(i), fy(v) + dy, f"{R.fmt(v, node.get('y', {}).get('format'))}{unit}, {node['x'][i]}", lo=box[0], hi=box[2], bold=True)


def el_projection_cone(c, node, box):
    box = R.title(c, node, box)
    vals, ahead, k = node["values"], node["ahead"], node.get("fit", 6)
    n = len(vals)
    ys = vals[-k:]
    slope = sum((i - (k - 1) / 2) * (v - _mean(ys)) for i, v in enumerate(ys)) / sum((i - (k - 1) / 2) ** 2 for i in range(k))
    mid = lambda j: vals[-1] + slope * j
    half = lambda j: node["spread"] * math.sqrt(j)
    f = node.get("y", {}).get("format")
    lo, hi = mid(ahead) - half(ahead), mid(ahead) + half(ahead)
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, vals + [lo, hi], n + ahead, top=30, right=c.tw(f"{R.fmt(lo, f)} to {R.fmt(hi, f)}", 18, True) + 8)
    up = [(fx(n - 1 + j), fy(mid(j) + half(j))) for j in range(ahead + 1)]
    down = [(fx(n - 1 + j), fy(mid(j) - half(j))) for j in range(ahead + 1)]
    c.fill_poly(up + down[::-1], "light")
    _line(c, up, 1)
    _line(c, down, 1)
    _dotted(c, [(fx(n - 1), fy(vals[-1])), (fx(n - 1 + ahead), fy(mid(ahead)))], 6)
    _line(c, _pts(vals, fx, fy))
    c.vdots(fx(n - 1), py0, py1, 3)
    c.label(fx(n - 1), py0 - 28, node.get("now_text", "today"))
    _dot(c, fx(n - 1), fy(vals[-1]), 5)
    c.label(px1 + 4, fy(mid(ahead)) - 12, f"{R.fmt(lo, f)} to {R.fmt(hi, f)}", anchor="l", bold=True)


def el_target_line(c, node, box):
    box = R.title(c, node, box)
    vals, t = node["values"], node["target"]
    n = len(vals)
    gap = f"{R.fmt(abs(vals[-1] - t['value']), node.get('gap_format', '{:.1f}'))} {node.get('gap_text', 'to go')}"
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, vals + [t["value"]], n, top=10, right=c.tw(gap, 18, True) + 34)
    yt, ye, x = fy(t["value"]), fy(vals[-1]), fx(n - 1) + 16
    c.hdash(px0, box[2], yt)
    c.label(px0 + 10, yt - 25 if yt > ye else yt + 3, t["text"], anchor="l")
    _line(c, _pts(vals, fx, fy))
    _dot(c, fx(n - 1), ye, 6)
    m = (yt + ye) / 2
    s = 1 if yt > ye else -1
    c.arrow(x, m, x, yt - 3 * s)
    c.arrow(x, m, x, ye + 3 * s)
    c.label(x + 12, m - 12, gap, anchor="l", bold=True)


def el_seasonal_ribbon(c, node, box):
    box = R.title(c, node, box)
    lo, hi, vals = node["low"], node["high"], node["values"]
    n = len(lo)
    pat = node.get("pattern", "hatched")
    _, fx, fy = _axes(c, node, box, lo + hi + vals, n, top=30)
    c.fill_poly(_pts(hi, fx, fy) + _pts(lo, fx, fy)[::-1], pat)
    _line(c, _pts(hi, fx, fy), 1)
    _line(c, _pts(lo, fx, fy), 1)
    pts = _pts(vals, fx, fy)
    c.d.line(pts, fill=255, width=9, joint="curve")
    _line(c, pts)
    _dot(c, pts[-1][0], pts[-1][1], 6)
    c.label(pts[-1][0] + 12, pts[-1][1] - 12, node.get("now_text", "today"), anchor="l", bold=True, hi=box[2])
    _legend(c, [(node.get("name", "this year"), "thick"), (node.get("range_name", "earlier years"), pat)], box)


def el_dot_strip_time(c, node, box):
    x0, y0, x1, y1 = box = R.title(c, node, box)
    rows = node["rows"]
    n = max(len(r["values"]) for r in rows)
    vmax = node.get("max", max(v for r in rows for v in r["values"] if v))
    px0, px1, py0, py1 = x0 + max(c.tw(r["name"]) for r in rows) + 12, x1 - 4, y0 + 28, y1 - 24
    rh, pitch = (py1 - py0) / len(rows), (px1 - px0) / n
    rad = lambda v: max(2.5, min(pitch / 2 - 1, rh / 2 - 2) * math.sqrt(v / vmax))
    for k, r in enumerate(rows):
        cy = py0 + rh * (k + 0.5)
        c.text(x0, cy - 13, r["name"])
        for i, v in enumerate(r["values"]):
            x = px0 + pitch * (i + 0.5)
            if v is None:
                continue
            c.d.line((x - pitch / 2, cy, x + pitch / 2, cy), fill=0)
            if v:
                _dot(c, x, cy, rad(v))
    for d in node.get("x_marks", []):
        c.text(px0 + pitch * (d - 0.5), py1 + 1, str(d), anchor="m")
    x = x1
    for v in reversed(node.get("legend", [])):
        t = f"{R.fmt(v)} {node.get('unit', '')}"
        x -= c.tw(t)
        c.text(x, y0 - 2, t)
        x -= rad(v) + 8
        _dot(c, x, y0 + 10, rad(v))
        x -= rad(v) + 16


def el_difference_bars(c, node, box):
    x0, y0, x1, y1 = box = R.title(c, node, box)
    vals = node["values"]
    d = [b - a for a, b in zip(vals, vals[1:])]
    n = len(d)
    px0, px1, py0, py1 = x0 + 6, x1 - 6, y0 + 4, y1 - 26
    cy = (py0 + py1) / 2
    sc = ((py1 - py0) / 2 - 24) / max(abs(v) for v in d)
    band = (px1 - px0) / n
    for i, v in enumerate(d):
        cx = px0 + band * (i + 0.5)
        b = (cx - band * 0.3, min(cy, cy - v * sc), cx + band * 0.3, max(cy, cy - v * sc))
        c.fill(b, "black" if v > 0 else "hatched")
        c.d.rectangle([round(k) for k in b], outline=0)
        c.text(cx, b[1] - 24 if v > 0 else b[3] + 1, _signed(v, node.get("format")), 18, True, anchor="m")
        c.text(cx, py1 + 3, node["x"][i + 1], anchor="m")
    c.d.line((px0, cy, px1, cy), fill=0, width=2)
    c.hdots(px0, px1, py1 + 1, 4)


def el_threshold_crossings(c, node, box):
    box = R.title(c, node, box)
    vals, t = node["values"], node["threshold"]["value"]
    n = len(vals)
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, vals + [t], n, top=56)
    yt = fy(t)
    c.fill_poly([(fx(i), min(fy(v), yt)) for i, v in enumerate(vals)] + [(fx(n - 1), yt), (fx(0), yt)], "gray")
    _line(c, _pts(vals, fx, fy), 2)
    c.hdash(px0, px1, yt)
    count = 0
    for i in range(1, n):
        if vals[i - 1] <= t < vals[i]:
            count += 1
            x = fx(i - 1) + (fx(i) - fx(i - 1)) * (t - vals[i - 1]) / (vals[i] - vals[i - 1])
            c.vdots(x, py0 - 6, yt, 3)
            c.d.ellipse((x - 12, py0 - 30, x + 12, py0 - 6), fill=0)
            c.text(x, py0 - 31, str(count), 18, True, anchor="m", fill=255)
    _legend(c, [(f"{count} × {node['threshold']['text']}", "dash")], box)


def el_dumbbell(c, node, box):
    x0, y0, x1, y1 = box = R.title(c, node, box)
    rows, a = node["rows"], node["axis"]
    f = a.get("format")
    px0, px1, py0, py1 = x0 + max(c.tw(r["name"]) for r in rows) + 16, x1 - 16, y0 + 28, y1 - 24
    fx = lambda v: px0 + (px1 - px0) * (v - a["min"]) / (a["max"] - a["min"])
    rh = (py1 - py0) / len(rows)
    for t in a.get("marks", []):
        c.vdots(fx(t), py0, py1, 4)
        c.text(fx(t), py1 + 1, R.fmt(t, f) + (" " + a["unit"] if a.get("unit") and t == a["marks"][-1] else ""), anchor="m", lo=x0, hi=x1)
    for i, r in enumerate(rows):
        cy = py0 + rh * (i + 0.5)
        xa, xb = fx(r["then"]), fx(r["now"])
        s = 1 if xb < xa else -1
        c.text(x0, cy - 13, r["name"])
        c.d.line((xa, cy, xb, cy), fill=0, width=4)
        _dot(c, xa, cy, 7, True)
        _dot(c, xb, cy, 8)
        c.label(xa + 14 * s, cy - 13, R.fmt(r["then"], f), anchor="l" if s > 0 else "r")
        c.label(xb - 14 * s, cy - 13, R.fmt(r["now"], f), anchor="r" if s > 0 else "l", bold=True)
    names = node.get("names", ["then", "now"])
    _legend(c, [(names[0], "circle"), (names[1], "dot")], box)


def el_paired_bars(c, node, box):
    box = R.title(c, node, box)
    A, B = node["a"], node["b"]
    n = len(A["values"])
    f = node.get("y", {}).get("format")
    (px0, py0, px1, py1), fx, fy = _axes(c, node, box, [0] + A["values"] + B["values"], n, top=52, bars=True)
    bw = min((px1 - px0) / n * 0.3, 54)
    for i in range(n):
        for s, xa, pat in ((A, fx(i) - bw - 2, A.get("pattern", "gray")), (B, fx(i) + 2, B.get("pattern", "black"))):
            b = (xa, fy(s["values"][i]), xa + bw, py1)
            c.fill(b, pat)
            c.d.rectangle([round(k) for k in b], outline=0)
            c.text(xa + bw / 2, b[1] - 23, R.fmt(s["values"][i], f), 18, s is B, anchor="m")
    _legend(c, [(A["name"], A.get("pattern", "gray")), (B["name"], B.get("pattern", "black"))], box)


ELEMENTS = {"sparkline": el_sparkline, "dual_axis_line": el_dual_axis_line, "range_line": el_range_line,
            "rolling_average": el_rolling_average, "step_line": el_step_line, "slope_chart": el_slope_chart,
            "bump_chart": el_bump_chart, "stream": el_stream, "stacked_area": el_stacked_area, "candle_days": el_candle_days,
            "horizon": el_horizon, "cumulative_race": el_cumulative_race, "year_overlay": el_year_overlay,
            "before_after_line": el_before_after_line, "anomaly_line": el_anomaly_line, "trend_arrow_row": el_trend_arrow_row,
            "week_shape": el_week_shape, "day_shape": el_day_shape, "lag_pair": el_lag_pair, "plateau_marker": el_plateau_marker,
            "best_stretch": el_best_stretch, "min_max_labels": el_min_max_labels, "projection_cone": el_projection_cone,
            "target_line": el_target_line, "seasonal_ribbon": el_seasonal_ribbon, "dot_strip_time": el_dot_strip_time,
            "difference_bars": el_difference_bars, "threshold_crossings": el_threshold_crossings, "dumbbell": el_dumbbell,
            "paired_bars": el_paired_bars}


# ---------------------------------------------------------------- example data (made up)

DAYS14 = ["7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20"]
WD = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_bump = lambda i, mid, wide: math.exp(-((i - mid) / wide) ** 2)
STRESS = [round(max(5, min(95, 27 + 7 * math.sin(i / 9) + 5 * math.sin(i / 3.1 + 1) + 50 * _bump(i, 75, 14) + 54 * _bump(i, 255, 16)))) for i in range(324)]
LOAD = [round(max(0, 42 + 30 * math.sin(2 * math.pi * (i - 95) / 365) + 12 * math.sin(i / 5) + 8 * math.sin(i / 1.7))) for i in range(324)]
MONTH_START = [[sum((31, 28, 31, 30, 31, 30, 31, 31, 30, 31)[:m]), MON[m]] for m in range(11)]
HR_RUN = [118, 126, 132, 136, 138, 140] + [152, 164, 168, 170, 150, 140, 136] * 6 + [134, 128, 122, 118]
WEEKS26 = [(datetime.date(2026, 5, 25) + datetime.timedelta(days=7 * i)) for i in range(26)]
WEEK_NAMES = [f"{d.day} {MON[d.month - 1]}" for d in WEEKS26]


def _run_days(month, days, upto=99):
    """Tue 8, Thu 10, Sat 6, Sun 18 km; the week from 12 to 18 October is empty."""
    out = []
    for d in range(1, days + 1):
        date = datetime.date(2026, month, d)
        km = {1: 8, 3: 10, 5: 6, 6: 18}.get(date.weekday(), 0)
        if month == 10 and 12 <= d <= 18:
            km = 0
        out.append(km if d <= upto else None)
    return out + [None] * (31 - days)


NOV1 = F("09:10", "Sunday, 1 November", "8°, fog, dry until the evening", "Today: rest day", "Next: 10 km easy on Monday", "Week 38 / 40 km", 70)

SPECS = [
    (1, "sparkline", {"question": "How is my resting heart rate doing?", "frame": RUN("07:05", 74),
        "header": {"label": "30 DAYS, ONE LINE EACH", "title": "Resting heart rate is drifting down"},
        "content": {"rows": [
            {"element": "sparkline", "parts": [{"text": "Resting heart rate", "bold": True},
                {"values": [52, 52, 51, 52, 51, 51, 50, 51, 50, 50, 49, 50, 49, 49, 48, 49, 48, 48]}, "48 bpm, 4 lower than a month ago"]},
            {"element": "sparkline", "parts": [{"text": "Sleep", "bold": True},
                {"values": [6.8, 7.0, 6.7, 6.9, 7.1, 6.8, 6.9, 7.0, 6.7, 6.9, 6.8, 7.0, 6.9, 6.8, 6.9, 7.0, 6.8, 6.8]}, "6:50 h a night, steady"]},
            {"element": "sparkline", "parts": [{"text": "Easy pace", "bold": True},
                {"values": [357, 356, 357, 355, 354, 355, 353, 352, 353, 351, 350, 351, 350, 349, 349, 348, 349, 348]}, "5:48 /km, 9 s quicker"]}]},
        "sentence": "Fitter on the same sleep: lower pulse, quicker easy runs."}),

    (2, "dual_axis_line", {"question": "Does my sleep follow my training?", "frame": RUN("20:30", 44),
        "header": {"label": "LOAD AND SLEEP, 14 DAYS", "title": "Sleep drops on your four hardest days"},
        "content": {"element": "dual_axis_line", "x": DAYS14,
            "left": {"name": "Training load (left)", "values": [40, 120, 30, 0, 135, 45, 60, 0, 110, 35, 50, 140, 30, 0], "marks": [0, 75, 150]},
            "right": {"name": "Sleep that night (right)", "values": [7.4, 6.2, 7.3, 7.6, 6.0, 7.1, 7.2, 7.7, 6.3, 7.2, 7.3, 5.9, 7.0, 7.5],
                      "marks": [5, 6.5, 8], "format": "{:.1f}", "unit": "h"}},
        "sentence": "After a load above 100 you slept about 6:05, otherwise 7:20."}),

    (3, "range_line", {"question": "How much did my heart rate vary each day?", "frame": RUN("21:10", 40),
        "header": {"label": "HEART RATE, 14 DAYS", "title": "Wide swings on run days, calm otherwise"},
        "content": {"element": "range_line", "x": DAYS14, "name": "daily average", "range_name": "lowest to highest",
            "low": [45, 44, 46, 44, 45, 44, 43, 45, 46, 44, 45, 44, 46, 44],
            "high": [112, 168, 118, 158, 108, 174, 121, 115, 166, 110, 156, 119, 172, 114],
            "values": [60, 67, 61, 65, 59, 70, 62, 60, 66, 59, 64, 61, 69, 60],
            "y": {"min": 30, "max": 180, "marks": [30, 80, 130, 180], "unit": "bpm"}},
        "sentence": "Run days reach 156 to 174, rest days stay below 122."}),

    (4, "rolling_average", {"question": "Is my sleep really getting worse?", "frame": RUN("07:20", 51),
        "header": {"label": "SLEEP, 28 NIGHTS", "title": "Yes: the 7-day average fell by 39 minutes"},
        "content": {"element": "rolling_average", "window": 7, "name": "each night",
            "values": [7.4, 7.1, 7.6, 7.2, 7.5, 6.9, 7.4, 7.3, 7.0, 7.5, 7.2, 6.8, 7.4, 7.1,
                       7.0, 6.7, 7.2, 6.9, 7.1, 6.5, 6.9, 6.8, 6.4, 6.9, 6.6, 6.3, 7.0, 6.5],
            "x": [f"{d} {m}" for m, days in (("Oct", range(24, 32)), ("Nov", range(1, 21))) for d in days], "x_show": [0, 8, 17, 27],
            "y": {"min": 6, "max": 8, "marks": [6, 7, 8], "format": "h:mm", "unit": "h"}},
        "sentence": "From 7:18 to 6:39 in three weeks; single nights hide it."}),

    (5, "step_line", {"question": "When did my VO2max change?", "frame": RUN("19:05"),
        "header": {"label": "VO2MAX 2026", "title": "Three steps up: April, July and October"},
        "content": {"element": "step_line", "x": MON[:11], "values": [49, 49, 49, 50, 50, 50, 51, 51, 51, 52, 52],
                    "y": {"min": 48, "max": 53, "marks": [48, 50, 52]}},
        "sentence": "Each step followed a block of interval training."}),

    (6, "slope_chart", {"question": "What changed between spring and now?", "frame": RUN("18:20"),
        "header": {"label": "APRIL AGAINST NOVEMBER", "title": "Three of four measures improved"},
        "content": {"element": "slope_chart", "from": "April", "to": "November", "rows": [
            {"name": "Resting heart rate", "from": 52, "to": 48, "unit": "bpm", "better": "down"},
            {"name": "VO2max", "from": 49, "to": 52},
            {"name": "Easy pace", "from": 365, "to": 348, "format": "m:ss", "unit": "/km", "better": "down"},
            {"name": "Sleep", "from": 7.33, "to": 6.92, "format": "h:mm", "unit": "h"}]},
        "sentence": "Only sleep went the wrong way: 25 minutes less per night."}),

    (7, "bump_chart", {"question": "Which sport took most of my time each month?", "frame": TRI("20:40"),
        "header": {"label": "RANK BY HOURS, MARCH TO AUGUST", "title": "Running took over from cycling in May"},
        "content": {"element": "bump_chart", "x": MON[2:8], "series": [
            {"name": "Run", "ranks": [2, 2, 1, 1, 1, 1], "highlight": True},
            {"name": "Bike", "ranks": [1, 1, 2, 2, 3, 3]},
            {"name": "Swim", "ranks": [3, 3, 3, 4, 4, 4]},
            {"name": "Strength", "ranks": [4, 4, 4, 3, 2, 2]}]},
        "sentence": "Strength climbed from last to second place, swimming is now last."}),

    (8, "stream", {"question": "How did my sport mix shift over the year?", "frame": TRI("21:05"),
        "header": {"label": "HOURS PER MONTH, LAST 12 MONTHS", "title": "Bike in summer, swim in winter, run always"},
        "content": {"element": "stream", "unit": "h", "x": MON[8:] + MON[:8], "layers": [
            {"name": "Swim", "pattern": "hatched", "values": [5, 7, 8, 9, 8, 8, 6, 4, 3, 2, 2, 3]},
            {"name": "Run", "pattern": "white", "values": [15, 17, 16, 14, 10, 11, 12, 12, 11, 10, 10, 12]},
            {"name": "Bike", "pattern": "black", "values": [14, 8, 4, 3, 3, 4, 8, 14, 20, 24, 26, 22]}]},
        "sentence": "Biggest month: July with 38 hours. Smallest: January with 21."}),

    (9, "stacked_area", {"question": "How has my intensity mix developed?", "frame": RUN("19:50"),
        "header": {"label": "SHARE OF TRAINING TIME BY INTENSITY", "title": "Easy share grew from 62 to 80 %"},
        "content": {"element": "stacked_area", "x": MON[1:11], "layers": [
            {"name": "easy", "pattern": "white", "values": [62, 63, 66, 68, 71, 73, 76, 78, 79, 80]},
            {"name": "moderate", "pattern": "gray", "values": [28, 27, 24, 22, 19, 17, 14, 12, 11, 10]},
            {"name": "hard", "pattern": "black", "values": [10, 10, 10, 10, 10, 10, 10, 10, 10, 10]}]},
        "sentence": "The middle zone shrank, the hard tenth stayed: the right mix."}),

    (10, "candle_days", {"question": "What did my heart do this week?", "frame": F("21:20", "Sunday, 22 November", "4°, clear, light frost tonight", "Today: rest day", "Next: 8 km easy on Tuesday", "Week 27 / 25 km", 58),
        "header": {"label": "HEART RATE THIS WEEK", "title": "Two hard days: Tuesday and Saturday"},
        "content": {"element": "candle_days", "y": {"min": 40, "max": 190, "marks": [40, 90, 140, 190], "unit": "bpm"}, "days": [
            {"name": "Mon", "low": 44, "rest": 48, "avg": 62, "high": 151}, {"name": "Tue", "low": 45, "rest": 49, "avg": 66, "high": 172, "highlight": True},
            {"name": "Wed", "low": 44, "rest": 48, "avg": 60, "high": 118}, {"name": "Thu", "low": 46, "rest": 50, "avg": 64, "high": 158},
            {"name": "Fri", "low": 44, "rest": 47, "avg": 59, "high": 112}, {"name": "Sat", "low": 45, "rest": 49, "avg": 70, "high": 176, "highlight": True},
            {"name": "Sun", "low": 43, "rest": 47, "avg": 61, "high": 124}]},
        "sentence": "Resting heart rate stayed between 47 and 50 all week."}),

    (11, "horizon", {"question": "Show me my stress for the whole year.", "frame": RUN("20:05"),
        "header": {"label": "1 JANUARY TO 20 NOVEMBER, ONE COLUMN PER DAY", "title": "Stress peaked in mid-March and mid-September"},
        "content": {"element": "horizon", "x": MONTH_START, "band_names": ["up to 33", "up to 66", "up to 100"],
                    "rows": [{"name": "Stress", "values": STRESS, "max": 100}, {"name": "Load", "values": LOAD, "max": 100}]},
        "sentence": "Both peaks fell in weeks with little training: not from sport."}),

    (12, "cumulative_race", {"question": "Am I ahead of last year?", "frame": NOV1,
        "header": {"label": "RUNNING KILOMETRES, RUNNING TOTAL", "title": "375 km ahead of last year"},
        "content": {"element": "cumulative_race", "x": MON, "unit": "km",
            "this": {"name": "2026", "values": [120, 130, 150, 160, 170, 150, 160, 175, 180, 170]},
            "last": {"name": "2025", "values": [80, 90, 110, 120, 130, 140, 120, 130, 140, 130, 120, 100]},
            "y": {"min": 0, "max": 2000, "marks": [0, 1000, 2000], "format": "{:,.0f}", "unit": "km"}},
        "sentence": "1,565 km by the end of October, on course for about 1,880."}),

    (13, "year_overlay", {"question": "Is this my best spring?", "frame": BIKE("08:40", 71),
        "header": {"label": "HOURS ON THE BIKE PER MONTH", "title": "Yes: every month beats both earlier years"},
        "content": {"element": "year_overlay", "x": MON, "series": [
            {"name": "2024", "values": [14, 16, 22, 28, 34, 40, 42, 38, 30, 22, 16, 12]},
            {"name": "2025", "values": [16, 18, 26, 32, 38, 44, 46, 40, 34, 24, 18, 14]},
            {"name": "2026", "values": [20, 23, 31, 37, 43] + [None] * 7}],
            "y": {"min": 0, "max": 50, "marks": [0, 25, 50], "unit": "h"}},
        "sentence": "January to May add up to 154 hours, 24 more than last year."}),

    (14, "before_after_line", {"question": "Did the new bedtime help?", "frame": RUN("07:00", 77),
        "header": {"label": "SLEEP, 14 NIGHTS BEFORE AND AFTER", "title": "Yes: 42 minutes more sleep per night"},
        "content": {"element": "before_after_line", "cut": 14, "cut_text": "lights out at 22:30",
            "values": [6.2, 6.5, 6.1, 6.6, 6.3, 6.0, 6.8, 6.4, 6.2, 6.5, 6.1, 6.3, 6.7, 6.2,
                       6.9, 7.1, 7.0, 7.2, 6.8, 7.0, 7.3, 7.0, 7.1, 6.9, 7.2, 7.1, 7.0, 7.1],
            "x": [f"{d} {m}" for m, days in (("Oct", range(24, 32)), ("Nov", range(1, 21))) for d in days], "x_show": [0, 13, 27],
            "y": {"min": 5.5, "max": 8.5, "marks": [5.5, 7, 8.5], "format": "h:mm", "unit": "h"}},
        "sentence": "Every night since has been longer than your old average."}),

    (15, "anomaly_line", {"question": "Were there any odd days?", "frame": RUN("07:30"),
        "header": {"label": "RESTING HEART RATE, 30 DAYS", "title": "Two odd days in thirty"},
        "content": {"element": "anomaly_line", "sigma": 2,
            "values": [48, 49, 48, 47, 48, 49, 48, 48, 55, 49, 48, 47, 48, 49, 48, 48, 47, 48, 49, 48, 47, 48, 54, 49, 48, 48, 47, 48, 49, 48],
            "x": [f"{d} {m}" for m, days in (("Oct", range(22, 32)), ("Nov", range(1, 21))) for d in days], "x_show": [0, 10, 20, 29],
            "y": {"min": 44, "max": 58, "marks": [44, 51, 58], "unit": "bpm"}},
        "sentence": "Both followed a late evening; all other days were 47 to 49."}),

    (16, "trend_arrow_row", {"question": "What is going up and what down?", "frame": RUN("19:15"),
        "header": {"label": "LAST FOUR WEEKS", "title": "Volume up, sleep down, the rest steady"},
        "content": {"element": "trend_arrow_row", "items": [
            {"name": "Weekly km", "slope": 0.8, "value": "42", "sub": "+9 km"},
            {"name": "VO2max", "slope": 0.25, "value": "52", "sub": "+1"},
            {"name": "Weight", "slope": 0, "value": "73.0 kg", "sub": "unchanged"},
            {"name": "Resting HR", "slope": -0.2, "value": "48", "sub": "−1 bpm"},
            {"name": "Sleep", "slope": -0.7, "value": "6:39 h", "sub": "−39 min"}]},
        "sentence": "More kilometres on less sleep rarely goes well for long."}),

    (17, "week_shape", {"question": "What does my typical week look like?", "frame": RUN("20:10"),
        "header": {"label": "MINUTES OF TRAINING PER WEEKDAY, 12 WEEKS", "title": "Sunday carries almost a third of the week"},
        "content": {"element": "week_shape", "values": [10, 55, 40, 60, 15, 45, 95],
                    "low": [0, 40, 0, 45, 0, 30, 70], "high": [30, 70, 60, 75, 40, 60, 130],
                    "y": {"min": 0, "max": 150, "marks": [0, 50, 100, 150], "unit": "min"}},
        "sentence": "Monday and Friday are rest days. A normal week: 320 minutes."}),

    (18, "day_shape", {"question": "When in the day is my energy lowest?", "frame": RUN("12:30", 66),
        "header": {"label": "ENERGY BY HOUR, AVERAGE OF 30 DAYS", "title": "Lowest at 22:00, just before bed"},
        "content": {"element": "day_shape", "name": "average day",
            "values": [30, 38, 46, 54, 62, 70, 78, 84, 82, 78, 74, 70, 66, 58, 52, 48, 45, 42, 36, 31, 28, 26, 24, 26],
            "low": [22, 30, 38, 45, 53, 60, 68, 74, 72, 67, 62, 58, 54, 45, 39, 35, 32, 29, 24, 20, 17, 15, 14, 17],
            "high": [38, 46, 55, 63, 71, 80, 88, 94, 92, 89, 86, 82, 78, 71, 65, 61, 58, 55, 48, 42, 39, 37, 34, 34],
            "y": {"min": 0, "max": 100, "marks": [0, 50, 100]}},
        "sentence": "The steepest drop comes right after lunch, from 13:00 to 15:00."}),

    (19, "lag_pair", {"question": "Do I sleep worse the night after intervals?", "frame": RUN("07:15", 49),
        "header": {"label": "EACH DAY'S LOAD ABOVE THE NIGHT THAT FOLLOWED", "title": "Yes: about 75 minutes less after intervals"},
        "content": {"element": "lag_pair", "lag": 1, "highlight": [1, 4, 7], "x": WD + WD[:3],
            "first": {"name": "Load", "values": [30, 125, 40, 0, 130, 35, 45, 140, 30, 50]},
            "second": {"name": "Sleep after", "format": "h:mm", "values": [7.3, 7.2, 6.1, 7.4, 7.5, 6.0, 7.2, 7.3, 5.9, 7.1]}},
        "sentence": "Three interval days, three short nights: 6:00 against 7:17."}),

    (20, "plateau_marker", {"question": "Since when have I stopped improving?", "frame": RUN("19:30"),
        "header": {"label": "PACE AT 150 BPM, 20 WEEKS", "title": "No progress for nine weeks"},
        "content": {"element": "plateau_marker", "tolerance": 1.5, "min_len": 5,
            "values": [335, 333, 330, 328, 325, 323, 320, 318, 316, 314, 312, 311, 311, 310, 311, 310, 311, 310, 311, 310],
            "x": [f"wk {w}" for w in range(28, 48)], "x_show": [0, 5, 11, 19],
            "y": {"min": 305, "max": 340, "marks": [310, 325, 340], "format": "m:ss", "unit": "/km", "reversed": False}},
        "sentence": "You gained 24 s per km until week 39, then it stopped at 5:10."}),

    (21, "best_stretch", {"question": "When was I in my best shape?", "frame": RUN("20:25"),
        "header": {"label": "FITNESS, 26 WEEKS", "title": "Your best four weeks began on 31 August"},
        "content": {"element": "best_stretch", "window": 4, "text": "best 4 weeks, average", "x": WEEK_NAMES, "x_show": [0, 6, 14, 20, 25],
            "values": [41, 42, 44, 45, 46, 48, 47, 49, 51, 52, 54, 55, 56, 57, 59, 60, 59, 58, 56, 55, 53, 54, 52, 53, 52, 53],
            "y": {"min": 35, "max": 65, "marks": [35, 50, 65]}},
        "sentence": "That was the block before the half marathon. Today you are at 53."}),

    (22, "min_max_labels", {"question": "What were the extremes?", "frame": RUN("18:45"),
        "header": {"label": "RUNNING KILOMETRES PER WEEK, 26 WEEKS", "title": "From 20 km in July to 62 km in September"},
        "content": {"element": "min_max_labels", "unit": "km", "x": WEEK_NAMES, "x_show": [0, 5, 10, 15, 20, 25],
            "values": [34, 36, 38, 40, 37, 41, 32, 24, 20, 28, 34, 40, 44, 48, 52, 56, 62, 50, 30, 36, 40, 42, 38, 41, 44, 42],
            "y": {"min": 0, "max": 70, "marks": [0, 35, 70], "unit": "km"}},
        "sentence": "Low: your holiday week. Peak: three weeks before the race."}),

    (23, "projection_cone", {"question": "Where will I be in six weeks?", "frame": RUN("19:00"),
        "header": {"label": "FITNESS, 12 WEEKS AND THE NEXT 6", "title": "About 58 in six weeks, between 54 and 62"},
        "content": {"element": "projection_cone", "ahead": 6, "fit": 6, "spread": 1.6,
            "values": [41, 42, 42.5, 44, 44.5, 46, 46.5, 48, 49, 49.5, 51, 52],
            "x": [f"−{w}" for w in range(11, 0, -1)] + ["0"] + [f"+{w}" for w in range(1, 7)], "x_show": [0, 5, 11, 14, 17],
            "y": {"min": 40, "max": 64, "marks": [40, 52, 64]}},
        "sentence": "Assuming you keep adding about one point a week, as lately."}),

    (24, "target_line", {"question": "How far am I from my goal?", "frame": RUN("07:25"),
        "header": {"label": "WEIGHT, 12 WEEKS", "title": "2.4 kg above the goal, and closing"},
        "content": {"element": "target_line", "gap_text": "kg to go", "target": {"value": 72.0, "text": "goal 72.0 kg"},
            "values": [76.8, 76.5, 76.4, 76.0, 75.9, 75.6, 75.3, 75.2, 74.9, 74.8, 74.5, 74.4],
            "x": [f"wk {w}" for w in range(36, 48)], "x_show": [0, 4, 8, 11],
            "y": {"min": 71, "max": 78, "marks": [72, 75, 78], "unit": "kg"}},
        "sentence": "At 0.2 kg per week you reach 72 kg in about twelve weeks."}),

    (25, "seasonal_ribbon", {"question": "Is this normal for November?", "frame": RUN("07:10"),
        "header": {"label": "RESTING HEART RATE IN NOVEMBER", "title": "Normal: at the low edge of your Novembers"},
        "content": {"element": "seasonal_ribbon", "name": "2026", "range_name": "November 2023 to 2025",
            "low": [48, 48, 49, 48, 48, 49, 49, 48, 48, 49, 49, 49, 48, 49, 49, 50, 49, 49, 50, 50, 49, 50, 50, 50, 51, 50, 50, 51, 51, 51],
            "high": [52, 53, 53, 52, 53, 54, 53, 53, 54, 54, 53, 54, 54, 55, 54, 54, 55, 55, 54, 55, 55, 56, 55, 55, 56, 56, 55, 56, 56, 56],
            "values": [49, 49, 50, 49, 48, 49, 50, 49, 49, 50, 49, 50, 49, 49, 50, 50, 49, 50, 51, 50],
            "x": [str(d) for d in range(1, 31)], "x_show": [0, 9, 19, 29],
            "y": {"min": 44, "max": 58, "marks": [44, 51, 58], "unit": "bpm"}},
        "sentence": "It usually creeps up two beats by December; yours barely moved."}),

    (26, "dot_strip_time", {"question": "How regular was I?", "frame": RUN("19:20"),
        "header": {"label": "ONE DOT PER RUN, SIZE BY DISTANCE", "title": "Four runs a week, one week missed"},
        "content": {"element": "dot_strip_time", "unit": "km", "legend": [6, 18], "x_marks": [1, 5, 10, 15, 20, 25, 30],
                    "rows": [{"name": "Sep", "values": _run_days(9, 30)}, {"name": "Oct", "values": _run_days(10, 31)},
                             {"name": "Nov", "values": _run_days(11, 30, 20)}]},
        "sentence": "The only gap is 12 to 18 October, the week of your cold."}),

    (27, "difference_bars", {"question": "Which weeks went up, which down?", "frame": RUN("18:30"),
        "header": {"label": "KM PER WEEK, CHANGE AGAINST THE WEEK BEFORE", "title": "Six weeks up, two down"},
        "content": {"element": "difference_bars", "values": [30, 34, 38, 36, 42, 45, 33, 40, 46],
                    "x": [f"wk {w}" for w in range(39, 48)]},
        "sentence": "The drop of 12 km in week 45 was planned: a recovery week."}),

    (28, "threshold_crossings", {"question": "How often did I go above zone 4?", "frame": RUN("19:45", 35),
        "header": {"label": "HEART RATE, TODAY'S INTERVALS", "title": "Six times above 160, once per interval"},
        "content": {"element": "threshold_crossings", "threshold": {"value": 160, "text": "above 160 bpm"}, "values": HR_RUN,
                    "x": [f"{i // 2} min" for i in range(len(HR_RUN))], "x_show": [0, 20, 40, 51],
                    "y": {"min": 110, "max": 180, "marks": [110, 145, 180], "unit": "bpm"}},
        "sentence": "You came back down to 136 before each next one: well paced."}),

    (29, "dumbbell", {"question": "What improved since January?", "frame": RUN("20:00"),
        "header": {"label": "BEST PACE PER DISTANCE", "title": "Faster at every distance since January"},
        "content": {"element": "dumbbell", "names": ["January", "now"],
            "axis": {"min": 225, "max": 395, "marks": [240, 270, 300, 330, 360, 390], "format": "m:ss", "unit": "/km"},
            "rows": [{"name": "1 km", "then": 250, "now": 238}, {"name": "5 km", "then": 292, "now": 278},
                     {"name": "10 km", "then": 315, "now": 298}, {"name": "Half marathon", "then": 340, "now": 324},
                     {"name": "Easy run", "then": 380, "now": 355}]},
        "sentence": "The biggest gain is in the easy run: 25 s per km."}),

    (30, "paired_bars", {"question": "This week against last week?", "frame": F("20:45", "Sunday, 23 August", "22°, clear, calm", "Today: rest day", "Next: swim 2.5 km on Tuesday", "Week 10.5 / 11 h", 52),
        "header": {"label": "HOURS PER SPORT", "title": "More riding, a little less running"},
        "content": {"element": "paired_bars", "x": ["Run", "Bike", "Swim", "Strength"],
            "a": {"name": "last week", "values": [4.2, 3.0, 1.5, 1.0]}, "b": {"name": "this week", "values": [3.5, 5.0, 1.5, 0.5]},
            "y": {"min": 0, "max": 6, "marks": [0, 3, 6], "format": "{:.1f}", "unit": "h"}},
        "sentence": "In total 10.5 hours against 9.7 last week."}),
]
