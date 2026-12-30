"""Step 3: the quick look test. ONE view of one stand, low samples -> Art/forest/stands/<stand>/look/hero.png.
  zsh run_heavy.zsh look-<stand> look_test.py -- <stand> [--view 0] [--snow] [--samples 16] [--pct 50] [--season summer]
       [--no-fill] [--round N] [--scale 2 [--tiles 2x2] [--tile-region x0,y0,x1,y1]] [--zoom-anchor i]
Reads Art/forest/stands/<stand>/layout.json (stand_layout.py first). Writes look/hero.png (round 0) or
look/hero_r<N>.png, look/look.json (counts, seconds, image stats, sizes, peak memory), look/anchors.json and a DONE
marker. Prints CHECK lines: a black, blown or flat frame FAILs before anyone looks at it.
Zoom (Luke, 30 Oct: pinch to 2x while hunting; the forest must not change): --scale 2 renders the SAME built scene a
second time, in the same Blender process, at exactly twice the 1x pixel size (same seed, light, camera; nothing is
rebuilt or re-rolled) -> hero_2x.png (hero_r<N>_2x.png). --tiles CxR renders that 2x frame as C x R border tiles instead
(the fallback when a full 2x frame is too heavy) -> look/tiles_2x[_r<N>]/ + tiles.json; --tile-region limits the tiles to
those touching a normalised box (top-left origin). anchors.json: the finds' ground anchor points of this view (trunk
feet on the camera side, logs, stumps), projected with world_to_camera_view at 1x AND at 2x, normalised 0-1 and in
pixels; CHECK PASS when both agree. Then zoom_check.py runs in-process -> look/zoom[_r<N>]/ (zoom-1x/2x/pair.png)."""
import argparse
import json
import math
import os
import resource
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ffs_common as fc  # noqa: E402
import forest_lib as fl  # noqa: E402
import stand_scene  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("stand")
ap.add_argument("--view", type=int, default=0)
ap.add_argument("--snow", action="store_true")
ap.add_argument("--samples", type=int, default=None, help="TAA samples (default 16, --final 64)")
ap.add_argument("--final", action="store_true", help="the pano method's final settings (crisp_forest_pano.py final: 64 TAA, volumetric tile 4, 96 volumetric samples, shadows)")
ap.add_argument("--pct", type=int, default=50)
ap.add_argument("--season", default="summer")
ap.add_argument("--no-fill", action="store_true")
ap.add_argument("--round", type=int, default=0)
ap.add_argument("--scale", type=int, default=1, choices=(1, 2), help="2 = also render the same scene at 2x pixels")
ap.add_argument("--tiles", default="", help="CxR: render the 2x frame as border tiles (e.g. 2x2)")
ap.add_argument("--tile-region", default="", help="x0,y0,x1,y1 normalised, top-left origin: only tiles touching it")
ap.add_argument("--tile-overlap", type=int, default=0, help="px (2x) each tile's render box reaches past its inner "
                "edges (the Spruce-and-moss overlap; join with pano_2x_game.stitch_face). > 0 also keeps whole tiles "
                "already on disk (resume) and leaves the zoom check to the caller (it needs the stitched 2x)")
ap.add_argument("--zoom-anchor", type=int, default=-1, help="anchor index the zoom crop centres on (-1 = nearest)")
a = ap.parse_args(argv)
if a.tiles and a.scale != 2:
    sys.exit("STOP --tiles needs --scale 2")


def peak_mb():
    """Peak resident memory of this Blender process so far (macOS ru_maxrss is bytes; Linux is KiB)."""
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / 1e6 if sys.platform == "darwin" else r / 1e3, 1)


def file_mb(p):
    return round(os.path.getsize(p) / 1e6, 2) if os.path.exists(p) else None


T0 = time.time()
sdir = fc.stand_dir(a.stand + ("_snow" if a.snow else ""))
lp = os.path.join(sdir, "layout.json")
if not os.path.exists(lp):
    sys.exit("STOP no layout.json: run stand_layout.py %s%s first" % (a.stand, " --snow" if a.snow else ""))
