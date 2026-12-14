#!/usr/bin/env python3
"""Builds the example specs in specs/ from the synthetic athletes (emulator/synth).

Each spec stands for an answer the LLM could give to a spoken question. The numbers come
from the synthetic data, layout and sentences are written by hand. In the real system the
LLM would not type the values but refer to the result of a tool; here they are written out
so that each file can be read on its own.

  python3 examples.py && python3 render.py
"""
import datetime as dt
import json
import os
import statistics as st
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SYN = os.path.join(HERE, "..", "emulator", "synth")
D = dt.date.fromisoformat
DAY = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WEEKDAY = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTH = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SPECS = []


def rng(end, n):
    return [end - dt.timedelta(days=n - 1 - i) for i in range(n)]


def between(a, b):
    return [a + dt.timedelta(days=i) for i in range((b - a).days + 1)]


def monday(d):
    return d - dt.timedelta(days=d.weekday())


def short(d):
    return f"{d.day} {MON[d.month - 1]}"


def hm(h):
    m = round(h * 60)
    return f"{m // 60}:{m % 60:02d}"


def k(x, n=1):
    return f"{x:.{n}f}"


def mean(xs):
    xs = [x for x in xs if x is not None]
    return st.mean(xs) if xs else None


def sport(a):
    t = a["activityType"]["typeKey"]
    if "running" in t:
        return "Run"
    if "cycling" in t or "biking" in t:
        return "Bike"
    if "swimming" in t:
        return "Swim"
    if "strength" in t:
        return "Strength"
    if "multi" in t:
        return "Race"
    return "Other"


class Athlete:
    def __init__(self, name):
        self.name = name
        p = os.path.join(SYN, name, "year")
        load = lambda f: json.load(open(os.path.join(p, f), encoding="utf-8"))
        self.days = {x["calendarDate"]: x for x in load("days.json")["data"]}
        self.sleep = {x["calendarDate"]: x for x in load("sleep.json")}
        self.acts = sorted(load("activities.json"), key=lambda a: a["startTimeLocal"])
        self.vo2 = {x["generic"]["calendarDate"]: x["generic"]["vo2MaxPreciseValue"] for x in load("vo2max.json") if x.get("generic")}
        self.weight = {x["summaryDate"]: x["latestWeight"]["weight"] / 1000 for x in load("weight.json").get("dailyWeightSummaries", [])}
        self.zones = load("zones.json")[0]

    def day(self, d, *path):
        x = self.days.get(d.isoformat())
        for key in path:
            x = x.get(key) if isinstance(x, dict) else None
        return x

    def rhr(self, d):
        return self.day(d, "heartRate", "restingValue")

    def sleep_h(self, d):
        s = self.sleep.get(d.isoformat())
        return s["sleepTimeSeconds"] / 3600 if s else None

    def bed_wake(self, d):
        """Hours since midnight of the evening before (23:30 -> 23.5, 06:45 -> 30.75)."""
        s = self.sleep.get(d.isoformat())
        if not s:
            return None
        base = dt.datetime.combine(d - dt.timedelta(days=1), dt.time())
        f = lambda ms: (dt.datetime(1970, 1, 1) + dt.timedelta(milliseconds=ms) - base).total_seconds() / 3600
        return f(s["sleepStartTimestampLocal"]), f(s["sleepEndTimestampLocal"])

    def on(self, a, b=None, kind=None):
        b = b or a
        return [x for x in self.acts if a.isoformat() <= x["startTimeLocal"][:10] <= b.isoformat() and (kind is None or sport(x) in kind)]

    def hours(self, a, b, kind=None):
        return sum(x["duration"] for x in self.on(a, b, kind)) / 3600

    def km(self, a, b, kind=None):
        return sum(x["distance"] or 0 for x in self.on(a, b, kind)) / 1000


def frame(a, d, clock, today, upcoming, week, weather):
    bb = a.day(d, "bodyBattery", "latestValue")
    return {"time": clock, "date": f"{WEEKDAY[d.weekday()]}, {d.day} {MONTH[d.month - 1]}", "weather": weather,
            "today": today, "next": upcoming, "week": week, "energy": f"Energy {bb}" if bb is not None else "Energy –"}


def add(name, a, d, clock, question, shows, **spec):
    spec = {"question": question, "shows": shows, "athlete": a.name, "date": d.isoformat(), "time": clock, **spec}
    SPECS.append((name, spec))
    print(f"{name}: {spec.get('header', {}).get('title', '')}\n    {spec.get('sentence', '')}")


# ------------------------------------------------------------------ runner

