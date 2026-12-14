"""Kit ideas 271 to 300: motivation (medals, levels, fun facts) and annotation / layout pieces."""
import math

from PIL import Image, ImageDraw, ImageFilter

import render as R
from _common import RUN, BIKE, TRI, F  # noqa: F401


# ---------------------------------------------------------------- private helpers

def _child(c, node, box):
    R.ELEMENTS[node["element"]](c, node, tuple(round(v) for v in box))


def _dotted(c, pts, step=5, w=1):
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for s in range(n):
            x, y = a[0] + (b[0] - a[0]) * s / n, a[1] + (b[1] - a[1]) * s / n
            c.d.rectangle((x, y, x + w, y + w), fill=0)


def _plot(c, node, box, top=8, right=6, behind=None):
    """Small line chart. Returns fx(index), fy(value) and the plot rectangle."""
    x0, y0, x1, y1 = box
    rows = node["series"]
    n = max(len(r["values"]) for r in rows)
    vals = [v for r in rows for v in r["values"] if v is not None]
    y = node.get("y", {})
    span = (max(vals) - min(vals)) or 1
    vmin, vmax = y.get("min", min(vals) - span * 0.1), y.get("max", max(vals) + span * 0.1)
    ticks = y.get("marks", [vmin, vmax])
    labels = [R.fmt(t, y.get("format")) + (" " + y["unit"] if y.get("unit") and t == ticks[-1] else "") for t in ticks]
    px0, py0, px1, py1 = x0 + max(c.tw(l) for l in labels) + 8, y0 + top, x1 - right, y1 - 26
    fx = lambda i: px0 + 6 + (px1 - px0 - 12) * (i / (n - 1) if n > 1 else 0.5)
    k = lambda v: (v - vmin) / (vmax - vmin)
    fy = (lambda v: py0 + (py1 - py0) * k(v)) if y.get("reversed") else (lambda v: py1 - (py1 - py0) * k(v))
    if behind:
        behind(fx, fy, (px0, py0, px1, py1))
    for t, l in zip(ticks, labels):
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, l, anchor="r")
    c.d.line((px0, py1, px1, py1), fill=0)
    for r in rows:
        pts = [(fx(i), fy(v)) for i, v in enumerate(r["values"]) if v is not None]
        style = r.get("style", "thick")
        if style == "dotted":
            _dotted(c, pts)
        else:
            c.d.line(pts, fill=0, width=3 if style == "thick" else 1, joint="curve")
        if r.get("points"):
            for x, yy in pts:
                c.d.ellipse((x - 4, yy - 4, x + 4, yy + 4), fill=0)
    xl = node.get("x")
    for i in R.pick_labels(c, xl, node.get("x_show"), fx, n):
        c.d.line((fx(i), py1, fx(i), py1 + 4), fill=0)
        c.text(fx(i), py1 + 3, xl[i], anchor="m", lo=x0, hi=x1)
    return fx, fy, (px0, py0, px1, py1)


def _end_y(rows, fy, lo, hi, gap=23):
    """Label heights for the line ends, pushed apart so that they do not overlap."""
    ends = sorted((fy(r["values"][-1]), k) for k, r in enumerate(rows))
    ys = []
    for y, _ in ends:
        ys.append(max(y, ys[-1] + gap) if ys else max(y, lo))
    over = max(0, ys[-1] - hi)
    ys = [y - over for y in ys]
    return {k: y for (_, k), y in zip(ends, ys)}