layout = json.load(open(lp))
MODE = "final" if a.final else "preview"
sc = fl.reset(MODE, samples=a.samples, pct=a.pct, size=fc.PHONE_PX)
a.samples = sc.eevee.taa_render_samples
fl.log("CHECK settings %s: taa %d, volumetric tile %s, volumetric samples %d, shadows %s" % (
    MODE, sc.eevee.taa_render_samples, sc.eevee.volumetric_tile_size, sc.eevee.volumetric_samples, sc.eevee.use_shadows))
S = stand_scene.build(layout, view=a.view, mode=MODE, snow=a.snow, season=a.season, fill=not a.no_fill)
t_build = time.time() - T0
out = fc.stand_dir(os.path.basename(sdir), "look")
stem = "hero" if a.round == 0 else "hero_r%d" % a.round
tag = "" if a.round == 0 else "_r%d" % a.round
path = os.path.join(out, stem + ".png")
# the 1x frame as whole pixels at pct 100 BEFORE rendering: 1179 x 2556 at 50 % renders 589 x 1278 while the camera
# keeps the 1179/2556 aspect, so the 1x and 2x projections differed by 0.66 px (pine_ridge, 30 Oct, anchors FAIL)
W1 = sc.render.resolution_x * sc.render.resolution_percentage // 100
H1 = sc.render.resolution_y * sc.render.resolution_percentage // 100
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W1, H1, 100
t = time.time()
fl.render(path)
t_1x = time.time() - t
mem_1x = peak_mb()
mean, p1, p99 = fl.image_stats(path)
ok = 0.08 < mean < 0.85 and p99 - p1 > 0.25
fl.log("CHECK %s image mean %.3f p1 %.3f p99 %.3f" % ("PASS" if ok else "FAIL", mean, p1, p99))
fl.log("CHECK 1x %d x %d render %.1f s, %.2f MB, peak %.0f MB" % (W1, H1, t_1x, file_mb(path), mem_1x))


# ------------------------------------------------------------------ anchors (same camera, 1x and 2x)
def anchor_points():
    """Where finds can sit in this view, in the view frame (x, y, z): the camera-side foot of every game tree
    (HuntHide.trunk; offset r * 1.4 + 0.12 m toward the camera, as place_mushrooms.py k = 0 [p]), log middles and
    stumps. The game's own finds are placed per run (HuntLayout.placeFind): it projects them with the camera block."""
    gh = S["ground_h"]
    st = layout["stand_layout"]
    cam_xy = (0.0, -0.33)
    pts = []
    for tr_, (x, y, r) in zip(st["trees"], S["game_v"]):
        dx, dy = cam_xy[0] - x, cam_xy[1] - y
        n = math.hypot(dx, dy) or 1.0
        rr = r * 1.4 + 0.12
        fx, fy = x + rr * dx / n, y + rr * dy / n
        pts.append(dict(kind="trunk", id=tr_["id"], tree=tr_["kind"], view_m=[fx, fy, float(gh([fx], [fy])[0])]))
    vp = S["vp"]
    for lg in st["logs"]:
        ax, ay = fc.to_view(lg["ax"], lg["az"], vp)
        bx, by = fc.to_view(lg["bx"], lg["bz"], vp)
        mx, my = (ax + bx) / 2, (ay + by) / 2
        pts.append(dict(kind="log", id=lg.get("id"), view_m=[mx, my, float(gh([mx], [my])[0])]))
    for p in st["props"]:
        if p["kind"] == "stump":
            x, y = fc.to_view(p["x"], p["z"], vp)
            pts.append(dict(kind="stump", id=p["id"], view_m=[x, y, float(gh([x], [y])[0])]))
    return pts


def project(pts, W, H):
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    cam = S["camera"]
    res = []
    for p in pts:
        c = world_to_camera_view(sc, cam, Vector(p["view_m"]))
        res.append((float(c.x), 1.0 - float(c.y), float(c.z), c.x * W, (1.0 - c.y) * H))
    return res


def set_2x():
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 2 * W1, 2 * H1, 100
    try:   # the SAME volumetric tile at 2x (pine_ridge r1, 30 Oct: doubling it 8 -> 16 gave a 2.17-level colour gap,
        # zoom FAIL; the same 8 px tile gave 1.10 levels, PASS)
        tsz = sc.eevee.volumetric_tile_size
        sc.eevee.volumetric_tile_size = tsz
        fl.log("CHECK 2x volumetric tile %s -> %s px" % (tsz, sc.eevee.volumetric_tile_size))
    except Exception as e:  # noqa: BLE001
        fl.log("WARN volumetric tile not scaled:", e)


