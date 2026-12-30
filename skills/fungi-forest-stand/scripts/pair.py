"""Step 4: the hero beside the 3 closest stand photos -> pair.png (+ pair.json). Step 6: --gate copies the gate set.
  "$BPY" pair.py <stand> [--hero <png>] [--snow] [--gate] [--n 3]
     BPY = Blender's bundled python (numpy + OpenImageIO; no PIL on this Mac, no Blender window, no GPU, no lock needed):
     /Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13   (any python with numpy works; PIL if present)
Closest = a simple colour match: per photo, the distance between the hero's and the photo's 3D colour histograms
(8 x 8 x 8 bins, after centre-cropping the photo to the hero's aspect) plus the mean-colour gap and a luminance
histogram gap [p weights]. Luke's own photos win ties (stand_layout ranked them first); look-only photos are fine here
(looking is all a pair does). Writes look/pair.png: hero | photo 1 | photo 2 | photo 3, labelled, and look/pair.json.
--gate: copies hero.png, the 3 photos and pair.png to night-run-mini/stand-gate/<stand>/ with a GATE.md that says
what Luke is asked to OK, plus the hero's zoom set (zoom-1x/2x/pair.png, zoom.json; FLAG if missing) and anchors.json. Reuses compare_to_reference.py's numpy resize, PNG writer and 5x7 label font
(~/.claude/skills/blender-render/scripts, imported, not copied)."""
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ffs_common as fc  # noqa: E402

sys.path.insert(0, fc.BLENDER_RENDER)
import numpy as np  # noqa: E402
import compare_to_reference as ctr  # noqa: E402
import pr_color as pc  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("stand")
ap.add_argument("--hero")
ap.add_argument("--snow", action="store_true")
ap.add_argument("--gate", action="store_true")
ap.add_argument("--n", type=int, default=3)
ap.add_argument("--width", type=int, default=420)
ap.add_argument("--photos", default="", help="comma list of photo rel paths to use instead of the colour pick (e.g. a critic's references)")
a = ap.parse_args()

key = a.stand + ("_snow" if a.snow else "")
sdir = fc.stand_dir(key)
layout = json.load(open(os.path.join(sdir, "layout.json")))
hero = a.hero or os.path.join(sdir, "look", "hero.png")
if not os.path.exists(hero):
    sys.exit("STOP no hero at %s: run look_test.py first" % hero)
H = pc.load_image(hero)
aspect = H.shape[1] / H.shape[0]


def cover(img, aspect):
    """Centre crop to the aspect (w / h), no stretching."""
    h, w = img.shape[:2]
    if w / h > aspect:
        nw = int(round(h * aspect))
        x0 = (w - nw) // 2
        return img[:, x0:x0 + nw]
    nh = int(round(w / aspect))
    y0 = (h - nh) // 2
    return img[y0:y0 + nh]


def hist3(img):
    small = ctr.resize(img, 96, max(1, int(96 * img.shape[0] / img.shape[1])))
    q = np.clip((small * 8).astype(int), 0, 7).reshape(-1, 3)
    h = np.bincount(q[:, 0] * 64 + q[:, 1] * 8 + q[:, 2], minlength=512).astype(float)
    lum = small.reshape(-1, 3) @ np.array([0.2126, 0.7152, 0.0722])
    hl = np.histogram(lum, 16, (0, 1))[0].astype(float)
    return h / h.sum(), hl / hl.sum(), small.reshape(-1, 3).mean(0)


hh, hl, hm = hist3(H)
scored = []
for i, p in enumerate(layout["photos"]):
    try:
        img = cover(pc.load_image(p["path"]), aspect)
    except Exception as e:  # noqa: BLE001
        print("FLAG cannot read", p["rel"], e)
        continue
    ph, pl, pm = hist3(img)
    d = 0.5 * np.abs(hh - ph).sum() + 0.3 * np.abs(hl - pl).sum() + 1.2 * np.linalg.norm(hm - pm)   # [p] weights
    if p["kind"] not in ("eye_level", "floor_45"):
        d += 0.15                       # [p] the hero is a floor-at-24-degrees view: prefer eye-level / floor photos
    scored.append((d - (0.02 if p["luke"] else 0.0), i, img, p))
if len(scored) < a.n:
    print("FLAG only %d readable stand photos (want %d)" % (len(scored), a.n))
scored.sort(key=lambda t: (t[0], t[1]))
best = scored[:a.n]
if a.photos:   # pine_ridge r4: the critic asked for these references (true Scots pine, summer, eye level / ground)
    want = [w.strip() for w in a.photos.split(",") if w.strip()]
    best = [next(b for b in scored if b[3]["rel"].endswith(w)) for w in want]
panels = [H] + [b[2] for b in best]
labels = ["RENDER"] + ["PHOTO %d %s" % (k + 1, ("LUKE" if b[3]["luke"] else b[3]["kind"]).upper()) for k, b in enumerate(best)]
sheet = ctr.side_by_side(panels, labels=labels, width=a.width)
look = fc.stand_dir(key, "look")
pair_png = os.path.join(look, "pair.png")
ctr.write_png(pair_png, sheet)
info = dict(stand=key, hero=hero, pair=pair_png,
            photos=[dict(rel=b[3]["rel"], path=b[3]["path"], score=round(float(b[0]), 4), luke=b[3]["luke"], use=b[3]["use"],
                         licence=b[3]["licence"], source=b[3]["source"], author=b[3]["author"]) for b in best],
            method="3D colour histogram L1 x0.5 + luminance histogram L1 x0.3 + mean colour gap x1.2, +0.15 if not eye_level / floor_45 [p]")
