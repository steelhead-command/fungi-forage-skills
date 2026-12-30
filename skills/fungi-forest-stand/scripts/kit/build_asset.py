"""Build one kit asset: every variant at LOD 0/1/2 as its own collection at the origin (Art/forest/kit/<asset>/
<asset>.blend), then the preview: the variants at the distance the game sees them on the pano's moss patch under the
pano's day light and fog, with LOD 1/2 copies behind in the haze, plus one closer view; preview.png = both side by
side (night-run-mini/forest-kit/<asset>/), stats.json beside it.
  zsh run_heavy.zsh kit-<asset> kit/build_asset.py -- <asset> [--samples 64] [--scale 1.0] [--tag r1] [--no-blend]
"""
import argparse
import importlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit_common as kc  # noqa: E402

bpy = kc.bpy
ap = argparse.ArgumentParser()
ap.add_argument("asset")
ap.add_argument("--samples", type=int, default=64)
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--tag", default="")
ap.add_argument("--no-blend", action="store_true")
ap.add_argument("--views", default="game,close")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
M = importlib.import_module(a.asset)
PV = M.PREVIEW
t0 = time.time()

sc = kc.preview_scene(a.samples, PV["game"]["size"])
ART = os.path.join(kc.KIT_ART, a.asset)
OUT = os.path.join(kc.NIGHT, a.asset)
os.makedirs(ART, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

barks = kc.bark_sets()
mats = M.materials(barks)
protos = {q: M.protos(q) for q in (0, 1, 2)}

# ---- the kit: variant x LOD collections at the origin (excluded from the view layer, used through instances)
stats = dict(asset=a.asset, variants={})
KIT = {}
for var in M.VARIANTS:
    for lod in (0, 1, 2):
        cname = f"{a.asset}_{var}_lod{lod}"
        c = bpy.data.collections.new(cname)
        sc.collection.children.link(c)
        bpy.context.view_layer.layer_collection.children[c.name].exclude = True
        T = M.build(cname, var, lod)
        T.build(c, mats, {k: protos[lod][k] if isinstance(protos[lod], dict) else protos[lod] for k in T.fol})
        KIT[(var, lod)] = c
        stats["variants"].setdefault(var, {})[f"lod{lod}"] = dict(tris=T.tris, wood_tris=T.wood_tris, foliage_instances=T.n_fol)
        kc.log(f"CHECK kit {cname} tris {T.tris} wood {T.wood_tris} foliage {T.n_fol}")
kc.log(f"CHECK kit built {time.time() - t0:.1f}s peak {kc.peak_mb():.0f} MB")
if not a.no_blend:
    p = os.path.join(ART, f"{a.asset}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=p, compress=True, relative_remap=True)
    kc.log("CHECK wrote", p, f"{os.path.getsize(p) / 1e6:.1f} MB")

# ---- the preview scene
PREV = bpy.data.collections.new("PREVIEW")
sc.collection.children.link(PREV)
xy = [(r[1], r[2]) for r in PV["hero"]]
# ground assets (ground_kit.py): many small placed copies, so no trunk mounds, no stock plants, a gentler patch;
# hero / back rows may carry (.., yaw, scale) [p]
ground, height = kc.ground_patch(PREV, R=80.0, seed=3, trees_xy=xy if PV.get("mounds", True) else (),
                                 plants=PV.get("plants", True), amp=PV.get("amp", 1.0), moss_kw=PV.get("moss_kw"),
                                 litter_cut=PV.get("litter_cut", 0.45))
SINK = PV.get("sink", 0.04)
if PV.get("photo_ground"):   # ground assets: Luke's own moss-floor photo maps on the patch (ground_kit.photo_ground)
    import ground_kit
    ground_kit.photo_ground(ground)


def place(var, lod, x, y, name, rz=0.0, s=1.0):
    e = bpy.data.objects.new(name, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = KIT[(var, lod)]
    import numpy as np
    e.location = (x, y, float(height(np.array([x]), np.array([y]))[0]) - SINK)
    e.rotation_euler = (0.0, 0.0, rz)
    e.scale = (s, s, s)
    PREV.objects.link(e)


for i, (var, x, y, *rs) in enumerate(PV["hero"]):
    place(var, 0, x, y, f"hero_{var}_{i}", *rs)
for i, (var, lod, x, y, *rs) in enumerate(PV["back"]):
    place(var, lod, x, y, f"back_{var}_lod{lod}_{i}", *rs)
if hasattr(M, "dress"):   # a module's extra preview dressing (e.g. rocks under lichen) [p]
    M.dress(PREV, height)

cams = {k: kc.camera(f"cam_{k}", PV[k]["loc"], PV[k]["target"], PV[k]["lens"]) for k in ("game", "close")}
kc.light_and_fog(cams["game"], PV.get("fog", 0.006), PV.get("far", 0.0))
times = {}
paths = []
tag = ("_" + a.tag) if a.tag else ""
for k in a.views.split(","):
    w, h = PV[k]["size"]
    sc.render.resolution_x, sc.render.resolution_y = int(w * a.scale), int(h * a.scale)
    p = os.path.join(OUT, f"view_{k}{tag}.png")
    times[k] = round(kc.render_to(p, cams[k]), 1)
    paths.append(p)
if len(paths) == 2:
    kc.compose(os.path.join(OUT, f"preview{tag}.png"), paths)
stats.update(render_s=times, samples=a.samples, scale=a.scale, peak_mb=round(kc.peak_mb()), total_s=round(time.time() - t0, 1),
             blend=os.path.join(ART, f"{a.asset}.blend"))
json.dump(stats, open(os.path.join(OUT, f"stats{tag}.json"), "w"), indent=1)
kc.log("CHECK stats", json.dumps(stats))
kc.log("FFS_DONE")