def _word(word, size):
    """Mask image of a bold word, cropped to the ink."""
    f = R.font(size, True)
    im = Image.new("L", (int(f.getlength(word)) + 4, R.LINE[size] + 16), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((1, 0), word, font=f, fill=255)
    return im.crop(im.getbbox())


def _icon(c, kind, cx, cy, s):
    """Drawn symbol, s is half the size. Sports: run bike swim strength hike rest. Weather: cold rain heat."""
    w = max(2, round(s * 0.14))
    P = lambda x, y: (cx + x * s, cy + y * s)
    L = lambda *pts: c.d.line([P(*p) for p in pts], fill=0, width=w, joint="curve")
    O = lambda x, y, r, **k: c.d.ellipse((cx + (x - r) * s, cy + (y - r) * s, cx + (x + r) * s, cy + (y + r) * s), **k)
    B = lambda xa, ya, xb, yb: c.d.rectangle((cx + min(xa, xb) * s, cy + min(ya, yb) * s, cx + max(xa, xb) * s, cy + max(ya, yb) * s), fill=0)
    if kind == "run":
        O(0.2, -0.78, 0.17, fill=0)
        L((0.12, -0.55), (-0.08, 0.02))
        L((-0.08, 0.02), (0.3, 0.32), (0.18, 0.9))
        L((-0.08, 0.02), (-0.38, 0.42), (-0.85, 0.36))
        L((0.08, -0.45), (0.42, -0.22), (0.66, -0.42))
        L((0.08, -0.45), (-0.36, -0.4), (-0.52, -0.08))
    elif kind == "bike":
        O(-0.6, 0.4, 0.36, outline=0, width=w)
        O(0.6, 0.4, 0.36, outline=0, width=w)
        L((-0.6, 0.4), (-0.2, -0.25), (0.42, -0.25), (0.6, 0.4))
        L((-0.2, -0.25), (0.05, 0.4), (-0.6, 0.4))
        L((0.05, 0.4), (0.42, -0.25))
        L((-0.38, -0.4), (-0.04, -0.4))
        L((0.42, -0.25), (0.36, -0.58), (0.62, -0.62))
    elif kind == "swim":
        O(0.42, -0.2, 0.17, fill=0)
        L((0.2, 0.02), (-0.75, 0.06))
        L((0.15, -0.05), (-0.2, -0.58), (-0.62, -0.36))
        for yy in (0.42, 0.78):
            L(*[(-0.9 + 0.1 * k, yy + 0.08 * math.sin(k * 1.2)) for k in range(19)])
    elif kind == "strength":
        L((-0.55, 0), (0.55, 0))
        for g in (-1, 1):
            B(g * 0.45, -0.55, g * 0.72, 0.55)
            B(g * 0.76, -0.32, g * 0.92, 0.32)
    elif kind == "hike":
        L((-0.95, 0.7), (-0.3, -0.65), (0.05, 0.05), (0.35, -0.3), (0.95, 0.7), (-0.95, 0.7))
        c.d.polygon([P(-0.3, -0.65), P(-0.5, -0.22), P(-0.3, -0.34), P(-0.1, -0.24)], fill=0)
    elif kind == "rest":
        O(0, 0, 0.72, fill=0)
        O(0.32, -0.22, 0.62, fill=255)
    elif kind == "cold":
        for a in (0, 60, 120):
            p, q = R.pol(cx, cy, s * 0.9, a), R.pol(cx, cy, s * 0.9, a + 180)
            c.d.line((p[0], p[1], q[0], q[1]), fill=0, width=w)
            for b in (a, a + 180):
                m = R.pol(cx, cy, s * 0.55, b)
                for d in (-35, 35):
                    t = R.pol(m[0], m[1], s * 0.3, b + d)
                    c.d.line((m[0], m[1], t[0], t[1]), fill=0, width=w)
    elif kind == "rain":
        O(-0.4, -0.25, 0.34, fill=0)
        O(0.05, -0.42, 0.44, fill=0)
        O(0.52, -0.2, 0.3, fill=0)
        B(-0.4, -0.25, 0.52, 0.1)
        for k in (-0.4, 0.05, 0.5):
            L((k, 0.35), (k - 0.16, 0.85))
    elif kind == "heat":
        O(0, 0, 0.42, fill=0)
        for a in range(0, 360, 45):
            p, q = R.pol(cx, cy, s * 0.6, a), R.pol(cx, cy, s * 0.95, a)
            c.d.line((p[0], p[1], q[0], q[1]), fill=0, width=w)


# ---------------------------------------------------------------- 271-284 motivation

def el_medal_row(c, node, box):
    """One medal per race, filled medals are personal bests."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    races = node["races"]
    cw = (x1 - x0) / len(races)
    r = min(cw / 2 - 14, (y1 - y0 - 48 - 20) / 2)
    for i, m in enumerate(races):
        cx, cy = x0 + cw * (i + 0.5), y0 + 20 + r
        for g, pat in ((-1, "hatched"), (1, "gray")):
            p = [(cx + g * r * 0.75, y0), (cx + g * r * 0.25, y0), (cx - g * r * 0.15, cy - r * 0.5), (cx + g * r * 0.35, cy - r * 0.5)]
            c.fill_poly(p, pat)
            c.d.polygon([(round(a), round(b)) for a, b in p], outline=0)
        best = bool(m.get("best"))
        c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=0 if best else 255, outline=0, width=3)
        c.d.ellipse((cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7), outline=255 if best else 0)
        size = 32 if c.tw(m["medal"], 32, True) < r * 1.5 else 24
        c.text(cx, cy - R.LINE[size] / 2 - 2, m["medal"], size, True, anchor="m", fill=255 if best else 0)
        c.text(cx, cy + r + 2, m["name"], 18, True, anchor="m", maxw=cw - 4)
        c.text(cx, cy + r + 24, m.get("sub", ""), 18, anchor="m", maxw=cw - 4)


def el_level_up(c, node, box):
    """A bar from the current level to the next one, pointed at the end."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, b, v = node["from"], node["to"], node["value"]
    u = " " + node["unit"] if node.get("unit") else ""
    bh = max(20, min(56, y1 - y0 - 106))
    by0 = y0 + (y1 - y0 - bh - 106) / 2 + 46
    by1 = by0 + bh
    xa, xb = x0 + 4, x1 - 36
    fx = lambda q: xa + (xb - xa) * (q - a) / (b - a)
    c.fill((xa, by0, fx(v), by1), "black")
    shape = [(xa, by0), (xb, by0), (x1 - 4, (by0 + by1) / 2), (xb, by1), (xa, by1), (xa, by0)]
    c.d.line(shape, fill=0, width=3)
    steps = node.get("steps", 5)
    for k in range(1, steps):
        x = fx(a + (b - a) * k / steps)
        c.d.line((x, by1, x, by1 + 7), fill=0, width=2)
    x = fx(v)
    c.d.polygon([(x - 9, by0 - 14), (x + 9, by0 - 14), (x, by0 - 2)], fill=0)
    c.text(x, by0 - 46, f"{v:,}{u}", 24, True, anchor="m", lo=x0, hi=x1)
    rest = f"{b - v:,}{u} to go"
    if c.tw(rest) < xb - x - 16:
        c.text((x + xb) / 2, (by0 + by1) / 2 - 13, rest, 18, anchor="m")
    c.text(xa, by1 + 8, node.get("level", ""), 24, True)
    c.text(xa, by1 + 37, f"{a:,}{u}", 18)
    c.text(x1 - 4, by1 + 8, node.get("next", ""), 24, True, anchor="r")
    c.text(x1 - 4, by1 + 37, f"{b:,}{u}", 18, anchor="r")


def el_fun_fact(c, node, box):
    """One surprising number in a black block, the explanation beside it."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    bw = (x1 - x0) * node.get("share", 0.32)
    c.d.rectangle((x0, y0, x0 + bw, y1), fill=0)
    cx, cy = x0 + bw / 2, (y0 + y1) / 2
    unit = node.get("unit")
    c.text(cx, cy - (52 if unit else 38), node["value"], 56, True, anchor="m", fill=255, maxw=bw - 12)
    if unit:
        c.text(cx, cy + 20, unit, 24, anchor="m", fill=255)
    tx, tw = x0 + bw + 22, x1 - x0 - bw - 22
    sub = c.wrap(node["sub"], 18, tw) if node.get("sub") else []
    for size in (32, 24, 18):
        lines = c.wrap(node["text"], size, tw, size == 32)
        if len(lines) * R.LINE[size] + 23 * len(sub) + (8 if sub else 0) <= y1 - y0:
            break
    else:
        c.warn.append("fun_fact: text does not fit")
    y = cy - (len(lines) * R.LINE[size] + 23 * len(sub) + (8 if sub else 0)) / 2
    for l in lines:
        c.text(tx, y, l, size, size == 32)
        y += R.LINE[size]
    y += 8
    for l in sub:
        c.text(tx, y, l, 18)
        y += 23


def el_year_in_numbers(c, node, box):
    """Large numbers in a grid, each with a unit and a small label."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    items = node["items"]
    cols = node.get("columns", 3)
    rows = math.ceil(len(items) / cols)
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    for i, it in enumerate(items):
        cx, top = x0 + cw * (i % cols + 0.5), y0 + ch * (i // cols)
        unit = " " + it["unit"] if it.get("unit") else ""
        full = lambda s: c.tw(it["value"], s, True) + c.tw(unit, 24)
        size = 56 if ch >= 88 and full(56) < cw - 16 else 32
        if R.LINE[size] + 23 > ch:
            c.warn.append("year_in_numbers: cells too low")
        y = top + (ch - R.LINE[size] - 23) / 2
        vx = cx - full(size) / 2
        c.text(vx, y - (10 if size == 56 else 4), it["value"], size, True)
        c.text(vx + c.tw(it["value"], size, True), y + (20 if size == 56 else 4), unit, 24)
        c.text(cx, y + R.LINE[size], it["label"], 18, anchor="m", maxw=cw - 8)
    for k in range(1, cols):
        c.vdots(x0 + cw * k, y0 + 6, y1 - 6, 4)
    for k in range(1, rows):
        c.hdots(x0 + 6, x1 - 6, y0 + ch * k, 4)


def el_around_the_world(c, node, box):
    """My distance laid along a famous route with its towns."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    total, v = node["total"], min(node["value"], node["total"])
    cy, amp = (y0 + y1) / 2, max(8, (y1 - y0) / 2 - 54)
    xa, xb = x0 + 34, x1 - 44
    P = lambda km: (xa + (xb - xa) * km / total, cy - amp * math.sin(km / total * math.pi * 3))
    _dotted(c, [P(total * k / 160) for k in range(161)], 6, 2)
    c.d.line([P(v * k / 120) for k in range(121)], fill=0, width=6, joint="curve")
    stops = node["stops"]
    for i, s in enumerate(stops):
        x, y = P(s["at"])
        up = y <= cy + 1 and 0 < i < len(stops) - 1
        c.d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=0 if s["at"] <= v else 255, outline=0, width=2)
        c.label(x, y - 34 if up else y + 11, s["name"], lo=x0, hi=x1)
    ex, ey = P(total)
    c.d.line((ex, ey - 8, ex, ey - 44), fill=0, width=2)
    c.d.polygon([(ex, ey - 44), (ex + 22, ey - 36), (ex, ey - 28)], fill=0)
    x, y = P(v)
    c.d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=255, outline=0, width=3)
    c.d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=0)
    rising = P(min(total, v + total / 50))[1] < y
    c.label(x + (2 if rising else -2), y - 40, node.get("text", f"you: {v:,} km"), anchor="r" if rising else "l", lo=x0, hi=x1, bold=True)


def el_stairs_climbed(c, node, box):
    """Metres climbed as towers with floors, filled up to my height."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    T = node["tower"]
    ratio = node["value"] / T["height"]
    count = min(5, max(1, math.ceil(ratio)))
    by, hh = y1 - 3, y1 - y0 - 38
    bw, gap = hh * 0.6, 24
    text = node.get("text", f"you: {node['value']:,} m")
    start = (x0 + x1) / 2 - (count * (bw + gap) - gap + c.tw(text, 18, True) + 24) / 2
    half = [(0.06, 0), (0.06, 0.38), (0.2, 0.38), (0.2, 0.66), (0.33, 0.66), (0.33, 0.86), (0.44, 0.86), (0.5, 1)]
    shape = half + [(1 - a, b) for a, b in reversed(half[:-1])]
    for i in range(count):
        f = max(0.0, min(1.0, ratio - i))
        ox = start + (bw + gap) * i
        pts = [(round(ox + bw * a), round(by - hh * b)) for a, b in shape]
        level = round(by - hh * f)
        mask = Image.new("L", (R.W, R.H), 0)
        md = ImageDraw.Draw(mask)
        md.polygon(pts, fill=255)
        md.rectangle((0, 0, R.W, level), fill=0)
        for yy in range(round(by) - 6, round(y0), -6):
            md.line((0, yy, R.W, yy), fill=0)
        c.img.paste(0, (0, 0), mask)
        c.d.line(pts + [pts[0]], fill=0, width=2)
        if 0 < f < 1 or i == count - 1:
            c.hdash(ox - 4, ox + bw + 14, level, 6, 4)
            c.text(ox + bw + 20, level - 13, text, 18, True)
    c.text(start + (count * (bw + gap) - gap) / 2, y0 - 2, f"{T['name']}, {T['height']} m", 18, anchor="m", lo=x0, hi=x1)


def el_calories_as_food(c, node, box):
    """Energy used as slices of pizza, eight slices to a pizza."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    n = node.get("slices_per_pizza", 8)
    slices = round(node["kcal"] / node["per_slice"])
    count = max(1, math.ceil(slices / n))
    r = min((x1 - x0) / count / 2 - 8, (y1 - y0) / 2 - 2)
    start = (x0 + x1) / 2 - (count - 1) * (r + 8)
    for p in range(count):
        cx, cy = start + p * 2 * (r + 8), (y0 + y1) / 2
        c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0)
        for s in range(n):
            a0, a1 = 360 * s / n, 360 * (s + 1) / n
            if p * n + s < slices:
                c.fill_poly(R.sector(cx, cy, 0, r * 0.84, a0, a1), "light")
                c.fill_poly(R.sector(cx, cy, r * 0.84, r, a0, a1), "black")
                for rr, da in ((0.36, 0.5), (0.64, 0.28), (0.66, 0.74)):
                    q = R.pol(cx, cy, r * rr, a0 + (a1 - a0) * da)
                    c.d.ellipse((q[0] - r * 0.07, q[1] - r * 0.07, q[0] + r * 0.07, q[1] + r * 0.07), fill=0)
            else:
                _dotted(c, [(cx, cy), R.pol(cx, cy, r, a0)], 5)
        for s in range(n):
            if p * n + s < slices or p * n + (s - 1) % n < slices:
                q = R.pol(cx, cy, r, 360 * s / n)
                c.d.line((cx, cy, q[0], q[1]), fill=255, width=5)
                c.d.line((cx, cy, q[0], q[1]), fill=0, width=1)


def el_first_time(c, node, box):
    """A card for something done for the first time."""
    x0, y0, x1, y1 = box
    c.d.rectangle(box, outline=0, width=3)
    tag = node.get("tag", "FIRST TIME")
    c.d.rectangle((x0, y0, x0 + c.tw(tag, 18, True) + 28, y0 + 30), fill=0)
    c.text(x0 + 14, y0 + 3, tag, 18, True, fill=255)
    r = min(66, (y1 - y0 - 30) / 2 - 12)
    cx, cy = x0 + 34 + r, (y0 + 30 + y1) / 2
    c.d.polygon([R.pol(cx, cy, r if k % 2 == 0 else r * 0.86, k * 360 / 28) for k in range(28)], fill=0)
    c.d.ellipse((cx - r * 0.66, cy - r * 0.66, cx + r * 0.66, cy + r * 0.66), fill=255)
    c.text(cx, cy - 24, node.get("mark", "1st"), 32, True, anchor="m")
    tx = cx + r + 34
    y = (y0 + y1) / 2 - (40 + 62 + 23 + 23) / 2
    c.text(tx, y, node["what"], 32, True, maxw=x1 - tx - 12)
    y += 44
    c.text(tx, y - 8, node["value"], 56, True)
    c.text(tx + c.tw(node["value"], 56, True), y + 22, " " + node.get("unit", ""), 24)
    y += 62
    x = tx
    for i, d in enumerate(node.get("details", [])):
        if i:
            c.d.ellipse((x + 9, y + 11, x + 14, y + 16), fill=0)
            x += 24
        c.text(x, y, d, 18)
        x += c.tw(d)
    if x > x1 - 8:
        c.warn.append("first_time: details too wide")
    c.text(tx, y + 23, node.get("date", ""), 18)


def el_comeback(c, node, box):
    """The level before the break, the break and the return as one line."""
    box = R.title(c, node, box)
    vals = node["values"]
    zero = [i for i, v in enumerate(vals) if not v]
    a, b = zero[0], zero[-1]
    before = sum(vals[:a]) / a
    unit = node.get("unit", "")
    chart = {"series": [{"values": vals}], "x": node.get("x"), "x_show": node.get("x_show"),
             "y": {"min": 0, "max": max(vals) * 1.5, "marks": [0, round(before)], "unit": unit}}

    def behind(fx, fy, plot):
        dx = (fx(1) - fx(0)) / 2
        c.fill((fx(a) - dx, plot[1], fx(b) + dx, plot[3]), "light")

    fx, fy, plot = _plot(c, chart, box, top=6, behind=behind)
    c.hdash(plot[0], plot[2], fy(before))
    ty = fy(max(vals)) - 28
    c.label(plot[0] + 10, ty, f"before the break: {before:.0f} {unit}", anchor="l")
    c.label((fx(a) + fx(b)) / 2, (fy(before) + plot[3]) / 2 - 12, node.get("break_text", f"{b - a + 1} weeks off"), bold=True)
    x, y = fx(len(vals) - 1), fy(vals[-1])
    c.d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=255, outline=0, width=3)
    c.label(plot[2] - 2, ty, f"now: {vals[-1]:.0f} {unit}, {100 * vals[-1] / before:.0f} %", anchor="r", bold=True)


def el_consistency_award(c, node, box):
    """Weeks in a row as a chain whose links grow, open links up to the record."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    done, rec = node["weeks"], node.get("record", node["weeks"])
    n = max(done, rec)
    rel = [0.5 + 0.5 * i / max(1, n - 1) for i in range(n)]
    s = min(y1 - y0 - 54, (x1 - x0 - 8) / (sum(1.3 * 0.7 * q for q in rel) + 1.3 * 0.3))
    cy = y0 + 27 + (y1 - y0 - 54) / 2
    x = (x0 + x1) / 2 - (sum(1.3 * 0.7 * q for q in rel) + 1.3 * 0.3 * rel[-1]) * s / 2
    marks = {done - 1: f"week {done}"}
    if rec > done:
        marks[rec - 1] = f"record {rec}"
    for i, q in enumerate(rel):
        lh, lw = s * q, s * q * 1.3
        if i < done:
            c.d.ellipse((x, cy - lh / 2, x + lw, cy + lh / 2), outline=0, width=max(3, round(lh * (0.24 if i == done - 1 else 0.13))))
        else:
            _dotted(c, [(x + lw / 2 + lw / 2 * math.cos(t / 20 * math.pi), cy + lh / 2 * math.sin(t / 20 * math.pi)) for t in range(41)], 4, 1)
        if i in marks:
            c.d.polygon([(x + lw / 2 - 6, cy - s / 2 - 9), (x + lw / 2 + 6, cy - s / 2 - 9), (x + lw / 2, cy - s / 2 - 1)], fill=0)
            c.label(x + lw / 2, y0 - 2, marks[i], lo=x0, hi=x1, bold=True)
        elif (i + 1) % node.get("every", 4) == 0:
            c.text(x + lw / 2, cy + s / 2 + 3, str(i + 1), 18, anchor="m")
        x += lw * 0.7


def el_earliest_latest(c, node, box):
    """The earliest and the latest start on a 24-hour axis, all other starts as stacked dots."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    ay, xa, xb = y1 - 26, x0 + 14, x1 - 14
    fx = lambda h: xa + (xb - xa) * h / 24
    c.d.line((xa, ay, xb, ay), fill=0, width=2)
    for h in range(0, 25, 3):
        c.d.line((fx(h), ay, fx(h), ay + 5), fill=0)
        if h % 6 == 0:
            c.text(fx(h), ay + 4, f"{h:02d}:00", 18, anchor="m", lo=x0, hi=x1)
    stack = {}
    for h in node.get("starts", []):
        k = int(h * 2)
        stack[k] = stack.get(k, 0) + 1
        px, py = fx((k + 0.5) / 2), ay - 8 - (stack[k] - 1) * 11
        c.d.ellipse((px - 4, py - 4, px + 4, py + 4), fill=0)
    if stack and max(stack.values()) * 11 + 8 > ay - y0 - 90:
        c.warn.append("earliest_latest: dot stacks reach the labels")
    for it, left in ((node["earliest"], True), (node["latest"], False)):
        x = fx(it["at"])
        c.d.line((x, y0 + 2, x, ay), fill=0, width=2)
        c.d.ellipse((x - 8, ay - 16, x + 8, ay), fill=255, outline=0, width=3)
        tx, an = (x + 10, "l") if left else (x - 10, "r")
        c.text(tx, y0 - 4, R.fmt(it["at"], "clock").zfill(5), 32, True, anchor=an)
        c.text(tx, y0 + 36, it["text"], 18, True, anchor=an)
        c.text(tx, y0 + 59, it.get("sub", ""), 18, anchor=an)


def el_weather_hero(c, node, box):
    """One card each for the coldest, wettest and hottest activity."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    items = node["items"]
    gap = 14
    cw = (x1 - x0 - gap * (len(items) - 1)) / len(items)
    top = y0 + max(0, (y1 - y0 - 172) / 2)
    for i, it in enumerate(items):
        bx = x0 + (cw + gap) * i
        c.d.rectangle((bx, y0, bx + cw, y1), outline=0, width=2)
        _icon(c, it["kind"], bx + cw - 44, top + 44, 30)
        c.text(bx + 14, top + 6, it["title"], 18, True)
        c.text(bx + 14, top + 28, it["value"], 56, True)
        if it.get("unit"):
            c.text(bx + 14 + c.tw(it["value"], 56, True), top + 58, " " + it["unit"], 24)
        c.hdots(bx + 14, bx + cw - 14, top + 104, 3)
        c.text(bx + 14, top + 110, it["text"], 18, maxw=cw - 24)
        c.text(bx + 14, top + 133, it.get("sub", ""), 18, maxw=cw - 24)


def el_this_day_in_history(c, node, box):
    """One row per earlier year: what I did on this date."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["years"]
    rh = min(48, (y1 - y0) / len(rows))
    if rh < 30:
        c.warn.append("this_day_in_history: rows too tight")
    lx = x0 + max(c.tw(str(r["year"]), 24, True) for r in rows) + 20
    c.d.line((lx, y0 + rh / 2, lx, y0 + rh * (len(rows) - 0.5)), fill=0, width=2)
    for i, r in enumerate(rows):
        cy = y0 + rh * (i + 0.5)
        c.text(x0, cy - 16, str(r["year"]), 24, True)
        c.d.ellipse((lx - 7, cy - 7, lx + 7, cy + 7), fill=0 if r.get("icon") else 255, outline=0, width=2)
        _icon(c, r.get("icon") or "rest", lx + 38, cy, 15)
        sw = c.tw(r["sub"]) + 16 if r.get("sub") else 0
        c.text(lx + 70, cy - 16, r["text"], 24, bool(r.get("highlight")), maxw=x1 - lx - 70 - sw)
        if sw:
            c.text(x1, cy - 12, r["sub"], 18, anchor="r")
        if i:
            c.hdots(lx + 18, x1, y0 + rh * i, 4)


def el_cheer(c, node, box):
    """One large short word, the 56 font enlarged by whole pixels, with rays around it."""
    x0, y0, x1, y1 = box
    sub = node.get("sub")
    h = y1 - y0 - (56 if sub else 0)
    im = _word(node["word"], 56)
    k = max(1, int(min((x1 - x0) * 0.74 / im.width, h * 0.5 / im.height)))
    big = im.resize((im.width * k, im.height * k), Image.NEAREST)
    cx, cy = (x0 + x1) / 2, y0 + h / 2
    c.img.paste(0, (round(cx - big.width / 2), round(cy - big.height / 2)), big)
    rx, ry = big.width / 2 + 30, big.height / 2 + 30
    for i, a in enumerate(range(0, 360, 12)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        d = 1 / math.hypot(ca / rx, sa / ry)
        e = d + (34 if i % 2 == 0 else 18)
        p, q = (cx + d * ca, cy + d * sa), (cx + e * ca, cy + e * sa)
        if x0 <= q[0] <= x1 and y0 <= q[1] <= y0 + h:
            c.d.line((p[0], p[1], q[0], q[1]), fill=0, width=4)
    if sub:
        c.text(cx, y1 - 48, sub, 32, anchor="m", maxw=x1 - x0)


# ---------------------------------------------------------------- 285-300 annotations and layout pieces

def el_callout(c, node, box):
    """Line chart with a text box that points at one data point."""
    box = R.title(c, node, box)
    fx, fy, (px0, py0, px1, py1) = _plot(c, node, box)
    co = node["callout"]
    x, y = fx(co["at"]), fy(node["series"][0]["values"][co["at"]])
    bw = min(310, (px1 - px0) * 0.45)
    lines = c.wrap(co["text"], 18, bw - 20)
    bh = 23 * len(lines) + 12
    left = x > (px0 + px1) / 2
    bx = px0 + 14 if left else px1 - 14 - bw
    by = py1 - bh - 10 if co.get("position") == "bottom" else py0 + 2
    c.d.line((bx + bw if left else bx, by + bh / 2, x, y), fill=0, width=2)
    c.d.ellipse((x - 9, y - 9, x + 9, y + 9), outline=0, width=3)
    c.d.rectangle((bx, by, bx + bw, by + bh), fill=255, outline=0, width=2)
    for i, l in enumerate(lines):
        c.text(bx + 10, by + 4 + 23 * i, l, 18, i == 0 and bool(co.get("bold_first")))


def el_bracket_compare(c, node, box):
    """Bars in two groups, a bracket over each and the difference written between them."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vals, G, unit = node["values"], node["groups"], node.get("unit", "")
    ticks = node.get("marks", [0, max(vals)])
    px0, py0, px1, py1 = x0 + max(c.tw(str(t)) for t in ticks) + 8, y0 + 40, x1 - 4, y1 - 26
    band = (px1 - px0) / len(vals)
    fx = lambda i: px0 + band * (i + 0.5)
    fy = lambda v: py1 - (py1 - py0 - 8) * v / max(max(vals), ticks[-1])
    for t in ticks:
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, str(t), anchor="r")
    mids, means = [], []
    for k, g in enumerate(G):
        part = vals[g["from"]:g["to"] + 1]
        means.append(sum(part) / len(part))
        for i in range(g["from"], g["to"] + 1):
            b = (fx(i) - band * 0.33, fy(vals[i]), fx(i) + band * 0.33, py1)
            c.fill(b, g.get("pattern", ("gray", "black")[k % 2]))
            c.d.rectangle([round(q) for q in b], outline=0)
            if node.get("x"):
                c.text(fx(i), py1 + 3, node["x"][i], anchor="m")
        xa, xb = fx(g["from"]) - band * 0.4, fx(g["to"]) + band * 0.4
        c.d.line((xa, py0 + 2, xa, py0 - 8, xb, py0 - 8, xb, py0 + 2), fill=0, width=2)
        c.d.line(((xa + xb) / 2, py0 - 8, (xa + xb) / 2, py0 - 14), fill=0, width=2)
        mids.append((xa + xb) / 2)
        c.text((xa + xb) / 2, y0 - 2, f"{g.get('name', '')} avg {means[-1]:.0f} {unit}".strip(), 18, anchor="m")
    c.d.line((px0, py1, px1, py1), fill=0)
    d = means[1] - means[0]
    t = ("+" if d >= 0 else "−") + f"{abs(d):.0f} {unit}"
    mx, w = (mids[0] + mids[1]) / 2, c.tw(t, 24, True)
    c.d.rectangle((mx - w / 2 - 10, y0 - 5, mx + w / 2 + 10, y0 + 27), fill=0)
    c.text(mx, y0 - 5, t, 24, True, anchor="m", fill=255)


def el_shade_weekends(c, node, box):
    """Line chart over days with light bands behind Saturday and Sunday."""
    box = R.title(c, node, box)
    first = node.get("first_weekday", 0)
    pat = node.get("pattern", "light")

    def behind(fx, fy, plot):
        dx = (fx(1) - fx(0)) / 2
        for i in range(len(node["series"][0]["values"])):
            if (first + i) % 7 >= 5:
                c.fill((max(plot[0], fx(i) - dx), plot[1], min(plot[2], fx(i) + dx), plot[3]), pat)

    _plot(c, node, box, top=28, behind=behind)

    def swatch(x, y):
        c.fill((x + 2, y - 7, x + 24, y + 7), pat)
        c.d.rectangle((x + 2, y - 7, x + 24, y + 7), outline=0)
    R.legend(c, [(node.get("legend", "weekend"), swatch)], box)


def _person(c, x, y, dotted):
    head = [(x + 5 * math.cos(t / 8 * math.pi), y - 7 + 5 * math.sin(t / 8 * math.pi)) for t in range(17)]
    body = [(x - 9, y + 10), (x - 9, y + 4), (x - 5, y), (x + 5, y), (x + 9, y + 4), (x + 9, y + 10)]
    if dotted:
        c.d.polygon(head, fill=255, outline=0)
        c.d.polygon(body, fill=255, outline=0)
    else:
        c.d.polygon(head, fill=0)
        c.d.polygon(body, fill=0)


def el_reference_person(c, node, box):
    """My line and a second, dotted line for an earlier me."""
    box = R.title(c, node, box)
    rows = node["series"]
    rows[1].setdefault("style", "dotted")
    right = max(c.tw(r["name"], 18, k == 0) for k, r in enumerate(rows)) + 44
    fx, fy, plot = _plot(c, node, box, top=10, right=right)
    ly = _end_y(rows, fy, plot[1] + 4, plot[3] - 12)
    for k, r in enumerate(rows):
        x = fx(len(r["values"]) - 1)
        _person(c, x + 22, ly[k], k > 0)
        c.text(x + 38, ly[k] - 13, r["name"], 18, k == 0)
    for m in node.get("gap", []):
        i = m["at"]
        ya, yb = fy(rows[0]["values"][i]), fy(rows[1]["values"][i])
        c.d.line((fx(i), ya + 5, fx(i), yb - 4), fill=0)
        c.label(fx(i) + 6, (ya + yb) / 2 - 12, m["text"], anchor="l", bold=True)


def el_zoom_inset(c, node, box):
    """A chart with a marked window and that window enlarged beside it."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    z, vals = node["zoom"], node["series"][0]["values"]
    a, b = z["from"], z["to"]
    split = x0 + (x1 - x0) * 0.6
    fx, fy, plot = _plot(c, node, (x0, y0, split, y1))
    seg = vals[a:b + 1]
    lo, hi = min(seg), max(seg)
    r = (fx(a) - 4, max(plot[1], fy(hi) - 7), fx(b) + 4, min(plot[3], fy(lo) + 7))
    c.d.rectangle(r, outline=0, width=2)
    ix0, iy0, ix1, iy1 = split + 44, y0 + 2, x1 - 2, y1 - 2
    _dotted(c, [(r[2], r[1]), (ix0, iy0)], 4)
    _dotted(c, [(r[2], r[3]), (ix0, iy1)], 4)
    c.d.rectangle((ix0, iy0, ix1, iy1), fill=255, outline=0, width=2)
    c.text(ix0 + 10, iy0 + 3, z.get("text", ""), 18, maxw=ix1 - ix0 - 16)
    gx = lambda i: ix0 + 22 + (ix1 - ix0 - 44) * (i - a) / (b - a)
    gy = lambda v: iy1 - 34 - (iy1 - iy0 - 34 - 62) * (v - lo) / ((hi - lo) or 1)
    pts = [(gx(i), gy(vals[i])) for i in range(a, b + 1)]
    c.d.line(pts, fill=0, width=3, joint="curve")
    for p in pts:
        c.d.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=0)
    top = seg.index(hi)
    c.d.ellipse((pts[top][0] - 9, pts[top][1] - 9, pts[top][0] + 9, pts[top][1] + 9), outline=0, width=2)
    c.text(pts[top][0], pts[top][1] - 34, R.fmt(hi, node.get("y", {}).get("format")), 18, True, anchor="m", lo=ix0 + 6, hi=ix1 - 6)
    c.d.line((ix0 + 10, iy1 - 28, ix1 - 10, iy1 - 28), fill=0)
    if node.get("x"):
        c.text(ix0 + 10, iy1 - 26, node["x"][a], 18)
        c.text(ix1 - 10, iy1 - 26, node["x"][b], 18, anchor="r")


def el_legend_inline(c, node, box):
    """Several lines, each named at its right end instead of in a legend."""
    box = R.title(c, node, box)
    rows = node["series"]
    right = max(c.tw(r["name"], 18, True) for r in rows) + 22
    fx, fy, plot = _plot(c, node, box, right=right)
    ly = _end_y(rows, fy, plot[1] + 4, plot[3] - 12)
    for k, r in enumerate(rows):
        x, y = fx(len(r["values"]) - 1), fy(r["values"][-1])
        c.d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=0)
        c.d.line((x + 5, y, x + 12, ly[k]), fill=0)
        c.text(x + 16, ly[k] - 13, r["name"], 18, True)


def el_footnote(c, node, box):
    """Any element with a small line below it for the source or a caveat."""
    x0, y0, x1, y1 = box
    lines = c.wrap(node["note"], 18, x1 - x0 - 4)
    fh = 23 * len(lines) + 8
    _child(c, node["child"], (x0, y0, x1, y1 - fh - 2))
    c.d.line((x0, y1 - fh + 3, x0 + 90, y1 - fh + 3), fill=0)
    for i, l in enumerate(lines):
        c.text(x0, y1 - fh + 6 + 23 * i, l, 18)


def el_divider_label(c, node, box):
    """A horizontal rule with a word in it, optionally with the section below."""
    x0, y0, x1, y1 = box
    child = node.get("child")
    y = y0 + 13 if child else (y0 + y1) / 2
    t, right = node["text"], node.get("right")
    w = c.tw(t, 18, True)
    tx = (x0 + x1) / 2 - w / 2 if node.get("align") == "middle" else x0 + 28
    end = x1 - (c.tw(right) + 10 if right else 0)
    for xa, xb in ((x0, tx - 10), (tx + w + 10, end)):
        c.d.line((xa, y, xb, y), fill=0, width=2)
    c.text(tx, y - 13, t, 18, True)
    if right:
        c.text(x1, y - 13, right, 18, anchor="r")
    if child:
        _child(c, child, (x0, y0 + 30, x1, y1))


def el_icon_row(c, node, box):
    """A row of drawn sport symbols, each with a line above and below."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    items = node["items"]
    cw = (x1 - x0) / len(items)
    s = min(cw / 2 - 14, (y1 - y0 - 30 - 50) / 2)
    cy = y0 + 32 + (y1 - y0 - 30 - 50) / 2
    for i, it in enumerate(items):
        cx = x0 + cw * (i + 0.5)
        if i:
            c.vdots(x0 + cw * i, y0 + 4, y1 - 4, 4)
        w = c.tw(it["text"], 18, True)
        if it.get("highlight"):
            c.d.rectangle((cx - w / 2 - 8, y0 + 2, cx + w / 2 + 8, y0 + 25), fill=0)
        c.text(cx, y0, it["text"], 18, True, anchor="m", fill=255 if it.get("highlight") else 0)
        _icon(c, it["icon"], cx, cy, s)
        c.text(cx, y1 - 46, it.get("name", ""), 18, anchor="m", maxw=cw - 6)
        c.text(cx, y1 - 24, it.get("sub", ""), 18, True, anchor="m", maxw=cw - 6)


def el_badge(c, node, box):
    """A small framed word in a corner of any element."""
    x0, y0, x1, y1 = box
    _child(c, node["child"], box)
    t, corner = node["word"], node.get("corner", "top right")
    w = c.tw(t, 18, True) + 20
    bx = x1 - w - 2 if "right" in corner else x0 + 2
    by = y0 + 2 if "top" in corner else y1 - 30
    inv = node.get("inverted")
    c.d.rectangle((bx - 3, by - 3, bx + w + 3, by + 31), fill=255)
    c.d.rectangle((bx, by, bx + w, by + 28), fill=0 if inv else 255, outline=0, width=2)
    c.text(bx + 10, by + 1, t, 18, True, fill=255 if inv else 0)


def el_two_page(c, node, box):
    """One page of an answer with a foot line: page, dots, and what the button shows next."""
    x0, y0, x1, y1 = box
    _child(c, node["child"], (x0, y0, x1, y1 - 36))
    y = y1 - 30
    c.d.line((x0, y, x1, y), fill=0, width=2)
    p, n = node["page"], node["pages"]
    c.text(x0, y + 5, f"Page {p} of {n}", 18, True)
    cx = (x0 + x1) / 2 - (n - 1) * 11
    for k in range(n):
        q = (cx + 22 * k - 6, y + 11, cx + 22 * k + 6, y + 23)
        c.d.ellipse(q, fill=0 if k == p - 1 else 255, outline=0, width=2)
    more = p < n
    c.text(x1 - 22, y + 5, node.get("next" if more else "back", ""), 18, anchor="r")
    ax = x1 - 14
    c.d.polygon([(ax, y + 9), (ax + 12, y + 17), (ax, y + 25)] if more else [(ax + 12, y + 9), (ax, y + 17), (ax + 12, y + 25)], fill=0)


def el_sidebar_note(c, node, box):
    """Any element with a narrow column for a remark beside it."""
    x0, y0, x1, y1 = box
    sw = (x1 - x0) * node.get("share", 0.27)
    sx = x1 - sw
    _child(c, node["child"], (x0, y0, sx - 16, y1))
    c.d.line((sx, y0 + 2, sx, y1 - 2), fill=0, width=3)
    y = y0
    if node.get("title", "NOTE"):
        c.text(sx + 14, y, node.get("title", "NOTE"), 18, True)
        y += 26
    for l in c.wrap(node["note"], 18, sw - 16):
        if y + 23 > y1 + 4:
            c.warn.append("sidebar_note: text does not fit")
            break
        c.text(sx + 14, y, l, 18)
        y += 23


def el_key_value_rows(c, node, box):
    """Label on the left, value on the right, a dotted line between them."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows, cols = node["rows"], node.get("columns", 1)
    per = math.ceil(len(rows) / cols)
    size = R.SIZE[node.get("size", "normal")]
    gap = 44
    cw = (x1 - x0 - gap * (cols - 1)) / cols
    rh = min(R.LINE[size] + 12, (y1 - y0) / per)
    if rh < R.LINE[size]:
        c.warn.append("key_value_rows: rows too tight")
    for i, r in enumerate(rows):
        bx, y = x0 + (cw + gap) * (i // per), y0 + rh * (i % per) + (rh - R.LINE[size]) / 2
        bold = bool(r.get("highlight"))
        c.text(bx, y, r["label"], size, bold)
        c.text(bx + cw, y, r["value"], size, True, anchor="r")
        xa, xb = bx + c.tw(r["label"], size, bold) + 8, bx + cw - c.tw(r["value"], size, True) - 8
        for x in range(round(xa), round(xb), 7):
            c.d.rectangle((x, y + size + 1, x + 1, y + size + 2), fill=0)


def el_caption(c, node, box):
    """Any element with a short centred line directly below it."""
    x0, y0, x1, y1 = box
    _child(c, node["child"], (x0, y0, x1, y1 - 28))
    w = c.tw(node["text"])
    c.text((x0 + x1) / 2, y1 - 24, node["text"], 18, anchor="m", maxw=x1 - x0, lo=x0)
    for g in (-1, 1):
        xa = (x0 + x1) / 2 + g * (w / 2 + 10)
        if x0 < xa + g * 24 < x1:
            c.d.line((xa, y1 - 11, xa + g * 24, y1 - 11), fill=0)


def el_empty_state(c, node, box):
    """A placeholder for a field without data: dashed frame, sign and the reason."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    c.hdash(x0, x1, y0 + 1)
    c.hdash(x0, x1, y1 - 1)
    for x in (x0 + 1, x1 - 1):
        for y in range(round(y0), round(y1), 13):
            c.d.line((x, y, x, min(y + 8, y1)), fill=0, width=2)
    lines = c.wrap(node["reason"], 18, x1 - x0 - 32)
    r = 22 if y1 - y0 >= 23 * len(lines) + 98 else 0
    cx = (x0 + x1) / 2
    y = (y0 + y1) / 2 - (2 * r + (10 if r else 0) + 32 + 23 * len(lines)) / 2
    if r:
        c.d.ellipse((cx - r, y, cx + r, y + 2 * r), outline=0, width=3)
        c.d.line((cx - r * 0.7, y + r * 1.7, cx + r * 0.7, y + r * 0.3), fill=0, width=3)
        y += 2 * r + 10
    c.text(cx, y, node["what"], 24, True, anchor="m", maxw=x1 - x0 - 16)
    for i, l in enumerate(lines):
        c.text(cx, y + 32 + 23 * i, l, 18, anchor="m")


def el_stamp(c, node, box):
    """Any element with a rotated, framed word across it."""
    x0, y0, x1, y1 = box
    _child(c, node["child"], box)
    for size in (56, 32, 24):
        im = _word(node["word"], size)
        pad = size // 3
        w, h = im.width + 2 * pad + 12, im.height + 2 * pad + 12
        if w * 0.98 + h * 0.3 < x1 - x0 and h + w * 0.26 < (y1 - y0) * 0.72:
            break
    st = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(st)
    d.rectangle((0, 0, w - 1, h - 1), outline=255, width=4)
    d.rectangle((7, 7, w - 8, h - 8), outline=255, width=1)
    st.paste(255, (pad + 6, pad + 6), im)
    st = st.rotate(node.get("angle", 12), expand=True, resample=Image.NEAREST)
    px = round(min(max(x0 + 4, (x0 + x1) / 2 + (x1 - x0) * node.get("dx", 0) - st.width / 2), x1 - 4 - st.width))
    py = round(min(max(y0 + 4, (y0 + y1) / 2 + (y1 - y0) * node.get("dy", 0) - st.height / 2), y1 - 4 - st.height))
    c.img.paste(255, (px, py), st.filter(ImageFilter.MaxFilter(7)))
    c.img.paste(0, (px, py), st)


ELEMENTS = {"medal_row": el_medal_row, "level_up": el_level_up, "fun_fact": el_fun_fact, "year_in_numbers": el_year_in_numbers,
            "around_the_world": el_around_the_world, "stairs_climbed": el_stairs_climbed, "calories_as_food": el_calories_as_food,
            "first_time": el_first_time, "comeback": el_comeback, "consistency_award": el_consistency_award,
            "earliest_latest": el_earliest_latest, "weather_hero": el_weather_hero, "this_day_in_history": el_this_day_in_history,
            "cheer": el_cheer, "callout": el_callout, "bracket_compare": el_bracket_compare, "shade_weekends": el_shade_weekends,
            "reference_person": el_reference_person, "zoom_inset": el_zoom_inset, "legend_inline": el_legend_inline,
            "footnote": el_footnote, "divider_label": el_divider_label, "icon_row": el_icon_row, "badge": el_badge,
            "two_page": el_two_page, "sidebar_note": el_sidebar_note, "key_value_rows": el_key_value_rows, "caption": el_caption,
            "empty_state": el_empty_state, "stamp": el_stamp}


# ---------------------------------------------------------------- example specs (numbers made up)

def _session_hr():
    """Heart rate per minute of an interval session: warm-up, 5 x (4 min hard, 3 min easy), cool-down."""
    hr = [round(118 + 2.4 * m) for m in range(10)]
    for rep in range(5):
        hr += [158 + 2 * rep + 4 * j for j in range(4)] + [150, 142, 138]
    return hr + [150, 140, 132, 126, 122]


_STARTS = [6.6, 6.7, 6.9, 7.1, 7.2, 7.2, 7.3, 7.4, 7.6, 7.7, 8.2, 9.4, 10.1, 11.3, 12.2, 12.4, 13.1, 15.2, 16.3, 16.6,
           17.1, 17.2, 17.4, 17.6, 17.7, 17.8, 17.9, 18.1, 18.1, 18.2, 18.3, 18.4, 18.6, 18.6, 18.7, 18.8, 18.9, 19.1, 19.2, 19.3, 19.6, 20.2]
_WEEKS = ["W36", "W37", "W38", "W39", "W40", "W41", "W42", "W43", "W44", "W45", "W46", "W47"]

SPECS = [
    (271, "medal_row", {
        "question": "Which races did I do?", "frame": RUN("19:40"),
        "header": {"label": "RACES 2026", "title": "Five races, two personal bests"},
        "content": {"element": "medal_row", "races": [
            {"medal": "10K", "name": "Spring 10 km", "sub": "52:48, 22 Mar"},
            {"medal": "HM", "name": "City half", "sub": "1:54:10, 26 Apr", "best": True},
            {"medal": "5K", "name": "Park 5 km", "sub": "24:31, 14 Jun", "best": True},
            {"medal": "10K", "name": "Summer night", "sub": "53:20, 18 Jul"},
            {"medal": "HM", "name": "Autumn half", "sub": "1:56:02, 11 Oct"}]},
        "sentence": "Black medals are personal bests: the half and the 5 km."}),
    (272, "level_up", {
        "question": "How far to the next 500 km?", "frame": RUN("19:40"),
        "header": {"label": "DISTANCE THIS YEAR", "title": "128 km to the next 500"},
        "content": {"element": "level_up", "from": 1000, "to": 1500, "value": 1372, "unit": "km", "steps": 5,
                    "level": "Level 2", "next": "Level 3"},
        "sentence": "At 25 km a week you reach 1,500 km in about five weeks."}),
    (273, "fun_fact", {
        "question": "Tell me something I do not know.", "frame": RUN("20:05"),
        "header": {"label": "DID YOU KNOW", "title": "Five and a half days of running"},
        "content": {"element": "fun_fact", "value": "133", "unit": "hours",
                    "text": "You have spent 133 hours running this year.",
                    "sub": "That is five and a half full days and nights on your feet, spread over 172 runs."},
        "sentence": "Most of it, 121 hours, was at an easy pace."}),
    (274, "year_in_numbers", {
        "question": "Give me my year in review.", "frame": RUN("20:05"),
        "header": {"label": "YOUR 2026 SO FAR", "title": "172 runs, 8 km on average"},
        "content": {"element": "year_in_numbers", "columns": 3, "items": [
            {"value": "1,372", "unit": "km", "label": "distance"}, {"value": "172", "label": "runs"},
            {"value": "133", "unit": "h", "label": "time on your feet"}, {"value": "9,840", "unit": "m", "label": "climbed"},
            {"value": "5", "label": "races"}, {"value": "19", "label": "weeks in a row, best streak"}]}}),
    (275, "around_the_world", {
        "question": "How far along the Camino would I be?", "frame": RUN("19:40"),
        "header": {"label": "CAMINO DE SANTIAGO, 780 km, SINCE 1 JULY", "title": "520 km: past Leon, 260 km to Santiago"},
        "content": {"element": "around_the_world", "total": 780, "value": 520, "text": "you: 520 km", "stops": [
            {"name": "Saint-Jean", "at": 0}, {"name": "Pamplona", "at": 68}, {"name": "Burgos", "at": 290},
            {"name": "Leon", "at": 470}, {"name": "Sarria", "at": 665}, {"name": "Santiago", "at": 780}]},
        "sentence": "At 26 km a week you would walk into Santiago in ten weeks."}),
    (276, "stairs_climbed", {
        "question": "How high have I climbed?", "frame": RUN("19:40"),
        "header": {"label": "CLIMBED IN NOVEMBER", "title": "1,240 m: one and a half Burj Khalifas"},
        "content": {"columns": [
            {"weight": 3, "element": "stairs_climbed", "value": 1240, "tower": {"name": "Burj Khalifa", "height": 828}},
            {"weight": 2, "element": "number", "title": "As floors", "value": "413", "sub": "at 3 m per floor"}]},
        "sentence": "Most of it came from the two hill runs, 380 m each."}),
    (277, "calories_as_food", {
        "question": "What did I burn today?", "frame": BIKE("16:30", 34),
        "header": {"label": "ENERGY USED TODAY", "title": "2,700 kcal active: ten slices of pizza"},
        "content": {"columns": [
            {"weight": 3, "element": "calories_as_food", "kcal": 2700, "per_slice": 270, "slices_per_pizza": 8},
            {"weight": 2, "element": "number", "title": "Active energy", "value": "10", "unit": "slices", "sub": "270 kcal per slice"}]},
        "sentence": "The 3 h ride alone was worth seven of them."}),
    (278, "first_time", {
        "question": "(shown by the device after the ride)", "frame": BIKE("15:10", 30),
        "header": {"label": "NEW FOR YOU"},
        "content": {"element": "first_time", "what": "First ride over 100 km", "value": "104.6", "unit": "km",
                    "details": ["4:12 h", "24.9 km/h", "860 m climbing"], "date": "Saturday, 6 June"},
        "sentence": "Your longest ride before today was 92 km in May."}),
    (279, "comeback", {
        "question": "How is my comeback going?", "frame": RUN("19:40"),
        "header": {"label": "KM PER WEEK, 17 WEEKS", "title": "Back at 78 % of your old volume"},
        "content": {"element": "comeback", "unit": "km", "break_text": "6 weeks off",
                    "values": [30, 32, 34, 31, 33, 0, 0, 0, 0, 0, 0, 6, 10, 14, 17, 21, 25],
                    "x": ["Aug", "", "", "", "", "Sep", "", "", "", "", "Oct", "", "", "", "Nov", "", ""], "x_show": [0, 5, 10, 14]},
        "sentence": "Six weeks off, six weeks back. Add no more than 3 km a week."}),
    (280, "consistency_award", {
        "question": "How consistent am I?", "frame": RUN("19:40"),
        "header": {"label": "WEEKS WITH AT LEAST THREE RUNS", "title": "14 weeks in a row"},
        "content": {"element": "consistency_award", "weeks": 14, "record": 19, "every": 4},
        "sentence": "Five more weeks and you equal your record of 19 from spring."}),
    (281, "earliest_latest", {
        "question": "When did I get up earliest for a run?", "frame": RUN("19:40"),
        "header": {"label": "START TIMES 2026", "title": "From 05:12 in June to 21:48 in October"},
        "content": {"element": "earliest_latest", "starts": _STARTS,
                    "earliest": {"at": 5.2, "text": "Tuesday, 16 June", "sub": "14 km before a flight"},
                    "latest": {"at": 21.8, "text": "Thursday, 22 October", "sub": "6 km after a late shift"}},
        "sentence": "Most of your runs start between 17:00 and 19:30."}),
    (282, "weather_hero", {
        "question": "What was my toughest weather?", "frame": RUN("19:40"),
        "header": {"label": "WEATHER EXTREMES 2026", "title": "From −6° to 31°, and one soaking"},
        "content": {"element": "weather_hero", "items": [
            {"kind": "cold", "title": "COLDEST", "value": "−6°", "text": "14 km long run", "sub": "Sunday, 11 January"},
            {"kind": "rain", "title": "WETTEST", "value": "19", "unit": "mm", "text": "10 km in steady rain", "sub": "Saturday, 3 October"},
            {"kind": "heat", "title": "HOTTEST", "value": "31°", "text": "8 km easy at 18:30", "sub": "Sunday, 9 August"}]},
        "sentence": "The cold one was also your slowest long run, 6:25 /km."}),
    (283, "this_day_in_history", {
        "question": "What happened today?", "frame": RUN("07:10", 71),
        "header": {"label": "20 NOVEMBER IN EARLIER YEARS", "title": "Four years ago: your first 5 km"},
        "content": {"element": "this_day_in_history", "years": [
            {"year": 2025, "icon": "run", "text": "9 km easy in the rain", "sub": "5:52 /km"},
            {"year": 2024, "icon": "bike", "text": "Indoor ride, 50 minutes", "sub": "22 km"},
            {"year": 2023, "text": "Rest day, down with a cold"},
            {"year": 2022, "icon": "run", "text": "First 5 km without a walking break", "sub": "34:10", "highlight": True}]}}),
    (284, "cheer", {
        "question": "(shown after a race)", "frame": RUN("12:05", 22), "fullscreen": True,
        "header": {"label": "CITY HALF MARATHON", "right": "Sunday, 26 April"},
        "content": {"element": "cheer", "word": "BRAVO", "sub": "1:54:10, a personal best by 1:50"},
        "sentence": "Your old best was 1:56:00. Rest today, an easy 5 km on Tuesday."}),
    (285, "callout", {
        "question": "Why was my resting heart rate up this week?", "frame": RUN("07:10", 68),
        "header": {"label": "RESTING HR, 14 DAYS", "title": "One spike, and back to normal"},
        "content": {"element": "callout",
                    "series": [{"values": [48, 47, 48, 49, 48, 47, 48, 48, 49, 48, 54, 52, 50, 49], "points": True}],
                    "x": ["7", "8", "9", "10", "11", "12", "13", "14", "15", "16", "17", "18", "19", "20 Nov"],
                    "y": {"min": 45, "max": 61, "marks": [46, 50, 54], "unit": "bpm"},
                    "callout": {"at": 10, "text": "Tuesday, 54 bpm: the morning after late intervals and 5:40 h of sleep"}},
        "sentence": "54 on Tuesday, 49 today: you have recovered."}),
    (286, "bracket_compare", {
        "question": "Am I running more than a month ago?", "frame": RUN("19:40"),
        "header": {"label": "KM PER WEEK, 8 WEEKS", "title": "5 km more per week than a month ago"},
        "content": {"element": "bracket_compare", "unit": "km", "values": [20, 22, 19, 23, 24, 26, 27, 27], "marks": [0, 10, 20, 30],
                    "x": ["W39", "W40", "W41", "W42", "W43", "W44", "W45", "W46"],
                    "groups": [{"from": 0, "to": 3, "name": "before:"}, {"from": 4, "to": 7, "name": "last 4 weeks:"}]},
        "sentence": "From 21 to 26 km on average. That is enough, hold it for now."}),
    (287, "shade_weekends", {
        "question": "Do I sleep differently at weekends?", "frame": RUN("07:10", 70),
        "header": {"label": "SLEEP, 3 WEEKS", "title": "Almost an hour longer at weekends"},
        "content": {"element": "shade_weekends", "first_weekday": 0,
                    "series": [{"values": [6.5, 6.7, 6.4, 6.8, 6.6, 7.4, 7.6, 6.6, 6.5, 6.8, 6.4, 6.7, 7.5, 7.7, 6.7, 6.4, 6.6, 6.8, 6.5, 7.3, 7.5],
                                "points": True}],
                    "x": ["Mon 26 Oct"] + [""] * 6 + ["Mon 2 Nov"] + [""] * 6 + ["Mon 9 Nov"] + [""] * 6, "x_show": [0, 7, 14],
                    "y": {"min": 6, "max": 8, "marks": [6, 7, 8], "format": "{:.0f}", "unit": "h"}},
        "sentence": "6:36 h on working days, 7:30 h on Saturday and Sunday."}),
    (288, "reference_person", {
        "question": "Am I ahead of last year?", "frame": RUN("19:40"),
        "header": {"label": "KM PER WEEK, LAST 12 WEEKS", "title": "6 km a week ahead of last year's you"},
        "content": {"element": "reference_person", "x": _WEEKS, "x_show": [0, 3, 6, 9, 11],
                    "y": {"min": 10, "max": 28, "marks": [10, 20], "unit": "km"},
                    "series": [{"name": "you", "values": [18, 20, 19, 22, 21, 23, 24, 22, 25, 24, 26, 25]},
                               {"name": "you last year", "values": [14, 13, 15, 16, 14, 17, 16, 18, 17, 19, 18, 19]}],
                    "gap": [{"at": 6, "text": "+8"}]},
        "sentence": "Same autumn, same routes: 25 km now, 19 km then."}),
    (289, "zoom_inset", {
        "question": "How hard was the last interval?", "frame": RUN("18:55", 38),
        "header": {"label": "HEART RATE, 5 × 4 MIN", "title": "Last interval: HR peaked at 178"},
        "content": {"element": "zoom_inset", "series": [{"values": _session_hr()}],
                    "x": [f"{m} min" for m in range(50)], "x_show": [0, 10, 20, 30, 40],
                    "y": {"min": 110, "max": 185, "marks": [120, 150, 180], "unit": "bpm"},
                    "zoom": {"from": 37, "to": 42, "text": "Interval 5, enlarged"}},
        "sentence": "Each interval ended 2 beats higher than the one before."}),
    (290, "legend_inline", {
        "question": "How have my hours per sport changed?", "frame": TRI("20:15"),
        "header": {"label": "HOURS PER WEEK, 10 WEEKS", "title": "Bike hours climb, swimming stays flat"},
        "content": {"element": "legend_inline", "x": ["W24", "W25", "W26", "W27", "W28", "W29", "W30", "W31", "W32", "W33"],
                    "y": {"min": 0, "max": 6.5, "marks": [0, 2, 4, 6], "format": "{:.0f}", "unit": "h"},
                    "series": [{"name": "Bike", "values": [3.0, 3.5, 3.5, 4.0, 4.5, 4.0, 5.0, 5.5, 5.5, 6.0]},
                               {"name": "Run", "values": [2.5, 2.5, 3.0, 2.5, 3.0, 3.0, 2.5, 3.0, 3.5, 3.0], "style": "thin"},
                               {"name": "Swim", "values": [2.0, 1.5, 2.0, 2.0, 1.5, 2.0, 2.0, 1.5, 2.0, 2.0], "style": "dotted"}]},
        "sentence": "The bike doubled from 3 to 6 hours, swimming stayed at about 2."}),
    (291, "footnote", {
        "question": "How was my sleep this week?", "frame": RUN("07:10", 66),
        "header": {"label": "SLEEP, 7 NIGHTS", "title": "6:48 h on average over five nights"},
        "content": {"element": "footnote", "note": "Wed and Thu: watch not worn. These two nights are not in the average.",
                    "child": {"element": "bars", "values": [7.0, 6.5, None, None, 6.9, 7.1, 6.5], "missing": [2, 3], "show_values": True,
                              "value_format": "h:mm", "x": ["Sat", "Sun", "Mon", "Tue", "Wed", "Thu", "Fri"],
                              "y": {"min": 5, "max": 8, "marks": [5, 6, 7, 8], "unit": "h"}}},
        "sentence": "Steady, but about 40 minutes short of your 7:30 h goal."}),
    (292, "divider_label", {
        "question": "What is left this week and what comes next?", "frame": RUN("19:40"),
        "header": {"label": "TRAINING PLAN", "title": "One easy run left, then a step up"},
        "content": {"gap": 6, "rows": [
            {"element": "divider_label", "text": "THIS WEEK", "right": "18 of 25 km", "child": {"element": "list", "size": "small", "points": [
                {"sign": "check", "text": "Tue 6 km easy, Thu 12 km with 4 × 1 km at 5:00 /km"},
                {"sign": "open", "text": "Sat 7 km easy, best between 15:00 and 17:00"}]}},
            {"element": "divider_label", "text": "NEXT WEEK", "right": "27 km planned", "child": {"element": "list", "size": "small", "points": [
                {"sign": "open", "text": "Tue 7 km easy, Thu 8 km with 5 × 1 km at 5:00 /km"},
                {"sign": "open", "text": "Sun 12 km long run, easy"}]}}]}}),
    (293, "icon_row", {
        "question": "What does my week look like?", "frame": TRI("20:15"),
        "header": {"label": "THIS WEEK'S PLAN", "title": "Six sessions, five sports, one rest day"},
        "content": {"element": "icon_row", "items": [
            {"text": "Mon", "icon": "run", "name": "run", "sub": "8 km"},
            {"text": "Tue", "icon": "swim", "name": "swim", "sub": "2.5 km", "highlight": True},
            {"text": "Wed", "icon": "strength", "name": "strength", "sub": "40 min"},
            {"text": "Thu", "icon": "bike", "name": "bike", "sub": "1:30 h"},
            {"text": "Fri", "icon": "rest", "name": "rest", "sub": "sleep in"},
            {"text": "Sat", "icon": "bike", "name": "bike", "sub": "3:00 h"},
            {"text": "Sun", "icon": "hike", "name": "hike", "sub": "12 km"}]},
        "sentence": "Run and swim are done. The long ride on Saturday is the big one."}),
    (294, "badge", {
        "question": "What are my best times now?", "frame": RUN("19:40"),
        "header": {"label": "BEST TIMES", "title": "Two new best times this year"},
        "content": {"columns": [
            {"element": "badge", "word": "RECORD", "inverted": True,
             "child": {"element": "number", "title": "5 km", "value": "24:31", "sub": "14 June, 22 s faster"}},
            {"element": "badge", "word": "NEW",
             "child": {"element": "number", "title": "Half marathon", "value": "1:54:10", "sub": "26 April, first under 1:55"}},
            {"element": "number", "title": "10 km", "value": "52:48", "sub": "22 March, 8 s off your best"}]},
        "sentence": "The 10 km best of 52:40 is from 2025 and is within reach."}),
    (295, "two_page", {
        "question": "How was my week and what comes next?", "frame": RUN("19:40"),
        "header": {"label": "WEEK IN REVIEW", "title": "This week went to plan"},
        "content": {"element": "two_page", "page": 1, "pages": 2, "next": "Button 2: the plan for next week",
                    "child": {"element": "table", "size": "normal", "first_bold": True,
                              "columns": [{"name": "Day", "width": 1}, {"name": "Session", "width": 4}, {"name": "Result", "width": 2, "align": "r"}],
                              "rows": [["Tue", "6 km easy", "5:55 /km"], ["Thu", "12 km with 4 × 1 km", "5:02 /km in reps"],
                                       ["Sat", "7 km easy", "planned"]]}}}),
    (296, "sidebar_note", {
        "question": "Is my long run getting faster?", "frame": RUN("19:40"),
        "header": {"label": "LONG RUN PACE, 8 WEEKS", "title": "12 seconds per km faster in 8 weeks"},
        "content": {"element": "sidebar_note", "title": "NOTE", "note": "Week 43 was the hilly forest route with 240 m of climbing. Ignore that dip.",
                    "child": {"element": "line", "series": [{"values": [372, 370, 368, 366, 381, 364, 362, 360], "points": True}],
                              "x": ["W39", "W40", "W41", "W42", "W43", "W44", "W45", "W46"],
                              "y": {"min": 355, "max": 385, "marks": [360, 370, 380], "format": "m:ss", "reversed": True},
                              "annotate": [{"type": "circle", "at": 4, "radius": 11}]}},
        "sentence": "From 6:12 to 6:00 /km at the same heart rate."}),
    (297, "key_value_rows", {
        "question": "Give me the numbers of today's run.", "frame": RUN("18:55", 38),
        "header": {"label": "TODAY'S RUN", "title": "8.2 km easy, exactly as planned"},
        "content": {"element": "key_value_rows", "columns": 2, "rows": [
            {"label": "Distance", "value": "8.2 km"}, {"label": "Time", "value": "47:34"},
            {"label": "Pace", "value": "5:48 /km"}, {"label": "Climb", "value": "64 m"},
            {"label": "Average HR", "value": "142 bpm"}, {"label": "Highest HR", "value": "161 bpm"},
            {"label": "Cadence", "value": "168 spm"}, {"label": "Energy", "value": "540 kcal"}]},
        "sentence": "Heart rate stayed in the easy zone for the whole run."}),
    (298, "caption", {
        "question": "How far am I this week?", "frame": TRI("20:15"),
        "header": {"label": "WEEKLY HOURS", "title": "3.2 of 11 hours done by Tuesday"},
        "content": {"columns": [
            {"weight": 2, "element": "caption", "text": "this week, up to Tuesday evening",
             "child": {"element": "ring", "value": 0.29, "center": "29 %"}},
            {"weight": 3, "element": "caption", "text": "hours per week, W33 still open",
             "child": {"element": "bars", "values": [9.5, 10.0, 10.5, 8.0, 11.0, 3.2], "highlight": [5], "show_values": True, "value_format": "{:.1f}",
                       "x": ["W28", "W29", "W30", "W31", "W32", "W33"], "y": {"min": 0, "max": 14.5, "marks": [0, 6, 12], "unit": "h"}}}]},
        "sentence": "On track: the two long sessions come at the weekend."}),
    (299, "empty_state", {
        "question": "How did I sleep?", "frame": RUN("07:05", 60),
        "header": {"label": "SLEEP", "title": "No sleep data for last night"},
        "content": {"columns": [
            {"weight": 3, "element": "bars", "title": "The five nights before", "values": [7.0, 6.8, 6.9, 7.1, 6.7], "show_values": True,
             "value_format": "h:mm", "x": ["Sat", "Sun", "Mon", "Tue", "Wed"], "y": {"min": 5, "max": 8, "marks": [5, 6, 7], "unit": "h"}},
            {"weight": 2, "element": "empty_state", "title": "Last night", "what": "No data",
             "reason": "The watch was on the charger from 22:10 to 06:40."}]},
        "sentence": "The five nights before averaged 6:54 h."}),
    (300, "stamp", {
        "question": "Did I do this week's key sessions?", "frame": RUN("19:40"),
        "header": {"label": "KEY SESSIONS THIS WEEK", "title": "One done, one skipped"},
        "content": {"columns": [
            {"element": "stamp", "word": "DONE", "angle": 12, "dx": 0.12, "dy": 0.2,
             "child": {"element": "text", "border": True, "middle": False, "title": "TUESDAY", "content": "Intervals 6 × 800 m at 4:40 /km"}},
            {"element": "stamp", "word": "SKIPPED", "angle": 12, "dx": 0.08, "dy": 0.2,
             "child": {"element": "text", "border": True, "middle": False, "title": "THURSDAY", "content": "Tempo run 10 km at 5:15 /km"}}]},
        "sentence": "Do not make up Thursday, just run easy on Saturday."}),
]
