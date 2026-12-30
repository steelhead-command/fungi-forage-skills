"""Spruce and moss 2x panorama -> the game's <file>@2x pictures (Luke 30 Oct: zoom to 2x, nothing may change).
numpy + Pillow (not Blender's python):  PY="uv run --no-project --with numpy --with pillow python -I"
  $PY pano_2x_game.py faces  <render out> [--blend 128]   tiles (pano_2x.py PANO2X_TILES + PANO2X_OVERLAP) -> one face
        <out>/pano_faces/day_<face>.png each: every join cross-faded (cosine) over --blend px centred on it, so the outer
        (overlap - blend/2) px of each tile, where EEVEE's screen-space effects differ, are never used. faces.json
        holds the overlap agreement (mean |tile A - tile B| by distance from the tile edge).
  $PY pano_2x_game.py band   <render out>                 Art/forest/f1-pano/stitch_pano.py run unchanged on disk at
        2x width (28908) with its band height pinned to exactly 2 x 3814 (its own round() gives 7629) -> <out>/band/
  $PY pano_2x_game.py game   <render out> <plate 2x> <app> <game dir> [<copy dir>]   make_app_pano.py's plate inlay
        and A/B halves at 2x (camera x2, feather 500 px = HuntPanorama's 250 at 1x), cut on exactly 2x the 1x columns:
        f1panodaya@2x.png, f1panodayb@2x.png, f1_plate_day@2x.png (plain RGB like app_small_files.py), MANIFEST.json.
  $PY pano_2x_game.py anchors <finds 1x> <finds 2x> <out json>          finds' plate px 1x vs 2x/2 and band uv
  $PY pano_2x_game.py seams  <faces dir> <crops dir> [--tag new]        join seam ratios (1, 8, 32 px scales, full
        join length) + 600 px crops on every join and as many controls, shuffled names, key.json. Faces may differ:
        2 x 2 or 3 x 3 tiles each (joins from faces.json, else the face's tiles.json)
  $PY pano_2x_game.py joins  <face tiles dir>                           print that face's zoom_check --joins value
Never writes into App/ (the game folder is read only here)."""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
FACES = ["front", "right", "back", "left", "down"]
LUM = np.array([0.299, 0.587, 0.114], np.float32)
# the b2_day camera at 1x (make_app_pano.py / HuntPanorama.swift)
W1, H1, F1, CX1, CY1, PITCH = 1179, 2556, 2300.4, 589.5, 1533.6, 24.0
FEATHER1 = 250.0


def arg(name, default):
    return type(default)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


