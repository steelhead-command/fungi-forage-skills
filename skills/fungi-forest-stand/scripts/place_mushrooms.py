"""Step 7: 2-3 of the builder's 3D mushrooms placed in the stand, one close shot -> look/close.png.
  zsh run_heavy.zsh close-<stand> place_mushrooms.py -- <stand> [--view 0] [--ids a,b,c] [--snow] [--samples 32]
Rebuilds the stand (stand_scene.build, same seed as the look test), imports each Art/finds3d/<id>/<id>.usdz, sizes it to
its plan's sourced cap diameter (plan.json target_cm.cap_d; the USDZ's own units are not trusted), and stands the finds
at the foot of the nearest in-view game tree on the camera side, sunk a little into the litter, the way finds hide by
trunks in the game (HuntHide.trunk). Their materials come from the builder's own lights._mat (the stills' maps), so the
mushrooms are shown as built, not fixed. Close camera: 1024 x 1024 [p], ~20 deg down, 50 mm, f/4 depth of field [p].
Default ids: the zone's species that have a model, else any with a model (first 3). Prints CHECK lines."""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ffs_common as fc  # noqa: E402
import forest_lib as fl  # noqa: E402
import stand_scene  # noqa: E402

bpy = fl.bpy
from mathutils import Vector  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("stand")
ap.add_argument("--view", type=int, default=0)
ap.add_argument("--ids", default="")
ap.add_argument("--snow", action="store_true")
ap.add_argument("--samples", type=int, default=32)
a = ap.parse_args(argv)

key = a.stand + ("_snow" if a.snow else "")
layout = json.load(open(os.path.join(fc.stand_dir(key), "layout.json")))
have = sorted(d for d in os.listdir(fc.FINDS3D) if os.path.exists(os.path.join(fc.FINDS3D, d, d + ".usdz")))
ids = [i for i in a.ids.split(",") if i] or ([s["id"] for s in layout["species"] if s["id"] in have] or have)[:3]
ids = [i for i in ids if i in have][:3]
if len(ids) < 2:
    print("FLAG fewer than 2 mushroom models available (%s): placing what there is" % ids)
fl.reset("preview", samples=a.samples, pct=100, size=(1024, 1024))
S = stand_scene.build(layout, view=a.view, mode="final", snow=a.snow)
gh = S["ground_h"]

# the nearest game tree in front of the camera, a little to one side
cands = sorted((t for t in S["game_v"] if 1.5 < t[1] < 16 and abs(t[0]) < 0.6 * t[1]), key=lambda t: t[1])  # [p] pine_ridge v0: nearest host 10 m
tx, ty, tr_ = cands[0] if cands else (0.4, 3.0, 0.2)
fl.log("CHECK host trunk at view (%.2f, %.2f) r %.2f%s" % (tx, ty, tr_, "" if cands else " (none in view: open ground)"))

sys.path.insert(0, os.path.join(fc.APP, ".claude", "skills", "fungi-mushroom-builder", "scripts"))
try:
    import lights  # the builder's own still materials
except Exception as e:  # noqa: BLE001
    lights = None
    fl.log("WARN builder lights.py not importable, plain colour-map materials:", e)


