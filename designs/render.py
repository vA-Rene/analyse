#!/usr/bin/env python3
"""Draws screen specs (specs/*.json) as an 800x480 black-and-white image.

A spec is what the LLM would return as its answer: a nested layout (columns/rows with a
weight) and one element from the kit in each field. This code decides nothing, it only
draws and reports when something does not fit.

  python3 render.py            all specs/*.json -> png/*.png and overview.png
  python3 render.py file.json  only this spec
  python3 render.py --measure file.json   size and capacity of every field as JSON
"""
import glob
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 800, 480
PAD = 16
FONT = os.path.join(HERE, "fonts", "NotoSans-Variable.ttf")
SIZE = {"small": 18, "normal": 24, "large": 32, "huge": 56}   # the four font sizes of the firmware
LINE = {18: 23, 24: 30, 32: 40, 56: 62}
WEIGHT = {18: 500, 24: 500, 32: 600, 56: 700}
PATTERNS = ("black", "gray", "light", "hatched", "dots", "hlines", "white")

_fonts, _patterns = {}, {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        f = ImageFont.truetype(FONT, size)
        f.set_variation_by_axes([700 if bold else WEIGHT[size], 100])
        _fonts[key] = f
    return _fonts[key]


def pattern(name):
    if name not in _patterns:
        test = {
            "black": lambda x, y: True,
            "gray": lambda x, y: (x + y) % 2 == 0,
            "light": lambda x, y: x % 2 == 0 and y % 2 == 0,
            "hatched": lambda x, y: (x + y) % 6 < 2,
            "dots": lambda x, y: x % 5 < 2 and y % 5 < 2,
            "hlines": lambda x, y: y % 4 == 0,
            "white": lambda x, y: False,
        }[name]
        im = Image.new("L", (W, H), 255)
        px = im.load()
        for y in range(H):
            for x in range(W):
                if test(x, y):
                    px[x, y] = 0
        _patterns[name] = im
    return _patterns[name]


def fmt(v, f=None):
    if f == "m:ss":
        v = round(v)
        return f"{v // 60}:{v % 60:02d}"
    if f == "h:mm":
        m = round(v * 60)
        return f"{m // 60}:{m % 60:02d}"
    if f == "clock":
        m = round(v * 60) % 1440
        return f"{m // 60}:{m % 60:02d}"
    return (f or "{:.0f}").format(v)


class Canvas:
    def __init__(self):
        self.img = Image.new("L", (W, H), 255)
        self.d = ImageDraw.Draw(self.img)
        self.d.fontmode = "1"
        self.warn = []
        self.labels = []
        self.fields = []

    def tw(self, t, size=18, bold=False):
        return font(size, bold).getlength(str(t))

    def text(self, x, y, t, size=18, bold=False, anchor="l", fill=0, maxw=None, lo=None, hi=None):
        """y is the top edge of the line. lo/hi keep the text inside a horizontal range."""
        t = str(t)
        f = font(size, bold)
        if maxw is not None and f.getlength(t) > maxw + 1:
            self.warn.append(f"text too long: “{t}”")
            while t and f.getlength(t + "…") > maxw:
                t = t[:-1]
            t += "…"
        w = f.getlength(t)
        if anchor == "m":
            x -= w / 2
        elif anchor == "r":
            x -= w
        if hi is not None:
            x = min(x, hi - w)
        if lo is not None:
            x = max(x, lo)
        self.d.text((round(x), round(y)), t, font=f, fill=fill)
        return round(x), w

    def label(self, x, y, t, anchor="m", lo=None, hi=None, bold=False):
        """Label on a white background so that it stays readable on top of lines."""
        w = self.tw(t, 18, bold)
        x0 = x - (w / 2 if anchor == "m" else w if anchor == "r" else 0)
        if hi is not None:
            x0 = min(x0, hi - w)
        if lo is not None:
            x0 = max(x0, lo)
        for (a0, b0, a1, b1, other) in self.labels:
            if x0 < a1 and a0 < x0 + w and y < b1 and b0 < y + 20:
                self.warn.append(f"labels overlap: “{other}” and “{t}”")
        self.labels.append((x0, y, x0 + w, y + 20, t))
        self.d.rectangle((x0 - 2, y + 3, x0 + w + 2, y + 22), fill=255)
        self.d.text((round(x0), round(y)), t, font=font(18, bold), fill=0)
        return x0, w

    def wrap(self, t, size, maxw, bold=False):
        lines = []
        for para in str(t).split("\n"):
            cur = ""
            for word in para.split():
                if cur and self.tw(cur + " " + word, size, bold) > maxw:
                    lines.append(cur)
                    cur = word
                else:
                    cur = (cur + " " + word).strip()
            lines.append(cur)
        return lines

    def fill(self, box, name):
        x0, y0, x1, y1 = [round(v) for v in box]
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 > x0 and y1 > y0:
            self.img.paste(pattern(name).crop((x0, y0, x1, y1)), (x0, y0))

    def fill_poly(self, pts, name):
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).polygon([(round(x), round(y)) for x, y in pts], fill=255)
        self.img.paste(pattern(name), (0, 0), mask)

    def hdots(self, x0, x1, y, step=4):
        for x in range(round(x0), round(x1), step):
            self.d.point((x, round(y)), fill=0)

    def vdots(self, x, y0, y1, step=4):
        for y in range(round(y0), round(y1), step):
            self.d.point((round(x), y), fill=0)

    def hdash(self, x0, x1, y, on=8, off=5):
        x = round(x0)
        while x < x1:
            self.d.line((x, y, min(x + on, x1), y), fill=0, width=2)
            x += on + off

    def check(self, x, y, s=14, fill=0):
        self.d.line((x, y + s * 0.55, x + s * 0.38, y + s * 0.9, x + s, y + s * 0.1), fill=fill, width=2)

    def arrow(self, x0, y0, x1, y1):
        self.d.line((x0, y0, x1, y1), fill=0, width=2)
        a = math.atan2(y1 - y0, x1 - x0)
        pts = [(x1, y1)] + [(x1 - 9 * math.cos(a + s), y1 - 9 * math.sin(a + s)) for s in (0.45, -0.45)]
        self.d.polygon(pts, fill=0)


def title(c, node, box):
    if node.get("title"):
        x0, y0, x1, y1 = box
        c.text(x0, y0 - 2, node["title"], 18, maxw=x1 - x0)
        return (x0, y0 + 24, x1, y1)
    return box


# ---------------------------------------------------------------- charts

def index_of(node, key):
    if isinstance(key, str):
        return node.get("x", []).index(key)
    return key


def marks_top(marks):
    return 26 if any(m["type"] in ("circle", "range", "event", "arrow") and m.get("text") for m in marks) else 8


def pick_labels(c, labels, show, fx, n):
    if show is not None:
        return show
    if not labels:
        return []
    widest = max(c.tw(l) for l in labels)
    dx = abs(fx(1) - fx(0)) if n > 1 else 999
    step = max(1, math.ceil((widest + 12) / max(dx, 1)))
    return list(range(n - 1, -1, -step))


def draw_marks(c, node, marks, phase, plot, box, fx, fy, half, value_at):
    px0, py0, px1, py1 = plot
    for m in marks:
        art, text = m["type"], m.get("text")
        if phase == 0:
            if art == "band":
                ya, yb = sorted((fy(m["from"]), fy(m["to"])))
                c.fill((px0, ya, px1, yb), m.get("pattern", "light"))
            if art == "range" and m.get("pattern"):
                c.fill((fx(index_of(node, m["from"])) - half, py0, fx(index_of(node, m["to"])) + half, py1), m["pattern"])
            continue
        if art == "threshold":
            y = fy(m["value"])
            c.hdash(px0, px1, y)
            if text and not m.get("legend"):
                c.label(px1 - 2, y - 24 if m.get("position") != "below" else y + 2, text, anchor="r")
        elif art == "range":
            xa, xb = fx(index_of(node, m["from"])) - half, fx(index_of(node, m["to"])) + half
            y = py0 - 4
            c.d.line((xa, y + 6, xa, y, xb, y, xb, y + 6), fill=0, width=2)
            if text:
                c.label((xa + xb) / 2, y - 24, text, lo=box[0], hi=box[2])
        elif art == "event":
            x = fx(index_of(node, m["at"]))
            c.vdots(x, py0, py1, 3)
            c.d.polygon([(x - 5, py0 - 6), (x + 5, py0 - 6), (x, py0 + 1)], fill=0)
            if text:
                c.label(x, py0 - 28, text, lo=box[0], hi=box[2])
        elif art in ("circle", "arrow"):
            i = index_of(node, m["at"])
            x, y = fx(i), fy(value_at(i, m))
            if art == "circle":
                r = m.get("radius", 10)
                c.d.ellipse((x - r, y - r, x + r, y + r), outline=0, width=2)
                if text:
                    ty = y + r + 2 if m.get("position") == "below" else y - r - 24
                    c.label(x, ty, text, lo=box[0], hi=box[2], bold=True)
            else:
                dx, dy = m.get("dx", 40), m.get("dy", -34)
                tx, ty = x + dx, y + dy
                c.arrow(tx, ty, x + (4 if dx > 0 else -4), y + (-4 if dy < 0 else 4))
                if text:
                    c.label(tx + (4 if dx > 0 else -4), ty - 22 if dy < 0 else ty, text,
                            anchor="l" if dx > 0 else "r", lo=box[0], hi=box[2], bold=True)