# ------------------------------------------------------------------ faces
def stitch_face(tdir, blend):
    tj = json.load(open(os.path.join(tdir, "tiles.json")))
    W, H = tj["size_2x"]
    b = blend / 2.0
    xs = np.arange(W, dtype=np.float32) + 0.5
    ys = np.arange(H, dtype=np.float32) + 0.5

    def w1(c, lo, hi, N):
        """Weight along one axis for a tile whose core is [lo, hi): 1 inside, cosine to 0 across +-b of an inner edge."""
        w = np.ones_like(c)
        if lo > 0:
            t = np.clip((c - (lo - b)) / (2 * b), 0, 1) if b > 0 else (c >= lo).astype(np.float32)
            w *= 0.5 - 0.5 * np.cos(np.pi * t) if b > 0 else t
        if hi < N:
            t = np.clip(((hi + b) - c) / (2 * b), 0, 1) if b > 0 else (c < hi).astype(np.float32)
            w *= 0.5 - 0.5 * np.cos(np.pi * t) if b > 0 else t
        return w.astype(np.float32)

    tiles, agree = [], []
    for t in tj["tiles"]:
        box = t["box"]
        core = t.get("core", box)
        a = np.asarray(Image.open(os.path.join(tdir, t["file"])).convert("RGB"))
        if a.shape[:2] != (box[3] - box[1], box[2] - box[0]):
            sys.exit("STOP %s is %d x %d, box %s" % (t["file"], a.shape[1], a.shape[0], box))
        if b > 0 and (core[0] - box[0] < b and core[0] > 0 or box[2] - core[2] < b and core[2] < W):
            sys.exit("STOP blend %d px needs at least %d px overlap" % (blend, b))
        tiles.append((a, box, w1(xs[box[0]:box[2]], core[0], core[2], W), w1(ys[box[1]:box[3]], core[1], core[3], H)))
    # overlap agreement: neighbours side by side, mean |A - B| (levels) by distance from A's and B's own edges
    ov = tj.get("overlap_px", 0)
    for i, (a, ba, _, _) in enumerate(tiles):
        for c, bb, _, _ in tiles[i + 1:]:
            x0, x1, y0, y1 = max(ba[0], bb[0]), min(ba[2], bb[2]), max(ba[1], bb[1]), min(ba[3], bb[3])
            if x1 - x0 <= 0 or y1 - y0 <= 0 or not ov:
                continue
            A = a[y0 - ba[1]:y1 - ba[1], x0 - ba[0]:x1 - ba[0]].astype(np.float32) @ LUM
            B = c[y0 - bb[1]:y1 - bb[1], x0 - bb[0]:x1 - bb[0]].astype(np.float32) @ LUM
            d = np.abs(A - B)
            vert = (x1 - x0) < (y1 - y0)
            prof = d.mean(0) if vert else d.mean(1)          # along the 2 x overlap, from A's side to B's
            agree.append(dict(pair=[int(v) for v in (*ba[:2], *bb[:2])], kind="vertical" if vert else "horizontal",
                              width=len(prof), mean_abs_luma=round(float(d.mean()), 3),
                              signed_mean=round(float((A - B).mean()), 3),
                              by_16px=[round(float(prof[k:k + 16].mean()), 2) for k in range(0, len(prof), 16)]))
    out = np.zeros((H, W, 3), np.uint8)
    for r0 in range(0, H, 1024):
        r1 = min(H, r0 + 1024)
        acc = np.zeros((r1 - r0, W, 3), np.float32)
        ws = np.zeros((r1 - r0, W), np.float32)
        for a, box, wx, wy in tiles:
            y0, y1 = max(r0, box[1]), min(r1, box[3])
            if y1 <= y0:
                continue
            w = wy[y0 - box[1]:y1 - box[1], None] * wx[None]
            acc[y0 - r0:y1 - r0, box[0]:box[2]] += a[y0 - box[1]:y1 - box[1]].astype(np.float32) * w[..., None]
            ws[y0 - r0:y1 - r0, box[0]:box[2]] += w
        if np.abs(ws - 1).max() > 1e-3:
            sys.exit("STOP weights do not sum to 1 (%.4f..%.4f)" % (ws.min(), ws.max()))
        out[r0:r1] = np.clip(acc + 0.5, 0, 255).astype(np.uint8)
    cores = [t.get("core", t["box"]) for t in tj["tiles"]]
    joins = dict(x=sorted({c[0] for c in cores if c[0] > 0}), y=sorted({c[1] for c in cores if c[1] > 0}))
    return out, dict(size=[W, H], overlap_px=ov, blend_px=blend, joins=joins, overlap_agreement=agree)


def face_joins(tdir):
    """Tile joins (2x px) of one face from its tiles.json: x and y core edges inside the face (2 x 2 or 3 x 3)."""
    p = os.path.join(tdir, "tiles.json")
    if not os.path.exists(p):
        return None
    cores = [t.get("core", t["box"]) for t in json.load(open(p))["tiles"]]
    return dict(x=sorted({c[0] for c in cores if c[0] > 0}), y=sorted({c[1] for c in cores if c[1] > 0}))


def cmd_joins(tdir):
    """zoom_check.py --joins value for one face's tiles: x:a[,x:b],y:c[,y:d]."""
    J = face_joins(tdir)
    if not J:
        sys.exit("STOP no tiles.json in %s" % tdir)
    print(",".join(["x:%d" % v for v in J["x"]] + ["y:%d" % v for v in J["y"]]))


