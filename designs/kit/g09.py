"""Kit ideas 241 to 270: explaining text, device states and interaction, first motivation elements."""
import math

from PIL import Image, ImageDraw

import render as R
from _common import RUN, BIKE, TRI, F


# ---------------------------------------------------------------- private helpers

def _para(c, t, x, y, w, size=24, bold=False, fill=0, y1=None, mid=False):
    """Wrapped text from the top edge y, returns the y below the last line."""
    for l in c.wrap(t, size, w, bold):
        if y1 is not None and y + R.LINE[size] > y1 + 4:
            c.warn.append(f"text does not fit: “{t[:30]}…”")
            break
        c.text(x + w / 2 if mid else x, y, l, size, bold, anchor="m" if mid else "l", fill=fill)
        y += R.LINE[size]
    return y


def _fit(c, t, w, h, sizes=(32, 24, 18), bold=False):
    for s in sizes:
        if len(c.wrap(t, s, w, bold)) * R.LINE[s] <= h:
            return s
    return sizes[-1]


def _btn(c, cx, cy, t, r=15, inv=True):
    """A device button or a letter in a circle."""
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=0 if inv else 255, outline=0, width=2)
    c.text(cx, cy - 13, str(t), 18, True, anchor="m", fill=255 if inv else 0)


def _sign(c, cx, cy, kind):
    if kind == "check":
        c.check(cx - 8, cy - 8, 15)
    elif kind == "warn":
        c.d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=0)
        c.d.rectangle((cx - 1, cy - 6, cx + 1, cy + 1), fill=255)
        c.d.rectangle((cx - 1, cy + 4, cx + 1, cy + 6), fill=255)
    elif kind == "cross":
        c.d.line((cx - 7, cy - 7, cx + 7, cy + 7), fill=0, width=3)
        c.d.line((cx - 7, cy + 7, cx + 7, cy - 7), fill=0, width=3)
    elif kind in ("plus", "minus"):
        c.d.rectangle((cx - 8, cy - 1, cx + 8, cy + 1), fill=0)
        if kind == "plus":
            c.d.rectangle((cx - 1, cy - 8, cx + 1, cy + 8), fill=0)
    elif kind == "active":
        c.d.polygon([(cx - 6, cy - 8), (cx - 6, cy + 8), (cx + 8, cy)], fill=0)
    elif kind == "open":
        c.d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), outline=0, width=2)
    else:
        c.d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=0)


def _dash(c, x0, y0, x1, y1, on=8, off=5, w=2):
    L = math.hypot(x1 - x0, y1 - y0) or 1
    t = 0
    while t < L:
        a, b = t / L, min(t + on, L) / L
        c.d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=0, width=w)
        t += on + off


def _dashrect(c, box):
    x0, y0, x1, y1 = box
    for a in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x0, y1, x1, y1), (x0, y0, x0, y1)):
        _dash(c, *a)


def _bubble(c, box):
    """Speech bubble with a tail at the bottom left, returns the inner box."""
    x0, y0, x1, y1 = box
    c.d.rounded_rectangle((x0, y0, x1, y1 - 10), radius=12, outline=0, width=2)
    c.d.polygon([(x0 + 26, y1 - 12), (x0 + 46, y1 - 12), (x0 + 24, y1)], fill=255)
    c.d.line((x0 + 26, y1 - 11, x0 + 24, y1, x0 + 46, y1 - 11), fill=0, width=2)
    return (x0 + 12, y0 + 6, x1 - 12, y1 - 16)