def runner():
    a = Athlete("laeufer")

    # 01 Before the half marathon: healthy and rested
    d = D("2026-10-17")
    days = rng(d, 14)
    rh = [a.rhr(x) for x in days]
    base = mean(a.rhr(x) for x in rng(days[0] - dt.timedelta(days=1), 60))
    sl = mean(a.sleep_h(x) for x in rng(d, 7))
    wk = a.km(monday(d), d, "Run")
    usual = mean(a.km(monday(d) - dt.timedelta(days=7 * i), monday(d) - dt.timedelta(days=7 * i - 6), "Run") for i in range(2, 6))
    add("01_half_marathon_ready", a, d, "20:40", "My half marathon is tomorrow. Am I ready?",
        "Line with a normal band, two key figures beside it",
        frame=frame(a, d, "20:40", "Rest day before the race", "Tomorrow 10:00: half marathon", f"Week {k(wk)} km", "11°, dry, tomorrow morning 7° and calm"),
        header={"label": "HALF MARATHON TOMORROW", "title": "You are rested: run it"},
        content={"columns": [
            {"weight": 3, "element": "line", "title": "Resting HR, 14 days", "series": [{"values": rh, "points": True}],
             "x": [short(x) for x in days], "x_show": [0, 6, 13],
             "y": {"min": round(base) - 6, "max": round(base) + 6, "marks": [round(base) - 6, round(base), round(base) + 6]},
             "annotate": [{"type": "band", "from": base - 2, "to": base + 2, "text": "your normal range"}]},
            {"weight": 2, "rows": [
                {"element": "number", "title": "Sleep, 7 nights", "value": hm(sl), "unit": "h"},
                {"element": "number", "title": f"Run km (usually {k(usual, 0)})", "value": k(wk)}]}]},
        sentence=f"Resting HR {rh[-1]} as always, sleep steady, volume reduced. Start the first 5 km deliberately easy.")

    # 02 Cold: same kind of question, different answer
    d = D("2026-02-11")
    days = rng(d, 14)
    rh = [a.rhr(x) for x in days]
    base = mean(a.rhr(x) for x in between(D("2026-01-08"), D("2026-02-05")))
    resp, resp0 = a.day(d, "respiration", "avgValue"), mean(a.day(x, "respiration", "avgValue") for x in between(D("2026-01-08"), D("2026-02-05")))
    first = next(i for i, v in enumerate(rh) if v is not None and v >= base + 3 and all(w is not None and w >= base + 3 for w in rh[i:]))
    add("02_infection_no_tempo", a, d, "17:30", "I feel worn out. Should I do my tempo run today?",
        "Marked range in the line, a clear no",
        frame=frame(a, d, "17:30", "Planned: tempo run 8 km", "Advice: skip it today", f"Week {k(a.km(monday(d), d, 'Run'))} km", "2°, overcast, dry until 21:00"),
        header={"label": "YOUR QUESTION", "title": "No tempo today: your body is fighting"},
        content={"columns": [
            {"weight": 3, "element": "line", "title": "Resting HR, 14 days", "series": [{"values": rh, "points": True}],
             "x": [short(x) for x in days], "x_show": [0, 6, 13],
             "y": {"min": round(base) - 4, "max": max(rh) + 3, "marks": [round(base) - 4, round(base), max(rh)]},
             "annotate": [{"type": "band", "from": base - 2, "to": base + 2, "text": "normal"},
                          {"type": "range", "from": first, "to": 13, "text": f"raised since {WEEKDAY[days[first].weekday()]}"}]},
            {"weight": 2, "rows": [
                {"element": "number", "title": "Resting HR above normal", "value": f"+{round(rh[-1] - base)}", "unit": "beats"},
                {"element": "number", "title": f"Breaths/min (usually {k(resp0, 0)})", "value": k(resp, 0)}]}]},
        sentence="Heart rate and breathing are both up. That looks like an infection, not tiredness. Rest today.")

    # 07 Fitness over the year
    d = D("2026-11-19")
    weeks = [monday(D("2026-01-05")) + dt.timedelta(days=7 * i) for i in range(46)]
    vo = [mean(a.vo2.get(x.isoformat()) for x in between(w, w + dt.timedelta(days=6))) for w in weeks]
    last = None
    for i, v in enumerate(vo):          # weeks without a measurement keep the last value
        vo[i] = last = v if v is not None else last
    wi = lambda day: (monday(D(day)) - weeks[0]).days // 7
    months = [i for i, w in enumerate(weeks) if i == 0 or (w.month != weeks[i - 1].month)]
    add("07_fitness_year", a, d, "19:05", "How has my fitness developed this year?",
        "Full screen: line over the year with three marked events",
        fullscreen=True,
        header={"label": "FITNESS 2026", "right": "VO2max, weekly mean", "title": f"From {k(vo[0])} to {k(max(vo))} in October"},
        content={"rows": [
            {"weight": 5, "element": "line", "series": [{"values": [round(v, 1) for v in vo]}], "area": "light",
             "x": [MON[w.month - 1] for w in weeks], "x_show": months,
             "y": {"min": math_floor(min(vo)) - 1, "max": math_ceil(max(vo)) + 1, "marks": [math_floor(min(vo)) - 1, round(mean(vo)), math_ceil(max(vo)) + 1]},
             "annotate": [{"type": "event", "at": wi("2026-02-09"), "text": "Cold"},
                          {"type": "event", "at": wi("2026-05-10"), "text": "10 km"},
                          {"type": "event", "at": wi("2026-10-18"), "text": "Half marathon"}]},
            {"weight": 3, "columns": [
                {"element": "number", "title": "January", "value": k(vo[0])},
                {"element": "number", "title": "Now", "value": k(vo[-1]), "sub": f"peak {k(max(vo))}"},
                {"weight": 2, "element": "text", "content": "A steady rise without jumps. You have run less since the half marathon, so the value is dipping slightly. That is normal after a race."}]}]})

    # 14 After the race
    d = D("2026-10-18")
    race = max(a.on(d, kind="Run"), key=lambda x: x["distance"])
    t = race["duration"]
    pace = t / (race["distance"] / 1000)
    add("14_after_the_race", a, d, "14:10", "Done! What do I do now to recover well?",
        "Result on the left, step-by-step list on the right",
        frame=frame(a, d, "14:10", "Half marathon done", "Next run: Thursday, 30 min easy", f"Week {k(a.km(monday(d), d, 'Run'))} km", "13°, sunny, dry"),
        header={"label": "AFTER THE RACE", "title": "Strong. Now recovery counts"},
        content={"columns": [
            {"weight": 2, "rows": [
                {"element": "number", "title": "Half marathon", "value": f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}"},
                {"element": "number", "title": "Pace", "value": f"{int(pace // 60)}:{int(pace % 60):02d}", "unit": "/km", "sub": f"average HR {round(race['averageHR'])}"}]},
            {"weight": 3, "element": "list", "size": "small", "points": [
                {"sign": "number", "lead": "Now:", "text": "eat and drink plenty within the next hour, carbs plus protein."},
                {"sign": "number", "lead": "Today:", "text": "feet up, early to bed. No forced stretching."},
                {"sign": "number", "lead": "Mon to Wed:", "text": "no running. Walking or easy cycling is fine."},
                {"sign": "number", "lead": "Thu:", "text": "30 minutes very easy. If anything hurts, wait two more days."}]}]})

    # 17 Explainer screen: heart rate zones
    d = D("2026-11-19")
    z = a.zones
    run = a.on(D("2026-11-18"), kind="Run")[-1]
    fl = [z[f"zone{i}Floor"] for i in range(1, 6)] + [z["maxHeartRateUsed"]]
    hard = (run["hrTimeInZone_4"] + run["hrTimeInZone_5"]) / run["duration"]
    add("17_what_is_easy", a, d, "07:20", "What does running easy actually mean?",
        "Explanation with scale, bracket and pointer",
        frame=frame(a, d, "07:20", "Today: strength training", "Next run tomorrow: 8 km easy", f"Week {k(a.km(monday(d), d, 'Run'))} km", "4°, fog, dry until 18:00"),
        header={"label": "EXPLAINED", "title": f"Easy means for you: heart rate below {fl[2]}"},
        content={"element": "scale", "unit": "HR",
                "segments": [{"name": f"Zone {i + 1}", "from": fl[i], "to": fl[i + 1], "pattern": m} for i, m in enumerate(["white", "light", "gray", "hatched", "black"])],
                "range": {"from": fl[0], "to": fl[2], "text": "easy: you can hold a conversation"},
                "pointer": [{"value": round(run["averageHR"]), "raised": True, "text": f"Wednesday's run: {round(run['averageHR'])}"}]},
        sentence=f"On Wednesday you were above that, {round(hard * 100)} % of the time in zones 4 and 5. That was a tempo session, as it should be.")

    # 18 Scatter plot: pace against heart rate
    def runs(a0, a1):
        return [(round(x["averageHR"]), round(x["duration"] / (x["distance"] / 1000))) for x in a.on(D(a0), D(a1), "Run")
                if x["duration"] > 1800 and x.get("averageHR") and x["eventType"]["typeKey"] != "race"]
    early, late = runs("2026-01-01", "2026-03-31"), runs("2026-09-01", "2026-11-19")
    band = lambda pts: mean(p[1] for p in pts if 120 <= p[0] <= 132)
    gain = band(early) - band(late)
    allp = [p[1] for p in early + late]
    add("18_efficiency", a, d, "19:15", "Have I become faster at the same heart rate?",
        "Scatter plot with two groups and a key figure",
        frame=frame(a, d, "19:15", "Today: strength training", "Next run tomorrow: 8 km easy", f"Week {k(a.km(monday(d), d, 'Run'))} km", "6°, overcast, dry"),
        header={"label": "PACE VS HEART RATE", "title": f"Yes: {round(gain)} seconds per km faster"},
        content={"columns": [
            {"weight": 3, "element": "scatter",
             "groups": [{"name": "Jan to Mar", "form": "circle", "points": early}, {"name": "Sep to Nov", "form": "dot", "points": late}],
             "x_axis": {"min": 120, "max": 175, "marks": [120, 140, 160, 175], "unit": "HR"},
             "y": {"min": min(allp) - 5, "max": max(allp) + 5, "marks": [min(allp) - 5, max(allp) + 5], "format": "m:ss", "reversed": True}},
            {"weight": 1, "element": "number", "title": "Easy runs", "value": hm(band(late) / 60), "unit": "/km", "sub": f"in winter {hm(band(early) / 60)}, HR 120 to 132"}]},
        sentence="Each dot is one run, higher means faster. The solid dots sit higher at the same heart rate.")