def cmd_faces(out):
    blend = arg("--blend", 128)
    fdir = os.path.join(out, "pano_faces")
    rep = {}
    for k in FACES:
        tdir = os.path.join(fdir, "day_%s_tiles" % k)
        img, info = stitch_face(tdir, blend)
        Image.fromarray(img, "RGB").save(os.path.join(fdir, "day_%s.png" % k))
        info["grid"] = json.load(open(os.path.join(tdir, "tiles.json"))).get("grid")
        rep[k] = info
        print("CHECK face %s stitched %s from %s tiles, overlap %d, blend %d; overlap |A-B| %s" % (
            k, info["size"], "x".join(map(str, info["grid"] or [])), info["overlap_px"], blend,
            [a["mean_abs_luma"] for a in info["overlap_agreement"]]), flush=True)
        del img
    json.dump(rep, open(os.path.join(fdir, "faces.json"), "w"), indent=1)


# ------------------------------------------------------------------ band (stitch_pano.py unchanged on disk)
def cmd_band(out):
    src = os.path.join(APP, "Art", "forest", "f1-pano", "stitch_pano.py")
    code = open(src).read()
    old = "H = int(round(WIDTH * (EL_TOP - EL_BOT) / 360.0))"
    if code.count(old) != 1:
        sys.exit("STOP stitch_pano.py changed: band height line not found once")
    code = code.replace(old, "H = 2 * 3814  # pano_2x_game: exactly 2x the 1x band (its round() gives 7629)")
    sys.argv = [src, out, os.path.join(out, "band"), "28908"]
    exec(compile(code, src, "exec"), {"__name__": "__main__", "__file__": src})