def y_axis(c, y, vmin, vmax, box, top):
    f = y.get("format")
    ticks = y.get("marks", [vmin, vmax])
    labels = [fmt(v, f) + (" " + y["unit"] if y.get("unit") and v == ticks[-1] else "") for v in ticks]
    left = max(c.tw(l) for l in labels) + 8
    x0, y0, x1, y1 = box
    plot = (x0 + left, y0 + top, x1 - 6, y1 - 26)
    return ticks, labels, plot


def legend(c, items, box):
    """items: (name, draw(x, y)), right-aligned in the top line."""
    x = box[2]
    for name, draw in reversed(items):
        w = c.tw(name)
        x -= w
        c.text(x, box[1] - 2, name)
        x -= 30
        draw(x, box[1] + 10)
        x -= 14


def el_line(c, node, box):
    box = title(c, node, box)
    rows = node["series"]
    marks = node.get("annotate", [])
    n = max(len(r["values"]) for r in rows)
    vals = [v for r in rows for v in r["values"] if v is not None]
    vals += [m["value"] for m in marks if m["type"] == "threshold"] + [m[k] for m in marks if m["type"] == "band" for k in ("from", "to")]
    y = node.get("y", {})
    span = (max(vals) - min(vals)) or 1
    vmin, vmax = y.get("min", min(vals) - span * 0.1), y.get("max", max(vals) + span * 0.1)
    bands = [m for m in marks if m["type"] == "band" and m.get("text")]
    has_legend = len(rows) > 1 or bands
    top = marks_top(marks) + (24 if has_legend else 0)
    ticks, labels, plot = y_axis(c, y, vmin, vmax, box, top)
    px0, py0, px1, py1 = plot
    flip = y.get("reversed")
    fx = lambda i: px0 + 6 + (px1 - px0 - 12) * (i / (n - 1) if n > 1 else 0.5)
    fy = lambda v: (py0 + (py1 - py0) * (v - vmin) / (vmax - vmin)) if flip else (py1 - (py1 - py0) * (v - vmin) / (vmax - vmin))
    first = rows[0]["values"]

    def value_at(i, m):
        if "value" in m:
            return m["value"]
        return rows[m.get("series_index", 0)]["values"][i]

    draw_marks(c, node, marks, 0, plot, box, fx, fy, 6, value_at)
    if node.get("area"):
        pts = [(fx(i), fy(v)) for i, v in enumerate(first) if v is not None]
        if len(pts) > 1:
            base = py0 if flip else py1
            c.fill_poly([(pts[0][0], base)] + pts + [(pts[-1][0], base)], node["area"] if isinstance(node["area"], str) else "light")
    for t, l in zip(ticks, labels):
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, l, anchor="r")
    c.d.line((px0, py1, px1, py1), fill=0)
    for r in rows:
        style = r.get("style", "thick")
        seg = []
        for i, v in enumerate(r["values"] + [None]):
            if v is None:
                if len(seg) > 1:
                    if style == "dotted":
                        for a, b in zip(seg, seg[1:]):
                            steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 5))
                            for s in range(steps):
                                x, yy = a[0] + (b[0] - a[0]) * s / steps, a[1] + (b[1] - a[1]) * s / steps
                                c.d.rectangle((x, yy, x + 1, yy + 1), fill=0)
                    else:
                        c.d.line(seg, fill=0, width=3 if style == "thick" else 1, joint="curve")
                elif len(seg) == 1:
                    c.d.ellipse((seg[0][0] - 2, seg[0][1] - 2, seg[0][0] + 2, seg[0][1] + 2), fill=0)
                seg = []
            else:
                seg.append((fx(i), fy(v)))
                if r.get("points"):
                    c.d.ellipse((fx(i) - 4, fy(v) - 4, fx(i) + 4, fy(v) + 4), fill=0)
    xl = node.get("x")
    for i in pick_labels(c, xl, node.get("x_show"), fx, n):
        c.d.line((fx(i), py1, fx(i), py1 + 4), fill=0)
        c.text(fx(i), py1 + 3, xl[i], anchor="m", lo=box[0], hi=box[2])
    draw_marks(c, node, marks, 1, plot, box, fx, fy, 6, value_at)
    if len(rows) > 1:
        def sample(style):
            def draw(x, yy):
                if style == "dotted":
                    for s in range(0, 24, 5):
                        c.d.rectangle((x + s, yy, x + s + 1, yy + 1), fill=0)
                else:
                    c.d.line((x, yy, x + 24, yy), fill=0, width=3 if style == "thick" else 1)
            return draw
        items = [(r["name"], sample(r.get("style", "thick"))) for r in rows]
    else:
        items = []

    def swatch(pat):
        def draw(x, yy):
            c.fill((x + 2, yy - 7, x + 24, yy + 7), pat)
        return draw
    items += [(m["text"], swatch(m.get("pattern", "light"))) for m in bands]
    if items:
        legend(c, items, box)


def el_bars(c, node, box):
    box = title(c, node, box)
    marks = node.get("annotate", [])
    stacks = node.get("stacks") or [{"name": "", "pattern": node.get("pattern", "black"), "values": node["values"]}]
    n = len(stacks[0]["values"])
    totals = [sum((s["values"][i] or 0) for s in stacks) for i in range(n)]
    y = node.get("y", {})
    vals = totals + [m["value"] for m in marks if m["type"] == "threshold"]
    vmin, vmax = y.get("min", 0), y.get("max", max(vals) * 1.12 or 1)
    lines = [m for m in marks if m["type"] == "threshold" and m.get("legend") and m.get("text")]
    top = max(marks_top(marks), 22 if node.get("show_values") else 0) + (24 if len(stacks) > 1 or lines else 0)
    ticks, labels, plot = y_axis(c, y, vmin, vmax, box, top)
    px0, py0, px1, py1 = plot
    band = (px1 - px0) / n
    bw = max(3, min(band * 0.72, 60))
    fx = lambda i: px0 + band * (i + 0.5)
    fy = lambda v: py1 - (py1 - py0) * (v - vmin) / (vmax - vmin)
    draw_marks(c, node, marks, 0, plot, box, fx, fy, band / 2, lambda i, m: m.get("value", totals[i]))
    for t, l in zip(ticks, labels):
        if t != vmin:
            c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, l, anchor="r")
    strong = node.get("highlight")
    missing = node.get("missing", [])
    for i in range(n):
        base = 0
        for s in stacks:
            v = s["values"][i]
            if not v or base + v <= vmin:
                base += v or 0
                continue
            pat = s.get("pattern", "black")
            if strong is not None and len(stacks) == 1:
                pat = "black" if i in strong else "gray"
            b = (fx(i) - bw / 2, fy(base + v), fx(i) + bw / 2, fy(max(base, vmin)))
            c.fill(b, pat)
            c.d.rectangle([round(k) for k in b], outline=0)
            base += v
        if i in missing:
            c.text(fx(i), py1 - 24, "?", anchor="m")
        if node.get("show_values") and totals[i]:
            c.text(fx(i), fy(totals[i]) - 23, fmt(totals[i], node.get("value_format", y.get("format"))), anchor="m")
    c.d.line((px0, py1, px1, py1), fill=0)
    xl = node.get("x")
    for i in pick_labels(c, xl, node.get("x_show"), fx, n):
        c.text(fx(i), py1 + 3, xl[i], anchor="m", lo=box[0], hi=box[2])
    draw_marks(c, node, marks, 1, plot, box, fx, fy, band / 2, lambda i, m: m.get("value", totals[i]))
    if len(stacks) > 1:
        def sample(pat):
            def draw(x, yy):
                c.fill((x + 4, yy - 7, x + 24, yy + 7), pat)
                c.d.rectangle((x + 4, yy - 7, x + 24, yy + 7), outline=0)
            return draw
        legend(c, [(s["name"], sample(s.get("pattern", "black"))) for s in stacks], box)
    elif lines:
        legend(c, [(m["text"], lambda x, yy: c.hdash(x, x + 24, yy)) for m in lines], box)