# ------------------------------------------------------------------ swimmer

def swimmer():
    a = Athlete("schwimmer")

    # 03 Sleep this week
    d = D("2026-09-27")
    days = rng(d, 7)
    sl = [a.sleep_h(x) for x in days]
    ref = mean(a.sleep_h(x) for x in between(D("2026-06-01"), D("2026-08-31")))
    debt = sum(ref - (a.sleep_h(x) or ref) for x in between(D("2026-09-07"), d))
    bed0 = mean(a.bed_wake(x)[0] for x in between(D("2026-08-01"), D("2026-08-31")) if a.bed_wake(x))
    bed1 = mean(a.bed_wake(x)[0] for x in days if a.bed_wake(x))
    print(f"    swimmer: bed before {hm(bed0)}, now {hm(bed1)}, summer {hm(ref)}, week {hm(mean(sl))}")
    add("03_sleep_this_week", a, d, "20:15", "How was my sleep this week?",
        "Bars with values and a threshold, two key figures",
        frame=frame(a, d, "20:15", "Rest day", "Tomorrow 06:15: swim 3.2 km", f"Week {k(a.km(monday(d), d, 'Swim'))} km", "14°, light rain until 22:00"),
        header={"label": "SLEEP, 7 NIGHTS", "title": f"{round((ref - mean(sl)) * 60)} minutes short, every night"},
        content={"columns": [
            {"weight": 3, "element": "bars", "values": [round(v, 2) for v in sl], "x": [DAY[x.weekday()] for x in days],
             "show_values": True, "y": {"min": 4, "max": 9, "marks": [4, 9], "format": "h:mm", "unit": "h"},
             "annotate": [{"type": "threshold", "value": round(ref, 2), "legend": True, "text": f"your summer average: {hm(ref)} h"}]},
            {"weight": 2, "rows": [
                {"element": "number", "title": "Average this week", "value": hm(mean(sl)), "unit": "h"},
                {"element": "number", "title": "Missing since 7 September", "value": k(debt, 0), "unit": "hours"}]}]},
        sentence=f"For three weeks you have gone to bed at {hm(bed1)} instead of {hm(bed0)}, but still get up just as early.")

    # 13 The year as a grid
    d = D("2026-11-19")
    start = D("2025-12-29")
    weeks = []
    for w in range(47):
        col = []
        for i in range(7):
            x = start + dt.timedelta(days=7 * w + i)
            if x < D("2026-01-01") or x > d:
                col.append(None)
                continue
            m = sum(s["distance"] for s in a.on(x, kind="Swim"))
            col.append(0 if m == 0 else 1 if m < 2400 else 2 if m < 3300 else 3)
        weeks.append(col)
    wi = lambda day: (monday(D(day)) - start).days // 7
    months = [[i, MON[(start + dt.timedelta(days=7 * i + 6)).month - 1]] for i in range(47)
              if i == 0 or (start + dt.timedelta(days=7 * i + 6)).month != (start + dt.timedelta(days=7 * i - 1)).month]
    swims = a.on(D("2026-01-01"), d, "Swim")
    add("13_year_grid", a, d, "18:40", "Show me my swimming year.",
        "Full screen: calendar grid with framed phases, key figures below",
        fullscreen=True,
        header={"label": "YOUR YEAR IN THE WATER", "right": "the bigger the square, the more metres", "title": f"{k(sum(s['distance'] for s in swims) / 1000, 0)} km in {len(swims)} sessions"},
        content={"rows": [
            {"weight": 5, "element": "grid", "weeks": weeks, "months": months,
             "annotate": [{"from": wi("2026-03-16"), "to": wi("2026-04-19"), "text": "Shoulder"},
                          {"from": wi("2026-06-20"), "to": wi("2026-06-20"), "text": "Race"},
                          {"from": wi("2026-09-07"), "to": wi("2026-10-04"), "text": "little sleep"}]},
            {"weight": 7, "columns": [
                {"weight": 5, "element": "bars", "title": "Kilometres per month", "x": MON[:11], "show_values": True,
                 "values": [round(a.km(D(f"2026-{m:02d}-01"), (D(f"2026-{m + 1:02d}-01") - dt.timedelta(days=1)) if m < 12 else d, "Swim")) for m in range(1, 12)],
                 "y": {"marks": [0]}},
                {"weight": 2, "element": "number", "title": "Longest swim", "value": k(max(s["distance"] for s in swims) / 1000), "unit": "km"},
                {"weight": 4, "element": "text", "content": "After the shoulder you were back to your level within four weeks. In September you skipped nothing despite little sleep."}]}]})


