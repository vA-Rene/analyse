"""Kit ideas 31 to 60: comparisons (31 to 50) and distributions (51 to 60). Numbers are made up."""
import math
import render as R
from _common import RUN, BIKE, TRI, F


def _rect(c, b, pat="white", width=1):
    b = [round(min(b[0], b[2])), round(min(b[1], b[3])), round(max(b[0], b[2])), round(max(b[1], b[3]))]
    c.fill(b, pat)
    c.d.rectangle(b, outline=0, width=width)
    return b


def _dotted(c, pts, step=5):
    for a, b in zip(pts, pts[1:]):
        k = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for s in range(k):
            x, y = a[0] + (b[0] - a[0]) * s / k, a[1] + (b[1] - a[1]) * s / k
            c.d.rectangle((x, y, x + 1, y + 1), fill=0)


def _stroke(c, pts, style="thick"):
    if style == "dotted":
        _dotted(c, pts)
    else:
        c.d.line(pts, fill=0, width=3 if style == "thick" else 1, joint="curve")


def _ticks(c, ticks, labels, px0, px1, fy, skip=None):
    for t, l in zip(ticks, labels):
        if t != skip:
            c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, l, anchor="r")


def _swatch(c, pat):
    return lambda x, y: _rect(c, (x + 2, y - 7, x + 24, y + 7), pat)


def _signed(v, unit=""):
    return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):g}{unit}"


# ---------------------------------------------------------------- 31 to 50: comparisons

def el_butterfly(c, node, box):
    """Bars growing left and right from a centre axis, each row scaled to its larger side."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    cx = (x0 + x1) / 2
    mid = max(c.tw(r["name"]) for r in rows) / 2 + 12
    side = max(c.tw(r[k]) for r in rows for k in ("left_text", "right_text")) + 12
    span = (x1 - x0) / 2 - mid - side
    c.text(cx - mid - 8, y0 - 2, node["left_name"], 18, True, anchor="r")
    c.text(cx + mid + 8, y0 - 2, node["right_name"], 18, True)
    rh = min(44, (y1 - y0 - 26) / len(rows))
    for i, r in enumerate(rows):
        cy = y0 + 26 + rh * (i + 0.5)
        vmax = r.get("max", max(r["left"], r["right"]))
        c.text(cx, cy - 13, r["name"], anchor="m")
        for s, key, pat in ((-1, "left", "gray"), (1, "right", "black")):
            a = cx + s * mid
            b = a + s * span * r[key] / vmax
            _rect(c, (a, cy - rh * 0.3, b, cy + rh * 0.3), pat)
            c.text(b + s * 8, cy - 13, r[key + "_text"], anchor="r" if s < 0 else "l")
    for s in (-1, 1):
        c.d.line((cx + s * mid, y0 + 24, cx + s * mid, y0 + 26 + rh * len(rows)), fill=0, width=2)


def el_bullet(c, node, box):
    """Bar with a target tick and quality ranges behind it."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    left = max(c.tw(r["name"], 18, True) for r in rows) + 14
    right = max(c.tw(r.get("text", "")) for r in rows) + 12
    rh = min(56, (y1 - y0 - 28) / len(rows))
    for i, r in enumerate(rows):
        cy = y0 + rh * (i + 0.5)
        fx = lambda v: x0 + left + (x1 - x0 - left - right) * min(v, r["max"]) / r["max"]
        c.text(x0, cy - 13, r["name"], 18, True)
        prev = 0
        for g in r["ranges"]:
            _rect(c, (fx(prev), cy - rh * 0.34, fx(g["to"]), cy + rh * 0.34), g["pattern"])
            prev = g["to"]
        c.d.rectangle((fx(0), cy - rh * 0.12 - 2, fx(r["value"]) + 2, cy + rh * 0.12 + 2), fill=255)
        c.d.rectangle((fx(0), cy - rh * 0.12, fx(r["value"]), cy + rh * 0.12), fill=0)
        t = fx(r["target"])
        c.d.rectangle((t - 5, cy - rh * 0.44, t + 5, cy + rh * 0.44), fill=255)
        c.d.rectangle((t - 2, cy - rh * 0.44, t + 2, cy + rh * 0.44), fill=0)
        c.text(x1 - right + 12, cy - 13, r.get("text", ""))
    x, y = x0 + left, y1 - 23
    for name, pat in node.get("legend", []):
        _rect(c, (x, y + 4, x + 22, y + 20), pat)
        c.text(x + 28, y, name)
        x += 28 + c.tw(name) + 22
    c.d.rectangle((x + 8, y + 1, x + 12, y + 23), fill=0)
    c.text(x + 22, y, "target")


def el_lollipop(c, node, box):
    """Thin stem with a dot per row; 'base' is the value at the axis, 'top' the value at the upper edge."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    lo, hi = node["base"], node["top"]
    sub = any(r.get("sub") for r in rows)
    py0, py1 = y0 + 40, y1 - 26 - (21 if sub else 0)
    band = (x1 - x0) / len(rows)
    for i, r in enumerate(rows):
        cx = x0 + band * (i + 0.5)
        y = py1 - (py1 - py0) * (r["value"] - lo) / (hi - lo)
        strong = bool(r.get("highlight"))
        rad = 8 if strong else 6
        c.d.line((cx, py1, cx, y), fill=0, width=3 if strong else 1)
        c.d.ellipse((cx - rad, y - rad, cx + rad, y + rad), fill=0)
        if strong:
            c.d.ellipse((cx - rad - 5, y - rad - 5, cx + rad + 5, y + rad + 5), outline=0, width=2)
        c.text(cx, y - rad - (32 if strong else 27), r["text"], 18, strong, anchor="m")
        c.text(cx, py1 + 3, r["name"], 18, strong, anchor="m")
        if r.get("sub"):
            c.text(cx, py1 + 24, r["sub"], anchor="m")
    c.d.line((x0, py1, x1, py1), fill=0)


def el_ranked_dots(c, node, box):
    """All values as hollow dots on one axis (stacked where they collide), one highlighted."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    lo, hi, r = node["min"], node["max"], node.get("radius", 9)
    ay = y1 - 30
    fx = lambda v: x0 + 14 + (x1 - x0 - 28) * (v - lo) / (hi - lo)
    c.d.line((x0, ay, x1, ay), fill=0, width=2)
    for t in node.get("ticks", []):
        c.d.line((fx(t["value"]), ay, fx(t["value"]), ay + 6), fill=0)
        c.text(fx(t["value"]), ay + 6, t["text"], anchor="m", lo=x0, hi=x1)
    placed = []

    def put(v):
        x, lvl = fx(v), 0
        while any(l == lvl and abs(x - px) < 2 * r + 2 for px, l in placed):
            lvl += 1
        placed.append((x, lvl))
        return x, ay - r - 5 - lvl * (2 * r + 2)

    for v in sorted(node["values"]):
        x, y = put(v)
        c.d.ellipse((x - r, y - r, x + r, y + r), outline=0, width=2)
    h = node["highlight"]
    x, y = put(h["value"])
    c.d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=0)
    c.d.line((x, y0 + 26, x, y - r - 6), fill=0, width=2)
    c.text(x, y0, h["text"], 18, True, anchor="m", lo=x0, hi=x1)


def el_percent_change_tiles(c, node, box):
    """Tiles with a number and the change in percent, direction drawn as a triangle."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    tiles = node["tiles"]
    gap = 12
    w = (x1 - x0 - gap * (len(tiles) - 1)) / len(tiles)
    for i, t in enumerate(tiles):
        bx = x0 + (w + gap) * i
        cx = bx + w / 2
        c.d.rectangle((round(bx), y0, round(bx + w), y1), outline=0)
        y = y0 + max(6, (y1 - y0 - 130) / 2)
        c.text(cx, y, t["name"], 18, anchor="m", maxw=w - 8)
        unit = " " + t["unit"] if t.get("unit") else ""
        vw = c.tw(t["value"], 32, True)
        vx = cx - (vw + c.tw(unit)) / 2
        c.text(vx, y + 24, t["value"], 32, True)
        c.text(vx + vw, y + 37, unit)
        ch = t["change"]
        label = _signed(ch, " %")
        lx = cx - (c.tw(label, 24, True) + 26) / 2
        if ch:
            k = -1 if ch > 0 else 1
            c.d.polygon([(lx, y + 87 - k * 7), (lx + 18, y + 87 - k * 7), (lx + 9, y + 87 + k * 8)], fill=0)
        else:
            c.d.rectangle((lx, y + 85, lx + 18, y + 89), fill=0)
        c.text(lx + 26, y + 71, label, 24, True)
        c.text(cx, y + 105, t.get("sub", ""), 18, anchor="m", maxw=w - 8)


def el_versus_card(c, node, box):
    """Two columns of values, the winner of each row bold with a drawn check mark."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    cx = (x0 + x1) / 2
    mid = max(c.tw(r["name"]) for r in rows) / 2 + 20
    lx, rx = (x0 + cx - mid) / 2, (cx + mid + x1) / 2
    c.text(lx, y0 - 2, node["left_name"], 24, True, anchor="m")
    c.text(rx, y0 - 2, node["right_name"], 24, True, anchor="m")
    c.d.line((x0, y0 + 32, x1, y0 + 32), fill=0, width=2)
    rh = min(40, (y1 - y0 - 36) / len(rows))
    for i, r in enumerate(rows):
        y = y0 + 36 + rh * i + (rh - 30) / 2
        if i:
            c.hdots(x0, x1, y0 + 35 + rh * i)
        c.text(cx, y + 3, r["name"], 18, anchor="m")
        for x, key in ((lx, "left"), (rx, "right")):
            win = r.get("winner") == key
            tx, w = c.text(x, y, r[key], 24, win, anchor="m")
            if win:
                for k in (0, 1):
                    c.check(tx - 28, y + 7 + k, 18)
    for s in (-1, 1):
        c.d.line((cx + s * mid, y0 + 32, cx + s * mid, y0 + 36 + rh * len(rows)), fill=0)