def el_scatter(c, node, box):
    box = title(c, node, box)
    groups = node["groups"]
    xs = [p[0] for g in groups for p in g["points"]]
    ys = [p[1] for g in groups for p in g["points"]]
    xa, ya = node.get("x_axis", {}), node.get("y", {})
    xmin, xmax = xa.get("min", min(xs)), xa.get("max", max(xs))
    ymin, ymax = ya.get("min", min(ys)), ya.get("max", max(ys))
    ticks, labels, plot = y_axis(c, ya, ymin, ymax, box, 26)
    px0, py0, px1, py1 = plot
    fx = lambda v: px0 + 8 + (px1 - px0 - 16) * (v - xmin) / (xmax - xmin)
    flip = ya.get("reversed")
    fy = lambda v: (py0 + 8 + (py1 - py0 - 16) * (v - ymin) / (ymax - ymin)) if flip else (py1 - 8 - (py1 - py0 - 16) * (v - ymin) / (ymax - ymin))
    for t, l in zip(ticks, labels):
        c.hdots(px0, px1, fy(t))
        c.text(px0 - 6, fy(t) - 12, l, anchor="r")
    c.d.line((px0, py0, px0, py1, px1, py1), fill=0)
    xt = xa.get("marks", [xmin, xmax])
    for i, t in enumerate(xt):
        c.d.line((fx(t), py1, fx(t), py1 + 4), fill=0)
        c.text(fx(t), py1 + 3, fmt(t, xa.get("format")) + (" " + xa["unit"] if xa.get("unit") and i == len(xt) - 1 else ""),
               anchor="m", lo=box[0], hi=box[2])

    def dot(form, x, yy, r=5):
        if form == "circle":
            c.d.ellipse((x - r, yy - r, x + r, yy + r), outline=0, fill=255, width=2)
        else:
            c.d.ellipse((x - r, yy - r, x + r, yy + r), fill=0)

    for g in groups:
        for p in g["points"]:
            dot(g.get("form", "dot"), fx(p[0]), fy(p[1]))
        if g.get("mean"):
            mx, my = g["mean"]
            c.hdash(px0, fx(mx), fy(my), 3, 3)
    legend(c, [(g["name"], (lambda form: lambda x, yy: dot(form, x + 14, yy))(g.get("form", "dot"))) for g in groups], box)
    for m in node.get("annotate", []):
        if m["type"] == "arrow":
            x, yy = fx(m["x"]), fy(m["y"])
            dx, dy = m.get("dx", 40), m.get("dy", -34)
            c.arrow(x + dx, yy + dy, x + (5 if dx > 0 else -5), yy + (-5 if dy < 0 else 5))
            c.label(x + dx + (4 if dx > 0 else -4), yy + dy - 22 if dy < 0 else yy + dy, m["text"],
                    anchor="l" if dx > 0 else "r", lo=box[0], hi=box[2], bold=True)


def el_timebars(c, node, box):
    """Horizontal bars on a time axis, for example the sleep window of each night."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    a = node["axis"]
    left = max(c.tw(r["name"]) for r in rows) + 10
    lines = node.get("lines", [])
    top = 24 if any(l.get("text") for l in lines) else 0
    px0, px1, py0, py1 = x0 + left, x1 - 8, y0 + top, y1 - 26
    fx = lambda h: px0 + (px1 - px0) * (h - a["from"]) / (a["to"] - a["from"])
    rh = (py1 - py0) / len(rows)
    if rh < 15:
        c.warn.append("timebars: rows too tight")
    for t in a.get("marks", []):
        c.vdots(fx(t), py0, py1, 4)
        c.text(fx(t), py1 + 3, fmt(t, "clock") if a.get("format", "clock") == "clock" else fmt(t), anchor="m", lo=x0, hi=x1)
    c.d.line((px0, py1, px1, py1), fill=0)
    strong = any(r.get("highlight") for r in rows)
    for i, r in enumerate(rows):
        cy = py0 + rh * (i + 0.5)
        c.text(x0, cy - 13, r["name"], bold=bool(r.get("highlight")))
        if r.get("from") is None:
            c.text(fx(a["from"]) + 8, cy - 13, r.get("text", "no data"))
            continue
        b = (fx(r["from"]), cy - min(rh * 0.36, 9), fx(r["to"]), cy + min(rh * 0.36, 9))
        c.fill(b, "black" if (r.get("highlight") or not strong) else "gray")
        c.d.rectangle([round(k) for k in b], outline=0)
    for l in lines:
        x = fx(l["value"])
        for yy in range(round(py0), round(py1), 8):
            c.d.line((x, yy, x, yy + 4), fill=0, width=2)
        if l.get("text"):
            c.label(x, y0 - 2, l["text"], lo=x0, hi=x1)


def el_grid(c, node, box):
    """Calendar grid: one column per week, seven rows, fill by level 0-3."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    weeks = node["weeks"]
    marks = node.get("annotate", [])
    top = 28 if any(m.get("text") for m in marks) else 4
    left = 30
    cell = min((x1 - x0 - left) / len(weeks), (y1 - y0 - top - 26) / 7)
    gx, gy = x0 + left, y0 + top
    for r, name in ((0, "Mo"), (6, "Su")):
        c.text(x0, gy + cell * r + cell / 2 - 13, name)
    for wi, col in enumerate(weeks):
        for di, lvl in enumerate(col):
            cx, cy = gx + cell * (wi + 0.5), gy + cell * (di + 0.5)
            if lvl is None:
                continue
            s = {0: 1, 1: cell * 0.2, 2: cell * 0.32, 3: cell * 0.45}[lvl]
            c.d.rectangle((cx - s, cy - s, cx + s, cy + s), fill=0)
    for wi, name in node.get("months", []):
        c.text(gx + cell * wi, gy + cell * 7 + 3, name)
    for m in marks:
        xa, xb = gx + cell * m["from"], gx + cell * (m["to"] + 1)
        if m.get("border", True):
            c.d.rectangle((xa - 1, gy - 2, xb + 1, gy + cell * 7 + 1), outline=0, width=2)
        if m.get("text"):
            c.label((xa + xb) / 2, gy - 28, m["text"], lo=x0, hi=x1, bold=True)
    return gx + cell * len(weeks)


def el_scale(c, node, box):
    """A band with segments (for example heart rate zones), pointers and a bracket."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    segs = node["segments"]
    vmin, vmax = segs[0]["from"], segs[-1]["to"]
    fx = lambda v: x0 + 4 + (x1 - x0 - 8) * (v - vmin) / (vmax - vmin)
    by0 = y0 + (y1 - y0) / 2 - 2
    by1 = by0 + 32
    for s in segs:
        b = (fx(s["from"]), by0, fx(s["to"]), by1)
        c.fill(b, s.get("pattern", "white"))
        c.d.rectangle([round(k) for k in b], outline=0)
        mid = (b[0] + b[2]) / 2
        if c.tw(s["name"]) < b[2] - b[0] - 4:
            c.text(mid, by1 + 24, s["name"], anchor="m")
        c.text(b[0], by1 + 2, fmt(s["from"], node.get("format")), anchor="m", lo=x0, hi=x1)
    c.text(fx(vmax), by1 + 2, fmt(vmax, node.get("format")) + (" " + node["unit"] if node.get("unit") else ""), anchor="r")
    b = node.get("range")
    if b:
        xa, xb = fx(b["from"]), fx(b["to"])
        yy = by0 - 8
        c.d.line((xa, yy + 6, xa, yy, xb, yy, xb, yy + 6), fill=0, width=2)
        c.label((xa + xb) / 2, yy - 25, b["text"], lo=x0, hi=x1, bold=True)
    for z in node.get("pointer", []):
        x = fx(z["value"])
        yy = by0 - 8
        c.d.polygon([(x - 7, yy - 10), (x + 7, yy - 10), (x, yy + 4)], fill=0)
        c.label(x, yy - 34 - (24 if z.get("raised") else 0), z["text"], lo=x0, hi=x1, bold=True)
        if z.get("raised"):
            c.d.line((x, yy - 34, x, yy - 10), fill=0)


def el_shares(c, node, box):
    """Horizontal 100 % bars, one row per comparison."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    names = [t["name"] for t in rows[0]["parts"]]
    left = max(c.tw(r["name"]) for r in rows) + 12
    avail = y1 - y0 - 28
    rh = min(avail / len(rows), 58)
    bh = min(28, rh - 26)
    for i, r in enumerate(rows):
        yy = y0 + rh * i
        c.text(x0, yy + bh / 2 - 12, r["name"], bold=bool(r.get("highlight")))
        total = sum(t["value"] for t in r["parts"]) or 1
        x = x0 + left
        for t in r["parts"]:
            w = (x1 - x0 - left) * t["value"] / total
            c.fill((x, yy, x + w, yy + bh), t.get("pattern", "white"))
            c.d.rectangle((round(x), round(yy), round(x + w), round(yy + bh)), outline=0)
            pct = f"{round(100 * t['value'] / total)} %"
            if w > c.tw(pct) + 4:
                c.text(x + w / 2, yy + bh + 1, pct, anchor="m")
            x += w
    x = x0 + left
    yy = y1 - 24
    for t in rows[0]["parts"]:
        c.fill((x, yy + 4, x + 22, yy + 20), t.get("pattern", "white"))
        c.d.rectangle((x, yy + 4, x + 22, yy + 20), outline=0)
        c.text(x + 28, yy, t["name"])
        x += 28 + c.tw(t["name"]) + 22
    if x > x1:
        c.warn.append("shares: legend too wide")