# ------------------------------------------------------------------ cyclist

def cyclist():
    a = Athlete("radfahrer")

    # 06 Training camp compared
    d = D("2026-04-26")
    c0, c1 = D("2026-04-18"), D("2026-04-25")
    b0, b1 = D("2026-03-21"), D("2026-04-17")
    gain = lambda x0, x1: sum(x.get("elevationGain") or 0 for x in a.on(x0, x1, "Bike"))
    rows = [
        ["Hours", k(a.hours(b0, b1, "Bike") / 4), k(a.hours(c0, c1, "Bike"))],
        ["Kilometres", k(a.km(b0, b1, "Bike") / 4, 0), k(a.km(c0, c1, "Bike"), 0)],
        ["Climbing (m)", k(gain(b0, b1) / 4, 0), k(gain(c0, c1), 0)],
        ["Resting HR", k(mean(a.rhr(x) for x in between(b0, b1)), 0), k(mean(a.rhr(x) for x in between(c0, c1)), 0)],
        ["Sleep", hm(mean(a.sleep_h(x) for x in between(b0, b1))), hm(mean(a.sleep_h(x) for x in between(c0, c1)))],
    ]
    factor = a.hours(c0, c1, "Bike") / (a.hours(b0, b1, "Bike") / 4)
    add("06_training_camp", a, d, "09:30", "What did the training camp on Mallorca achieve?",
        "Comparison table, a highlighted recommendation beside it",
        frame=frame(a, d, "09:30", "Day off today", "Next ride Wednesday: 60 min easy", "Week 0 h", "12°, changeable, dry from 14:00"),
        header={"label": "MALLORCA, 18 TO 25 APRIL", "title": f"{k(factor)} times as much as a normal week"},
        content={"columns": [
            {"weight": 3, "element": "table", "first_bold": True,
             "columns": [{"name": "", "width": 3}, {"name": "normal week", "width": 3, "align": "r"}, {"name": "Mallorca", "width": 2, "align": "r"}],
             "rows": rows, "highlight": [0]},
            {"weight": 2, "element": "text", "inverted": True, "title": "NOW",
             "content": f"Three quiet days. Your resting HR today: {a.rhr(d)}. Only when it is back at {k(mean(a.rhr(x) for x in between(b0, b1)), 0)} has the work sunk in."}],
            "divider": False})

    # 11 Intensity distribution
    d = D("2026-06-28")

    def dist(x0, x1):
        z = [sum(x.get(f"hrTimeInZone_{i}") or 0 for x in a.on(x0, x1, "Bike")) for i in range(1, 6)]
        return [{"name": "easy (zones 1 and 2)", "value": round(z[0] + z[1]), "pattern": "white"},
                {"name": "moderate (zone 3)", "value": round(z[2]), "pattern": "gray"},
                {"name": "hard (zones 4 and 5)", "value": round(z[3] + z[4]), "pattern": "black"}]
    now, before = dist(d - dt.timedelta(days=27), d), dist(D("2026-01-01"), D("2026-03-31"))
    share = lambda t, i: round(100 * t[i]["value"] / sum(x["value"] for x in t))
    add("11_too_hard_too_often", a, d, "21:05", "Do I ride hard too often?",
        "Two 100 % bars compared",
        frame=frame(a, d, "21:05", f"Today: {k(a.hours(d, d, 'Bike'))} h ridden", "Next ride Tuesday: 90 min", f"Week {k(a.hours(monday(d), d, 'Bike'))} h", "22°, clear, dry"),
        header={"label": "INTENSITY, LAST 4 WEEKS", "title": f"{share(now, 1)} % of your time is in the middle zone"},
        content={"element": "shares", "rows": [{"name": "June", "parts": now, "highlight": True}, {"name": "Jan to Mar", "parts": before}]},
        sentence=f"Zone 3 is too hard to recover and too easy to be a stimulus. Rule of thumb: about 80 % easy, you are at {share(now, 0)} %.")

    # 15 Data gap
    d = D("2026-08-19")
    days = between(D("2026-07-16"), d)
    rh = [a.rhr(x) for x in days]
    gap = [i for i, v in enumerate(rh) if v is None]
    pre, post = mean(rh[:gap[0]]), mean(rh[gap[-1] + 1:])
    add("15_data_gap", a, d, "18:20", "How did my resting heart rate change on holiday?",
        "Line with a hatched gap: saying what is not known",
        frame=frame(a, d, "18:20", "Day off today", "Next ride tomorrow: 75 min easy", f"Week {k(a.hours(monday(d), d, 'Bike'))} h", "24°, sunny, dry"),
        header={"label": "RESTING HR, 5 WEEKS", "title": "I have no data for the holiday itself"},
        content={"columns": [
            {"weight": 3, "element": "line", "series": [{"values": rh}], "x": [short(x) for x in days], "x_show": [0, gap[0], len(days) - 1],
             "y": {"min": round(min(v for v in rh if v) - 3), "max": round(max(v for v in rh if v) + 3)},
             "annotate": [{"type": "range", "from": gap[0], "to": gap[-1], "pattern": "hatched", "text": f"{len(gap)} days without watch"}]},
            {"weight": 1, "rows": [
                {"element": "number", "title": "before", "value": k(pre, 0)},
                {"element": "number", "title": "since Monday", "value": k(post, 0)}]}]},
        sentence=f"Before it was {k(pre, 0)}, since Monday it is {k(post, 0)}. What happened in between, I cannot say.")


