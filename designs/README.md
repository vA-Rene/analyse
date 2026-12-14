# Designs: what the LLM could show on the display

63 example answers, each as a spec (`specs/*.json`) and as a drawn image in 800×480 black and
white (`png/*.png`). All at a glance: `overview.png`.

The spec is what the LLM would return. `render.py` draws it and decides nothing itself. A new
view needs no new code as long as it can be composed from the elements below.

```bash
python3 examples.py   # 01 to 19: numbers from the synthetic athletes (needs emulator/synth)
python3 ideas.py      # 20 to 63: further ideas, numbers made up
python3 render.py     # draw everything, build the overview, report problems
python3 render.py --measure specs/03_sleep_this_week.json   # size of every field
```

## The examples

| No. | Question or occasion | What it shows |
|---|---|---|
| 01 | My half marathon is tomorrow. Am I ready? | Line with a normal band, two key figures beside it |
| 02 | I feel worn out. Should I do my tempo run today? | Marked range in the line, a clear no |
| 03 | How was my sleep this week? | Bars with values and a threshold, two key figures |
| 04 | Why am I always so tired on Mondays? | Time bars: each night as a window, two nights highlighted |
| 05 | Am I increasing too fast right now? | Stacked bars by sport with a bracket over four weeks |
| 06 | What did the training camp on Mallorca achieve? | Comparison table, a highlighted recommendation beside it |
| 07 | How has my fitness developed this year? | Full screen: line over the year with three marked events |
| 08 | How is my weight doing? | Two lines (measurement and mean) with a target band |
| 09 | How was my day? | Day curve as an area, sessions and nap as markers |
| 10 | How was my race today? | Key figures and shares: the LLM notices that the zones are wrong |
| 11 | Do I ride hard too often? | Two 100 % bars compared |
| 12 | What is on this week? | Weekly plan from memory (plan made up) |
| 13 | Show me my swimming year. | Full screen: calendar grid with framed phases, key figures below |
| 14 | Done! What do I do now to recover well? | Result on the left, step-by-step list on the right |
| 15 | How did my resting heart rate change on holiday? | Line with a hatched gap: saying what is not known |
| 16 | Give me my monthly report for October. | Full screen with four fields: bars, line, table, text |
| 17 | What does running easy actually mean? | Explanation with scale, bracket and pointer |
| 18 | Have I become faster at the same heart rate? | Scatter plot with two groups and a key figure |
| 19 | Can I run again tomorrow? | Large short answer, reasons from notes and data |
| 20 | Good morning. What does my day look like? | Morning overview: two key figures and three items |
| 21 | How far am I this week? | Ring for progress, days as horizontal bars |
| 22 | How recovered am I today? | Gauge with three ranges and reasons |
| 23 | What did my day look like? | 24-hour dial with sleep, sitting and run |
| 24 | Show me today's run. | Route as a line with kilometre markers, fastest section thick |
| 25 | What is going on with my shin, and what do I do now? | Body figure with a marked spot, the plan beside it |
| 26 | How was my night? | Sleep stages as a step chart |
| 27 | Where do I stand overall? | Radar chart: now against three months ago |
| 28 | How consistent was I in October? | Month calendar with a sign per day |
| 29 | What were my longest runs this year? | Ranking as horizontal bars |
| 30 | What kind of session am I doing today? | Structure of the session: width is duration, height is intensity |
| 31 | Am I training more than I recover? | Seesaw: load against recovery |
| 32 | How much energy do I have left? | Large battery, the recommendation beside it |
| 33 | When should I run today? | Sun arc with a marked time window |
| 34 | How am I doing at the moment? | Five values with a small curve and direction |
| 35 | How much climbing was that at the training camp? | Metres climbed as mountains |
| 36 | How do I fuel during the half marathon? | Timeline with points above and below |
| 37 | Why is my energy so low today? | Waterfall: how a number comes about |
| 38 | How do I ride in this wind today? | Compass with wind direction and recommended heading |
| 39 | (button pressed) | State: the device is listening |
| 40 | (after the question) | State: showing what is happening right now |
| 41 | How was my run? | Clarifying question, answered with the buttons |
| 42 | (no Wi-Fi) | Error state: saying honestly what is still correct |
| 43 | Which split times do I need for 1:35? | Table to memorise |
| 44 | Should I do the long run today or tomorrow? | Two boxes side by side, the recommendation with a thick border |
| 45 | (the device speaks up on its own) | Full screen: a milestone celebrated big |
| 46 | How long until the race? | Countdown and preparation phases with a pointer |
| 47 | Will I make my 2,000 km this year? | Actual line against a dotted plan line |
| 48 | When will it stay dry today? | Hourly bars with a bracket over the window |
| 49 | What do I wear for my run? | Two temperatures and a checklist |
| 50 | Was I faster last year? | Three large numbers side by side |
| 51 | How evenly did I swim today? | 16 bars with an average line and a bracket over the fade |
| 52 | How was my heart rate during today's run? | Heart rate curve with a threshold and a circled peak |
| 53 | How well do I recover between intervals? | Five bars with values: a trend at a glance |
| 54 | How was my week? | Report as a list with check marks and one warning |
| 55 | How long will my shoes last? | Horizontal bars with a guideline (data from memory) |
| 56 | Good night. | Evening screen: two times and a look at tomorrow |
| 57 | How long have I kept going without a gap? | Small grid with a framed streak |
| 58 | What is VO2max, actually? | Explanation almost entirely in text, plus your own value |
| 59 | Sum up my week. | Full-screen collage of five different elements |
| 60 | How much did I drink today? | Honest answer when the data is missing |
| 61 | Where did I lose time in the half marathon? | 21 bars with two brackets: start and fade |
| 62 | What could I run over 10 km right now? | Forecast as a number with a range on a scale |
| 63 | (the device speaks up on its own) | Unprompted hint with a short reason |