def _big(c, t, cx, cy, maxw, maxh, bold=True):
    """The 56 font with doubled or tripled pixels, for text that must carry across the room."""
    f = R.font(56, bold)
    im = Image.new("L", (int(f.getlength(t)) + 8, 80), 255)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.text((4, 0), t, font=f, fill=0)
    im = im.crop(im.point(lambda v: 255 - v).getbbox())
    k = max(1, min(4, int(maxw // im.width), int(maxh // im.height)))
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    c.img.paste(im, (round(cx - im.width / 2), round(cy - im.height / 2)))


# ---------------------------------------------------------------- 241 to 250: explaining text

def el_evidence_list(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    c.text(x0, y0 - 2, node["claim"], 24, True, maxw=x1 - x0)
    c.d.line((x0, y0 + 32, x1, y0 + 32), fill=0, width=2)
    rows = node["rows"]
    rh = min(36, (y1 - y0 - 36) / len(rows))
    if rh < 23:
        c.warn.append("evidence_list: rows too tight")
    sx0 = x0 + 30 + max(c.tw(r["name"]) for r in rows) + 16
    sx1 = sx0 + (x1 - x0) * 0.2
    vx = sx1 + 14 + max(c.tw(r["value"], 18, True) for r in rows)
    for i, r in enumerate(rows):
        cy = y0 + 36 + rh * (i + 0.5)
        _sign(c, x0 + 10, cy, r.get("sign", "check"))
        c.text(x0 + 30, cy - 12, r["name"])
        vals = r.get("values")
        if vals:
            lo, hi = min(vals), max(vals)
            pts = [(sx0 + (sx1 - sx0 - 6) * k / (len(vals) - 1), cy + rh * 0.28 - rh * 0.56 * (v - lo) / ((hi - lo) or 1)) for k, v in enumerate(vals)]
            c.d.line(pts, fill=0, width=2, joint="curve")
            c.d.ellipse((pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4), fill=0)
        c.text(vx, cy - 12, r["value"], 18, True, anchor="r")
        c.text(vx + 14, cy - 12, r.get("note", ""), 18, maxw=x1 - vx - 14)
        if i:
            c.hdots(x0, x1, y0 + 36 + rh * i, 3)


def el_confidence_note(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    by = y1 - 56
    s = _fit(c, node["answer"], x1 - x0, by - y0 - 6, (32, 24, 18), True)
    _para(c, node["answer"], x0, y0 - 2, x1 - x0, s, True, y1=by - 4)
    c.hdots(x0, x1, by, 3)
    n = node.get("steps", 10)
    k = round(node["value"] * n)
    c.text(x0, by + 7, "How sure")
    bx0, bx1 = x0 + c.tw("How sure") + 14, x0 + (x1 - x0) * 0.52
    seg = (bx1 - bx0) / n
    for i in range(n):
        b = (round(bx0 + seg * i + 2), by + 9, round(bx0 + seg * (i + 1) - 2), by + 27)
        c.d.rectangle(b, fill=0 if i < k else 255, outline=0)
    c.text(bx1 + 14, by + 7, f"{node['level']}, {k} of {n}", 18, True, maxw=x1 - bx1 - 14)
    c.text(x0, by + 32, node.get("basis", ""), 18, maxw=x1 - x0)


def el_caveat(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    _dashrect(c, (x0, y0, x1 - 1, y1 - 1))
    c.d.ellipse((x0 + 12, y0 + 10, x0 + 40, y0 + 38), fill=0)
    c.text(x0 + 26, y0 + 8, "?", 24, True, anchor="m", fill=255)
    c.text(x0 + 50, y0 + 12, node.get("heading", "What the data cannot show"), 18, True, maxw=x1 - x0 - 60)
    y = y0 + 48
    for p in node["points"]:
        c.d.rectangle((x0 + 18, y + 6, x0 + 30, y + 18), outline=0, width=2)
        y = _para(c, p, x0 + 42, y, x1 - x0 - 54, 18, y1=y1 - 6) + 5


def el_rule_of_thumb(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    bw = max(c.tw(node["badge"], 56, True), c.tw(node.get("badge_sub", ""))) + 32
    cy = (y0 + y1) / 2
    c.d.rectangle((x0, y0, x0 + bw, y1), fill=0)
    c.text(x0 + bw / 2, cy - 48, node["badge"], 56, True, anchor="m", fill=255)
    c.text(x0 + bw / 2, cy + 22, node.get("badge_sub", ""), 18, anchor="m", fill=255)
    tx = x0 + bw + 22
    y = _para(c, node["rule"], tx, y0 - 2, x1 - tx, 24, True) + 6
    rows = node["rows"]
    rh = min(40, (y1 - y) / len(rows))
    left = max(c.tw(r["name"]) for r in rows) + 12
    right = max(c.tw(r["text"], 18, True) for r in rows) + 12
    vmax = max(r["value"] for r in rows)
    fx = lambda v: tx + left + (x1 - tx - left - right) * v / vmax
    for i, r in enumerate(rows):
        ry = y + rh * (i + 0.5)
        c.text(tx, ry - 12, r["name"])
        base = r.get("base", r["value"])
        c.fill((fx(0), ry - rh * 0.3, fx(base), ry + rh * 0.3), "gray")
        c.fill((fx(base), ry - rh * 0.3, fx(r["value"]), ry + rh * 0.3), "hatched")
        c.d.rectangle([round(v) for v in (fx(0), ry - rh * 0.3, fx(r["value"]), ry + rh * 0.3)], outline=0)
        c.d.line((fx(base), ry - rh * 0.3, fx(base), ry + rh * 0.3), fill=0)
        c.text(fx(r["value"]) + 8, ry - 12, r["text"], 18, True)


def el_glossary_row(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    terms = node["terms"]
    rh = (y1 - y0) / len(terms)
    left = max(c.tw(t["term"], 24, True) for t in terms) + 24
    right = max(max(c.tw(t.get("yours", ""), 24, True), c.tw(t.get("yours_sub", "yours"))) for t in terms) + 24
    for i, t in enumerate(terms):
        cy = y0 + rh * (i + 0.5)
        if i:
            c.hdots(x0, x1, y0 + rh * i, 3)
        c.text(x0, cy - 16, t["term"], 24, True)
        lines = c.wrap(t["text"], 18, x1 - x0 - left - right)
        if len(lines) * 23 > rh:
            c.warn.append(f"glossary_row: “{t['term']}” does not fit")
        for j, l in enumerate(lines):
            c.text(x0 + left, cy - 11.5 * len(lines) + 23 * j, l)
        if t.get("yours"):
            c.text(x1, cy - 27, t["yours"], 24, True, anchor="r")
            c.text(x1, cy + 3, t.get("yours_sub", "yours"), 18, anchor="r")


def _op(c, cx, cy, op):
    if op in ("+", "−", "-"):
        c.d.rectangle((cx - 10, cy - 2, cx + 10, cy + 2), fill=0)
        if op == "+":
            c.d.rectangle((cx - 2, cy - 10, cx + 2, cy + 10), fill=0)
    elif op == "×":
        c.d.line((cx - 8, cy - 8, cx + 8, cy + 8), fill=0, width=4)
        c.d.line((cx - 8, cy + 8, cx + 8, cy - 8), fill=0, width=4)
    elif op == "/":
        c.d.line((cx - 7, cy + 16, cx + 7, cy - 16), fill=0, width=4)
    else:
        c.d.rectangle((cx - 10, cy - 7, cx + 10, cy - 3), fill=0)
        c.d.rectangle((cx - 10, cy + 3, cx + 10, cy + 7), fill=0)


def el_formula(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    parts = node["terms"] + [node["result"]]
    ops = node["ops"] + ["="]
    opw, pad = 48, 16
    dims = []
    for i, t in enumerate(parts):
        vw = c.tw(t["value"], 32, True) + (2 * pad if i == len(parts) - 1 else 0)
        lines = c.wrap(t.get("label", ""), 18, max(vw, 130))
        dims.append((max([vw] + [c.tw(l) for l in lines]), lines))
    total = sum(d[0] for d in dims) + opw * len(ops)
    if total > x1 - x0:
        c.warn.append("formula: too wide")
    x = (x0 + x1) / 2 - total / 2
    cy = (y0 + y1) / 2 - 24
    for i, (t, (w, lines)) in enumerate(zip(parts, dims)):
        last = i == len(parts) - 1
        if last:
            vw = c.tw(t["value"], 32, True) + 2 * pad
            c.d.rectangle((x + w / 2 - vw / 2, cy - 28, x + w / 2 + vw / 2, cy + 28), fill=0)
        c.text(x + w / 2, cy - 22, t["value"], 32, True, anchor="m", fill=255 if last else 0)
        for j, l in enumerate(lines):
            c.text(x + w / 2, cy + 34 + 22 * j, l, 18, anchor="m")
        x += w
        if not last:
            _op(c, x + opw / 2, cy, ops[i])
            x += opw


def el_faq_card(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    c.d.rectangle(box, outline=0, width=2)
    pad = 16
    tx = x0 + pad + 46
    w = x1 - pad - tx
    qs = _fit(c, node["question"], w, (y1 - y0) * 0.4, (32, 24), True)
    _btn(c, x0 + pad + 16, y0 + pad + R.LINE[qs] / 2, "Q", 16)
    y = _para(c, node["question"], tx, y0 + pad - 2, w, qs, True) + 8
    _dash(c, x0 + pad, y, x1 - pad, y, 3, 4, 1)
    y += 10
    s = _fit(c, node["answer"], w, y1 - pad - y, (24, 18))
    _btn(c, x0 + pad + 16, y + R.LINE[s] / 2 + 2, "A", 16, inv=False)
    _para(c, node["answer"], tx, y, w, s, y1=y1 - pad + 6)


def el_letter(c, node, box):
    x0, y0, x1, y1 = box
    f, pad = 26, 26
    c.d.line((x0, y0, x1 - f, y0, x1, y0 + f, x1, y1, x0, y1, x0, y0), fill=0, width=2)
    c.d.line((x1 - f, y0, x1 - f, y0 + f, x1, y0 + f), fill=0, width=2)
    c.text(x0 + pad, y0 + pad - 6, node["greeting"], 24, True)
    sy = y1 - pad - 60
    w = x1 - x0 - 2 * pad
    top = y0 + pad + 36
    s = _fit(c, node["content"], w, sy - 10 - top, (24, 18))
    _para(c, node["content"], x0 + pad, top, w, s, y1=sy - 10)
    c.text(x1 - pad, sy, node.get("closing", ""), 24, anchor="r")
    sx, sw = c.text(x1 - pad, sy + 30, node["signature"], 24, True, anchor="r")
    pts = [(sx + sw * k / 20, sy + 66 + 3 * math.sin(k * 0.9)) for k in range(21)]
    c.d.line(pts, fill=0, width=2, joint="curve")


def el_headline_only(c, node, box):
    x0, y0, x1, y1 = box
    _big(c, node["content"], (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - 8, y1 - y0 - 8)


def el_two_options(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    gap = 44
    w = (x1 - x0 - gap) / 2
    for i, o in enumerate(node["options"][:2]):
        bx = x0 + (w + gap) * i
        pick = o.get("pick")
        c.d.rectangle((bx, y0, bx + w, y1), outline=0, width=4 if pick else 1)
        tab = 0
        if pick:
            tag = node.get("pick_text", "my pick")
            tab = c.tw(tag, 18, True) + 20
            c.d.rectangle((bx + w - tab, y0, bx + w, y0 + 28), fill=0)
            c.text(bx + w - tab / 2, y0 + 1, tag, 18, True, anchor="m", fill=255)
        c.text(bx + 14, y0 + 6, o["name"], 24, True, maxw=w - 28 - tab)
        y = _para(c, o["detail"], bx + 14, y0 + 38, w - 28, 18) + 4
        c.hdots(bx + 10, bx + w - 10, y, 3)
        y += 5
        for e in o["effects"]:
            _sign(c, bx + 24, y + 12, e["sign"])
            y = _para(c, e["text"], bx + 44, y, w - 58, 18, y1=y1 - 6) + 2
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    c.d.ellipse((cx - 19, cy - 19, cx + 19, cy + 19), fill=255, outline=0, width=2)
    c.text(cx, cy - 13, node.get("between", "or"), 18, True, anchor="m")


# ---------------------------------------------------------------- 251 to 268: device states and interaction

def el_thinking_dots(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    h = y1 - y0 - (40 if node.get("text") else 0)
    cx, cy = (x0 + x1) / 2, y0 + h / 2
    rmax = min(h / 2 - 4, (x1 - x0) / 16)
    for i in range(3):
        x = cx + (i - 1) * rmax * 3.4
        if i < node.get("step", 2):
            r = rmax * (0.5, 0.75, 1.0)[i]
            c.d.ellipse((x - r, cy - r, x + r, cy + r), fill=0)
        else:
            r = rmax * 0.32
            c.d.ellipse((x - r, cy - r, x + r, cy + r), outline=0, width=2)
    if node.get("text"):
        c.text(cx, y1 - 32, node["text"], 24, anchor="m", maxw=x1 - x0)


def el_progress_bar_steps(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    st = node["stages"]
    n, cur, p = len(st), node["current"], node.get("progress", 0.5)
    by0 = y0 + max(30, (y1 - y0 - 96) / 2 + 12)
    by1 = by0 + 30
    seg = (x1 - x0 - 8) / n
    for i, s in enumerate(st):
        bx = x0 + 4 + seg * i
        mid = bx + seg / 2
        if i < cur:
            c.d.rectangle((bx, by0, bx + seg, by1), fill=0)
            c.check(mid - 9, by0 + 6, 17, fill=255)
        elif i == cur:
            c.fill((bx, by0, bx + seg * p, by1), "gray")
            px = bx + seg * p
            c.d.polygon([(px - 8, by0 - 12), (px + 8, by0 - 12), (px, by0 - 2)], fill=0)
            if node.get("now"):
                c.text(px, by0 - 36, node["now"], 18, True, anchor="m", lo=x0, hi=x1)
        c.d.rectangle((round(bx), round(by0), round(bx + seg), round(by1)), outline=0, width=2)
        c.text(mid, by1 + 8, s["name"], 18, i == cur, anchor="m", maxw=seg - 4)
        if s.get("sub") and i <= cur:
            c.text(mid, by1 + 31, s["sub"], 18, anchor="m", maxw=seg - 4)


def el_did_you_mean(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    heard, u = node["heard"], node["unclear"]
    a = heard.find(u)
    b = a + len(u)
    c.text(x0, y0 - 2, node.get("lead", "I understood"), 18)
    x, y, pos, sp = x0, y0 + 20, 0, c.tw(" ", 32)
    for word in heard.split(" "):
        segs = []
        for k, ch in enumerate(word):
            f = a <= pos + k < b
            if segs and segs[-1][1] == f:
                segs[-1][0] += ch
            else:
                segs.append([ch, f])
        if x + sum(c.tw(t, 32, f) for t, f in segs) > x1:
            x, y = x0, y + 40
        for t, f in segs:
            w = c.tw(t, 32, f)
            c.text(x, y, t, 32, f)
            if f:
                more = sp if (t == segs[-1][0] and pos + len(word) < b) else 0
                c.d.rectangle((x - 1, y + 41, x + w + more, y + 44), fill=0)
            x += w
        x += sp
        pos += len(word) + 1
    y += 58
    opts = node["options"]
    w = (x1 - x0 - 16 * (len(opts) - 1)) / len(opts)
    if y1 - y < 62:
        c.warn.append("did_you_mean: options do not fit")
    for i, o in enumerate(opts):
        bx = x0 + (w + 16) * i
        c.d.rectangle((bx, y, bx + w, y1), outline=0, width=2)
        cy = (y + y1) / 2
        _btn(c, bx + 30, cy, o["button"], 18)
        c.text(bx + 60, cy - 30, o["text"], 24, True, maxw=w - 68)
        c.text(bx + 60, cy + 2, o.get("sub", ""), 18, maxw=w - 68)


def el_heard_text(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    c.d.rounded_rectangle((x0 + 8, y0, x0 + 24, y0 + 26), radius=8, fill=0)
    c.d.arc((x0 + 2, y0 + 6, x0 + 30, y0 + 34), 0, 180, fill=0, width=2)
    c.d.line((x0 + 16, y0 + 34, x0 + 16, y0 + 42), fill=0, width=2)
    c.d.line((x0 + 8, y0 + 42, x0 + 24, y0 + 42), fill=0, width=2)
    R.el_wave(c, {"values": node["wave"]}, (x0 + 44, y0, x1, y0 + 44))
    t = '"' + node["content"] + '"'
    top = y0 + 54
    s = _fit(c, t, x1 - x0, y1 - top, (56, 32, 24), True)
    lines = c.wrap(t, s, x1 - x0, True)
    y = top + max(0, (y1 - top - len(lines) * R.LINE[s]) / 2) - (6 if s == 56 else 0)
    _para(c, t, x0, y, x1 - x0, s, True, mid=True)


def el_not_understood(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    lw = (x1 - x0) * 0.4
    for k, v in enumerate((0.4, 0.9, 0.55, 1.0, 0.3, 0.6, 0.2)):
        c.d.rectangle((x0 + 12 * k, y0 + 20 - 18 * v, x0 + 12 * k + 6, y0 + 20 + 18 * v), fill=0)
    c.hdots(x0 + 90, x0 + lw - 50, y0 + 20, 6)
    c.hdots(x0 + 90, x0 + lw - 50, y0 + 21, 6)
    c.text(x0 + lw - 44, y0 - 2, "?", 32, True)
    s = _fit(c, node["content"], lw - 16, y1 - y0 - 50, (32, 24), True)
    _para(c, node["content"], x0, y0 + 50, lw - 16, s, True, y1=y1)
    tx = x0 + lw + 8
    c.text(tx, y0 - 2, node.get("lead", "Try for example"), 18)
    ex = node["examples"]
    bh = (y1 - y0 - 26 - 6 * (len(ex) - 1)) / len(ex)
    for i, e in enumerate(ex):
        by = y0 + 26 + (bh + 6) * i
        ix0, iy0, ix1, iy1 = _bubble(c, (tx, by, x1, by + bh))
        t = '"' + e + '"'
        s = _fit(c, t, ix1 - ix0, iy1 - iy0, (24, 18))
        n = len(c.wrap(t, s, ix1 - ix0))
        _para(c, t, ix0, iy0 + max(0, (iy1 - iy0 - n * R.LINE[s]) / 2), ix1 - ix0, s, y1=iy1)


def el_button_hints(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["buttons"]
    dw = min((x1 - x0) * 0.3, (y1 - y0) * 1.45)
    c.d.rectangle((x0 + 2, y0 + 4, x0 + dw, y1 - 4), outline=0, width=3)
    c.d.rectangle((x0 + 14, y0 + 16, x0 + dw - 12, y1 - 16), outline=0)
    for yy in (y0 + 44, y1 - 46):
        c.hdots(x0 + 14, x0 + dw - 12, yy, 3)
    c.fill((x0 + 24, y0 + 24, x0 + 24 + dw * 0.3, y0 + 36), "gray")
    c.fill((x0 + 24, y0 + 56, x0 + dw - 40, y1 - 58), "light")
    c.fill((x0 + 24, y1 - 38, x0 + dw * 0.6, y1 - 26), "gray")
    rh = (y1 - y0 - 8) / len(rows)
    for i, r in enumerate(rows):
        cy = y0 + 4 + rh * (i + 0.5)
        c.d.rectangle((x0 + dw, cy - 13, x0 + dw + 9, cy + 13), fill=0)
        c.hdots(x0 + dw + 12, x0 + dw + 44, cy, 4)
        _btn(c, x0 + dw + 64, cy, r["button"], 18)
        tx = x0 + dw + 96
        c.text(tx, cy - 30, r["text"], 24, True, maxw=x1 - tx)
        c.text(tx, cy + 2, r.get("sub", ""), 18, maxw=x1 - tx)


def el_menu_list(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    items, sel = node["items"], node["selected"]
    rh = min(38, (y1 - y0) / len(items))
    size = 24 if rh >= 32 else 18
    lx1 = x1 - 52
    for i, it in enumerate(items):
        y = y0 + rh * i
        if i and i not in (sel, sel + 1):
            c.hdots(x0, lx1, y, 3)
        sw = c.tw(it.get("sub", ""))
        c.text(x0 + 34, y + (rh - R.LINE[size]) / 2 - 1, it["text"], size, i == sel, maxw=lx1 - x0 - 60 - sw)
        c.text(lx1 - 12, y + rh / 2 - 13, it.get("sub", ""), 18, anchor="r")
        if i == sel:
            c.d.rectangle((x0, round(y), lx1, round(y + rh)), outline=0, width=3)
            c.d.polygon([(x0 + 11, y + rh / 2 - 8), (x0 + 11, y + rh / 2 + 8), (x0 + 24, y + rh / 2)], fill=0)
    cx, top, bot = x1 - 20, y0 + 4, y0 + rh * len(items) - 4
    c.d.polygon([(cx, top), (cx - 10, top + 13), (cx + 10, top + 13)], fill=0)
    _btn(c, cx, top + 34, node.get("up", 3))
    c.d.polygon([(cx, bot), (cx - 10, bot - 13), (cx + 10, bot - 13)], fill=0)
    _btn(c, cx, bot - 34, node.get("down", 2))
    ta, tb = top + 58, bot - 58
    if tb - ta > 30:
        c.vdots(cx, ta, tb, 3)
        th = (tb - ta) / len(items)
        c.d.rectangle((cx - 3, ta + th * sel, cx + 3, ta + th * (sel + 1)), fill=0)


def el_example_questions(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    qs = node["questions"]
    cols = node.get("columns", 3)
    rows = math.ceil(len(qs) / cols)
    gap = 12
    cw, ch = (x1 - x0 - gap * (cols - 1)) / cols, (y1 - y0 - gap * (rows - 1)) / rows
    for i, q in enumerate(qs):
        bx, by = x0 + (cw + gap) * (i % cols), y0 + (ch + gap) * (i // cols)
        ix0, iy0, ix1, iy1 = _bubble(c, (bx, by, bx + cw, by + ch))
        s = _fit(c, q, ix1 - ix0, iy1 - iy0, (24, 18))
        n = len(c.wrap(q, s, ix1 - ix0))
        _para(c, q, ix0, iy0 + max(0, (iy1 - iy0 - n * R.LINE[s]) / 2), ix1 - ix0, s, y1=iy1, mid=True)


def el_battery_low(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    h = y1 - y0
    bh = min(h - 8, 140)
    bw = min(bh * 1.9, (x1 - x0) * 0.4)
    bx, by, cy = x0 + 6, y0 + (h - bh) / 2, (y0 + y1) / 2
    c.d.rectangle((bx, by, bx + bw, by + bh), outline=0, width=5)
    c.d.rectangle((bx + bw, by + bh * 0.3, bx + bw + 14, by + bh * 0.7), fill=0)
    v = max(0.0, min(1.0, node["value"]))
    c.d.rectangle((bx + 11, by + 11, bx + 11 + max(8, (bw - 22) * v), by + bh - 11), fill=0)
    ex = bx + bw * 0.58
    c.d.polygon([(ex - 8, by + bh * 0.2), (ex + 8, by + bh * 0.2), (ex + 4, by + bh * 0.62), (ex - 4, by + bh * 0.62)], fill=0)
    c.d.ellipse((ex - 7, by + bh * 0.7, ex + 7, by + bh * 0.7 + 14), fill=0)
    tx = bx + bw + 44
    _, w = c.text(tx, cy - 62, str(node["days"]), 56, True)
    c.text(tx + w + 12, cy - 34, node.get("unit", "days left"), 24)
    _para(c, node.get("text", ""), tx, cy + 10, x1 - tx, 18, y1=y1)


def el_update_running(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    r = min((y1 - y0) / 2 - 2, (x1 - x0) * 0.2)
    cx, cy = x0 + r + 6, (y0 + y1) / 2
    t = r * 0.22
    c.fill_poly(R.sector(cx, cy, r - t, r, 0, 360 * max(0.0, min(1.0, node["value"]))), "black")
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0, width=2)
    c.d.ellipse((cx - r + t, cy - r + t, cx + r - t, cy + r - t), outline=0, width=2)
    c.text(cx, cy - 34, node.get("center", ""), 32, True, anchor="m")
    c.text(cx, cy + 8, node.get("center_sub", ""), 18, anchor="m")
    tx = cx + r + 34
    _, w = c.text(tx, y0 + 4, node["from"], 24)
    c.arrow(tx + w + 12, y0 + 21, tx + w + 52, y0 + 21)
    c.text(tx + w + 66, y0 - 3, node["to"], 32, True)
    y = y0 + 48
    for s in node.get("steps", []):
        st = s.get("state", "todo")
        _sign(c, tx + 10, y + 12, {"done": "check", "active": "active"}.get(st, "open"))
        c.text(tx + 32, y, s["text"], 18, st == "active", maxw=x1 - tx - 32)
        y += 26
    if node.get("note"):
        c.text(tx, y1 - 26, node["note"], 18, True, maxw=x1 - tx)


def el_setup_code(c, node, box):
    """Stand-in pattern in the look of a QR code (finder squares, timing rows); the firmware would encode the address."""
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    n = 25
    m = int(min(y1 - y0, (x1 - x0) * 0.4) // n)
    seed = sum((i + 1) * ord(ch) for i, ch in enumerate(node["address"])) or 1
    g = [[False] * n for _ in range(n)]
    for r in range(n):
        for k in range(n):
            seed = (seed * 1103515245 + 12345) % 2 ** 31
            g[r][k] = (seed >> 16) % 2 == 0
    for k in range(n):
        g[6][k] = g[k][6] = k % 2 == 0
    for fr, fc in ((0, 0), (0, n - 7), (n - 7, 0)):
        for r in range(-1, 8):
            for k in range(-1, 8):
                if 0 <= fr + r < n and 0 <= fc + k < n:
                    g[fr + r][fc + k] = 0 <= r < 7 and 0 <= k < 7 and (r in (0, 6) or k in (0, 6) or (2 <= r <= 4 and 2 <= k <= 4))
    qx, qy = x0 + 4, y0 + (y1 - y0 - m * n) / 2
    for r in range(n):
        for k in range(n):
            if g[r][k]:
                c.d.rectangle((qx + k * m, qy + r * m, qx + k * m + m - 1, qy + r * m + m - 1), fill=0)
    tx = qx + m * n + 32
    c.text(tx, y0 - 2, node.get("network_label", "1. Join this Wi-Fi"), 18)
    c.text(tx, y0 + 20, node["network"], 24, True, maxw=x1 - tx)
    c.text(tx, y0 + 62, node.get("address_label", "2. Scan the code or open"), 18)
    c.text(tx, y0 + 84, node["address"], 32, True, maxw=x1 - tx)
    _para(c, node.get("note", ""), tx, y0 + 138, x1 - tx, 18, y1=y1)


def el_sync_status(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["sources"]
    rh = min(36, (y1 - y0 - 26) / len(rows))
    size = 24 if rh >= 30 else 18
    tcol = x0 + 30 + max(c.tw(r["name"], size) for r in rows) + 30 + max(c.tw(r["time"], size, True) for r in rows)
    c.text(x0 + 30, y0 - 2, "Source")
    c.text(tcol, y0 - 2, "Last fetch", anchor="r")
    c.text(tcol + 24, y0 - 2, "Age")
    c.d.line((x0, y0 + 23, x1, y0 + 23), fill=0, width=2)
    for i, r in enumerate(rows):
        cy = y0 + 26 + rh * (i + 0.5)
        _sign(c, x0 + 11, cy, "check" if r.get("ok", True) else "warn")
        c.text(x0 + 30, cy - R.LINE[size] / 2 - 1, r["name"], size)
        c.text(tcol, cy - R.LINE[size] / 2 - 1, r["time"], size, True, anchor="r")
        c.text(tcol + 24, cy - 12, r.get("age", ""), 18, not r.get("ok", True), maxw=x1 - tcol - 24)
        c.hdots(x0, x1, y0 + 26 + rh * (i + 1), 3)


def el_error_card(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    gap = 14
    w = (x1 - x0 - 2 * gap) / 3
    for i, (key, head) in enumerate((("failed", "What failed"), ("works", "Still works"), ("next", "What happens next"))):
        bx = x0 + (w + gap) * i
        c.d.rectangle((bx, y0, bx + w, y1), outline=0, width=4 if i == 0 else 1)
        cx, cy = bx + 30, y0 + 28
        c.d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=0 if i == 0 else 255, outline=0, width=2)
        if i == 0:
            c.d.line((cx - 7, cy - 7, cx + 7, cy + 7), fill=255, width=3)
            c.d.line((cx - 7, cy + 7, cx + 7, cy - 7), fill=255, width=3)
        elif i == 1:
            c.check(cx - 8, cy - 8, 16)
        else:
            c.d.line((cx, cy - 10, cx, cy, cx + 8, cy + 4), fill=0, width=2)
        c.text(bx + 54, y0 + 15, node[key].get("title", head), 18, True, maxw=w - 60)
        t = node[key]["text"]
        s = _fit(c, t, w - 28, y1 - y0 - 66, (24, 18))
        _para(c, t, bx + 14, y0 + 56, w - 28, s, y1=y1 - 8)


def el_quiet_mode(c, node, box):
    x0, y0, x1, y1 = box
    cx, cy, h = (x0 + x1) / 2, (y0 + y1) / 2, y1 - y0
    _big(c, node["time"], cx, cy, (x1 - x0) * 0.62, h * 0.34)
    mx, my = cx, y0 + h * 0.17
    c.d.ellipse((mx - 17, my - 17, mx + 17, my + 17), fill=0)
    c.d.ellipse((mx - 7, my - 22, mx + 25, my + 10), fill=255)
    if node.get("text"):
        c.text(cx, y1 - h * 0.17, node["text"], 18, anchor="m")


def el_page_dots(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    child = node["content"]
    R.ELEMENTS[child["element"]](c, child, (x0, y0, x1, y1 - 40))
    n, cur = node["count"], node["current"]
    cx, cy, sp = (x0 + x1) / 2, y1 - 15, 26
    c.hdots(x0, x1, y1 - 34, 3)
    for i in range(n):
        x = cx + (i - (n - 1) / 2) * sp
        if i + 1 == cur:
            c.d.ellipse((x - 8, cy - 8, x + 8, cy + 8), fill=0)
        else:
            c.d.ellipse((x - 5, cy - 5, x + 5, cy + 5), outline=0, width=2)
    ex = (n - 1) / 2 * sp + 26
    if cur > 1:
        c.d.polygon([(cx - ex - 12, cy), (cx - ex, cy - 8), (cx - ex, cy + 8)], fill=0)
        _btn(c, x0 + 14, cy, node.get("back_button", 3), 13)
        c.text(x0 + 36, cy - 13, node.get("back", "back"), 18)
    if cur < n:
        c.d.polygon([(cx + ex + 12, cy), (cx + ex, cy - 8), (cx + ex, cy + 8)], fill=0)
        _btn(c, x1 - 14, cy, node.get("next_button", 2), 13)
        c.text(x1 - 36, cy - 13, node.get("next", "next"), 18, anchor="r")


def el_follow_up_offer(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    bh = min(92, (y1 - y0) * 0.45)
    by = y1 - bh
    s = _fit(c, node["answer"], x1 - x0, by - 34 - y0, (32, 24, 18))
    _para(c, node["answer"], x0, y0 - 2, x1 - x0, s, y1=by - 34)
    c.hdots(x0, x1, by - 30, 3)
    c.text(x0, by - 27, node.get("lead", "You could ask next"), 18)
    offers = node["offers"]
    w = (x1 - x0 - 16 * (len(offers) - 1)) / len(offers)
    for i, o in enumerate(offers):
        ix0, iy0, ix1, iy1 = _bubble(c, (x0 + (w + 16) * i, by, x0 + (w + 16) * i + w, y1))
        _btn(c, ix0 + 16, (iy0 + iy1) / 2, o["button"], 16)
        tx = ix0 + 44
        fs = _fit(c, o["text"], ix1 - tx, iy1 - iy0, (24, 18))
        n = len(c.wrap(o["text"], fs, ix1 - tx))
        _para(c, o["text"], tx, iy0 + max(0, (iy1 - iy0 - n * R.LINE[fs]) / 2), ix1 - tx, fs, y1=iy1)


def _note(c, box, when, note, dashed=False):
    """A sheet from a ring pad with a date line and the note in quotes."""
    x0, y0, x1, y1 = box
    if dashed:
        _dashrect(c, (x0, y0 + 10, x1, y1 - 1))
    else:
        c.d.rectangle((x0, y0 + 10, x1, y1 - 1), outline=0, width=2)
    for k in range(int((x1 - x0 - 30) // 34) + 1):
        x = x0 + 22 + 34 * k
        c.d.ellipse((x - 5, y0 + 15, x + 5, y0 + 25), fill=255, outline=0)
        c.d.rectangle((x - 2, y0, x + 1, y0 + 20), fill=0)
    c.text(x0 + 16, y0 + 32, when, 18, maxw=x1 - x0 - 32)
    c.hdots(x0 + 16, x1 - 16, y0 + 58, 3)
    t = '"' + note + '"'
    s = _fit(c, t, x1 - x0 - 32, y1 - y0 - 74, (32, 24, 18), True)
    _para(c, t, x0 + 16, y0 + 64, x1 - x0 - 32, s, True, y1=y1 - 8)


def el_remembered_note(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    cw = (x1 - x0) * 0.52
    _note(c, (x0, y0, x0 + cw, y1), node["when"], node["note"])
    tx = x0 + cw + 28
    c.d.ellipse((tx, y0 + 6, tx + 36, y0 + 42), fill=0)
    c.check(tx + 9, y0 + 15, 18, fill=255)
    c.text(tx + 48, y0 + 8, node.get("stored", "Stored"), 24, True)
    y = y0 + 56
    for e in node.get("effects", []):
        _sign(c, tx + 10, y + 12, "dot")
        y = _para(c, e, tx + 28, y, x1 - tx - 28, 18, y1=y1) + 4


def el_forget_confirm(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    cw = (x1 - x0) * 0.56
    _note(c, (x0, y0, x0 + cw, y1), node["when"], node["note"], dashed=True)
    bx = x0 + cw + 24
    bh = (y1 - y0 - 12) / 2
    for i, (o, inv) in enumerate(((node["confirm"], True), (node["cancel"], False))):
        by = y0 + (bh + 12) * i
        c.d.rectangle((bx, by, x1, by + bh), fill=0 if inv else 255, outline=0, width=2)
        cy = by + bh / 2
        _btn(c, bx + 32, cy, o["button"], 18, inv=not inv)
        col = 255 if inv else 0
        c.text(bx + 64, cy - 30, o["text"], 24, True, fill=col, maxw=x1 - bx - 72)
        c.text(bx + 64, cy + 2, o.get("sub", ""), 18, fill=col, maxw=x1 - bx - 72)


# ---------------------------------------------------------------- 269 to 270: motivation

def _cup(c, cx, by, s, pat):
    top = by - s
    bowl = [(cx - 0.36 * s, top), (cx + 0.36 * s, top), (cx + 0.3 * s, top + 0.32 * s), (cx + 0.1 * s, top + 0.6 * s),
            (cx - 0.1 * s, top + 0.6 * s), (cx - 0.3 * s, top + 0.32 * s)]
    c.d.arc((cx - 0.56 * s, top + 0.05 * s, cx - 0.2 * s, top + 0.38 * s), 90, 270, fill=0, width=3)
    c.d.arc((cx + 0.2 * s, top + 0.05 * s, cx + 0.56 * s, top + 0.38 * s), 270, 90, fill=0, width=3)
    c.fill_poly(bowl, pat)
    c.d.line(bowl + [bowl[0]], fill=0, width=2)
    c.d.rectangle((cx - 0.05 * s, top + 0.6 * s, cx + 0.05 * s, top + 0.84 * s), fill=0)
    c.d.rectangle((cx - 0.26 * s, top + 0.84 * s, cx + 0.26 * s, by), fill=0)


def el_trophy_shelf(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    recs = node["records"]
    band = (x1 - x0) / len(recs)
    sy = y1 - 56
    size = min(band * 0.62, (sy - y0 - 12) / 1.36)
    if size < 40:
        c.warn.append("trophy_shelf: cups too small")
    for i, r in enumerate(recs):
        cx = x0 + band * (i + 0.5)
        new = r.get("new")
        s = size if new else size * 0.76
        _cup(c, cx, sy, s, "black" if new else "light")
        if new:
            for a in (-50, -25, 0, 25, 50):
                p, q = R.pol(cx, sy - s * 0.8, s * 0.56, a), R.pol(cx, sy - s * 0.8, s * 0.56 + 9, a)
                c.d.line((p[0], p[1], q[0], q[1]), fill=0, width=2)
        c.text(cx, sy + 7, r["name"], 18, True, anchor="m", maxw=band - 4)
        c.text(cx, sy + 29, f"{r['value']}, {r['date']}" if r.get("date") else r["value"], 18, anchor="m", maxw=band - 4)
    c.d.rectangle((x0, sy, x1, sy + 5), fill=0)


def el_personal_best_card(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    c.d.rectangle(box, outline=0, width=3)
    w, cy = x1 - x0, (y0 + y1) / 2
    old, new = node["old"], node["new"]
    ox = x0 + w * 0.15
    c.text(ox, cy - 50, old.get("title", "Old best"), 18, anchor="m")
    px, pw = c.text(ox, cy - 26, old["value"], 32, anchor="m")
    c.d.line((px - 6, cy - 3, px + pw + 6, cy - 3), fill=0, width=3)
    c.text(ox, cy + 18, old.get("sub", ""), 18, anchor="m")
    c.arrow(x0 + w * 0.28, cy - 4, x0 + w * 0.35, cy - 4)
    nx = x0 + w * 0.535
    c.text(nx, cy - 66, new.get("title", "New best"), 18, True, anchor="m")
    c.text(nx, cy - 48, new["value"], 56, True, anchor="m")
    c.text(nx, cy + 30, new.get("sub", ""), 18, anchor="m")
    bx0, bx1 = x0 + w * 0.74, x1 - 14
    c.d.rectangle((bx0, y0 + 14, bx1, y1 - 14), fill=0)
    c.text((bx0 + bx1) / 2, cy - 40, node["diff"], 32, True, anchor="m", fill=255)
    _para(c, node.get("diff_sub", ""), bx0 + 8, cy + 6, bx1 - bx0 - 16, 18, fill=255, y1=y1 - 14, mid=True)


ELEMENTS = {"evidence_list": el_evidence_list, "confidence_note": el_confidence_note, "caveat": el_caveat,
            "rule_of_thumb": el_rule_of_thumb, "glossary_row": el_glossary_row, "formula": el_formula, "faq_card": el_faq_card,
            "letter": el_letter, "headline_only": el_headline_only, "two_options": el_two_options,
            "thinking_dots": el_thinking_dots, "progress_bar_steps": el_progress_bar_steps, "did_you_mean": el_did_you_mean,
            "heard_text": el_heard_text, "not_understood": el_not_understood, "button_hints": el_button_hints,
            "menu_list": el_menu_list, "example_questions": el_example_questions, "battery_low": el_battery_low,
            "update_running": el_update_running, "setup_code": el_setup_code, "sync_status": el_sync_status,
            "error_card": el_error_card, "quiet_mode": el_quiet_mode, "page_dots": el_page_dots,
            "follow_up_offer": el_follow_up_offer, "remembered_note": el_remembered_note, "forget_confirm": el_forget_confirm,
            "trophy_shelf": el_trophy_shelf, "personal_best_card": el_personal_best_card}

_WAVE = [0.1, 0.3, 0.7, 0.5, 0.9, 0.4, 0.2, 0.6, 0.8, 0.3, 0.1, 0.5, 0.9, 0.7, 0.4, 0.2, 0.1, 0.6, 1.0, 0.7, 0.3, 0.5, 0.8, 0.4, 0.2,
         0.1, 0.4, 0.7, 0.9, 0.5, 0.3, 0.6, 0.8, 0.4, 0.2, 0.5, 0.7, 0.3, 0.1, 0.1, 0.4, 0.8, 0.6, 0.3, 0.2, 0.1, 0.05, 0.05]
_SHIN = "Left shin hurts after running"

SPECS = [
    (241, "evidence_list", {
        "question": "How do you know that?", "frame": RUN("19:40"),
        "header": {"label": "THE EVIDENCE", "title": "You are getting fitter: three signs agree"},
        "content": {"element": "evidence_list", "claim": "Same pace, lower heart rate than in September", "rows": [
            {"name": "Resting HR", "values": [52, 52, 51, 51, 50, 50, 49, 49], "value": "49 bpm", "note": "3 lower than in September"},
            {"name": "HR at 5:30 /km", "values": [151, 150, 149, 149, 147, 146, 145, 144], "value": "144 bpm", "note": "7 lower at the same pace"},
            {"name": "10 km time", "values": [51.4, 51.1, 50.7, 50.0], "value": "50:00", "note": "best time on 8 November"},
            {"name": "Sleep", "values": [7.1, 6.9, 7.2, 6.8, 7.0, 7.1, 6.9, 7.0], "value": "7:00 h", "note": "unchanged, so not the cause", "sign": "open"}]},
        "sentence": "Three of four measures point the same way."}),
    (242, "confidence_note", {
        "question": "How sure are you?", "frame": RUN("07:10", 41),
        "header": {"label": "MY ANSWER", "title": "Probably a cold coming, not overtraining"},
        "content": {"element": "confidence_note", "value": 0.7, "level": "fairly sure",
                    "answer": "Resting HR is 6 above normal for two days, and you trained less than usual.",
                    "basis": "Based on 30 days of resting HR and sleep. No temperature, no HRV."},
        "sentence": "Take it easy today and ask me again tomorrow morning."}),
    (243, "caveat", {
        "question": "What do you not know?", "frame": RUN("07:10", 41),
        "header": {"label": "WHAT I DO NOT KNOW", "title": "Resting HR is up, but I cannot say why"},
        "content": {"columns": [
            {"element": "line", "title": "Resting HR, 7 to 20 November", "y": {"marks": [48, 52, 56], "unit": "bpm"},
             "x": [str(d) for d in range(7, 21)], "x_show": [0, 3, 6, 9, 13],
             "series": [{"name": "Resting HR", "values": [49, 50, 49, 48, 49, 50, 49, 49, 50, 51, 52, 54, 55, 55], "points": True}]},
            {"element": "caveat", "points": ["No body temperature", "No HRV: Garmin sends none", "Stress, alcohol, late meals", "Whether an infection is starting"]}]},
        "sentence": "Tell me how you feel and I can narrow it down."}),
    (244, "rule_of_thumb", {
        "question": "How fast should I increase?", "frame": RUN("19:40"),
        "header": {"label": "RULE OF THUMB", "title": "At most 27.5 km next week"},
        "content": {"element": "rule_of_thumb", "badge": "10 %", "badge_sub": "more per week",
                    "rule": "Add no more than a tenth to your weekly distance.",
                    "rows": [{"name": "This week", "value": 25, "text": "25 km"},
                             {"name": "Next week", "value": 27.5, "base": 25, "text": "up to 27.5 km"}]},
        "sentence": "After three weeks of building, take one easier week."}),
    (245, "glossary_row", {
        "question": "What do these words mean?", "frame": RUN("19:40"),
        "header": {"label": "GLOSSARY", "title": "Three words from your training plan"},
        "content": {"element": "glossary_row", "terms": [
            {"term": "Cadence", "text": "Steps per minute while running. Shorter, quicker steps are easier on the legs.", "yours": "168", "yours_sub": "your steps/min"},
            {"term": "Threshold pace", "text": "The fastest pace you can hold for about one hour.", "yours": "5:05", "yours_sub": "your min/km"},
            {"term": "Base endurance", "text": "Easy running at which you can still talk in full sentences.", "yours": "6:10", "yours_sub": "your min/km"}]}}),
    (246, "formula", {
        "question": "How did you get to that pace?", "frame": RUN("19:40"),
        "header": {"label": "THE CALCULATION", "title": "Half marathon pace: 5:15 /km"},
        "content": {"element": "formula", "ops": ["/", "+"],
                    "terms": [{"value": "50:00", "label": "your 10 km on 8 November"}, {"value": "10", "label": "kilometres"},
                              {"value": "0:15", "label": "extra for double the distance"}],
                    "result": {"value": "5:15", "label": "per km over 21.1 km"}},
        "sentence": "At that pace you finish in about 1:51 h."}),
    (247, "faq_card", {
        "question": "Why does my watch show that?", "frame": RUN("19:40"),
        "header": {"label": "QUESTION AND ANSWER"},
        "content": {"element": "faq_card", "question": "Why does my watch show a lower VO2max in summer?",
                    "answer": "Heat raises your heart rate at the same pace, and the watch reads that as less fitness. "
                              "In August 5:30 /km cost you 152 bpm, now it costs 144. Your fitness did not drop, the air got cooler."}}),
    (248, "letter", {
        "question": "Tell me how my year was.", "frame": RUN("19:40"), "fullscreen": True,
        "header": {"label": "YOUR YEAR 2026", "right": "20 November"},
        "content": {"element": "letter", "greeting": "Dear runner,",
                    "content": "this was your steadiest year so far. You ran 1,240 km on 148 days and never paused for more than nine days in a row.\n\n"
                               "Your 10 km fell from 50:42 to 50:00, your resting heart rate from 52 to 49.\n\n"
                               "Sleep stayed your weak spot at 6:50 h a night. That is the one thing I would change next year.",
                    "closing": "See you tomorrow morning,", "signature": "your dashboard"}}),
    (249, "headline_only", {
        "question": "Just the answer.", "frame": RUN("07:10"), "fullscreen": True,
        "content": {"element": "headline_only", "content": "Yes, run."}}),
    (250, "two_options", {
        "question": "Short and hard, or long and easy?", "frame": RUN("16:20"),
        "header": {"label": "YOUR CHOICE", "title": "Both work today, long and easy fits better"},
        "content": {"element": "two_options", "options": [
            {"name": "Short and hard", "detail": "6 x 800 m at 4:40 /km, 45 minutes", "effects": [
                {"sign": "plus", "text": "Builds speed for the 10 km"}, {"sign": "minus", "text": "Two easy days needed after"},
                {"sign": "minus", "text": "Energy is only 62 today"}]},
            {"name": "Long and easy", "pick": True, "detail": "10 km at 6:10 /km, 62 minutes", "effects": [
                {"sign": "plus", "text": "Fills the week: 28 of 25 km"}, {"sign": "plus", "text": "Fresh again by tomorrow"},
                {"sign": "minus", "text": "No pace work this week"}]}]},
        "sentence": "My pick is long and easy. The decision stays with you."}),
    (251, "thinking_dots", {
        "question": "(shown while the answer is prepared)", "frame": RUN("19:40"),
        "header": {"label": "ONE MOMENT", "title": '"How was my sleep this week?"'},
        "content": {"element": "thinking_dots", "step": 2, "text": "Reading seven nights of sleep"}}),
    (252, "progress_bar_steps", {
        "question": "(shown while data is loaded)", "frame": RUN("19:32"),
        "header": {"label": "LOADING", "title": "Fetching your data: step 3 of 5"},
        "content": {"element": "progress_bar_steps", "current": 2, "progress": 0.4, "now": "12 of 30 days", "stages": [
            {"name": "Wi-Fi", "sub": "connected"}, {"name": "Garmin login", "sub": "ok"}, {"name": "Sleep and days", "sub": "30 days"},
            {"name": "Activities"}, {"name": "Weather"}]},
        "sentence": "About 20 seconds to go."}),
    (253, "did_you_mean", {
        "question": "Did you mean this week or last?", "frame": RUN("19:40"),
        "header": {"label": "DID YOU MEAN"},
        "content": {"element": "did_you_mean", "heard": '"How far did I run this week?"', "unclear": "this week", "options": [
            {"button": 2, "text": "Since Monday", "sub": "16 to 20 November, 18 km"},
            {"button": 3, "text": "The last 7 days", "sub": "14 to 20 November, 26 km"}]},
        "sentence": "Press a button or simply say it again."}),
    (254, "heard_text", {
        "question": "(shown right after speaking)", "frame": RUN("19:40"),
        "header": {"label": "I HEARD"},
        "content": {"element": "heard_text", "content": "Should I run the half marathon tomorrow?", "wave": _WAVE}}),
    (255, "not_understood", {
        "question": "(shown when the speech was unclear)", "frame": RUN("19:40"),
        "header": {"label": "SORRY"},
        "content": {"element": "not_understood", "content": "I did not catch that.",
                    "examples": ["How did I sleep this week?", "Should I run today or tomorrow?"]},
        "sentence": "Hold the button and speak a little closer to me."}),
    (256, "button_hints", {
        "question": "What do the buttons do?", "frame": RUN("19:40"),
        "header": {"label": "BUTTONS", "title": "What the three buttons do right now"},
        "content": {"element": "button_hints", "buttons": [
            {"button": 1, "text": "Hold and speak", "sub": "Short press: fetch new data"},
            {"button": 2, "text": "Next page", "sub": "Page 2 of 4: your runs"},
            {"button": 3, "text": "Back", "sub": "Press 5 times: setup portal"}]}}),
    (257, "menu_list", {
        "question": "What can I ask?", "frame": RUN("19:40"),
        "header": {"label": "WHAT YOU CAN ASK"},
        "content": {"element": "menu_list", "selected": 2, "up": 3, "down": 2, "items": [
            {"text": "How was my sleep?", "sub": "last night or the week"},
            {"text": "Am I recovered?", "sub": "energy and resting HR"},
            {"text": "What should I train today?", "sub": "plan and weather"},
            {"text": "How far am I this week?", "sub": "18 of 25 km"},
            {"text": "When is the best time to run?", "sub": "today 15:00 to 17:00"},
            {"text": "Am I getting fitter?", "sub": "pace against heart rate"},
            {"text": "What is my next race?", "sub": "in 16 days"}]},
        "sentence": "Button 1 asks the framed question."}),
    (258, "example_questions", {
        "question": "(shown when idle for a long time)", "frame": RUN("19:40"),
        "header": {"label": "ASK ME SOMETHING"},
        "content": {"element": "example_questions", "questions": [
            "How did I sleep this week?", "Should I run today or tomorrow?", "Am I ahead of last month?",
            "Why am I so tired?", "What does my week look like?", "How do I get faster over 10 km?"]}}),
    (259, "battery_low", {
        "question": "(shown by the device itself)", "frame": RUN("19:40"),
        "header": {"label": "DEVICE", "title": "Battery low: about 3 days left"},
        "content": {"element": "battery_low", "value": 0.08, "days": 3,
                    "text": "Charge me with a USB-C cable. Your data and settings stay stored."},
        "sentence": "Until then I fetch new data only once an hour."}),
    (260, "update_running", {
        "question": "(shown during an update)", "frame": RUN("19:33"),
        "header": {"label": "UPDATE", "title": "Installing version 1.0.2"},
        "content": {"element": "update_running", "value": 0.62, "center": "62 %", "center_sub": "written",
                    "from": "1.0.1", "to": "1.0.2", "note": "Please do not unplug me.", "steps": [
                        {"text": "Downloaded, 2.05 MB", "state": "done"}, {"text": "Signature checked", "state": "done"},
                        {"text": "Writing to flash", "state": "active"}, {"text": "Restart"}]}}),
    (261, "setup_code", {
        "question": "(shown in the setup portal)", "frame": RUN("19:40"),
        "header": {"label": "SETUP", "title": "Connect your phone to set me up"},
        "content": {"element": "setup_code", "network": "FitDashboard-Setup", "address": "192.168.4.1",
                    "note": "The portal closes by itself after 10 minutes without input."}}),
    (262, "sync_status", {
        "question": "Is my data up to date?", "frame": RUN("19:40"),
        "header": {"label": "DATA", "title": "Up to date, only the last run is missing"},
        "content": {"element": "sync_status", "sources": [
            {"name": "Day values", "time": "19:32", "age": "8 minutes"},
            {"name": "Sleep", "time": "19:32", "age": "8 minutes, last night is in"},
            {"name": "Activities", "time": "19:32", "age": "8 minutes"},
            {"name": "Weather", "time": "19:30", "age": "10 minutes"},
            {"name": "Pulse zones", "time": "06:02", "age": "fetched once a day"},
            {"name": "Details of last run", "time": "18:02", "age": "failed, next try 20:02", "ok": False}]}}),
    (263, "error_card", {
        "question": "(shown on errors)", "frame": RUN("19:40"),
        "header": {"label": "SOMETHING WENT WRONG", "title": "Garmin did not answer"},
        "content": {"element": "error_card",
                    "failed": {"text": "Garmin login timed out at 19:32 after three tries."},
                    "works": {"text": "Clock and weather are current. Health data is from 18:32."},
                    "next": {"text": "I try again at 19:47. Nothing for you to do."}}}),
    (264, "quiet_mode", {
        "question": "(shown at night)", "frame": RUN("02:47"), "fullscreen": True,
        "content": {"element": "quiet_mode", "time": "02:47", "text": "Quiet until 06:30"}}),
    (265, "page_dots", {
        "question": "Is there more?", "frame": RUN("19:40"),
        "header": {"label": "YOUR WEEK", "title": "Page 2 of 4: three runs, 18 km"},
        "content": {"element": "page_dots", "count": 4, "current": 2, "content": {
            "element": "table", "columns": [{"name": "Day", "width": 2}, {"name": "Distance", "align": "r"}, {"name": "Pace", "align": "r"},
                                            {"name": "Heart rate", "align": "r"}],
            "rows": [["Monday", "6.0 km", "6:05 /km", "141 bpm"], ["Wednesday", "8.0 km", "5:48 /km", "148 bpm"],
                     ["Thursday", "4.0 km", "6:20 /km", "136 bpm"]]}}}),
    (266, "follow_up_offer", {
        "question": "What could I ask next?", "frame": RUN("19:40"),
        "header": {"label": "THIS WEEK", "title": "18 of 25 km, one run to go"},
        "content": {"element": "follow_up_offer", "answer": "Three runs are done. Saturday's 7 km completes the week.", "offers": [
            {"button": 2, "text": "When is the best time on Saturday?"}, {"button": 3, "text": "How does that compare to last week?"}]}}),
    (267, "remembered_note", {
        "question": "Remember that my shin hurts.", "frame": RUN("19:40"),
        "header": {"label": "REMEMBERED", "title": "Noted: your left shin hurts"},
        "content": {"element": "remembered_note", "note": _SHIN, "when": "Friday, 20 November, 19:40", "effects": [
            "I will ask you about it on Monday", "No hard sessions suggested until then", 'Say "forget that" to delete it']}}),
    (268, "forget_confirm", {
        "question": "Forget that again.", "frame": RUN("19:42"),
        "header": {"label": "FORGET", "title": "Delete this note for good?"},
        "content": {"element": "forget_confirm", "note": _SHIN, "when": "Stored on Friday, 20 November",
                    "confirm": {"button": 1, "text": "Forget it", "sub": "cannot be undone"},
                    "cancel": {"button": 3, "text": "Keep it", "sub": "nothing changes"}}}),
    (269, "trophy_shelf", {
        "question": "What records do I hold?", "frame": RUN("19:40"),
        "header": {"label": "YOUR RECORDS", "title": "Five records, the newest is 12 days old"},
        "content": {"element": "trophy_shelf", "records": [
            {"name": "1 km", "value": "4:21", "date": "June"}, {"name": "5 km", "value": "24:05", "date": "September"},
            {"name": "10 km", "value": "50:00", "date": "8 Nov", "new": True}, {"name": "Half marathon", "value": "1:54:30", "date": "April"},
            {"name": "Longest run", "value": "24 km", "date": "October"}]},
        "sentence": "The 10 km cup is new: 50:00 on 8 November."}),
    (270, "personal_best_card", {
        "question": "Was that a best time?", "frame": F("11:05", "Sunday, 8 November", "9°, cloudy, dry", "Today: 10 km race", "Done at 10:20",
                                                      "Week 24 / 25 km", 34),
        "header": {"label": "BEST TIME", "title": "Yes: your fastest 10 km so far"},
        "content": {"element": "personal_best_card", "old": {"value": "50:42", "sub": "12 April"},
                    "new": {"value": "50:00", "sub": "today, 8 November"}, "diff": "−0:42", "diff_sub": "4 s per km faster"},
        "sentence": "You ran the second half 30 seconds faster than the first."}),
]