def el_me_vs_usual(c, node, box):
    """One marker per measure on a band of the own usual range; the band is the middle third in every row."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    left = max(c.tw(r["name"], 18, True) for r in rows) + 14
    right = max(c.tw(r["text"], 18, True) for r in rows) + 14
    a, b = x0 + left, x1 - right
    third = (b - a) / 3
    for k, t in enumerate(("lower", "my usual range", "higher")):
        c.text(a + third * (k + 0.5), y0 - 2, t, anchor="m")
    rh = min(36, (y1 - y0 - 26) / len(rows))
    for i, r in enumerate(rows):
        cy = y0 + 26 + rh * (i + 0.5)
        pos = max(-0.9, min(1.9, (r["value"] - r["low"]) / (r["high"] - r["low"])))
        out = not 0 <= pos <= 1
        x = a + third * (1 + pos)
        c.text(x0, cy - 13, r["name"], 18, out)
        c.hdots(a, b, cy, 4)
        _rect(c, (a + third, cy - 8, a + 2 * third, cy + 8), "gray")
        for s, col in ((14, 255), (10, 0)):
            c.d.polygon([(x - s, cy), (x, cy - s), (x + s, cy), (x, cy + s)], fill=col)
        c.text(b + 14, cy - 13, r["text"], 18, out)
    for x in (a + third, a + 2 * third):
        c.vdots(x, y0 + 22, y0 + 26 + rh * len(rows), 3)


def el_small_multiples(c, node, box):
    """The same small bar chart repeated per panel, all on one scale."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    panels = node["panels"]
    n = len(panels)
    vmax = node.get("max", max(v for p in panels for v in p["values"]))
    gap = 16
    pw = (x1 - x0 - gap * (n - 1) - 8) / n
    py0, py1 = y0 + 30, y1 - 28
    for i, p in enumerate(panels):
        px = x0 + 4 + (pw + gap) * i
        strong = bool(p.get("highlight"))
        c.text(px + pw / 2, y0 + 1, p["name"], 18, strong, anchor="m")
        bw = pw / len(p["values"])
        for j, v in enumerate(p["values"]):
            top = py1 - (py1 - py0) * v / vmax if v else py1 - 2
            c.d.rectangle((px + bw * j + 1, top, px + bw * (j + 1) - 2, py1), fill=0)
        c.d.line((px, py1, px + pw, py1), fill=0)
        c.text(px + pw / 2, py1 + 3, p.get("text", ""), 18, strong, anchor="m")
        if strong:
            c.d.rectangle((px - 6, y0 - 1, px + pw + 6, y1), outline=0, width=2)


def el_index_100(c, node, box):
    """Several measures rescaled so that each starts at 100, labelled at the line end."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = [(s, [100 * v / s["values"][0] for v in s["values"]]) for s in node["series"]]
    n = len(rows[0][1])
    allv = [v for _, idx in rows for v in idx] + [100]
    lo, hi = min(allv) - 5, max(allv) + 5
    end = lambda s, idx: f"{s['name']} {idx[-1]:.0f}"
    px0, px1 = x0 + 42, x1 - max(c.tw(end(s, idx), 18, True) for s, idx in rows) - 16
    py0, py1 = y0 + 4, y1 - 26
    fx = lambda i: px0 + (px1 - px0) * i / (n - 1)
    fy = lambda v: py1 - (py1 - py0) * (v - lo) / (hi - lo)
    c.hdash(px0, px1, fy(100))
    c.text(px0 - 6, fy(100) - 12, "100", anchor="r")
    c.d.line((px0, py1, px1, py1), fill=0)
    for i in R.pick_labels(c, node.get("x"), node.get("x_show"), fx, n):
        c.text(fx(i), py1 + 3, node["x"][i], anchor="m", lo=x0, hi=x1)
    last = None
    for s, idx in sorted(rows, key=lambda t: -t[1][-1]):
        _stroke(c, [(fx(i), fy(v)) for i, v in enumerate(idx)], s.get("style", "thick"))
        c.d.ellipse((px1 - 4, fy(idx[-1]) - 4, px1 + 4, fy(idx[-1]) + 4), fill=0)
        y = fy(idx[-1]) - 13
        y = y if last is None else max(y, last + 22)
        last = y
        c.text(px1 + 12, y, end(s, idx), 18, True)


def el_gap_chart(c, node, box):
    """Planned and done as two lines, the area between them shaded (hatched where behind)."""
    box = R.title(c, node, box)
    plan, done = node["plan"], node["done"]
    n, k = len(plan), len(done) - 1
    y = node.get("y", {})
    vmax = y.get("max", max(plan + done) * 1.08)
    ticks, labels, (px0, py0, px1, py1) = R.y_axis(c, y, 0, vmax, box, 30)
    fx = lambda i: px0 + 6 + (px1 - px0 - 12) * i / (n - 1)
    fy = lambda v: py1 - (py1 - py0) * v / vmax
    _ticks(c, ticks, labels, px0, px1, fy, 0)
    for i in range(k):
        behind = done[i + 1] < plan[i + 1]
        c.fill_poly([(fx(i), fy(plan[i])), (fx(i + 1), fy(plan[i + 1])), (fx(i + 1), fy(done[i + 1])), (fx(i), fy(done[i]))],
                    "hatched" if behind else "light")
    _dotted(c, [(fx(i), fy(v)) for i, v in enumerate(plan)], 4)
    c.d.line([(fx(i), fy(v)) for i, v in enumerate(done)], fill=0, width=3, joint="curve")
    c.d.line((px0, py1, px1, py1), fill=0)
    for i in R.pick_labels(c, node.get("x"), node.get("x_show"), fx, n):
        c.text(fx(i), py1 + 3, node["x"][i], anchor="m", lo=box[0], hi=box[2])
    c.d.line((fx(k), fy(plan[k]), fx(k), fy(done[k])), fill=0, width=3)
    c.label(fx(k) + 10, (fy(plan[k]) + fy(done[k])) / 2 - 12, node.get("gap_text", _signed(done[k] - plan[k])), anchor="l", hi=box[2], bold=True)
    R.legend(c, [("planned", lambda x, yy: _dotted(c, [(x, yy), (x + 24, yy)], 4)),
                 ("done", lambda x, yy: c.d.line((x, yy, x + 24, yy), fill=0, width=3)),
                 ("behind", _swatch(c, "hatched"))], box)


def el_pace_ladder(c, node, box):
    """Best pace per distance as rungs of a ladder, fastest at the top; dashed: the expected pace."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rungs = node["rungs"]
    left = max(c.tw(r["name"], 18, True) for r in rungs) + 14
    right = max(c.tw(r["text"], 18, True) + c.tw("  " + r.get("sub", "")) for r in rungs) + 14
    a, b = x0 + left, x1 - right
    vals = [r["pace"] for r in rungs] + [r["expected"] for r in rungs if "expected" in r]
    lo, hi = min(vals), max(vals)
    fy = lambda p: y0 + 14 + (y1 - y0 - 28) * (p - lo) / ((hi - lo) or 1)
    for r in rungs:
        y = fy(r["pace"])
        if "expected" in r:
            c.hdash(a + 6, b - 4, round(fy(r["expected"])), 6, 6)
        c.d.line((a, y, b, y), fill=0, width=5)
        c.text(a - 12, y - 13, r["name"], 18, True, anchor="r")
        _, w = c.text(b + 12, y - 13, r["text"], 18, True)
        c.text(b + 12 + w, y - 13, "  " + r.get("sub", ""))
    for x in (a, b):
        c.d.rectangle((x - 3, y0, x + 3, y1), fill=0)