pts = anchor_points()
P1 = project(pts, W1, H1)
info2 = {}
zoom_mode = "1x only"
if a.scale == 2:
    set_2x()
P2 = project(pts, 2 * W1, 2 * H1)
anchors, worst = [], 0.0
for p, q1, q2 in zip(pts, P1, P2):
    if not (0 <= q1[0] <= 1 and 0 <= q1[1] <= 1 and q1[2] > 0):
        continue
    worst = max(worst, abs(q1[0] - q2[0]), abs(q1[1] - q2[1]), abs(q2[3] - 2 * q1[3]) / (2 * W1), abs(q2[4] - 2 * q1[4]) / (2 * H1))
    anchors.append(dict(p, uv=[round(q1[0], 6), round(q1[1], 6)], depth_m=round(q1[2], 3),
                        px_1x=[round(q1[3], 2), round(q1[4], 2)], px_2x=[round(q2[3], 2), round(q2[4], 2)]))
anchors.sort(key=lambda d: d["depth_m"])
agree = worst * 2 * max(W1, H1) <= 0.5
fl.log("CHECK %s anchors %d in view, 1x vs 2x worst %.2e (%.2f px at 2x)" % (
    "PASS" if agree else "FAIL", len(anchors), worst, worst * 2 * max(W1, H1)))
cam = S["camera"]
ap_path = os.path.join(out, "anchors.json")
try:
    allv = json.load(open(ap_path))
except Exception:  # noqa: BLE001
    allv = {}
allv.setdefault("about", "Per view: the finds' ground anchor points (where a mushroom sits), from the same camera at "
                         "1x and 2x. uv = normalised 0-1, top-left origin; px_1x / px_2x = pixels. Game (x, z) -> view "
                         "frame: ffs_common.to_view with the viewpoint; then the camera block.")
allv.setdefault("views", {})[str(a.view)] = dict(
    stand=layout["stand"], snow=a.snow, round=a.round, size_1x=[W1, H1], size_2x=[2 * W1, 2 * H1], agree=agree,
    viewpoint=dict((k, S["vp"][k]) for k in ("x", "z", "yaw")),
    camera=dict(location=list(cam.location), rotation_euler=list(cam.rotation_euler), lens_mm=cam.data.lens,
                sensor_fit=cam.data.sensor_fit, sensor_height_mm=cam.data.sensor_height, shift_y=cam.data.shift_y,
                pose=fc.VIEW_POSE),
    anchors=anchors)
json.dump(allv, open(ap_path, "w"), indent=1)

# ------------------------------------------------------------------ the 2x render (same scene, nothing rebuilt)
if a.scale == 2 and not a.tiles:
    p2 = os.path.join(out, stem + "_2x.png")
    t = time.time()
    fl.render(p2)
    info2 = dict(image_2x=p2, render_s_2x=round(time.time() - t, 1), png_mb_2x=file_mb(p2), peak_mb_2x=peak_mb())
    zoom_mode = "full2x"
    m2 = fl.image_stats(p2)
    fl.log("CHECK 2x %d x %d render %.1f s, %.2f MB, peak %.0f MB, mean %.3f" % (
        2 * W1, 2 * H1, info2["render_s_2x"], info2["png_mb_2x"], info2["peak_mb_2x"], m2[0]))
