#!/usr/bin/env python3
"""Laptop prototype of the LLM coach: a typed question in, a drawn screen out.

The LLM (Gemini) gets the question, the athlete's data and the description of the kit, and
returns one spec. This code draws it with render.py. If the renderer reports problems, they
go back to the LLM for a corrected spec.

  python3 coach.py "How was my sleep this week?"
  python3 coach.py --athlete schwimmer --date 2026-09-27 --time 20:15 "How was my sleep this week?"
  python3 coach.py --dry-run "..."          print the prompt and its size, call nothing
  python3 coach.py --mock answer.json "..." use a file instead of the LLM (tests the loop)

API key: GEMINI_API_KEY, either as an environment variable or in the file .env in the repository root
(gitignored).
The data comes from the synthetic athletes in ../emulator/synth, so no real health data is sent.
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
import time

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render  # noqa: E402
from examples import Athlete, monday, sport  # noqa: E402

OUT = os.path.join(HERE, "out")
ENV_FILE = os.path.join(HERE, "..", ".env")
URL = "https://generativelanguage.googleapis.com/v1beta/interactions"
MODEL = "gemini-3.5-flash-lite"
WEEKDAY = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTH = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

RULES = """You are the coach on a personal e-paper health and training dashboard (800x480, black and white).
The athlete asks a spoken question. You answer with ONE screen, described as a JSON object (a "spec").
Code draws the spec. You choose and fill elements from a fixed kit; you cannot draw anything else.

The most important rule: you never write a number yourself.
- Every figure on the screen is a reference to the athlete data, and the code puts the value in. You do not type figures,
  you do not copy them from the data by hand, you do not round them, and you do not calculate new ones.
- A figure that is not in the athlete data does not exist. No estimates, no typical values, no targets, no ranges, no
  "about". If the question needs such a figure, the screen says that it is not available.
- This holds for every text too: header, titles, labels, list items, sentence. Write "{path}" where a figure belongs.
- The only digits you may type are layout (weights, axis marks) and names such as Z2.

How to answer
- Use only the athlete data given below. If the data cannot answer the question, say so on the screen.
- Commit to an answer: the header title states the conclusion, the chart shows the evidence, the sentence says what to do.
  The decision stays with the athlete.
- Do not put a "frame" in the spec, the code adds it. Use "fullscreen": true only for large overviews.

Spec structure
- "question": the question as you understood it.
- "header": {"label": short context in capitals, "title": the conclusion, max 45 characters, "right": optional small note}.
- "content": either one element {"element": name, ...} or a layout {"columns": [...]} / {"rows": [...]}; layouts nest,
  "weight" sets relative size. A field should not be smaller than about 150x80 pixels: at most 3 columns, 2 rows.
- A chart (line, bars, hbars, scatter, shares, timebars, table, week) needs the whole height of the content: put charts
  beside each other in "columns", never on top of each other in "rows", and at most two of them on a screen. Rows are for
  small elements such as "number" beside a chart.
- "sentence": optional, at most about 110 characters.
- Annotations in "line" and "bars" go in "annotate" and point at data indices or values, never at pixels.

Numbers
- How to reference:
- "@path" as the whole field inserts the value or the list: "values": "@this_week.daily.sleep_h", "x": "@this_week.daily.labels".
- "{path}" inside a text inserts the value, optionally with a format: "Average {this_week.sleep.hours.avg:.1f} h, in bed at {this_week.sleep.bedtime_avg}".
- One item of a list by its position, counting from 0: "@this_month.training.zone_minutes.1" is zone 2.
- The fields "value", "values", "points", "pointer" and "mean" take only references.
- The code names things: for a "number", for both sides of a "seesaw" and for a chart of one series it writes the title,
  the unit and the x labels from the reference. What you write there is replaced. So pick the reference by its meaning
  and its period, and check that your header and sentence say the same as those names.
- Charts need numbers. To plot clock times use the series ending in "_h" (hours counted from midnight of the evening before:
  22.5 is 22:30, 30.75 is 06:45) and set "y": {"format": "clock"} and "value_format": "clock" so that they are shown as times.
- Pick the period that matches the question (this_week, this_month, ...) instead of filtering lists yourself.
- If the figure you need is not in the data, use another one or say on the screen that it is missing. The code rejects
  every number that was not given.
