"""Queued after the Nordic stand gate (Luke, 30 Oct zoom): the Spruce and moss panorama in today's test build, re-rendered at
2x with the same seed and settings, then zoom_check.py against the 1x render.
  PANO=1 PASSES=plate,pano_day zsh run_heavy.zsh pano2x pano_2x.py -- <abs out dir> final
       (env PANO2X_TILES=2 = each cube face as 2 x 2 border tiles: the fallback if a full 2x face is too heavy;
        PANO2X_OVERLAP=128 = each tile oversized by 128 px into its neighbours, same seed and settings, so
        pano_2x_stitch.py can cross-fade the joins: the fix for the 1.92x tile seam of 30 Oct;
        PANO2X_TILES=3 = 3 x 3 tiles, lighter per render; the grid is recorded per face in its tiles.json;
        PANO2X_FACES=right,back = render only these day faces (one Blender process per face keeps swap down);
        resumable: a tile png that already exists, is a whole PNG and has its box's size is kept, not re-rendered;
        each tile is rendered to tile_*.part.png and renamed when written, so a killed run leaves no half tile)
Art/forest/ is read only, so this runs Art/forest/f1-pano/crisp_forest_pano.py UNCHANGED on disk: it reads its text,
makes exactly these substitutions (each must hit once, else STOP) and runs it under its own path:
  W_PX, H_PX x2 (the plate), PANO_FACE_PX x2 (the faces; depth faces stay at their own 2x factor of the face), the
  volumetric tile size x2 (the fog grid is in pixels: same grid over the frame [p]), and (PANO2X_TILES) each face render
  through border tiles. Seeds, trees, light, fog, materials and samples are the script's own. Out: <out>/plate_day.png,
  <out>/pano_faces/day_<face>.png (or day_<face>_tiles/ + tiles.json), the script's render_done.json, then DONE.
Measure 1x vs 2x with zoom_check.py --one <1x> --two <2x> (SKILL.md, after the gate)."""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ffs_common as fc  # noqa: E402

SRC = os.path.join(fc.APP, "Art", "forest", "f1-pano", "crisp_forest_pano.py")
os.environ.setdefault("BLENDER_HELPERS", fc.BLENDER_RENDER)   # crisp_forest_pano imports pr_scatter etc. from there
SCALE = int(os.environ.get("PANO2X_SCALE", "2"))
TILES = int(os.environ.get("PANO2X_TILES", "0"))
OVERLAP = int(os.environ.get("PANO2X_OVERLAP", "0"))     # px at render size added on each inner tile side
ALL_FACES = ["front", "right", "back", "left", "down"]
FACES = [f.strip() for f in os.environ.get("PANO2X_FACES", "").split(",") if f.strip()]
if any(f not in ALL_FACES for f in FACES):
    sys.exit("STOP PANO2X_FACES=%s: faces are %s" % (",".join(FACES), ",".join(ALL_FACES)))
if os.environ.get("PANO") != "1":
    sys.exit("STOP set PANO=1 (the panorama passes are off without it)")
code = open(SRC).read()
SUBS = [
    ("W_PX, H_PX = 1179, 2556", "W_PX, H_PX = 1179 * %d, 2556 * %d" % (SCALE, SCALE)),
    ("PANO_FACE_PX = 5483 ", "PANO_FACE_PX = 5483 * %d " % SCALE),
    ('("volumetric_tile_size", "8" if MODE == "preview" else "4")',
     '("volumetric_tile_size", str(min(16, %d * (8 if MODE == "preview" else 4))))' % SCALE),
]
if FACES:
    SUBS.append(('PASS_SECONDS[ps] = pano_pass("day", SAMPLES, PCT)',
                 'PASS_SECONDS[ps] = pano_pass("day", SAMPLES, PCT, faces=%r)' % FACES))
if TILES:
    SUBS.append(('        bpy.ops.render.render(write_still=True)\n        log("CHECK pano face"',
                 '        _ffs_tiled(sc, sc.render.filepath)\n        log("CHECK pano face"'))
for old, new in SUBS:
    n = code.count(old)
    if n != 1:
        sys.exit("STOP crisp_forest_pano.py changed: %r found %d times (want 1); update pano_2x.py" % (old, n))
    code = code.replace(old, new)