# SKILL rule (Luke's Nordic set, 30 Oct): for EVERY Nordic woods stand Luke's 8 spruce_moss photos are the moss-floor /
# ground reference, ADDED to the 3 closest stand photos (critic refs). Ranked by the same score; own sheet pair_luke.png.
if layout.get("map") == "nordic_woods" and not a.snow:
    lk = []
    for p in sorted(fc.glob.glob(os.path.join(fc.PHOTOS, "nordic_woods", "spruce_moss", "luke_1030_*.jpg"))):
        img = cover(pc.load_image(p), aspect)
        ph, pl, pm = hist3(img)
        d = 0.5 * np.abs(hh - ph).sum() + 0.3 * np.abs(hl - pl).sum() + 1.2 * np.linalg.norm(hm - pm)
        lk.append((d, p, img))
    lk.sort(key=lambda t: t[0])
    if lk:
        lp = os.path.join(look, "pair_luke.png")
        ctr.write_png(lp, ctr.side_by_side([H] + [t[2] for t in lk[:3]],
                                           labels=["RENDER"] + ["LUKE GROUND %d" % (k + 1) for k in range(min(3, len(lk)))],
                                           width=a.width))
        info["luke_ground_refs"] = [dict(path=t[1], score=round(float(t[0]), 4), use="texture", author="Luke") for t in lk]
        info["pair_luke"] = lp
        for k, t in enumerate(lk[:3]):
            print("LUKE ground ref %d %s (score %.3f)" % (k + 1, os.path.basename(t[1]), t[0]))
        print("wrote", lp, "(%d Luke ground refs in pair.json)" % len(lk))
    else:
        print("FLAG Nordic stand but no luke_1030_*.jpg ground refs found")
json.dump(info, open(os.path.join(look, "pair.json"), "w"), indent=1)
for k, b in enumerate(best):
    print("PAIR photo %d %s (score %.3f, %s%s)" % (k + 1, b[3]["rel"], b[0], b[3]["use"], ", Luke's" if b[3]["luke"] else ""))
print("wrote", pair_png)

if a.gate:
    g = os.path.join(fc.GATE, key)
    os.makedirs(g, exist_ok=True)
    shutil.copy2(hero, os.path.join(g, "hero.png"))
    for k, b in enumerate(best):
        ext = os.path.splitext(b[3]["path"])[1].lower()
        shutil.copy2(b[3]["path"], os.path.join(g, "photo_%d%s" % (k + 1, ext)))
    shutil.copy2(pair_png, os.path.join(g, "pair.png"))
    # zoom (Luke, 30 Oct): the zoom check that belongs to this hero (hero_rN.png -> zoom_rN/) and the view's anchors
    stem = os.path.splitext(os.path.basename(hero))[0]
    zdir = os.path.join(look, "zoom" + stem[4:])
    zoom = json.load(open(os.path.join(zdir, "zoom.json"))) if os.path.exists(os.path.join(zdir, "zoom.json")) else None
    if zoom:
        for f in ("zoom-1x.png", "zoom-2x.png", "zoom-pair.png", "zoom.json"):
            shutil.copy2(os.path.join(zdir, f), os.path.join(g, f))
    else:
        print("FLAG no zoom check for %s: run look_test.py --scale 2 (or zoom_check.py) before the gate" % stem)
    if os.path.exists(os.path.join(look, "anchors.json")):
        shutil.copy2(os.path.join(look, "anchors.json"), os.path.join(g, "anchors.json"))
    else:
        print("FLAG no anchors.json for the gate")
    scores = os.path.join(look, "critic.json")
    crit = json.load(open(scores)) if os.path.exists(scores) else {}
    with open(os.path.join(g, "GATE.md"), "w") as f:
        f.write("# Stand gate: %s (%s, %s)\n\n" % (layout["name"], layout["map_name"], key))
        f.write("Luke: is this forest right for this stand? Say OK, or say what is wrong.\n\n")
        f.write("- hero.png: the look test, one view (view %s), low samples.\n" % crit.get("view", 0))
        f.write("- pair.png: the render beside the 3 stand photos closest in colour.\n")
        for k, b in enumerate(best):
            f.write("- photo_%d: %s (%s, %s, %s)\n" % (k + 1, b[3]["rel"], b[3]["author"] or "?", b[3]["licence"], b[3]["source"]))
        if zoom:
            v = zoom["verdict"]
            f.write("- zoom-pair.png: a 2x zoom on the view: left the 1x picture scaled up, right the 2x render (same scene, "
                    "seed, light and camera). Detail %.2fx the scaled-up 1x (%s); colour gap %.1f levels, dE %.2f (%s)%s.\n"
                    % (zoom["grad_ratio"], "sharp" if v["sharp"] else "NOT sharp enough", zoom["colour_gap_levels"],
                       zoom["de2000_means"], "same colour" if v["colour"] else "COLOUR SHIFTS",
                       "" if zoom.get("seam_ratio") is None else ", tile seam %.2fx" % zoom["seam_ratio"]))
            f.write("- anchors.json: where each find sits on the ground in this view, at 1x and 2x (the game pins mushrooms to it).\n")
        if crit:
            f.write("\nRealism critic: %s (target 8, floor 7), fix rounds %s.\n" % (crit.get("scores"), crit.get("rounds")))
        f.write("\nAfter your OK (not before): all %d views, the seam-blend join, the seam numbers and the game files.\n"
                % len(layout["views"]))
    print("GATE wrote", g)
