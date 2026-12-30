#!/usr/bin/env python3
"""shadow_sheet.py - ground-shadows skill, job loop step 10: the sheet that goes to Luke.

One JPEG: today | soft | medium | strong at each view, the picture of where the shade is (after divided by
before), the standing views, the close views, the piece-proof stills, Luke's own reference frames, and the
numbers in plain words. It only reads stills and writes the sheet; it never opens a forest file.

Use:
  python3 shadow_sheet.py <stills folder> <out.jpg> --numbers <numbers.json from shade_apply.py numbers>
        [--title "..."] [--refs frames1.jpg frames2.jpg] [--game log=<screenshot> stump=<screenshot>]
        [--note "a line for the foot of the sheet" ...] [--main 250] [--ratio-json F]

Stills are found by name: <view>-<strength>.png with strength off | soft | medium | strong (shade_stills.py).
Views it knows, in this order: log, logclose, stump, stumpfoot, trunkfoot, stand1..stand9, mushroom; ids-*.png.
A view with no stills is left out.
"""
import argparse, glob, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

STRENGTHS = (("off", "TODAY"), ("soft", "SOFT"), ("medium", "MEDIUM"), ("strong", "STRONG"))
VIEW_TITLES = {
    "log": "The leaning log, as the game shows it (place 2, turn 3)",
    "logclose": "The leaning log, zoomed in from the same place",
    "stump": "The stump and the thin trunk, as the game shows it (place 1, turn 3)",
    "stumpfoot": "The stump's foot, zoomed in from the same place",
    "trunkfoot": "The thin trunk's foot, zoomed in from the same place",
    "mushroom": "The mushroom beside the leaning log, in the game's own close-up",
}
SHEET_W, PAD, BG, INK, SOFT_INK = 3600, 14, (250, 248, 244), (25, 25, 25), (95, 95, 95)
LUM = np.array([0.2126, 0.7152, 0.0722])


def font(size, bold=False):
    for p in (("/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf"),
              "/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
    return ImageFont.load_default()


def lin(a):
    c = a.astype(np.float64) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def ratio_picture(before, after):
    """Where the still got darker: the 'today' still washed pale, with red laid on by how much darker it is.
    Returns the picture and a few numbers."""
    b, a = np.asarray(before.convert("RGB")), np.asarray(after.convert("RGB"))
    lb, la = lin(b) @ LUM, lin(a) @ LUM
    r = (la + 0.002) / (lb + 0.002)
    differ = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(2) > 0
    darker = np.clip((1.0 - r) / 0.55, 0.0, 1.0)
    darker[~differ] = 0.0
    grey = (b @ LUM)[..., None] * 0.35 + 255 * 0.65
    out = grey * (1.0 - darker[..., None]) + np.array([200.0, 0.0, 0.0]) * darker[..., None]
    rep = dict(screen_dots=int(differ.size), dots_that_differ=int(differ.sum()), share_that_differs=round(float(differ.mean()), 5),
               dots_brighter_by_over_2_levels=int(((a.astype(np.int16) - b.astype(np.int16)).max(2) > 2).sum()),
               darkest_ratio=round(float(r[differ].min()), 3) if differ.any() else 1.0,
               mean_ratio_where_it_differs=round(float(r[differ].mean()), 3) if differ.any() else 1.0)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), rep


def fit(im, w):
    return im.convert("RGB").resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS)