- This is how a real answer looks:
  {"question":"How was my sleep this week?","header":{"label":"SLEEP THIS WEEK","title":"{this_week.sleep.hours.avg:.1f} h on average: steady"},
   "content":{"columns":[{"weight":3,"element":"bars","title":"Hours per night","values":"@this_week.daily.sleep_h","x":"@this_week.daily.labels",
   "show_values":true,"value_format":"{:.1f}"},{"weight":2,"rows":[{"element":"number","title":"In bed at","value":"@this_week.sleep.bedtime_avg"},
   {"element":"number","title":"Longest run","value":"@this_month.training.by_sport.run.longest.km","unit":"km"}]}]},
   "sentence":"Your usual is {recovery.sleep_h_usual:.1f} h. Keep the bedtime."}

Text rules
- English, metric units, 24-hour times, decimal point. Short texts.
- Only plain letters, digits and . , : ; ! ? ( ) / % + - x and the degree sign. No arrows, check marks, bullets, emoji.
- Patterns for fills: black, gray, light, hatched, dots, hlines, white.

Output: only the JSON object of the spec, nothing else."""


def api_key():
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key and os.path.exists(ENV_FILE):
        for line in open(ENV_FILE, encoding="utf-8"):
            name, _, value = line.strip().partition("=")
            if name.strip() in ("GEMINI_API_KEY", "GOOGLE_API_KEY") and value.strip():
                key = value.strip().strip("\"'")
    if not key:
        sys.exit(f"No API key. Put GEMINI_API_KEY=... into {os.path.normpath(ENV_FILE)}")
    return key


def kit_reference():
    """The element table from the README plus the fields of every element.

    The fields are taken from the specs in specs/, one instance per element, with every data value replaced by
    "@...": the LLM sees which fields exist, but no typed number that it could imitate."""
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    table = readme[readme.index("## The kit"):readme.index("## What the code checks")]
    found = {}

    def collect(node):
        if isinstance(node, dict):
            if node.get("element") in render.ELEMENTS:
                found.setdefault(node["element"], []).append(node)
            for v in node.values():
                collect(v)
        elif isinstance(node, list):
            for v in node:
                collect(v)

    def blank(node, strict=False):
        if isinstance(node, dict):
            return {k: blank(v, strict or k in STRICT) for k, v in node.items() if k not in ("weight", "box")}
        if isinstance(node, list):
            if strict and node and all(isinstance(v, (int, float)) or v is None for v in node):
                return "@..."
            return [blank(v, strict) for v in node[:2]]
        if strict and isinstance(node, (int, float)) and not isinstance(node, bool):
            return "@..."
        if strict and isinstance(node, str) and TOKEN.search(node):
            return "@..."
        return TOKEN.sub("{...}", node) if isinstance(node, str) else node

    for f in sorted(glob.glob(os.path.join(HERE, "specs", "*.json"))):
        collect(json.load(open(f, encoding="utf-8")).get("content"))
    lines = []
    for name in sorted(render.ELEMENTS):
        if name in found:
            richest = max(found[name], key=lambda n: (len(n), -len(json.dumps(n))))
            lines.append(json.dumps(blank(richest), ensure_ascii=False, separators=(",", ":")))
    return (table + '\nFields of every element. "@..." stands for a reference to the athlete data, "{...}" for a reference inside a text; '
            "lists are cut to two items. Most fields are optional.\n" + "\n".join(lines))


def trimp(x, hr_rest, hr_max):
    """Training load of one activity, same formula as activityLoad() in the firmware (metrics.h)."""
    minutes, hr = x["duration"] / 60, x.get("averageHR")
    if hr and hr > hr_rest and hr_max > hr_rest:
        r = min(1.0, (hr - hr_rest) / (hr_max - hr_rest))
        return minutes * r * 0.64 * math.exp(1.92 * r)
    return minutes * 1.9 * (1.0 if sport(x) in ("Run", "Race") else 0.5)


def stats(values, digits=1):
    v = [x for x in values if x is not None]
    r = lambda x: round(x, digits) if digits else round(x)
    return {"avg": r(sum(v) / len(v)), "min": r(min(v)), "max": r(max(v))} if v else None


def period(a, first, last, hr_rest, hr_max, daily=True):
    """Everything about one stretch of days, already summed and averaged."""
    days = [first + dt.timedelta(days=i) for i in range((last - first).days + 1)]
    acts = a.on(first, last)
    sl = [a.sleep_h(x) for x in days]
    bw = [a.bed_wake(x) for x in days]
    beds, wakes = [x[0] for x in bw if x], [x[1] for x in bw if x]
    zone = [sum((x.get(f"hrTimeInZone_{i}") or 0) for x in acts) / 60 for i in range(1, 6)]
    by = {}
    for kind in ("Run", "Bike", "Swim", "Strength"):
        k = [x for x in acts if sport(x) == kind]
        if k:
            far = max(k, key=lambda x: (x.get("distance") or 0, x["duration"]))
            by[kind.lower()] = {"sessions": len(k), "hours": round(sum(x["duration"] for x in k) / 3600, 1),
                                "km": round(sum(x.get("distance") or 0 for x in k) / 1000, 1),
                                "longest": {"km": round((far.get("distance") or 0) / 1000, 1), "minutes": round(far["duration"] / 60),
                                            "date": far["startTimeLocal"][:10]}}
    secs = sum(x["duration"] for x in acts)
    out = {"from": first.isoformat(), "to": last.isoformat(),
           "sleep": {"nights": len([x for x in sl if x]), "hours": stats(sl, 2),
                     "bedtime_avg": render.fmt(sum(beds) / len(beds), "clock") if beds else None,
                     "wake_avg": render.fmt(sum(wakes) / len(wakes), "clock") if wakes else None},
           "resting_hr": stats([a.rhr(x) for x in days], 0), "energy": stats([a.day(x, "bodyBattery", "latestValue") for x in days], 0),
           "training": {"sessions": len(acts), "hours": round(secs / 3600, 1), "minutes": round(secs / 60), "duration": render.fmt(secs / 3600, "h:mm"),
                        "km": round(sum(x.get("distance") or 0 for x in acts) / 1000, 1),
                        "load": round(sum(trimp(x, hr_rest, hr_max) for x in acts)), "by_sport": by,
                        "zone_minutes": [round(z) for z in zone],
                        "zone_share_pct": [round(100 * z / sum(zone)) for z in zone] if sum(zone) else None}}
    if daily:
        out["daily"] = {"labels": [WEEKDAY[x.weekday()][:3] if len(days) <= 7 else str(x.day) for x in days],
                        "sleep_h": [round(x, 2) if x else None for x in sl],
                        "bedtime": [render.fmt(x[0], "clock") if x else None for x in bw],
                        "wake": [render.fmt(x[1], "clock") if x else None for x in bw],
                        "bedtime_h": [round(x[0], 2) if x else None for x in bw], "wake_h": [round(x[1], 2) if x else None for x in bw],
                        "resting_hr": [a.rhr(x) for x in days], "energy": [a.day(x, "bodyBattery", "latestValue") for x in days],
                        "training_min": [round(sum(y["duration"] for y in a.on(x)) / 60) for x in days],
                        "load": [round(sum(trimp(y, hr_rest, hr_max) for y in a.on(x))) for x in days]}
    return out


def athlete_data(a, d):
    """Figures per period, computed here so that the LLM only picks them. In the real system these would be tool results."""
    day = dt.timedelta(days=1)
    z = a.zones
    hr_max = z["maxHeartRateUsed"]
    rest28 = [a.rhr(d - day * i) for i in range(28)]
    hr_rest = z.get("restingHeartRateUsed") or (stats(rest28, 0) or {"avg": 48})["avg"]
    P = lambda first, last, daily=True: period(a, first, last, hr_rest, hr_max, daily)
    month1 = d.replace(day=1)
    out = {"today": P(d, d, False), "yesterday": P(d - day, d - day, False),
           "this_week": P(monday(d), d), "last_week": P(monday(d) - 7 * day, monday(d) - day),
           "last_7_days": P(d - 6 * day, d), "last_28_days": P(d - 27 * day, d),
           "this_month": P(month1, d), "last_month": P((month1 - day).replace(day=1), month1 - day, False)}
    acts = []
    for x in a.on(d - 27 * day, d):
        acts.append({"date": x["startTimeLocal"][:10], "start": x["startTimeLocal"][11:16], "sport": sport(x),
                     "km": round((x.get("distance") or 0) / 1000, 1), "minutes": round(x["duration"] / 60),
                     "avg_hr": round(x["averageHR"]) if x.get("averageHR") else None, "load": round(trimp(x, hr_rest, hr_max)),
                     "zone_minutes": [round((x.get(f"hrTimeInZone_{i}") or 0) / 60) for i in range(1, 6)]})
    out["activities_last_28_days"] = acts
    weeks = [monday(d) - 7 * day * i for i in range(11, -1, -1)]
    W = [P(w, min(w + 6 * day, d), False)["training"] for w in weeks]
    out["last_12_weeks"] = {"labels": [f"{w.day}.{w.month}." for w in weeks], "hours": [w["hours"] for w in W], "load": [w["load"] for w in W],
                            "sessions": [w["sessions"] for w in W],
                            **{k + "_hours": [w["by_sport"].get(k, {}).get("hours", 0) for w in W] for k in ("run", "bike", "swim", "strength")},
                            "run_km": [w["by_sport"].get("run", {}).get("km", 0) for w in W]}
    acute = out["last_7_days"]["training"]["load"]
    chronic = round(P(d - 34 * day, d - 7 * day, False)["training"]["load"] / 4)
    rest3 = stats(rest28[:3], 0)
    out["load_balance"] = {"last_7_days": acute, "usual_per_week_before": chronic,
                           "ratio_pct": round(100 * acute / chronic) if chronic else None,
                           "note": "ratio above 130 means clearly more than usual, below 80 clearly less"}
    out["recovery"] = {"resting_hr_last_3_days": rest3["avg"] if rest3 else None,
                       "resting_hr_usual": out["last_28_days"]["resting_hr"]["avg"] if out["last_28_days"]["resting_hr"] else None,
                       "sleep_h_last_3_nights": (stats([a.sleep_h(d - day * i) for i in range(3)], 2) or {}).get("avg"),
                       "sleep_h_usual": (out["last_28_days"]["sleep"]["hours"] or {}).get("avg"),
                       "energy_now": a.day(d, "bodyBattery", "latestValue"),
                       "energy_usual": (out["last_28_days"]["energy"] or {}).get("avg")}
    vo2 = [(k, v) for k, v in sorted(a.vo2.items()) if k <= d.isoformat()]
    wt = [(k, v) for k, v in sorted(a.weight.items()) if k <= d.isoformat()]
    out["vo2max"] = round(vo2[-1][1], 1) if vo2 else None
    out["weight_kg"] = round(wt[-1][1], 1) if wt else None
    out["hr_zones"] = {"floors": [z[f"zone{i}Floor"] for i in range(1, 6)], "max_hr": hr_max, "names": ["Z1", "Z2", "Z3", "Z4", "Z5"]}
    return out


# ---------------------------------------------------------------- references and the number check

REF = re.compile(r"\{([a-z0-9_]+(?:\.[a-z0-9_]+)*)(?::([^{}]*))?\}")
TOKEN = re.compile(r"(?<![A-Za-z\d.:])\d+(?:[.:]\d+)*")
STRICT = {"value", "values", "points", "pointer", "mean"}          # must be references
FREE = {"weight", "gap", "size", "width", "height", "dx", "dy", "radius", "marks", "min", "max", "at", "series_index",
        "start_weekday", "annotate", "x_axis", "axis", "y", "frame", "value_format", "format"}  # layout, never data


PERIOD = {"today": "today", "yesterday": "yesterday", "this_week": "this week", "last_week": "last week", "last_7_days": "last 7 days",
          "last_28_days": "last 28 days", "this_month": "this month", "last_month": "last month"}
NOUN = {"run": "run", "bike": "ride", "swim": "swim", "strength": "strength session"}
LABEL = {  # path without the period -> (label, unit)
    "sleep.hours.avg": ("Sleep per night", "h"), "sleep.hours.min": ("Shortest night", "h"), "sleep.hours.max": ("Longest night", "h"),
    "sleep.nights": ("Nights recorded", ""), "sleep.bedtime_avg": ("Usual bedtime", ""), "sleep.wake_avg": ("Usual wake-up", ""),
    "resting_hr.avg": ("Resting HR", "bpm"), "resting_hr.min": ("Lowest resting HR", "bpm"), "resting_hr.max": ("Highest resting HR", "bpm"),
    "energy.avg": ("Energy, end of day", ""), "energy.min": ("Lowest energy", ""), "energy.max": ("Highest energy", ""),
    "training.sessions": ("Sessions", ""), "training.hours": ("Training time", "h"), "training.minutes": ("Training time", "min"),
    "training.duration": ("Training time", "h"), "training.km": ("Distance", "km"), "training.load": ("Training load", ""),
    "training.zone_minutes": ("Minutes per zone", "min"), "training.zone_share_pct": ("Share per zone", "%"),
    "daily.sleep_h": ("Sleep per night", "h"), "daily.bedtime_h": ("Bedtime", ""), "daily.wake_h": ("Wake-up", ""),
    "daily.resting_hr": ("Resting HR", "bpm"), "daily.energy": ("Energy, end of day", ""), "daily.training_min": ("Training minutes per day", "min"),
    "daily.load": ("Training load per day", ""),
    "load_balance.last_7_days": ("Load, last 7 days", ""), "load_balance.usual_per_week_before": ("Usual load per week", ""),
    "load_balance.ratio_pct": ("Load vs usual", "%"),
    "recovery.resting_hr_last_3_days": ("Resting HR, last 3 days", "bpm"), "recovery.resting_hr_usual": ("Usual resting HR", "bpm"),
    "recovery.sleep_h_last_3_nights": ("Sleep, last 3 nights", "h"), "recovery.sleep_h_usual": ("Usual sleep", "h"),
    "recovery.energy_now": ("Energy now", ""), "recovery.energy_usual": ("Usual energy", ""),
    "vo2max": ("VO2max", ""), "weight_kg": ("Weight", "kg"), "hr_zones.max_hr": ("Max heart rate", "bpm"),
    "last_12_weeks.hours": ("Training hours", "h"), "last_12_weeks.load": ("Training load", ""), "last_12_weeks.sessions": ("Sessions", ""),
    "last_12_weeks.run_km": ("Run distance", "km"), "last_12_weeks.run_hours": ("Run hours", "h"), "last_12_weeks.bike_hours": ("Bike hours", "h"),
    "last_12_weeks.swim_hours": ("Swim hours", "h"), "last_12_weeks.strength_hours": ("Strength hours", "h")}


def describe(path, data):
    """What a reference means, in words: {"label", "unit", "period", "x"}. None if the code has no name for it.
    The label is written by code so that the LLM cannot put a wrong name on a right number."""
    parts = path.split(".")
    period = PERIOD.get(parts[0])
    rest = parts[1:] if period else parts
    index = int(rest[-1]) if rest and rest[-1].isdigit() else None
    key = ".".join(rest[:-1] if index is not None else rest)
    out = {"period": period, "x": None, "clock": key in ("daily.bedtime_h", "daily.wake_h")}
    if key.startswith("training.by_sport.") and len(rest) >= 4:
        kind, what = rest[2], ".".join(rest[3:])
        noun = NOUN.get(kind, kind)
        table = {"sessions": (f"{kind.capitalize()} sessions", ""), "hours": (f"{kind.capitalize()} time", "h"), "km": (f"{kind.capitalize()} distance", "km"),
                 "longest.km": (f"Longest {noun}", "km"), "longest.minutes": (f"Longest {noun}", "min"), "longest.date": (f"Date of longest {noun}", "")}
        if what not in table:
            return None
        out["label"], out["unit"] = table[what]
    elif key in ("training.zone_minutes", "training.zone_share_pct") and index is not None:
        out["label"], out["unit"] = (f"Time in Z{index + 1}", "min") if key.endswith("minutes") else (f"Share in Z{index + 1}", "%")
    elif key == "hr_zones.floors" and index is not None:
        out["label"], out["unit"] = f"Z{index + 1} starts at", "bpm"
    elif rest[0] == "activities_last_28_days" and len(rest) == 3 and rest[1].isdigit() and int(rest[1]) < len(data[rest[0]]):
        x = data[rest[0]][int(rest[1])]
        table = {"km": ("distance", "km"), "minutes": ("duration", "min"), "avg_hr": ("average HR", "bpm"), "load": ("load", "")}
        if rest[2] not in table:
            return None
        out["label"], out["unit"] = f"{x['sport']} {int(x['date'][8:])}.{int(x['date'][5:7])}., {table[rest[2]][0]}", table[rest[2]][1]
    elif key in LABEL:
        out["label"], out["unit"] = LABEL[key]
        if key.startswith("last_12_weeks."):
            if index is None:
                out["label"], out["x"] = out["label"] + " per week", "@last_12_weeks.labels"
            elif index < len(data["last_12_weeks"]["labels"]):
                out["label"] += ", week of " + data["last_12_weeks"]["labels"][index]
        elif key.startswith("daily.") and index is None:
            out["x"] = f"@{parts[0]}.daily.labels"
    else:
        return None
    return out


def one_ref(v):
    """The path if v is exactly one reference ("@a.b" or "{a.b}" or "{a.b:.1f}"), else None."""
    if isinstance(v, str) and v.startswith("@"):
        return v[1:].strip()
    m = REF.fullmatch(v.strip()) if isinstance(v, str) else None
    return m.group(1) if m else None


TRUSTED = set()   # texts written by relabel()


def relabel(node, data):
    """Writes names, units and x labels that follow from the references. Works on the spec before the values are filled in."""
    if isinstance(node, list):
        for v in node:
            relabel(v, data)
    if not isinstance(node, dict):
        return
    for v in node.values():
        relabel(v, data)
    kind = node.get("element")
    if kind == "number":
        d = one_ref(node.get("value")) and describe(one_ref(node["value"]), data)
        if d:
            node["title"] = d["label"]
            if d["period"] and len(d["label"]) + len(d["period"]) <= 28:
                node["title"] += ", " + d["period"]
            elif d["period"] and not node.get("sub"):
                node["sub"] = d["period"].capitalize()
            node["unit"] = d["unit"]
            TRUSTED.add(node["title"])
    elif kind == "seesaw":
        for side in ("left", "right"):
            d = isinstance(node.get(side), dict) and one_ref(node[side].get("value")) and describe(one_ref(node[side]["value"]), data)
            if d:  # little room above a seesaw box
                node[side]["name"] = {"Load, last 7 days": "Last 7 days", "Usual load per week": "Usual week"}.get(d["label"], d["label"])
                TRUSTED.add(node[side]["name"])
        if not node.get("title") and any("load_balance" in str(node.get(k)) for k in ("left", "right")):
            node["title"] = "Training load"
    if kind in ("line", "bars"):
        series = node.get("series")
        holder = series[0] if isinstance(series, list) and len(series) == 1 and isinstance(series[0], dict) else node
        d = one_ref(holder.get("values")) and describe(one_ref(holder["values"]), data)
        if d and d["x"]:
            node["title"] = d["label"] + (", " + d["period"] if d["period"] else "")
            TRUSTED.add(node["title"])
            node["x"] = d["x"]
            if d["clock"]:  # clock times: bars from zero say nothing, and the axis shows times
                ref = "@" + one_ref(holder["values"])
                node.update({"element": "line", "y": {"format": "clock"}, "series": [{"values": ref, "points": True}]})
                node.pop("values", None), node.pop("show_values", None), node.pop("value_format", None)


def lookup(data, path):
    node = data
    for part in path.split("."):
        if isinstance(node, dict) and part in node:
            node = node[part]
        elif isinstance(node, list) and part.isdigit() and int(part) < len(node):
            node = node[int(part)]
        else:
            where = sorted(node) if isinstance(node, dict) else f"a list of {len(node)}" if isinstance(node, list) else "a single value"
            raise LookupError(f'unknown reference "{path}": "{part}" does not exist there (available: {where})')
    return node


def known_numbers(data, question):
    """Every number and every number-like piece of text that the LLM was given."""
    nums, words = [], set(TOKEN.findall(question))
    def walk(node):
        if isinstance(node, bool) or node is None:
            return
        if isinstance(node, (int, float)):
            nums.append(float(node))
        elif isinstance(node, str):
            words.update(re.findall(r"\d+(?:[.:]\d+)*", node))
        elif isinstance(node, dict):
            for v in node.values():
                walk(v)
        else:
            for v in node:
                walk(v)
    walk(data)
    for w in words:
        if ":" not in w and w.count(".") <= 1:
            nums.append(float(w))
    return nums, words


def typed_ok(token, nums, words):
    """A typed number passes if it was given, as it stands or rounded."""
    if token in words:
        return True
    if ":" in token or token.count(".") > 1:
        return False
    digits = len(token.split(".")[1]) if "." in token else 0
    return any(abs(x - float(token)) <= 0.5 * 10 ** -digits + 1e-9 for x in nums)


def resolve(spec, data, question):
    """Replaces references by values. Returns (spec, problems) with everything that was typed but not given."""
    nums, words = known_numbers(data, question)
    problems = []

    def text(s, key, strict):
        if s in TRUSTED:
            return s
        if s.startswith("@"):
            try:
                return lookup(data, s[1:].strip())
            except LookupError as e:
                problems.append(str(e))
                return s
        for tok in TOKEN.findall(REF.sub(" ", s)):
            if strict:
                problems.append(f'"{key}": the number {tok} in "{s}" is typed in. This field takes only references ("@path" or "{{path}}")')
            elif not typed_ok(tok, nums, words):
                problems.append(f'the number {tok} in "{s}" is not in the athlete data. Use a reference or leave it out')

        def put(m):
            try:
                v = lookup(data, m.group(1))
            except LookupError as e:
                problems.append(str(e))
                return m.group(0)
            if isinstance(v, (list, dict)):
                problems.append(f'"{{{m.group(1)}}}" is a whole list and cannot stand inside a text. Use one item or a single figure')
                return m.group(0)
            if v is None:
                return "no data"
            try:
                return format(v, m.group(2)) if m.group(2) else str(v)
            except (ValueError, TypeError):
                problems.append(f'format "{m.group(2)}" does not fit the value of "{m.group(1)}"')
                return str(v)
        return REF.sub(put, s)

    def walk(node, key, strict, free):
        if isinstance(node, dict):
            return {k: walk(v, k, strict or k in STRICT, free or k in FREE) for k, v in node.items()}
        if isinstance(node, list):
            return [walk(v, key, strict, free) for v in node]
        if isinstance(node, str):
            return node if free and not node.startswith("@") and not REF.search(node) else text(node, key, strict and not free)
        if isinstance(node, (int, float)) and not isinstance(node, bool) and not free:
            if strict:
                problems.append(f'"{key}": {node} is typed in. This field takes only references, for example "@this_week.sleep.hours.avg"')
            elif not typed_ok(str(node), nums, words):
                problems.append(f'"{key}": {node} is not in the athlete data')
        return node

    out = walk(spec, "", False, False)

    def numeric(node):
        if isinstance(node, dict):
            if node.get("element") in ("line", "bars", "hbars", "scatter"):
                flat = []
                def leaves(v):
                    if isinstance(v, dict):
                        for k, w in v.items():
                            if k in ("values", "value"):
                                leaves(w)
                    elif isinstance(v, list):
                        for w in v:
                            leaves(w)
                    else:
                        flat.append(v)
                leaves({k: v for k, v in node.items() if k in ("values", "series", "stacks")})
                bad = [v for v in flat if isinstance(v, str)]
                if bad:
                    problems.append(f'"{node["element"]}" needs numbers, but got text such as "{bad[0]}". For clock times use a series ending in "_h"')
            for v in node.values():
                numeric(v)
        elif isinstance(node, list):
            for v in node:
                numeric(v)
    numeric(out.get("content") if isinstance(out, dict) else None)
    return out, list(dict.fromkeys(problems))


def frame(a, d, clock):
    """The frame is filled by code. Plan and weather are placeholders until memory and weather exist."""
    bb = a.day(d, "bodyBattery", "latestValue")
    hours = a.hours(monday(d), d)
    return {"time": clock, "date": f"{WEEKDAY[d.weekday()]}, {d.day} {MONTH[d.month - 1]}", "weather": "",
            "today": f"{len(a.on(d))} session{'' if len(a.on(d)) == 1 else 's'} today", "next": "", "week": f"Week {hours:.1f} h",
            "energy": f"Energy {bb}" if bb is not None else "Energy –"}


def ask_llm(prompt, key, model):
    for wait in (0, 10, 30):  # overloaded for a few seconds; every try counts against the daily quota, so only two retries
        time.sleep(wait)
        r = requests.post(URL, timeout=300, headers={"x-goog-api-key": key, "Content-Type": "application/json", "Api-Revision": "2026-05-20"},
                          json={"model": model, "input": prompt, "store": False, "response_format": {"type": "text", "mime_type": "application/json"}})
        if r.status_code != 503:
            break
    if r.status_code != 200:
        sys.exit(f"Gemini API error {r.status_code}: {r.text[:600]}")
    body = r.json()
    return find_text(body), body.get("usage")


def find_text(body):
    """The answer text. The exact response layout is not confirmed yet, so look in the likely places."""
    if isinstance(body.get("output_text"), str):
        return body["output_text"]
    texts = [c["text"] for step in body.get("steps", []) if step.get("type") == "model_output"
             for c in step.get("content", []) if c.get("type") == "text"]
    if texts:
        return "".join(texts)
    found = []

    def walk(node):
        if isinstance(node, dict):
            if isinstance(node.get("text"), str):
                found.append(node["text"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)
    walk(body.get("outputs", body))
    if not found:
        sys.exit("No text in the API answer:\n" + json.dumps(body)[:800])
    return found[-1]


def parse(text):
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(text)


def check(spec, fr, data, question):
    """Fills in the references and draws the spec. Returns (spec, image or None, list of problems)."""
    if not isinstance(spec, dict) or "content" not in spec:
        return spec, None, ['the spec needs a "content" field']
    TRUSTED.clear()
    relabel(spec.get("content"), data)
    spec, wrong = resolve(spec, data, question)
    if not spec.get("fullscreen"):
        spec["frame"] = fr
    try:
        img, problems = render.render(spec)
        return spec, img, wrong + problems
    except KeyError as e:
        return spec, None, wrong + [f"missing or unknown field {e} (an element name that is not in the kit, or a required field left out)"]
    except Exception as e:
        # a reference that could not be filled in usually is the reason the drawing fails
        return spec, None, wrong or [f"drawing failed: {type(e).__name__}: {e}"]


def sorry(question, fr):
    """What the device shows when no clean answer came out. Built by code, no LLM text in it."""
    img, _ = render.render({"frame": fr, "header": {"label": "NO ANSWER", "title": "I could not answer that cleanly"},
                            "content": {"element": "text", "content": "Your question: " + question[:140]},
                            "sentence": "Please ask again, maybe in other words."})
    return img


def main():
    p = argparse.ArgumentParser(description="Ask the LLM coach a question and draw its answer.")
    p.add_argument("question")
    p.add_argument("--athlete", default="laeufer", help="folder in ../emulator/synth")
    p.add_argument("--date", default="2026-11-19")
    p.add_argument("--time", default="19:40")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--firmware-header", action="store_true", help="write FitDashboard/coach_prompt.h and stop")
    p.add_argument("--mock", help="JSON file used instead of the LLM answer")
    p.add_argument("--rounds", type=int, default=3, help="LLM calls at most, including corrections")
    p.add_argument("--model", default=MODEL)
    args = p.parse_args()

    a, d = Athlete(args.athlete), dt.date.fromisoformat(args.date)
    data = athlete_data(a, d)
    base = "\n\n".join([RULES, kit_reference(),
                        f"Now: {WEEKDAY[d.weekday()]}, {d.isoformat()}, {args.time}.\nAthlete data:\n"
                        + json.dumps(data, ensure_ascii=False, separators=(",", ":")),
                        "Before you answer, check: no digit typed by you in any value or text, only references; "
                        "the period of every reference matches the question; header, chart and sentence say the same.\n"
                        f"Question: {args.question}"])
    if args.firmware_header:  # the same rules and kit description for the firmware (FitDashboard/coach_prompt.h)
        text = ("// Generated by designs/coach.py --firmware-header. Do not edit: change coach.py or the kit and generate again.\n"
                "#pragma once\n\nstatic const char COACH_RULES[] = R\"RULES(" + RULES + ")RULES\";\n\n"
                "static const char COACH_KIT[] = R\"KIT(" + kit_reference() + ")KIT\";\n")
        path = os.path.join(HERE, "..", "FitDashboard", "coach_prompt.h")
        open(path, "w", encoding="utf-8").write(text)
        print(f"{os.path.normpath(path)}: {len(text)} characters")
        return 0
    if args.dry_run:
        print(base)
        print(f"\n--- {len(base)} characters, roughly {len(base) // 3} to {len(base) // 2} input tokens", file=sys.stderr)
        return 0
    key = None if args.mock else api_key()
    os.makedirs(OUT, exist_ok=True)
    fr, prompt, usage_log, earlier, final = frame(a, d, args.time), base, [], [], None
    for n in range(1, args.rounds + 1):
        if args.mock:
            text = open(args.mock, encoding="utf-8").read()
        else:
            text, usage = ask_llm(prompt, key, args.model)
            usage_log.append(usage)
        try:
            spec = parse(text)
            spec, img, problems = check(spec, fr, data, args.question)
        except json.JSONDecodeError as e:
            spec, img, problems = None, None, [f"the answer was not valid JSON: {e}"]
        stem = os.path.join(OUT, f"answer_{n}")
        open(stem + ".llm.txt", "w", encoding="utf-8").write(text)
        if spec is not None:
            json.dump(spec, open(stem + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        if img is not None:
            img.save(stem + ".png")
        print(f"round {n}: {'drawn' if img is not None else 'not drawn'}, {len(problems)} problems" + (f" -> {stem}.png" if img is not None else ""))
        for w in problems:
            print("   ", w)
        if not problems:
            final = img
        if not problems or args.mock:
            break
        prompt = base + "\n\nYour previous answer:\n" + text + "\n\nThe drawing code reported these problems. Return a corrected spec:\n- " + "\n- ".join(problems)
        if earlier:
            prompt += "\n\nProblems of earlier attempts, which must not come back:\n- " + "\n- ".join(earlier)
        earlier = list(dict.fromkeys(earlier + problems))[-12:]
    if final is None:
        final = sorry(args.question, fr)
    final.save(os.path.join(OUT, "final.png"))
    print(("final.png: the answer" if not problems else "final.png: fallback screen, the answer still had problems"))
    if usage_log:
        print("tokens per call (in, out, thinking):", [(u.get("total_input_tokens"), u.get("total_output_tokens"), u.get("total_thought_tokens")) for u in usage_log if u])
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
