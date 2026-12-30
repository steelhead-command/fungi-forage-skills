"""floor_fill: one shared step for every gen2 stand scene (31 Oct 2026, MacBook: "fill the floor BETWEEN find spots").
Active only with env FFS_FLOOR_FILL=1 (the day look tests stay as they were). After the scene's own build it scatters
that stand's field-layer cover (from the stand's own photos, kit assets + the pano's heather / grass prototypes) over
the floor seen in the hunt frame, and keeps a clear patch (FFS_FILL_CLEAR m, default 1.2, a little ragged) around
EVERY find anchor of EVERY view of the stand (the game's views, not just the one rendered): per view, each game
tree's camera-side foot (look_test.anchor_points, r * 1.4 + 0.12) and its far-side foot (HuntLayout .trunk hide,
r + 0.2), each log's middle, each stump. Trunks, logs and the scene's keep_out (creek / pool) are left free too.
Memory: LOD by distance, total capped at FFS_FILL_MAX (default 1400) instances [p].
Use from a gen2 scene, after its own pl.build wrap and before runpy:
    import floor_fill; floor_fill.install(pl, kit, _POS[, keep_out=fn(x, y) -> bool][, low_zone=fn(x, y) -> bool])
All numbers are drawing choices [p]; the cover kinds per stand are what the stand's photos show (gen2 docstrings,
LESSONS: pine_ridge eye_level_04/05, birch_slope r1, broadleaf_pocket floor_45_05, silver fir / Cascade gen2 notes)."""
import math
import os
import random

import numpy as np

import ffs_common as fc
import forest_lib as fl

bpy = fl.bpy
ON = os.environ.get("FFS_FLOOR_FILL") == "1"
CLEAR_R = float(os.environ.get("FFS_FILL_CLEAR", "1.2"))
MAX_N = int(os.environ.get("FFS_FILL_MAX", "1400"))
CAM = (0.0, -0.33)

# cover kinds per stand: (weight, asset, variants, scale range, xy stretch, z stretch). "@src_x" = a pano prototype
# collection (heather = src_shrub children 7-9, grass = src_grass 0-2), instanced on points (cheap) [p all]
_HUCK = (0.0, "bilberry", "AC", (1.0, 1.4), 1.0, 1.0)
_SALAL = (0.0, "bilberry", "B", (1.5, 1.9), 1.0, 1.0)
_SWORD = (0.0, "ferns", "C", (0.85, 1.25), 0.78, 1.35)
_OXALIS = (0.0, "wood_sorrel", "AC", (1.2, 1.6), 1.0, 1.0)
_SEED = (0.0, "pacific_silver_fir", "B", (0.05, 0.11), 1.0, 1.0)   # smoke test: 0.09-0.2 read as 1-2 m young firs [p]


def _w(w, e):
    return (w,) + e[1:]


CASCADE = [_w(0.36, _SWORD), _w(0.2, _SALAL), _w(0.2, _HUCK), _w(0.24, _OXALIS)]
FIR = [_w(0.6, (0, "bilberry", "ABC", (1.3, 1.9), 1.0, 1.0)), _w(0.15, _SEED), (0.25, "ferns", "AC", (0.8, 1.1), 1.0, 1.0)]
PROFILES = {
    "pine_ridge": [(0.7, "bilberry", "ABC", (0.8, 1.25), 1.0, 1.0), (0.15, "@src_shrub", (7, 8, 9), (0.7, 1.1), 1.0, 1.0),
                   (0.15, "lichen", "A", (0.9, 1.3), 1.0, 0.55)],   # test 1: heather 0.35 = a brown strip again (LESSONS) [p]
    "birch_slope": [(0.5, "@src_grass", (0, 1, 2), (1.1, 1.7), 1.0, 1.0), (0.4, "bilberry", "ABC", (1.1, 1.6), 1.0, 1.0),
                    (0.1, "ferns", "A", (0.8, 1.1), 1.0, 1.0)],
    "broadleaf_pocket": [(0.5, "leaf_litter", None, (1.0, 1.6), 1.0, 1.0), (0.15, "beech", "D", (0.1, 0.2), 1.0, 1.0),   # photos: almost no field layer
                         (0.15, "ferns", "AC", (0.7, 1.0), 1.0, 1.0), (0.2, "@src_grass", (0, 1, 2), (0.9, 1.3), 1.0, 1.0)],
    "silver_fir_slope": FIR,
    "noble_fir_stand": [_w(0.45, FIR[0]), _w(0.12, _SEED), (0.43, "ferns", "AC", (0.85, 1.2), 1.0, 1.0)],
    "snowmelt_hollow": [_w(0.4, FIR[0]), _w(0.15, _SEED), (0.45, "@src_grass", (0, 1, 2), (1.0, 1.5), 1.0, 1.0)],
    "douglas_fir_stand": CASCADE,
    "chanterelle_slope": CASCADE,
    "alder_creek": [_w(0.4, _SWORD), _w(0.15, _SALAL), _w(0.15, _HUCK), _w(0.3, _OXALIS)],
}


