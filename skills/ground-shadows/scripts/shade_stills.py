"""shade_stills.py - ground-shadows skill, job loop step 8: game-look stills with the shade held IN MEMORY ONLY.

For a pictures-only job (nothing may be saved before Luke's go): the forest is loaded once exactly as
gold_view.py loads it (its source, read from commit f5591b755, is reused unchanged: the game's unlit look,
colour x light^2.2 x gain, fog, full-colour light). Then, for each strength, the dots of the light pictures
that the mask names are changed inside Blender's memory with shade_apply.shade_levels(), every still of that
strength is drawn, and the pictures are put back. No light picture and no forest file is written.

  Blender -b --factory-startup --python-exit-code 1 --python shade_stills.py -- --gold <folder with gold_view.py and
      kit_w105/closeup_find1.py> --dir <forest folder> --json <scene json> --find <find number for close-ups>
      --dump <forest_dump folder> --mask <mask folder> --jobs <jobs.json> --outdir <folder> --out <outdir>/_setup.png

jobs.json: a list of stills. Each: name, strength (off | soft | medium | strong), and a pose:
    {"vp": 1, "pitch": -0.25, "yawoff": 3.14159, "vfov": 60}          the game's standing view from a place (vp = place - 1)
    {"vp": 0, "look_at": [x, y, z], "vfov": 20}                        from a place, aimed at a point (a zoom)
    {"find": true}                                                     the game's close-up of the --find mushroom
  optional: "res": "1206x2622", "ids": true (the chosen wood painted in flat colours: proves the right pieces)

Writes <outdir>/<name>.png for each still and <outdir>/proof.json: for each strength and picture, how many dots
were changed in memory, that none outside the mask moved, that what Blender holds is dot for dot what
shade_apply works out, and that the pictures were put back exactly. Prints SHADE_STILLS_DONE last.
"""
import json
import math
import os
import sys
import time

A_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]


def arg(k, d=None):
    return A_[A_.index(k) + 1] if k in A_ else d


HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import forest_dump as fd
import shade_apply as sa

GOLD, OUTDIR = arg("--gold"), arg("--outdir")
JOBS = json.load(open(arg("--jobs")))
MASK, MREP = sa.load_mask(arg("--mask"))
META = json.load(open(os.path.join(arg("--dump"), "meta.json")))
ID_COLOURS = [(1.0, 0.0, 0.9), (0.0, 0.9, 1.0), (1.0, 0.9, 0.0), (1.0, 0.45, 0.0), (1.0, 0.0, 0.0), (0.3, 1.0, 0.2)]
ORDER = ("off", "soft", "medium", "strong")


