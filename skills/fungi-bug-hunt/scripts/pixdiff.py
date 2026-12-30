#!/usr/bin/env python3
"""Simple pixel diff: share of pixels whose colour moved more than TOL levels (0-255) in any channel.
   python3 -I pixdiff.py <baseline.png> <new.png> <diff-out.png> [threshold % = 2.0 [p]] [TOL = 32 [p]]
Prints one line: SAME <pct>% | CHANGED <pct>% (box x0,y0-x1,y1) | SIZE <a> vs <b>. Exit 0 same, 1 changed or size.
The diff image is the new screenshot dimmed, with changed pixels in red. Needs Pillow (installed on this Mac)."""
import sys
from PIL import Image, ImageChops

base, new, out = sys.argv[1:4]
thr = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
tol = int(sys.argv[5]) if len(sys.argv) > 5 else 32
a, b = Image.open(base).convert("RGB"), Image.open(new).convert("RGB")
if a.size != b.size:
    print(f"SIZE {a.size} vs {b.size}")
    sys.exit(1)
d = ImageChops.difference(a, b)
r, g, bl = d.split()
mask = ImageChops.lighter(ImageChops.lighter(r, g), bl).point(lambda v: 255 if v > tol else 0)
changed = mask.histogram()[255]
pct = 100.0 * changed / (a.size[0] * a.size[1])
Image.composite(Image.new("RGB", b.size, (255, 0, 0)), b.point(lambda v: v // 3), mask).save(out)
box = mask.getbbox()
if pct > thr:
    print(f"CHANGED {pct:.2f}% (box {box[0]},{box[1]}-{box[2]},{box[3]})")
    sys.exit(1)
print(f"SAME {pct:.2f}%")