class Sheet:
    def __init__(self):
        self.rows = []                                   # each: an image SHEET_W wide

    def text(self, lines, size=34, bold=False, colour=INK, gap=10, top=6):
        f = font(size, bold)
        probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        wrapped = []
        for ln in lines:
            words, cur = ln.split(" "), ""
            for wd in words:
                t = (cur + " " + wd).strip()
                if probe.textlength(t, font=f) > SHEET_W - 2 * PAD - 20 and cur:
                    wrapped.append(cur)
                    cur = wd
                else:
                    cur = t
            wrapped.append(cur)
        h = top + len(wrapped) * (size + gap) + 6
        im = Image.new("RGB", (SHEET_W, h), BG)
        d = ImageDraw.Draw(im)
        for k, ln in enumerate(wrapped):
            d.text((PAD + 10, top + k * (size + gap)), ln, font=f, fill=colour)
        self.rows.append(im)

    def panels(self, items, cap_size=30):
        """items: [(image, caption)] laid side by side at equal width."""
        n = len(items)
        w = (SHEET_W - PAD * (n + 1)) // n
        ims = [fit(im, w) for im, _ in items]
        f = font(cap_size, True)
        h = max(i.height for i in ims) + cap_size + 22
        row = Image.new("RGB", (SHEET_W, h), BG)
        d = ImageDraw.Draw(row)
        for k, (im, (_, cap)) in enumerate(zip(ims, items)):
            x = PAD + k * (w + PAD)
            d.text((x + 4, 6), cap, font=f, fill=INK)
            row.paste(im, (x, cap_size + 18))
        self.rows.append(row)

    def table(self, header, rows, size=32):
        f, fb = font(size), font(size, True)
        probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        widths = [max(probe.textlength(str(r[c]), font=fb) for r in [header] + rows) + 46 for c in range(len(header))]
        h = (len(rows) + 1) * (size + 16) + 12
        im = Image.new("RGB", (SHEET_W, h), BG)
        d = ImageDraw.Draw(im)
        for ri, r in enumerate([header] + rows):
            x = PAD + 10
            y = 6 + ri * (size + 16)
            if ri % 2 == 1:
                d.rectangle([PAD, y - 4, PAD + 10 + sum(widths), y + size + 8], fill=(238, 234, 226))
            for c, cell in enumerate(r):
                d.text((x, y), str(cell), font=fb if ri == 0 or c == 0 else f, fill=INK)
                x += widths[c]
        self.rows.append(im)

    def save(self, path, quality=90):
        H = sum(r.height for r in self.rows) + PAD * (len(self.rows) + 1)
        out = Image.new("RGB", (SHEET_W, H), BG)
        y = PAD
        for r in self.rows:
            out.paste(r, (0, y))
            y += r.height + PAD
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        out.save(path, "JPEG", quality=quality)
        return out.size