def el_split_comparison(c, node, box):
    """Kilometre splits of two runs as mirrored bars; a taller bar is a faster split, black marks the faster run."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, b = node["a"], node["b"]
    n = len(a["values"])
    base, fast = node["base"], min(a["values"] + b["values"])
    left = max(c.tw(a["name"], 18, True), c.tw(b["name"], 18, True)) + 12
    cy = (y0 + y1) / 2
    hmax = (y1 - y0) / 2 - 12 - 24
    band = (x1 - x0 - left) / n
    c.text(x0, cy - 12 - hmax / 2 - 12, a["name"], 18, True)
    c.text(x0, cy - 12, "km")
    c.text(x0, cy + 12 + hmax / 2 - 12, b["name"], 18, True)
    for i in range(n):
        cx = x0 + left + band * (i + 0.5)
        c.text(cx, cy - 13, str(i + 1), anchor="m")
        for run, other, s in ((a, b, -1), (b, a, 1)):
            v = run["values"][i]
            win = v < other["values"][i]
            edge = cy + s * 12
            tip = edge + s * max(3, hmax * (base - v) / (base - fast))
            _rect(c, (cx - band * 0.34, edge, cx + band * 0.34, tip), "black" if win else "light")
            c.text(cx, tip - 24 if s < 0 else tip, R.fmt(v, "m:ss"), 18, win, anchor="m")


def el_sport_triptych(c, node, box):
    """Three equal panels with the same measures; the bar at the bottom is the share of the total."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    panels = node["panels"]
    gap = 28
    w = (x1 - x0 - gap * (len(panels) - 1)) / len(panels)
    total = sum(p["share"] for p in panels)
    for i, p in enumerate(panels):
        px = x0 + (w + gap) * i
        if i:
            c.d.line((px - gap / 2, y0, px - gap / 2, y1), fill=0)
        c.text(px, y0 - 2, p["name"], 24, True)
        c.text(px + w, y0 - 2, p["main"], 24, True, anchor="r")
        rh = min(27, (y1 - y0 - 34 - 28) / len(p["rows"]))
        for j, r in enumerate(p["rows"]):
            c.text(px, y0 + 34 + rh * j, r["name"])
            c.text(px + w, y0 + 34 + rh * j, r["value"], 18, True, anchor="r")
        c.fill((px, y1 - 20, px + w * p["share"] / total, y1 - 2), "black")
        c.d.rectangle((round(px), y1 - 20, round(px + w), y1 - 2), outline=0)


def el_left_right(c, node, box):
    """Two half circles for the left and right share; 'amplify' enlarges the difference and says so."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    amp = node.get("amplify", 1)
    note = 24 if amp != 1 else 0
    cx, cy = (x0 + x1) / 2, (y0 + y1 - note) / 2
    rmax = (y1 - y0 - note) / 2 - 2
    sides = (("left", -1, 180, 360, "gray"), ("right", 1, 0, 180, "hatched"))
    f = {k: 1 + amp * (node[k] - 50) / 50 for k, *_ in sides}
    scale = rmax / max(f.values())
    for k, s, a0, a1, pat in sides:
        pts = [(cx + s * 4, cy)] + [(R.pol(cx, cy, scale * f[k], a0 + (a1 - a0) * j / 40)[0] + s * 4,
                                     R.pol(cx, cy, scale * f[k], a0 + (a1 - a0) * j / 40)[1]) for j in range(41)]
        c.fill_poly(pts, node.get(k + "_pattern", pat))
        c.d.line(pts + [pts[0]], fill=0, width=2)
        _dotted(c, [(R.pol(cx, cy, scale, a0 + (a1 - a0) * j / 40)[0] + s * 4, R.pol(cx, cy, scale, a0 + (a1 - a0) * j / 40)[1]) for j in range(41)], 4)
        tx, anchor = cx + s * (rmax + 24), "r" if s < 0 else "l"
        c.text(tx, cy - 50, k.capitalize(), 24, anchor=anchor)
        c.text(tx, cy - 22, f"{node[k]:.1f} %", 32, True, anchor=anchor)
        c.text(tx, cy + 22, node.get(k + "_text", ""), 18, anchor=anchor)
    if note:
        c.text(cx, y1 - 22, f"dotted: 50 : 50, difference drawn {amp:g}× larger", anchor="m")


def el_scorecard(c, node, box):
    """Rows with value, usual value and a three-step mark (1 worse, 2 as usual, 3 better)."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    w = x1 - x0
    vx, ux, mx = x0 + w * 0.62, x0 + w * 0.82, x1 - 40
    c.text(vx, y0 - 2, node.get("value_name", "Today"), anchor="r")
    c.text(ux, y0 - 2, node.get("usual_name", "Usual"), anchor="r")
    c.d.line((x0, y0 + 23, x1, y0 + 23), fill=0)
    rh = min(36, (y1 - y0 - 26) / len(rows))
    for i, r in enumerate(rows):
        y = y0 + 26 + rh * i + (rh - 30) / 2
        c.text(x0, y, r["name"], 24)
        c.text(vx, y, r["value"], 24, True, anchor="r")
        c.text(ux, y + 4, r["usual"], 18, anchor="r")
        for k in range(3):
            c.d.rectangle((mx + 14 * k, y + 20 - 7 * k, mx + 14 * k + 10, y + 27), outline=0, fill=0 if k < r["level"] else 255)


def el_ratio_bar(c, node, box):
    """One bar split in two with the ratio written large, optionally a target split."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, b = node["parts"]
    share = a["value"] / (a["value"] + b["value"])
    pa = round(100 * share)
    c.text((x0 + x1) / 2, y0 - 14, f"{pa} : {100 - pa}", 56, True, anchor="m")
    by0, by1 = y0 + 62, y1 - 28
    m = x0 + (x1 - x0) * share
    _rect(c, (x0, by0, m, by1), a.get("pattern", "light"))
    _rect(c, (m, by0, x1, by1), b.get("pattern", "black"))
    c.d.rectangle((x0, by0, x1, by1), outline=0, width=2)
    c.text(x0, by1 + 4, f"{a['name']}: {a['text']}", 18, True)
    c.text(x1, by1 + 4, f"{b['name']}: {b['text']}", 18, True, anchor="r")
    t = node.get("target")
    if t:
        x = round(x0 + (x1 - x0) * t["value"])
        c.d.polygon([(x - 9, by0 - 14), (x + 9, by0 - 14), (x, by0 - 1)], fill=0)
        c.d.rectangle((x - 3, by0 + 2, x + 3, by1 - 2), fill=255)
        for yy in range(round(by0) + 2, round(by1) - 4, 8):
            c.d.rectangle((x - 1, yy, x + 1, yy + 4), fill=0)
        c.text(x + 16, by0 - 27, t["text"])


def el_ghost_bars(c, node, box):
    """Solid bars with hollow, faintly dotted bars of the previous period behind them."""
    box = R.title(c, node, box)
    now, before = node["now"], node["before"]
    n = len(now["values"])
    y = node.get("y", {})
    vmax = y.get("max", max(now["values"] + before["values"]) * 1.1)
    ticks, labels, (px0, py0, px1, py1) = R.y_axis(c, y, 0, vmax, box, 48)
    band = (px1 - px0) / n
    bw = min(band * 0.42, 60)
    fy = lambda v: py1 - (py1 - py0) * v / vmax
    _ticks(c, ticks, labels, px0, px1, fy, 0)

    def ghost(xa, ya, xb, yb):
        xa, ya, xb, yb = round(xa), round(ya), round(xb), round(yb)
        c.d.rectangle((xa, ya, xb, yb), fill=255, outline=0)
        for xx in range(xa + 6, xb, 6):
            c.vdots(xx, ya + 3, yb, 6)

    for i in range(n):
        cx = px0 + band * (i + 0.5)
        ghost(cx - bw, fy(before["values"][i]), cx + bw * 0.2, py1)
        v = now["values"][i]
        _rect(c, (cx - bw * 0.35, fy(v), cx + bw * 0.85, py1), "black")
        c.text(cx + bw * 0.25, fy(v) - 23, R.fmt(v, y.get("format")), 18, True, anchor="m")
        c.text(cx, py1 + 3, node["x"][i], anchor="m", lo=box[0], hi=box[2])
    c.d.line((px0, py1, px1, py1), fill=0)
    R.legend(c, [(before["name"], lambda x, yy: ghost(x + 2, yy - 7, x + 24, yy + 7)), (now["name"], _swatch(c, "black"))], box)


def el_delta_table(c, node, box):
    """Table whose cells carry a small bar for the change against the cell before."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    cols, rows = node["columns"], node["rows"]
    left = max(c.tw(r["name"]) for r in rows) + 16
    cw = (x1 - x0 - left) / len(cols)
    scale = node.get("scale", max(abs(v["change"]) for r in rows for v in r["cells"]) or 1)
    half = min(34, cw * 0.2)
    for j, name in enumerate(cols):
        c.text(x0 + left + cw * (j + 0.46), y0 - 2, name, 18, True, anchor="r")
    c.d.line((x0, y0 + 23, x1, y0 + 23), fill=0)
    rh = min(34, (y1 - y0 - 26) / len(rows))
    for i, r in enumerate(rows):
        cy = y0 + 26 + rh * (i + 0.5)
        if i:
            c.hdots(x0, x1, y0 + 26 + rh * i)
        c.text(x0, cy - 13, r["name"])
        for j, v in enumerate(r["cells"]):
            bx = x0 + left + cw * j
            c.text(bx + cw * 0.46, cy - 13, v["text"], 18, True, anchor="r")
            zx = bx + cw * 0.54 + half
            d = half * max(-1, min(1, v["change"] / scale))
            if d:
                _rect(c, (zx, cy - 7, zx + d, cy + 7), "black" if d > 0 else "gray")
            c.d.line((zx, cy - 11, zx, cy + 11), fill=0)