def anchors_all_views(layout, vp):
    """every find anchor of every game view of the stand, in THIS view's frame (x, y)"""
    st = layout["stand_layout"]
    out = []
    for w in st["viewpoints"]:
        sy, cy = math.sin(w["yaw"]), math.cos(w["yaw"])
        cgx = w["x"] + CAM[0] * cy + CAM[1] * sy      # that view's camera in game (x, z): to_view inverted
        cgz = w["z"] - CAM[0] * sy + CAM[1] * cy
        for t in st["trees"]:
            dx, dz = cgx - t["x"], cgz - t["z"]
            n = math.hypot(dx, dz) or 1.0
            for off in (t["r"] * 1.4 + 0.12, -(t["r"] + 0.2)):     # camera-side foot, behind-the-trunk hide
                out.append(fc.to_view(t["x"] + off * dx / n, t["z"] + off * dz / n, vp))
    for lg in st["logs"]:
        out.append(fc.to_view((lg["ax"] + lg["bx"]) / 2, (lg["az"] + lg["bz"]) / 2, vp))
    for p in st["props"]:
        if p["kind"] == "stump":
            out.append(fc.to_view(p["x"], p["z"], vp))
    return np.array(out, float).reshape(-1, 2)


def _kit_coll(kit, asset, var, lod):
    d = kit(asset)
    vs = [v for v in (var or sorted(d)) if v in d] or sorted(d)
    return d, vs


LOW = ("wood_sorrel", "lichen", "@src_grass", "leaf_litter")   # low herbs only, where the scene wants a clear sight line


