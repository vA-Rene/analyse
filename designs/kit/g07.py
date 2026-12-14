"""Kit ideas 181 to 210: body (181-188) and plan (189-210)."""
import math
import render as R
from _common import RUN, BIKE, TRI, F

L = R.LINE


# ---------------------------------------------------------------- small helpers

def _rect(c, b, pat=None, w=1):
    b = [round(v) for v in b]
    if pat:
        c.fill(b, pat)
    c.d.rectangle(b, outline=0, width=w)


def _dashrect(c, b, on=6, off=4):
    x0, y0, x1, y1 = [round(v) for v in b]
    for y in (y0, y1):
        c.hdash(x0, x1, y, on, off)
    for y in range(y0, y1, on + off):
        for x in (x0, x1):
            c.d.line((x, y, x, min(y + on, y1)), fill=0, width=2)


def _check(c, x, y, s, fill=0, w=3):
    c.d.line([(x, y + s * 0.55), (x + s * 0.38, y + s * 0.9), (x + s, y + s * 0.1)], fill=fill, width=w, joint="curve")


def _cross(c, cx, cy, r, fill=0, w=3):
    c.d.line((cx - r, cy - r, cx + r, cy + r), fill=fill, width=w)
    c.d.line((cx - r, cy + r, cx + r, cy - r), fill=fill, width=w)


def _plate(c, x, y, t, size=18, bold=False, inv=False):
    """Centred text on its own background so that it stays readable on a pattern."""
    w = c.tw(t, size, bold)
    c.d.rectangle((x - w / 2 - 5, y + 3, x + w / 2 + 5, y + L[size] - 1), fill=0 if inv else 255)
    c.text(x, y, t, size, bold, anchor="m", fill=255 if inv else 0)


def _flag(c, x, y, h=30, filled=True):
    c.d.line((x, y, x, y - h), fill=0, width=2)
    c.d.polygon([(x, y - h), (x + 18, y - h + 7), (x, y - h + 14)], fill=0 if filled else 255, outline=0)


def _arrow(c, x0, y0, x1, y1, w=4, head=14):
    a = math.atan2(y1 - y0, x1 - x0)
    c.d.line((x0, y0, x1 - head * 0.6 * math.cos(a), y1 - head * 0.6 * math.sin(a)), fill=0, width=w)
    c.d.polygon([(x1, y1)] + [(x1 - head * math.cos(a + s), y1 - head * math.sin(a + s)) for s in (0.5, -0.5)], fill=0)


def _grid(c, ticks, labels, px0, px1, fy):
    for t, l in zip(ticks, labels):
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, l, anchor="r")


# ---------------------------------------------------------------- 181-188 body

