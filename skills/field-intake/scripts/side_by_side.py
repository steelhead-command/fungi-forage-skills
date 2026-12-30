#!/usr/bin/env python3
"""side_by_side.py (field-intake, W1070): his photo | game before | game after, one sheet.

  python3 -I side_by_side.py --out SHEET.jpg --title "..." [--note "..."] [--height 1000] \\
        "his video frame=frame.jpg" "game today=still.png@0,480,1206,2370" ["game after=after.png@0,480,1206,2370"]

Each panel is "label=path", with an optional crop "@x0,y0,x1,y1" in that picture's own dots (the game's still box
is 0,480,1206,2370: the screen without the clock and the buttons). Panels are drawn at one height, in the order given.
The note is printed under the panels; use it for the line Luke must read, such as "These pictures changed no game file."
Needs only PIL (runs as python3 -I). Reads the pictures, writes only SHEET.jpg.
"""
import os, sys

from PIL import Image, ImageDraw, ImageFont


def font(size):
    for p in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main(argv):
    opt, panels, i = {}, [], 0
    while i < len(argv):
        if argv[i] in ("--out", "--title", "--note", "--height"):
            opt[argv[i]] = argv[i + 1]
            i += 2
        else:
            panels.append(argv[i])
            i += 1
    if "--out" not in opt or len(panels) < 2:
        print(__doc__)
        return 2
    H, pad = int(opt.get("--height", 1000)), 14
    ims = []
    for p in panels:
        label, _, rest = p.partition("=")
        path, _, box = rest.partition("@")
        im = Image.open(path).convert("RGB")
        if box:
            im = im.crop(tuple(int(v) for v in box.split(",")))
        ims.append((label, im.resize((max(1, round(im.width * H / im.height)), H), Image.LANCZOS)))
    W = sum(im.width for _, im in ims) + pad * (len(ims) + 1)
    top = 58 if opt.get("--title") else pad
    sheet = Image.new("RGB", (W, top + H + 46 + (44 if opt.get("--note") else 0) + pad), (250, 250, 248))
    d = ImageDraw.Draw(sheet)
    if opt.get("--title"):
        d.text((pad, 14), opt["--title"], fill=(17, 17, 17), font=font(30))
    x = pad
    for label, im in ims:
        sheet.paste(im, (x, top))
        d.text((x, top + H + 8), label, fill=(17, 17, 17), font=font(26))
        x += im.width + pad
    if opt.get("--note"):
        d.text((pad, top + H + 50), opt["--note"], fill=(20, 83, 45), font=font(24))
    os.makedirs(os.path.dirname(os.path.abspath(opt["--out"])), exist_ok=True)
    sheet.save(opt["--out"], quality=90)
    print("wrote %s (%d x %d, %d panels)" % (opt["--out"], sheet.width, sheet.height, len(ims)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