def num(v):
    return "-" if v is None else "%.2f" % v


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stills")
    ap.add_argument("out")
    ap.add_argument("--numbers")
    ap.add_argument("--title", default="Ground shade: before and after")
    ap.add_argument("--lead", nargs="*", default=[])
    ap.add_argument("--refs", nargs="*", default=[])
    ap.add_argument("--ref-caption", default="Luke's own videos: how real wood meets the ground (the look this is shaped on)")
    ap.add_argument("--game", nargs="*", default=[], help="view=<game screenshot>, shown beside that view's row")
    ap.add_argument("--note", nargs="*", default=[])
    ap.add_argument("--names", nargs="*", default=[], help="object=plain name, for the table")
    ap.add_argument("--ratio-json")
    a = ap.parse_args()
    S = a.stills
    have = lambda n: os.path.exists(os.path.join(S, n + ".png"))
    op = lambda n: Image.open(os.path.join(S, n + ".png"))
    game = dict(g.split("=", 1) for g in a.game)
    plain = dict(g.split("=", 1) for g in a.names)
    sh = Sheet()
    sh.text([a.title], size=64, bold=True, top=10)
    if a.lead:
        sh.text(a.lead, size=36)
    ratios = {}
    # ---- the numbers, plain
    if a.numbers:
        N = json.load(open(a.numbers))
        sh.text(["The numbers. Crease = how bright the floor is in the first 6 cm beside the wood, against the open floor half a metre out. "
                 "Wide strip = the same for 2 to 20 cm. 1.00 = no darkening; over 1 = brighter beside the wood. Luke's video reads about 0.55 in the crease and 0.9 to 1.1 wide. "
                 "Measured from the line where wood meets floor; the old way of measuring (from the wood's outline seen from above) is in brackets."], size=30, colour=SOFT_INK)
        rows = []
        for name in N["objects"]:
            b = N["before"].get(name)
            if not b:
                continue
            cells = [plain.get(name, name), "crease", "%s (%s)" % (num(b["crease_meet"]), num(b["crease"]))]
            wide = ["", "wide strip", "%s (%s)" % (num(b["contact_meet"]), num(b["contact"]))]
            for s, _ in STRENGTHS[1:]:
                r = N["strengths"].get(s, {}).get("objects", {}).get(name, {})
                cells.append("%s (%s)" % (num(r.get("crease_meet")), num(r.get("crease"))))
                wide.append("%s (%s)" % (num(r.get("contact_meet")), num(r.get("contact"))))
            rows += [cells, wide]
        sh.table(["", "", "TODAY", "SOFT", "MEDIUM", "STRONG"], rows)
    # ---- the views
    views = ["log", "logclose", "stump", "stumpfoot", "trunkfoot"]
    for v in views:
        items = [(op("%s-%s" % (v, s)), cap) for s, cap in STRENGTHS if have("%s-%s" % (v, s))]
        if not items:
            continue
        extra = []
        if have(v + "-off") and have(v + "-medium") and v in ("log", "stump"):
            rp, rep = ratio_picture(op(v + "-off"), op(v + "-medium"))
            ratios[v] = rep
            extra.append((rp, "WHERE MEDIUM IS DARKER (red)"))
        if v in game and os.path.exists(game[v]):
            extra.append((Image.open(game[v]), "THE GAME ITSELF (Simulator, W1059)"))
        sh.text([VIEW_TITLES.get(v, v)], size=42, bold=True, top=14)
        sh.panels(items + extra)
    stands = sorted({os.path.basename(p).split("-")[0] for p in glob.glob(os.path.join(S, "stand*-off.png"))})
    items = []
    for v in stands:
        for s, cap in (("off", "TODAY"), ("medium", "MEDIUM")):
            if have("%s-%s" % (v, s)):
                items.append((op("%s-%s" % (v, s)), "PLACE %s: %s" % (v.replace("stand", ""), cap)))
    if items:
        sh.text(["Standing views, one a place, each turned to its stump: today and medium"], size=42, bold=True, top=14)
        sh.panels(items)
    items = [(op("mushroom-%s" % s), cap) for s, cap in STRENGTHS if have("mushroom-%s" % s)]
    ids = [(Image.open(p), "PROOF: THE CHOSEN WOOD, PAINTED") for p in sorted(glob.glob(os.path.join(S, "ids-*.png")))]
    if items or ids:
        sh.text([VIEW_TITLES["mushroom"] + ("; and the proof stills (the wood that was shaded is painted in flat colours)" if ids else "")], size=42, bold=True, top=14)
        sh.panels(items + ids)
    refs = [Image.open(p) for p in a.refs if os.path.exists(p)]
    if refs:
        sh.text([a.ref_caption], size=42, bold=True, top=14)
        sh.panels([(r, "") for r in refs], cap_size=4)
    if a.note:
        sh.text(a.note, size=32, colour=SOFT_INK)
    size = sh.save(a.out)
    if a.ratio_json:
        json.dump(ratios, open(a.ratio_json, "w"), indent=1)
    print("sheet %s  %d x %d  %.1f MB" % (a.out, size[0], size[1], os.path.getsize(a.out) / 2 ** 20))
    for v, r in ratios.items():
        print("  %s view, medium against today: %d screen dots differ (%.2f %% of the still), darkest %.2f, %d dots brighter by over 2 levels" % (
            v, r["dots_that_differ"], 100 * r["share_that_differs"], r["darkest_ratio"], r["dots_brighter_by_over_2_levels"]))


if __name__ == "__main__":
    main()
