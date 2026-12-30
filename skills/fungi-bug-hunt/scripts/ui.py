#!/usr/bin/env python3
"""Read a Simulator accessibility dump (AXe `describe-ui` JSON, or any JSON tree with an id, a label and a frame).
   python3 -I ui.py <dump.json> <id-prefix>
Prints one line per element whose identifier starts with the prefix: id<TAB>centre-x<TAB>centre-y<TAB>w<TAB>h<TAB>label
(points, the unit taps use). Nothing printed = not on screen."""
import json, sys

def walk(n):
    if isinstance(n, dict):
        yield n
        for v in n.values():
            yield from walk(v)
    elif isinstance(n, list):
        for v in n:
            yield from walk(v)

def frame(e):
    f = e.get("frame") or e.get("AXFrame") or {}
    if isinstance(f, str):   # "{{x, y}, {w, h}}"
        nums = [float(t) for t in f.replace("{", " ").replace("}", " ").replace(",", " ").split()]
        return nums if len(nums) == 4 else None
    if all(k in f for k in ("x", "y", "width", "height")):
        return [f["x"], f["y"], f["width"], f["height"]]
    return None

dump, prefix = sys.argv[1], sys.argv[2]
for e in walk(json.load(open(dump))):
    i = e.get("AXUniqueId") or e.get("identifier") or e.get("AXIdentifier") or ""
    f = frame(e)
    if i.startswith(prefix) and f:
        x, y, w, h = f
        label = (e.get("AXLabel") or e.get("label") or "").replace("\t", " ")
        print(f"{i}\t{x + w / 2:.0f}\t{y + h / 2:.0f}\t{w:.0f}\t{h:.0f}\t{label}")