## 300 further kit ideas

`KIT_IDEAS.md` lists 300 proposals for further elements. All of them are drawn once, with made-up
numbers: `kit_overview.png` shows all 300, `kit/overview_*.png` one sheet per group, `kit/png/`
the single screens and `kit/specs/` their specs.

```bash
python3 kit.py        # draw all 300, build the overviews
python3 kit.py g03    # only one module, with full-size contact sheets in kit/sheets/
```

The drawing code for these lives in `kit/g01.py` to `kit/g10.py`, not in `render.py`. It is a
first pass to look at, not reviewed element by element: some ideas are thin wrappers around an
existing element, a few wrap a `child` element (a nesting the specs above do not have), and the
setup screen shows a look-alike pattern, not a scannable QR code.

## Knowing the size in advance

With `--measure` the code returns width and height in pixels for every field of a spec, plus how
many characters per line and how many lines fit at font sizes 18, 24 and 32. The LLM can send
the layout first, get the sizes back and then choose content that fits, instead of guessing.

## Structure of a spec

```json
{
  "question": "How was my sleep this week?",
  "frame": {"time": "20:15", "date": "...", "today": "...", "week": "...", "energy": "..."},
  "header": {"label": "SLEEP, 7 NIGHTS", "title": "58 minutes short, every night"},
  "content": {"columns": [
    {"weight": 3, "element": "bars", "values": [4.4, 6.6], "x": ["Mon", "Tue"]},
    {"weight": 2, "rows": [{"element": "number", "value": "5:57"}, {"element": "number", "value": "19"}]}
  ]},
  "sentence": "For three weeks you have gone to bed later, but still get up just as early."
}
```

- **Frame:** top line and bottom line, both white with a dividing rule. The code fills it, not the LLM.
  With `"fullscreen": true` it is dropped and the LLM gets the whole area.
- **Layout:** `columns` and `rows` can be nested freely, `weight` sets the size.
- **Header and sentence:** a small label, a headline, at most two lines of text at the bottom. All optional.

## The kit

| Element | Purpose |
|---|---|
| `line` | one or more lines, optionally as an area, with gaps where values are missing |
| `bars` | bars, single or stacked, optionally with values above |
| `hbars` | horizontal bars with name and value, for example a ranking |
| `scatter` | scatter plot with groups (solid and hollow dots) |
| `timebars` | horizontal windows on a time axis, for example bedtimes |
| `stages` | step chart, for example sleep stages |
| `timeline` | timeline with labelled points |
| `blocks` | structure of a session: width is duration, height is intensity |
| `waterfall` | how a number comes about, step by step |
| `grid` | calendar grid, one column per week |
| `month` | month calendar with a sign per day |
| `scale` | band with segments, pointer and bracket, for example heart rate zones |
| `shares` | 100 % bars, one row per comparison |
| `ring` | progress as a ring |
| `gauge` | half circle with ranges and a pointer |
| `battery` | fill level as a battery |
| `clock` | 24-hour dial with arcs |
| `sunarc` | sun arc with a marked time window |
| `compass` | wind direction and heading |
| `radar` | radar chart with up to two series |
| `seesaw` | two quantities weighed against each other |
| `mountain` | a quantity as filled mountains |
| `route` | route as a line with markers |
| `body` | body figure with a marked spot |
| `trends` | several values with a small curve and direction |
| `number` | large key figure with title, unit and sub line |
| `text` | running text, optionally with a border or inverted, in four sizes |
| `list` | items with a sign: check mark, warning, circle, number |
| `table` | columns with alignment, highlighted rows |
| `week` | seven days side by side |
| `buttons` | choice via the buttons on the device |
| `wave` | level display for "I'm listening" |

Every field can get a border with `"box": true` or `"box": "thick"`.

Annotations in `line` and `bars` (field `annotate`). The LLM points at data, not at pixels:

| Type | Effect |
|---|---|
| `circle` | circle around a data point, with text |
| `arrow` | arrow at a data point, with text |
| `range` | bracket over several points, optionally hatched |
| `event` | vertical marker at a point, with text |
| `threshold` | dashed horizontal line at a value |
| `band` | filled band between two values, for example a normal range |

Areas come in seven patterns: `black`, `gray`, `light`, `hatched`, `dots`, `hlines`, `white`.
Font sizes are the four of the firmware: 18, 24, 32 and 56.

## What the code checks

`render.py` reports when a spec does not fit: text too long, field too small, key figure does not
fit, list or table too tall, labels overlap, sentence longer than two lines. In the real system
this message would go back to the LLM, which then corrects.

The check is not complete: it does not yet test values above bars against axis labels.

## What is real about the examples and what is not

- **Numbers in 01 to 19:** from the synthetic athletes in `emulator/synth`, computed for the given day.
- **Numbers in 20 to 63:** made up. Those are only about form.
- **Data Garmin does not deliver:** hourly weather and wind (48, 33, 38), shoes (55), notes (25) would come from Open-Meteo or the memory.
- **Layout, headlines, sentences:** written by hand, not generated by an LLM.
- **Bottom line and weather line:** placeholders, only "Energy" and the weekly total are computed.
- **Weekly plan (12) and shin note (19):** made up. Both would come from the memory, which does not exist yet.
- **Values in the spec:** written out here. In the real system the LLM should refer to the result
  of a tool instead of typing numbers.
- **Font:** Noto Sans as in the firmware, but drawn from the TTF file, not from the firmware
  bitmaps. Text looks slightly different on the device. The weather icon is missing.