def el_sitting_blocks(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    a, long = node["axis"], node.get("long", 1.0)
    fx = lambda h: x0 + 2 + (x1 - x0 - 4) * (h - a["from"]) / (a["to"] - a["from"])
    by0, by1 = y0 + 54, y1 - 28
    for s in node["spans"]:
        d = s["to"] - s["from"]
        heavy = s["state"] == "sit" and d >= long
        pat = "black" if heavy else {"sit": "light", "sport": "hatched"}.get(s["state"], "white")
        _rect(c, (fx(s["from"]), by0, fx(s["to"]), by1), pat)
        if heavy:
            c.text((fx(s["from"]) + fx(s["to"])) / 2, by0 - 24, R.fmt(d, "h:mm"), 18, True, anchor="m")
    for t in a.get("marks", []):
        c.d.line((fx(t), by1, fx(t), by1 + 5), fill=0)
        c.text(fx(t), by1 + 5, R.fmt(t, "clock"), 18, anchor="m", lo=x0, hi=x1)
    sw = lambda pat: lambda x, y: _rect(c, (x + 2, y - 7, x + 24, y + 7), pat)
    R.legend(c, [(f"sitting {R.fmt(long, 'h:mm')} h or longer", sw("black")), ("shorter", sw("light")),
                 ("sport", sw("hatched")), ("moving", sw("white"))], box)


def el_breath_rate(c, node, box):
    vals, u = node["values"], node["usual"]
    marks = [{"type": "band", "from": u["from"], "to": u["to"], "text": u.get("text", "usual range"), "pattern": "light"}]
    marks += [{"type": "circle", "at": i, "radius": 8} for i, v in enumerate(vals[:-1]) if v is not None and v > u["to"]]
    marks.append({"type": "circle", "at": len(vals) - 1, "text": R.fmt(vals[-1], "{:.1f}"), "radius": 8})
    R.el_line(c, {"title": node.get("title"), "x": node.get("x"), "x_show": node.get("x_show"), "y": node.get("y", {}),
                  "series": [{"values": vals, "points": True, "style": "thin"}], "annotate": marks}, box)


def el_heart_day(c, node, box):
    box = R.title(c, node, box)
    vals, step, y = node["values"], node.get("step", 0.5), node.get("y", {})
    vmin, vmax = y.get("min", 40), y.get("max", max(vals) * 1.05)
    ticks, labels, (px0, py0, px1, py1) = R.y_axis(c, y, vmin, vmax, box, 28)
    fx = lambda h: px0 + (px1 - px0) * h / 24
    fy = lambda v: py1 - (py1 - py0) * (v - vmin) / (vmax - vmin)
    pts = [(fx(i * step), fy(v)) for i, v in enumerate(vals)]
    c.fill_poly([(pts[0][0], py1)] + pts + [(pts[-1][0], py1)], "light")
    for a in node.get("activities", []):
        seg = [p for i, p in enumerate(pts) if a["from"] - 0.01 <= i * step <= a["to"] + 0.01]
        if len(seg) > 1:
            c.fill_poly([(seg[0][0], py1)] + seg + [(seg[-1][0], py1)], "black")
        xa, xb = fx(a["from"]), fx(a["to"])
        c.d.line((xa, py0 + 2, xa, py0 - 4, xb, py0 - 4, xb, py0 + 2), fill=0, width=2)
        c.label((xa + xb) / 2, py0 - 28, a["text"], lo=box[0], hi=box[2], bold=True)
    _grid(c, ticks, labels, px0, px1, fy)
    c.d.line(pts, fill=0, width=2, joint="curve")
    c.d.line((px0, py1, px1, py1), fill=0)
    for h in node.get("marks", [0, 6, 12, 18, 24]):
        c.d.line((fx(h), py1, fx(h), py1 + 4), fill=0)
        c.text(fx(h), py1 + 3, f"{h}:00", anchor="m", lo=box[0], hi=box[2])
    if node.get("resting"):
        c.hdash(px0, px1, fy(node["resting"]["value"]), 4, 4)
        R.legend(c, [(node["resting"]["text"], lambda x, yy: c.hdash(x, x + 24, yy, 4, 4))], box)


def el_recovery_days_left(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days = node["days"]
    n = len(days)
    s = min((x1 - x0) / n - 14, y1 - y0 - 62)
    gap = (x1 - x0 - s * n) / n
    by = y0 + 36 + (y1 - y0 - 62 - s) / 2
    for i, d in enumerate(days):
        bx = x0 + gap / 2 + (s + gap) * i
        st = d["state"]
        c.text(bx + s / 2, by - 38, d["day"], 24, True, anchor="m")
        _rect(c, (bx, by, bx + s, by + s), {"rest": "black", "easy": "hatched"}.get(st, "white"), 3)
        if st == "ready":
            _check(c, bx + s * 0.24, by + s * 0.22, s * 0.52, w=6)
        if d.get("text"):
            c.text(bx + s / 2, by + s + 4, d["text"], 18, d.get("first", False), anchor="m", lo=x0, hi=x1)
        if d.get("first"):
            c.d.rectangle((bx - 5, by - 5, bx + s + 5, by + s + 5), outline=0, width=2)


def el_vo2max_ladder(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    steps, v = node["steps"], node["value"]
    n = len(steps)
    bounds = [s["from"] for s in steps] + [node["top"]]
    lx0 = x0 + 44
    lx1 = min(x1 - 110, lx0 + 180)
    ty, by = y0 + 12, y1 - 12
    rh = (by - ty) / n
    yv = by
    for i, s in enumerate(steps):
        yb, yt = by - rh * i, by - rh * (i + 1)
        mine = bounds[i] <= v < bounds[i + 1]
        if mine:
            c.d.rectangle((lx0, yt, lx1, yb), fill=0)
            yv = yb - rh * (v - bounds[i]) / (bounds[i + 1] - bounds[i])
        c.text((lx0 + lx1) / 2, (yt + yb) / 2 - 13, s["name"], 18, mine, anchor="m", fill=255 if mine else 0)
        c.text(lx0 - 10, yb - 13, R.fmt(bounds[i]), 18, anchor="r")
        c.d.line((lx0, yb, lx1, yb), fill=0, width=3)
    c.d.line((lx0, ty, lx1, ty), fill=0, width=3)
    c.text(lx0 - 10, ty - 13, R.fmt(bounds[-1]), 18, anchor="r")
    for x in (lx0, lx1):
        c.d.line((x, ty - 10, x, by + 10), fill=0, width=5)
    c.d.polygon([(lx1 + 8, yv), (lx1 + 26, yv - 11), (lx1 + 26, yv + 11)], fill=0)
    c.text(lx1 + 32, yv - 23, node.get("text", R.fmt(v)), 32, True)


def el_load_balance(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = [node["short"], node["long"]]
    ratio = rows[0]["value"] / rows[1]["value"]
    left = max(c.tw(r["name"]) for r in rows) + 12
    right = max(c.tw(r["text"], 18, True) for r in rows) + 12
    vmax = max(r["value"] for r in rows)
    for i, r in enumerate(rows):
        cy = y0 + 13 + 28 * i
        c.text(x0, cy - 13, r["name"])
        b = (x0 + left, cy - 10, x0 + left + (x1 - x0 - left - right) * r["value"] / vmax, cy + 10)
        _rect(c, b, "black" if i == 0 else "gray")
        c.text(b[2] + 8, cy - 13, r["text"], 18, True)
    zones, zmin = node["zones"], node.get("min", 0.5)
    zmax = zones[-1]["to"]
    fx = lambda v: x0 + 2 + (x1 - x0 - 4) * (v - zmin) / (zmax - zmin)
    zy1 = y1 - 46
    zy0 = zy1 - 22
    prev = zmin
    for z in zones:
        _rect(c, (fx(prev), zy0, fx(z["to"]), zy1), z.get("pattern", "white"))
        c.text(fx(prev), zy1 + 1, R.fmt(prev, "{:.1f}"), anchor="m", lo=x0, hi=x1)
        c.text((fx(prev) + fx(z["to"])) / 2, zy1 + 23, z["name"], 18, anchor="m")
        prev = z["to"]
    c.text(fx(zmax), zy1 + 1, R.fmt(zmax, "{:.1f}"), anchor="r")
    x = fx(max(zmin, min(zmax, ratio)))
    c.d.polygon([(x - 9, zy0 - 15), (x + 9, zy0 - 15), (x, zy0 - 1)], fill=0)
    c.text(x, zy0 - 45, f"ratio {ratio:.2f}", 24, True, anchor="m", lo=x0, hi=x1)


def el_return_plan(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    steps, cur = node["steps"], node["current"]
    n = len(steps)
    sw = (x1 - x0) / n
    hmax, hmin = y1 - y0 - 50, 36
    for i, s in enumerate(steps):
        hgt = hmin + (hmax - hmin) * i / max(1, n - 1)
        b = (x0 + sw * i, y1 - hgt, x0 + sw * (i + 1), y1)
        _rect(c, b, "black" if i == cur else "gray" if i < cur else "white", 2)
        cx = x0 + sw * (i + 0.5)
        c.text(cx, b[1] - 48, s["name"], 18, True, anchor="m", maxw=sw - 4)
        c.text(cx, b[1] - 26, s.get("sub", ""), 18, anchor="m", maxw=sw - 4)
        c.d.ellipse((cx - 13, b[1] + 5, cx + 13, b[1] + 31), fill=255, outline=0, width=2)
        if i < cur:
            _check(c, cx - 7, b[1] + 11, 14)
        else:
            c.text(cx, b[1] + 5, str(i + 1), 18, True, anchor="m")


def el_baseline_shift(c, node, box):
    box = R.title(c, node, box)
    vals, bands, y = node["values"], [node["old"], node["new"]], node.get("y", {})
    n = len(vals)
    allv = vals + [b[k] for b in bands for k in ("from", "to")]
    vmin, vmax = y.get("min", min(allv) - 1), y.get("max", max(allv) + 1)
    ticks, labels, (px0, py0, px1, py1) = R.y_axis(c, y, vmin, vmax, box, 8)
    fx = lambda i: px0 + 10 + (px1 - px0 - 20) * i / (n - 1)
    fy = lambda v: py1 - (py1 - py0) * (v - vmin) / (vmax - vmin)
    rects = []
    for b, pat in zip(bands, ("dots", "light")):
        r = (fx(b["first"]) - 10, fy(b["to"]), fx(b["last"]) + 10, fy(b["from"]))
        _rect(c, r, pat)
        rects.append(r)
    _grid(c, ticks, labels, px0, px1, fy)
    pts = [(fx(i), fy(v)) for i, v in enumerate(vals)]
    c.d.line(pts, fill=0, width=3, joint="curve")
    for p in pts:
        c.d.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=0)
    c.d.line((px0, py1, px1, py1), fill=0)
    c.label((rects[0][0] + rects[0][2]) / 2, rects[0][3] + 3, bands[0]["text"], lo=px0, hi=px1, bold=True)
    c.label((rects[1][0] + rects[1][2]) / 2, rects[1][1] - 25, bands[1]["text"], lo=px0, hi=px1, bold=True)
    xl = node.get("x", [])
    for i in R.pick_labels(c, xl, node.get("x_show"), fx, n):
        c.text(fx(i), py1 + 3, xl[i], anchor="m", lo=box[0], hi=box[2])


# ---------------------------------------------------------------- 189-210 plan

def el_today_card(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    parts, main = node["parts"], node.get("main", 1)
    wts = [1.5 if i == main else 1 for i in range(len(parts))]
    left = max(c.tw(p["name"]) for p in parts) + 40
    y = y0
    for i, p in enumerate(parts):
        hgt = (y1 - y0) * wts[i] / sum(wts)
        inv = i == main
        if inv:
            c.d.rectangle((x0, y, x1, y + hgt), fill=0)
        col = 255 if inv else 0
        ty = y + (hgt - 30 - (23 if p.get("sub") else 0)) / 2 - 1
        c.text(x0 + 14, ty + 4, p["name"], 18, fill=col)
        c.text(x0 + left, ty, p["text"], 24, True, fill=col, maxw=x1 - x0 - left - c.tw(p["time"], 24) - 30)
        if p.get("sub"):
            c.text(x0 + left, ty + 30, p["sub"], 18, fill=col)
        c.text(x1 - 14, ty, p["time"], 24, anchor="r", fill=col)
        y += hgt
    c.d.rectangle(box, outline=0, width=2)


def el_tomorrow_card(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    c.d.rectangle(box, outline=0, width=2)
    c.text(x0 + 14, y0 + 6, node["day"], 18)
    c.text(x1 - 14, y0 + 6, node.get("weather", ""), 18, anchor="r")
    c.text(x0 + 14, y0 + 26, node["session"], 32, True)
    c.text(x1 - 14, y0 + 34, node.get("detail", ""), 24, anchor="r")
    a, w = node["axis"], node["window"]
    sx0, sx1, by1 = x0 + 14, x1 - 14, y1 - 30
    by0 = by1 - 26
    fx = lambda h: sx0 + (sx1 - sx0) * (h - a["from"]) / (a["to"] - a["from"])
    c.d.rectangle((sx0, by0, sx1, by1), outline=0)
    for s in node.get("spans", []):
        _rect(c, (fx(s["from"]), by0, fx(s["to"]), by1), s.get("pattern", "hatched"))
        c.text((fx(s["from"]) + fx(s["to"])) / 2, by0 - 25, s["text"], 18, anchor="m")
    c.d.rectangle((fx(w["from"]), by0 - 5, fx(w["to"]), by1 + 5), fill=255, outline=0, width=4)
    c.text((fx(w["from"]) + fx(w["to"])) / 2, by0 - 30, w["text"], 18, True, anchor="m", lo=sx0, hi=sx1)
    for t in a.get("marks", []):
        c.d.line((fx(t), by1, fx(t), by1 + 4), fill=0)
        c.text(fx(t), by1 + 5, R.fmt(t, "clock"), 18, anchor="m")


def el_plan_vs_done_week(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    plan, done, today = node["planned"], node["done"], node.get("today")
    n = len(plan)
    band = (x1 - x0) / n
    bw = min(band * 0.6, 72)
    py0, py1 = y0 + 50, y1 - 26
    vmax = max(plan + [d or 0 for d in done]) or 1
    fy = lambda v: py1 - (py1 - py0) * v / vmax
    for i in range(n):
        cx, p, d = x0 + band * (i + 0.5), plan[i], done[i]
        if p:
            c.d.rectangle((cx - bw / 2, fy(p), cx + bw / 2, py1), outline=0, width=2)
        if d:
            c.d.rectangle((cx - bw / 2 + 6, fy(d), cx + bw / 2 - 6, py1), fill=0)
            if p and d > p:
                c.d.line((cx - bw / 2 + 6, fy(p), cx + bw / 2 - 6, fy(p)), fill=255, width=2)
        elif p and d is not None:
            _cross(c, cx, (fy(p) + py1) / 2, min(9, (py1 - fy(p)) / 2 - 4), w=2)
        t = "rest" if not p and not d else R.fmt(p) if d is None else f"{R.fmt(d)} / {R.fmt(p)}"
        c.text(cx, fy(max(p, d or 0)) - 24, t, 18, bool(d), anchor="m")
        if i == today:
            _plate(c, cx, py1 + 3, node["days"][i], 18, True, inv=True)
        else:
            c.text(cx, py1 + 3, node["days"][i], 18, anchor="m")
    c.d.line((x0, py1, x1, py1), fill=0)
    R.legend(c, [("planned" + (" " + node["unit"] if node.get("unit") else ""), lambda x, y: c.d.rectangle((x + 4, y - 7, x + 24, y + 7), outline=0, width=2)),
                 ("done", lambda x, y: c.d.rectangle((x + 4, y - 7, x + 24, y + 7), fill=0))], box)


def el_goal_thermometer(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    goal, v, f = node["goal"], node["value"], node.get("format", "{:,.0f}")
    rb = min(30, (y1 - y0) / 7)
    hw = rb * 0.6
    cx = x0 + (x1 - x0) * 0.4
    ty, cyb = y0 + 22, y1 - rb - 2
    by = cyb - rb - 4
    fy = lambda val: by - (by - ty) * val / goal
    c.d.rounded_rectangle((cx - hw, ty - hw, cx + hw, cyb), radius=hw, outline=0, width=3, fill=255)
    c.d.ellipse((cx - rb, cyb - rb, cx + rb, cyb + rb), fill=0)
    c.d.rectangle((cx - hw + 6, fy(min(v, goal)), cx + hw - 6, cyb), fill=0)
    for m in node.get("marks", []):
        c.d.line((cx + hw, fy(m), cx + hw + 8, fy(m)), fill=0, width=2)
        c.text(cx + hw + 14, fy(m) - 13, R.fmt(m, f), 18)
    c.d.line((cx + hw, ty, cx + hw + 14, ty), fill=0, width=3)
    c.text(cx + hw + 20, ty - 17, R.fmt(goal, f) + (" " + node["unit"] if node.get("unit") else ""), 24, True)
    c.d.polygon([(cx - hw - 4, fy(v)), (cx - hw - 20, fy(v) - 10), (cx - hw - 20, fy(v) + 10)], fill=0)
    c.text(cx - hw - 26, fy(v) - 22, R.fmt(v, f), 32, True, anchor="r", lo=x0)
    e = node.get("expected")
    if e:
        c.hdash(cx - hw - 8, cx + hw + 10, fy(e["value"]), 5, 3)
        c.text(cx + hw + 14, fy(e["value"]) - 13, e["text"], 18)


def el_milestone_road(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    ms, pos = node["milestones"], node["position"]
    n = len(ms)
    ry, xa, xb = y1 - 46, x0 + 62, x1 - 62
    P = lambda u: (xa + (xb - xa) * u / (n - 1), ry + 7 * math.sin(u * 2.4))
    K = 200
    us = [-0.3 + (n - 0.4) * k / K for k in range(K + 1)]
    pts = [P(u) for u in us]
    c.d.line(pts, fill=0, width=20, joint="curve")
    ahead = [p for u, p in zip(us, pts) if u >= pos]
    if len(ahead) > 1:
        c.d.line(ahead[:-1], fill=255, width=16, joint="curve")
    for k in range(0, K - 2, 6):
        c.d.line((pts[k], pts[k + 3]), fill=255 if us[k + 3] < pos else 0, width=2)
    pole = max(28, min(54, ry - y0 - 62))
    for i, m in enumerate(ms):
        x, y = P(i)
        _flag(c, x, y - 10, pole, bool(m.get("reached")))
        c.text(x, y - 10 - pole - 48, m["text"], 18, True, anchor="m", lo=x0, hi=x1)
        c.text(x, y - 10 - pole - 26, m.get("sub", ""), 18, anchor="m", lo=x0, hi=x1)
    x, y = P(pos)
    c.d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=255, outline=0, width=4)
    c.d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=0)
    c.text(x, ry + 20, node.get("position_text", ""), 18, True, anchor="m", lo=x0, hi=x1)


def el_phase_blocks(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    ph, cur = node["phases"], node["current"]
    total = sum(p["weeks"] for p in ph)
    by0, by1 = y0 + 36, y1 - 28
    x, frame = x0 + 3, None
    for i, p in enumerate(ph):
        w = (x1 - x0 - 6) * p["weeks"] / total
        c.fill((x, by1 - (by1 - by0) * 0.34, x + w, by1), p.get("pattern", "light"))
        _rect(c, (x, by0, x + w, by1))
        size = 24 if c.tw(p["name"], 24, True) < w - 12 else 18
        c.text(x + w / 2, by0 + (by1 - by0) * 0.33 - L[size] / 2, p["name"], size, True, anchor="m")
        c.text(x + w / 2, by1 + 4, p.get("sub", f"{p['weeks']} weeks"), 18, anchor="m", lo=x0, hi=x1)
        if i == cur:
            frame = (x, w)
        x += w
    if frame:
        bx, w = frame
        c.d.rectangle((bx - 3, by0 - 3, bx + w + 3, by1 + 3), outline=0, width=5)
        wk = node.get("week", 1)
        xn = bx + w * (wk - 0.5) / ph[cur]["weeks"]
        c.d.polygon([(xn - 9, by0 - 16), (xn + 9, by0 - 16), (xn, by0 - 4)], fill=0)
        c.text(xn, y0 - 6, f"now: week {wk} of {ph[cur]['weeks']}", 18, True, anchor="m", lo=x0, hi=x1)
    if node.get("goal"):
        c.text(x1, y0 - 6, node["goal"], 18, anchor="r")
        _flag(c, x1 - c.tw(node["goal"]) - 26, y0 + 20, 22)


def el_taper_curve(c, node, box):
    box = R.title(c, node, box)
    vals, today, y = node["values"], node.get("today"), node.get("y", {})
    n = len(vals)
    vmax = y.get("max", max(vals) * 1.15)
    ticks, labels, (px0, py0, px1, py1) = R.y_axis(c, y, 0, vmax, box, 26)
    px1 -= 24
    fx = lambda i: px0 + 6 + (px1 - px0 - 12) * i / (n - 1)
    fy = lambda v: py1 - (py1 - py0) * v / vmax
    pts = [(fx(i), fy(v)) for i, v in enumerate(vals)]
    c.fill_poly([(pts[0][0], py1)] + pts + [(pts[-1][0], py1)], "light")
    if today:
        c.fill_poly([(pts[0][0], py1)] + pts[:today + 1] + [(pts[today][0], py1)], "gray")
    _grid(c, ticks, labels, px0, px1, fy)
    c.d.line(pts, fill=0, width=3, joint="curve")
    c.d.line((px0, py1, px1 + 24, py1), fill=0)
    for m in node.get("labels", []):
        x, yy = pts[m["at"]]
        c.d.ellipse((x - 5, yy - 5, x + 5, yy + 5), fill=0)
        c.label(x, yy - 30, m["text"], lo=px0, hi=fx(n - 1) - 8, bold=True)
    if today is not None:
        c.vdots(fx(today), py0, py1, 3)
        c.label(fx(today) + 5, py1 - 25, "today", anchor="l")
    _flag(c, fx(n - 1), py1, py1 - py0 + 4)
    c.label(fx(n - 1) - 6, py0 - 26, node.get("race", "race"), anchor="r", bold=True)
    xl = node.get("x", [])
    for i in R.pick_labels(c, xl, node.get("x_show"), fx, n):
        c.d.line((fx(i), py1, fx(i), py1 + 4), fill=0)
        c.text(fx(i), py1 + 3, xl[i], anchor="m", lo=box[0], hi=box[2])


def el_build_up_stairs(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vals, easy, cur = node["values"], node.get("easy", []), node.get("current", -1)
    n = len(vals)
    py0, py1 = y0 + 26, y1 - 28
    vmin, vmax = node.get("min", 0), max(vals)
    band = (x1 - x0 - 2) / n
    fy = lambda v: py1 - (py1 - py0) * (v - vmin) / (vmax - vmin)
    pts = [(x0, py1)]
    for i, v in enumerate(vals):
        xa, xb = x0 + band * i, x0 + band * (i + 1)
        c.fill((xa, fy(v), xb, py1), "hatched" if i in easy else "gray" if i <= cur else "white")
        pts += [(xa, fy(v)), (xb, fy(v))]
        c.text((xa + xb) / 2, fy(v) - 25, R.fmt(v, node.get("format")), 18, i == cur, anchor="m")
        if i == cur:
            _plate(c, (xa + xb) / 2, py1 + 4, node["x"][i], 18, True, inv=True)
        else:
            c.text((xa + xb) / 2, py1 + 4, node["x"][i], 18, anchor="m")
    pts.append((x0 + band * n, py1))
    c.d.line(pts + [pts[0]], fill=0, width=3)
    sw = lambda pat: lambda x, y: _rect(c, (x + 2, y - 7, x + 24, y + 7), pat)
    if node.get("legend", True):
        R.legend(c, [("done", sw("gray")), ("lighter week", sw("hatched"))], (x0, y0, x0 + 250, y1))


def el_race_calendar(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    races = node["races"]
    n, gap = len(races), 16
    w = (x1 - x0 - gap * (n - 1)) / n
    big = 56 if y1 - y0 >= 170 else 32
    for i, r in enumerate(races):
        bx = x0 + (w + gap) * i
        cx = bx + w / 2
        strong = i == node.get("highlight")
        c.d.rectangle((bx, y0, bx + w, y1), outline=0, width=4 if strong else 1)
        c.d.rectangle((bx, y0, bx + w, y0 + 26), fill=0)
        c.text(cx, y0 + 1, r["month"], 18, True, anchor="m", fill=255)
        c.text(cx, y0 + (22 if big == 56 else 28), r["day"], big, True, anchor="m")
        y = y0 + (84 if big == 56 else 66)
        y += max(0, (y1 - 32 - y - 46) / 2)
        c.text(cx, y, r["name"], 18, True, anchor="m", maxw=w - 10)
        c.text(cx, y + 22, r.get("sub", ""), 18, anchor="m", maxw=w - 10)
        c.hdots(bx + 8, bx + w - 8, y1 - 30, 3)
        c.text(cx, y1 - 28, f"in {r['days']} days", 18, strong, anchor="m")


def el_pace_bands(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    bands, a = node["bands"], node["axis"]
    left = max(c.tw(b["name"], 18, True) for b in bands) + 14
    px0, px1, py1 = x0 + left, x1 - 6, y1 - 26
    fx = lambda s: px0 + (px1 - px0) * (a["from"] - s) / (a["from"] - a["to"])
    rh = (py1 - y0) / len(bands)
    for k, t in enumerate(a["marks"]):
        c.vdots(fx(t), y0, py1, 4)
        c.text(fx(t), py1 + 3, R.fmt(t, "m:ss") + (" " + a["unit"] if a.get("unit") and k == len(a["marks"]) - 1 else ""),
               anchor="m", lo=x0, hi=x1)
    c.d.line((px0, py1, px1, py1), fill=0)
    for i, b in enumerate(bands):
        cy = y0 + rh * (i + 0.5)
        c.text(x0, cy - 13, b["name"], 18, True)
        r = (fx(b["from"]), cy - rh * 0.36, fx(b["to"]), cy + rh * 0.36)
        _rect(c, r, b.get("pattern", "black"), 2)
        t = f"{R.fmt(b['from'], 'm:ss')} to {R.fmt(b['to'], 'm:ss')}"
        if r[2] + 10 + c.tw(t) < x1:
            c.label(r[2] + 10, cy - 13, t, anchor="l")
        else:
            c.label(r[0] - 10, cy - 13, t, anchor="r")


def el_race_plan_strip(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    secs, total = node["sections"], node["total"]
    left = c.tw("time") + 12
    fx = lambda km: x0 + left + (x1 - x0 - left - 2) * km / total
    bh = min(84, y1 - y0 - 76)
    by0 = y0 + 26 + (y1 - y0 - 76 - bh) / 2
    by1 = by0 + bh
    c.text(x0, by1 + 3, node.get("unit", "km"), 18)
    c.text(x0, by1 + 25, "time", 18)
    c.text(fx(0), by1 + 3, "0", 18, True)
    prev = 0
    for s in secs:
        xa, xb = fx(prev), fx(s["to"])
        _rect(c, (xa, by0, xb, by1), s.get("pattern", "white"), 2)
        _plate(c, (xa + xb) / 2, (by0 + by1) / 2 - 16, s["pace"], 24, True)
        c.text((xa + xb) / 2, by0 - 25, s["text"], 18, anchor="m", lo=x0, hi=x1)
        c.d.line((xb, by1, xb, by1 + 5), fill=0, width=2)
        c.text(xb, by1 + 3, R.fmt(s["to"], "{:g}"), 18, True, anchor="m", hi=x1)
        if s.get("clock"):
            c.text(xb, by1 + 25, s["clock"], 18, anchor="m", hi=x1)
        prev = s["to"]


def el_checklist(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    items, cols = node["items"], node.get("columns", 2)
    size = R.SIZE[node.get("size", "normal")]
    per = math.ceil(len(items) / cols)
    cw = (x1 - x0) / cols
    rh = min((y1 - y0) / per, L[size] + 18)
    if rh < L[size]:
        c.warn.append("checklist does not fit the height")
    s = 22
    for i, it in enumerate(items):
        bx, cy = x0 + cw * (i // per), y0 + rh * (i % per + 0.5)
        c.d.rectangle((bx + 2, cy - s / 2, bx + 2 + s, cy + s / 2), outline=0, width=2)
        if it.get("done"):
            _check(c, bx + 6, cy - s / 2 - 5, s + 2, w=4)
        c.text(bx + s + 16, cy - L[size] / 2 - 1, it["text"], size, maxw=cw - s - 22)


def el_packing_list(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    fc, items = node["forecast"], node["items"]
    fw = (x1 - x0) * 0.29
    fh = (y1 - y0) / len(fc)
    for i, f in enumerate(fc):
        y = y0 + fh * i
        c.d.rectangle((x0, y + 2, x0 + fw, y + fh - 3), outline=0)
        c.text(x0 + 10, y + fh / 2 - 28, f["value"], 24, True, maxw=fw - 14)
        c.text(x0 + 10, y + fh / 2 + 1, f["text"], 18, maxw=fw - 14)
    lx = x0 + fw + 22
    rh = min(36, (y1 - y0) / len(items))
    for i, it in enumerate(items):
        cy = y0 + rh * (i + 0.5)
        skip, why = it.get("skip"), it.get("why")
        tw = c.tw(it["text"], 24, bool(why) and not skip)
        c.text(lx + 32, cy - 16, it["text"], 24, bool(why) and not skip)
        if skip:
            c.d.line((lx + 28, cy + 2, lx + 36 + tw, cy + 2), fill=0, width=2)
            _cross(c, lx + 11, cy, 7, w=2)
        else:
            c.d.rectangle((lx, cy - 11, lx + 22, cy + 11), outline=0, width=2)
        if why:
            ww = c.tw(why)
            c.hdots(lx + 42 + tw, x1 - ww - 24, cy + 2, 5)
            c.d.rounded_rectangle((x1 - ww - 18, cy - 13, x1, cy + 13), radius=6, outline=0)
            c.text(x1 - 9, cy - 13, why, 18, anchor="r")


def el_swap_suggestion(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    mid = 112
    w = (x1 - x0 - mid) / 2
    sides = (node["left"], node["right"])
    for k, s in enumerate(sides):
        bx = x0 + (w + mid) * k
        c.d.rectangle((bx, y0, bx + w, y1), outline=0, width=2)
        c.d.rectangle((bx, y0, bx + w, y0 + 28), fill=0)
        c.text(bx + 12, y0 + 2, s["day"], 18, True, fill=255)
        c.text(bx + w - 12, y0 + 2, s.get("weather", ""), 18, anchor="r", fill=255)
        c.text(bx + 12, y0 + 34, s["session"], 24, True, maxw=w - 24)
        c.text(bx + 12, y0 + 64, s.get("detail", ""), 18, maxw=w - 24)
        c.hdots(bx + 8, bx + w - 8, y1 - 34, 3)
        c.text(bx + 12, y1 - 30, "after the swap: " + sides[1 - k]["session"], 18, maxw=w - 24)
    ax0, ax1, cy = x0 + w + 14, x0 + w + mid - 14, (y0 + y1) / 2 + 6
    _arrow(c, ax0, cy - 14, ax1, cy - 14)
    _arrow(c, ax1, cy + 14, ax0, cy + 14)
    c.text((ax0 + ax1) / 2, cy - 52, node.get("text", "swap"), 18, True, anchor="m")


def el_missed_session(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days, gap = node["days"], 8
    n = len(days)
    w = (x1 - x0 - gap * (n - 1)) / n
    cy0 = y0 + 44
    for i, d in enumerate(days):
        bx, st = x0 + (w + gap) * i, d.get("state")
        if st == "missed":
            _dashrect(c, (bx, cy0, bx + w, y1 - 1))
        else:
            c.d.rectangle((bx, cy0, bx + w, y1 - 1), outline=0, width=4 if st == "changed" else 1)
        if d.get("today"):
            c.d.rectangle((bx + 5, cy0 + 6, bx + 13 + c.tw(d["day"], 18, True), cy0 + 27), fill=0)
        c.text(bx + 9, cy0 + 3, d["day"], 18, True, fill=255 if d.get("today") else 0)
        if st == "done":
            _check(c, bx + w - 24, cy0 + 9, 14)
        y = cy0 + 32
        for l in c.wrap(d["text"], 18, w - 14):
            c.text(bx + 9, y, l, 18, st == "changed")
            if st == "missed":
                c.d.line((bx + 6, y + 13, bx + 12 + c.tw(l), y + 13), fill=0, width=2)
            y += 22
        if d.get("note"):
            c.text(bx + 9, y1 - 30, d["note"], 18, maxw=w - 12)
    m = node.get("move")
    if m:
        xa, xb = (x0 + (w + gap) * m[k] + w / 2 for k in ("from", "to"))
        c.d.line((xa, cy0 - 3, xa, y0 + 25, xb, y0 + 25), fill=0, width=3)
        _arrow(c, xb, y0 + 25, xb, cy0 - 2, 3, 12)
        c.label((xa + xb) / 2, y0 - 1, m["text"], lo=x0, hi=x1, bold=True)


def el_week_budget(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    spent, left, unit, total = node["spent"], node.get("left", []), node.get("unit", "h"), node["budget"]
    used = sum(p["value"] for p in spent)
    fx = lambda v: x0 + 2 + (x1 - x0 - 4) * v / total
    bh = min(60, y1 - y0 - 76)
    by0 = y0 + 48 + (y1 - y0 - 76 - bh) / 2
    by1 = by0 + bh
    v = 0
    for k, p in enumerate(spent + left):
        xa, xb = fx(v), fx(v + p["value"])
        if k < len(spent):
            _rect(c, (xa, by0, xb, by1), p.get("pattern", "gray"), 2)
        else:
            _dashrect(c, (xa + 3, by0, xb - 1, by1))
        _plate(c, (xa + xb) / 2, (by0 + by1) / 2 - 13, R.fmt(p["value"], "{:g}"), 18, True)
        c.text((xa + xb) / 2, by1 + 4, p["name"], 18, anchor="m", lo=x0, hi=x1)
        v += p["value"]
    for xa, xb, t in ((fx(0), fx(used) - 4, f"{used:g} {unit} spent"), (fx(used) + 4, fx(total), f"{total - used:g} {unit} left")):
        c.d.line((xa, by0 - 4, xa, by0 - 12, xb, by0 - 12, xb, by0 - 4), fill=0, width=2)
        c.text((xa + xb) / 2, by0 - 46, t, 24, True, anchor="m")


def el_goal_probability(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    v, prev = node["value"], node.get("previous")
    pats = ("white", "dots", "light", "hatched", "gray", "black")
    by0 = y0 + 62 + max(0, (y1 - y0 - 134) / 2)
    by1 = by0 + 30
    fx = lambda p: x0 + 10 + (x1 - x0 - 20) * p
    for i, p in enumerate(pats):
        c.fill((fx(i / len(pats)), by0, fx((i + 1) / len(pats)), by1), p)
    c.d.rectangle((fx(0), by0, fx(1), by1), outline=0, width=2)
    c.d.polygon([(fx(v) - 11, by0 - 18), (fx(v) + 11, by0 - 18), (fx(v), by0 - 2)], fill=0)
    c.d.line((fx(v), by0, fx(v), by1), fill=255, width=4)
    c.d.line((fx(v), by0, fx(v), by1), fill=0, width=2)
    c.text(fx(v), by0 - 60, node.get("text", f"{round(v * 100)} %"), 32, True, anchor="m", lo=x0, hi=x1)
    c.text(fx(0), by1 + 1, node.get("low", "unlikely"), 18)
    c.text(fx(1), by1 + 1, node.get("high", "likely"), 18, anchor="r")
    if prev:
        x = fx(prev["value"])
        c.d.polygon([(x - 9, by1 + 16), (x + 9, by1 + 16), (x, by1 + 3)], fill=255, outline=0)
        c.text(x, by1 + 17, prev["text"], 18, anchor="m", lo=x0, hi=x1)


def el_what_if(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    hist, ch, y = node["history"], node["choices"], node.get("y", {})
    n, now = len(hist) + max(len(k["values"]) for k in ch), len(hist) - 1
    allv = hist + [v for k in ch for v in k["values"]]
    span = (max(allv) - min(allv)) or 1
    vmin, vmax = y.get("min", min(allv) - span * 0.1), y.get("max", max(allv) + span * 0.1)
    right = max(c.tw(k["name"], 18, True) for k in ch) + 14
    ticks, labels, (px0, py0, px1, py1) = R.y_axis(c, y, vmin, vmax, (x0, y0, x1 - right, y1), 8)
    fx = lambda i: px0 + 6 + (px1 - px0 - 12) * i / (n - 1)
    fy = lambda v: py1 - (py1 - py0) * (v - vmin) / (vmax - vmin)
    H = [(fx(i), fy(v)) for i, v in enumerate(hist)]
    lines = [[H[-1]] + [(fx(now + 1 + j), fy(v)) for j, v in enumerate(k["values"])] for k in ch]
    if len(lines) == 2:
        c.fill_poly(lines[0] + lines[1][::-1], "light")
    _grid(c, ticks, labels, px0, px1, fy)
    c.d.line((px0, py1, px1, py1), fill=0)
    c.d.line(H, fill=0, width=4, joint="curve")
    c.vdots(fx(now), py0, py1, 3)
    c.label(fx(now) - 5, py0 + 2, "today", anchor="r")
    ends = []
    for k, P in enumerate(lines):
        if k == 0:
            c.d.line(P, fill=0, width=2)
        else:
            for a, b in zip(P, P[1:]):
                steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 7))
                for s in range(steps):
                    x, yy = a[0] + (b[0] - a[0]) * s / steps, a[1] + (b[1] - a[1]) * s / steps
                    c.d.rectangle((x - 1, yy - 1, x + 2, yy + 2), fill=0)
        c.d.ellipse((P[-1][0] - 5, P[-1][1] - 5, P[-1][0] + 5, P[-1][1] + 5), fill=0)
        ends.append([P[-1][1], ch[k]["name"]])
    ends.sort()
    for a, b in zip(ends, ends[1:]):
        b[0] = max(b[0], a[0] + 24)
    for yy, name in ends:
        c.text(px1 + 6, yy - 13, name, 18, True)
    xl = node.get("x", [])
    for i in R.pick_labels(c, xl, node.get("x_show"), fx, n):
        c.text(fx(i), py1 + 3, xl[i], anchor="m", lo=x0, hi=x1)


def el_next_three(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    ss = node["sessions"]
    rh = (y1 - y0) / len(ss)
    wl = max(c.tw(s["when"], 24) for s in ss) + 26
    r = min(20, rh / 2 - 5)
    for i, s in enumerate(ss):
        cy = y0 + rh * (i + 0.5)
        c.d.ellipse((x0 + 2, cy - r, x0 + 2 + 2 * r, cy + r), fill=0 if i == 0 else 255, outline=0, width=2)
        c.text(x0 + 2 + r, cy - 17, str(i + 1), 24, True, anchor="m", fill=255 if i == 0 else 0)
        tx = x0 + 2 * r + 20
        c.text(tx, cy - 16, s["when"], 24)
        two = bool(s.get("detail")) and rh >= 52
        c.text(tx + wl, cy - (28 if two else 16), s["name"], 24, True)
        if two:
            c.text(tx + wl, cy + 2, s["detail"], 18)
        c.text(x1, cy - 16, s.get("right", ""), 24, anchor="r")
        if i:
            c.hdots(x0, x1, y0 + rh * i, 3)


def el_rest_week_flag(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    vals, cur, fl, easy = node["values"], node["current"], node["flag"], node.get("easy", [])
    n = len(vals)
    py0, py1 = y0 + 50, y1 - 28
    band = (x1 - x0) / n
    bw = min(band * 0.7, 64)
    fy = lambda v: py1 - (py1 - py0) * v / max(vals)
    for i, v in enumerate(vals):
        cx = x0 + band * (i + 0.5)
        b = (cx - bw / 2, fy(v), cx + bw / 2, py1)
        _rect(c, b, "hatched" if i == fl or i in easy else "black" if i == cur else "gray" if i < cur else "white", 3 if i == fl else 1)
        if i == fl:
            _flag(c, cx, fy(v), fy(v) - y0 - 24)
            c.label(cx, y0 - 2, node["text"], lo=x0, hi=x1, bold=True)
        else:
            c.text(cx, fy(v) - 24, R.fmt(v, node.get("format", "{:g}")), 18, i == cur, anchor="m")
        if i == cur:
            _plate(c, cx, py1 + 4, node["x"][i], 18, True, inv=True)
        else:
            c.text(cx, py1 + 4, node["x"][i], 18, anchor="m")
    c.d.line((x0, py1, x1, py1), fill=0)


def el_habit_tracker(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    days, habits, today = node["days"], node["habits"], node.get("today")
    left, right = max(c.tw(h["name"], 24) for h in habits) + 24, 76
    cw = (x1 - x0 - left - right) / len(days)
    rh = (y1 - y0 - 26) / len(habits)
    s = min(rh - 10, 30, cw - 10)
    for j, d in enumerate(days):
        cx = x0 + left + cw * (j + 0.5)
        if j == today:
            _plate(c, cx, y0 - 3, d, 18, True, inv=True)
        else:
            c.text(cx, y0 - 3, d, 18, anchor="m")
    for i, h in enumerate(habits):
        cy = y0 + 26 + rh * (i + 0.5)
        c.text(x0, cy - 16, h["name"], 24)
        for j, v in enumerate(h["done"]):
            cx = x0 + left + cw * (j + 0.5)
            b = (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2)
            if v is None:
                _dashrect(c, b, 3, 3)
            elif v:
                c.d.rectangle(b, fill=0)
                _check(c, cx - s * 0.3, cy - s * 0.32, s * 0.6, fill=255)
            else:
                c.d.rectangle(b, outline=0, width=2)
        k = sum(1 for v in h["done"] if v)
        c.text(x1, cy - 16, f"{k} / {h['goal']}", 24, k >= h["goal"], anchor="r")
        if k >= h["goal"]:
            c.d.line((x1 - c.tw(f"{k} / {h['goal']}", 24, True), cy + 15, x1, cy + 15), fill=0, width=2)
        if i:
            c.hdots(x0, x1, y0 + 26 + rh * i, 3)


def el_season_review(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    goals = node["goals"]
    rh = min(46, (y1 - y0) / len(goals))
    r = min(14, rh / 2 - 3)
    for i, g in enumerate(goals):
        cy, cx, m = y0 + rh * (i + 0.5), x0 + r + 2, g["mark"]
        e = (cx - r, cy - r, cx + r, cy + r)
        if m == "reached":
            c.d.ellipse(e, fill=0)
            _check(c, cx - r * 0.5, cy - r * 0.55, r * 1.05, fill=255)
        else:
            c.d.ellipse(e, fill=255, outline=0, width=2)
            if m == "partly":
                c.d.pieslice(e, 90, 270, fill=0)
            else:
                _cross(c, cx, cy, r * 0.42, w=2)
        c.text(x0 + 2 * r + 18, cy - 16, g["goal"], 24, m == "reached")
        c.text(x1, cy - 13, g["result"], 18, anchor="r")
        if i:
            c.hdots(x0, x1, y0 + rh * i, 3)


ELEMENTS = {"sitting_blocks": el_sitting_blocks, "breath_rate": el_breath_rate, "heart_day": el_heart_day,
            "recovery_days_left": el_recovery_days_left, "vo2max_ladder": el_vo2max_ladder, "load_balance": el_load_balance,
            "return_plan": el_return_plan, "baseline_shift": el_baseline_shift, "today_card": el_today_card,
            "tomorrow_card": el_tomorrow_card, "plan_vs_done_week": el_plan_vs_done_week, "goal_thermometer": el_goal_thermometer,
            "milestone_road": el_milestone_road, "phase_blocks": el_phase_blocks, "taper_curve": el_taper_curve,
            "build_up_stairs": el_build_up_stairs, "race_calendar": el_race_calendar, "pace_bands": el_pace_bands,
            "race_plan_strip": el_race_plan_strip, "checklist": el_checklist, "packing_list": el_packing_list,
            "swap_suggestion": el_swap_suggestion, "missed_session": el_missed_session, "week_budget": el_week_budget,
            "goal_probability": el_goal_probability, "what_if": el_what_if, "next_three": el_next_three,
            "rest_week_flag": el_rest_week_flag, "habit_tracker": el_habit_tracker, "season_review": el_season_review}


# ---------------------------------------------------------------- example specs (numbers made up)

def _hr(i):
    h, w = i * 0.5, 3 * math.sin(i * 1.7) + 2 * math.sin(i * 0.6)
    if h < 6.5:
        return round(50 + w * 0.5)
    if 7.5 <= h <= 8:
        return round(98 + w)
    if 17 <= h <= 18:
        return round(150 + w)
    if 18 < h <= 19.5:
        return round(104 - (h - 18.5) * 20 + w)
    return round(70 + w * 1.5)


HR = [_hr(i) for i in range(43)]
WED = lambda time: F(time, "Wednesday, 18 November", "7°, rain tomorrow, dry on Friday", "Today: 6 km easy", "Best between 15:00 and 17:00", "Week 0 / 38 km", 70)
FRI = lambda time, today, week, energy=62: F(time, "Friday, 20 November", "6°, overcast, dry from 15:00", today, "Best between 15:00 and 17:00", week, energy)

SPECS = [
    (181, "sitting_blocks", {
        "question": "How long did I sit without a break?", "frame": RUN("21:40", 40),
        "header": {"label": "SITTING TODAY", "title": "Four long blocks, the longest 2:45 h"},
        "content": {"columns": [
            {"weight": 5, "element": "sitting_blocks", "long": 1.0, "axis": {"from": 7, "to": 22, "marks": [8, 10, 12, 14, 16, 18, 20, 22]},
             "spans": [{"from": 7, "to": 7.5, "state": "move"}, {"from": 7.5, "to": 8, "state": "sit"}, {"from": 8, "to": 8.25, "state": "move"},
                       {"from": 8.25, "to": 11, "state": "sit"}, {"from": 11, "to": 11.25, "state": "move"}, {"from": 11.25, "to": 12.5, "state": "sit"},
                       {"from": 12.5, "to": 13.25, "state": "move"}, {"from": 13.25, "to": 15.5, "state": "sit"}, {"from": 15.5, "to": 15.75, "state": "move"},
                       {"from": 15.75, "to": 17.25, "state": "sit"}, {"from": 17.25, "to": 18, "state": "move"}, {"from": 18, "to": 19, "state": "sport"},
                       {"from": 19, "to": 19.75, "state": "move"}, {"from": 19.75, "to": 20.5, "state": "sit"}, {"from": 20.5, "to": 20.75, "state": "move"},
                       {"from": 20.75, "to": 21.5, "state": "sit"}]},
            {"element": "number", "title": "Sitting in total", "value": "9:45", "unit": "h"}]},
        "sentence": "A short walk at 9:30 and at 14:30 would split the two longest."}),

    (182, "breath_rate", {
        "question": "Is my breathing rate raised?", "frame": RUN("07:10", 45),
        "header": {"label": "BREATHING RATE AT NIGHT", "title": "Raised for three nights: 15.6 last night"},
        "content": {"columns": [
            {"weight": 4, "element": "breath_rate", "usual": {"from": 13.2, "to": 14.6, "text": "your usual range"},
             "values": [13.8, 13.6, 14.1, 13.9, 13.5, 14.0, 14.3, 13.7, 13.9, 14.2, 14.0, 14.9, 15.4, 15.6],
             "x": [f"{d} Nov" for d in range(7, 21)], "x_show": [0, 4, 8, 13],
             "y": {"min": 12.6, "max": 16.2, "marks": [13, 14, 15, 16], "unit": "/min"}},
            {"element": "number", "title": "Last night", "value": "15.6", "sub": "breaths per minute, usual 13.2 to 14.6"}]},
        "sentence": "With resting HR up as well, this points to an infection."}),

    (183, "heart_day", {
        "question": "What did my heart do today?", "frame": RUN("21:15", 38),
        "header": {"label": "HEART RATE TODAY", "title": "A calm day with one peak: the run at 17:00"},
        "content": {"columns": [
            {"weight": 5, "element": "heart_day", "values": HR, "step": 0.5, "y": {"min": 40, "max": 170, "marks": [50, 100, 150]},
             "resting": {"value": 50, "text": "resting 50"},
             "activities": [{"from": 7.5, "to": 8, "text": "Walk"}, {"from": 17, "to": 18, "text": "Run 8 km"}]},
            {"rows": [{"element": "number", "title": "Highest", "value": str(max(HR))},
                      {"element": "number", "title": "Night average", "value": str(round(sum(HR[:13]) / 13))}]}]},
        "sentence": "Ninety minutes after the run you were back at 70."}),

    (184, "recovery_days_left", {
        "question": "When am I fit again?", "frame": RUN("19:40", 34),
        "header": {"label": "RECOVERY", "title": "Fit again on Monday: two more quiet days"},
        "content": {"columns": [
            {"weight": 4, "element": "recovery_days_left", "days": [
                {"day": "Sat", "state": "rest", "text": "rest"}, {"day": "Sun", "state": "easy", "text": "easy only"},
                {"day": "Mon", "state": "ready", "text": "fit again", "first": True}, {"day": "Tue", "state": "ready"},
                {"day": "Wed", "state": "ready"}]},
            {"element": "number", "title": "Still needed", "value": "2", "unit": "days", "sub": "after today's intervals"}]},
        "sentence": "Rest on Saturday, 30 easy minutes on Sunday at most."}),

    (185, "vo2max_ladder", {
        "question": "How good is my VO2max?", "frame": RUN("19:40"),
        "header": {"label": "VO2MAX", "title": "46: excellent for your age group"},
        "content": {"columns": [
            {"weight": 2, "element": "vo2max_ladder", "value": 46, "top": 54, "steps": [
                {"name": "poor", "from": 27}, {"name": "fair", "from": 31}, {"name": "good", "from": 35},
                {"name": "very good", "from": 39}, {"name": "excellent", "from": 44}, {"name": "superior", "from": 48}]},
            {"weight": 3, "element": "list", "points": [
                {"sign": "dot", "text": "Ranges for men aged 40 to 49"},
                {"sign": "check", "text": "Up from 44 in the spring"},
                {"sign": "open", "text": "2 more points reach the top rung"}]}]},
        "sentence": "One interval session a week is the fastest way up."}),

    (186, "load_balance", {
        "question": "Am I doing too much too soon?", "frame": FRI("19:40", "Today: 8 km easy", "Week 46 / 46 km", 41),
        "header": {"label": "LOAD BALANCE", "title": "Ratio 1.35: a little more than is wise"},
        "content": {"element": "load_balance", "min": 0.4,
                    "short": {"name": "Last 7 days", "value": 46, "text": "46 km"},
                    "long": {"name": "Average of 4 weeks", "value": 34, "text": "34 km a week"},
                    "zones": [{"to": 0.8, "name": "losing fitness", "pattern": "light"}, {"to": 1.3, "name": "sweet spot", "pattern": "white"},
                              {"to": 1.5, "name": "caution", "pattern": "hatched"}, {"to": 2.0, "name": "too much too soon", "pattern": "black"}]},
        "sentence": "At 40 km or less next week you are back in the sweet spot."}),

    (187, "return_plan", {
        "question": "How do I start again after the cold?", "frame": FRI("08:20", "Today: jog 20 min", "Week 0 / 12 km", 52),
        "header": {"label": "BACK AFTER THE COLD", "title": "Step 3 of 5: an easy 20-minute jog today"},
        "content": {"element": "return_plan", "current": 2, "steps": [
            {"name": "Rest", "sub": "until fever-free"}, {"name": "Walk", "sub": "30 min"}, {"name": "Easy jog", "sub": "20 min, HR < 135"},
            {"name": "Easy run", "sub": "40 min"}, {"name": "Normal plan", "sub": "no pace work yet"}]},
        "sentence": "Move up a step only if you feel fine the next morning."}),

    (188, "baseline_shift", {
        "question": "Has my resting heart rate dropped for good?", "frame": RUN("07:10", 71),
        "header": {"label": "RESTING HEART RATE, 16 WEEKS", "title": "Yes: around 47 instead of 52 for six weeks"},
        "content": {"columns": [
            {"weight": 4, "element": "baseline_shift", "values": [52, 51, 52, 53, 51, 52, 51, 50, 49, 48, 47, 48, 47, 46, 47, 47],
             "x": [f"W{w}" for w in range(32, 48)], "y": {"min": 44, "max": 55, "marks": [45, 50, 55]},
             "old": {"from": 50.5, "to": 53.5, "first": 0, "last": 5, "text": "old normal 51 to 53"},
             "new": {"from": 45.5, "to": 48.5, "first": 10, "last": 15, "text": "new normal 46 to 48"}},
            {"element": "number", "title": "Shift", "value": "−5", "unit": "bpm", "sub": "weekly averages"}]},
        "sentence": "Six stable weeks: this is your new baseline, not a blip."}),

    (189, "today_card", {
        "question": "What do I do today?", "frame": FRI("06:50", "Today: 5 × 1 km intervals", "Week 18 / 34 km", 74),
        "header": {"label": "TODAY'S SESSION", "title": "Intervals: 5 × 1 km, one hour in total"},
        "content": {"element": "today_card", "main": 1, "parts": [
            {"name": "Warm-up", "text": "2 km easy, then 4 strides", "time": "15 min"},
            {"name": "Main part", "text": "5 × 1 km at 4:25", "sub": "2 min jog between, heart rate up to 172", "time": "35 min"},
            {"name": "Cool-down", "text": "1.5 km very easy", "time": "10 min"}]},
        "sentence": "Best between 15:00 and 17:00, when it is dry."}),

    (190, "tomorrow_card", {
        "question": "What is on tomorrow?", "frame": RUN("19:40"),
        "header": {"label": "TOMORROW", "title": "Long run, best started at 9:30"},
        "content": {"element": "tomorrow_card", "day": "SATURDAY, 21 NOVEMBER", "weather": "4° to 8°, rain from 13:00",
                    "session": "Long run 18 km", "detail": "easy, about 1:50 h",
                    "axis": {"from": 7, "to": 19, "marks": [8, 10, 12, 14, 16, 18]},
                    "window": {"from": 9.5, "to": 11.5, "text": "best 9:30 to 11:30"},
                    "spans": [{"from": 7, "to": 7.75, "pattern": "black", "text": "dark"}, {"from": 13, "to": 16, "pattern": "hatched", "text": "rain"},
                              {"from": 16.5, "to": 19, "pattern": "black", "text": "dark"}]},
        "sentence": "Start by 11:00 at the latest and you finish before the rain."}),

    (191, "plan_vs_done_week", {
        "question": "Did I stick to the plan?", "frame": FRI("19:40", "Today: 4 km easy", "Week 18 / 36 km"),
        "header": {"label": "PLAN AND REALITY", "title": "Three of four sessions done, Tuesday missed"},
        "content": {"element": "plan_vs_done_week", "unit": "km", "today": 4, "days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
                    "planned": [6, 8, 0, 6, 4, 0, 12], "done": [6, 0, 0, 8, 4, None, None]},
        "sentence": "18 of 36 km so far; with Sunday's 12 km you end at 30."}),

    (192, "goal_thermometer", {
        "question": "How far to 2,000 km?", "frame": RUN("19:40"), "fullscreen": True,
        "header": {"label": "YEARLY GOAL", "right": "20 November", "title": "1,640 of 2,000 km: 360 km to go"},
        "content": {"columns": [
            {"weight": 2, "element": "goal_thermometer", "value": 1640, "goal": 2000, "unit": "km", "marks": [500, 1000, 1500],
             "expected": {"value": 1775, "text": "on pace: 1,775"}},
            {"weight": 3, "rows": [
                {"columns": [{"element": "number", "title": "Needed per week", "value": "61", "unit": "km", "sub": "for the 6 weeks left"},
                             {"element": "number", "title": "Your usual week", "value": "25", "unit": "km"}]},
                {"element": "list", "points": [
                    {"sign": "warn", "text": "135 km behind an even pace for today"},
                    {"sign": "dot", "text": "At 25 km a week you end at about 1,790 km"},
                    {"sign": "open", "text": "1,800 km is still within reach"}]}]}]},
        "sentence": "2,000 km would need more than double your usual weeks."}),

    (193, "milestone_road", {
        "question": "What is my next milestone?", "frame": RUN("19:40"),
        "header": {"label": "YOUR ROAD THIS YEAR", "title": "Next: 10 km under 46 minutes on 6 December"},
        "content": {"element": "milestone_road", "position": 3.45, "position_text": "you are here: 1,640 km", "milestones": [
            {"text": "First 10 km", "sub": "March", "reached": True}, {"text": "500 km", "sub": "May", "reached": True},
            {"text": "Half marathon", "sub": "20 Sep", "reached": True}, {"text": "1,500 km", "sub": "2 Nov", "reached": True},
            {"text": "10 km under 46", "sub": "6 Dec"}]},
        "sentence": "Four flags are behind you, the fifth is 16 days away."}),

    (194, "phase_blocks", {
        "question": "Which phase am I in?", "frame": RUN("19:40"),
        "header": {"label": "TRAINING PHASES", "title": "Build phase, week 3 of 6"},
        "content": {"element": "phase_blocks", "current": 1, "week": 3, "goal": "half marathon 17 Jan", "phases": [
            {"name": "Base", "weeks": 8, "pattern": "light", "sub": "8 weeks, easy volume"},
            {"name": "Build", "weeks": 6, "pattern": "hatched", "sub": "6 weeks, tempo"},
            {"name": "Peak", "weeks": 3, "pattern": "black", "sub": "3 weeks"},
            {"name": "Taper", "weeks": 2, "pattern": "dots", "sub": "2 weeks"}]},
        "sentence": "The volume is in place; the tempo work now makes you fast."}),

    (195, "taper_curve", {
        "question": "How does my taper look?", "frame": RUN("19:40"),
        "header": {"label": "TAPER", "right": "kilometres of the last 7 days", "title": "Taper starts Sunday: 54, then 40, then 21 km"},
        "content": {"element": "taper_curve", "today": 4, "race": "race on 6 December",
                    "values": [54, 54, 55, 55, 54, 54, 54, 52, 50, 48, 46, 44, 42, 40, 38, 36, 33, 30, 27, 24, 21],
                    "x": ["16 Nov"] + [""] * 5 + ["22 Nov"] + [""] * 6 + ["29 Nov"] + [""] * 6 + ["race day"], "x_show": [0, 6, 13, 20],
                    "y": {"max": 70, "marks": [0, 25, 50], "unit": "km"},
                    "labels": [{"at": 6, "text": "54 km"}, {"at": 13, "text": "40 km"}, {"at": 20, "text": "21 km"}]},
        "sentence": "Keep two short pace sessions; only the volume drops."}),

    (196, "build_up_stairs", {
        "question": "How should I increase?", "frame": FRI("19:40", "Today: 8 km easy", "Week 18 / 24 km"),
        "header": {"label": "BUILD-UP, KM PER WEEK", "title": "Plus 2 km a week, every fourth week lighter"},
        "content": {"element": "build_up_stairs", "min": 8, "current": 5, "easy": [3, 7, 11],
                    "values": [18, 20, 22, 16, 22, 24, 26, 19, 26, 28, 30, 22], "x": [f"W{w}" for w in range(1, 13)]},
        "sentence": "You are in week 6 with 24 km. Next week 26, then down to 19."}),

    (197, "race_calendar", {
        "question": "Which races are coming?", "frame": RUN("19:40"),
        "header": {"label": "RACES", "title": "Four races, the next one in 16 days"},
        "content": {"element": "race_calendar", "highlight": 0, "races": [
            {"day": "6", "month": "DECEMBER", "name": "Advent 10 km", "sub": "goal 45:50", "days": 16},
            {"day": "31", "month": "DECEMBER", "name": "New Year run", "sub": "8 km, just for fun", "days": 41},
            {"day": "14", "month": "MARCH", "name": "Half marathon", "sub": "goal 1:35", "days": 114},
            {"day": "26", "month": "APRIL", "name": "Marathon relay", "sub": "your leg: 11 km", "days": 157}]}}),

    (198, "pace_bands", {
        "question": "What are my training paces?", "frame": RUN("19:40"),
        "header": {"label": "TRAINING PACES", "right": "from your 10 km in 44:10", "title": "Five paces, from 5:55 down to 3:45 per km"},
        "content": {"element": "pace_bands", "axis": {"from": 400, "to": 180, "marks": [390, 360, 330, 300, 270, 240, 210], "unit": "min/km"}, "bands": [
            {"name": "Easy", "from": 355, "to": 320, "pattern": "light"}, {"name": "Marathon", "from": 300, "to": 290, "pattern": "dots"},
            {"name": "Threshold", "from": 275, "to": 265, "pattern": "hatched"}, {"name": "Interval", "from": 250, "to": 242, "pattern": "gray"},
            {"name": "Repetition", "from": 232, "to": 225, "pattern": "black"}]},
        "sentence": "Four out of five of your kilometres belong in the easy band."}),

    (199, "race_plan_strip", {
        "question": "How do I pace the race?",
        "frame": F("07:30", "Sunday, 14 March", "8°, dry, light wind", "Today: half marathon", "Start at 10:00", "Week 12 / 33 km", 81),
        "header": {"label": "RACE PLAN, HALF MARATHON", "right": "target pace per km", "title": "Goal 1:35:00: start at 4:38, finish at 4:20"},
        "content": {"element": "race_plan_strip", "total": 21.1, "sections": [
            {"to": 5, "pace": "4:38", "text": "hold back", "pattern": "light", "clock": "23:10"},
            {"to": 15, "pace": "4:30", "text": "steady, find a group", "pattern": "hatched", "clock": "1:08:10"},
            {"to": 18, "pace": "4:28", "text": "push", "pattern": "gray", "clock": "1:21:34"},
            {"to": 21.1, "pace": "4:20", "text": "all you have", "pattern": "black", "clock": "1:35:00"}]},
        "sentence": "The first 5 km must feel too easy."}),

    (200, "checklist", {
        "question": "What do I need for race day?",
        "frame": F("20:15", "Saturday, 13 March", "6°, clear, dry tomorrow", "Today: rest day", "Race tomorrow at 10:00", "Week 12 / 33 km", 78),
        "header": {"label": "RACE DAY CHECKLIST", "title": "Five of eight are done"},
        "content": {"columns": [
            {"weight": 5, "element": "checklist", "columns": 2, "items": [
                {"text": "Race number, pins", "done": True}, {"text": "Shoes, laces checked", "done": True},
                {"text": "Watch charged", "done": True}, {"text": "Two gels", "done": True},
                {"text": "Train ticket", "done": True}, {"text": "Breakfast by 7:00"},
                {"text": "Warm clothes for after"}, {"text": "Plasters, vaseline"}]},
            {"element": "number", "title": "Open", "value": "3", "sub": "one of them tomorrow"}]},
        "sentence": "Pack the warm clothes and the plasters tonight."}),

    (201, "packing_list", {
        "question": "What do I pack for the ride?",
        "frame": F("08:10", "Saturday, 10 October", "9°, overcast, rain from 14:00", "Today: 3 h endurance", "Start 10:00", "Week 5.5 / 9 h", 55),
        "header": {"label": "PACKING LIST FOR THE RIDE", "title": "Today with rain jacket and arm warmers"},
        "content": {"element": "packing_list",
                    "forecast": [{"value": "9°", "text": "at the start, 13° later"}, {"value": "Rain", "text": "from 14:00"},
                                 {"value": "Overcast", "text": "all day"}],
                    "items": [{"text": "Rain jacket", "why": "rain from 14:00"}, {"text": "Arm warmers", "why": "9° at the start"},
                              {"text": "Two bottles, two bars"}, {"text": "Spare tube and pump"},
                              {"text": "Sunglasses", "why": "overcast", "skip": True}]},
        "sentence": "Start at 10:00 and you are home an hour before the rain."}),

    (202, "swap_suggestion", {
        "question": "Should I swap Thursday and Friday?",
        "frame": F("19:40", "Wednesday, 18 November", "7°, rain tomorrow, dry on Friday", "Today: rest day", "Tomorrow: see below", "Week 10 / 34 km", 66),
        "header": {"label": "SWAP", "title": "Yes: easy run on Thursday, intervals on Friday"},
        "content": {"element": "swap_suggestion", "text": "swap",
                    "left": {"day": "THURSDAY", "weather": "rain all day", "session": "Intervals 6 × 800 m", "detail": "planned, need a dry track"},
                    "right": {"day": "FRIDAY", "weather": "dry, 8°", "session": "Easy run 8 km", "detail": "planned, works in any weather"}},
        "sentence": "Same load for the week, and the intervals get a dry track."}),

    (203, "missed_session", {
        "question": "I skipped Tuesday, what now?", "frame": WED("07:10"),
        "header": {"label": "MISSED SESSION", "title": "Move the tempo run to Thursday"},
        "content": {"element": "missed_session", "move": {"from": 1, "to": 3, "text": "the tempo run moves here"}, "days": [
            {"day": "Mon", "text": "Rest", "state": "done"}, {"day": "Tue", "text": "Tempo\n8 km", "state": "missed", "note": "skipped"},
            {"day": "Wed", "text": "Easy\n6 km", "today": True},
            {"day": "Thu", "text": "Tempo\n8 km", "state": "changed", "note": "was easy"},
            {"day": "Fri", "text": "Rest"}, {"day": "Sat", "text": "Easy\n8 km"}, {"day": "Sun", "text": "Long run\n16 km"}]},
        "sentence": "Thursday's easy run is dropped; do not make up the distance."}),

    (204, "week_budget", {
        "question": "How much is left this week?", "frame": BIKE("08:30"),
        "header": {"label": "WEEKLY BUDGET", "title": "5.5 of 9 hours done, 3.5 hours left"},
        "content": {"element": "week_budget", "budget": 9, "unit": "h",
                    "spent": [{"name": "Bike", "value": 3.5, "pattern": "gray"}, {"name": "Run", "value": 1.5, "pattern": "hatched"},
                              {"name": "Swim", "value": 0.5, "pattern": "dots"}],
                    "left": [{"name": "Today: long ride", "value": 3}, {"name": "Run", "value": 0.5}]},
        "sentence": "Today's 3 h ride and an easy 30 min run on Sunday fill the week."}),

    (205, "goal_probability", {
        "question": "Will I make 1:35?", "frame": RUN("19:40"),
        "header": {"label": "HALF MARATHON IN 1:35", "title": "More likely than not: 62 %"},
        "content": {"columns": [
            {"weight": 3, "element": "goal_probability", "value": 0.62, "text": "62 %", "previous": {"value": 0.45, "text": "4 weeks ago: 45 %"}},
            {"weight": 2, "element": "list", "size": "small", "points": [
                {"sign": "check", "text": "Tempo runs at 4:32 over 8 km"},
                {"sign": "check", "text": "Long run of 20 km done"},
                {"sign": "warn", "text": "Only 38 km a week, 45 would be safer"}]}]},
        "sentence": "Two more weeks at 45 km would lift it further."}),

    (206, "what_if", {
        "question": "What if I add a fourth run?", "frame": RUN("19:40"),
        "header": {"label": "WHAT IF", "right": "fitness score, forecast for 8 weeks", "title": "A fourth run: fitness 55 instead of 48"},
        "content": {"element": "what_if", "history": [38, 39, 41, 42, 42, 43, 44, 45],
                    "choices": [{"name": "4 runs: 55", "values": [46, 47.5, 49, 50.5, 52, 53, 54, 55]},
                                {"name": "3 runs: 48", "values": [45.5, 46, 46.5, 47, 47.5, 48, 48, 48]}],
                    "x": [f"W{w}" for w in range(40, 56)], "y": {"min": 35, "max": 58, "marks": [40, 50]}},
        "sentence": "Keep the fourth run easy, otherwise the risk rises faster."}),

    (207, "next_three", {
        "question": "What is coming up?", "frame": RUN("19:40"),
        "header": {"label": "NEXT SESSIONS", "title": "Long run tomorrow, then strength and tempo"},
        "content": {"element": "next_three", "sessions": [
            {"when": "Tomorrow", "name": "Long run 18 km", "detail": "easy, best between 9:30 and 11:30", "right": "1:50 h"},
            {"when": "Monday", "name": "Strength", "detail": "core and hips, at home", "right": "0:30 h"},
            {"when": "Tuesday", "name": "Tempo 3 × 2 km", "detail": "at 4:35, 2 min jog between", "right": "0:55 h"}]},
        "sentence": "Sunday stays free."}),

    (208, "rest_week_flag", {
        "question": "When is my next easy week?", "frame": BIKE("08:30"),
        "header": {"label": "EASY WEEK", "right": "hours per week", "title": "Next easy week: from Monday, 6 hours"},
        "content": {"element": "rest_week_flag", "current": 6, "flag": 7, "easy": [3], "text": "easy week: 6 h",
                    "values": [6.5, 7, 7.5, 5, 7.5, 8, 9, 6, 9, 9.5], "x": [f"W{w}" for w in range(17, 27)]},
        "sentence": "Three weeks of building are enough; W24 lets the work sink in."}),

    (209, "habit_tracker", {
        "question": "How am I doing with strength and stretching?", "frame": RUN("19:40"),
        "header": {"label": "HABITS THIS WEEK", "title": "Strength is done, stretching needs two more"},
        "content": {"element": "habit_tracker", "today": 4, "days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], "habits": [
            {"name": "Strength", "goal": 2, "done": [1, 0, 0, 1, 0, None, None]},
            {"name": "Stretching", "goal": 5, "done": [1, 1, 0, 1, 0, None, None]},
            {"name": "Core 10 min", "goal": 3, "done": [0, 1, 0, 0, 0, None, None]},
            {"name": "In bed by 23:00", "goal": 6, "done": [1, 1, 1, 0, 0, None, None]}]},
        "sentence": "Stretch tonight and on Saturday and you reach your five."}),

    (210, "season_review", {
        "question": "Which goals did I reach?", "frame": RUN("19:40"),
        "header": {"label": "SEASON REVIEW", "title": "Three of five goals reached this year"},
        "content": {"columns": [
            {"weight": 5, "element": "season_review", "goals": [
                {"goal": "Half marathon under 1:40", "result": "1:38:12 in September", "mark": "reached"},
                {"goal": "1,500 km in the year", "result": "1,640 km so far", "mark": "reached"},
                {"goal": "No injury break", "result": "none", "mark": "reached"},
                {"goal": "Strength twice a week", "result": "in 34 of 46 weeks", "mark": "partly"},
                {"goal": "10 km under 46:00", "result": "46:40 in May", "mark": "missed"}]},
            {"element": "number", "title": "Reached", "value": "3 / 5"}]},
        "sentence": "The 10 km is the open one: 40 seconds were missing."}),
]
