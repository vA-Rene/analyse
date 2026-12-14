"""Template module: shows the expected shape. Not one of the 300."""
import render as R
from _common import RUN


def el_demo(c, node, box):
    box = R.title(c, node, box)
    x0, y0, x1, y1 = box
    c.d.rectangle(box, outline=0)
    c.text((x0 + x1) / 2, (y0 + y1) / 2 - 12, node["text"], 24, True, anchor="m")


ELEMENTS = {"demo": el_demo}
SPECS = [(0, "demo", {"question": "Does the template work?", "frame": RUN("12:00"),
                     "header": {"label": "TEMPLATE", "title": "One element, one spec"},
                     "content": {"element": "demo", "title": "a field", "text": "hello"}, "sentence": "This is the sentence."})]
