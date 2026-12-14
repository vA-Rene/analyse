"""Kit ideas 91 to 120: single values (91-112) and sleep (113-120)."""
import math

import render as R
from _common import RUN, BIKE, TRI, F  # noqa: F401

fmt = R.fmt


def _tri(c, cx, cy, s, up=True):
    k = -1 if up else 1
    c.d.polygon([(cx, cy + k * s), (cx - s, cy - k * s * 0.7), (cx + s, cy - k * s * 0.7)], fill=0)


def _big(c, x, cy, value, unit=None, anchor="l", fill=0):
    """Bold 56 value with a small unit, digits centred on cy. Returns (left, right)."""
    vw = c.tw(value, 56, True)
    uw = c.tw(" " + unit, 24) if unit else 0
    x -= (vw + uw) / 2 if anchor == "m" else (vw + uw) if anchor == "r" else 0
    c.text(x, cy - 40, value, 56, True, fill=fill)
    if unit:
        c.text(x + vw, cy - 7, " " + unit, 24, fill=fill)
    return x, x + vw + uw


def _signed(v, f=None):
    return ("+" if v > 0 else "−" if v < 0 else "") + fmt(abs(v), f)


# ---------------------------------------------------------------- single values

def el_big_number_trend(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    sub, ch, unit = node.get("sub"), node.get("change", ""), node.get("unit", "")
    cx, cy = (x0 + x1) / 2, (y0 + y1 - (24 if sub else 0)) / 2
    vw = c.tw(node["value"], 56, True)
    uw = c.tw(" " + unit, 24) if unit else 0
    x = cx - (vw + uw + 46 + c.tw(ch, 24, True)) / 2
    _big(c, x, cy, node["value"], unit or None)
    sx, ay = x + vw + uw + 18, cy
    d = node.get("direction", "flat")
    if d == "flat":
        c.d.rectangle((sx, ay - 2, sx + 20, ay + 2), fill=0)
    else:
        up = d == "up"
        c.d.rectangle((sx + 8, ay - (2 if up else 12), sx + 12, ay + (12 if up else 2)), fill=0)
        _tri(c, sx + 10, ay + (-5 if up else 5), 10, up)
    c.text(sx + 28, cy - 17, ch, 24, True)
    if sub:
        c.text(cx, y1 - 24, sub, 18, anchor="m", maxw=x1 - x0, lo=x0)


def el_number_with_spark(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    _big(c, (x0 + x1) / 2, y0 + 32, node["value"], node.get("unit"), anchor="m")
    labels = node.get("labels")
    vals = node["values"]
    sy0, sy1 = y0 + 74, y1 - (28 if labels else 8)
    lo, hi = min(vals), max(vals)
    pts = [(x0 + 8 + (x1 - x0 - 20) * i / (len(vals) - 1), sy1 - (sy1 - sy0) * (v - lo) / ((hi - lo) or 1)) for i, v in enumerate(vals)]
    c.d.line(pts, fill=0, width=3, joint="curve")
    c.d.ellipse((pts[-1][0] - 6, pts[-1][1] - 6, pts[-1][0] + 6, pts[-1][1] + 6), fill=0)
    c.d.ellipse((pts[0][0] - 4, pts[0][1] - 4, pts[0][0] + 4, pts[0][1] + 4), fill=255, outline=0, width=2)
    if labels:
        c.text(x0, y1 - 24, labels[0], 18)
        c.text(x1, y1 - 24, labels[1], 18, anchor="r")


def el_thermometer(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vmin, vmax, unit = node["min"], node["max"], node.get("unit", "°")
    marks, pts = node.get("marks", [vmin, vmax]), node.get("points", [])
    name = lambda m: str(m).replace("-", "−") + unit
    lw = max(c.tw(name(m)) for m in marks)
    rw = max([c.tw(p["text"], 24, True) for p in pts] + [0])
    tx = (x0 + x1) / 2 - (lw + 62 + rw) / 2 + lw + 30
    rb = 16
    cb, top = y1 - rb - 2, y0 + 4
    fy = lambda v: cb - rb - 8 - (cb - rb - 8 - top - 12) * (v - vmin) / (vmax - vmin)
    c.d.rounded_rectangle((tx - 10, top, tx + 10, cb), radius=10, outline=0, width=2, fill=255)
    c.d.ellipse((tx - rb, cb - rb, tx + rb, cb + rb), fill=0)
    c.d.rectangle((tx - 5, fy(node["value"]), tx + 5, cb), fill=0)
    for m in marks:
        c.d.line((tx - 18, fy(m), tx - 11, fy(m)), fill=0, width=2)
        c.text(tx - 22, fy(m) - 13, name(m), 18, anchor="r")
    for p in pts:
        y = fy(p["value"])
        c.d.line((tx + 11, y, tx + 26, y), fill=0, width=2)
        c.text(tx + 32, y - 17, p["text"], 24, bool(p.get("bold")))


def el_level_bar(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rs, vmin, v = node["ranges"], node.get("min", 0), node["value"]
    vmax = rs[-1]["to"]
    fx = lambda t: x0 + 4 + (x1 - x0 - 8) * (t - vmin) / (vmax - vmin)
    size = 24 if y1 - y0 >= 170 else 18
    by0 = (y0 + y1) / 2 - 6
    by1 = by0 + 34
    prev, found = vmin, False
    for i, r in enumerate(rs):
        b = (fx(prev), by0, fx(r["to"]), by1)
        c.fill(b, r.get("pattern", ("white", "light", "gray", "black")[i % 4]))
        c.d.rectangle([round(k) for k in b], outline=0, width=2)
        act = not found and v <= r["to"]
        found = found or act
        c.text((b[0] + b[2]) / 2, by1 + 24, r["name"], size, act, anchor="m")
        c.text(b[0], by1 + 2, fmt(prev), 18, anchor="m", lo=x0)
        prev = r["to"]
    c.text(fx(vmax), by1 + 2, fmt(vmax), 18, anchor="r")
    x = fx(v)
    c.d.polygon([(x - 10, by0 - 16), (x + 10, by0 - 16), (x, by0 - 2)], fill=0)
    c.d.rectangle((x - 2, by0, x + 2, by1), fill=0)
    c.text(x, by0 - 56, node.get("text", fmt(v)), 32, True, anchor="m", lo=x0, hi=x1)


def el_traffic_light(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    opts, act = node["options"], node["active"]
    cell = (y1 - y0) / len(opts)
    r = min(cell / 2 - 5, 30)
    hw = 2 * r + 22
    c.d.rounded_rectangle((x0, y0, x0 + hw, y1), radius=16, outline=0, width=3)
    nw = max(c.tw(o["name"], 24, True) for o in opts) + 16
    for i, o in enumerate(opts):
        cx, cy = x0 + hw / 2, y0 + cell * (i + 0.5)
        c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=0 if i == act else 255, outline=0, width=2)
        tx = x0 + hw + 34
        if i == act:
            c.d.polygon([(tx - 26, cy), (tx - 12, cy - 9), (tx - 12, cy + 9)], fill=0)
        c.text(tx, cy - 17, o["name"], 24, i == act)
        if o.get("sub"):
            c.text(tx + nw, cy - 11, o["sub"], 18, i == act, maxw=x1 - tx - nw)


def el_dial_pair(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    ds = node["dials"]
    w = (x1 - x0) / len(ds)
    ang = lambda v: -90 + 180 * v
    for i, d in enumerate(ds):
        r = min(w / 2 - 14, y1 - y0 - 66)
        cx, cy = x0 + w * (i + 0.5), y0 + (y1 - y0 - 66 - r) / 2 + r + 2
        c.fill_poly(R.sector(cx, cy, r * 0.76, r, -90, ang(d["value"])), "gray")
        c.d.polygon([(round(a), round(b)) for a, b in R.sector(cx, cy, r * 0.76, r, -90, 90)], outline=0)
        for k in (0.25, 0.5, 0.75):
            a, b = R.pol(cx, cy, r * 0.76, ang(k)), R.pol(cx, cy, r, ang(k))
            c.d.line((a[0], a[1], b[0], b[1]), fill=0)
        tip = R.pol(cx, cy, r * 0.92, ang(d["value"]))
        c.d.line((cx, cy, tip[0], tip[1]), fill=0, width=5)
        c.d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=0)
        c.text(cx - r, cy + 4, d.get("low", ""), 18)
        c.text(cx + r, cy + 4, d.get("high", ""), 18, anchor="r")
        c.text(cx, cy + 6, d["center"], 32, True, anchor="m")
        c.text(cx, cy + 42, d["name"], 18, anchor="m")
        if i:
            c.vdots(x0 + w * i, y0 + 4, y1 - 4, 4)


def el_stopwatch(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    full, m = node.get("full", 60), node["minutes"]
    r = min(x1 - x0, y1 - y0 - 18) / 2 - 3
    cx, cy = (x0 + x1) / 2, y0 + 18 + r + 1
    c.d.rectangle((cx - 7, y0 + 4, cx + 7, cy - r), fill=0)
    c.d.rectangle((cx - 15, y0, cx + 15, y0 + 8), fill=0)
    a, b = R.pol(cx, cy, r, 40), R.pol(cx, cy, r + 11, 40)
    c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=9)
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255, outline=0, width=4)
    ang = 360 * (m % full) / full
    n = max(2, int(ang / 4))
    c.fill_poly([(cx, cy)] + [R.pol(cx, cy, r * 0.52, ang * i / n) for i in range(n + 1)], "gray")
    for k in range(12):
        a, b = R.pol(cx, cy, r - 5, k * 30), R.pol(cx, cy, r - (14 if k % 3 == 0 else 9), k * 30)
        c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=2)
    tip = R.pol(cx, cy, r * 0.78, ang)
    c.d.line((cx, cy, tip[0], tip[1]), fill=0, width=4)
    c.d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=0)
    for q in range(1, 5):
        p = R.pol(cx, cy, r - 27, 90 * q)
        c.label(p[0], p[1] - 13, fmt(full * q / 4))


def el_odometer(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    digs, dec, unit, sub = node["digits"], node.get("decimals", 0), node.get("unit"), node.get("sub")
    n = len(digs)
    uw = c.tw(unit, 24) + 14 if unit else 0
    hh = y1 - y0 - (26 if sub else 0)
    bw, bh = min(60, (x1 - x0 - uw - 10) / n), min(88, hh - 10)
    if bw < 40:
        c.warn.append("odometer: digits too narrow")
    bx, by = (x0 + x1) / 2 - (bw * n + uw) / 2, y0 + (hh - bh) / 2
    for i, ch in enumerate(digs):
        b = (round(bx + bw * i), round(by), round(bx + bw * (i + 1)), round(by + bh))
        inv = i >= n - dec
        c.d.rectangle(b, fill=0 if inv else 255, outline=0, width=2)
        c.text((b[0] + b[2]) / 2, by + bh / 2 - 40, ch, 56, True, anchor="m", fill=255 if inv else 0)
        if not inv:
            c.hdots(b[0] + 5, b[2] - 4, by + 8, 3)
            c.hdots(b[0] + 5, b[2] - 4, by + bh - 8, 3)
    c.d.rectangle((bx - 5, by - 5, bx + bw * n + 5, by + bh + 5), outline=0, width=3)
    if unit:
        c.text(bx + bw * n + 14, by + bh / 2 - 7, unit, 24)
    if sub:
        c.text((x0 + x1) / 2, y1 - 24, sub, 18, anchor="m", maxw=x1 - x0, lo=x0)


def el_fraction(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, b = str(node["top"]), str(node["bottom"])
    tt, bt = node.get("top_text", ""), node.get("bottom_text", "")
    fw = max(c.tw(a, 56, True), c.tw(b, 56, True)) + 28
    ww = max(c.tw(tt, 24), c.tw(bt, 24))
    x, cy = (x0 + x1) / 2 - (fw + (20 + ww if ww else 0)) / 2, (y0 + y1) / 2
    c.text(x + fw / 2, cy - 70, a, 56, True, anchor="m")
    c.d.rectangle((x, cy - 3, x + fw, cy + 2), fill=0)
    c.text(x + fw / 2, cy - 9, b, 56, True, anchor="m")
    c.text(x + fw + 20, cy - 47, tt, 24)
    c.text(x + fw + 20, cy + 14, bt, 24)


def el_progress_steps(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    n, cur, groups = node["steps"], node["current"], node.get("groups", [])
    band = (x1 - x0) / n
    r = min(18, band * 0.34)
    cy = (y0 + y1) / 2 - (14 if groups else 0) + (14 if node.get("text") else 0)
    fx = lambda i: x0 + band * (i - 0.5)
    c.d.line((fx(1), cy, fx(cur), cy), fill=0, width=5)
    c.hdash(fx(cur), fx(n), cy)
    for i in range(1, n + 1):
        k = r + 7 if i == cur else r
        c.d.ellipse((fx(i) - k, cy - k, fx(i) + k, cy + k), fill=0 if i < cur else 255, outline=0, width=4 if i == cur else 2)
        if i == cur:
            c.text(fx(i), cy - 17, str(i), 24, True, anchor="m")
        elif r >= 12:
            c.text(fx(i), cy - 13, str(i), 18, anchor="m", fill=255 if i < cur else 0)
    if node.get("text"):
        _tri(c, fx(cur), cy - r - 17, 7, up=False)
        c.text(fx(cur), cy - r - 50, node["text"], 18, True, anchor="m", lo=x0, hi=x1)
    start = 1
    for g in groups:
        xa, xb, yy = fx(start) - band * 0.4, fx(g["to"]) + band * 0.4, cy + r + 20
        c.d.line((xa, yy - 6, xa, yy, xb, yy, xb, yy - 6), fill=0, width=2)
        c.text((xa + xb) / 2, yy + 2, g["name"], 18, start <= cur <= g["to"], anchor="m")
        start = g["to"] + 1


def el_fuel_gauge(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    sub, lo, hi = node.get("sub"), node.get("low", "empty"), node.get("high", "full")
    cx, cy = (x0 + x1) / 2, y1 - (36 if sub else 12)
    side = max(c.tw(lo), c.tw(hi)) + 10
    r = min(cy - y0 - 4, ((x1 - x0) / 2 - side) / 0.707)
    ang = lambda v: -45 + 90 * v
    if node.get("reserve"):
        c.fill_poly(R.sector(cx, cy, r * 0.84, r, -45, ang(node["reserve"])), "black")
    c.d.polygon([(round(a), round(b)) for a, b in R.sector(cx, cy, r * 0.84, r, -45, 45)], outline=0)
    for k in range(5):
        a, b = R.pol(cx, cy, r * (0.7 if k % 2 == 0 else 0.76), ang(k / 4)), R.pol(cx, cy, r * 0.84, ang(k / 4))
        c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=2)
    for s, t, anc in ((-1, lo, "r"), (1, hi, "l")):
        e = R.pol(cx, cy, r * 0.84, 45 * s)
        c.d.line((cx, cy, e[0], e[1]), fill=0)
        c.text(cx + s * (r * 0.707 + 8), cy - r * 0.66 - 13, t, 18, anchor=anc)
    tip = R.pol(cx, cy, r * 0.8, ang(max(0, min(1, node["value"]))))
    c.d.line((cx, cy, tip[0], tip[1]), fill=0, width=6)
    c.d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=0)
    if sub:
        c.text(cx, y1 - 24, sub, 18, anchor="m", maxw=x1 - x0, lo=x0)


def el_stars(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    n, v, text, sub = node.get("of", 5), node["value"], node.get("text"), node.get("sub")
    below = (34 if text else 0) + (24 if sub else 0)
    r = min((x1 - x0) / n / 2 - 3, (y1 - y0 - below) / 2 - 2, 50)
    top = y0 + (y1 - y0 - below - 2 * r) / 2
    cy = top + r * 1.06
    for i in range(n):
        cx = (x0 + x1) / 2 + (i - (n - 1) / 2) * 2 * (r + 3)
        P = [R.pol(cx, cy, r if k % 2 == 0 else r * 0.42, 36 * k) for k in range(10)]
        c.d.polygon(P, fill=0 if i < v else 255)
        c.d.line(P + P[:2], fill=0, width=2, joint="curve")
    if text:
        c.text((x0 + x1) / 2, top + 2 * r + 4, text, 24, True, anchor="m")
    if sub:
        c.text((x0 + x1) / 2, top + 2 * r + (38 if text else 4), sub, 18, anchor="m", maxw=x1 - x0, lo=x0)


def el_grade_letter(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    r = min((y1 - y0) / 2 - 2, 76)
    cx, cy = x0 + r + 2, (y0 + y1) / 2
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=0)
    c.d.ellipse((cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7), outline=255, width=2)
    c.text(cx, cy - 42, node["grade"], 56, True, anchor="m", fill=255)
    tx = cx + r + 24
    lead = node.get("lead")
    for size in (24, 18):
        lines = c.wrap(node["reason"], size, x1 - tx)
        hh = len(lines) * R.LINE[size] + (34 if lead else 0)
        if hh <= y1 - y0:
            break
    else:
        c.warn.append("grade_letter: reason does not fit")
    y = cy - hh / 2
    if lead:
        c.text(tx, y, lead, 24, True, maxw=x1 - tx)
        y += 34
    for l in lines:
        c.text(tx, y, l, size)
        y += R.LINE[size]


def el_plus_minus(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v, sub = node["value"], node.get("sub")
    span = node.get("span", abs(v) * 1.3 or 1)
    cy, split = (y0 + y1) / 2, x0 + (x1 - x0) * 0.52
    _big(c, (x0 + split) / 2, cy - (12 if sub else 0), node.get("text", _signed(v)), node.get("unit"), anchor="m")
    if sub:
        c.text((x0 + split) / 2, cy + 24, sub, 18, anchor="m", maxw=split - x0, lo=x0)
    half = (y1 - y0) / 2 - 26
    bx, bw = split + (x1 - split) * 0.62, min(70, (x1 - split) * 0.3)
    ytip = cy - half * max(-1, min(1, v / span))
    b = (bx - bw / 2, min(cy, ytip), bx + bw / 2, max(cy, ytip))
    c.fill(b, "black" if v > 0 else "hatched")
    c.d.rectangle([round(k) for k in b], outline=0, width=2)
    c.hdash(split + 4, x1, cy)
    if node.get("baseline"):
        c.label(split + 4, cy + 3 if v > 0 else cy - 25, node["baseline"], anchor="l")
    if node.get("value_text"):
        c.text(bx, ytip - 25 if v > 0 else ytip + 2, node["value_text"], 18, True, anchor="m")


def el_range_number(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, b, unit, sc = node["from"], node["to"], node.get("unit"), node.get("scale")
    cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) * (0.27 if sc else 0.5)
    aw = c.tw(a, 56, True)
    x = cx - (aw + c.tw(b, 56, True) + (c.tw(" " + unit, 24) if unit else 0) + 50) / 2
    c.text(x, cy - 40, a, 56, True)
    c.d.rectangle((x + aw + 13, cy - 3, x + aw + 37, cy + 2), fill=0)
    _big(c, x + aw + 50, cy, b, unit)
    if not sc:
        return
    fx = lambda v: x0 + 24 + (x1 - x0 - 48) * (v - sc["min"]) / (sc["max"] - sc["min"])
    ty = y1 - 36
    c.d.line((fx(sc["min"]), ty, fx(sc["max"]), ty), fill=0, width=2)
    for t in sc.get("marks", [sc["min"], sc["max"]]):
        c.d.line((fx(t), ty - 6, fx(t), ty + 6), fill=0, width=2)
        c.text(fx(t), ty + 10, fmt(t, sc.get("format")), 18, anchor="m")
    c.d.rectangle((fx(sc["from"]), ty - 9, fx(sc["to"]), ty + 9), fill=0)
    for p in sc.get("points", []):
        _tri(c, fx(p["value"]), ty - 14, 7, up=False)
        c.label(fx(p["value"]), ty - 46, p["text"], lo=x0, hi=x1)
    for t, xx, anc in ((sc.get("low"), x0, "l"), (sc.get("high"), x1, "r")):
        if t:
            c.text(xx, ty - 34, t, 18, anchor=anc)


def el_tally(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    n, sub, text = node["count"], node.get("sub"), node.get("text")
    groups = math.ceil(n / 5)
    tw = c.tw(text, 56, True) + 34 if text else 0
    hh = y1 - y0 - (26 if sub else 0)
    for sh in (96, 80, 64, 48, 36, 28):
        sp = sh * 0.2
        gw = sp * 4 + sh * 0.4
        per = max(1, min(groups, int((x1 - x0 - tw + sh * 0.4) / gw)))
        rows = math.ceil(groups / per)
        if rows * (sh + 16) - 16 <= hh:
            break
    else:
        c.warn.append("tally: too many marks")
    xs = (x0 + x1) / 2 - (per * gw - sh * 0.4 + tw) / 2
    ys = y0 + (hh - rows * (sh + 16) + 16) / 2
    lw = max(3, round(sh / 16))
    for k in range(n):
        g, j = divmod(k, 5)
        gx, gy = xs + (g % per) * gw, ys + (g // per) * (sh + 16)
        if j < 4:
            c.d.line((gx + sp * (j + 0.5) + 2, gy, gx + sp * (j + 0.5) - 2, gy + sh), fill=0, width=lw)
        else:
            c.d.line((gx - sp * 0.3, gy + sh * 0.78, gx + sp * 4.3, gy + sh * 0.22), fill=0, width=lw)
    if text:
        c.text(xs + per * gw - sh * 0.4 + 34, y0 + hh / 2 - 40, text, 56, True)
    if sub:
        c.text((x0 + x1) / 2, y1 - 24, sub, 18, anchor="m", maxw=x1 - x0, lo=x0)


def el_hourglass(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    f = max(0.0, min(1.0, node["left"]))
    hh = (y1 - y0 - 16) / 2
    gw = min(hh * 0.8, (x1 - x0) * 0.2)
    cx, cy = x0 + gw + 12, (y0 + y1) / 2
    top, bot = cy - hh, cy + hh
    k, q = math.sqrt(f), 1 - math.sqrt(f)          # sand heights so that the areas match the shares
    if f > 0:
        c.fill_poly([(cx, cy), (cx - gw * k, cy - hh * k), (cx + gw * k, cy - hh * k)], "gray")
        c.d.line((cx - gw * k, cy - hh * k, cx + gw * k, cy - hh * k), fill=0)
    if f < 1:
        c.fill_poly([(cx - gw, bot), (cx + gw, bot), (cx + gw * (1 - q), bot - hh * q), (cx - gw * (1 - q), bot - hh * q)], "black")
    if 0 < f < 1:
        c.vdots(cx, cy, bot - hh * q, 3)
    c.d.line([(cx - gw, top), (cx + gw, top), (cx + 3, cy), (cx + gw, bot), (cx - gw, bot), (cx - 3, cy), (cx - gw, top)], fill=0, width=2)
    for y in (top - 6, bot):
        c.d.rectangle((cx - gw - 8, y, cx + gw + 8, y + 6), fill=0)
    tx = cx + gw + 30
    for s, part in ((-1, node.get("top")), (1, node.get("bottom"))):
        if part:
            y = cy + s * hh * 0.58
            c.d.line((cx + gw * 0.58 + 6, y, tx - 8, y), fill=0)
            c.text(tx, y - 28, part["text"], 24, True, maxw=x1 - tx)
            c.text(tx, y + 2, part.get("sub", ""), 18, maxw=x1 - tx)


def el_water_glass(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v, goal, unit = node["value"], node.get("goal"), node.get("unit", "l")
    vmax = node.get("max", max(v, goal or 0) * 1.1)
    top, bot = y0 + 6, y1 - 6
    hh = bot - top
    wt = min(hh * 0.42, (x1 - x0) * 0.22)
    wb, cx = wt * 0.7, x0 + wt + 10
    hw = lambda y: wb + (wt - wb) * (bot - y) / hh
    fy = lambda t: bot - 4 - (hh - 12) * t / vmax
    yl = fy(v)
    c.fill_poly([(cx - hw(yl), yl), (cx + hw(yl), yl), (cx + wb, bot), (cx - wb, bot)], "hlines")
    c.d.line((cx - hw(yl), yl, cx + hw(yl), yl), fill=0, width=3)
    for m in node.get("marks", []):
        c.d.line((cx + hw(fy(m)) - 14, fy(m), cx + hw(fy(m)), fy(m)), fill=0, width=2)
    c.d.line([(cx - wt, top), (cx - wb, bot), (cx + wb, bot), (cx + wt, top)], fill=0, width=5, joint="curve")
    tx = cx + wt + 18
    c.d.line((cx + hw(yl) + 6, yl, tx - 6, yl), fill=0, width=2)
    c.text(tx, yl - 17, node.get("text", fmt(v, "{:.1f}") + " " + unit), 24, True)
    if goal:
        c.hdash(cx - hw(fy(goal)) + 4, tx - 6, fy(goal))
        c.text(tx, fy(goal) - 13, node.get("goal_text", "goal " + fmt(goal, "{:.1f}") + " " + unit), 18)


def el_twin_number(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    cx, cy, word = (x0 + x1) / 2, (y0 + y1) / 2, node.get("word", "and")
    ww = c.tw(word, 24) / 2 + 20
    for s, mx in ((node["left"], (x0 + cx - ww) / 2), (node["right"], (cx + ww + x1) / 2)):
        if s.get("title"):
            c.text(mx, cy - 50, s["title"], 18, anchor="m")
        _big(c, mx, cy, s["value"], s.get("unit"), anchor="m")
        if s.get("sub"):
            c.text(mx, cy + 28, s["sub"], 18, anchor="m")
    c.text(cx, cy - 17, word, 24, anchor="m")
    c.vdots(cx, y0 + 6, cy - 24, 4)
    c.vdots(cx, cy + 26, y1 - 6, 4)


def el_number_in_words(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    words, sc, vt = node["words"], node.get("scale"), node.get("value_text")
    cx = (x0 + x1) / 2
    size = 56 if c.tw(words, 56, True) <= x1 - x0 else 32
    y = y0 + max(0, (y1 - y0 - R.LINE[size] - (28 if vt else 0) - (44 if sc else 0)) / 2)
    c.text(cx, y - (10 if size == 56 else 4), words, size, True, anchor="m", maxw=x1 - x0)
    y += R.LINE[size]
    if vt:
        c.text(cx, y, vt, 18, anchor="m", maxw=x1 - x0)
        y += 28
    if sc:
        cw = min((x1 - x0) / len(sc), 130)
        for i, name in enumerate(sc):
            b = (round(cx + cw * (i - len(sc) / 2)), round(y + 10), round(cx + cw * (i + 1 - len(sc) / 2)), round(y + 40))
            act = i == node.get("active")
            c.d.rectangle(b, fill=0 if act else 255, outline=0)
            c.text((b[0] + b[2]) / 2, y + 12, name, 18, act, anchor="m", fill=255 if act else 0)


def el_rank_badge(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    sub = node.get("sub")
    hh = y1 - y0 - (24 if sub else 0)
    r = min((x1 - x0) / 2 - 4, (hh - 30) / 2)
    cx, cy = (x0 + x1) / 2, y0 + r + 1
    for s in (-1, 1):
        P = [(cx + s * r * 0.12, cy + r * 0.6), (cx + s * r * 0.8, cy + r * 0.4), (cx + s * r * 0.98, cy + r + 26),
             (cx + s * r * 0.62, cy + r + 14), (cx + s * r * 0.36, cy + r + 28)]
        c.fill_poly(P, "hatched")
        c.d.line(P + [P[0]], fill=0, width=2)
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255, outline=0, width=4)
    c.d.ellipse((cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8), outline=0)
    c.text(cx, cy - 54, str(node["rank"]), 56, True, anchor="m")
    c.text(cx, cy + 10, f"of {node['of']}", 24, anchor="m")
    if sub:
        c.text(cx, y1 - 24, sub, 18, anchor="m", maxw=x1 - x0, lo=x0)


def el_mini_meter_row(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    ms, steps = node["meters"], node.get("steps", 5)
    cw, cy = (x1 - x0) / len(ms), (y0 + y1) / 2
    for i, m in enumerate(ms):
        mx = x0 + cw * (i + 0.5)
        if i:
            c.vdots(x0 + cw * i, y0 + 6, y1 - 6, 4)
        c.text(mx, cy - 56, m["name"], 24, anchor="m", maxw=cw - 8)
        sw = min(24, (cw - 30) / steps)
        lvl = round(m["value"] * steps)
        for k in range(steps):
            b = (round(mx + sw * (k - steps / 2)) + 2, round(cy - 16), round(mx + sw * (k + 1 - steps / 2)) - 2, round(cy + 10))
            c.d.rectangle(b, fill=0 if k < lvl else 255, outline=0)
        c.text(mx, cy + 18, m["text"], 24, True, anchor="m", maxw=cw - 8)
        if m.get("warn"):
            c.d.rectangle((mx - cw / 2 + 8, y0 + 2, mx + cw / 2 - 8, y1 - 2), outline=0, width=3)


# ---------------------------------------------------------------- sleep

def el_sleep_clock(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    r = min((y1 - y0) / 2, (x1 - x0) / 2) - 22
    wide = x1 - x0 > 2 * (r + 24) + 150
    cx, cy = (x0 + (x1 - x0) * 0.08 + r + 24) if wide else (x0 + x1) / 2, (y0 + y1) / 2
    a0, a1 = node["from"] % 12 * 30, node["to"] % 12 * 30
    if a1 <= a0:
        a1 += 360
    c.fill_poly(R.sector(cx, cy, r * 0.68, r, a0, a1), "black")
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0, width=2)
    c.d.ellipse((cx - r * 0.68, cy - r * 0.68, cx + r * 0.68, cy + r * 0.68), outline=0)
    for hh in range(12):
        a, b = R.pol(cx, cy, r, hh * 30), R.pol(cx, cy, r + (7 if hh % 3 == 0 else 4), hh * 30)
        c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=2)
    for hh in (12, 3, 6, 9):
        p = R.pol(cx, cy, r + 17, hh * 30)
        c.text(p[0], p[1] - 14, str(hh), 18, anchor="m")
    if node.get("center"):
        c.text(cx, cy - 17, node["center"], 24, True, anchor="m")
    if wide:
        tx = cx + r + 56
        for name, t, y in ((node.get("from_name", "Asleep"), node["from"], cy - 68), (node.get("to_name", "Awake"), node["to"], cy + 6)):
            c.text(tx, y, name, 18)
            c.text(tx, y + 18, fmt(t, "clock"), 32, True)


def el_sleep_stack(c, node, box):
    nights = node["nights"]
    kinds = (("deep", "Deep", "black"), ("light", "Light", "light"), ("rem", "REM", "hatched"), ("awake", "Awake", "white"))
    R.el_bars(c, {"title": node.get("title"), "x": [n["day"] for n in nights], "show_values": True, "value_format": "h:mm",
                  "y": node.get("y", {"marks": [0, 4, 8], "unit": "h"}), "annotate": node.get("annotate", []),
                  "stacks": [{"name": name, "pattern": pat, "values": [n.get(key, 0) for n in nights]} for key, name, pat in kinds]}, box)


def el_sleep_debt_tank(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    nights, cap = node["nights"], node["capacity"]
    band = (x1 - x0) / len(nights)
    tw, top, bot = min(band * 0.64, 76), y0 + 30, y1 - 26
    for i, n in enumerate(nights):
        cx, last = x0 + band * (i + 0.5), i == len(nights) - 1
        level = max(0.0, min(1.0, 1 - n["debt"] / cap))
        yl = bot - (bot - top) * level
        c.fill((cx - tw / 2, yl, cx + tw / 2, bot), "black" if last else "gray")
        c.d.line((cx - tw / 2, yl, cx + tw / 2, yl), fill=0, width=2)
        c.d.rectangle((round(cx - tw / 2), top, round(cx + tw / 2), bot), outline=0, width=4 if last else 2)
        c.d.rectangle((cx - tw * 0.2, top - 6, cx + tw * 0.2, top), fill=0)
        c.text(cx, top - 30, "full" if n["debt"] <= 0 else "−" + fmt(n["debt"], "h:mm"), 18, last, anchor="m")
        c.text(cx, bot + 3, n["day"], 18, last, anchor="m")
        if i and n["debt"] > nights[i - 1]["debt"]:                # a short night: mark what drained
            yp = bot - (bot - top) * max(0.0, 1 - nights[i - 1]["debt"] / cap)
            c.hdots(cx - tw / 2 + 3, cx + tw / 2 - 2, yp, 3)


def el_bedtime_scatter(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    pts, xa, ya = node["points"], node["x_axis"], node["y"]
    left = max(c.tw(fmt(t, "h:mm") + " h") for t in ya["marks"]) + 8
    px0, py0, px1, py1 = x0 + left, y0 + 6, x1 - 10, y1 - 26
    fx = lambda v: px0 + 12 + (px1 - px0 - 24) * (v - xa["min"]) / (xa["max"] - xa["min"])
    fy = lambda v: py1 - 8 - (py1 - py0 - 16) * (v - ya["min"]) / (ya["max"] - ya["min"])
    for t in ya["marks"]:
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 13, fmt(t, "h:mm") + (" h" if t == ya["marks"][-1] else ""), 18, anchor="r")
    c.d.line((px0, py0, px0, py1, px1, py1), fill=0)
    for t in xa["marks"]:
        c.d.line((fx(t), py1, fx(t), py1 + 4), fill=0)
        c.text(fx(t), py1 + 3, fmt(t, "clock"), 18, anchor="m", lo=x0, hi=x1)
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    slope = sum((p[0] - mx) * (p[1] - my) for p in pts) / (sum((p[0] - mx) ** 2 for p in pts) or 1)
    xs = [min(p[0] for p in pts) - 0.1, max(p[0] for p in pts) + 0.1]
    A, B = [(fx(x), fy(my + slope * (x - mx))) for x in xs]
    for k in range(0, 40, 2):
        c.d.line((A[0] + (B[0] - A[0]) * k / 40, A[1] + (B[1] - A[1]) * k / 40,
                  A[0] + (B[0] - A[0]) * (k + 1) / 40, A[1] + (B[1] - A[1]) * (k + 1) / 40), fill=0, width=2)
    for p in pts:
        c.d.ellipse((fx(p[0]) - 5, fy(p[1]) - 5, fx(p[0]) + 5, fy(p[1]) + 5), fill=0)
    for m in node.get("annotate", []):
        p = pts[m["at"]]
        c.d.ellipse((fx(p[0]) - 11, fy(p[1]) - 11, fx(p[0]) + 11, fy(p[1]) + 11), outline=0, width=2)
        c.label(fx(p[0]) + (16 if m.get("side", "r") == "r" else -16), fy(p[1]) - 12, m["text"], anchor="l" if m.get("side", "r") == "r" else "r",
                lo=px0, hi=px1, bold=True)


def el_wake_ups(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a0, a1 = node["from"], node["to"]
    px0, px1, ly = x0 + 36, x1 - 36, y0 + (y1 - y0) * 0.56
    fx = lambda t: px0 + (px1 - px0) * (t - a0) / (a1 - a0)
    c.d.rectangle((px0, ly - 3, px1, ly + 3), fill=0)
    for x, t, name in ((px0, a0, node.get("from_name", "asleep")), (px1, a1, node.get("to_name", "up"))):
        c.d.rectangle((x - 3, ly - 18, x + 3, ly + 18), fill=0)
        c.text(x, ly + 20, fmt(t, "clock"), 24, True, anchor="m", lo=x0, hi=x1)
        c.text(x, ly + 48, name, 18, anchor="m", lo=x0, hi=x1)
    for hr in range(math.ceil(a0), math.floor(a1) + 1):
        if fx(hr) - px0 > 78 and px1 - fx(hr) > 78:
            c.d.line((fx(hr), ly + 4, fx(hr), ly + 12), fill=0, width=2)
            c.text(fx(hr), ly + 16, fmt(hr, "clock"), 18, anchor="m")
    for w in node["wakes"]:
        xa = fx(w["at"])
        xb = max(xa + 4, fx(w["at"] + w["min"] / 60))
        c.d.rectangle((xa, ly - 42, xb, ly), fill=0)
        c.label((xa + xb) / 2, ly - 68, w.get("text", f"{w['min']} min"), lo=x0, hi=x1, bold=w["min"] >= 10)


def el_sleep_regularity(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows, a = node["rows"], node["axis"]
    left = max(c.tw(r["name"]) for r in rows) + 14
    px0, px1, py1 = x0 + left, x1 - 10, y1 - 26
    fx = lambda t: px0 + (px1 - px0) * (t - a["from"]) / (a["to"] - a["from"])
    rh = (py1 - y0) / len(rows)
    for t in a.get("marks", []):
        c.vdots(fx(t), y0, py1, 5)
        c.text(fx(t), py1 + 3, fmt(t, "clock"), 18, anchor="m", lo=x0, hi=x1)
    c.d.line((px0, py1, px1, py1), fill=0)
    for i, r in enumerate(rows):
        cy = y0 + rh * i + rh * 0.46
        c.text(x0, cy - 13, r["name"], 18)
        placed = []
        for t in sorted(r["times"]):
            k = 0
            while any(abs(fx(t) - px) < 11 and k == pk for px, pk in placed):
                k += 1
            placed.append((fx(t), k))
            c.d.ellipse((fx(t) - 5, cy - 5 - 11 * k, fx(t) + 5, cy + 5 - 11 * k), fill=0)
        lo, hi = min(r["times"]), max(r["times"])
        xa, xb, yy = fx(lo) - 7, fx(hi) + 7, cy + 14
        c.d.line((xa, yy - 7, xa, yy, xb, yy, xb, yy - 7), fill=0, width=2)
        c.label((xa + xb) / 2, yy + 2, fmt(hi - lo, "h:mm") + " h apart", lo=px0, hi=px1, bold=True)


def el_sleep_need(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    s, nd = node["slept"], node["need"]
    names = (node.get("slept_name", "Slept"), node.get("need_name", "Needed"))
    left = max(c.tw(t, 24) for t in names) + 14
    fx = lambda v: x0 + left + (x1 - x0 - left - 104) * v / max(s, nd)
    bh = min(44, (y1 - y0 - 20) / 2)
    cy1, cy2 = (y0 + y1) / 2 - bh / 2 - 7, (y0 + y1) / 2 + bh / 2 + 7
    c.text(x0, cy1 - 17, names[0], 24, True)
    c.text(x0, cy2 - 17, names[1], 24)
    c.d.rectangle((fx(0), cy1 - bh / 2, fx(s), cy1 + bh / 2), fill=0)
    c.text(fx(s) - 10, cy1 - 17, fmt(s, "h:mm") + " h", 24, True, anchor="r", fill=255)
    if s < nd:
        b = (fx(s), cy1 - bh / 2, fx(nd), cy1 + bh / 2)
        c.fill(b, "hatched")
        c.d.rectangle([round(k) for k in b], outline=0)
    c.text(fx(max(s, nd)) + 10, cy1 - 17, _signed(s - nd, "h:mm"), 24, True)
    c.d.rectangle((fx(0), cy2 - bh / 2, fx(nd), cy2 + bh / 2), outline=0, width=2)
    c.text(fx(nd) + 10, cy2 - 17, fmt(nd, "h:mm") + " h", 24)
    for y in range(round(cy1 - bh / 2 - 8), round(cy2 + bh / 2 + 8), 8):
        c.d.line((fx(nd), y, fx(nd), y + 4), fill=0, width=2)


def el_nap_marks(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, cv = node["axis"], node.get("curve")
    px0, px1, sy1 = x0 + 8, x1 - 8, y1 - 26
    sy0 = sy1 - 26
    fx = lambda t: px0 + (px1 - px0) * (t - a["from"]) / (a["to"] - a["from"])
    c.d.rectangle((px0, sy0, px1, sy1), outline=0)
    for t in a.get("marks", []):
        c.d.line((fx(t), sy1, fx(t), sy1 + 4), fill=0)
        c.text(fx(t), sy1 + 3, fmt(t, "clock"), 18, anchor="m", lo=x0, hi=x1)
    if cv:
        vals, ctop, cbot = cv["values"], y0 + 28, sy0 - 34
        lo, hi = min(vals), max(vals)
        P = [(fx(cv["from"] + k * cv.get("step", 1)), cbot - (cbot - ctop) * (v - lo) / ((hi - lo) or 1)) for k, v in enumerate(vals)]
        c.d.line(P, fill=0, width=3, joint="curve")
        c.text(x1, y0 - 2, cv.get("name", ""), 18, anchor="r")
        for p in cv.get("points", []):
            x, y = P[p["at"]]
            c.d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=255, outline=0, width=2)
            c.label(x, y - 30, p["text"], lo=x0, hi=x1, bold=True)
    for b in node["blocks"]:
        xa, xb = fx(b["from"]), max(fx(b["from"]) + 4, fx(b["to"]))
        c.fill((xa, sy0, xb, sy1), b.get("pattern", "black"))
        c.d.rectangle((round(xa), sy0, round(xb), sy1), outline=0)
        c.label((xa + xb) / 2, sy0 - 26, b["text"], lo=x0, hi=x1, bold=b.get("pattern", "black") == "black")


ELEMENTS = {"big_number_trend": el_big_number_trend, "number_with_spark": el_number_with_spark, "thermometer": el_thermometer,
            "level_bar": el_level_bar, "traffic_light": el_traffic_light, "dial_pair": el_dial_pair, "stopwatch": el_stopwatch,
            "odometer": el_odometer, "fraction": el_fraction, "progress_steps": el_progress_steps, "fuel_gauge": el_fuel_gauge,
            "stars": el_stars, "grade_letter": el_grade_letter, "plus_minus": el_plus_minus, "range_number": el_range_number,
            "tally": el_tally, "hourglass": el_hourglass, "water_glass": el_water_glass, "twin_number": el_twin_number,
            "number_in_words": el_number_in_words, "rank_badge": el_rank_badge, "mini_meter_row": el_mini_meter_row,
            "sleep_clock": el_sleep_clock, "sleep_stack": el_sleep_stack, "sleep_debt_tank": el_sleep_debt_tank,
            "bedtime_scatter": el_bedtime_scatter, "wake_ups": el_wake_ups, "sleep_regularity": el_sleep_regularity,
            "sleep_need": el_sleep_need, "nap_marks": el_nap_marks}


# ---------------------------------------------------------------- one example per idea

SUN = F("19:10", "Sunday, 22 November", "4°, clear, dry", "Today: rest day", "Tomorrow: 6 km easy", "Week 26 / 25 km", 58)
AUG = F("20:15", "Monday, 31 August", "22°, light cloud, dry", "Today: swim 2.5 km, done", "Tomorrow: bike 90 min", "Week 1.0 / 11 h", 52)
DAYS14 = ["7 Nov"] + [""] * 5 + ["13 Nov"] + [""] * 6 + ["20 Nov"]
WEEK = ["Sa", "Su", "Mo", "Tu", "We", "Th", "Fr"]


def S(num, name, question, frame, label, title, content, sentence=None, **more):
    spec = {"question": question, "frame": frame, "header": {"label": label, "title": title}, "content": content, **more}
    if sentence:
        spec["sentence"] = sentence
    return (num, name, spec)


SPECS = [
    S(91, "big_number_trend", "What is my resting heart rate?", RUN("07:05", 74), "RESTING HEART RATE", "46 bpm this morning, 3 below your mean",
      {"columns": [
          {"weight": 2, "element": "big_number_trend", "value": "46", "unit": "bpm", "change": "−3", "direction": "down", "sub": "30-day mean: 49"},
          {"weight": 3, "element": "line", "title": "Last 14 mornings", "x": DAYS14, "x_show": [0, 6, 13],
           "y": {"min": 44, "max": 52, "marks": [44, 48, 52]},
           "series": [{"values": [50, 49, 50, 51, 49, 50, 49, 48, 49, 48, 47, 47, 46, 46], "points": True}]}]},
      "Falling steadily for two weeks: you are recovering well."),

    S(92, "number_with_spark", "How is my weight?", RUN("07:15", 70), "WEIGHT", "74.8 kg: down 1.6 kg in eight weeks",
      {"columns": [
          {"weight": 2, "element": "number_with_spark", "value": "74.8", "unit": "kg", "labels": ["25 Sep", "today"],
           "values": [76.4, 76.3, 76.5, 76.1, 76.0, 75.8, 75.9, 75.6, 75.4, 75.5, 75.2, 75.0, 75.1, 74.8, 74.6, 74.8]},
          {"weight": 3, "element": "list", "points": [
              {"sign": "check", "text": "Target range 74 to 75 kg reached"},
              {"sign": "dot", "text": "About 0.2 kg less per week"},
              {"sign": "dot", "text": "Lowest so far: 74.6 kg on Wednesday"}]}]},
      "A slow, steady loss: no need to change anything."),

    S(93, "thermometer", "How warm will it be?", RUN("09:30"), "TEMPERATURE", "6° now, 11° by 15:00",
      {"columns": [
          {"weight": 2, "element": "thermometer", "min": 0, "max": 20, "marks": [0, 5, 10, 15, 20], "value": 6,
           "points": [{"value": 6, "text": "6° now", "bold": True}, {"value": 11, "text": "11° at 15:00"}]},
          {"weight": 3, "element": "bars", "title": "Today by the hour (°C)", "values": [6, 7, 8, 9, 10, 11, 11, 10, 8, 7],
           "x": ["9", "10", "11", "12", "13", "14", "15", "16", "17", "18"], "show_values": True, "highlight": [6],
           "y": {"min": 0, "max": 14, "marks": [0, 5, 10]}}]},
      "Warmest and dry at 15:00: long sleeves, no jacket."),

    S(94, "level_bar", "Is my stress low, medium or high?", RUN("16:20"), "STRESS TODAY", "Stress 38: in the low range",
      {"columns": [
          {"weight": 3, "element": "level_bar", "min": 0, "value": 38, "text": "38",
           "ranges": [{"name": "low", "to": 50}, {"name": "medium", "to": 75}, {"name": "high", "to": 100}]},
          {"weight": 2, "element": "list", "points": [
              {"sign": "dot", "text": "Morning 24, calm"}, {"sign": "dot", "text": "Peak 71 around 11:00"},
              {"sign": "dot", "text": "Mean this week 44"}]}]},
      "One tense hour before noon, otherwise a calm day."),

    S(95, "traffic_light", "Train hard, easy, or rest?", RUN("07:10", 45), "TODAY'S TRAINING", "Easy today: you are half recovered",
      {"columns": [
          {"weight": 3, "element": "traffic_light", "active": 1, "options": [
              {"name": "Hard", "sub": "intervals or tempo"}, {"name": "Easy", "sub": "up to 45 min in zone 2"},
              {"name": "Rest", "sub": "a walk or stretching"}]},
          {"weight": 2, "element": "list", "size": "small", "points": [
              {"sign": "warn", "text": "Intervals yesterday, load was high"},
              {"sign": "warn", "text": "Sleep 6:10 h, 50 min below average"},
              {"sign": "check", "text": "Resting heart rate normal"}]}]},
      "Keep it easy today, hard sessions are fine again from tomorrow."),

    S(96, "dial_pair", "Body and mind, how are both?", RUN("12:30", 62), "BODY AND MIND", "Body at 62, mind calm at stress 28",
      {"element": "dial_pair", "dials": [
          {"name": "Body: energy", "value": 0.62, "center": "62", "low": "empty", "high": "full"},
          {"name": "Mind: stress", "value": 0.28, "center": "28", "low": "calm", "high": "tense"}]},
      "Enough energy and a calm head: a good day for your 8 km."),

    S(97, "stopwatch", "How long was I out?", RUN("18:05", 48), "TODAY'S RUN", "Out for 48:20, 8.2 km easy",
      {"columns": [
          {"weight": 2, "element": "stopwatch", "minutes": 48.33, "full": 60},
          {"weight": 3, "element": "table", "columns": [{"name": "", "width": 3}, {"name": "", "width": 2, "align": "r"}],
           "rows": [["Left home", "17:12"], ["Back home", "18:00"], ["Moving", "46:50"], ["Stopped", "1:30"]]}]},
      "8.2 km as planned, with one stop of 1:30 at a crossing."),

    S(98, "odometer", "How many kilometres this year?", RUN("19:40"), "RUNNING THIS YEAR", "1,847 km so far, 153 short of 2,000",
      {"columns": [
          {"weight": 3, "element": "odometer", "digits": "018473", "decimals": 1, "unit": "km", "sub": "since 1 January"},
          {"weight": 2, "element": "ring", "value": 0.92, "center": "92 %", "sub": "of 2,000 km"}]},
      "Six weeks left: 26 km a week gets you to 2,000."),

    S(99, "fraction", "How many sessions done of how many?", RUN("19:40"), "THIS WEEK", "3 of 5 sessions done",
      {"columns": [
          {"weight": 2, "element": "fraction", "top": 3, "bottom": 5, "top_text": "done", "bottom_text": "planned"},
          {"weight": 3, "element": "list", "points": [
              {"sign": "check", "text": "Mon 6 km easy"}, {"sign": "check", "text": "Wed 8 km with strides"},
              {"sign": "check", "text": "Thu 4 km recovery"}, {"sign": "open", "text": "Fri 8 km easy (today)"},
              {"sign": "open", "text": "Sun 30 min strength"}]}]},
      "Run today and do the strength on Sunday: week complete."),

    S(100, "progress_steps", "Which week of the plan am I in?", RUN("19:40"), "HALF MARATHON PLAN", "Week 7 of 12: in the build phase",
      {"element": "progress_steps", "steps": 12, "current": 7, "text": "you are here",
       "groups": [{"name": "Base", "to": 4}, {"name": "Build", "to": 9}, {"name": "Peak", "to": 11}, {"name": "Race", "to": 12}]},
      "Two more build weeks, then two peak weeks and race week."),

    S(101, "fuel_gauge", "How much is left in the tank?", RUN("20:10", 35), "ENERGY", "About a third left in the tank",
      {"columns": [
          {"weight": 2, "element": "fuel_gauge", "value": 0.35, "reserve": 0.2, "sub": "Energy 35 of 100"},
          {"weight": 3, "element": "list", "points": [
              {"sign": "dot", "text": "Started the day at 78"}, {"sign": "dot", "text": "The run at 17:00 cost 22"},
              {"sign": "dot", "text": "Reserve begins at 20"}]}]},
      "Enough for a quiet evening, not for another session."),

    S(102, "stars", "How good was my night?", RUN("06:50", 78), "LAST NIGHT", "Four stars: a good night",
      {"columns": [
          {"weight": 1, "element": "stars", "value": 4, "of": 5, "text": "4 of 5"},
          {"weight": 1, "element": "list", "size": "small", "points": [
              {"sign": "check", "text": "7:20 h asleep, 20 min above average"},
              {"sign": "check", "text": "Deep sleep 1:35 h"},
              {"sign": "warn", "text": "Awake twice, 12 min in total"}]}]},
      "Only the two wake-ups cost you the fifth star."),

    S(103, "grade_letter", "Give my week a grade.", SUN, "WEEK IN REVIEW", "Your week gets a B+",
      {"columns": [
          {"weight": 3, "element": "grade_letter", "grade": "B+", "lead": "Solid, with one gap",
           "reason": "All five sessions done and 26 km run, but two nights under six hours."},
          {"weight": 2, "element": "table", "size": "small", "columns": [{"name": "Subject", "width": 3}, {"name": "Grade", "width": 1, "align": "r"}],
           "rows": [["Training", "A"], ["Consistency", "A"], ["Recovery", "B"], ["Sleep", "C+"]]}]},
      "Fix the two short nights and next week is an A."),

    S(104, "plus_minus", "Above or below normal?", RUN("07:05", 41), "RESTING HEART RATE", "6 above normal this morning",
      {"columns": [
          {"weight": 3, "element": "plus_minus", "value": 6, "unit": "bpm", "sub": "resting heart rate", "span": 8,
           "baseline": "normal 48", "value_text": "54 today"},
          {"weight": 2, "element": "list", "size": "small", "points": [
              {"sign": "warn", "text": "Short night: 5:40 h"}, {"sign": "warn", "text": "Hard intervals yesterday"},
              {"sign": "check", "text": "No other sign of illness"}]}]},
      "One raised morning is no alarm: run easy, check again tomorrow."),

    S(105, "range_number", "What pace should I run today?", RUN("14:30"), "TODAY'S PACE", "Easy run: 5:40 to 6:00 per km",
      {"element": "range_number", "from": "5:40", "to": "6:00", "unit": "min/km",
       "scale": {"min": 270, "max": 420, "marks": [270, 300, 330, 360, 390, 420], "format": "m:ss", "from": 340, "to": 360,
                 "low": "faster", "high": "slower", "points": [{"value": 315, "text": "threshold 5:15"}]}},
      "At least 25 s slower than threshold: 8 km take about 47 minutes."),

    S(106, "tally", "How many swims this month?", AUG, "SWIMMING IN AUGUST", "13 swims in August, a new record",
      {"columns": [
          {"weight": 3, "element": "tally", "count": 13, "text": "13", "sub": "one stroke per swim"},
          {"weight": 2, "element": "hbars", "title": "Swims per month", "max": 14, "rows": [
              {"name": "June", "value": 9, "text": "9"}, {"name": "July", "value": 11, "text": "11"},
              {"name": "August", "value": 13, "text": "13", "highlight": True}]}]},
      "Three swims a week all month: 31.5 km in total."),

    S(107, "hourglass", "How much of the preparation is left?", RUN("19:40"), "HALF MARATHON PREPARATION", "5 of 16 weeks left until race day",
      {"columns": [
          {"weight": 1, "element": "hourglass", "left": 0.31,
           "top": {"text": "5 weeks left", "sub": "race on 27 December"}, "bottom": {"text": "11 weeks done", "sub": "412 km run"}},
          {"weight": 1, "element": "list", "title": "Still to come", "points": [
              {"sign": "open", "text": "2 long runs over 18 km"}, {"sign": "open", "text": "3 tempo sessions"},
              {"sign": "open", "text": "Taper from 14 December"}]}]},
      "Most of the work is done: now it is about staying healthy."),

    S(108, "water_glass", "How much have I drunk?", TRI("15:40"), "FROM YOUR NOTES", "1.4 of 2.5 litres so far",
      {"columns": [
          {"weight": 2, "element": "water_glass", "value": 1.4, "goal": 2.5, "max": 2.75, "marks": [0.5, 1, 1.5, 2, 2.5],
           "text": "1.4 l", "goal_text": "goal 2.5 l"},
          {"weight": 3, "element": "list", "points": [
              {"sign": "dot", "text": "07:30: 0.4 l with breakfast"}, {"sign": "dot", "text": "10:15: 0.5 l at the desk"},
              {"sign": "dot", "text": "13:00: 0.5 l at lunch"}]}]},
      "At 24° and with a swim tonight: another litre before 18:30."),

    S(109, "twin_number", "Sleep and energy this morning?", RUN("06:50", 78), "THIS MORNING", "Slept 7:20 h and woke with energy 78",
      {"element": "twin_number", "word": "and",
       "left": {"title": "Sleep", "value": "7:20", "unit": "h", "sub": "20 min above average"},
       "right": {"title": "Energy", "value": "78", "sub": "highest this week"}},
      "Both point the same way: a good day for your run."),

    S(110, "number_in_words", "Just tell me in a word.", RUN("07:10", 31), "IN A WORD", "How you are this morning",
      {"element": "number_in_words", "words": "Tired", "value_text": "Energy 31 of 100, sleep 5:40 h",
       "scale": ["Empty", "Tired", "Okay", "Fresh", "Full"], "active": 1},
      "Skip the run today, or walk for half an hour instead."),

    S(111, "rank_badge", "Where does this run rank?", RUN("18:40", 44), "TODAY'S 10 KM", "Your 3rd fastest 10 km of 42",
      {"columns": [
          {"weight": 2, "element": "rank_badge", "rank": 3, "of": 42, "sub": "all your 10 km runs"},
          {"weight": 3, "element": "table", "size": "small",
           "columns": [{"name": "Rank", "width": 1}, {"name": "Date", "width": 3}, {"name": "Time", "width": 2, "align": "r"}],
           "rows": [["1", "12 Sep 2026", "48:12"], ["2", "3 May 2026", "48:40"], ["3", "Today", "49:05"],
                    ["4", "18 Oct 2026", "49:31"], ["5", "21 Jun 2025", "49:58"]], "highlight": [2]}]},
      "53 seconds off your best, on a cold November evening."),

    S(112, "mini_meter_row", "A one-line status of everything?", RUN("07:10", 62), "STATUS", "All normal except a short night",
      {"element": "mini_meter_row", "meters": [
          {"name": "Sleep", "value": 0.4, "text": "5:50 h", "warn": True}, {"name": "Energy", "value": 0.6, "text": "62"},
          {"name": "Stress", "value": 0.2, "text": "24"}, {"name": "Load", "value": 0.6, "text": "normal"},
          {"name": "Resting HR", "value": 0.6, "text": "48 bpm"}]},
      "Nothing in the way of your easy 8 km. Earlier to bed tonight."),

    S(113, "sleep_clock", "When did I sleep?", RUN("06:50", 78), "LAST NIGHT", "Asleep from 23:10 to 6:30",
      {"columns": [
          {"weight": 1, "element": "sleep_clock", "from": 23.1667, "to": 6.5, "center": "7:20 h"},
          {"weight": 1, "element": "list", "points": [
              {"sign": "check", "text": "In bed 20 min earlier than usual"},
              {"sign": "check", "text": "Up at your weekday time"}]}]},
      "An early night for once, and it shows in your energy."),

    S(114, "sleep_stack", "How was my sleep composed this week?", RUN("07:00", 70), "SLEEP THIS WEEK", "Deep sleep steady, Thursday cut short",
      {"element": "sleep_stack", "title": "Hours in bed per night", "y": {"max": 9.4, "marks": [0, 4, 8], "unit": "h"}, "nights": [
          {"day": "Sa", "deep": 1.5, "light": 4.2, "rem": 1.8, "awake": 0.3}, {"day": "Su", "deep": 1.4, "light": 4.3, "rem": 1.6, "awake": 0.3},
          {"day": "Mo", "deep": 1.3, "light": 3.9, "rem": 1.5, "awake": 0.2}, {"day": "Tu", "deep": 1.4, "light": 4.0, "rem": 1.6, "awake": 0.3},
          {"day": "We", "deep": 1.3, "light": 3.8, "rem": 1.4, "awake": 0.4}, {"day": "Th", "deep": 1.2, "light": 2.9, "rem": 0.9, "awake": 0.5},
          {"day": "Fr", "deep": 1.4, "light": 4.1, "rem": 1.6, "awake": 0.2}]},
      "Thursday lost light and REM sleep, deep sleep held at 1:12 h."),

    S(115, "sleep_debt_tank", "How much sleep do I owe?", RUN("07:00", 52), "SLEEP DEBT", "You owe 2:50 h of sleep this week",
      {"columns": [
          {"weight": 3, "element": "sleep_debt_tank", "capacity": 5, "nights": [
              {"day": d, "debt": v} for d, v in zip(WEEK, [0, 0.3333, 0.8333, 1.5, 1.5, 2.3333, 2.8333])]},
          {"weight": 1, "element": "number", "title": "Sleep debt", "value": "2:50", "unit": "h", "sub": "since Saturday"}]},
      "Two nights of eight hours at the weekend refill most of it."),

    S(116, "bedtime_scatter", "Do I sleep longer when I go to bed earlier?", RUN("21:30", 40), "BEDTIME AND SLEEP", "Earlier to bed, clearly more sleep",
      {"columns": [
          {"weight": 3, "element": "bedtime_scatter", "title": "Last 14 nights: sleep length by bedtime",
           "x_axis": {"min": 22, "max": 25, "marks": [22, 23, 24, 25]}, "y": {"min": 5.5, "max": 8, "marks": [6, 7, 8]},
           "points": [[22.4, 7.9], [22.6, 7.6], [22.75, 7.7], [22.9, 7.3], [23.0, 7.5], [23.1, 7.1], [23.25, 7.2], [23.4, 6.8],
                      [23.5, 7.0], [23.75, 6.6], [23.9, 6.7], [24.2, 6.2], [24.5, 6.3], [24.8, 5.7]]},
          {"weight": 1, "element": "number", "title": "Per half hour earlier", "value": "+26", "unit": "min", "sub": "more sleep"}]},
      "Before 23:00 about 7:35 h, after midnight only about 6:05 h."),

    S(117, "wake_ups", "How often did I wake?", RUN("06:50", 58), "LAST NIGHT", "Awake four times, once for 14 minutes",
      {"element": "wake_ups", "from": 23.25, "to": 30.5, "wakes": [
          {"at": 24.6667, "min": 2}, {"at": 26.25, "min": 3}, {"at": 27.8333, "min": 14}, {"at": 29.5, "min": 2}]},
      "21 minutes awake in total, the long one just before 4:00."),

    S(118, "sleep_regularity", "How regular am I?", RUN("21:30", 40), "SLEEP RHYTHM, 14 NIGHTS", "Wake-up steady, bedtime drifts by 2 hours",
      {"element": "sleep_regularity", "axis": {"from": 22, "to": 32, "marks": [22, 24, 26, 28, 30, 32]}, "rows": [
          {"name": "Bedtime", "times": [22.6667, 22.9, 23.0, 23.1, 23.2, 23.25, 23.4, 23.5, 23.6, 23.75, 24.0, 24.3, 24.6, 24.8333]},
          {"name": "Wake-up", "times": [30.25, 30.3333, 30.4, 30.45, 30.5, 30.5, 30.5833, 30.6, 30.6667, 30.75, 30.8333, 30.9, 31.1667, 31.25]}]},
      "Up within one hour, but to bed anywhere from 22:40 to 0:50."),

    S(119, "sleep_need", "Did I get enough?", RUN("06:50", 52), "LAST NIGHT", "50 minutes short of what you needed",
      {"columns": [
          {"weight": 3, "element": "sleep_need", "slept": 6.6667, "need": 7.5},
          {"weight": 2, "element": "list", "size": "small", "title": "Why 7:30 h", "points": [
              {"sign": "dot", "text": "Your usual need: 7:15 h"}, {"sign": "dot", "text": "Plus 15 min after yesterday's intervals"}]}]},
      "A 20-minute nap after lunch or an early night makes up for it."),

    S(120, "nap_marks", "Did the nap help?", RUN("19:40", 38), "TODAY", "25-minute nap: energy from 46 up to 55",
      {"element": "nap_marks", "axis": {"from": 6, "to": 22, "marks": [6, 9, 12, 15, 18, 21]},
       "blocks": [{"from": 13.1667, "to": 13.5833, "text": "Nap 25 min"}, {"from": 17, "to": 17.8333, "text": "Run", "pattern": "hatched"}],
       "curve": {"name": "Energy", "from": 6, "step": 1, "values": [78, 75, 71, 66, 60, 55, 50, 46, 55, 53, 50, 47, 41, 39, 38],
                 "points": [{"at": 7, "text": "46"}, {"at": 8, "text": "55"}]}},
      "Yes: the nap gave 9 points, the run at 17:00 used them up."),
]
