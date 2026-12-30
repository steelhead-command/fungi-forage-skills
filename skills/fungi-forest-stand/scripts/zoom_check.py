"""Zoom check (Luke, 30 Oct: pinch to 2x while hunting; no blur, no change of colour, light or detail; finds stay put).
  "$BPY" zoom_check.py <stand> [--round N] [--snow] [--view 0] [--anchor i]          (the look test's files)
  "$BPY" zoom_check.py --one <1x.png> (--two <2x.png> | --tiles <tiles dir>) --out <dir> [--region x0,y0,x1,y1]
      [--joins x:5483,y:5483]   (a 2x image stitched from tiles: where its tile joins are, 2x px, for the seam ratio)
numpy only (Blender's bundled python, like pair.py; look_test.py also calls run() in-process). Crops the 2x zoom window
(half the width and height of the frame, centred on the nearest find anchor, else on the look point 60 % down) from the
2x render and the same window from the 1x view, then:
  - zoom-1x.png = the 1x crop scaled up 2x (what a zoom on the 1x view would show), zoom-2x.png = the 2x crop,
    zoom-pair.png = both side by side, zoom.json = the numbers;
  - detail: mean gradient and Laplacian variance of the 2x crop / of the upscaled 1x crop (sharper 2x -> ratio > 1),
    and keep = mean gradient per pixel of the 2x crop / of the 1x crop (a plain 2x upscale gives ~0.5);
  - colour: the 2x crop box-averaged back to 1x size vs the 1x crop: mean colour gap (levels of 255), per-pixel mean
    absolute gap, and dE2000 of the means (a swap between them must not shift colour or light);
  - tiles: the frame is put together from tiles.json; a tile seam inside the crop is FLAGged above 1.3x its neighbours
    (PLAN section 2's seam rule).
Thresholds are first guesses [p], to recalibrate after the first real run (LESSONS.md). Prints CHECK lines."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ffs_common as fc  # noqa: E402

sys.path.insert(0, fc.BLENDER_RENDER)
import numpy as np  # noqa: E402
import compare_to_reference as ctr  # noqa: E402
import pr_color as pc  # noqa: E402

LIMITS = dict(grad_ratio_min=1.25, colour_gap_max=2.0, mad_max=6.0, de_max=1.5, keep_min=0.6, seam_max=1.3)   # [p]
LUM = np.array([0.2126, 0.7152, 0.0722])


def log(*a):
    print(*a, flush=True)


def grad_mean(L):
    return float(np.abs(np.diff(L, axis=1)).mean() + np.abs(np.diff(L, axis=0)).mean())


def lap_var(L):
    lap = L[1:-1, 1:-1] * 4 - L[:-2, 1:-1] - L[2:, 1:-1] - L[1:-1, :-2] - L[1:-1, 2:]
    return float(lap.var())


def assemble(tdir):
    tj = json.load(open(os.path.join(tdir, "tiles.json")))
    W2, H2 = tj["size_2x"]
    img = np.zeros((H2, W2, 3))
    have = np.zeros((H2, W2), bool)
    edges = []
    for t in tj["tiles"]:
        x0, y0, x1, y1 = t["box"]
        a = pc.load_image(os.path.join(tdir, t["file"]))
        if a.shape[:2] != (y1 - y0, x1 - x0):
            log("FLAG tile %s is %d x %d, box says %d x %d: placed at its box corner" % (
                t["file"], a.shape[1], a.shape[0], x1 - x0, y1 - y0))
        h, w = min(a.shape[0], H2 - y0), min(a.shape[1], W2 - x0)
        img[y0:y0 + h, x0:x0 + w] = a[:h, :w]
        have[y0:y0 + h, x0:x0 + w] = True
        edges += [("x", x0), ("y", y0)]
    return img, have, sorted(set(e for e in edges if e[1] > 0))


def seam_ratio(c2, edges, ox, oy):
    """Largest step across a tile border inside the crop / the mean step one pixel either side of it."""
    L = c2 @ LUM
    worst = 0.0
    for ax, at in edges:
        b = at - (ox if ax == "x" else oy)
        n = L.shape[1] if ax == "x" else L.shape[0]
        if not 2 <= b < n - 1:
            continue
        S = L if ax == "x" else L.T
        step = np.abs(S[:, b] - S[:, b - 1]).mean()
        side = 0.5 * (np.abs(S[:, b - 1] - S[:, b - 2]).mean() + np.abs(S[:, b + 1] - S[:, b]).mean())
        worst = max(worst, float(step / max(side, 1e-6)))
    return worst


def window(W1, H1, centre, zoom=2.0):
    w, h = int(round(W1 / zoom)), int(round(H1 / zoom))
    x0 = int(round(min(max(centre[0] * W1 - w / 2, 0), W1 - w)))
    y0 = int(round(min(max(centre[1] * H1 - h / 2, 0), H1 - h)))
    return x0, y0, w, h


def run(one, two=None, tiles=None, anchors=None, view=0, anchor=-1, out=None, region=None, label="", joins=None):
    os.makedirs(out, exist_ok=True)
    I1 = pc.load_image(one)
    H1, W1 = I1.shape[:2]
    have, edges = None, []
    if two:
        I2 = pc.load_image(two)
        edges = list(joins or [])
    else:
        I2, have, edges = assemble(tiles)
    size_ok = I2.shape[:2] == (2 * H1, 2 * W1)
    log("CHECK %s 2x size %d x %d vs 1x %d x %d" % ("PASS" if size_ok else "FAIL", I2.shape[1], I2.shape[0], W1, H1))
    centre, src = (0.5, 0.6), "look point (no anchors)"
    if anchors and os.path.exists(anchors):
        av = json.load(open(anchors)).get("views", {}).get(str(view), {}).get("anchors", [])
        if av:
            k = anchor if 0 <= anchor < len(av) else 0
            centre, src = tuple(av[k]["uv"]), "anchor %d (%s, %.1f m)" % (k, av[k]["kind"], av[k]["depth_m"])
    if region:
        x0 = int(round(region[0] * W1))
        y0 = int(round(region[1] * H1))
        w, h = int(round((region[2] - region[0]) * W1)), int(round((region[3] - region[1]) * H1))
        src = "region %s" % (region,)
    else:
        x0, y0, w, h = window(W1, H1, centre)
    c1 = I1[y0:y0 + h, x0:x0 + w]
    if not size_ok:
        I2 = ctr.resize(I2, 2 * W1, 2 * H1)
    c2 = I2[2 * y0:2 * (y0 + h), 2 * x0:2 * (x0 + w)]
    covered = True
    if have is not None:
        covered = bool(have[2 * y0:2 * (y0 + h), 2 * x0:2 * (x0 + w)].all())
        if not covered:
            log("CHECK FAIL the zoom window is not inside the rendered 2x tiles (pass --tile-region or --anchor)")
    up = ctr.resize(c1, 2 * w, 2 * h)
    down = c2.reshape(h, 2, w, 2, 3).mean((1, 3))
    L1, L2, Lu = c1 @ LUM, c2 @ LUM, up @ LUM
    m1, m2 = c1.reshape(-1, 3).mean(0), down.reshape(-1, 3).mean(0)
    res = dict(
        label=label, one=one, two=two, tiles=tiles, window_1x=[x0, y0, w, h], centred_on=src,
        grad_2x=grad_mean(L2), grad_up1x=grad_mean(Lu), grad_1x=grad_mean(L1),
        lap_var_2x=lap_var(L2), lap_var_up1x=lap_var(Lu),
        colour_gap_levels=float(np.abs(m2 - m1).max() * 255), mad_levels=float(np.abs(down - c1).mean() * 255),
        de2000_means=float(pc.delta_e2000(pc.srgb_to_lab(m1), pc.srgb_to_lab(m2))),
        full_mean_gap_levels=None if have is not None else float(np.abs(I2.reshape(-1, 3).mean(0) - I1.reshape(-1, 3).mean(0)).max() * 255),
        seam_ratio=seam_ratio(c2, edges, 2 * x0, 2 * y0) if edges else None, limits=LIMITS)
    res["grad_ratio"] = res["grad_2x"] / max(res["grad_up1x"], 1e-9)
    res["lap_ratio"] = res["lap_var_2x"] / max(res["lap_var_up1x"], 1e-12)
    res["keep"] = res["grad_2x"] / max(res["grad_1x"], 1e-9)   # per pixel, 2x crop vs 1x crop (a plain upscale ~0.5)
    sharp = res["grad_ratio"] >= LIMITS["grad_ratio_min"] and res["keep"] >= LIMITS["keep_min"]
    colour = (res["colour_gap_levels"] <= LIMITS["colour_gap_max"] and res["mad_levels"] <= LIMITS["mad_max"]
              and res["de2000_means"] <= LIMITS["de_max"])
    seam = res["seam_ratio"] is None or res["seam_ratio"] <= LIMITS["seam_max"]
    res["verdict"] = dict(sharp=sharp, colour=colour, seam=seam, size=size_ok, covered=covered,
                          ok=sharp and colour and seam and size_ok and covered)
    log("CHECK %s zoom detail: gradient 2x / upscaled 1x %.2f (Laplacian %.2f), keep %.2f, window %s" % (
        "PASS" if sharp else "FAIL", res["grad_ratio"], res["lap_ratio"], res["keep"], src))
    log("CHECK %s zoom colour: mean gap %.2f levels, per-pixel %.2f levels, dE2000 %.2f" % (
        "PASS" if colour else "FAIL", res["colour_gap_levels"], res["mad_levels"], res["de2000_means"]))
    if res["seam_ratio"] is not None:
        log("%s tile seam %.2fx its neighbours" % ("CHECK PASS" if seam else "FLAG", res["seam_ratio"]))
    ctr.write_png(os.path.join(out, "zoom-1x.png"), np.clip(up, 0, 1))
    ctr.write_png(os.path.join(out, "zoom-2x.png"), np.clip(c2, 0, 1))
    sheet = ctr.side_by_side([up, c2], labels=["1X SCALED UP", "2X RENDER"], width=min(2 * w, 1200))
    ctr.write_png(os.path.join(out, "zoom-pair.png"), sheet)
    json.dump(res, open(os.path.join(out, "zoom.json"), "w"), indent=1)
    log("wrote", out)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stand", nargs="?")
    ap.add_argument("--round", type=int, default=0)
    ap.add_argument("--snow", action="store_true")
    ap.add_argument("--view", type=int, default=0)
    ap.add_argument("--anchor", type=int, default=-1)
    ap.add_argument("--one")
    ap.add_argument("--two")
    ap.add_argument("--tiles")
    ap.add_argument("--out")
    ap.add_argument("--region", help="x0,y0,x1,y1 normalised, top-left origin (default: the 2x window on an anchor)")
    ap.add_argument("--label", default="")
    ap.add_argument("--joins", help="x:5483,y:5483 tile joins (2x px) of a stitched --two image")
    a = ap.parse_args()
    reg = [float(v) for v in a.region.split(",")] if a.region else None
    if a.stand:
        look = fc.stand_dir(a.stand + ("_snow" if a.snow else ""), "look")
        tag = "" if a.round == 0 else "_r%d" % a.round
        stem = "hero" if a.round == 0 else "hero_r%d" % a.round
        two = os.path.join(look, stem + "_2x.png")
        tiles = os.path.join(look, "tiles_2x" + tag)
        if not os.path.exists(two):
            two = None
            if not os.path.exists(os.path.join(tiles, "tiles.json")):
                sys.exit("STOP no %s_2x.png or tiles_2x%s/: run look_test.py --scale 2 first" % (stem, tag))
        r = run(os.path.join(look, stem + ".png"), two=two, tiles=None if two else tiles,
                anchors=os.path.join(look, "anchors.json"), view=a.view, anchor=a.anchor,
                out=a.out or os.path.join(look, "zoom" + tag), region=reg, label=a.label or stem)
    else:
        if not (a.one and (a.two or a.tiles) and a.out):
            sys.exit("usage: zoom_check.py <stand> | --one 1x.png (--two 2x.png | --tiles dir) --out dir")
        jn = [(v.split(":")[0], int(v.split(":")[1])) for v in a.joins.split(",")] if a.joins else None
        r = run(a.one, two=a.two, tiles=a.tiles, out=a.out, region=reg, label=a.label, joins=jn)
    sys.exit(0 if r["verdict"]["ok"] else 1)