def el_pair_slope_grid(c, node, box):
    """Many tiny slope lines in a grid on one scale; a line that drops (slower second value) is drawn thick."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    cells = node["cells"]
    cols = node.get("columns", 6)
    nrows = math.ceil(len(cells) / cols)
    cw, ch = (x1 - x0) / cols, (y1 - y0) / nrows
    vals = [v for k in cells for v in (k["a"], k["b"])]
    lo, hi = min(vals), max(vals)
    for i, k in enumerate(cells):
        bx, by = x0 + cw * (i % cols), y0 + ch * (i // cols)
        fy = lambda v: by + 12 + (ch - 46) * (v - lo) / ((hi - lo) or 1)
        d = k["b"] - k["a"]
        fade = d > node.get("tolerance", 3)
        pa, pb = (bx + 22, fy(k["a"])), (bx + cw - 22, fy(k["b"]))
        c.d.line([pa, pb], fill=0, width=4 if fade else 1)
        for p in (pa, pb):
            c.d.ellipse((p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5), fill=0 if fade else 255, outline=0, width=2)
        c.text(bx + cw / 2, by + ch - 25, f"{k['name']}  {_signed(d)} s", 18, fade, anchor="m")
        if i % cols:
            c.vdots(bx, by + 4, by + ch - 4, 4)
    for r in range(1, nrows):
        c.hdots(x0, x1, y0 + ch * r, 4)


def el_equivalent(c, node, box):
    """A value translated into something familiar: value = count × thing, the count drawn as hops."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    n = node["count"]
    _, w = c.text(x0, y0 - 12, node["value"], 56, True)
    c.text(x0 + w + 8, y0 + 18, node["unit"], 24)
    ex = x0 + w + 8 + c.tw(node["unit"], 24) + 26
    for dy in (24, 38):
        c.d.rectangle((ex, y0 + dy, ex + 34, y0 + dy + 6), fill=0)
    _, w2 = c.text(ex + 60, y0 - 12, node["times"], 56, True)
    tx = ex + 60 + w2 + 14
    lines = c.wrap(node["text"], 24, x1 - tx)[:2]
    for j, l in enumerate(lines):
        c.text(tx, y0 + (18 if len(lines) == 1 else 3) + 30 * j, l, 24)
    full = math.ceil(n)
    base = y1 - 26
    step = (x1 - x0 - 16) / full
    hgt = min(base - (y0 + 72), step * 1.2)
    for i in range(full):
        xa = x0 + 8 + step * i
        c.d.arc((xa, base - hgt, xa + step, base + hgt), 180, 180 + 180 * min(1, n - i), fill=0, width=3)
        c.d.ellipse((xa - 4, base - 4, xa + 4, base + 4), fill=0)
        if (i + 1) % 5 == 0:
            c.text(xa + step / 2, base + 4, str(i + 1), anchor="m")
    if n == full:
        c.d.ellipse((x1 - 12, base - 4, x1 - 4, base + 4), fill=0)
    c.hdots(x0, x1, base, 3)


# ---------------------------------------------------------------- 51 to 60: distributions