elif a.scale == 2:
    C, R = (int(v) for v in a.tiles.lower().split("x"))
    W2, H2 = 2 * W1, 2 * H1
    reg = [float(v) for v in a.tile_region.split(",")] if a.tile_region else [0, 0, 1, 1]
    tdir = os.path.join(out, "tiles_2x" + tag)
    os.makedirs(tdir, exist_ok=True)
    sc.render.use_border, sc.render.use_crop_to_border = True, True
    tiles, t = [], time.time()
    OV = a.tile_overlap

    def png_ok(p, w, h):
        """A whole PNG of w x h (signature, IHDR size, IEND last): a killed write has no IEND (pano_2x.py)."""
        import struct
        try:
            if os.path.getsize(p) < 60:
                return False
            with open(p, "rb") as f:
                head = f.read(24)
                f.seek(-12, 2)
                tail = f.read(12)
            return (head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR"
                    and struct.unpack(">II", head[16:24]) == (w, h) and tail[4:8] == b"IEND")
        except OSError:
            return False

    # +0.25 px off a pixel line on inner edges (pano_2x.py: the float32 border can land a hair under and lose a pixel)
    q = lambda v, N: 0.0 if v <= 0 else 1.0 if v >= N else ((v + 0.25) / N if OV else v / N)  # noqa: E731
    for r in range(R):
        for c in range(C):
            cx0, cx1 = W2 * c // C, W2 * (c + 1) // C
            cy0, cy1 = H2 * r // R, H2 * (r + 1) // R
            if cx1 / W2 <= reg[0] or cx0 / W2 >= reg[2] or cy1 / H2 <= reg[1] or cy0 / H2 >= reg[3]:
                continue
            x0, x1, y0, y1 = max(0, cx0 - OV), min(W2, cx1 + OV), max(0, cy0 - OV), min(H2, cy1 + OV)
            sc.render.border_min_x, sc.render.border_max_x = q(x0, W2), q(x1, W2)
            sc.render.border_min_y, sc.render.border_max_y = q(H2 - y1, H2), q(H2 - y0, H2)   # Blender: bottom-left
            tp = os.path.join(tdir, "tile_c%d_r%d.png" % (c, r))
            tt = time.time()
            if OV and png_ok(tp, x1 - x0, y1 - y0):
                fl.log("CHECK tile kept (already whole on disk)", os.path.basename(tp))
            elif OV:
                part = tp[:-4] + ".part.png"
                fl.render(part)
                if not png_ok(part, x1 - x0, y1 - y0):
                    sys.exit("STOP tile %s did not write a whole %d x %d png" % (part, x1 - x0, y1 - y0))
                os.replace(part, tp)
                fl.log("CHECK tile rendered %s %.0f s" % (os.path.basename(tp), time.time() - tt))
            else:
                fl.render(tp)
            tiles.append(dict(file=os.path.basename(tp), box=[x0, y0, x1, y1], core=[cx0, cy0, cx1, cy1],
                              render_s=round(time.time() - tt, 1), png_mb=file_mb(tp)))
    sc.render.use_border = False
    json.dump(dict(size_2x=[W2, H2], grid=[C, R], region=reg, overlap_px=OV, tiles=tiles),
              open(os.path.join(tdir, "tiles.json"), "w"), indent=1)
    info2 = dict(tiles_2x=tdir, render_s_2x=round(time.time() - t, 1), png_mb_2x=round(sum(x["png_mb"] for x in tiles), 2),
                 peak_mb_2x=peak_mb(), tiles_rendered=len(tiles))
    zoom_mode = "tiles%dx%d" % (C, R)
    fl.log("CHECK 2x tiles %s: %d tiles, %.1f s, %.2f MB, peak %.0f MB" % (
        a.tiles, len(tiles), info2["render_s_2x"], info2["png_mb_2x"], info2["peak_mb_2x"]))

zoom = {}
if a.scale == 2 and a.tiles and a.tile_overlap:
    fl.log("CHECK zoom check left to the caller (overlap tiles: it needs the stitched 2x)")
elif a.scale == 2:
    try:
        import zoom_check
        zoom = zoom_check.run(path, two=info2.get("image_2x"), tiles=info2.get("tiles_2x"), anchors=ap_path,
                              view=a.view, anchor=a.zoom_anchor, out=os.path.join(out, "zoom" + tag))
    except Exception as e:  # noqa: BLE001
        fl.log("CHECK FAIL zoom check did not run:", repr(e))

json.dump(dict(stand=a.stand, view=a.view, snow=a.snow, season=a.season, samples=a.samples, pct=a.pct, image=path,
               size_1x=[W1, H1], render_s_1x=round(t_1x, 1), png_mb_1x=file_mb(path), peak_mb_1x=mem_1x,
               scale=a.scale, zoom_mode=zoom_mode, anchors=ap_path, anchors_agree=agree, zoom=zoom.get("verdict"),
               build_s=round(t_build, 1), total_s=round(time.time() - T0, 1), mean=mean, p1=p1, p99=p99, ok=ok, **info2),
          open(os.path.join(out, "look%s.json" % tag), "w"), indent=1)
fl.log("CHECK build %.1f s, total %.1f s, zoom mode %s" % (t_build, time.time() - T0, zoom_mode))
fl.done(out)
