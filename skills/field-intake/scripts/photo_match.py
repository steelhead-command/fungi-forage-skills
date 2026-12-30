#!/usr/bin/env python3
"""photo_match.py (field-intake, W1070): named patches in Luke's photo against the same-named patches in a game still.

  python3 -I photo_match.py PATCHES.json --out DIR                 step 1: draws DIR/patch-sheet.jpg and stops (exit 3)
  python3 -I photo_match.py PATCHES.json --out DIR --looked CODE   step 2: after someone has LOOKED at the sheet: measures
  python3 -I photo_match.py --selftest [--keep DIR]                made-up pairs with known answers

Why two steps: boxes placed by hand miss (the first try on IMG_2217 hit a seedling and the log's cut end). Step 1
prints a CODE made from the pictures and the boxes. Step 2 refuses any other code, so moved boxes must be looked at again.

PATCHES.json (paths are relative to the file's own folder):
  {"name": "...", "pictures": [
     {"id": "A", "role": "photo", "label": "...", "path": "frame.jpg", "patches": {"moss_on_log": [[x,y],[x,y],[x,y],[x,y]], ...}},
     {"id": "G", "role": "game",  "label": "...", "path": "still.png", "patches": {...same names...}}]}
  A patch is a ring of corner points, or a box [x0, y0, x1, y1]. Every game picture is measured against every photo.

What it prints for each patch (of the patch's average colour):
  lightness   L* (0 to 100). A phone photo and a game still do not share an exposure, so lightness alone proves little.
  saturation  0 to 1, and hue in degrees (0 red, 60 yellow, 120 green): these cancel exposure and are the sturdier numbers.
  colour distance   between the two average colours in Lab (CIE76); "colour only" leaves lightness out.
And for each picture, ratios inside that one picture (these cancel the camera too):
  moss against litter brightness; crease ratio (crease strip / floor further out); green share of each patch.
Exit: 0 every patch MATCHED, 1 something NOT MATCHED, 2 cannot run, 3 sheet drawn, now look.
Needs only PIL (runs as python3 -I). Reads the pictures, writes only into DIR.
"""
import colorsys, hashlib, json, os, random, sys, tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat

# pass marks, all [p] (PLAN-field-intake-1219 part 4, checks 2 to 4)
DIST, SAT, HUE, RATIO = 10.0, 0.05, 10.0, 0.10
# a dot counts as moss-green when its hue is 50 to 170 degrees and its saturation is 0.15 or more [p]
GREEN_HUE, GREEN_SAT = (50, 170), 0.15
ORDER = ["moss_on_log", "moss_beside", "litter", "wood", "crease", "floor_out"]
COLOURS = [(255, 235, 59), (0, 229, 255), (255, 138, 101), (240, 98, 255), (255, 255, 255), (129, 255, 121)]
LIN = [(v / 255 / 12.92) if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in range(256)]


def font(size):
    for p in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            pass
    return ImageFont.load_default()


def ring(p):
    if len(p) == 4 and not isinstance(p[0], (list, tuple)):
        x0, y0, x1, y1 = p
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return [tuple(q) for q in p]


def lab(rgb):
    r, g, b = (((c / 255) / 12.92) if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb)
    x, y, z = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, 0.2126 * r + 0.7152 * g + 0.0722 * b, \
              (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def measure(im, hsv_green, points):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).polygon(ring(points), fill=255)
    n = ImageStat.Stat(mask).sum[0] / 255
    if n < 16:
        raise ValueError("a patch covers under 16 dots")
    mean = ImageStat.Stat(im, mask).mean
    hist = im.histogram(mask)
    lin = [sum(hist[c * 256 + v] * LIN[v] for v in range(256)) / n for c in range(3)]
    L, a, b = lab(mean)
    h, s, _ = colorsys.rgb_to_hsv(*(c / 255 for c in mean))
    return {"dots": int(n), "rgb": [round(c, 1) for c in mean], "L": L, "a": a, "b": b, "sat": s, "hue": h * 360,
            "Y": 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2],
            "green_share": ImageStat.Stat(hsv_green, mask).mean[0] / 255}