def hook(E):
    bpy, sc, cam, cam_d, J, Matrix = E["bpy"], E["sc"], E["cam"], E["cam_d"], E["J"], E["Matrix"]
    proof = dict(strengths={}, stills=[], forest_sha256=META.get("sha256"), mask=dict(reach_m=MREP["reach_m"], objects=[o["object"] for o in MREP["objects"]]),
                 power=sa.POWER, floor=sa.FLOOR)

    # ---- the light pictures the mask names, as Blender holds them
    pics = {}
    for f in MREP["pictures"]:
        hits = [im for im in bpy.data.images if os.path.basename(im.filepath) == f and "patch_" in im.filepath.replace("\\", "/").split("/")[-3]]
        if len(hits) != 1:
            raise SystemExit("STOP shade_stills: %d loaded pictures named %s" % (len(hits), f))
        im = hits[0]
        w, h = im.size
        ch = im.channels
        buf = np.empty(w * h * ch, np.float32)
        im.pixels.foreach_get(buf)
        lev = np.rint(buf * 255.0).astype(np.uint8).reshape(h, w, ch)[::-1]      # rows from the top, as the mask counts them
        if not np.allclose(lev[::-1].astype(np.float32).ravel() / 255.0, buf, atol=1e-6):
            raise SystemExit("STOP shade_stills: %s is not held as 8-bit levels" % f)
        m = MASK[os.path.splitext(f)[0]]
        if (w, h) != tuple(MREP["pictures"][f]["size"]):
            raise SystemExit("STOP shade_stills: %s is %dx%d, the mask was made for %s" % (f, w, h, MREP["pictures"][f]["size"]))
        pics[f] = dict(im=im, w=w, h=h, ch=ch, orig=lev, m=m, is_data=im.colorspace_settings.name)
    del buf

    def put(strength):
        rep = {}
        for f, p in pics.items():
            new = p["orig"].copy()
            flat = new.reshape(p["h"] * p["w"], p["ch"])
            c = min(p["ch"], 3)
            flat[p["m"]["idx"], :c] = sa.shade_levels(flat[p["m"]["idx"], :c], p["m"]["idx"], p["m"]["b"], strength)
            p["im"].pixels.foreach_set((new[::-1].astype(np.float32) / 255.0).ravel())
            p["im"].update()
            back = np.empty(p["w"] * p["h"] * p["ch"], np.float32)
            p["im"].pixels.foreach_get(back)
            held = np.rint(back * 255.0).astype(np.uint8).reshape(p["h"], p["w"], p["ch"])[::-1]
            changed = (held != p["orig"]).reshape(p["h"] * p["w"], p["ch"]).any(1)
            inside = np.zeros(p["h"] * p["w"], bool)
            inside[p["m"]["idx"]] = True
            rep[f] = dict(dots=int(p["h"] * p["w"]), dots_in_the_mask=int(len(p["m"]["idx"])), dots_changed_in_memory=int(changed.sum()),
                          dots_changed_outside_the_mask=int((changed & ~inside).sum()),
                          dots_where_blender_differs_from_shade_apply=int((held != new).reshape(-1, p["ch"]).any(1).sum()),
                          colour_space=p["is_data"])
            del back, held, new
        return rep

    def pose_of(job):
        if job.get("find"):
            ps = E["find_pose"](J, E["k"], E["centre"])
            eye, c = np.array(ps["eye"]), np.array(ps["centre"])
            return eye, (c - eye) / np.linalg.norm(c - eye), float(job.get("vfov", ps["fov_v"]))
        vp = next(v for v in J["viewpoints"] if int(v["view"]) == int(job["vp"]))
        eye = np.array([vp["x"], vp["y"], -vp["z"]])                    # scene json (z north) -> the file (z south)
        if "look_at" in job:
            d = np.array(job["look_at"], float) - eye
            d /= np.linalg.norm(d)
        else:
            pt, yw = float(job.get("pitch", -0.25)), float(vp["yaw"]) + float(job.get("yawoff", 0.0))
            d = np.array([math.sin(yw) * math.cos(pt), math.sin(pt), -math.cos(yw) * math.cos(pt)])
        return eye, d, float(job.get("vfov", 60.0))

    def draw(job):
        t0 = time.time()
        eye, fwd, vfov = pose_of(job)
        rgt = np.cross(fwd, [0.0, 1.0, 0.0])
        rgt /= np.linalg.norm(rgt)
        up = np.cross(rgt, fwd)
        cam_d.lens = 24.0 / (2.0 * math.tan(math.radians(vfov) / 2.0))
        cam.matrix_world = Matrix(((rgt[0], up[0], -fwd[0], eye[0]), (rgt[1], up[1], -fwd[1], eye[1]),
                                   (rgt[2], up[2], -fwd[2], eye[2]), (0.0, 0.0, 0.0, 1.0)))
        W, H = (int(x) for x in job.get("res", "1206x2622").lower().split("x"))
        sc.render.resolution_x, sc.render.resolution_y = W, H
        out = os.path.join(OUTDIR, job["name"] + ".png")
        sc.render.filepath = out
        bpy.ops.render.render(write_still=True)
        proof["stills"].append(dict(name=job["name"], strength=job["strength"], eye=[round(float(v), 3) for v in eye],
                                    looks=[round(float(v), 4) for v in fwd], vfov=vfov, res=[W, H], seconds=round(time.time() - t0, 1)))
        print("SHADE_STILL %s  %s  %.1f s" % (job["name"], job["strength"], time.time() - t0), flush=True)

    plain = [j for j in JOBS if not j.get("ids")]
    for s in ORDER:
        todo = [j for j in plain if j["strength"] == s]
        if not todo:
            continue
        proof["strengths"][s] = put(s)
        for j in todo:
            draw(j)
    back = put("off")                                                    # the pictures are put back exactly
    proof["put_back"] = {f: r["dots_changed_in_memory"] == 0 for f, r in back.items()}

    # ---- the chosen wood painted in flat colours (which piece is which)
    ids = [j for j in JOBS if j.get("ids")]
    if ids:
        legend = {}
        chosen = []
        for o in MREP["objects"]:
            if o["kind"] == "trunk":
                mesh, piece = o["object"].split(":")
                chosen.append((o["object"], mesh, [int(piece)]))
            else:
                a, _, b = o["object"].partition("-")
                chosen.append((o["object"], fd.WOOD_MESH, list(range(int(a), int(b or a) + 1))))
        for n, (name, mesh, pieces) in enumerate(chosen):
            want = META["meshes"][mesh]
            obs = [ob for ob in bpy.data.objects if ob.type == "MESH" and ob.name.startswith("patch_")
                   and len(ob.data.vertices) == want["corners"] and len(ob.data.polygons) == want["faces"]]
            if len(obs) != 1:
                raise SystemExit("STOP shade_stills: %d loaded meshes look like %s" % (len(obs), mesh))
            me = obs[0].data
            fn = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("loop_total", fn)
            fi = np.empty(len(me.loops), np.int32)
            me.loops.foreach_get("vertex_index", fi)
            pc, _ = fd.join_pieces(len(me.vertices), fn, fi)
            start = np.concatenate([[0], np.cumsum(fn)[:-1]])
            sel = np.isin(pc[fi[start]], pieces)
            col = ID_COLOURS[n % len(ID_COLOURS)]
            mat = bpy.data.materials.new("id_%d" % n)
            mat.use_nodes = True
            nt = mat.node_tree
            nt.nodes.clear()
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = list(col) + [1.0]
            mo = nt.nodes.new("ShaderNodeOutputMaterial")
            nt.links.new(em.outputs[0], mo.inputs["Surface"])
            me.materials.append(mat)
            mi = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("material_index", mi)
            mi[sel] = len(me.materials) - 1
            me.polygons.foreach_set("material_index", mi)
            me.update()
            legend[name] = dict(mesh=mesh, pieces=pieces, faces=int(sel.sum()), colour=[round(c * 255) for c in col])
        proof["ids"] = legend
        for j in ids:
            draw(j)
    json.dump(proof, open(os.path.join(OUTDIR, "proof.json"), "w"), indent=1)
    print("SHADE_STILLS_DONE", OUTDIR, flush=True)


gv_path = os.path.join(GOLD, "gold_view.py")
gv = open(gv_path).read()
cut = gv.index("exec(compile(src")
ns = dict(__file__=gv_path, __name__="gold_view_head")
exec(compile(gv[:cut], gv_path, "exec"), ns)                # gold_view.py's own edits to closeup_find1.py, untouched
src = ns["src"]
old = "    bpy.ops.render.render(write_still=True)\n"
assert src.count(old) == 1
src = src.replace(old, "    _SHADE_STILLS(dict(globals(), **locals()))\n")
close = os.path.join(GOLD, "kit_w105", "closeup_find1.py")
os.makedirs(OUTDIR, exist_ok=True)
exec(compile(src, close, "exec"), dict(__name__="__main__", __file__=close, _SHADE_STILLS=hook))