# ------------------------------------------------------------------ triathlete

def triathlete():
    a = Athlete("triathlet")

    # 04 Bedtimes
    d = D("2026-08-03")
    rows, beds = [], []
    for ev in rng(d - dt.timedelta(days=1), 7):          # ev = evening, the night belongs to the following day
        bw = a.bed_wake(ev + dt.timedelta(days=1))
        late = ev.weekday() in (4, 5)
        if bw:
            rows.append({"name": DAY[ev.weekday()], "from": round(bw[0], 2), "to": round(bw[1], 2), "highlight": late})
            if not late:
                beds.append(bw[0])
        else:
            rows.append({"name": DAY[ev.weekday()], "from": None, "text": "watch not worn"})
    usual = mean(beds)
    shift = mean(r["from"] for r in rows if r.get("highlight") and r["from"]) - usual
    add("04_tired_on_mondays", a, d, "07:10", "Why am I always so tired on Mondays?",
        "Time bars: each night as a window, two nights highlighted",
        frame=frame(a, d, "07:10", "Today: swim 2 km easy", "19:00 at the pool", "Week 0 h", "17°, sunny, dry"),
        header={"label": "YOUR NIGHTS, LAST WEEK", "title": f"At the weekend {k(shift)} hours later to bed"},
        content={"element": "timebars", "rows": rows, "axis": {"from": 21, "to": 34, "marks": [22, 24, 26, 28, 30, 32]},
                "lines": [{"value": round(usual, 2), "text": f"on weekdays: {hm(usual % 24)}"}]},
        sentence="Your body experiences that as a small jet lag every week.")

    # 05 Volume rises too fast
    d = D("2026-11-01")
    weeks = [monday(d) - dt.timedelta(days=7 * i) for i in range(9, -1, -1)]
    per = lambda kind: [round(a.hours(w, w + dt.timedelta(days=6), kind), 1) for w in weeks]
    sw, bi, ru = per("Swim"), per("Bike"), per("Run")
    tot = [x + y + z for x, y, z in zip(sw, bi, ru)]
    runkm = [a.km(w, w + dt.timedelta(days=6), "Run") for w in weeks]
    rise = tot[-1] / mean(tot[2:6]) - 1
    print(f"    triathlete weekly hours {tot}, run km {[round(x) for x in runkm]}")
    add("05_increasing_too_fast", a, d, "19:30", "Am I increasing too fast right now?",
        "Stacked bars by sport with a bracket over four weeks",
        frame=frame(a, d, "19:30", f"Today: {k(a.hours(d, d))} h trained", "Tomorrow: rest day advised", f"Week {k(tot[-1])} h", "8°, overcast, rain from 22:00"),
        header={"label": "HOURS PER WEEK", "title": f"Yes: from {k(mean(tot[2:6]), 0)} to {k(tot[-1], 0)} hours in four weeks"},
        content={"columns": [
            {"weight": 3, "element": "bars", "x": [short(w) for w in weeks],
             "stacks": [{"name": "Swim", "pattern": "white", "values": sw}, {"name": "Bike", "pattern": "gray", "values": bi}, {"name": "Run", "pattern": "black", "values": ru}],
             "y": {"marks": [0, round(max(tot))], "unit": "h"},
             "annotate": [{"type": "range", "from": 6, "to": 9, "text": "4 weeks of increase"}]},
            {"weight": 1, "rows": [
                {"element": "number", "title": "Run km this week", "value": k(runkm[-1], 0)},
                {"element": "number", "title": "four weeks ago", "value": k(runkm[5], 0)}]}]},
        sentence="After the break in September you came back too fast. Hold this level for two weeks, above all in running.")

    # 10 Race: the LLM notices a data problem
    d = D("2026-08-30")
    race = a.on(d, kind="Race")[0]
    t = race["duration"]
    zz = [race[f"hrTimeInZone_{i}"] for i in range(1, 6)]
    hard = (zz[3] + zz[4]) / sum(zz)
    add("10_race_and_zones", a, d, "17:45", "How was my race today?",
        "Key figures and shares: the LLM notices that the zones are wrong",
        frame=frame(a, d, "17:45", "Middle distance done", "Tomorrow: off", f"Week {k(a.hours(monday(d), d))} h", "23°, sunny, dry"),
        header={"label": "MIDDLE DISTANCE", "title": "Strong race, but your zones are off"},
        content={"columns": [
            {"weight": 2, "rows": [
                {"element": "number", "title": "Finish time", "value": f"{int(t // 3600)}:{int(t % 3600 // 60):02d}", "unit": "h"},
                {"element": "number", "title": "Average HR", "value": str(round(race["averageHR"]))}]},
            {"weight": 3, "element": "shares", "title": "Time in heart rate zones", "rows": [{"name": "Race", "parts": [
                {"name": "Zones 1 to 3", "value": round(zz[0] + zz[1] + zz[2]), "pattern": "white"},
                {"name": "Zone 4", "value": round(zz[3]), "pattern": "gray"},
                {"name": "Zone 5", "value": round(zz[4]), "pattern": "black"}]}]}]},
        sentence=f"{round(hard * 100)} % in zones 4 and 5 over five hours: that does not add up. Check your max heart rate (set to {a.zones['maxHeartRateUsed']}).")

    # 19 Short answer with memory
    d = D("2026-11-05")
    weeks = [monday(D("2026-11-01")) - dt.timedelta(days=7 * i) for i in range(5, -1, -1)]
    runkm = [round(a.km(w, w + dt.timedelta(days=6), "Run")) for w in weeks]
    add("19_short_answer", a, d, "20:15", "Can I run again tomorrow?",
        "Large short answer, reasons from notes and data",
        frame=frame(a, d, "20:15", "Today: swim", "Tomorrow: bike 60 min easy", f"Week {k(a.hours(monday(d), d))} h", "7°, rain until 23:00"),
        content={"columns": [
            {"weight": 2, "rows": [
                {"weight": 3, "element": "text", "inverted": True, "size": "huge", "bold": True, "centered": True, "content": "Not yet."},
                {"weight": 2, "element": "bars", "title": "Run km per week", "values": runkm, "x": [short(w) for w in weeks], "highlight": [3, 4, 5], "y": {"marks": [0, max(runkm)]}}]},
            {"weight": 3, "element": "list", "size": "normal", "points": [
                {"sign": "warn", "text": "On Monday you told me about pain in your shin."},
                {"sign": "warn", "text": f"Before that: run km from {runkm[1]} to {runkm[4]} in four weeks."},
                {"sign": "check", "text": "Swimming and cycling can continue."},
                {"sign": "open", "text": "Run test on Monday: 15 minutes, flat, only if pain-free."}]}],
            "divider": False})


