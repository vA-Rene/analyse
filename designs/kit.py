#!/usr/bin/env python3
"""Draws the 300 kit ideas from KIT_IDEAS.md.

Each module kit/gNN.py holds the drawing code for its ideas (ELEMENTS) and one example
spec per idea (SPECS, a list of (number, name, spec)). The numbers in these specs are made up.

  python3 kit.py        all modules -> kit/specs, kit/png, kit_overview.png, kit/overview_*.png
  python3 kit.py g03    only this module, plus full-size contact sheets in kit/sheets/
"""
import glob
import importlib
import json
import os
import sys
import traceback

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "kit")
sys.path[:0] = [HERE, KIT]
import render  # noqa: E402

GROUPS = [(1, 28, "time_series"), (29, 50, "comparisons"), (51, 68, "distributions"), (69, 90, "calendars"), (91, 112, "single_values"),
          (113, 130, "sleep"), (131, 158, "activities"), (159, 170, "routes"), (171, 188, "body"), (189, 210, "plan"),
          (211, 228, "weather"), (229, 250, "text"), (251, 268, "device_states"), (269, 284, "motivation"), (285, 300, "annotations")]


def caption(name, spec):
    return f"{name[:3]}  {name[4:]}: “{spec.get('question', '')}”"


def main():
    only = sys.argv[1:]
    names = only or sorted(os.path.basename(p)[:-3] for p in glob.glob(os.path.join(KIT, "g[0-9][0-9].py")))
    specs, problems = [], 0
    for n in names:
        try:
            m = importlib.import_module(n)
            render.ELEMENTS.update(m.ELEMENTS)
            specs += [(num, name, spec, n) for num, name, spec in m.SPECS]
        except Exception:
            problems += 1
            print(f"{n}: module failed to load")
            traceback.print_exc()
    specs.sort(key=lambda s: s[0])
    for d in ("specs", "png", "sheets"):
        os.makedirs(os.path.join(KIT, d), exist_ok=True)
    if not only:
        for d in ("specs", "png"):
            for f in glob.glob(os.path.join(KIT, d, "*")):
                os.remove(f)
    items = []
    for num, name, spec, mod in specs:
        full = f"{num:03d}_{name}"
        json.dump(spec, open(os.path.join(KIT, "specs", full + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        try:
            img, warn = render.render(spec)
        except Exception as e:
            problems += 1
            print(f"{full}: FAILED {type(e).__name__}: {e}")
            continue
        img.save(os.path.join(KIT, "png", full + ".png"))
        items.append((full, spec, img))
        for w in warn:
            problems += 1
            print(f"{full}: {w}")
    if only:
        for n in only:
            mine = [it for it, s in zip(items, [s for s in specs if any(s[0] == int(i[0][:3]) for i in items)]) if s[3] == n]
            for k in range(0, len(mine), 6):
                sheet = Image.new("L", (1612, 1456), 255)
                for i, (_, _, img) in enumerate(mine[k:k + 6]):
                    sheet.paste(img.convert("L"), (4 + (i % 2) * 804, 4 + (i // 2) * 484))
                sheet.save(os.path.join(KIT, "sheets", f"{n}_{k // 6 + 1}.png"))
    else:
        render.overview(items, os.path.join(HERE, "kit_overview.png"), cols=6, caption=caption)
        for a, b, g in GROUPS:
            part = [it for it in items if a <= int(it[0][:3]) <= b]
            if part:
                render.overview(part, os.path.join(KIT, f"overview_{a:03d}_{g}.png"), cols=4, caption=caption)
    missing = sorted(set(range(1, 301)) - {s[0] for s in specs}) if not only else []
    print(f"{len(items)} of {len(specs)} kit ideas drawn, {problems} problems" + (f", {len(missing)} numbers missing" if missing else ""))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