def el_histogram(c, node, box):
    """Counts per value range: touching bars, labels at the bin edges, optional marker (position in bins)."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    counts, edges = node["counts"], node["edges"]
    n = len(counts)
    hl = node.get("highlight", [])
    px0, px1, py0, py1 = x0 + 22, x1 - 22, y0 + 50, y1 - 26
    band = (px1 - px0) / n
    fy = lambda v: py1 - (py1 - py0) * v / max(counts)
    m = node.get("marker")
    if m:
        mx = px0 + band * m["at"]
        for yy in range(round(y0 + 22), round(py1), 7):
            c.d.line((mx, yy, mx, yy + 3), fill=0, width=2)
    for i, v in enumerate(counts):
        if v:
            _rect(c, (px0 + band * i, fy(v), px0 + band * (i + 1), py1), "black" if i in hl else "gray")
            c.text(px0 + band * (i + 0.5), fy(v) - 24, str(v), 18, i in hl, anchor="m")
    c.d.line((x0, py1, x1, py1), fill=0)
    for i, e in enumerate(edges):
        c.d.line((px0 + band * i, py1, px0 + band * i, py1 + 4), fill=0)
        c.text(px0 + band * i, py1 + 4, e, anchor="m")
    if m:
        c.label(mx, y0 - 2, m["text"], bold=True, lo=x0, hi=x1)


def el_box_row(c, node, box):
    """Box with median and spread per category: whiskers min to max, box the middle half."""
    box = R.title(c, node, box)
    rows = node["rows"]
    y = node.get("y", {})
    vmin, vmax = y.get("min", min(r["min"] for r in rows)), y.get("max", max(r["max"] for r in rows))
    ticks, labels, (px0, py0, px1, py1) = R.y_axis(c, y, vmin, vmax, box, 10)
    fy = lambda v: py1 - (py1 - py0) * (v - vmin) / (vmax - vmin)
    _ticks(c, ticks, labels, px0, px1, fy, vmin)
    band = (px1 - px0) / len(rows)
    bw = min(band * 0.5, 52)
    for i, r in enumerate(rows):
        cx = px0 + band * (i + 0.5)
        strong = bool(r.get("highlight"))
        c.d.line((cx, fy(r["max"]), cx, fy(r["min"])), fill=0, width=2)
        for v in (r["min"], r["max"]):
            c.d.line((cx - bw / 4, fy(v), cx + bw / 4, fy(v)), fill=0, width=2)
        _rect(c, (cx - bw / 2, fy(r["q3"]), cx + bw / 2, fy(r["q1"])), "gray" if strong else "white", 3 if strong else 2)
        c.d.rectangle((cx - bw / 2 - 4, fy(r["median"]) - 2, cx + bw / 2 + 4, fy(r["median"]) + 2), fill=0)
        c.text(cx, py1 + 3, r["name"], 18, strong, anchor="m")
    c.d.line((px0, py1, px1, py1), fill=0)


def el_dot_histogram(c, node, box):
    """Every single value as one dot, stacked per value range; highlighted indices are filled."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    lo, hi, step = node["min"], node["max"], node.get("step", 1)
    n = round((hi - lo) / step)
    bins = [[] for _ in range(n)]
    for i, v in enumerate(node["values"]):
        bins[min(n - 1, max(0, int((v - lo) / step)))].append(i)
    hl = node.get("highlight", [])
    py1 = y1 - 28
    band = (x1 - x0) / n
    per = 2 if node.get("pairs") else 1                    # dots side by side in each stack
    r = min(band / (2 * per) - 1, (py1 - y0 - 6) / (2 * math.ceil(max(len(b) for b in bins) / per)), 14)
    for k, b in enumerate(bins):
        for j, i in enumerate(sorted(b, key=lambda i: i in hl)):
            cx = x0 + band * (k + 0.5) + (j % per - (per - 1) / 2) * 2 * r
            cy = py1 - 4 - r - 2 * r * (j // per)
            c.d.ellipse((cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1), fill=0 if i in hl else 255, outline=0, width=2)
    c.d.line((x0, py1, x1, py1), fill=0)
    marks = node.get("ticks", [lo, hi])
    for t in marks:
        x = x0 + band * (t - lo) / step
        c.d.line((x, py1, x, py1 + 5), fill=0)
        c.text(x, py1 + 5, f"{t:g}" + (" " + node["unit"] if node.get("unit") and t == marks[-1] else ""), anchor="m", lo=x0, hi=x1)


def el_waffle(c, node, box):
    """A 10 by 10 grid of squares filled by share (values in percent), legend beside it."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    parts = node["parts"]
    s = int(min(y1 - y0, (x1 - x0) * 0.6) / 10)
    cells = [p for p in parts for _ in range(round(p["value"]))][:100]
    gy = y0 + (y1 - y0 - s * 10) / 2
    for i, p in enumerate(cells):
        bx, by = x0 + s * (i % 10), gy + s * (i // 10)
        _rect(c, (bx, by, bx + s - 3, by + s - 3), p["pattern"])
    lx = x0 + s * 10 + 22
    rh = min(46, (y1 - y0) / len(parts))
    ly = y0 + (y1 - y0 - rh * len(parts)) / 2
    for j, p in enumerate(parts):
        y = ly + rh * j + (rh - 30) / 2
        _rect(c, (lx, y + 4, lx + 24, y + 28), p["pattern"])
        _, w = c.text(lx + 36, y, f"{p['value']:g} %", 24, True)
        c.text(lx + 36 + w + 10, y + 4, p["name"], 18, maxw=x1 - (lx + 36 + w + 10))


def _slices(c, cx, cy, r0, r1, parts, start=0):
    total = sum(p["value"] for p in parts)
    a, out = start, []
    for p in parts:
        b = a + 360 * p["value"] / total
        pts = R.sector(cx, cy, r0, r1, a, b)
        c.fill_poly(pts, p.get("pattern", "white"))
        c.d.line(pts + [pts[0]], fill=0, width=2)
        out.append(((a + b) / 2, p["value"] / total))
        a = b
    return out


def el_pie(c, node, box):
    """Circle in up to four slices, each labelled directly with name and share."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    parts = node["parts"][:4]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = min((y1 - y0) / 2 - 24, (x1 - x0) / 2 - 110)
    for p, (mid, share) in zip(parts, _slices(c, cx, cy, 0, r, parts, node.get("start", 0))):
        px, py = R.pol(cx, cy, r + 10, mid)
        up, side = math.cos(math.radians(mid)), math.sin(math.radians(mid))
        y = py - 23 if up > 0.7 else py if up < -0.7 else py - 12
        y = max(y0, min(y1 - 23, y))
        name, pct = p["name"] + " ", f"{round(100 * share)} %"
        w = c.tw(name, 18, True) + c.tw(pct)
        x = max(x0, min(x1 - w, px if side >= 0 else px - w))
        c.text(x, y, name, 18, True)
        c.text(x + c.tw(name, 18, True), y, pct)


def el_donut_split(c, node, box):
    """Ring in slices with the total in the middle and a legend with share and value."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    parts = node["parts"]
    r = min((y1 - y0) / 2 - 2, (x1 - x0) * 0.3)
    cx, cy = x0 + r + 2, (y0 + y1) / 2
    shares = _slices(c, cx, cy, r * 0.58, r, parts, node.get("start", 0))
    c.text(cx, cy - (30 if node.get("sub") else 22), node["center"], 32, True, anchor="m")
    c.text(cx, cy + 8, node.get("sub", ""), anchor="m")
    lx = cx + r + 30
    rh = min(42, (y1 - y0) / len(parts))
    for j, (p, (_, share)) in enumerate(zip(parts, shares)):
        y = cy - rh * len(parts) / 2 + rh * j + (rh - 30) / 2
        _rect(c, (lx, y + 4, lx + 24, y + 28), p.get("pattern", "white"))
        c.text(lx + 36, y, p["name"], 24)
        c.text(x1 - 78, y + 4, f"{round(100 * share)} %", 18, anchor="r")
        c.text(x1, y, p["text"], 24, True, anchor="r")


def _split(items, box):
    """items: (value, payload), largest first. Cuts the largest off, in the direction that leaves the better shapes."""
    x0, y0, x1, y1 = box
    if len(items) == 1:
        return [(items[0][1], box)]
    f = items[0][0] / sum(v for v, _ in items)
    mx, my = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
    cuts = (((x0, y0, mx, y1), (mx, y0, x1, y1)), ((x0, y0, x1, my), (x0, my, x1, y1)))
    bad = lambda b: max((b[2] - b[0]) / (b[3] - b[1]), 2 * (b[3] - b[1]) / (b[2] - b[0]))   # tall and narrow is worst for labels
    first, rest = min(cuts, key=lambda k: max(bad(k[0]), bad(k[1])))
    return [(items[0][1], first)] + _split(items[1:], rest)


def el_treemap(c, node, box):
    """Nested rectangles sized by value: groups with a thick border and a pattern, their items inside."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    size = lambda g: sum(i["value"] for i in g["items"])
    groups = sorted(node["groups"], key=lambda g: -size(g))
    for g, gb in _split([(size(g), g) for g in groups], (x0, y0, x1, y1 - 28)):
        for it, b in _split([(i["value"], i) for i in sorted(g["items"], key=lambda i: -i["value"])], gb):
            b = _rect(c, b, g.get("pattern", "white"))
            if b[2] - b[0] > c.tw(it["name"], 18, True) + 16 and b[3] - b[1] > 28:
                c.label(b[0] + 9, b[1] + 5, it["name"], anchor="l", bold=True)
                if b[3] - b[1] > 50 and b[2] - b[0] > c.tw(it.get("text", "")) + 16:
                    c.label(b[0] + 9, b[1] + 27, it.get("text", ""), anchor="l")
        c.d.rectangle([round(v) for v in gb], outline=0, width=3)
    x = x0
    for g in groups:
        _rect(c, (x, y1 - 19, x + 22, y1 - 3), g.get("pattern", "white"))
        t = f"{g['name']} {g['text']}" if g.get("text") else g["name"]
        c.text(x + 28, y1 - 23, t)
        x += 28 + c.tw(t) + 24


def _shoe(c, x, y, w, h, filled):
    pts = [(x + w * a, y + h * b) for a, b in ((0.04, 0.2), (0.24, 0.14), (0.42, 0.46), (0.74, 0.56), (0.96, 0.74), (0.96, 0.94), (0.04, 0.94))]
    c.d.polygon(pts, fill=0 if filled else 255)
    c.d.line(pts + [pts[0]], fill=0, width=2)
    col = 255 if filled else 0
    c.d.line((x + w * 0.04, y + h * 0.8, x + w * 0.96, y + h * 0.8), fill=col, width=2)
    for k in range(3):
        c.d.line((x + w * (0.44 + 0.09 * k), y + h * (0.44 + 0.04 * k), x + w * (0.37 + 0.09 * k), y + h * (0.6 + 0.03 * k)), fill=col, width=2)


def el_pictogram_row(c, node, box):
    """One symbol per unit: filled for 'count', outlined up to 'of'. Wraps into rows to draw them as large as possible."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    n = node["count"]
    total = max(n, node.get("of", 0))
    dot = node.get("symbol", "shoe") != "shoe"
    ratio = 1 if dot else 1.6
    s, k = max((min((x1 - x0) / math.ceil(total / k) / (ratio * 1.12), (y1 - y0) / k * 0.82), k) for k in (1, 2, 3, 4))
    per = math.ceil(total / k)
    cw, ch = (x1 - x0) / per, (y1 - y0) / k
    for i in range(total):
        bx = x0 + cw * (i % per) + (cw - s * ratio) / 2
        by = y0 + ch * (i // per) + (ch - s) / 2
        if dot:
            c.d.ellipse((bx, by, bx + s, by + s), fill=0 if i < n else 255, outline=0, width=2)
        else:
            _shoe(c, bx, by, s * ratio, s, i < n)


def el_stacked_100_days(c, node, box):
    """One full-height bar per day, split into shares of the day."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    parts = node["parts"]
    n = len(parts[0]["values"])
    px0, py0, py1 = x0 + 54, y0 + 28, y1 - 26
    band = (x1 - px0) / n
    for f, t in ((0, "0 %"), (0.5, "50 %"), (1, "100 %")):
        c.text(px0 - 8, py1 - (py1 - py0) * f - 12, t, anchor="r")
    for i in range(n):
        total = sum(p["values"][i] for p in parts) or 1
        y = py1
        for p in parts:
            hgt = (py1 - py0) * p["values"][i] / total
            _rect(c, (px0 + band * i + 3, y - hgt, px0 + band * (i + 1) - 3, y), p["pattern"])
            y -= hgt
        c.text(px0 + band * (i + 0.5), py1 + 3, node["x"][i], anchor="m")
    R.legend(c, [(p["name"], _swatch(c, p["pattern"])) for p in parts], box)


def el_zone_pyramid(c, node, box):
    """Zones as tiers, lowest at the bottom, width by time; dotted: the shape of a pyramid."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    zones = node["zones"]
    left = max(c.tw(z["name"], 18, True) for z in zones) + 12
    right = max(c.tw(z["text"]) for z in zones) + 14
    cx, half = (x0 + left + x1 - right) / 2, (x1 - right - x0 - left) / 2
    th = (y1 - y0) / len(zones)
    vmax = max(z["value"] for z in zones)
    pats = ("white", "light", "dots", "hatched", "black")
    for i, z in enumerate(zones):
        yb = y1 - th * i
        w = half * z["value"] / vmax
        _rect(c, (cx - w, yb - th + 2, cx + w, yb), z.get("pattern", pats[min(i, 4)]))
        c.text(x0, yb - th / 2 - 12, z["name"], 18, True)
        c.text(x1 - right + 14, yb - th / 2 - 12, z["text"])
    if node.get("ideal", True):
        _dotted(c, [(cx - half, y1), (cx, y0), (cx + half, y1)], 5)


ELEMENTS = {"butterfly": el_butterfly, "bullet": el_bullet, "lollipop": el_lollipop, "ranked_dots": el_ranked_dots,
            "percent_change_tiles": el_percent_change_tiles, "versus_card": el_versus_card, "me_vs_usual": el_me_vs_usual,
            "small_multiples": el_small_multiples, "index_100": el_index_100, "gap_chart": el_gap_chart,
            "pace_ladder": el_pace_ladder, "split_comparison": el_split_comparison, "sport_triptych": el_sport_triptych,
            "left_right": el_left_right, "scorecard": el_scorecard, "ratio_bar": el_ratio_bar, "ghost_bars": el_ghost_bars,
            "delta_table": el_delta_table, "pair_slope_grid": el_pair_slope_grid, "equivalent": el_equivalent,
            "histogram": el_histogram, "box_row": el_box_row, "dot_histogram": el_dot_histogram, "waffle": el_waffle,
            "pie": el_pie, "donut_split": el_donut_split, "treemap": el_treemap, "pictogram_row": el_pictogram_row,
            "stacked_100_days": el_stacked_100_days, "zone_pyramid": el_zone_pyramid}


# ---------------------------------------------------------------- example specs

NOV30 = F("20:10", "Monday, 30 November", "3°, clear, light frost", "Today: rest day", "Tomorrow: 8 km easy", "Week 0 / 28 km", 71)
WEEK = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
_SLEEP = [6.8, 6.5, 7.0, 6.4, 6.6, 8.0, 7.8, 6.9, 6.6, 6.7, 6.5, 6.4, 8.2, 7.6]
_SIT = [9.2, 9.5, 8.8, 9.6, 9.0, 4.5, 5.0, 9.4, 9.1, 9.0, 9.6, 8.7, 4.8, 5.2]
_MOVE = [1.6, 1.2, 1.8, 1.3, 1.5, 3.4, 3.0, 1.4, 1.7, 1.5, 1.2, 1.6, 3.6, 3.1]
_RANGES = lambda a, b, top: [{"to": a, "pattern": "gray"}, {"to": b, "pattern": "white"}, {"to": top, "pattern": "hatched"}]
_CELL = lambda text, change: {"text": text, "change": change}

SPECS = [
    (31, "butterfly", {"question": "Weekdays against weekends?", "frame": RUN("20:05"),
                       "header": {"label": "WEEKDAYS AGAINST WEEKENDS, AVERAGE PER DAY, 8 WEEKS", "title": "Weekends: more sleep, twice the movement"},
                       "content": {"element": "butterfly", "left_name": "Monday to Friday", "right_name": "Saturday and Sunday", "rows": [
                           {"name": "Sleep", "left": 6.58, "right": 7.83, "left_text": "6:35 h", "right_text": "7:50 h"},
                           {"name": "Steps", "left": 7400, "right": 12100, "left_text": "7,400", "right_text": "12,100"},
                           {"name": "Training", "left": 34, "right": 72, "left_text": "34 min", "right_text": "72 min"},
                           {"name": "Sitting", "left": 9.17, "right": 5.33, "left_text": "9:10 h", "right_text": "5:20 h"}]},
                       "sentence": "On weekdays you sit almost four hours longer per day."}),
    (32, "bullet", {"question": "Am I within my target?", "frame": RUN("12:30"),
                    "header": {"label": "TARGETS THIS WEEK", "title": "Long run done, 7 km still missing"},
                    "content": {"element": "bullet", "legend": [["too little", "gray"], ["in range", "white"], ["too much", "hatched"]], "rows": [
                        {"name": "Distance", "value": 18, "target": 25, "max": 35, "ranges": _RANGES(20, 30, 35), "text": "18 of 25 km"},
                        {"name": "Long run", "value": 12, "target": 12, "max": 20, "ranges": _RANGES(9, 16, 20), "text": "12 of 12 km"},
                        {"name": "Easy share", "value": 74, "target": 80, "max": 100, "ranges": _RANGES(70, 90, 100), "text": "74 of 80 %"}]},
                    "sentence": "Today's 8 km easy close the gap and lift the easy share."}),
    (33, "lollipop", {"question": "My ten fastest runs?", "frame": RUN("19:40"),
                      "header": {"label": "TEN FASTEST RUNS THIS YEAR, AVERAGE PACE PER KM", "title": "Wednesday's 8 km was your third fastest run"},
                      "content": {"element": "lollipop", "base": 322, "top": 290, "rows": [
                          {"name": n, "sub": s, "value": v, "text": R.fmt(v, "m:ss"), "highlight": n == "18 Nov"} for n, s, v in (
                              ("3 Oct", "10 km", 292), ("12 Sep", "5 km", 295), ("18 Nov", "8 km", 297), ("27 Jun", "5 km", 299), ("24 Oct", "10 km", 301),
                              ("8 Aug", "6 km", 302), ("30 May", "8 km", 304), ("11 Nov", "6 km", 305), ("19 Sep", "12 km", 307), ("5 Jul", "5 km", 308))]},
                      "sentence": "Eight of your ten fastest runs are from July or later."}),
    (34, "ranked_dots", {"question": "Where does today's run rank?", "frame": RUN("18:50", 41),
                         "header": {"label": "ALL 38 RUNS THIS YEAR BY AVERAGE PACE", "title": "Today's run ranks 4th of 38 this year"},
                         "content": {"columns": [
                             {"weight": 4, "element": "ranked_dots", "min": 395, "max": 298, "highlight": {"value": 312, "text": "Today 5:12 /km"},
                              "ticks": [{"value": 390, "text": "6:30"}, {"value": 360, "text": "6:00"}, {"value": 330, "text": "5:30"}, {"value": 300, "text": "5:00 /km"}],
                              "values": [304, 308, 310, 315, 318, 320, 322, 324, 325, 327, 328, 330, 331, 333, 334, 335, 336, 338, 339, 340, 342, 343, 345,
                                         346, 348, 350, 352, 354, 356, 358, 361, 364, 367, 371, 376, 382, 388]},
                             {"weight": 1, "element": "number", "title": "Rank", "value": "4th", "sub": "of 38 runs"}]},
                         "sentence": "Only three runs were faster, and all three were shorter."}),
    (35, "percent_change_tiles", {"question": "What changed this month?", "frame": RUN("20:15"),
                                  "header": {"label": "1 TO 20 NOVEMBER AGAINST 1 TO 20 OCTOBER", "title": "More running, less sleep, resting HR up"},
                                  "content": {"element": "percent_change_tiles", "tiles": [
                                      {"name": "Distance", "value": "96", "unit": "km", "change": 14, "sub": "Oct: 84 km"},
                                      {"name": "Running time", "value": "9:20", "unit": "h", "change": 11, "sub": "Oct: 8:25 h"},
                                      {"name": "Pace per km", "value": "5:48", "change": -2, "sub": "Oct: 5:55"},
                                      {"name": "Sleep", "value": "6:52", "unit": "h", "change": -4, "sub": "Oct: 7:09 h"},
                                      {"name": "Resting HR", "value": "49", "change": 4, "sub": "Oct: 47"}]},
                                  "sentence": "The load went up while recovery went down: watch this."}),
    (36, "versus_card", {"question": "Was the race better than last year's?", "frame": RUN("16:20", 22),
                         "header": {"label": "HALF MARATHON, THIS YEAR AGAINST LAST YEAR", "title": "Five and a half minutes faster than 2025"},
                         "content": {"element": "versus_card", "left_name": "2026", "right_name": "2025", "rows": [
                             {"name": "Finish time", "left": "1:47:12", "right": "1:52:40", "winner": "left"},
                             {"name": "Pace per km", "left": "5:05", "right": "5:20", "winner": "left"},
                             {"name": "Second half slower by", "left": "0:48", "right": "3:10", "winner": "left"},
                             {"name": "Average heart rate", "left": "168", "right": "164", "winner": "right"}]},
                         "sentence": "It cost four more beats, but you kept the pace to the end."}),
    (37, "me_vs_usual", {"question": "Is today a normal day?", "frame": RUN("07:10", 61),
                         "header": {"label": "THIS MORNING AGAINST YOUR LAST 30 DAYS", "title": "Not quite normal: short night, higher pulse"},
                         "content": {"element": "me_vs_usual", "rows": [
                             {"name": "Resting HR", "value": 52, "low": 46, "high": 50, "text": "52 bpm"},
                             {"name": "Sleep", "value": 6.17, "low": 6.6, "high": 7.6, "text": "6:10 h"},
                             {"name": "Stress at night", "value": 28, "low": 22, "high": 34, "text": "28"},
                             {"name": "Breathing rate", "value": 14.2, "low": 13.5, "high": 15, "text": "14.2 /min"},
                             {"name": "Energy on waking", "value": 61, "low": 58, "high": 80, "text": "61"}]},
                         "sentence": "Three of five values are in your range, two are outside."}),
    (38, "small_multiples", {"question": "Show me each week of the last eight.", "frame": RUN("19:40"),
                             "header": {"label": "LAST EIGHT WEEKS, KM PER DAY", "title": "Seven steady weeks and one lost to a cold"},
                             "content": {"element": "small_multiples", "title": "Each panel: Monday to Sunday on the same scale, weekly total below", "panels": [
                                 {"name": f"Week {w}", "values": v, "text": f"{sum(v)} km", "highlight": w == 43} for w, v in (
                                     (39, [0, 6, 0, 8, 0, 5, 10]), (40, [0, 6, 0, 8, 0, 6, 12]), (41, [5, 0, 8, 0, 6, 0, 14]), (42, [0, 7, 0, 9, 0, 6, 15]),
                                     (43, [0, 0, 0, 5, 0, 0, 8]), (44, [0, 6, 0, 8, 0, 5, 12]), (45, [5, 0, 9, 0, 6, 0, 16]), (46, [0, 7, 0, 10, 0, 6, 18]))]},
                             "sentence": "Week 43 was the cold. Since then every week has grown."}),
    (39, "index_100", {"question": "What grew fastest?", "frame": TRI("20:30"),
                       "header": {"label": "MONTHLY VALUES SINCE MARCH, MARCH = 100", "title": "Swimming grew fastest: +86 % since March"},
                       "content": {"element": "index_100", "x": ["Mar", "Apr", "May", "Jun", "Jul", "Aug"], "series": [
                           {"name": "Swim km", "style": "thick", "values": [14, 16, 19, 21, 24, 26]},
                           {"name": "Bike km", "style": "thin", "values": [420, 470, 540, 600, 640, 655]},
                           {"name": "Run km", "style": "thin", "values": [96, 100, 108, 112, 118, 122]},
                           {"name": "Sleep", "style": "dotted", "values": [7.3, 7.3, 7.2, 7.1, 7.0, 6.9]}]},
                       "sentence": "Everything grew except sleep, which slipped by 5 %."}),
    (40, "gap_chart", {"question": "Where did I fall behind the plan?", "frame": RUN("19:40"),
                       "header": {"label": "HALF MARATHON PLAN, KM SINCE THE START", "title": "40 km behind since the cold in week 5"},
                       "content": {"element": "gap_chart", "x": [f"W{i}" for i in range(1, 13)], "y": {"marks": [0, 100, 200, 300], "unit": "km", "max": 330},
                                   "plan": [20, 42, 66, 84, 110, 138, 168, 190, 222, 256, 292, 316],
                                   "done": [20, 43, 66, 85, 97, 105, 130, 152, 182], "gap_text": "−40 km"},
                       "sentence": "The cold cost two weeks. Do not try to catch it all up."}),
    (41, "pace_ladder", {"question": "How do my best times compare?", "frame": RUN("19:40"),
                         "header": {"label": "BEST TIMES THIS YEAR AS PACE PER KM", "title": "Fast over 1 km, the half marathon lags"},
                         "content": {"columns": [
                             {"weight": 3, "element": "pace_ladder", "rungs": [
                                 {"name": "1 km", "pace": 245, "expected": 252, "text": "4:05"},
                                 {"name": "3 km", "pace": 267, "expected": 270, "text": "4:27", "sub": "13:21"},
                                 {"name": "5 km", "pace": 278, "text": "4:38", "sub": "23:10"},
                                 {"name": "10 km", "pace": 295, "expected": 290, "text": "4:55", "sub": "49:10"},
                                 {"name": "Half", "pace": 314, "expected": 303, "text": "5:14", "sub": "1:50:25"}]},
                             {"weight": 2, "element": "list", "size": "small", "points": [
                                 {"sign": "dot", "lead": "Dashed:", "text": "what your 5 km best predicts"},
                                 {"sign": "check", "text": "1 km and 3 km beat the prediction"},
                                 {"sign": "warn", "text": "Half marathon is 11 s per km slower"}]}]},
                         "sentence": "The speed is there. Longer runs would close the gap."}),
    (42, "split_comparison", {"question": "Where was I faster than last time?", "frame": RUN("18:55", 38),
                              "header": {"label": "10 KM TODAY AGAINST 6 NOVEMBER, PACE PER KM", "title": "Faster than 6 November from kilometre 3 on"},
                              "content": {"element": "split_comparison", "base": 350,
                                          "a": {"name": "Today", "values": [320, 316, 314, 312, 315, 310, 308, 305, 302, 295]},
                                          "b": {"name": "6 Nov", "values": [310, 312, 315, 318, 320, 324, 328, 330, 333, 336]}},
                              "sentence": "You started slower and finished 2:09 ahead."}),
    (43, "sport_triptych", {"question": "How balanced is my training?", "frame": TRI("20:30"),
                            "header": {"label": "LAST WEEK, 11 HOURS", "title": "Bike takes half, swim and run a quarter each"},
                            "content": {"element": "sport_triptych", "panels": [
                                {"name": "Swim", "main": "2:30 h", "share": 150, "rows": [{"name": "Sessions", "value": "3"}, {"name": "Distance", "value": "7.5 km"},
                                                                                         {"name": "Average heart rate", "value": "128"}, {"name": "Share of time", "value": "23 %"}]},
                                {"name": "Bike", "main": "5:45 h", "share": 345, "rows": [{"name": "Sessions", "value": "3"}, {"name": "Distance", "value": "148 km"},
                                                                                         {"name": "Average heart rate", "value": "134"}, {"name": "Share of time", "value": "52 %"}]},
                                {"name": "Run", "main": "2:45 h", "share": 165, "rows": [{"name": "Sessions", "value": "3"}, {"name": "Distance", "value": "27 km"},
                                                                                        {"name": "Average heart rate", "value": "146"}, {"name": "Share of time", "value": "25 %"}]}]},
                            "sentence": "Three sessions each. That is balanced for an Olympic distance."}),
    (44, "left_right", {"question": "Do I load both legs evenly?", "frame": RUN("18:55", 38),
                        "header": {"label": "GROUND CONTACT, TODAY'S RUN", "title": "Right leg carries more: 51.6 to 48.4"},
                        "content": {"columns": [
                            {"weight": 2, "element": "left_right", "left": 48.4, "right": 51.6, "amplify": 5,
                             "left_text": "248 ms contact", "right_text": "264 ms contact"},
                            {"weight": 1, "element": "text", "size": "small", "border": True,
                             "content": "Normal is 49 to 51 %. Yours was 49.8 to 50.2 until Sunday's long run."}]},
                        "sentence": "Small, but new this week. Watch whether the hip complains."}),
    (45, "scorecard", {"question": "Give me the numbers at a glance.", "frame": RUN("21:00", 41),
                       "header": {"label": "TODAY AGAINST YOUR USUAL DAY", "title": "A good day, only the steps are short"},
                       "content": {"columns": [
                           {"weight": 5, "element": "scorecard", "rows": [
                               {"name": "Sleep", "value": "7:20 h", "usual": "7:05 h", "level": 3},
                               {"name": "Resting HR", "value": "48", "usual": "48", "level": 2},
                               {"name": "Stress", "value": "24", "usual": "29", "level": 3},
                               {"name": "Steps", "value": "6,100", "usual": "8,900", "level": 1},
                               {"name": "Energy now", "value": "41", "usual": "38", "level": 2}]},
                           {"weight": 2, "element": "text", "size": "small", "border": True,
                            "content": "Three bars: better than usual. Two: as usual. One: worse."}]},
                       "sentence": "2,800 steps to go: a short walk after dinner does it."}),
    (46, "ratio_bar", {"question": "How much easy against hard?", "frame": BIKE("08:40"),
                       "header": {"label": "RIDING TIME BY INTENSITY, LAST 4 WEEKS", "title": "Easy to hard: too much hard riding"},
                       "content": {"element": "ratio_bar", "target": {"value": 0.8, "text": "target 80 : 20"}, "parts": [
                           {"name": "Easy", "value": 21.75, "text": "21:45 h", "pattern": "light"},
                           {"name": "Hard", "value": 10.25, "text": "10:15 h", "pattern": "black"}]},
                       "sentence": "Turn one hard ride per week into an easy one."}),
    (47, "ghost_bars", {"question": "Is this month bigger than last?", "frame": NOV30,
                        "header": {"label": "KM BY DAYS OF THE MONTH", "title": "November is 20 % bigger than October"},
                        "content": {"columns": [
                            {"weight": 4, "element": "ghost_bars", "x": ["1 to 7", "8 to 14", "15 to 21", "22 to 28", "from 29"], "y": {"marks": [0, 10, 20, 30], "max": 36},
                             "now": {"name": "November", "values": [26, 30, 33, 29, 6]}, "before": {"name": "October", "values": [22, 24, 27, 21, 9]}},
                            {"weight": 1, "element": "number", "title": "November", "value": "124", "unit": "km", "sub": "October: 103 km"}]},
                        "sentence": "Every full week was bigger. That is steep: hold it in December."}),
    (48, "delta_table", {"question": "What changed across all measures?", "frame": RUN("19:40"),
                         "header": {"label": "LAST FOUR WEEKS, BAR = CHANGE AGAINST THE WEEK BEFORE", "title": "Three weeks up, then a planned step back"},
                         "content": {"element": "delta_table", "columns": ["Week 43", "Week 44", "Week 45", "Week 46"], "rows": [
                             {"name": "Distance", "cells": [_CELL("24 km", 14), _CELL("28 km", 17), _CELL("31 km", 11), _CELL("22 km", -29)]},
                             {"name": "Time", "cells": [_CELL("2:20 h", 12), _CELL("2:45 h", 18), _CELL("3:05 h", 12), _CELL("2:10 h", -30)]},
                             {"name": "Long run", "cells": [_CELL("10 km", 0), _CELL("12 km", 20), _CELL("14 km", 17), _CELL("10 km", -29)]},
                             {"name": "Sleep", "cells": [_CELL("7:10 h", 2), _CELL("7:00 h", -2), _CELL("6:40 h", -5), _CELL("7:25 h", 11)]},
                             {"name": "Resting HR", "cells": [_CELL("49", 0), _CELL("49", 0), _CELL("51", 4), _CELL("48", -6)]}]},
                         "sentence": "Sleep rose and resting HR fell in the easy week: it worked."}),
    (49, "pair_slope_grid", {"question": "Do I fade in every long run?", "frame": RUN("19:40"),
                             "header": {"label": "LAST 12 LONG RUNS", "title": "You fade in 9 of your last 12 long runs"},
                             "content": {"element": "pair_slope_grid", "title": "Pace of the first half to the second half, on one scale. Down and thick: slower.",
                                         "cells": [{"name": n, "a": a, "b": b} for n, a, b in (
                                             ("30 Aug", 352, 368), ("6 Sep", 350, 362), ("13 Sep", 348, 365), ("20 Sep", 351, 353), ("27 Sep", 349, 364), ("4 Oct", 346, 360),
                                             ("11 Oct", 347, 349), ("18 Oct", 345, 361), ("25 Oct", 350, 358), ("1 Nov", 344, 357), ("8 Nov", 343, 341), ("15 Nov", 342, 356))]},
                             "sentence": "Only three stayed even. Start the first half 10 s per km slower."}),
    (50, "equivalent", {"question": "What do 506 swim kilometres mean?", "frame": TRI("20:30"),
                        "header": {"label": "SWIMMING SINCE JANUARY 2024", "title": "506 km: almost 15 Channel crossings"},
                        "content": {"element": "equivalent", "value": "506", "unit": "km swum", "count": 14.9, "times": "14.9 ×",
                                    "text": "across the English Channel (34 km each)"},
                        "sentence": "Or 10,120 lengths of a 50 m pool."}),
    (51, "histogram", {"question": "How long do I usually sleep?", "frame": RUN("20:15"),
                       "header": {"label": "SLEEP DURATION, LAST 30 NIGHTS", "title": "Mostly 6:30 to 7:00 hours, rarely over 8"},
                       "content": {"columns": [
                           {"weight": 3, "element": "histogram", "counts": [1, 3, 6, 9, 6, 3, 1, 1], "highlight": [3], "marker": {"at": 3.67, "text": "median 6:50"},
                            "edges": ["5:00", "5:30", "6:00", "6:30", "7:00", "7:30", "8:00", "8:30", "9:00"]},
                           {"weight": 1, "element": "number", "title": "Most often", "value": "9", "sub": "of 30 nights between 6:30 and 7:00"}]},
                       "sentence": "Only five nights reached 7:30 hours or more."}),
    (52, "box_row", {"question": "On which weekday do I sleep best?", "frame": RUN("20:15"),
                     "header": {"label": "SLEEP BY NIGHT OF THE WEEK, LAST 12 WEEKS", "title": "Best sleep on Saturdays, worst on Mondays"},
                     "content": {"element": "box_row", "title": "Thick line: median. Box: middle half of the nights. Whiskers: shortest and longest.",
                                 "y": {"min": 5, "max": 9.3, "marks": [5, 6, 7, 8, 9], "format": "h:mm"}, "rows": [
                                     {"name": n, "min": a, "q1": b, "median": m, "q3": d, "max": e, "highlight": n == "Sat"} for n, a, b, m, d, e in (
                                         ("Mon", 5.6, 6.1, 6.5, 6.9, 7.4), ("Tue", 5.9, 6.4, 6.8, 7.1, 7.6), ("Wed", 5.8, 6.5, 6.9, 7.2, 7.7), ("Thu", 5.5, 6.2, 6.7, 7.0, 7.5),
                                         ("Fri", 5.25, 6.0, 6.6, 7.2, 8.0), ("Sat", 6.4, 7.2, 7.8, 8.3, 9.1), ("Sun", 6.2, 7.0, 7.5, 8.0, 8.8))]},
                     "sentence": "Friday varies most: from 5:15 to 8:00 hours."}),
    (53, "dot_histogram", {"question": "How are my run distances spread?", "frame": RUN("19:40"),
                           "header": {"label": "ALL 40 RUNS SINCE AUGUST, ONE DOT PER RUN, MEDIAN 6.3 KM", "title": "23 of 40 runs are between 5 and 7 km"},
                           "content": {"element": "dot_histogram", "min": 4, "max": 22, "step": 1, "ticks": [4, 6, 8, 10, 12, 14, 16, 18, 20], "unit": "km", "pairs": True,
                                "highlight": list(range(31, 40)),
                                "values": [5.2, 6.1, 8.0, 5.5, 12.4, 6.3, 5.1, 8.2, 6.0, 14.1, 5.4, 6.2, 8.1, 5.3, 10.2, 6.4, 7.9, 5.0, 16.3, 6.1, 8.3, 5.6, 6.2, 12.1,
                                           5.2, 8.0, 6.3, 18.2, 5.4, 6.0, 8.4, 6.2, 10.1, 5.3, 8.1, 6.4, 21.1, 5.5, 6.1, 8.2]},
                           "sentence": "Black dots are November, including the half marathon."}),
    (54, "waffle", {"question": "How much of my time was easy?", "frame": RUN("19:40"),
                    "header": {"label": "TRAINING TIME BY INTENSITY SINCE OCTOBER", "title": "71 % easy, 12 % hard: close to the plan"},
                    "content": {"columns": [
                        {"weight": 5, "element": "waffle", "parts": [
                            {"name": "easy (zones 1, 2)", "value": 71, "pattern": "light"},
                            {"name": "moderate (zone 3)", "value": 17, "pattern": "hatched"},
                            {"name": "hard (zones 4, 5)", "value": 12, "pattern": "black"}]},
                        {"weight": 2, "element": "text", "border": True, "title": "Your plan", "content": "75 % easy, 15 % moderate, 10 % hard"}]},
                    "sentence": "One square is one percent of your training time."}),
    (55, "pie", {"question": "How is my training split by sport?", "frame": TRI("20:30"),
                 "header": {"label": "TRAINING TIME BY SPORT, LAST 4 WEEKS", "title": "Almost half of your time goes to the bike"},
                 "content": {"columns": [
                     {"weight": 3, "element": "pie", "start": 20, "parts": [
                         {"name": "Bike", "value": 46, "pattern": "gray"}, {"name": "Run", "value": 28, "pattern": "hatched"},
                         {"name": "Swim", "value": 18, "pattern": "white"}, {"name": "Strength", "value": 8, "pattern": "black"}]},
                     {"weight": 2, "element": "list", "points": [
                         {"sign": "dot", "lead": "44 h", "text": "in four weeks"},
                         {"sign": "warn", "text": "Swim: 8 h, planned were 11"},
                         {"sign": "check", "text": "Bike and run on plan"}]}]},
                 "sentence": "Swimming gets 18 %, less than you planned."}),
    (56, "donut_split", {"question": "Where did the 43 hours go?", "frame": RUN("19:40"),
                         "header": {"label": "OCTOBER, HOURS BY SPORT", "title": "Run 19, bike 14, strength 6, hiking 4 hours"},
                         "content": {"columns": [
                             {"weight": 5, "element": "donut_split", "center": "43 h", "sub": "October", "parts": [
                                 {"name": "Run", "value": 19, "text": "19 h", "pattern": "black"}, {"name": "Bike", "value": 14, "text": "14 h", "pattern": "hatched"},
                                 {"name": "Strength", "value": 6, "text": "6 h", "pattern": "light"}, {"name": "Hiking", "value": 4, "text": "4 h", "pattern": "white"}]},
                             {"weight": 2, "element": "number", "title": "September", "value": "38", "unit": "h", "sub": "5 hours less"}]},
                         "sentence": "The five extra hours came from strength and hiking."}),
    (57, "treemap", {"question": "What made up my year?", "frame": RUN("19:40"),
                     "header": {"label": "352 HOURS OF SPORT IN 2026, AREA = TIME", "title": "Half of 352 hours was running, mostly easy"},
                     "content": {"element": "treemap", "groups": [
                         {"name": "Run", "text": "182 h", "pattern": "light", "items": [{"name": "Easy runs", "value": 104, "text": "104 h"}, {"name": "Long runs", "value": 52, "text": "52 h"},
                                                                                       {"name": "Tempo, intervals", "value": 26, "text": "26 h"}]},
                         {"name": "Bike", "text": "96 h", "pattern": "dots", "items": [{"name": "Commute", "value": 58, "text": "58 h"}, {"name": "Tours", "value": 38, "text": "38 h"}]},
                         {"name": "Strength", "text": "41 h", "pattern": "white", "items": [{"name": "Strength", "value": 41, "text": "41 h"}]},
                         {"name": "Hiking", "text": "33 h", "pattern": "hlines", "items": [{"name": "Hiking", "value": 33, "text": "33 h"}]}]},
                     "sentence": "Commuting by bike alone adds up to 58 hours."}),
    (58, "pictogram_row", {"question": "How many runs this month?", "frame": RUN("19:40"),
                           "header": {"label": "RUNS IN NOVEMBER", "title": "14 runs done, 4 more are planned"},
                           "content": {"columns": [
                               {"weight": 4, "element": "pictogram_row", "symbol": "shoe", "count": 14, "of": 18},
                               {"weight": 1, "element": "number", "title": "Done", "value": "14", "sub": "of 18 planned"}]},
                           "sentence": "Each shoe is one run. Outlined shoes are still to come."}),
    (59, "stacked_100_days", {"question": "How do my days divide up?", "frame": RUN("21:15", 31),
                              "header": {"label": "SHARE OF EACH DAY, LAST TWO WEEKS", "title": "Workdays: over a third of the day sitting"},
                              "content": {"element": "stacked_100_days", "x": WEEK + WEEK, "parts": [
                                  {"name": "sleep", "pattern": "black", "values": _SLEEP}, {"name": "sitting", "pattern": "light", "values": _SIT},
                                  {"name": "moving", "pattern": "hatched", "values": _MOVE},
                                  {"name": "other", "pattern": "white", "values": [round(24 - a - b - m, 1) for a, b, m in zip(_SLEEP, _SIT, _MOVE)]}]},
                              "sentence": "On weekends the moving share doubles."}),
    (60, "zone_pyramid", {"question": "Is my training pyramid-shaped?", "frame": RUN("19:40"),
                          "header": {"label": "TIME IN HEART RATE ZONES, LAST 4 WEEKS", "title": "No pyramid: zone 3 is wider than zone 1"},
                          "content": {"columns": [
                              {"weight": 3, "element": "zone_pyramid", "zones": [
                                  {"name": "Zone 1", "value": 135, "text": "2:15 h, 26 %"}, {"name": "Zone 2", "value": 185, "text": "3:05 h, 35 %"},
                                  {"name": "Zone 3", "value": 160, "text": "2:40 h, 30 %"}, {"name": "Zone 4", "value": 35, "text": "0:35 h, 7 %"},
                                  {"name": "Zone 5", "value": 10, "text": "0:10 h, 2 %"}]},
                              {"weight": 2, "element": "list", "size": "small", "points": [
                                  {"sign": "dot", "lead": "Dotted:", "text": "the shape a pyramid would have"},
                                  {"sign": "warn", "text": "Zone 3 takes 30 %: too hard to recover, too easy to get faster"},
                                  {"sign": "open", "text": "Move one hour from zone 3 to zone 1"}]}]},
                          "sentence": "Run the easy days slower and the pyramid returns."}),
]