# ---------------------------------------------------------------- text, number, list, table, week

def el_number(c, node, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sub = c.wrap(node["sub"], 18, w) if node.get("sub") else []
    size = 56
    full = lambda s: c.tw(node["value"], s, True) + (c.tw(" " + node["unit"], 24) if node.get("unit") else 0)
    need = lambda s: (24 if node.get("title") else 0) + LINE[s] + 23 * len(sub)
    if need(56) > h or full(56) > w:
        size = 32
    if size == 32 and (need(32) > h or full(32) > w):
        size = 24   # tight field: smaller figure before anything is dropped
    while need(size) > h and sub:   # the figure matters more than the line below it
        sub.pop()
    if need(size) > h or full(size) > w:
        c.warn.append(f"number does not fit: {node.get('title', node['value'])} (the field is too small: use fewer rows beside each other or a one-line sentence)")
    y = y0 + max(0, (h - need(size)) / 2)
    cx = (x0 + x1) / 2
    if node.get("title"):
        c.text(cx, y, node["title"], 18, anchor="m", maxw=w, lo=x0)
        y += 24
    vx = cx - full(size) / 2
    c.text(vx, y - {56: 10, 32: 4, 24: 1}[size], node["value"], size, True)
    if node.get("unit"):
        c.text(vx + c.tw(node["value"], size, True), y + {56: 20, 32: 4, 24: -1}[size], " " + node["unit"], 24)
    y += LINE[size]
    for l in sub:
        c.text(cx, y, l, 18, anchor="m", lo=x0)
        y += 23


def el_text(c, node, box):
    x0, y0, x1, y1 = box
    inv, frame = node.get("inverted"), node.get("border")
    pad = 12 if (inv or frame) else 0
    if inv:
        c.d.rectangle(box, fill=0)
    elif frame:
        c.d.rectangle(box, outline=0, width=2)
    y = y0 + pad
    if node.get("title"):
        c.text(x0 + pad, y - 2, node["title"], 18, fill=255 if inv else 0, maxw=x1 - x0 - 2 * pad)
        y += 24
    order = [SIZE[node.get("size", "normal")]]
    order += [s for s in (24, 18) if s < order[0]]
    for size in order:
        lines = c.wrap(node["content"], size, x1 - x0 - 2 * pad, node.get("bold", False))
        if len(lines) * LINE[size] <= y1 - pad - y:
            break
    else:
        c.warn.append(f"text does not fit: “{node['content'][:40]}…”")
    if node.get("middle", bool(inv or frame)):
        y += max(0, (y1 - pad - y - len(lines) * LINE[size]) / 2)
    for l in lines:
        if y + LINE[size] > y1 + 4:
            break
        if node.get("centered"):
            c.text((x0 + x1) / 2, y, l, size, node.get("bold", False), anchor="m", fill=255 if inv else 0)
        else:
            c.text(x0 + pad, y, l, size, node.get("bold", False), fill=255 if inv else 0)
        y += LINE[size]


def el_list(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    size = SIZE[node.get("size", "normal")]
    y = y0
    for n, p in enumerate(node["points"], 1):
        z = p.get("sign", "dot")
        cy = y + LINE[size] / 2 + 1
        if z == "check":
            c.check(x0 + 2, cy - 8, 15)
        elif z == "warn":
            c.d.ellipse((x0, cy - 10, x0 + 20, cy + 10), fill=0)
            c.d.rectangle((x0 + 9, cy - 6, x0 + 11, cy + 1), fill=255)
            c.d.rectangle((x0 + 9, cy + 4, x0 + 11, cy + 6), fill=255)
        elif z == "open":
            c.d.ellipse((x0 + 2, cy - 8, x0 + 18, cy + 8), outline=0, width=2)
        elif z == "number":
            c.d.ellipse((x0, cy - 11, x0 + 22, cy + 11), outline=0, width=2)
            c.text(x0 + 11, cy - 13, str(n), 18, True, anchor="m")
        else:
            c.d.ellipse((x0 + 6, cy - 4, x0 + 14, cy + 4), fill=0)
        tx = x0 + 32
        if p.get("lead"):
            kw = c.tw(p["lead"] + " ", size, True)
            c.text(tx, y, p["lead"], size, True)
        else:
            kw = 0
        lines = c.wrap(p["text"], size, x1 - tx - kw)
        for l in lines:
            if y + LINE[size] > y1 + 4:
                c.warn.append("list does not fit the height")
                return
            c.text(tx + kw, y, l, size)
            y += LINE[size]
        y += 4


def el_table(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    cols = node["columns"]
    size = SIZE[node.get("size", "normal")]
    total = sum(col.get("width", 1) for col in cols)
    xs = [x0]
    for col in cols:
        xs.append(xs[-1] + (x1 - x0) * col.get("width", 1) / total)

    def cell(i, y, t, s, bold=False, fill=0):
        a = cols[i].get("align", "l")
        if a == "r":
            c.text(xs[i + 1] - 8, y, t, s, bold, anchor="r", fill=fill, maxw=xs[i + 1] - xs[i] - 10)
        elif a == "m":
            c.text((xs[i] + xs[i + 1]) / 2, y, t, s, bold, anchor="m", fill=fill)
        else:
            c.text(xs[i] + 6, y, t, s, bold, fill=fill, maxw=xs[i + 1] - xs[i] - 10)

    y = y0
    for i, col in enumerate(cols):
        cell(i, y - 2, col.get("name", ""), 18)
    y += 24
    c.d.line((x0, y, x1, y), fill=0, width=2)
    y += 3
    rh = LINE[size] + 2
    for r, row in enumerate(node["rows"]):
        if y + rh > y1 + 4:
            c.warn.append("table does not fit the height")
            break
        inv = r in node.get("highlight", [])
        if inv:
            c.d.rectangle((x0, y, x1, y + rh - 1), fill=0)
        for i, t in enumerate(row):
            cell(i, y, t, size, bold=(i == 0 and node.get("first_bold", False)), fill=255 if inv else 0)
        y += rh
        if not inv:
            c.hdots(x0, x1, y - 1, 3)


def el_week(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    days = node["days"]
    cw = (x1 - x0) / len(days)
    for i, d in enumerate(days):
        cx = x0 + cw * (i + 0.5)
        if i:
            c.d.line((x0 + cw * i, y0 + 2, x0 + cw * i, y1 - 2), fill=0)
        w = c.tw(d["day"], 24, True)
        if d.get("today"):
            c.d.rectangle((cx - w / 2 - 6, y0 + 3, cx + w / 2 + 6, y0 + 31), fill=0)
        c.text(cx, y0, d["day"], 24, True, anchor="m", fill=255 if d.get("today") else 0)
        y = y0 + 36
        for l in d.get("rows", []):
            for part in c.wrap(l, 18, cw - 8):
                c.text(cx, y, part, 18, d.get("important", False), anchor="m", maxw=cw - 6)
                y += 22
        if d.get("done"):
            c.check(cx - 8, y + 4, 16)
        if y > y1 + 4:
            c.warn.append(f"week: {d['day']} does not fit the height")


# ---------------------------------------------------------------- further shapes

def pol(cx, cy, r, a):
    """Point on a circle, 0 degrees is at the top, clockwise."""
    return (cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a)))


def sector(cx, cy, r0, r1, a0, a1):
    n = max(2, int(abs(a1 - a0) / 3))
    outer = [pol(cx, cy, r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    inner = [pol(cx, cy, r0, a1 - (a1 - a0) * i / n) for i in range(n + 1)]
    return outer + inner


def el_ring(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    sub = node.get("sub")
    h = y1 - y0 - (24 if sub else 0)
    r = min(x1 - x0, h) / 2 - 2
    cx, cy = (x0 + x1) / 2, y0 + h / 2
    t = max(10, r * 0.26)
    w = max(0.0, min(1.0, node["value"]))
    if w > 0:
        c.fill_poly(sector(cx, cy, r - t, r, 0, 360 * w), "black")
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0)
    c.d.ellipse((cx - r + t, cy - r + t, cx + r - t, cy + r - t), outline=0)
    size = 32 if r - t > 48 else 24
    c.text(cx, cy - LINE[size] / 2 - 2, node.get("center", ""), size, True, anchor="m")
    if sub:
        c.text(cx, y1 - 24, sub, 18, anchor="m", maxw=x1 - x0, lo=x0)


def el_gauge(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    r = min((x1 - x0) / 2 - 4, y1 - y0 - 46)
    cx, cy = (x0 + x1) / 2, y0 + r + 2
    ang = lambda v: -90 + 180 * v
    prev = 0
    for s in node["segments"]:
        p = sector(cx, cy, r * 0.7, r, ang(prev), ang(s["to"]))
        c.fill_poly(p, s.get("pattern", "white"))
        c.d.polygon([(round(x), round(y)) for x, y in p], outline=0)
        prev = s["to"]
    tip = pol(cx, cy, r * 0.96, ang(node["value"]))
    c.d.line((cx, cy, tip[0], tip[1]), fill=0, width=5)
    c.d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=0)
    c.text(cx - r, cy + 4, node["segments"][0].get("name", ""), 18)
    c.text(cx + r, cy + 4, node["segments"][-1].get("name", ""), 18, anchor="r")
    c.text(cx, cy + 6, node.get("center", ""), 32, True, anchor="m")


def el_clock(c, node, box):
    """24-hour dial, midnight at the top."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    r = min(x1 - x0, y1 - y0) / 2 - 24
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for b in node.get("boegen", []):
        a0, a1 = b["from"] * 15, b["to"] * 15
        if a1 < a0:
            a1 += 360
        p = sector(cx, cy, r * 0.6, r, a0, a1)
        c.fill_poly(p, b.get("pattern", "black"))
        c.d.polygon([(round(x), round(y)) for x, y in p], outline=0)
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0)
    c.d.ellipse((cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6), outline=0)
    for hh in range(24):
        a, b = pol(cx, cy, r, hh * 15), pol(cx, cy, r + (6 if hh % 6 == 0 else 3), hh * 15)
        c.d.line((a[0], a[1], b[0], b[1]), fill=0)
    for hh in node.get("marks", [0, 6, 12, 18]):
        p = pol(cx, cy, r + 17, hh * 15)
        c.text(p[0], p[1] - 12, str(hh), 18, anchor="m")
    if node.get("pointer") is not None:
        a = node["pointer"] * 15
        c.d.polygon([pol(cx, cy, r * 0.56, a), pol(cx, cy, r * 0.4, a - 9), pol(cx, cy, r * 0.4, a + 9)], fill=0)
    if node.get("center"):
        c.text(cx, cy - 16, node["center"], 24, True, anchor="m")


def el_route(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    pts = node["points"]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    s = min((x1 - x0 - 30) / ((max(xs) - min(xs)) or 1), (y1 - y0 - 30) / ((max(ys) - min(ys)) or 1))
    ox = (x0 + x1) / 2 - s * (max(xs) + min(xs)) / 2
    oy = (y0 + y1) / 2 - s * (max(ys) + min(ys)) / 2
    P = [(ox + s * x, oy + s * y) for x, y in pts]
    c.d.line(P, fill=0, width=3, joint="curve")
    if node.get("highlight"):
        a, b = node["highlight"]
        c.d.line(P[a:b + 1], fill=0, width=8, joint="curve")
    c.d.ellipse((P[0][0] - 7, P[0][1] - 7, P[0][0] + 7, P[0][1] + 7), fill=255, outline=0, width=2)
    c.d.ellipse((P[-1][0] - 6, P[-1][1] - 6, P[-1][0] + 6, P[-1][1] + 6), fill=0)
    for m in node.get("marks", []):
        x, y = P[m["at"]]
        c.d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=255, outline=0, width=2)
        c.label(x + m.get("dx", 8), y + m.get("dy", -24), m["text"], anchor="l" if m.get("dx", 8) >= 0 else "r", lo=x0, hi=x1, bold=bool(m.get("bold")))


BODY = {"head": (50, 18), "neck": (50, 34), "shoulder_l": (38, 46), "shoulder_r": (62, 46), "back": (50, 72),
        "hip": (50, 100), "thigh_l": (42, 125), "thigh_r": (58, 125), "knee_l": (35, 150), "knee_r": (65, 150),
        "shin_l": (33, 170), "shin_r": (67, 170), "foot_l": (31, 192), "foot_r": (69, 192)}


def el_body(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    s = (y1 - y0 - 8) / 200
    fx = lambda v: x0 + 14 + v * s
    fy = lambda v: y0 + 4 + v * s
    w = max(4, round(9 * s))
    for a, b in (((50, 34), (50, 100)), ((50, 46), (24, 92)), ((50, 46), (76, 92)), ((50, 100), (35, 150)), ((35, 150), (31, 192)),
                 ((50, 100), (65, 150)), ((65, 150), (69, 192))):
        c.d.line((fx(a[0]), fy(a[1]), fx(b[0]), fy(b[1])), fill=0, width=w)
        c.d.ellipse((fx(b[0]) - w / 2, fy(b[1]) - w / 2, fx(b[0]) + w / 2, fy(b[1]) + w / 2), fill=0)
    c.d.ellipse((fx(50) - 14 * s, fy(18) - 14 * s, fx(50) + 14 * s, fy(18) + 14 * s), fill=0)
    tx = fx(100) + 26
    for m in node.get("annotate", []):
        px, py = BODY[m["part"]]
        r = max(11, 14 * s)
        c.d.ellipse((fx(px) - r, fy(py) - r, fx(px) + r, fy(py) + r), outline=0, width=3)
        c.d.line((fx(px) + r, fy(py), tx - 6, fy(py)), fill=0)
        c.text(tx, fy(py) - 24, m["text"], 18, True, maxw=x1 - tx)
        if m.get("sub"):
            c.text(tx, fy(py) - 2, m["sub"], 18, maxw=x1 - tx)


def el_stages(c, node, box):
    """Step chart, for example sleep stages over the night."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    names = node["stages"]
    pats = node.get("pattern", ["white", "hatched", "gray", "black"])
    a = node["axis"]
    left = max(c.tw(n) for n in names) + 10
    px0, px1, py0, py1 = x0 + left, x1 - 8, y0, y1 - 26
    rh = (py1 - py0) / len(names)
    fx = lambda v: px0 + (px1 - px0) * (v - a["from"]) / (a["to"] - a["from"])
    for i, n in enumerate(names):
        c.text(x0, py0 + rh * (i + 0.5) - 13, n)
        c.hdots(px0, px1, py0 + rh * (i + 0.5), 6)
    for t in a.get("marks", []):
        c.text(fx(t), py1 + 3, fmt(t, "clock"), anchor="m", lo=x0, hi=x1)
    c.d.line((px0, py1, px1, py1), fill=0)
    last = None
    for s in node["spans"]:
        cy = py0 + rh * (s["stage"] + 0.5)
        b = (fx(s["from"]), cy - rh * 0.34, fx(s["to"]), cy + rh * 0.34)
        if last is not None:
            c.d.line((b[0], last, b[0], cy), fill=0)
        c.fill(b, pats[s["stage"] % len(pats)])
        c.d.rectangle([round(k) for k in b], outline=0)
        last = cy


def el_radar(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    axes = node["axes"]
    n = len(axes)
    two = len(node["series"]) > 1
    r = min((x1 - x0) / 2 - max(c.tw(a) for a in axes) - 10, (y1 - y0 - (24 if two else 0)) / 2 - 24)
    cx, cy = (x0 + x1) / 2, y0 + 24 + r
    for f in (0.5, 1.0):
        c.d.polygon([pol(cx, cy, r * f, 360 * i / n) for i in range(n)], outline=0)
    for i, name in enumerate(axes):
        p = pol(cx, cy, r, 360 * i / n)
        c.d.line((cx, cy, p[0], p[1]), fill=0)
        q = pol(cx, cy, r + 8, 360 * i / n)
        anchor = "m" if abs(q[0] - cx) < 6 else ("l" if q[0] > cx else "r")
        c.text(q[0], q[1] - (24 if q[1] < cy - r * 0.8 else 12 if q[1] < cy + r * 0.5 else 4), name, 18, anchor=anchor)
    for k, row in enumerate(node["series"]):
        P = [pol(cx, cy, r * v, 360 * i / n) for i, v in enumerate(row["values"])]
        if k == 0:
            c.fill_poly(P, "light")
            c.d.line(P + [P[0]], fill=0, width=3, joint="curve")
            for p in P:
                c.d.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=0)
        else:
            for a, b in zip(P, P[1:] + [P[0]]):
                steps = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 6))
                for s in range(steps):
                    x, y = a[0] + (b[0] - a[0]) * s / steps, a[1] + (b[1] - a[1]) * s / steps
                    c.d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=0)
    if two:
        def solid(x, y):
            c.d.line((x, y, x + 24, y), fill=0, width=3)

        def dotted(x, y):
            for s in range(0, 24, 6):
                c.d.rectangle((x + s, y - 1, x + s + 2, y + 1), fill=0)
        legend(c, [(node["series"][0]["name"], solid), (node["series"][1]["name"], dotted)], (x0, y1 - 22, x1, y1))


def el_month(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    start, n = node["start_weekday"], node["days"]
    rows = math.ceil((start + n) / 7)
    cw, ch = (x1 - x0) / 7, (y1 - y0 - 22) / rows
    for i, t in enumerate(("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")):
        c.text(x0 + cw * (i + 0.5), y0 - 3, t, 18, anchor="m")
    marks = node.get("marks", {})
    for day in range(1, n + 1):
        k = start + day - 1
        bx, by = x0 + cw * (k % 7), y0 + 22 + ch * (k // 7)
        c.d.rectangle((bx, by, bx + cw, by + ch), outline=0)
        inv = day in node.get("highlight", [])
        if inv:
            c.d.rectangle((bx, by, bx + cw, by + ch), fill=0)
        if day == node.get("today"):
            c.d.rectangle((bx + 2, by + 2, bx + cw - 2, by + ch - 2), outline=255 if inv else 0, width=2)
        col = 255 if inv else 0
        c.text(bx + 6, by + ch / 2 - 13, str(day), 18, fill=col)
        sx, sy = bx + cw - 16, by + ch / 2
        m = marks.get(str(day))
        if m == "dot":
            c.d.ellipse((sx - 5, sy - 5, sx + 5, sy + 5), fill=col)
        elif m == "large":
            c.d.rectangle((sx - 8, sy - 8, sx + 8, sy + 8), fill=col)
        elif m == "ring":
            c.d.ellipse((sx - 6, sy - 6, sx + 6, sy + 6), outline=col, width=2)
        elif m == "cross":
            c.d.line((sx - 6, sy - 6, sx + 6, sy + 6), fill=col, width=2)
            c.d.line((sx - 6, sy + 6, sx + 6, sy - 6), fill=col, width=2)


def el_hbars(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    sw = node.get("threshold")
    top = 24 if sw and sw.get("text") else 0
    left = max(c.tw(r["name"], 18, bool(r.get("highlight"))) for r in rows) + 12
    right = max(c.tw(r.get("text", "")) for r in rows) + 10
    vmax = node.get("max", max([r["value"] for r in rows] + ([sw["value"]] if sw else [])))
    rh = min(36, (y1 - y0 - top) / len(rows))
    if rh < 22:
        c.warn.append("hbars: rows too tight")
    strong = any(r.get("highlight") for r in rows)
    fx = lambda v: x0 + left + (x1 - x0 - left - right) * v / vmax
    for i, r in enumerate(rows):
        cy = y0 + top + rh * (i + 0.5)
        c.text(x0, cy - 13, r["name"], 18, bool(r.get("highlight")))
        b = (x0 + left, cy - rh * 0.3, fx(r["value"]), cy + rh * 0.3)
        c.fill(b, r.get("pattern", "black" if (r.get("highlight") or not strong) else "gray"))
        c.d.rectangle([round(k) for k in b], outline=0)
        c.text(b[2] + 8, cy - 13, r.get("text", ""), 18, bool(r.get("highlight")))
    if sw:
        x = fx(sw["value"])
        for yy in range(round(y0 + top), round(y0 + top + rh * len(rows)), 8):
            c.d.line((x, yy, x, yy + 4), fill=0, width=2)
        if sw.get("text"):
            c.label(x, y0 - 2, sw["text"], lo=x0, hi=x1)


def el_blocks(c, node, box):
    """Structure of a session: width is duration, height is intensity."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    parts = node["parts"]
    total = sum(p["min"] for p in parts)
    py1, py0 = y1 - 26, y0 + 24
    x = x0
    for p in parts:
        w = (x1 - x0) * p["min"] / total
        hgt = (py1 - py0) * p["height"]
        b = (x, py1 - hgt, x + w, py1)
        c.fill(b, "black" if p["height"] > 0.75 else "gray" if p["height"] > 0.45 else "light")
        c.d.rectangle([round(k) for k in b], outline=0)
        if p.get("text") and c.tw(p["text"]) < w + 20:
            c.text(x + w / 2, py1 - hgt - 24, p["text"], 18, anchor="m", lo=x0, hi=x1)
        if p.get("sub") and c.tw(p["sub"]) < w - 2:
            c.text(x + w / 2, py1 + 3, p["sub"], 18, anchor="m")
        x += w
    c.d.line((x0, py1, x1, py1), fill=0)


def el_seesaw(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    L, R = node["left"], node["right"]
    cx = (x0 + x1) / 2
    base = y1 - 4
    py = base - 40
    half = (x1 - x0) * 0.36
    a = math.radians(max(-11, min(11, (L["value"] - R["value"]) * 0.35)))
    lx, ly = cx - half * math.cos(a), py + half * math.sin(a)
    rx, ry = cx + half * math.cos(a), py - half * math.sin(a)
    c.d.polygon([(cx, py), (cx - 26, base), (cx + 26, base)], fill=0)
    c.d.line((lx, ly, rx, ry), fill=0, width=6)
    for (bx, by), s, heavy in (((lx, ly), L, L["value"] >= R["value"]), ((rx, ry), R, R["value"] > L["value"])):
        size = 40 + 34 * s["value"] / max(L["value"], R["value"])
        b = (bx - size / 2, by - 4 - size, bx + size / 2, by - 4)
        c.d.rectangle(b, fill=0 if heavy else 255, outline=0, width=2)
        c.text(bx, by - 4 - size / 2 - 16, str(s.get("text", s["value"])), 24, True, anchor="m", fill=255 if heavy else 0)
        c.text(bx, by - 4 - size - 26, s["name"], 18, anchor="m", lo=x0, hi=x1)


def el_battery(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    sub = node.get("sub")
    h = min(y1 - y0 - (26 if sub else 0), (x1 - x0) * 0.5)
    w = min(x1 - x0 - 16, h * 2.3)
    bx0 = (x0 + x1) / 2 - w / 2 - 6
    by0 = y0 + (y1 - y0 - (26 if sub else 0) - h) / 2
    c.d.rectangle((bx0, by0, bx0 + w, by0 + h), outline=0, width=4)
    c.d.rectangle((bx0 + w, by0 + h * 0.3, bx0 + w + 12, by0 + h * 0.7), fill=0)
    v = max(0.0, min(1.0, node["value"]))
    c.fill((bx0 + 8, by0 + 8, bx0 + 8 + (w - 16) * v, by0 + h - 8), "black" if v < 0.25 else "gray")
    t = node.get("center", "")
    size = 56 if h > 90 else 32
    tw = c.tw(t, size, True)
    c.d.rectangle((bx0 + w / 2 - tw / 2 - 8, by0 + h / 2 - LINE[size] / 2 + 4, bx0 + w / 2 + tw / 2 + 8, by0 + h / 2 + LINE[size] / 2), fill=255, outline=0)
    c.text(bx0 + w / 2, by0 + h / 2 - LINE[size] / 2 - (6 if size == 56 else 0), t, size, True, anchor="m")
    if sub:
        c.text((x0 + x1) / 2, y1 - 24, sub, 18, anchor="m", maxw=x1 - x0, lo=x0)


def el_sunarc(c, node, box):
    """Sun arc from sunrise to sunset with a marked time window."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    rise, down = node["sunrise"], node["sunset"]
    hy = y1 - 28
    xa, xb = x0 + 40, x1 - 40
    cx, rx = (xa + xb) / 2, (xb - xa) / 2
    ry = min(hy - y0 - 30, rx)
    P = lambda t: (cx - rx * math.cos(math.pi * (t - rise) / (down - rise)), hy - ry * math.sin(math.pi * (t - rise) / (down - rise)))
    c.d.line((x0, hy, x1, hy), fill=0, width=2)
    for i in range(0, 121):
        p = P(rise + (down - rise) * i / 120)
        c.d.rectangle((p[0], p[1], p[0] + 1, p[1] + 1), fill=0)
    f = node.get("window")
    if f:
        seg = [P(f["from"] + (f["to"] - f["from"]) * i / 20) for i in range(21)]
        c.d.line(seg, fill=0, width=9, joint="curve")
        mid = seg[10]
        c.label(mid[0], mid[1] - 34, f["text"], lo=x0, hi=x1, bold=True)
    c.text(xa, hy + 3, fmt(rise, "clock"), 18, anchor="m")
    c.text(xb, hy + 3, fmt(down, "clock"), 18, anchor="m")
    now = node.get("now")
    if now is not None and rise < now < down:
        p = P(now)
        for k in range(8):
            a, b = pol(p[0], p[1], 13, k * 45), pol(p[0], p[1], 19, k * 45)
            c.d.line((a[0], a[1], b[0], b[1]), fill=0, width=2)
        c.d.ellipse((p[0] - 10, p[1] - 10, p[0] + 10, p[1] + 10), fill=255, outline=0, width=2)


def el_trends(c, node, box):
    """Several values below each other, each with a small curve and a direction."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    rows = node["rows"]
    rh = min(44, (y1 - y0) / len(rows))
    size = 24 if rh >= 30 else 18
    left = max(c.tw(r["name"], size) for r in rows) + 16
    right = max(c.tw(r["value"], size, True) for r in rows) + 34
    for i, r in enumerate(rows):
        cy = y0 + rh * (i + 0.5)
        c.text(x0, cy - LINE[size] / 2, r["name"], size)
        vals = r["values"]
        lo, hi = min(vals), max(vals)
        sx0, sx1 = x0 + left, x1 - right - 10
        pts = [(sx0 + (sx1 - sx0) * k / (len(vals) - 1), cy + rh * 0.3 - rh * 0.6 * ((v - lo) / ((hi - lo) or 1))) for k, v in enumerate(vals)]
        c.d.line(pts, fill=0, width=2, joint="curve")
        c.d.ellipse((pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4), fill=0)
        c.text(x1 - 28, cy - LINE[size] / 2, r["value"], size, True, anchor="r")
        ax = x1 - 12
        t = r.get("trend", "flat")
        if t == "up":
            c.d.polygon([(ax, cy - 8), (ax - 8, cy + 6), (ax + 8, cy + 6)], fill=0)
        elif t == "down":
            c.d.polygon([(ax, cy + 8), (ax - 8, cy - 6), (ax + 8, cy - 6)], fill=0)
        else:
            c.d.rectangle((ax - 8, cy - 2, ax + 8, cy + 2), fill=0)
        if i:
            c.hdots(x0, x1, y0 + rh * i, 4)


def el_mountain(c, node, box):
    """Metres climbed as mountains: each full mountain is one summit."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    ratio = node["value"] / node["summit"]
    count = min(5, math.ceil(ratio))
    by = y1 - 4
    hh = y1 - y0 - 34
    bw = min((x1 - x0) / count - 8, hh * 1.5)
    start = (x0 + x1) / 2 - (bw + 8) * count / 2
    shape = [(0, 0), (0.22, 0.48), (0.3, 0.42), (0.5, 1), (0.62, 0.7), (0.7, 0.76), (1, 0)]
    for i in range(count):
        f = max(0.0, min(1.0, ratio - i))
        ox = start + (bw + 8) * i
        P = [(ox + bw * px, by - hh * py) for px, py in shape]
        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)
        md.polygon([(round(x), round(y)) for x, y in P], fill=255)
        md.rectangle((0, 0, W, round(by - hh * f)), fill=0)
        c.img.paste(pattern("black" if f >= 1 else "gray"), (0, 0), mask)
        c.d.line(P + [P[0]], fill=0, width=2)
        if i == 0:
            c.text(ox + bw * 0.5, by - hh - 26, f"{node['name']} {node['summit']:,} m", 18, anchor="m", lo=x0, hi=x1)


def el_timeline(c, node, box):
    """Timeline with labelled points, alternating above and below."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    cy = (y0 + y1) / 2
    fx = lambda v: x0 + 24 + (x1 - x0 - 48) * (v - node["from"]) / (node["to"] - node["from"])
    for s in node.get("spans", []):
        c.fill((fx(s["from"]), cy - 8, fx(s["to"]), cy + 8), s.get("pattern", "gray"))
        c.d.rectangle((round(fx(s["from"])), round(cy - 8), round(fx(s["to"])), round(cy + 8)), outline=0)
    c.d.line((fx(node["from"]), cy, fx(node["to"]), cy), fill=0, width=3)
    for i, p in enumerate(node["points"]):
        x = fx(p["at"])
        up = p.get("above", i % 2 == 0)
        c.d.line((x, cy - 16, x, cy + 16), fill=0, width=2)
        c.d.ellipse((x - 6, cy - 6, x + 6, cy + 6), fill=0 if p.get("highlight") else 255, outline=0, width=2)
        if up:
            if p.get("sub"):
                c.label(x, cy - 66, p["text"], lo=x0, hi=x1, bold=True)
                c.label(x, cy - 44, p["sub"], lo=x0, hi=x1)
            else:
                c.label(x, cy - 44, p["text"], lo=x0, hi=x1, bold=True)
        else:
            c.label(x, cy + 20, p["text"], lo=x0, hi=x1, bold=True)
            if p.get("sub"):
                c.label(x, cy + 42, p["sub"], lo=x0, hi=x1)


def el_waterfall(c, node, box):
    """How a number comes about: start, steps up and down, result."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    steps = node["steps"]
    cum = [node["start"]["value"]]
    for s in steps:
        cum.append(cum[-1] + s["value"])
    items = [(node["start"]["name"], 0, cum[0], "black", str(cum[0]))]
    for i, s in enumerate(steps):
        items.append((s["name"], cum[i], cum[i + 1], "hatched" if s["value"] < 0 else "gray", ("+" if s["value"] > 0 else "−") + str(abs(s["value"]))))
    items.append((node["end"]["name"], 0, cum[-1], "black", str(cum[-1])))
    vmax = max(cum) * 1.08
    py0, py1 = y0 + 24, y1 - 26
    band = (x1 - x0) / len(items)
    fy = lambda v: py1 - (py1 - py0) * v / vmax
    for i, (name, a, b, pat, label) in enumerate(items):
        cx = x0 + band * (i + 0.5)
        bb = (cx - band * 0.34, fy(max(a, b)), cx + band * 0.34, fy(min(a, b)))
        c.fill(bb, pat)
        c.d.rectangle([round(k) for k in bb], outline=0)
        c.text(cx, bb[1] - 24, label, 18, True, anchor="m")
        c.text(cx, py1 + 3, name, 18, anchor="m", maxw=band - 2, lo=x0)
        if i < len(items) - 1:
            c.hdots(cx + band * 0.34, cx + band * 0.66, fy(b), 3)
    c.d.line((x0, py1, x1, py1), fill=0)


def el_compass(c, node, box):
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    r = min(x1 - x0, y1 - y0) / 2 - 26
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=0, width=2)
    for a, t in ((0, "N"), (90, "E"), (180, "S"), (270, "W")):
        p = pol(cx, cy, r + 15, a)
        c.text(p[0], p[1] - 13, t, 18, True, anchor="m")
        q0, q1 = pol(cx, cy, r - 8, a), pol(cx, cy, r, a)
        c.d.line((q0[0], q0[1], q1[0], q1[1]), fill=0, width=2)
    a = node["wind_from"]
    s, e = pol(cx, cy, r * 0.82, a), pol(cx, cy, r * 0.7, a + 180)
    c.d.line((s[0], s[1], e[0], e[1]), fill=0, width=6)
    tip = pol(cx, cy, r * 0.86, a + 180)
    c.d.polygon([tip, pol(cx, cy, r * 0.58, a + 180 - 16), pol(cx, cy, r * 0.58, a + 180 + 16)], fill=0)
    if node.get("heading") is not None:
        b = node["heading"]
        for k in range(0, int(r * 0.7), 8):
            p = pol(cx, cy, k, b)
            c.d.ellipse((p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2), fill=0)
        tip = pol(cx, cy, r * 0.82, b)
        c.d.polygon([tip, pol(cx, cy, r * 0.62, b - 12), pol(cx, cy, r * 0.62, b + 12)], outline=0, fill=255)


def el_wave(c, node, box):
    x0, y0, x1, y1 = box
    vals = node["values"]
    band = (x1 - x0) / len(vals)
    cy = (y0 + y1) / 2
    for i, v in enumerate(vals):
        hgt = max(3, (y1 - y0) / 2 * v)
        c.d.rectangle((x0 + band * i + band * 0.25, cy - hgt, x0 + band * i + band * 0.75, cy + hgt), fill=0)


def el_buttons(c, node, box):
    """Choice via the buttons on the device."""
    box = title(c, node, box)
    x0, y0, x1, y1 = box
    opts = node["options"]
    gap = 16
    w = (x1 - x0 - gap * (len(opts) - 1)) / len(opts)
    for i, o in enumerate(opts):
        bx = x0 + (w + gap) * i
        c.d.rectangle((bx, y0, bx + w, y1), outline=0, width=3 if o.get("highlight") else 1)
        c.d.ellipse((bx + 12, y0 + 12, bx + 48, y0 + 48), fill=0)
        c.text(bx + 30, y0 + 14, str(o["button"]), 24, True, anchor="m", fill=255)
        c.text(bx + 58, y0 + 18, "Button", 18)
        y = y0 + 58
        for l in c.wrap(o["text"], 24, w - 24):
            if y + 30 > y1:
                c.warn.append("buttons: text does not fit")
                break
            c.text(bx + 12, y, l, 24)
            y += 30


ELEMENTS = {"ring": el_ring, "gauge": el_gauge, "clock": el_clock, "route": el_route, "body": el_body, "stages": el_stages,
            "radar": el_radar, "month": el_month, "hbars": el_hbars, "blocks": el_blocks, "seesaw": el_seesaw,
            "battery": el_battery, "sunarc": el_sunarc, "trends": el_trends, "mountain": el_mountain, "timeline": el_timeline,
            "waterfall": el_waterfall, "compass": el_compass, "wave": el_wave, "buttons": el_buttons,
            "line": el_line, "bars": el_bars, "scatter": el_scatter, "timebars": el_timebars, "grid": el_grid,
            "scale": el_scale, "shares": el_shares, "number": el_number, "text": el_text, "list": el_list,
            "table": el_table, "week": el_week}


def layout(c, node, box):
    if node.get("box"):
        c.d.rectangle(box, outline=0, width=3 if node["box"] == "thick" else 1)
        box = (box[0] + 12, box[1] + 8, box[2] - 12, box[3] - 8)
    x0, y0, x1, y1 = box
    for key, horizontal in (("columns", True), ("rows", False)):
        if key in node and "element" not in node:
            kids = node[key]
            gap = node.get("gap", 20 if horizontal else 12)
            total = sum(k.get("weight", 1) for k in kids)
            span = (x1 - x0 if horizontal else y1 - y0) - gap * (len(kids) - 1)
            pos = x0 if horizontal else y0
            for i, k in enumerate(kids):
                size = span * k.get("weight", 1) / total
                b = (pos, y0, pos + size, y1) if horizontal else (x0, pos, x1, pos + size)
                layout(c, k, tuple(round(v) for v in b))
                pos += size + gap
                if i < len(kids) - 1 and node.get("divider", horizontal):
                    m = round(pos - gap / 2)
                    c.d.line((m, y0, m, y1) if horizontal else (x0, m, x1, m), fill=0)
            return
    if x1 - x0 < 110 or y1 - y0 < 44:
        c.warn.append(f"field too small for {node.get('element')}: {x1 - x0}×{y1 - y0}")
    c.fields.append({"element": node["element"], "width": x1 - x0, "height": y1 - y0,
                     "chars_per_line": {str(s): int((x1 - x0) / (c.tw("abcdefghij klmnopqrst", s) / 21)) for s in (18, 24, 32)},
                     "rows": {str(s): int((y1 - y0) / LINE[s]) for s in (18, 24, 32)}})
    ELEMENTS[node["element"]](c, node, box)


def render(spec):
    c = Canvas()
    top, bottom = 4, H - 6
    r = spec.get("frame")
    if r and not spec.get("fullscreen"):
        c.text(PAD, 4, r["time"], 56, True)
        c.text(186, 14, r["date"], 24)
        c.text(186, 48, r.get("weather", ""), 18, maxw=W - 186 - PAD)
        c.d.line((0, 90, W, 90), fill=0)
        c.d.line((0, 391, W, 391), fill=0)
        c.text(PAD, 395, "TODAY", 18)
        c.text(PAD, 415, r.get("today", ""), 24, True, maxw=470)
        c.text(PAD, 448, r.get("next", ""), 18, maxw=500)
        c.text(W - PAD, 395, r.get("week", ""), 18, anchor="r")
        c.text(W - PAD, 415, r.get("energy", ""), 24, True, anchor="r")
        c.text(W - PAD, 448, "Hold button and speak", 18, anchor="r")
        top, bottom = 94, 386
    y = top
    k = spec.get("header", {})
    if k.get("label"):
        c.text(PAD, y, k["label"], 18, maxw=W - 2 * PAD - (c.tw(k.get("right", "")) + 12 if k.get("right") else 0))
        if k.get("right"):
            c.text(W - PAD, y, k["right"], 18, anchor="r")
        y += 22
    if k.get("title"):
        c.text(PAD, y - 2, k["title"], 32, maxw=W - 2 * PAD)
        y += 44
    lines = c.wrap(spec["sentence"], 24, W - 2 * PAD) if spec.get("sentence") else []
    if len(lines) > 2:
        c.warn.append("sentence longer than two lines")
        lines = lines[:2]
    sy = bottom - 30 * len(lines) - (2 if lines else 0)
    for i, l in enumerate(lines):
        c.text(PAD, sy + 30 * i, l, 24)
    layout(c, spec["content"], (PAD, y + 4, W - PAD, sy - (8 if lines else 0)))
    render.fields = c.fields
    return c.img.point(lambda v: 0 if v < 128 else 255).convert("1"), c.warn


def overview(items, path=None, cols=None, caption=None):
    cols = cols or (4 if len(items) > 30 else 3)
    tw, th, cap = 400, 240, 54
    rows = math.ceil(len(items) / cols)
    sheet = Image.new("L", (cols * (tw + 24) + 24, rows * (th + cap + 20) + 24), 255)
    d = ImageDraw.Draw(sheet)
    cv = Canvas()
    f = font(18)
    for i, (name, spec, img) in enumerate(items):
        x = 24 + (i % cols) * (tw + 24)
        y = 24 + (i // cols) * (th + cap + 20)
        sheet.paste(img.convert("L").resize((tw, th), Image.LANCZOS), (x, y))
        d.rectangle((x - 1, y - 1, x + tw, y + th), outline=120)
        text = caption(name, spec) if caption else f"{name[:2]}  “{spec.get('question', '')}”"
        for j, l in enumerate(cv.wrap(text, 18, tw)[:2]):
            d.text((x, y + th + 4 + 23 * j), l, font=f, fill=0)
    sheet.save(path or os.path.join(HERE, "overview.png"))


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--measure":
        _, warn = render(json.load(open(sys.argv[2], encoding="utf-8")))
        print(json.dumps({"fields": render.fields, "warnings": warn}, ensure_ascii=False, indent=1))
        return 0
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(HERE, "specs", "*.json")))
    items, problems = [], 0
    os.makedirs(os.path.join(HERE, "png"), exist_ok=True)
    for path in files:
        spec = json.load(open(path, encoding="utf-8"))
        img, warn = render(spec)
        name = os.path.splitext(os.path.basename(path))[0]
        img.save(os.path.join(HERE, "png", name + ".png"))
        items.append((name, spec, img))
        for w in warn:
            problems += 1
            print(f"{name}: {w}")
    if not sys.argv[1:]:
        overview(items)
    print(f"{len(items)} designs drawn, {problems} warnings")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