def plain_tex_mat(name, folder, sp):
    m, nt, bs = fl.new_mat(name)
    p = os.path.join(folder, sp + "_colour.png")
    if os.path.exists(p):
        uv = nt.nodes.new("ShaderNodeUVMap")
        uv.uv_map = "st"
        im = nt.nodes.new("ShaderNodeTexImage")
        im.image = bpy.data.images.load(p)
        nt.links.new(uv.outputs["UV"], im.inputs["Vector"])
        nt.links.new(im.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.6
    return m


placed = []
for k, sp in enumerate(ids):
    folder = os.path.join(fc.FINDS3D, sp)
    plan = json.load(open(os.path.join(folder, "plan.json"))) if os.path.exists(os.path.join(folder, "plan.json")) else {}
    cap_m = (plan.get("target_cm", {}).get("cap_d") or 5.0) / 100.0
    before = set(bpy.data.objects)
    bpy.ops.wm.usd_import(filepath=os.path.join(folder, sp + ".usdz"))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    if not meshes:
        fl.log("WARN", sp, "imported no meshes")
        continue
    for o in meshes:
        part = o.name.split(".")[0].replace(sp + "_", "")
        o.data.materials.clear()
        try:
            o.data.materials.append(lights._mat("%s_%s_stand" % (sp, part), folder, sp, 0.0, part,
                                                dict(plan.get("look", {}), _cpu=plan.get("cm_per_unit") or 1.0)))
        except Exception as e:  # noqa: BLE001
            fl.log("WARN", sp, part, "builder material failed, plain map:", e)
            o.data.materials.append(plain_tex_mat("%s_%s_plain" % (sp, part), folder, sp))
    roots = [o for o in new if o.parent is None]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    w = max(max(p.x for p in pts) - min(p.x for p in pts), max(p.y for p in pts) - min(p.y for p in pts))
    s = cap_m / max(w, 1e-6)
    zmin = min(p.z for p in pts)
    ang = math.radians(-120 + 55 * k)                                  # round the camera side of the trunk [p]
    rr = tr_ * 1.4 + 0.12 + 0.07 * k
    x, y = tx + rr * math.cos(ang), ty + rr * math.sin(ang)
    z = float(gh([x], [y])[0])
    for o in roots:
        o.scale = [v * s for v in o.scale]
        o.location = Vector((x, y, z)) + (o.location - Vector((0, 0, zmin))) * s - Vector((0, 0, 0.01 + 0.08 * cap_m))
        o.rotation_euler.z += 0.9 * k
    placed.append(dict(id=sp, x=x, y=y, z=z, cap_m=cap_m, scale=s))
    fl.log("CHECK placed %s cap %.1f cm at (%.2f, %.2f)" % (sp, cap_m * 100, x, y))

# close camera on the group
if placed:
    cx = sum(p["x"] for p in placed) / len(placed)
    cy = sum(p["y"] for p in placed) / len(placed)
    cz = sum(p["z"] for p in placed) / len(placed) + 0.04
    camd = bpy.data.cameras.new("close")
    camd.lens = 50
    camd.dof.use_dof = True
    camd.dof.aperture_fstop = 4.0
    cam = bpy.data.objects.new("close", camd)
    bpy.context.scene.collection.objects.link(cam)
    d = 0.75 + 4 * max(p["cap_m"] for p in placed)
    pitch = math.radians(20)
    # the near log / moss mounds can sit between camera and group: raise the pitch until the view ray is clear [p]
    dg = bpy.context.evaluated_depsgraph_get()
    for deg in (20, 30, 40, 50, 60):
        pitch = math.radians(deg)
        loc = Vector((cx, cy - d * math.cos(pitch), cz + d * math.sin(pitch)))
        ray = Vector((cx, cy, cz)) - loc
        hit, hp, *_ = bpy.context.scene.ray_cast(dg, loc, ray.normalized(), distance=ray.length)
        if not hit or (hp - loc).length > ray.length - 0.15:
            break
    fl.log("CHECK %s close camera pitch %d deg (view ray %s)" % ("PASS" if not hit or (hp - loc).length > ray.length - 0.15 else "FAIL", deg, "clear" if not hit else "hits at %.2f of %.2f m" % ((hp - loc).length, ray.length)))
    cam.location = loc
    cam.rotation_euler = (math.radians(90) - pitch, 0, 0)
    camd.dof.focus_distance = d
    bpy.context.scene.camera = cam
out = fc.stand_dir(key, "look")
path = os.path.join(out, "close.png")
fl.render(path)
mean, p1, p99 = fl.image_stats(path)
fl.log("CHECK %s close mean %.3f p1 %.3f p99 %.3f" % ("PASS" if 0.08 < mean < 0.85 and p99 - p1 > 0.25 else "FAIL", mean, p1, p99))
json.dump(dict(stand=key, view=a.view, ids=ids, placed=placed, image=path), open(os.path.join(out, "close.json"), "w"), indent=1)
fl.done(out)