# ------------------------------------------------------------------ game files
def cmd_game(out, plate2x, app, gdir, copy=None):
    band = os.path.join(out, "band")
    meta = json.load(open(os.path.join(band, "pano_band.json")))
    Wb, Hb = meta["width"], meta["height"]
    ET, EB = meta["elevation_top_deg"], meta["elevation_bottom_deg"]
    W, H, F, CX, CY = 2 * W1, 2 * H1, 2 * F1, 2 * CX1, 2 * CY1
    P = math.radians(PITCH)
    f = np.array([0, math.cos(P), -math.sin(P)]); r = np.array([1.0, 0, 0]); u = np.array([0, math.sin(P), math.cos(P)])
    plate = np.asarray(Image.open(plate2x).convert("RGB"), np.float32)
    if plate.shape[:2] != (H, W):
        sys.exit("STOP plate 2x is %s, want %d x %d" % (plate.shape[1::-1], W, H))
    day = np.asarray(Image.open(os.path.join(band, meta["day"])).convert("RGB")).copy()
    v = (np.arange(Hb) + 0.5) / Hb
    el = np.radians(ET + (EB - ET) * v)
    uu = (np.arange(Wb) + 0.5) / Wb
    az = (uu - 0.5) * 2 * math.pi
    sel = np.where(np.abs(az) < math.radians(40))[0]
    feather = 2 * FEATHER1
    for r0 in range(0, Hb, 512):          # make_app_pano.py's inlay, in row strips (memory)
        rows = slice(r0, min(Hb, r0 + 512))
        A, E = np.meshgrid(az[sel], el[rows])
        D = np.stack([np.sin(A) * np.cos(E), np.cos(A) * np.cos(E), np.sin(E)], -1)
        zc, xc, yc = D @ f, D @ r, D @ u
        px = CX + F * xc / zc - 0.5
        py = CY - F * yc / zc - 0.5
        inside = (zc > 0.1) & (px >= 0) & (px <= W - 1) & (py >= 0) & (py <= H - 1)
        edge = np.minimum.reduce([px, W - 1 - px, py, H - 1 - py])
        wgt = np.where(inside, np.clip(edge / feather, 0, 1), 0.0)
        wgt = wgt * wgt * (3 - 2 * wgt)
        x0 = np.clip(np.floor(px).astype(int), 0, W - 2); y0 = np.clip(np.floor(py).astype(int), 0, H - 2)
        fx = np.clip(px - x0, 0, 1)[..., None]; fy = np.clip(py - y0, 0, 1)[..., None]
        pl = (plate[y0, x0] * (1 - fx) * (1 - fy) + plate[y0, x0 + 1] * fx * (1 - fy)
              + plate[y0 + 1, x0] * (1 - fx) * fy + plate[y0 + 1, x0 + 1] * fx * fy)
        sub = day[rows][:, sel].astype(np.float32)
        day[rows, sel[0]:sel[-1] + 1] = np.clip(sub * (1 - wgt[..., None]) + pl * wgt[..., None] + 0.5, 0, 255).astype(np.uint8)
    q = 2 * ((Wb // 2) // 4)                    # the 1x cut column (14454 // 4 = 3613) x 2, not 28908 // 4
    half = Wb // 2
    os.makedirs(gdir, exist_ok=True)
    files = {"f1panodaya@2x.png": day[:, q:q + half],
             "f1panodayb@2x.png": np.concatenate([day[:, q + half:], day[:, :q]], 1)}
    one = {"f1panodaya@2x.png": "App/Resources/Assets.xcassets/F1PanoDayA.imageset/f1panodaya.png",
           "f1panodayb@2x.png": "App/Resources/Assets.xcassets/F1PanoDayB.imageset/f1panodayb.png",
           "f1_plate_day@2x.png": "App/Resources/F1Pano/f1_plate_day.png"}
    man = dict(about="2x pictures for the game's zoom: same base name as the game's 1x file with @2x, same format "
                     "(8-bit RGB PNG), exactly 2x its pixel size. Same scene, seed, light and camera as the 1x.", files={})
    for name, im in files.items():
        Image.fromarray(np.ascontiguousarray(im), "RGB").save(os.path.join(gdir, name))
    Image.open(plate2x).convert("RGB").save(os.path.join(gdir, "f1_plate_day@2x.png"))
    for name, rel in one.items():
        s1 = Image.open(os.path.join(app, rel)).size
        s2 = Image.open(os.path.join(gdir, name)).size
        ok = s2 == (2 * s1[0], 2 * s1[1])
        man["files"][name] = dict(one_x=rel, size_1x=list(s1), size_2x=list(s2), exact_2x=ok,
                                  mb=round(os.path.getsize(os.path.join(gdir, name)) / 1e6, 1))
        print("CHECK %s %s %s vs 1x %s" % ("PASS" if ok else "FAIL", name, s2, s1), flush=True)
    man["band_2x"] = [Wb, Hb]
    man["cut_column_2x"] = q
    man["inlay_feather_px_2x"] = feather
    json.dump(man, open(os.path.join(gdir, "MANIFEST.json"), "w"), indent=1)
    if copy:
        import shutil
        os.makedirs(copy, exist_ok=True)
        for name in list(one) + ["MANIFEST.json"]:
            shutil.copy(os.path.join(gdir, name), os.path.join(copy, name))
        print("CHECK copied to", copy, flush=True)


# ------------------------------------------------------------------ anchors
def band_uv(px, py, s):
    P = math.radians(PITCH)
    f = np.array([0, math.cos(P), -math.sin(P)]); r = np.array([1.0, 0, 0]); u = np.array([0, math.sin(P), math.cos(P)])
    d = f + (px - s * CX1) / (s * F1) * r + (s * CY1 - py) / (s * F1) * u
    az = math.atan2(d[0], d[1]); el = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
    return 0.5 + az / (2 * math.pi), (20.0 - el) / 95.0


def cmd_anchors(f1, f2, outp):
    a, b = json.load(open(f1))["vp"], json.load(open(f2))["vp"]
    rows, worst = [], 0.0
    for p, q in zip(a["finds"], b["finds"]):
        same = p["id"] == q["id"] and abs(p["x"] - q["x"]) < 1e-9 and abs(p["y"] - q["y"]) < 1e-9
        row = dict(id=p["id"], species=p["species"], world_same=same)
        for key in ("foot_px", "top_px", "shadow_tip_px"):
            g = max(abs(q[key][i] / 2 - p[key][i]) for i in range(2))
            worst = max(worst, g)
            row[key + "_1x"] = [round(v, 3) for v in p[key]]
            row[key + "_2x"] = [round(v, 3) for v in q[key]]
            row[key + "_gap_px_1x"] = round(g, 4)
        u1 = band_uv(*p["foot_px"], 1); u2 = band_uv(*q["foot_px"], 2)
        row["band_uv_1x"], row["band_uv_2x"] = [round(v, 7) for v in u1], [round(v, 7) for v in u2]
        row["uv_norm_1x"] = [round(p["foot_px"][0] / W1, 7), round(p["foot_px"][1] / H1, 7)]
        row["uv_norm_2x"] = [round(q["foot_px"][0] / (2 * W1), 7), round(q["foot_px"][1] / (2 * H1), 7)]
        worst = max(worst, abs(u1[0] - u2[0]) * 14454, abs(u1[1] - u2[1]) * 3814)
        rows.append(row)
    ok = worst <= 0.01 and all(r["world_same"] for r in rows) and len(a["finds"]) == len(b["finds"])
    json.dump(dict(about="Spruce and moss panorama: each find's points in the plate frame at 1x and 2x (same camera; "
                         "2x px / 2 must equal 1x px) and on the band (u, v 0-1). gap in 1x px.",
                   agree=ok, worst_gap_px_1x=round(worst, 5), finds=rows), open(outp, "w"), indent=1)
    print("CHECK %s anchors %d finds, 1x vs 2x worst %.5f px (1x px)" % ("PASS" if ok else "FAIL", len(rows), worst))


# ------------------------------------------------------------------ seams + blind crops
def jump_profile(L, at, axis, s, span):
    """jump_s(k) for k in [at-span, at+span]: mean over the join's length of |mean(next s) - mean(previous s)|."""
    S = L if axis == "x" else L.T                     # columns across the join
    c = np.cumsum(np.pad(S, ((0, 0), (1, 0))), 1)
    ks = np.arange(at - span, at + span + 1)
    after = (c[:, ks + s] - c[:, ks]) / s           # pixels k .. k+s-1
    before = (c[:, ks] - c[:, ks - s]) / s          # pixels k-s .. k-1
    return ks, np.abs(after - before).mean(0)


def join_ratio(L, at, axis, s, win):
    """Largest jump within +-win of the join / median of the same max over windows 300-900 px away."""
    ks, j = jump_profile(L, at, axis, s, 900)
    off = ks - at
    near = j[np.abs(off) <= win].max()
    ref = [j[(off >= o - win) & (off <= o + win)].max() for o in list(range(300, 900 - win, 2 * win + 1)) +
           list(range(-300, -900 + win, -(2 * win + 1)))]
    return float(near / max(np.median(ref), 1e-6))


def cmd_seams(fdir, cdir):
    tag = arg("--tag", "new")
    os.makedirs(cdir, exist_ok=True)
    info = json.load(open(os.path.join(fdir, "faces.json"))) if os.path.exists(os.path.join(fdir, "faces.json")) else {}
    faces = [k for k in FACES if os.path.exists(os.path.join(fdir, "day_%s.png" % k))]
    rng = random.Random(1030)
    res, crops = {}, []
    for k in faces:
        img = np.asarray(Image.open(os.path.join(fdir, "day_%s.png" % k)).convert("RGB"))
        H, W = img.shape[:2]
        J = info.get(k, {}).get("joins") or face_joins(os.path.join(fdir, "day_%s_tiles" % k)) or {"x": [W // 2], "y": [H // 2]}
        jxs, jys = J["x"], J["y"]
        L = img.astype(np.float32) @ LUM
        r = {}
        # each join piece between crossings (2 x 2: vertical upper/lower, horizontal left/right; 3 x 3: v<join>_<piece>,
        # h<join>_<piece>) over its own length, 600 px clear of every crossing and 300 px of the face edge
        segs = lambda cuts, N: [(lo + (600 if lo else 300), hi - (600 if hi < N else 300), (lo + hi) // 2)
                                for lo, hi in zip([0] + cuts, cuts + [N])]
        two = len(jxs) == 1 and len(jys) == 1
        parts, spots = {}, []
        for i, jx in enumerate(jxs):
            for j, (a0, a1, mid) in enumerate(segs(jys, H)):
                name = ("v_upper", "v_lower")[j] if two else "v%d_%d" % (i + 1, j + 1)
                parts[name] = ("x", jx, slice(a0, a1))
                spots.append((name, jx, mid))
        for i, jy in enumerate(jys):
            for j, (a0, a1, mid) in enumerate(segs(jxs, W)):
                name = ("h_left", "h_right")[j] if two else "h%d_%d" % (i + 1, j + 1)
                parts[name] = ("y", jy, slice(a0, a1))
                spots.append((name, mid, jy))
        spots += [("cross" if two else "cross_%d_%d" % (i + 1, j + 1), jx, jy)
                  for j, jy in enumerate(jys) for i, jx in enumerate(jxs)]
        for name, (ax, at, sl) in parts.items():
            sub = L[sl, :] if ax == "x" else L[:, sl]
            r[name] = {"s1": round(join_ratio(sub, at, ax, 1, 2), 3), "s8": round(join_ratio(sub, at, ax, 8, 8), 3),
                       "s32": round(join_ratio(sub, at, ax, 32, 64), 3)}
        r["worst"] = max(v for d in r.values() if isinstance(d, dict) for v in d.values())
        res[k] = r
        print("CHECK %s seam %s %s worst %.2fx (limit 1.3)" % ("PASS" if r["worst"] <= 1.3 else "FLAG", tag, k, r["worst"]), flush=True)
        # crops: every join piece and crossing, and the same number of controls away from every join
        n, nj = 0, len(spots)
        while n < nj:
            cx, cy = rng.randrange(400, W - 400), rng.randrange(400, H - 400)
            if all(abs(cx - x) > 700 for x in jxs) and all(abs(cy - y) > 700 for y in jys):
                n += 1
                spots.append(("ctrl_%d" % n, cx, cy))
        for name, cx, cy in spots:
            x0, y0 = min(max(cx - 300, 0), W - 600), min(max(cy - 300, 0), H - 600)
            crops.append(dict(face=k, spot=name, join=not name.startswith("ctrl"), centre=[cx, cy], box=[x0, y0, x0 + 600, y0 + 600],
                              img=img[y0:y0 + 600, x0:x0 + 600].copy()))
        del img, L
    if "--plate" in sys.argv:          # the ground plate: one full 2x frame (no tiles, so no join): controls only
        img = np.asarray(Image.open(arg("--plate", "")).convert("RGB"))
        H, W = img.shape[:2]
        for n in range(1, 4):
            cx, cy = rng.randrange(300, W - 300), rng.randrange(300, H - 300)
            x0, y0 = cx - 300, cy - 300
            crops.append(dict(face="plate", spot="ctrl_%d" % n, join=False, centre=[cx, cy], box=[x0, y0, x0 + 600, y0 + 600],
                              img=img[y0:y0 + 600, x0:x0 + 600].copy()))
        del img
    order = list(range(len(crops)))
    rng.shuffle(order)
    key = dict(about="Blind seam check, Spruce and moss 2x faces (%s). Each crop is 600 x 600 px of a 2x cube face (or of the 2x ground plate, face plate: one full frame, no tile join, so controls only) at "
                     "full resolution. join = centred on a tile join (v = vertical join, h = horizontal, cross = where the "
                     "4 tiles meet); control = a spot of the same face far from every join. Checker: do not read this file." % tag,
               crops={})
    for i, j in enumerate(order, 1):
        c = crops[j]
        name = "crop_%02d.png" % i
        Image.fromarray(c.pop("img"), "RGB").save(os.path.join(cdir, name))
        key["crops"][name] = dict(face=c["face"], kind="join" if c["join"] else "control",
                                  name="%s_%s" % (c["face"], c["spot"]), centre_px=c["centre"], box_px=c["box"])
    json.dump(key, open(os.path.join(cdir, "key.json"), "w"), indent=1)
    json.dump(res, open(os.path.join(cdir, "..", "seams_%s.json" % tag), "w"), indent=1)
    print("CHECK wrote %d crops (%d joins) to %s" % (len(crops), sum(c["join"] for c in crops), cdir))


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "faces":
        cmd_faces(sys.argv[2])
    elif c == "band":
        cmd_band(sys.argv[2])
    elif c == "game":
        cmd_game(*sys.argv[2:7]) if len(sys.argv) > 6 else cmd_game(*sys.argv[2:6])
    elif c == "anchors":
        cmd_anchors(*sys.argv[2:5])
    elif c == "joins":
        cmd_joins(sys.argv[2])
    elif c == "seams":
        cmd_seams(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