# ------------------------------------------------------------------ semi-pro

def semipro():
    a = Athlete("halbprofi")

    # 08 Weight
    d = D("2026-11-19")
    days = rng(d, 90)
    raw = [a.weight.get(x.isoformat()) for x in days]
    smooth = [round(mean(a.weight.get(y.isoformat()) for y in rng(x, 7)), 2) for x in days]
    race = mean(a.weight.get(x.isoformat()) for x in between(D("2026-09-14"), D("2026-09-20")))
    diff = smooth[-1] - race
    months = [i for i, x in enumerate(days) if x.day == 1]
    add("08_weight", a, d, "07:05", "How is my weight doing?",
        "Two lines (measurement and mean) with a target band",
        frame=frame(a, d, "07:05", "Today: swim 3 km, run 50 min", "07:30 at the pool", f"Week {k(a.hours(monday(d), d))} h", "3°, clear, dry"),
        header={"label": "WEIGHT, 90 DAYS", "title": f"{'+' if diff > 0 else '−'}{k(abs(diff))} kg since the last race"},
        content={"columns": [
            {"weight": 3, "element": "line",
             "series": [{"name": "7-day mean", "values": smooth, "style": "thick"}, {"name": "measurement", "values": raw, "style": "thin"}],
             "x": [f"1 {MON[x.month - 1]}" for x in days], "x_show": months,
             "y": {"min": round(min(v for v in raw if v) - 0.6, 1), "max": round(max(v for v in raw if v) + 0.6, 1), "format": "{:.1f}", "unit": "kg"},
             "annotate": [{"type": "band", "from": race - 0.4, "to": race + 0.4, "text": "race weight"}]},
            {"weight": 1, "rows": [
                {"element": "number", "title": "Mean now", "value": k(smooth[-1]), "unit": "kg"},
                {"element": "number", "title": "Race week", "value": k(race), "unit": "kg"}]}]},
        sentence="In the off-season that is normal and intended. You need not do anything until spring.")

    # 09 Body Battery over the day
    def hours_of(x):
        s = dt.datetime.fromisoformat(x["startTimeLocal"])
        return s.hour + s.minute / 60, s.hour + s.minute / 60 + x["elapsedDuration"] / 3600

    def curve(day):
        subprocess.run([sys.executable, "-I", os.path.join(SYN, "generate.py"), "snapshot", "halbprofi", "--date", day.isoformat(), "--time", "21:30"],
                       check=True, capture_output=True)
        bb = json.load(open(os.path.join(SYN, "halbprofi", "snapshot", "bodybattery.json")))[0]
        off = dt.datetime.fromisoformat(bb["startTimestampLocal"][:19]) - dt.datetime.fromisoformat(bb["startTimestampGMT"][:19])
        t0 = dt.datetime.combine(day, dt.time())
        pts = {}
        for ts, lvl in bb["bodyBatteryValuesArray"]:
            local = dt.datetime(1970, 1, 1) + dt.timedelta(milliseconds=ts) + off
            pts[round((local - t0).total_seconds() / 900)] = lvl
        return [pts.get(i) for i in range(max(pts) + 1)]

    cand = [x for x in between(D("2026-03-01"), D("2026-09-30"))
            if (a.sleep.get(x.isoformat()) or {}).get("napTimeSeconds") and len(a.on(x)) == 2
            and hours_of(a.on(x)[0])[1] < 12.5 and hours_of(a.on(x)[1])[0] > 15.5]
    d = max(cand[:14], key=lambda x: a.sleep[x.isoformat()]["napTimeSeconds"] * 100 - cand.index(x))   # longest nap
    vals = curve(d)
    napgain = max(vals[52:58]) - vals[52]
    t0 = dt.datetime.combine(d, dt.time())
    n = len(vals)
    marks = []
    for x in a.on(d):
        st_ = dt.datetime.fromisoformat(x["startTimeLocal"])
        marks.append({"type": "event", "at": round((st_ - t0).total_seconds() / 900), "text": sport(x)})
    nap = a.sleep[d.isoformat()]["napTimeSeconds"] // 60
    marks.append({"type": "event", "at": 53, "text": "Nap"})
    marks.sort(key=lambda m: m["at"])
    lo = min(v for v in vals if v is not None)
    print(f"    semi-pro day {d}: {[m['text'] for m in marks]}, BB {vals[0]} -> {vals[-1]}, low {lo}")
    add("09_day_curve", a, d, "21:30", "How was my day?",
        "Day curve as an area, sessions and nap as markers",
        frame=frame(a, d, "21:30", f"Today: {k(a.hours(d, d))} h trained", "Tomorrow 07:30: swim", f"Week {k(a.hours(monday(d), d))} h", "9°, clear, dry"),
        header={"label": "ENERGY TODAY", "title": f"From {max(v for v in vals if v is not None)} to {vals[-1]}: a full training day"},
        content={"columns": [
            {"weight": 4, "element": "line", "series": [{"values": vals}], "area": "light",
             "x": [f"{i // 4}:00" for i in range(n)], "x_show": [0, 24, 48, 72], "y": {"min": 0, "max": 100, "marks": [0, 50, 100]},
             "annotate": marks},
            {"weight": 1, "rows": [
                {"element": "number", "title": "Now", "value": str(vals[-1])},
                {"element": "number", "title": "Nap", "value": f"+{napgain}"}]}]},
        sentence=f"A {nap}-minute nap brought back {napgain} points. The evening session cost more: go to bed early today.")

    # 12 Weekly plan (the plan comes from memory, not from Garmin: made up here)
    d = D("2026-09-14")
    add("12_race_week", a, d, "06:45", "What is on this week?",
        "Weekly plan from memory (plan made up)",
        frame=frame(a, d, "06:45", "Today: swim 2 km easy", "07:30 at the pool", "Week 0 / 6 h", "12°, fog, sunny from 10:00"),
        header={"label": "RACE WEEK", "title": "Do little, stay fresh: Sunday counts"},
        content={"element": "week", "days": [
            {"day": "Mon", "today": True, "rows": ["Swim", "2 km easy"]},
            {"day": "Tue", "rows": ["Bike 60 min", "3 × 3 min", "race pace"]},
            {"day": "Wed", "rows": ["Run 40 min", "easy"]},
            {"day": "Thu", "rows": ["Swim", "1.5 km"]},
            {"day": "Fri", "rows": ["off", "check bike"]},
            {"day": "Sat", "rows": ["Bike 20 min", "Run 10 min"]},
            {"day": "Sun", "important": True, "rows": ["RACE", "Start 9:10"]}]},
        sentence="Six hours instead of your usual fifteen. The form is there, now it is only about freshness.")

    # 16 Monthly report
    d = D("2026-10-31")
    m0 = D("2026-10-01")
    weeks = [monday(m0) + dt.timedelta(days=7 * i) for i in range(5)]
    wh = [round(a.hours(w, w + dt.timedelta(days=6)), 1) for w in weeks]
    days = between(m0, d)
    rh = [a.rhr(x) for x in days]
    table = []
    for kind in ("Swim", "Bike", "Run", "Strength"):
        acts = a.on(m0, d, kind)
        table.append([kind, str(len(acts)), k(sum(x["duration"] for x in acts) / 3600), k(sum(x["distance"] or 0 for x in acts) / 1000, 0) if kind != "Strength" else "–"])
    total = a.hours(m0, d)
    sept = a.hours(D("2026-09-01"), D("2026-09-30"))
    print(f"    semi-pro October {k(total)} h, September {k(sept)} h, weeks {wh}")
    add("16_monthly_report", a, d, "19:00", "Give me my monthly report for October.",
        "Full screen with four fields: bars, line, table, text",
        fullscreen=True,
        header={"label": "MONTHLY REPORT OCTOBER", "right": "Semi-pro triathlon", "title": f"{k(total, 0)} hours: break taken, build-up begun"},
        content={"rows": [
            {"columns": [
                {"element": "bars", "title": "Hours per week", "values": wh, "x": [short(w) for w in weeks], "show_values": True, "value_format": "{:.1f}", "y": {"marks": [0, round(max(wh))]}},
                {"element": "line", "title": "Resting HR", "series": [{"values": rh}], "x": [short(x) for x in days], "x_show": [0, 15, 30],
                 "y": {"min": min(rh) - 2, "max": max(rh) + 2}}]},
            {"columns": [
                {"element": "table", "size": "small", "first_bold": True,
                 "columns": [{"name": "", "width": 8}, {"name": "Sessions", "width": 6, "align": "r"}, {"name": "Hours", "width": 5, "align": "r"}, {"name": "km", "width": 4, "align": "r"}],
                 "rows": table},
                {"element": "text", "border": True, "title": "FOR NOVEMBER",
                 "content": f"In September it was {k(sept, 0)} hours. Now increase in small steps and stay careful with running."}]}]})


def math_floor(x):
    return int(x // 1)


def math_ceil(x):
    return int(-(-x // 1))


def main():
    runner()
    swimmer()
    cyclist()
    triathlete()
    semipro()
    out = os.path.join(HERE, "specs")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f[:2].isdigit() and int(f[:2]) < 20:
            os.remove(os.path.join(out, f))
    for name, spec in sorted(SPECS):
        json.dump(spec, open(os.path.join(out, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(SPECS)} specs written to specs/")


if __name__ == "__main__":
    main()