def green_map(im):
    h, s, _ = im.convert("HSV").split()
    lo, hi, smin = GREEN_HUE[0] * 255 / 360, GREEN_HUE[1] * 255 / 360, GREEN_SAT * 255
    return ImageChops.multiply(h.point(lambda v: 255 if lo <= v <= hi else 0), s.point(lambda v: 255 if v >= smin else 0))


def load(spec, base):
    out = []
    for p in spec["pictures"]:
        path = p["path"] if os.path.isabs(p["path"]) else os.path.normpath(os.path.join(base, p["path"]))
        out.append(dict(p, path=path, im=Image.open(path).convert("RGB")))
    return out


def code_of(pics):
    h = hashlib.sha256()
    for p in pics:
        h.update(open(p["path"], "rb").read())
        h.update(json.dumps([p["id"], p["role"], sorted((k, [list(q) for q in ring(v)]) for k, v in p["patches"].items())]).encode())
    return h.hexdigest()[:12]


def names(pics):
    seen = [k for p in pics for k in p["patches"]]
    return [k for k in ORDER if k in seen] + sorted(set(seen) - set(ORDER))


def draw_sheet(pics, title, path, code):
    """Every picture with its patches outlined, and each patch cut out large underneath, so a miss is plain to see."""
    H, cw, ch, pad = 900, 190, 150, 10
    ks = names(pics)
    cols = []
    for p in pics:
        im, sc = p["im"], H / p["im"].height
        big = im.resize((int(im.width * sc), H), Image.LANCZOS)
        d = ImageDraw.Draw(big)
        for i, k in enumerate(ks):
            if k in p["patches"]:
                pts = [(x * sc, y * sc) for x, y in ring(p["patches"][k])]
                d.line(pts + [pts[0]], fill=(0, 0, 0), width=5)
                d.line(pts + [pts[0]], fill=COLOURS[i % 6], width=2)
                d.text((min(x for x, _ in pts), min(y for _, y in pts) - 22), str(i + 1), fill=COLOURS[i % 6], font=font(20),
                       stroke_width=2, stroke_fill=(0, 0, 0))
        per_row = max(2, big.width // (cw + pad))
        rows = -(-len(ks) // per_row)
        col = Image.new("RGB", (max(big.width, per_row * (cw + pad)), 44 + H + rows * (ch + 30 + pad) + pad), (24, 24, 24))
        dc = ImageDraw.Draw(col)
        dc.text((0, 4), "%s (%s): %s" % (p["id"], p["role"], p.get("label", ""))[:int(col.width / 8.2)], fill=(255, 255, 255), font=font(17))
        dc.text((0, 24), os.path.basename(p["path"]), fill=(170, 170, 170), font=font(14))
        col.paste(big, (0, 44))
        for i, k in enumerate(ks):
            x, y = (i % per_row) * (cw + pad), 44 + H + pad + (i // per_row) * (ch + 30 + pad)
            if k not in p["patches"]:
                dc.text((x, y + 20), "%d %s: not in view" % (i + 1, k), fill=(255, 120, 120), font=font(14))
                continue
            pts = ring(p["patches"][k])
            x0, y0, x1, y1 = min(q[0] for q in pts), min(q[1] for q in pts), max(q[0] for q in pts), max(q[1] for q in pts)
            m = max(8, int(0.25 * max(x1 - x0, y1 - y0)))
            box = (max(0, x0 - m), max(0, y0 - m), min(im.width, x1 + m), min(im.height, y1 + m))
            crop = im.crop(box)
            s2 = min(cw / crop.width, ch / crop.height)
            crop = crop.resize((max(1, int(crop.width * s2)), max(1, int(crop.height * s2))), Image.LANCZOS)
            dcrop = ImageDraw.Draw(crop)
            pp = [((px - box[0]) * s2, (py - box[1]) * s2) for px, py in pts]
            dcrop.line(pp + [pp[0]], fill=COLOURS[i % 6], width=2)
            col.paste(crop, (x, y))
            dc.text((x, y + ch + 4), "%d %s" % (i + 1, k), fill=COLOURS[i % 6], font=font(15))
        cols.append(col)
    W = sum(c.width for c in cols) + pad * (len(cols) + 1)
    sheet = Image.new("RGB", (W, max(c.height for c in cols) + 46 + pad), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 8), "PATCH SHEET (look before measuring)   %s   code %s" % (title, code), fill=(255, 255, 255), font=font(22))
    x = pad
    for c in cols:
        sheet.paste(c, (x, 46))
        x += c.width + pad
    sheet.save(path, quality=88)


def hue_gap(a, b):
    return (a - b + 180) % 360 - 180


def compare(pics):
    """Returns the per-picture numbers and one comparison a (game, photo) pair."""
    for p in pics:
        g = green_map(p["im"])
        p["m"] = {k: measure(p["im"], g, v) for k, v in p["patches"].items()}
        m = p["m"]
        p["ratios"] = {
            "moss_against_litter": m["moss_beside"]["Y"] / m["litter"]["Y"] if "moss_beside" in m and "litter" in m else None,
            "crease_ratio": m["crease"]["Y"] / m["floor_out"]["Y"] if "crease" in m and "floor_out" in m else None}
    pairs = []
    for g in [p for p in pics if p["role"] == "game"]:
        for ph in [p for p in pics if p["role"] == "photo"]:
            rows = []
            for k in names(pics):
                if k not in g["m"] or k not in ph["m"]:
                    continue
                a, b = g["m"][k], ph["m"][k]
                dist = ((a["L"] - b["L"]) ** 2 + (a["a"] - b["a"]) ** 2 + (a["b"] - b["b"]) ** 2) ** 0.5
                dab = ((a["a"] - b["a"]) ** 2 + (a["b"] - b["b"]) ** 2) ** 0.5
                dl, ds, dh = a["L"] - b["L"], a["sat"] - b["sat"], hue_gap(a["hue"], b["hue"])
                why = [w for w, bad in (("colour distance", dist > DIST), ("saturation", abs(ds) > SAT), ("hue", abs(dh) > HUE)) if bad]
                rows.append({"patch": k, "distance": dist, "colour_only": dab, "lightness_gap": dl, "saturation_gap": ds,
                             "saturation_ratio": a["sat"] / b["sat"] if b["sat"] else None, "hue_gap": dh,
                             "matched": not why, "why": why})
            rg, rp = g["ratios"], ph["ratios"]
            gap = (rg["moss_against_litter"] - rp["moss_against_litter"]) if rg["moss_against_litter"] and rp["moss_against_litter"] else None
            pairs.append({"game": g["id"], "photo": ph["id"], "rows": rows, "moss_litter_gap": gap,
                          "moss_litter_matched": gap is not None and abs(gap) <= RATIO})
    return pairs


def report(pics, pairs):
    out = []
    by = {p["id"]: p for p in pics}
    for pr in pairs:
        g, ph = by[pr["game"]], by[pr["photo"]]
        out.append("%s = %s   against   %s = %s" % (g["id"], g.get("label", ""), ph["id"], ph.get("label", "")))
        out.append("  %-12s %-21s %-21s %9s %7s %8s %8s  %s" % ("patch", "game L / sat / hue", "photo L / sat / hue",
                                                           "distance", "colour", "sat gap", "hue gap", "verdict"))
        for r in pr["rows"]:
            a, b = g["m"][r["patch"]], ph["m"][r["patch"]]
            out.append("  %-12s %-21s %-21s %9.1f %7.1f %+8.2f %+8.0f  %s" % (
                r["patch"], "%.0f / %.2f / %.0f" % (a["L"], a["sat"], a["hue"]), "%.0f / %.2f / %.0f" % (b["L"], b["sat"], b["hue"]),
                r["distance"], r["colour_only"], r["saturation_gap"], r["hue_gap"],
                "MATCHED" if r["matched"] else "NOT MATCHED (" + ", ".join(r["why"]) + ")"))
        f = lambda v: "n/a" if v is None else "%.2f" % v
        out.append("  moss against litter brightness: game %s, photo %s, gap %s (allowed %.2f): %s" % (
            f(g["ratios"]["moss_against_litter"]), f(ph["ratios"]["moss_against_litter"]),
            "n/a" if pr["moss_litter_gap"] is None else "%+.2f" % pr["moss_litter_gap"], RATIO,
            "MATCHED" if pr["moss_litter_matched"] else "NOT MATCHED"))
        out.append("  crease ratio (crease strip / floor further out; under 1 = a dark meeting line): game %s, photo %s "
                   "(reported only: its pass mark belongs to ground-shadows)" % (f(g["ratios"]["crease_ratio"]), f(ph["ratios"]["crease_ratio"])))
        out.append("  green share, game | photo: " + "; ".join("%s %.0f %% | %.0f %%" % (
            r["patch"], 100 * g["m"][r["patch"]]["green_share"], 100 * ph["m"][r["patch"]]["green_share"]) for r in pr["rows"]))
        n = sum(1 for r in pr["rows"] if not r["matched"])
        out.append("  -> %s: %d of %d patches NOT MATCHED%s" % ("NOT MATCHED" if n or not pr["moss_litter_matched"] else "MATCHED",
                   n, len(pr["rows"]), "" if pr["moss_litter_matched"] else "; moss against litter NOT MATCHED"))
        out.append("")
    out.append("pass marks [p]: colour distance %.0f or less, saturation within %.2f, hue within %.0f degrees, "
               "moss against litter within %.2f" % (DIST, SAT, HUE, RATIO))
    return "\n".join(out)


def run(spec_path, out, looked):
    spec = json.load(open(spec_path))
    pics = load(spec, os.path.dirname(os.path.abspath(spec_path)))
    if not any(p["role"] == "game" for p in pics) or not any(p["role"] == "photo" for p in pics):
        print("CANNOT RUN: PATCHES.json needs at least one picture with role photo and one with role game")
        return 2
    os.makedirs(out, exist_ok=True)
    code = code_of(pics)
    sheet = os.path.join(out, "patch-sheet.jpg")
    draw_sheet(pics, spec.get("name", ""), sheet, code)  # always before any number
    print("patch sheet: %s" % sheet)
    if looked != code:
        if looked:
            print("REFUSED: the code given (%s) is not this sheet's code. The pictures or the boxes changed: look again." % looked)
        print("Now LOOK at the sheet: is every box on what its name says (no seedling, no cut end, no sky)?")
        print("Then run again with:  --looked %s" % code)
        return 2 if looked else 3
    pairs = compare(pics)
    text = report(pics, pairs)
    print(text)
    keep = lambda m: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()}
    json.dump({"name": spec.get("name", ""), "code": code,
               "pass_marks_p": {"colour_distance": DIST, "saturation": SAT, "hue_degrees": HUE, "moss_against_litter": RATIO},
               "pictures": [{"id": p["id"], "role": p["role"], "label": p.get("label", ""), "file": os.path.basename(p["path"]),
                             "patches": {k: keep(v) for k, v in p["m"].items()}, "ratios": keep(p["ratios"])} for p in pics],
               "pairs": [dict(pr, rows=[keep(r) for r in pr["rows"]]) for pr in pairs]},
              open(os.path.join(out, "match.json"), "w"), indent=1)
    open(os.path.join(out, "match.txt"), "w").write(text + "\n")
    ok = all(r["matched"] for pr in pairs for r in pr["rows"]) and all(pr["moss_litter_matched"] for pr in pairs)
    return 0 if ok else 1


# ---------------------------------------------------------------- self-test
def _made_up(folder):
    """A made-up 'photo' with two textured halves, and a copy with each half's lightness lowered by 10 L* steps
    and its saturation halved. Both saved as PNG and read back, as real pictures are."""
    rnd = random.Random(1070)
    W, Hh = 240, 160
    base = Image.new("RGB", (W, Hh))
    px = base.load()
    for y in range(Hh):
        for x in range(W):
            n = rnd.randint(-22, 22)
            if x < W // 2:   # mossy green: G > R > B at every dot
                g = 150 + n
                px[x, y] = (int(g * 0.72), g, int(g * 0.38))
            else:            # litter brown: R > G > B at every dot
                r = 140 + n
                px[x, y] = (r, int(r * 0.78), int(r * 0.55))
    boxes = {"moss_beside": [20, 20, 100, 140], "litter": [140, 20, 220, 140]}

    def mean(im, box):
        return ImageStat.Stat(im.crop(tuple(box))).mean

    # halve the saturation: move every channel half-way to the dot's largest channel (the largest stays)
    half = Image.new("RGB", (W, Hh))
    hp = half.load()
    for y in range(Hh):
        for x in range(W):
            c = px[x, y]
            m = max(c)
            hp[x, y] = tuple(int(round(m - (m - v) / 2)) for v in c)
    copy = Image.new("RGB", (W, Hh))
    cp = copy.load()
    for name, box in boxes.items():
        want = lab(mean(base, box))[0] - 10.0
        lo, hi = 0.0, 1.0
        for _ in range(40):  # the one scale that lowers this half's average lightness by exactly 10 steps
            k = (lo + hi) / 2
            if lab([v * k for v in mean(half, box)])[0] > want:
                hi = k
            else:
                lo = k
        x0, x1 = (0, W // 2) if name == "moss_beside" else (W // 2, W)
        for y in range(Hh):
            for x in range(x0, x1):
                cp[x, y] = tuple(int(round(v * k)) for v in hp[x, y])
    base.save(os.path.join(folder, "made-up-photo.png"))
    copy.save(os.path.join(folder, "made-up-darker-half-saturation.png"))
    for nm, other in (("self", "made-up-photo.png"), ("darker", "made-up-darker-half-saturation.png")):
        json.dump({"name": "self-test: " + nm, "pictures": [
            {"id": "P", "role": "photo", "label": "made-up picture", "path": "made-up-photo.png", "patches": boxes},
            {"id": "G", "role": "game", "label": "the same picture" if nm == "self" else "copy: 10 L* darker, saturation halved",
             "path": other, "patches": boxes}]}, open(os.path.join(folder, nm + ".json"), "w"), indent=1)


def selftest(keep):
    folder = keep or tempfile.mkdtemp(prefix="photo-match-selftest-")
    os.makedirs(folder, exist_ok=True)
    _made_up(folder)
    fails = []

    def quiet(spec, looked):
        saved, sys.stdout = sys.stdout, open(os.devnull, "w")
        try:
            return run(os.path.join(folder, spec), os.path.join(folder, "out-" + spec[:-5]), looked)
        finally:
            sys.stdout.close()
            sys.stdout = saved

    def numbers(spec):
        pics = load(json.load(open(os.path.join(folder, spec))), folder)
        return code_of(pics), compare(pics)

    # the colour maths against published values (so the test below does not only check the tool against itself)
    for rgb, want in (((255, 255, 255), (100.0, 0.0, 0.0)), ((119, 119, 119), (50.03, 0.0, 0.0)), ((255, 0, 0), (53.24, 80.09, 67.20)),
                      ((0, 128, 0), (46.23, -51.70, 49.90))):
        got = lab(rgb)
        ok = all(abs(g - w) <= 0.15 for g, w in zip(got, want))
        print("%s  Lab of %s reads %.2f, %.2f, %.2f (published %.2f, %.2f, %.2f)" % (("ok  " if ok else "FAIL", rgb) + tuple(got) + want))
        fails += [] if ok else ["Lab %s" % (rgb,)]
    # 0. the sheet comes first, and no number without the look
    code, _ = numbers("self.json")
    rc = quiet("self.json", None)
    sheet = os.path.isfile(os.path.join(folder, "out-self", "patch-sheet.jpg"))
    no_numbers = not os.path.exists(os.path.join(folder, "out-self", "match.json"))
    ok = rc == 3 and sheet and no_numbers
    print("%s  step 1 draws the patch sheet and gives no numbers (exit %d, sheet %s, numbers %s)" % (
        "ok  " if ok else "FAIL", rc, "written" if sheet else "missing", "none" if no_numbers else "WRITTEN"))
    fails += [] if ok else ["sheet first"]
    rc = quiet("self.json", "000000000000")
    ok = rc == 2 and not os.path.exists(os.path.join(folder, "out-self", "match.json"))
    print("%s  a wrong code is refused (exit %d)" % ("ok  " if ok else "FAIL", rc))
    fails += [] if ok else ["wrong code"]
    # 1. a picture against itself
    rc = quiet("self.json", code)
    _, pairs = numbers("self.json")
    for r in pairs[0]["rows"]:
        ok = abs(r["distance"]) <= 0.5 and r["matched"]
        print("%s  a picture against itself, %s: colour distance %.2f (wanted 0, within 0.5) -> %s" % (
            "ok  " if ok else "FAIL", r["patch"], r["distance"], "MATCHED" if r["matched"] else "NOT MATCHED"))
        fails += [] if ok else ["self " + r["patch"]]
    ok = rc == 0
    print("%s  ... and the run says MATCHED (exit %d)" % ("ok  " if ok else "FAIL", rc))
    fails += [] if ok else ["self exit"]
    # 2. the copy with known changes
    code, pairs = numbers("darker.json")
    rc = quiet("darker.json", code)
    for r in pairs[0]["rows"]:
        step, ratio = -r["lightness_gap"], r["saturation_ratio"]
        ok1, ok2 = abs(step - 10) <= 0.5, abs(ratio - 0.5) <= 0.025
        print("%s  darkened copy, %s: lightness down %.2f steps (wanted 10, within 5 %% = 9.50 to 10.50)" % ("ok  " if ok1 else "FAIL", r["patch"], step))
        print("%s  darkened copy, %s: saturation x %.3f (wanted x 0.5, within 5 %% = 0.475 to 0.525)" % ("ok  " if ok2 else "FAIL", r["patch"], ratio))
        ok3 = not r["matched"]
        print("%s  darkened copy, %s: reads NOT MATCHED (colour distance %.1f)" % ("ok  " if ok3 else "FAIL", r["patch"], r["distance"]))
        fails += [] if ok1 and ok2 and ok3 else ["darker " + r["patch"]]
    ok = rc == 1
    print("%s  ... and the run says NOT MATCHED (exit %d)" % ("ok  " if ok else "FAIL", rc))
    fails += [] if ok else ["darker exit"]
    if not keep:
        for root, dirs, files in os.walk(folder, topdown=False):
            for f in files:
                os.remove(os.path.join(root, f))
            os.rmdir(root)
    print("SELFTEST %s%s" % ("PASS" if not fails else "FAIL: " + ", ".join(fails), "   (files kept in %s)" % folder if keep else ""))
    return 1 if fails else 0


def main(argv):
    opt = lambda k: argv[argv.index(k) + 1] if k in argv and argv.index(k) + 1 < len(argv) else None
    if "--selftest" in argv:
        return selftest(opt("--keep"))
    if not argv or argv[0].startswith("--") or not opt("--out"):
        print(__doc__)
        return 2
    try:
        return run(argv[0], opt("--out"), opt("--looked"))
    except (OSError, ValueError, KeyError) as e:
        print("CANNOT RUN: %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