def fill(R, layout, view, kit, trees, keep_out=None, low_zone=None):
    stand = layout["stand"]
    prof = PROFILES.get(stand)
    if not prof:
        fl.log("FLAG floor_fill: no profile for %s" % stand)
        return
    vp, gh = R["vp"], R["ground_h"]
    coll = R.get("coll") or bpy.data.collections["STAND"]
    st = layout["stand_layout"]
    A = anchors_all_views(layout, vp)
    T = np.array([(x, y, r) for x, y, r in list(trees) + list(R.get("game_v", []))], float).reshape(-1, 3)
    logs = [(np.array(fc.to_view(l["ax"], l["az"], vp)), np.array(fc.to_view(l["bx"], l["bz"], vp)), l["r"]) for l in st["logs"]]
    rng = np.random.RandomState(4100 + view)
    nz1, nz2, nz3, nz4 = fl.Noise2(4101), fl.Noise2(4102), fl.Noise2(4103), fl.Noise2(4104)
    # candidates: a jittered grid over the floor seen in the hunt frame (half width ~0.26 (y + 0.33), chanterelle trap)
    P = []
    y = 1.0
    while y < 38.0:
        step = 0.18 + 0.014 * y
        hw = 0.26 * (y + 0.33) * 1.12 + 0.3
        xs = np.arange(-hw, hw, step)
        P.append(np.c_[xs + rng.uniform(-0.45, 0.45, len(xs)) * step, np.full(len(xs), y) + rng.uniform(-0.45, 0.45, len(xs)) * step])
        y += step
    P = np.concatenate(P)
    x, y = P[:, 0], P[:, 1]
    # patchy cover: dense clumps with gaps, not an even lawn [p]
    m = nz1(x / 2.2, y / 2.2) + 0.35 * nz2(x / 0.7, y / 0.7)
    ok = rng.random_sample(len(x)) < np.clip((m + 0.18) / 0.3, 0, 1) * 0.9
    # clear patch around every anchor of every view, edge ragged 0.85-1.15 x [p]
    rad = CLEAR_R * (0.85 + 0.3 * rng.random_sample(len(x)))
    dmin = np.full(len(x), 1e9)
    for ax_, ay_ in A:
        dmin = np.minimum(dmin, np.hypot(x - ax_, y - ay_))
    ok &= dmin > rad
    for tx, ty, tr in T:
        ok &= np.hypot(x - tx, y - ty) > tr * 1.5 + 0.25
    for a, b, r in logs:
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1)
        ok &= np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]) > r + 0.25
    for p in st["props"]:
        if p["kind"] in ("stump", "stone"):
            sx, sy = fc.to_view(p["x"], p["z"], vp)
            ok &= np.hypot(x - sx, y - sy) > 0.45 + 0.6 * p.get("size", 0.4)
    if keep_out is not None:
        ok &= ~np.array([bool(keep_out(a, b)) for a, b in zip(x, y)])
    x, y, dmin = x[ok], y[ok], dmin[ok]
    if len(x) > MAX_N:   # memory cap: thin evenly [p]
        k = np.sort(rng.choice(len(x), MAX_N, replace=False))
        x, y, dmin = x[k], y[k], dmin[k]
    # species: clumped by a slow noise + a little random, on the profile's cumulative weights [p]
    w = np.array([e[0] for e in prof], float)
    cw = np.cumsum(w / w.sum())
    u = np.clip(0.5 + 0.42 * nz3(x / 3.0, y / 3.0) / 0.7 + rng.uniform(-0.2, 0.2, len(x)), 0, 0.9999)
    u = (np.argsort(np.argsort(u)) + 0.5) / max(len(u), 1)   # ranks: clumped but the weights hold (smoke: the middle kind won) [p]
    kind = np.searchsorted(cw, u)
    if low_zone is not None:   # alder_creek test 1: the floor before the creek stayed bare -> low herbs there [p]
        low = [i for i, e in enumerate(prof) if e[1] in LOW]
        lz = np.array([bool(low_zone(a, b)) for a, b in zip(x, y)])
        kind = np.where(lz, low[0] if low else -1, kind)
    z = gh(x, y)
    dist = np.hypot(x - CAM[0], y - CAM[1])
    # near the camera smaller (pine_ridge test 1: kit clumps at 1-3 m read as a waist-high hedge), far a little larger
    # so the far floor still reads [p]
    grow = np.clip(0.55 + 0.04 * dist, 0.55, 1.0) * (1.0 + 0.012 * np.maximum(dist - 8.0, 0))
    counts = {}
    nmax = 0
    for ki, (wt, asset, var, srng, sxy, sz) in enumerate(prof):
        sel = np.where(kind == ki)[0]
        if not len(sel):
            continue
        s = rng.uniform(*srng, len(sel)) * grow[sel]
        if asset.startswith("@"):
            src = bpy.data.collections.get(asset[1:])
            if src is None or not len(src.objects):
                fl.log("WARN floor_fill: no prototype collection %s" % asset)
                continue
            vv = np.array([v for v in var if v < len(src.objects)] or [0])
            eul = np.c_[rng.uniform(-0.12, 0.12, len(sel)), rng.uniform(-0.12, 0.12, len(sel)), rng.uniform(0, 6.28, len(sel))]
            fl.ck.instances("fill_%s" % asset[1:], np.c_[x[sel], y[sel], z[sel] - 0.02], eul, s, vv[rng.randint(0, len(vv), len(sel))], src, coll)
            counts[asset] = len(sel)
            continue
        try:
            d, vs = _kit_coll(kit, asset, var, 0)
        except Exception as e:  # noqa: BLE001
            fl.log("WARN floor_fill: kit %s not loaded: %s" % (asset, e))
            continue
        for j, i in enumerate(sel):
            v = vs[rng.randint(len(vs))]
            lods = sorted(d[v])
            want = 0 if dist[i] < 5.0 else (1 if dist[i] < 16.0 else 2)
            lod = min(lods, key=lambda l_: (abs(l_ - want), l_))
            e = bpy.data.objects.new("fill_%s_%d" % (asset, j), None)
            e.instance_type = "COLLECTION"
            e.instance_collection = d[v][lod]
            e.location = (float(x[i]), float(y[i]), float(z[i]) - 0.02)
            e.rotation_euler = (0.0, 0.0, float(rng.uniform(0, 6.283)))
            e.scale = (s[j] * sxy, s[j] * sxy, s[j] * sz)
            coll.objects.link(e)
        counts[asset] = counts.get(asset, 0) + len(sel)
    nmax = sum(counts.values())
    fl.log("CHECK floor_fill %s view %d: %d placed %s; clear %.2f m around %d anchors from %d views (nearest fill %.2f m); cap %d" % (
        stand, view, nmax, counts, CLEAR_R, len(A), len(st["viewpoints"]), float(dmin.min()) if len(dmin) else -1, MAX_N))


def install(pl, kit, trees, keep_out=None, low_zone=None):
    """wrap pl.build (already the scene's kit_build): fill after it, only with FFS_FLOOR_FILL=1"""
    if not ON:
        return
    prev = pl.build

    def build(layout, view=0, **kw):
        R = prev(layout, view=view, **kw)
        try:   # a fill error must never stop a night render: the scene renders without it, FLAGged
            fill(R, layout, view, kit, trees, keep_out, low_zone)
        except Exception as e:  # noqa: BLE001
            fl.log("FLAG floor_fill failed, scene rendered without it: %r" % (e,))
        return R
    pl.build = build
