#!/usr/bin/env python3
"""Further design ideas (20 to 63) as specs in specs/.

Unlike in examples.py the numbers here are made up, not computed from the synthetic
athletes. This is about form: what the LLM could show with the kit.

  python3 ideas.py && python3 render.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS = []
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def R(clock, date, weather, today, upcoming, week, energy):
    return {"time": clock, "date": date, "weather": weather, "today": today, "next": upcoming, "week": week, "energy": f"Energy {energy}"}


RUN = lambda clock, energy=62: R(clock, "Friday, 20 November", "6°, overcast, dry from 15:00", "Today: 8 km easy", "Best between 15:00 and 17:00", "Week 18 / 25 km", energy)
BIKE = lambda clock, energy=55: R(clock, "Saturday, 6 June", "19°, sunny, wind from the west", "Today: 3 h endurance", "Start 10:00", "Week 5.5 / 9 h", energy)
TRI = lambda clock, energy=48: R(clock, "Tuesday, 18 August", "24°, sunny, dry", "Today: swim 2.5 km", "18:30 at the pool", "Week 3.2 / 11 h", energy)


def add(name, question, shows, **spec):
    SPECS.append((name, {"question": question, "shows": shows, "numbers": "made up", **spec}))


add("20_morning_briefing", "Good morning. What does my day look like?", "Morning overview: two key figures and three items",
    frame=RUN("06:50", 78),
    header={"label": "GOOD MORNING", "title": "Well rested, and it stays dry from 15:00"},
    content={"columns": [
        {"element": "number", "title": "Sleep", "value": "7:20", "unit": "h"},
        {"element": "number", "title": "Energy", "value": "78"},
        {"weight": 3, "element": "list", "points": [
            {"sign": "open", "text": "8 km easy, best between 15:00 and 17:00"},
            {"sign": "open", "text": "30 minutes of strength in the evening"},
            {"sign": "check", "text": "Resting HR 48: all normal"}]}]})

add("21_weekly_goal_ring", "How far am I this week?", "Ring for progress, days as horizontal bars",
    frame=RUN("19:40"),
    header={"label": "WEEKLY GOAL", "title": "18 of 25 km: Saturday completes the week"},
    content={"columns": [
        {"weight": 2, "element": "ring", "value": 0.72, "center": "72 %", "sub": "18 of 25 km"},
        {"weight": 3, "element": "hbars", "max": 10, "rows": [
            {"name": "Monday", "value": 6, "text": "6 km"}, {"name": "Wednesday", "value": 8, "text": "8 km"},
            {"name": "Thursday", "value": 4, "text": "4 km"}, {"name": "Saturday", "value": 7, "text": "7 km planned", "pattern": "white"}]}]},
    sentence="The 7 km on Saturday are exactly enough.")

add("22_recovery_gauge", "How recovered am I today?", "Gauge with three ranges and reasons",
    frame=RUN("07:10", 45),
    header={"label": "RECOVERY", "title": "Half recovered: only easy today"},
    content={"columns": [
        {"weight": 2, "element": "gauge", "value": 0.45, "center": "45",
         "segments": [{"to": 0.33, "pattern": "black", "name": "tired"}, {"to": 0.66, "pattern": "gray"}, {"to": 1, "pattern": "white", "name": "fresh"}]},
        {"weight": 3, "element": "list", "points": [
            {"sign": "warn", "text": "Intervals yesterday, load was high"},
            {"sign": "warn", "text": "Sleep 6:10, 50 minutes below average"},
            {"sign": "check", "text": "Resting HR normal"}]}]},
    sentence="An easy run is fine, pace work again from tomorrow.")

add("23_day_as_clock", "What did my day look like?", "24-hour dial with sleep, sitting and run",
    frame=RUN("21:15", 31),
    header={"label": "YOUR DAY AT A GLANCE", "title": "Nine hours sitting, one hour running"},
    content={"columns": [
        {"weight": 2, "element": "clock", "pointer": 21.25, "boegen": [
            {"from": 23.1, "to": 6.6, "pattern": "black"}, {"from": 8.5, "to": 17.5, "pattern": "light"}, {"from": 18, "to": 19, "pattern": "hatched"}]},
        {"weight": 3, "element": "list", "points": [
            {"sign": "dot", "lead": "Black:", "text": "sleep, 7:30 h"},
            {"sign": "dot", "lead": "Light:", "text": "sitting, 9 h with two breaks"},
            {"sign": "dot", "lead": "Hatched:", "text": "run, 8.2 km"},
            {"sign": "open", "text": "Tomorrow, get up briefly every hour"}]}]})

add("24_route", "Show me today's run.", "Route as a line with kilometre markers, fastest section thick",
    frame=RUN("18:55", 38),
    header={"label": "TODAY'S RUN", "title": "10.2 km: you were fastest at the end"},
    content={"columns": [
        {"weight": 3, "element": "route", "highlight": [16, 18],
         "points": [[0, 0], [2, -1], [4, -1.5], [6, -1], [7.5, 0], [8.5, 1.5], [9, 3], [8.5, 4.5], [7, 5.5], [5, 6], [3.5, 5.5], [2.5, 4.5],
                    [3, 3.5], [4, 3], [4.5, 2], [3.5, 1.2], [2, 1.4], [1, 1.1], [0.4, 0.5]],
         "marks": [{"at": 4, "text": "km 2"}, {"at": 9, "text": "km 5", "dy": 6}, {"at": 13, "text": "km 8", "dx": 10, "dy": -12}]},
        {"weight": 1, "rows": [
            {"element": "number", "title": "Time", "value": "52:10"},
            {"element": "number", "title": "Average", "value": "5:07", "unit": "/km"}]}]},
    sentence="The last kilometre was 19 seconds faster than your average.")

add("25_body", "What is going on with my shin, and what do I do now?", "Body figure with a marked spot, the plan beside it",
    frame=TRI("20:15"),
    header={"label": "FROM YOUR NOTE ON MONDAY", "title": "Left shin: three more days without running"},
    content={"columns": [
        {"weight": 2, "element": "body", "annotate": [{"part": "shin_l", "text": "Shin", "sub": "since Monday"}]},
        {"weight": 3, "element": "list", "points": [
            {"sign": "warn", "text": "Run km tripled within four weeks"},
            {"sign": "check", "text": "Bike and swim without pain"},
            {"sign": "open", "text": "Run test on Monday: 15 minutes, flat"},
            {"sign": "open", "text": "If it gets worse: see a doctor"}]}],
        "divider": False})

add("26_sleep_stages", "How was my night?", "Sleep stages as a step chart",
    frame=RUN("06:55", 74),
    header={"label": "LAST NIGHT", "title": "Lots of deep sleep before 2:00, restless from 4:00"},
    content={"columns": [
        {"weight": 3, "element": "stages", "stages": ["awake", "REM", "light", "deep"], "axis": {"from": 22.5, "to": 31, "marks": [24, 26, 28, 30]},
         "spans": [{"from": a, "to": b, "stage": s} for a, b, s in [
             (22.8, 23.0, 2), (23.0, 23.9, 3), (23.9, 24.3, 2), (24.3, 24.7, 1), (24.7, 25.5, 3), (25.5, 26.2, 2), (26.2, 26.7, 1), (26.7, 27.6, 2),
             (27.6, 27.7, 0), (27.7, 28.4, 2), (28.4, 28.9, 1), (28.9, 29.0, 0), (29.0, 29.8, 2), (29.8, 30.3, 1), (30.3, 30.4, 0), (30.4, 30.6, 2)]]},
        {"weight": 1, "rows": [
            {"element": "number", "title": "Deep sleep", "value": "1:40", "unit": "h"},
            {"element": "number", "title": "Times awake", "value": "3"}]}]},
    sentence="7:30 hours in total: a good night.")

add("27_big_picture_radar", "Where do I stand overall?", "Radar chart: now against three months ago",
    frame=RUN("19:20"),
    header={"label": "THE BIG PICTURE", "title": "Endurance strong, strength and sleep lag"},
    content={"columns": [
        {"weight": 3, "element": "radar", "axes": ["Endurance", "Speed", "Strength", "Sleep", "Recovery"],
         "series": [{"name": "now", "values": [0.9, 0.7, 0.35, 0.5, 0.65]}, {"name": "3 months ago", "values": [0.65, 0.6, 0.4, 0.75, 0.7]}]},
        {"weight": 2, "element": "text", "content": "Endurance has clearly grown since August, sleep has suffered. Strength twice a week would help most now."}]})

add("28_month_calendar", "How consistent was I in October?", "Month calendar with a sign per day",
    frame=RUN("19:30"),
    header={"label": "OCTOBER", "title": "19 active days, never more than two days off"},
    content={"columns": [
        {"weight": 4, "element": "month", "start_weekday": 3, "days": 31, "highlight": [18],
         "marks": {**{str(d): "dot" for d in (1, 3, 6, 8, 10, 13, 15, 17, 21, 22, 24, 27, 29, 30, 31)}, **{str(d): "large" for d in (4, 11, 25)}}},
        {"weight": 1, "rows": [{"element": "number", "title": "active days", "value": "19"}, {"element": "number", "title": "long runs", "value": "3"}]}]},
    sentence="Dot: training. Square: long run. Black: half marathon.")

add("29_longest_runs", "What were my longest runs this year?", "Ranking as horizontal bars",
    frame=RUN("19:35"),
    header={"label": "YOUR LONGEST RUNS 2026", "title": "Five over 20 km, all since August"},
    content={"element": "hbars", "max": 26, "rows": [
        {"name": "27 September", "value": 24.1, "text": "24.1 km in 2:11 h", "highlight": True},
        {"name": "13 September", "value": 22.5, "text": "22.5 km in 2:04 h"},
        {"name": "18 October", "value": 21.1, "text": "Half marathon in 1:37 h"},
        {"name": "30 August", "value": 21.0, "text": "21.0 km in 1:58 h"},
        {"name": "16 August", "value": 20.2, "text": "20.2 km in 1:55 h"}]},
    sentence="Before August your longest run was 16 km.")

add("30_interval_structure", "What kind of session am I doing today?", "Structure of the session: width is duration, height is intensity",
    frame=RUN("16:30", 70),
    header={"label": "TODAY: INTERVALS, 47 MINUTES", "title": "5 × 3 minutes hard, 2 minutes jog in between"},
    content={"element": "blocks", "parts": [{"min": 12, "height": 0.35, "text": "warm up", "sub": "12 min"}]
            + [p for i in range(5) for p in ({"min": 3, "height": 0.95, "text": str(i + 1)}, {"min": 2, "height": 0.22})]
            + [{"min": 10, "height": 0.3, "text": "cool down", "sub": "10 min"}]},
    sentence="Hard means heart rate 165 to 175. If the third interval is slower than the first, stop after four.")

add("31_seesaw", "Am I training more than I recover?", "Seesaw: load against recovery",
    frame=TRI("21:00", 29),
    header={"label": "LAST 7 DAYS", "title": "Yes: the load weighs more"},
    content={"columns": [
        {"weight": 3, "element": "seesaw", "left": {"name": "Load", "value": 78}, "right": {"name": "Recovery", "value": 52}},
        {"weight": 2, "element": "list", "points": [
            {"sign": "warn", "text": "9.5 h of training, usually 7"},
            {"sign": "warn", "text": "Sleep 6:20 on average"},
            {"sign": "open", "text": "Two quiet days even it out"}]}]})

add("32_battery", "How much energy do I have left?", "Large battery, the recommendation beside it",
    frame=RUN("17:20", 36),
    header={"label": "ENERGY NOW", "title": "36: not enough for a hard run"},
    content={"columns": [
        {"weight": 3, "element": "battery", "value": 0.36, "center": "36", "sub": "this morning it was 61"},
        {"weight": 2, "element": "text", "inverted": True, "content": "Walk easy for 30 minutes. Or rest today and be fresh tomorrow morning."}],
        "divider": False})

add("33_sun_arc", "When should I run today?", "Sun arc with a marked time window",
    frame=RUN("09:10", 71),
    header={"label": "RUNNING TODAY", "title": "Best between 14:00 and 15:30"},
    content={"columns": [
        {"weight": 3, "element": "sunarc", "sunrise": 7.6, "sunset": 16.5, "now": 9.2, "window": {"from": 14, "to": 15.5, "text": "dry and light"}},
        {"weight": 1, "rows": [{"element": "number", "title": "at 14:00", "value": "9°"}, {"element": "number", "title": "dark from", "value": "16:30"}]}]},
    sentence="It rains in the morning, after 16:30 you need a headlamp.")

add("34_trend_list", "How am I doing at the moment?", "Five values with a small curve and direction",
    frame=RUN("20:05"),
    header={"label": "LAST 14 DAYS", "title": "Four values steady, only sleep is slipping"},
    content={"element": "trends", "rows": [
        {"name": "Resting HR", "value": "49", "trend": "flat", "values": [49, 48, 49, 50, 49, 48, 49, 49, 50, 49, 48, 49, 49, 49]},
        {"name": "Sleep", "value": "6:40", "trend": "down", "values": [7.5, 7.4, 7.6, 7.3, 7.4, 7.2, 7.1, 7.2, 6.9, 7.0, 6.8, 6.7, 6.8, 6.7]},
        {"name": "Morning energy", "value": "71", "trend": "flat", "values": [74, 72, 75, 70, 73, 71, 74, 69, 72, 73, 70, 72, 70, 71]},
        {"name": "Stress", "value": "24", "trend": "flat", "values": [22, 25, 23, 24, 26, 22, 23, 25, 24, 23, 26, 24, 23, 24]},
        {"name": "Run km per week", "value": "38", "trend": "up", "values": [30, 30, 31, 31, 32, 33, 33, 34, 35, 35, 36, 37, 37, 38]}]},
    sentence="Go to bed before 23:00 twice this week.")

add("35_climbing_mountain", "How much climbing was that at the training camp?", "Metres climbed as mountains",
    frame=BIKE("09:30", 22),
    header={"label": "MALLORCA IN METRES CLIMBED", "title": "5,109 m of climbing: 1.7 times the Zugspitze"},
    content={"columns": [
        {"weight": 3, "element": "mountain", "value": 5109, "summit": 2962, "name": "Zugspitze"},
        {"weight": 1, "rows": [{"element": "number", "title": "in 8 days", "value": "5,109"}, {"element": "number", "title": "normal week", "value": "276"}]}]},
    sentence="That is what you usually ride in four months.")

add("36_fuelling", "How do I fuel during the half marathon?", "Timeline with points above and below",
    frame=RUN("20:30"),
    header={"label": "YOUR HALF MARATHON IN 1:37", "title": "Two gels, water three times"},
    content={"element": "timeline", "from": 0, "to": 97, "points": [
        {"at": 0, "text": "Start", "above": False}, {"at": 21, "text": "Water", "sub": "km 4.5", "above": True},
        {"at": 33, "text": "Gel 1", "sub": "km 7", "above": False, "highlight": True}, {"at": 46, "text": "Water", "sub": "km 10", "above": True},
        {"at": 65, "text": "Gel 2", "sub": "km 14", "above": False, "highlight": True}, {"at": 78, "text": "Water", "sub": "km 17", "above": True},
        {"at": 97, "text": "Finish", "above": False}]},
    sentence="Take the gel just before the water station, then you can wash it down.")

add("37_why_low_energy", "Why is my energy so low today?", "Waterfall: how a number comes about",
    frame=RUN("07:05", 41),
    header={"label": "ENERGY THIS MORNING", "title": "41 instead of 72: the short night costs most"},
    content={"element": "waterfall", "start": {"name": "usual", "value": 72}, "end": {"name": "today"},
            "steps": [{"name": "Sleep 5:40", "value": -18}, {"name": "Intervals", "value": -9}, {"name": "Stress", "value": -6}, {"name": "Rest day Mon", "value": 2}]},
    sentence="Easy or off today, one normal night is enough.")

add("38_wind", "How do I ride in this wind today?", "Compass with wind direction and recommended heading",
    frame=BIKE("09:40"),
    header={"label": "WIND TODAY", "title": "Into the wind first, pushed on the way back"},
    content={"columns": [
        {"weight": 2, "element": "compass", "wind_from": 265, "heading": 265},
        {"weight": 1, "rows": [{"element": "number", "title": "Wind from west", "value": "24", "unit": "km/h"}, {"element": "number", "title": "Gusts up to", "value": "45"}]},
        {"weight": 2, "element": "list", "points": [
            {"sign": "dot", "lead": "Arrow:", "text": "wind"},
            {"sign": "dot", "lead": "Dots:", "text": "your way out"},
            {"sign": "warn", "text": "It gets rough on open hilltops"}]}]})

add("39_listening", "(button pressed)", "State: the device is listening",
    frame=RUN("19:02"),
    content={"rows": [
        {"weight": 2, "element": "text", "size": "large", "centered": True, "middle": True, "content": "I'm listening …"},
        {"weight": 3, "element": "wave", "values": [0.1, 0.2, 0.15, 0.4, 0.7, 0.5, 0.9, 0.6, 0.3, 0.5, 0.8, 1.0, 0.7, 0.4, 0.2, 0.3, 0.6, 0.85, 0.5, 0.3, 0.15, 0.25, 0.5, 0.7, 0.4, 0.2, 0.1, 0.1, 0.05, 0.05]},
        {"weight": 1, "element": "text", "size": "small", "centered": True, "content": "Release the button when you are done"}],
        "divider": False})

add("40_working", "(after the question)", "State: showing what is happening right now",
    frame=RUN("19:02"),
    header={"label": "ONE MOMENT", "title": "I'm looking into your data …"},
    content={"element": "list", "points": [
        {"sign": "check", "text": "Understood: “How was my sleep this week?”"},
        {"sign": "check", "text": "7 nights loaded"},
        {"sign": "check", "text": "Compared with your summer"},
        {"sign": "open", "text": "Drawing the answer"}]})

add("41_clarifying_question", "How was my run?", "Clarifying question, answered with the buttons",
    frame=RUN("19:03"),
    header={"label": "QUICK QUESTION", "title": "Which run do you mean?"},
    content={"element": "buttons", "options": [
        {"button": 2, "text": "Yesterday: 8 km easy", "highlight": True},
        {"button": 3, "text": "Sunday: half marathon"}]},
    sentence="Or hold the button and say it more precisely.")

add("42_offline", "(no Wi-Fi)", "Error state: saying honestly what is still correct",
    frame=RUN("16:42"),
    header={"label": "NO CONNECTION", "title": "No Wi-Fi: you see the state from 14:10"},
    content={"columns": [
        {"weight": 1, "element": "number", "title": "last update", "value": "14:10"},
        {"weight": 3, "element": "list", "points": [
            {"sign": "warn", "text": "I cannot answer questions right now"},
            {"sign": "check", "text": "Time and plan are still correct"},
            {"sign": "open", "text": "I will retry every 5 minutes"}]}]})

add("43_split_times", "Which split times do I need for 1:35?", "Table to memorise",
    frame=RUN("20:10"),
    header={"label": "TARGET 1:35:00", "title": "You need 4:30 per kilometre"},
    content={"columns": [
        {"weight": 3, "element": "table", "first_bold": True, "columns": [{"name": "at", "width": 2}, {"name": "Time", "width": 2, "align": "r"}, {"name": "", "width": 1}],
         "rows": [["5 km", "22:31", ""], ["10 km", "45:02", ""], ["15 km", "1:07:33", ""], ["20 km", "1:30:04", ""], ["Finish", "1:35:00", ""]], "highlight": [4]},
        {"weight": 2, "element": "text", "border": True, "content": "Last time it was 4:35. Five seconds faster is possible if you start calmly."}],
        "divider": False})

add("44_today_or_tomorrow", "Should I do the long run today or tomorrow?", "Two boxes side by side, the recommendation with a thick border",
    frame=RUN("08:20", 34),
    header={"label": "LONG RUN", "title": "Tomorrow is the better choice"},
    content={"columns": [
        {"box": True, "element": "list", "title": "TODAY", "points": [
            {"sign": "warn", "text": "Rain until 18:00"}, {"sign": "warn", "text": "Energy 34"}, {"sign": "check", "text": "You would have time"}]},
        {"box": "thick", "element": "list", "title": "TOMORROW", "points": [
            {"sign": "check", "text": "dry, 8°"}, {"sign": "check", "text": "after a day off"}, {"sign": "check", "text": "best window 9:00 to 12:00"}]}],
        "divider": False},
    sentence="Rest today, head out at 9:00 tomorrow.")

add("45_milestone", "(the device speaks up on its own)", "Full screen: a milestone celebrated big",
    fullscreen=True,
    header={"label": "MILESTONE", "right": "14 November 2026"},
    content={"rows": [
        {"weight": 3, "element": "text", "inverted": True, "size": "huge", "bold": True, "centered": True, "content": "1,000 km"},
        {"weight": 3, "columns": [
            {"element": "number", "title": "Runs", "value": "112"},
            {"element": "number", "title": "Hours", "value": "89"},
            {"element": "number", "title": "longest run", "value": "24.1", "unit": "km"}]},
        {"weight": 1, "element": "text", "centered": True, "content": "Last year you were at 640 km on the same day."}],
        "divider": False})

add("46_countdown", "How long until the race?", "Countdown and preparation phases with a pointer",
    frame=TRI("07:15"),
    header={"label": "MIDDLE DISTANCE ON 30 AUGUST", "right": "weeks of preparation", "title": "12 days to go: time to cut back"},
    content={"columns": [
        {"weight": 1, "element": "number", "value": "12", "unit": "days"},
        {"weight": 3, "element": "scale",
         "segments": [{"name": "Base", "from": 0, "to": 8, "pattern": "white"}, {"name": "Build", "from": 8, "to": 14, "pattern": "light"},
                      {"name": "Peak", "from": 14, "to": 17, "pattern": "gray"}, {"name": "Taper", "from": 17, "to": 20, "pattern": "black"}],
         "pointer": [{"value": 18.3, "text": "you are here"}]}]},
    sentence="Two more short hard sessions this week, then only easy.")

actual, total = [], 0
for w in range(46):
    total += 39 + 9 * math.sin(w / 3.0) + (-20 if w in (6, 30, 31) else 0)
    actual.append(round(total))
plan = [round(2000 * (w + 1) / 52) for w in range(52)]
forecast = round((actual[-1] + 6 * 39) / 10) * 10
add("47_annual_goal", "Will I make my 2,000 km this year?", "Actual line against a dotted plan line",
    frame=RUN("19:45"),
    header={"label": "ANNUAL GOAL 2,000 KM", "title": f"On track: forecast {forecast:,} km"},
    content={"columns": [
        {"weight": 3, "element": "line", "series": [{"name": "run", "values": actual + [None] * 6}, {"name": "plan", "values": plan, "style": "dotted"}],
         "x": [MON[min(11, w * 12 // 52)] for w in range(52)], "x_show": [0, 13, 26, 39, 51], "y": {"min": 0, "max": 2100, "marks": [0, 1000, 2000]}},
        {"weight": 1, "rows": [
            {"element": "number", "title": "so far", "value": f"{actual[-1]:,}"},
            {"element": "number", "title": "ahead of plan", "value": f"+{actual[-1] - plan[45]}", "unit": "km"}]}]},
    sentence=f"{math.ceil((2000 - actual[-1]) / 6)} km per week are enough until New Year's Eve.")

add("48_rain_by_hour", "When will it stay dry today?", "Hourly bars with a bracket over the window",
    frame=RUN("08:05", 70),
    header={"label": "RAIN TODAY", "title": "Dry from 15:00 to 18:00"},
    content={"columns": [
        {"weight": 3, "element": "bars", "values": [80, 85, 90, 85, 70, 60, 40, 10, 5, 5, 20, 50, 70, 75],
         "x": [f"{h}:00" for h in range(8, 22)], "x_show": [0, 4, 7, 10, 13], "y": {"min": 0, "max": 100, "marks": [0, 50, 100], "unit": "%"},
         "annotate": [{"type": "range", "from": 7, "to": 9, "text": "your window"}]},
        {"weight": 1, "rows": [{"element": "number", "title": "at 15:00", "value": "9°"}, {"element": "number", "title": "Wind", "value": "12", "unit": "km/h"}]}]},
    sentence="After that the rain returns and it gets dark.")

add("49_clothing", "What do I wear for my run?", "Two temperatures and a checklist",
    frame=R("17:05", "Tuesday, 12 January", "2°, clear, wind 20 km/h", "Today: 10 km easy", "Start 17:30", "Week 8 / 35 km", 66),
    header={"label": "OUTSIDE NOW", "title": "Cold and windy: one more layer"},
    content={"columns": [
        {"weight": 1, "rows": [{"element": "number", "title": "Temperature", "value": "2°"}, {"element": "number", "title": "feels like", "value": "−3°"}]},
        {"weight": 3, "element": "list", "points": [
            {"sign": "check", "text": "Long tights, long sleeve, wind jacket"},
            {"sign": "check", "text": "Gloves and headband"},
            {"sign": "check", "text": "Headlamp: it is already dark"},
            {"sign": "open", "text": "Take the first 10 minutes slowly"}]}]})

add("50_last_year", "Was I faster last year?", "Three large numbers side by side",
    frame=RUN("19:50"),
    header={"label": "HALF MARATHON COMPARED", "title": "Six minutes faster than a year ago"},
    content={"columns": [
        {"element": "number", "title": "October 2025", "value": "1:43:10"},
        {"element": "number", "title": "October 2026", "value": "1:37:00"},
        {"element": "number", "title": "Difference", "value": "−6:10", "sub": "17 seconds per km"}]},
    sentence="The difference comes from the second half: in 2025 you faded from km 15, this year you did not.")

sw = [98, 97, 98, 99, 98, 99, 100, 99, 100, 101, 100, 101, 104, 106, 107, 109]
add("51_swim_hundreds", "How evenly did I swim today?", "16 bars with an average line and a bracket over the fade",
    frame=TRI("20:40", 33),
    header={"label": "16 × 100 METRES", "title": "Even until the twelfth, then it gets tough"},
    content={"element": "bars", "values": sw, "x": [str(i + 1) for i in range(16)], "y": {"min": 90, "max": 112, "marks": [90, 100, 110], "format": "m:ss"},
            "annotate": [{"type": "threshold", "value": sum(sw) / len(sw), "legend": True, "text": "average 1:41"},
                         {"type": "range", "from": 12, "to": 15, "text": "up to 9 seconds slower"}]},
    sentence="Next time, rest one minute longer after the eighth.")

hr = [round(128 + 18 * (1 - math.exp(-i / 6)) + (26 * math.exp(-((i - 30) / 2.5) ** 2)) + 2 * math.sin(i * 1.3)) for i in range(51)]
add("52_heart_rate_in_run", "How was my heart rate during today's run?", "Heart rate curve with a threshold and a circled peak",
    frame=RUN("18:50", 40),
    header={"label": "HEART RATE IN TODAY'S RUN", "title": f"Briefly up to {max(hr)} on the climb at km 6"},
    content={"element": "line", "series": [{"values": hr}], "x": [f"{i / 5:.0f} km" for i in range(51)], "x_show": [0, 10, 20, 30, 40, 50],
            "y": {"min": 120, "max": 185, "marks": [120, 150, 180]},
            "annotate": [{"type": "threshold", "value": 169, "text": "zone 5 from 169"}, {"type": "circle", "at": hr.index(max(hr)), "text": "climb"}]},
    sentence="Otherwise you stayed calmly at 145. That fits an easy run.")

add("53_interval_recovery", "How well do I recover between intervals?", "Five bars with values: a trend at a glance",
    frame=RUN("18:30", 35),
    header={"label": "HEART RATE DROP IN THE BREAK", "title": "Your heart rate drops more slowly each time"},
    content={"columns": [
        {"weight": 3, "element": "bars", "values": [38, 36, 33, 29, 24], "x": ["after 1", "after 2", "after 3", "after 4", "after 5"], "show_values": True,
         "highlight": [4], "y": {"min": 0, "max": 45, "marks": [0]}},
        {"weight": 1, "element": "number", "title": "first to last", "value": "−14", "sub": "beats in 1 min"}]},
    sentence="After the fifth you were no longer recovered. Four intervals would have been enough today.")

add("54_week_report", "How was my week?", "Report as a list with check marks and one warning",
    frame=R("19:10", "Sunday, 22 November", "5°, clear, dry", "Rest day", "Tomorrow: 8 km easy", "Week 41 / 40 km", 64),
    header={"label": "WEEK 47 IN REVIEW", "title": "Four of five goals achieved"},
    content={"element": "list", "points": [
        {"sign": "check", "text": "4 runs as planned, 41 km"},
        {"sign": "check", "text": "Long run: 18 km easy, all the way"},
        {"sign": "check", "text": "Strength on Thursday"},
        {"sign": "check", "text": "Sleep 7:25 on average"},
        {"sign": "warn", "text": "Two easy runs were too fast"}]})

add("55_shoes", "How long will my shoes last?", "Horizontal bars with a guideline (data from memory)",
    frame=RUN("19:25"),
    header={"label": "YOUR SHOES", "title": "The daily shoe lasts about 160 km more"},
    content={"element": "hbars", "max": 900, "threshold": {"value": 800, "text": "guideline 800 km"}, "rows": [
        {"name": "Daily", "value": 640, "text": "640 km", "highlight": True},
        {"name": "Tempo", "value": 210, "text": "210 km"},
        {"name": "Race", "value": 95, "text": "95 km"}]},
    sentence="At 38 km per week that is about four more weeks.")

add("56_good_night", "Good night.", "Evening screen: two times and a look at tomorrow",
    frame=R("22:10", "Thursday, 19 November", "4°, clear", "Done today: 8 km", "Tomorrow: tempo run 17:00", "Week 26 / 40 km", 22),
    header={"label": "GOOD NIGHT", "title": "Lights out by 22:45 gives you eight hours"},
    content={"columns": [
        {"element": "number", "title": "in bed by", "value": "22:45"},
        {"element": "number", "title": "Alarm", "value": "6:45"},
        {"weight": 2, "element": "list", "points": [
            {"sign": "open", "text": "Tomorrow: tempo run 8 km, 17:00"},
            {"sign": "open", "text": "Dry, 6°"},
            {"sign": "check", "text": "Yesterday you were in bed at 22:50"}]}]})

streak = [[0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0], [1, 0, 0, 0, 0, 0, 0]] + [[2, 0, 1, 2, 0, 3, 0], [0, 2, 0, 1, 0, 3, 1], [2, 0, 2, 0, 1, 3, 0]] * 3
add("57_streak", "How long have I kept going without a gap?", "Small grid with a framed streak",
    frame=RUN("19:15"),
    header={"label": "YOUR STREAK", "title": "Nine weeks without a gap"},
    content={"columns": [
        {"weight": 3, "element": "grid", "weeks": streak, "annotate": [{"from": 3, "to": 11, "text": "since 21 September"}]},
        {"weight": 2, "element": "number", "value": "9", "unit": "weeks", "title": "at least 3 runs", "sub": "best so far: 11"}]},
    sentence="Three more weeks to your record.")

add("58_term_explained", "What is VO2max, actually?", "Explanation almost entirely in text, plus your own value",
    frame=RUN("20:20"),
    header={"label": "EXPLAINED", "title": "VO2max: how much oxygen your body uses"},
    content={"columns": [
        {"weight": 3, "element": "text", "content": "The higher the value, the longer you can hold a pace. The watch estimates it from pace and heart rate in your runs. It changes over weeks, not days."},
        {"weight": 1, "element": "number", "title": "your value", "value": "50", "sub": "49 in January"}]})

add("59_week_collage", "Sum up my week.", "Full-screen collage of five different elements",
    fullscreen=True,
    header={"label": "WEEK 47", "right": "16 to 22 November", "title": "A well-rounded week"},
    content={"rows": [
        {"weight": 5, "columns": [
            {"weight": 2, "element": "ring", "value": 0.96, "center": "96 %", "sub": "24 of 25 km"},
            {"weight": 3, "element": "hbars", "title": "Kilometres per day", "max": 12, "rows": [
                {"name": "Mon", "value": 6, "text": "6"}, {"name": "Wed", "value": 8, "text": "8"}, {"name": "Thu", "value": 3, "text": "3"}, {"name": "Sat", "value": 7, "text": "7"}]},
            {"weight": 2, "rows": [{"element": "number", "title": "Sleep", "value": "7:25"}, {"element": "number", "title": "Resting HR", "value": "49"}]}]},
        {"weight": 4, "columns": [
            {"weight": 3, "element": "trends", "rows": [
                {"name": "Energy", "value": "71", "trend": "up", "values": [62, 64, 63, 66, 68, 70, 71]},
                {"name": "Stress", "value": "22", "trend": "down", "values": [30, 28, 29, 26, 25, 23, 22]},
                {"name": "Easy pace", "value": "5:35", "trend": "flat", "values": [336, 334, 337, 335, 336, 334, 335]}]},
            {"weight": 2, "element": "text", "border": True, "title": "NEXT WEEK", "content": "Same volume, plus a tempo run on Tuesday."}]}]})

add("60_dont_know", "How much did I drink today?", "Honest answer when the data is missing",
    frame=BIKE("18:10", 30),
    header={"label": "I DON'T KNOW", "title": "Your watch does not track what you drink"},
    content={"columns": [
        {"weight": 1, "element": "text", "inverted": True, "size": "huge", "bold": True, "centered": True, "content": "?"},
        {"weight": 4, "element": "list", "points": [
            {"sign": "check", "text": "What I can see: 3 h on the bike at 19°"},
            {"sign": "open", "text": "Tell me and I will remember it"},
            {"sign": "open", "text": "After a day like this: more than usual"}]}],
        "divider": False})

pace = [262, 264, 266, 270, 272, 273, 274, 274, 275, 275, 276, 276, 277, 277, 278, 279, 284, 288, 291, 293, 288]
add("61_race_by_kilometre", "Where did I lose time in the half marathon?", "21 bars with two brackets: start and fade",
    frame=R("15:30", "Sunday, 18 October", "13°, sunny, dry", "Half marathon done", "Tomorrow: off", "Week 42 km", 31),
    header={"label": "KILOMETRE BY KILOMETRE", "right": "tall bar = slower", "title": "Out too fast, paid the price from km 17"},
    content={"element": "bars", "values": pace, "x": [str(i + 1) for i in range(21)], "x_show": [0, 4, 9, 14, 20],
            "y": {"min": 255, "max": 298, "marks": [260, 280], "format": "m:ss"},
            "annotate": [{"type": "range", "from": 0, "to": 2, "text": "too fast"}, {"type": "range", "from": 16, "to": 20, "text": "fade"}]},
    sentence="The first three kilometres were 12 seconds faster than your average of 4:36.")

add("62_forecast", "What could I run over 10 km right now?", "Forecast as a number with a range on a scale",
    frame=RUN("19:55"),
    header={"label": "FORECAST 10 KM", "title": "About 43:30 would be possible today"},
    content={"columns": [
        {"weight": 1, "element": "number", "title": "likely", "value": "43:30"},
        {"weight": 3, "element": "scale", "format": "m:ss",
         "segments": [{"name": "best case", "from": 2550, "to": 2590, "pattern": "light"}, {"name": "likely", "from": 2590, "to": 2640, "pattern": "black"},
                      {"name": "bad day", "from": 2640, "to": 2700, "pattern": "light"}],
         "pointer": [{"value": 2652, "text": "personal best 44:12"}]}]},
    sentence="Based on your half marathon and the tempo runs of the last six weeks.")

add("63_noticed_sitting", "(the device speaks up on its own)", "Unprompted hint with a short reason",
    frame=R("15:05", "Wednesday, 18 November", "8°, overcast, dry", "Day off today", "Next run tomorrow 16:00", "Week 10 / 25 km", 58),
    header={"label": "NOTICED", "title": "You have been sitting for three hours"},
    content={"columns": [
        {"weight": 3, "element": "bars", "title": "Steps per hour", "values": [1200, 800, 950, 60, 40, 30], "x": ["9:00", "10", "11", "12", "13", "14"],
         "highlight": [3, 4, 5], "y": {"min": 0, "max": 1300, "marks": [0, 1000]}},
        {"weight": 1, "element": "number", "value": "5", "unit": "min", "title": "all it takes", "sub": "once around the block"}]},
    sentence="Getting up briefly gets your circulation going again.")


def main():
    out = os.path.join(HERE, "specs")
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f[:2].isdigit() and int(f[:2]) >= 20:
            os.remove(os.path.join(out, f))
    for name, spec in SPECS:
        json.dump(spec, open(os.path.join(out, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(SPECS)} specs written to specs/")


if __name__ == "__main__":
    main()