PRELUDE = '''
def _ffs_png_ok(p, w, h):
    """A whole PNG of w x h: signature, IHDR size, IEND as the last chunk (a killed write has no IEND)."""
    import os as _o, struct as _s
    try:
        if _o.path.getsize(p) < 60:
            return False
        with open(p, "rb") as f:
            head = f.read(24)
            f.seek(-12, 2)
            tail = f.read(12)
        return (head[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10]) and head[12:16] == b"IHDR"
                and _s.unpack(">II", head[16:24]) == (w, h) and tail[4:8] == b"IEND")
    except OSError:
        return False


def _ffs_tiled(sc, path, n=%d, ov=%d):
    """One face as n x n border tiles (top-left origin in tiles.json, Blender's border is bottom-left). ov > 0: each tile's
    rendered box reaches ov px past every inner edge (core = the plain tile, box = what was rendered). A tile already on
    disk whole and of the right size is kept (resume); new tiles go to .part.png and are renamed once written."""
    import bpy as _b, json as _j, os as _o, time as _t
    W = sc.render.resolution_x * sc.render.resolution_percentage // 100
    H = sc.render.resolution_y * sc.render.resolution_percentage // 100
    d = path[:-4] + "_tiles"
    _o.makedirs(d, exist_ok=True)
    sc.render.use_border, sc.render.use_crop_to_border = True, True
    tiles = []
    for r in range(n):
        for c in range(n):
            cx0, cx1, cy0, cy1 = W * c // n, W * (c + 1) // n, H * r // n, H * (r + 1) // n
            x0, x1, y0, y1 = max(0, cx0 - ov), min(W, cx1 + ov), max(0, cy0 - ov), min(H, cy1 + ov)
            # +0.25 px off a pixel line (inner edges only): Blender's border is float32 x size, so an exact
            # 5611/10966 can land a hair under and lose a pixel whether it truncates or rounds
            q = lambda v, N: 0.0 if v <= 0 else 1.0 if v >= N else (v + 0.25) / N
            sc.render.border_min_x, sc.render.border_max_x = q(x0, W), q(x1, W)
            sc.render.border_min_y, sc.render.border_max_y = q(H - y1, H), q(H - y0, H)
            name = "tile_c%%d_r%%d.png" %% (c, r)
            fin = _o.path.join(d, name)
            tiles.append(dict(file=name, box=[x0, y0, x1, y1], core=[cx0, cy0, cx1, cy1]))
            if _ffs_png_ok(fin, x1 - x0, y1 - y0):
                print("CHECK pano tile kept (already whole on disk)", _o.path.basename(d), name, flush=True)
                continue
            part = fin[:-4] + ".part.png"
            sc.render.filepath = part
            t = _t.time()
            _b.ops.render.render(write_still=True)
            if not _ffs_png_ok(part, x1 - x0, y1 - y0):
                raise SystemExit("STOP tile %%s did not write a whole %%d x %%d png" %% (part, x1 - x0, y1 - y0))
            _o.replace(part, fin)
            print("CHECK pano tile rendered", _o.path.basename(d), name, "%%.0fs" %% (_t.time() - t), flush=True)
    sc.render.use_border = False
    sc.render.filepath = path
    _j.dump(dict(size_2x=[W, H], grid=[n, n], tiles_per_face=n * n, region=[0, 0, 1, 1], overlap_px=ov, tiles=tiles),
            open(_o.path.join(d, "tiles.json"), "w"), indent=1)
''' % (TILES, OVERLAP)

if os.environ.get("PANO2X_DRY") == "1":     # smoke.zsh: the substitutions still hit and the result compiles
    compile(PRELUDE + code, SRC, "exec")
    print("PASS pano_2x substitutions (%d) hit once each and compile" % len(SUBS))
    sys.exit(0)
T0 = time.time()
print("CHECK pano 2x: scale %d, tiles %s, overlap %d px, faces %s, source %s (unchanged on disk)" % (
    SCALE, "%d x %d" % (TILES, TILES) if TILES else "off", OVERLAP, ",".join(FACES) or "all", SRC), flush=True)
g = {"__name__": "__main__", "__file__": SRC}
exec(compile(PRELUDE + code, SRC, "exec"), g)
out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
print("CHECK pano 2x total %.0f s" % (time.time() - T0), flush=True)
open(os.path.join(out, "DONE"), "w").write("ok\n")
print("FFS_DONE", flush=True)
