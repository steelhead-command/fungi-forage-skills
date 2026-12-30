"""Steps (b) MODEL, (c) TEXTURE and (e) INTEGRATE for one species, headless in Blender.

Run through run_heavy.zsh (lock + freeze guard), never bare:
  zsh run_heavy.zsh <job> build.py -- --plan <plan.json> [--stills]
  zsh run_heavy.zsh smoke build.py -- --golden --out <dir>          (M1 chanterelle rebuild, the golden case)
Writes into the plan's out dir (Art/finds3d/<species>/):
  <sp>.usdz                    same form as m1_chanterelle.usdz (root Xform, <sp>_stem/_under/_top/_foot, Y up, triangles,
                               st UVs, normals, no materials)
  <sp>_mask.png, <sp>_normal.png   M1 format: 1024x512 RGBA Non-Color, rows bottom-up (v up the profile); mask = how far a
                               texel mixes from the part's base colour toward its dark tone (greyscale recolour mask)
  <sp>_height.png, <sp>_rough.png, <sp>_colour.png   extra maps for stills and checks (the game tints, not these colours)
  report.json                  numbers for check.py and METRICS.csv
  stills/<sp>_<light>_<size>.png   with --stills: day / night / rain at shelf, card, profile sizes
"""
import argparse
import json
import math
import os
import sys
import time

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import fmb_common as fc  # noqa: E402
import shapes  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--plan")
ap.add_argument("--golden", action="store_true", help="rebuild M1 with the funnel defaults and M1's seed and colours")
ap.add_argument("--out")
ap.add_argument("--stills", action="store_true")
ap.add_argument("--hero", help="reference photo: also render hero_1024.png and hero_vs_ref.png beside it")
a = ap.parse_args(argv)


def log(*x):
    print("FMB", *x, flush=True)


APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
if a.golden:
    plan = {"species": "m1", "shape": "funnel", "params": {}, "seed": sum(map(ord, "F1")), "cm_per_unit": None,
            "colours": {"top": "#F2A93B", "top_dark": "#DE8E2A", "under": "#F0B866", "under_dark": "#D99A4A",
                        "stem": "#F0B866", "foot": "#F0B866"},
            "colour_source": "M1 placeholder look (build_m1.py LOOKS, [p])", "texture": {"source": "procedural"},
            "out_dir": a.out or os.path.join(APP, "Art", "finds3d", "_smoke")}
else:
    if not a.plan:
        sys.exit("need --plan <plan.json> or --golden")
    plan = json.load(open(a.plan))
OUT = os.path.abspath(a.out or plan["out_dir"])
os.makedirs(OUT, exist_ok=True)
SP = plan["species"]

bpy.ops.wm.read_factory_settings(use_empty=True)
mod = shapes.get(plan["shape"])
shape = mod.build(plan.get("params", {}), plan["seed"])
V, F, MI = fc.build_geom(shape)
wrap = shape.get("theta") is None
segs = shape["segs"]
# plan["look"]: optional game-look choices [p] (critic fix rounds, presets.py); every default rebuilds M1 exactly
LOOK = plan.get("look", {})
VW = LOOK.get("v_weight")   # texture rows per part [stem, under, top, foot] (None = by arc length, as M1) [p]
SUBSURF = int(LOOK.get("subsurf", 1))   # 0 = no subdivision (cluster models spend the triangle budget on bodies) [p]
parts = fc.make_object(SP, V, F, MI, shape["prof"], segs, wrap, weld_normals=LOOK.get("weld_normals", False), v_w=VW,
                       subsurf=SUBSURF)
MAIN_VERTS = None
MC = LOOK.get("model_cluster")
if MC:
    # beech mushroom WEAK5 (contact sheet: "a shapeless blob"; R1/R2 tight clusters of separate fruit bodies from one
    # base): the GAME model itself becomes a cluster. Each extra body is the same profile rebuilt with its own seed (own
    # rim waves, bend phase), scaled, spun, leaned out about its own foot and moved, then joined into the SAME part
    # meshes (stem / under / top / foot), so the USDZ keeps its four parts, its UVs and the one recolour mask (identical
    # profile = identical v bands). "bodies": [[dx, dy, scale, lean rad, lean dir rad, spin rad, dz], ...] (dx, dy, dz x
    # the main cap diameter); the main body stays at the origin. "base": [radius x D, height x D, sink share] = a low
    # lumpy pad joined into the foot part (the shared base). check.py measures the main body only (cluster_main_verts).
    # Off by default [p].
    MAIN_VERTS = {k: len(o.data.vertices) for k, o in parts.items()}
    keep_ = bpy.data.collections.new("fmb_keep")
    bpy.context.scene.collection.children.link(keep_)
    for o_ in parts.values():
        keep_.objects.link(o_)
        bpy.context.scene.collection.objects.unlink(o_)
    Dm = shape["cap_d_units"]
    from mathutils import Matrix
    for k_, b_ in enumerate(MC.get("bodies", [])):
        dx_, dy_, s_, ln_, ld_, sp_, dz_ = (list(b_) + [0.0] * 7)[:7]
        sh_ = mod.build(plan.get("params", {}), plan["seed"] + 101 * (k_ + 1))
        assert [tuple(p_) for p_ in sh_["prof"]] == [tuple(p_) for p_ in shape["prof"]], "cluster body profile differs"
        Vk, Fk, MIk = fc.build_geom(sh_)
        ax_ = (-math.sin(ld_), math.cos(ld_), 0.0)   # tilt axis square to the lean direction: the cap leans toward ld_
        Mx = (Matrix.Translation((dx_ * Dm, dy_ * Dm, dz_ * Dm)) @ Matrix.Rotation(ln_, 4, ax_)
              @ Matrix.Rotation(sp_, 4, "Z") @ Matrix.Scale(s_, 4))
        M_ = np.array(Mx)
        Vk = Vk @ M_[:3, :3].T + M_[:3, 3]
        cp_ = fc.make_object(f"{SP}c{k_}", Vk, Fk, MIk, sh_["prof"], segs, wrap,
                             weld_normals=LOOK.get("weld_normals", False), v_w=VW, subsurf=SUBSURF)
        for pk_, o_ in cp_.items():
            host_ = parts[pk_]
            for o2_ in bpy.context.scene.objects:
                o2_.select_set(False)
            o_.select_set(True)
            host_.select_set(True)
            bpy.context.view_layer.objects.active = host_
            bpy.ops.object.join()
    for o_ in parts.values():
        bpy.context.scene.collection.objects.link(o_)
        keep_.objects.unlink(o_)
    bpy.data.collections.remove(keep_)
    if MC.get("base"):
        br_, bh_, bs_ = (list(MC["base"]) + [0.4])[:3]
        na_, nr_ = 20, 7
        rs_ = np.random.RandomState(plan["seed"] + 7)
        lob_ = rs_.uniform(0, 2 * np.pi, 3)
        vs_ = [(0.0, 0.0, (1 - bs_) * bh_ * Dm)]
        for j_ in range(1, nr_):
            ph_ = math.pi * j_ / nr_
            for i_ in range(na_):
                t_ = 2 * math.pi * i_ / na_
                rk_ = 1 + 0.18 * math.sin(2 * t_ + lob_[0]) + 0.1 * math.sin(3 * t_ + lob_[1]) + 0.06 * math.sin(5 * t_ + lob_[2])
                rr_ = br_ * Dm * math.sin(ph_) * rk_
                vs_.append((rr_ * math.cos(t_), rr_ * math.sin(t_), (math.cos(ph_) - bs_) * bh_ * Dm))
        vs_.append((0.0, 0.0, (-1 - bs_) * bh_ * Dm))
        fs_ = [(0, 1 + i_, 1 + (i_ + 1) % na_) for i_ in range(na_)]   # outward winding
        for j_ in range(nr_ - 2):
            a0_, a1_ = 1 + j_ * na_, 1 + (j_ + 1) * na_
            fs_ += [(a0_ + i_, a1_ + i_, a1_ + (i_ + 1) % na_, a0_ + (i_ + 1) % na_) for i_ in range(na_)]
        last_, bot_ = 1 + (nr_ - 2) * na_, len(vs_) - 1
        fs_ += [(last_ + i_, bot_, last_ + (i_ + 1) % na_) for i_ in range(na_)]
        shape["extras"] = list(shape.get("extras") or []) + [dict(name=f"{SP}_base", part="foot", verts=np.array(vs_),
                                                                  faces=fs_, mask=None)]
    log("model cluster", 1 + len(MC.get("bodies", [])), "bodies", "+ base" if MC.get("base") else "")
EXTRA_TONE = []   # (part id, v0, v1, mask): texel bands an extra mesh owns (see below)
if shape.get("extras"):
    # extra closed meshes a shape adds to one of its parts (bird's nest: the peridioles lie in the cup and are exported
    # with the inside, so the game gets them too). UVs sit in the middle of that part's texture band, u spread round the
    # body, so they take the part's colour and mask; own smooth normals (they touch nothing) [p]. None for earlier shapes
    _, _, ARC_x = fc.profile_arc(shape["prof"], VW)
    pid_ = {"stem": 0, "under": 1, "top": 2, "foot": 3}
    for ex_ in shape["extras"]:
        host = parts.get(ex_["part"])
        if host is None:
            continue
        idx_ = [i for i, p_ in enumerate(shape["prof"][1:], 1) if p_[2] == pid_[ex_["part"]]]
        vmid = float(np.mean([ARC_x[i] for i in idx_])) if idx_ else 0.5
        if ex_.get("mask") is not None and idx_:
            # own tone: UVs on the part's LAST profile segment (bird's nest: the cup floor under the eggs, hidden by
            # them), whose texels later take this mask value in the game mask and stills colour [p]
            j_ = idx_[-2] if len(idx_) > 2 else idx_[-1]   # not the very last row: v = 1 wraps onto the foot band
            v0_, v1_ = float(ARC_x[j_ - 1]), float(ARC_x[j_])
            vmid = 0.5 * (v0_ + v1_)
            EXTRA_TONE.append((pid_[ex_["part"]], v0_, v1_, float(ex_["mask"]), ex_.get("rough")))
        me_ = bpy.data.meshes.new(ex_["name"])
        me_.from_pydata([tuple(map(float, v_)) for v_ in ex_["verts"]], [], [tuple(map(int, f_)) for f_ in ex_["faces"]])
        me_.update()
        uvl = me_.uv_layers.new(name="st")
        vx_ = ex_["verts"]
        uu_ = (np.arctan2(vx_[:, 1], vx_[:, 0]) / (2 * np.pi)) % 1.0
        if ex_.get("mask") is not None:   # own tone: one u per mesh (bird's nest round 2 realism: an egg near the axis
            # spans most of u, the GPU picks a coarse mip at its outline and draws a brown halo from the whole atlas) [p]
            mc_ = vx_[:, :2].mean(0)
            uu_ = np.full(len(vx_), (np.arctan2(mc_[1], mc_[0]) / (2 * np.pi)) % 1.0)
        loops_ = np.array([li for poly in me_.polygons for li in poly.vertices])
        uvl.data.foreach_set("uv", np.stack([uu_[loops_], np.full(len(loops_), vmid)], -1).astype(np.float32).ravel())
        me_.polygons.foreach_set("use_smooth", np.ones(len(me_.polygons), bool))
        me_.materials.append(host.data.materials[0])
        ob_ = bpy.data.objects.new(ex_["name"], me_)
        bpy.context.scene.collection.objects.link(ob_)
        if host.data.has_custom_normals:   # keep the host's welded normals; the egg gets its own smooth normals
            nrm_ = np.zeros(len(me_.vertices) * 3)
            me_.vertices.foreach_get("normal", nrm_)
            me_.normals_split_custom_set_from_vertices(nrm_.reshape(-1, 3).tolist())
        for o_ in bpy.context.scene.objects:
            o_.select_set(False)
        ob_.select_set(True)
        host.select_set(True)
        bpy.context.view_layer.objects.active = host
        bpy.ops.object.join()
    log("extras", len(shape["extras"]), "meshes joined into their parts")
tris = fc.tri_count(parts)
log("shape", plan["shape"], "proven" if mod.PROVEN else "STUB", "verts", len(V), "tris", tris)
t_model = time.time() - T0

# ------------------------------------------------------------------ (c) texture atlas over the lathe's u, v (as M1)
TW, TH = 1024, 512
prof = shape["prof"]
pr, seg_len, ARC = fc.profile_arc(prof, VW)
uu, vv = np.meshgrid((np.arange(TW) + 0.5) / TW, (np.arange(TH) + 0.5) / TH)
uu, vv = uu.ravel(), vv.ravel()
th = uu * 2 * np.pi if wrap else shape["theta"][0] + uu * (shape["theta"][1] - shape["theta"][0])
rad = np.interp(vv, ARC, pr[:, 0])
zz = np.interp(vv, ARC, pr[:, 1])
P = np.stack([rad * np.cos(th), rad * np.sin(th), zz], -1)
if shape.get("tex_warp") and shape.get("warp"):
    # shapes whose warp moves the surface far from the lathe (shelf: half-ellipse outline) put noise and relief at the
    # true surface positions, so the maps are not stretched toward the long axis (off for every earlier shape) [p]
    P = np.stack(shape["warp"](P[:, 0], P[:, 1], P[:, 2], th, rad, zz), -1)
part_of = np.array([p[2] for p in prof])
seg = np.clip(np.searchsorted(ARC, vv, side="right"), 1, len(prof) - 1)
tpart = part_of[seg]
under = tpart == 1
# radial position on the underside: 0 where it leaves the stem, 1 at the rim
ur = rad[under]
rmin, rmax = (ur.min(), ur.max()) if under.any() else (0, 1)
radial_t = np.clip((rad - rmin) / max(rmax - rmin, 1e-6), 0, 1)
if shape.get("under_t") == "arc" and under.any():
    # inkcap: the gill surface folds back down inside the cap, so 'stem -> margin' runs along its arc, not its radius
    a0_, a1_ = vv[under].min(), vv[under].max()
    radial_t = np.where(under, np.clip((vv - a0_) / max(a1_ - a0_, 1e-6), 0, 1), radial_t)

clayfac = np.clip(fc.vnoise3(P, 1 / (0.03 * 3), 11, octaves=3) * 1.6 * 0.35 + 0.5 - 0.8 * 0.35, 0, 1)
kind = shape["under_kind"]
ridge = np.zeros(len(P))
if under.any():
    ridge[under] = fc.underside_pattern(kind, P[under], np.arctan2(P[under, 1], P[under, 0]), radial_t[under], shape["n"],
                                        shape.get("fork", False), straight_inner=LOOK.get("straight_inner", False),
                                        fork_start=LOOK.get("fork_start", 0.45), cross=LOOK.get("cross_veins", 0.0),
                                        tiers=LOOK.get("gill_tiers", 1), gill_pow=LOOK.get("gill_pow", 6),
                                        gill_wob=LOOK.get("gill_wob", 0.5), lam_ends=LOOK.get("lam_ends"),
                                        fork2=LOOK.get("fork2"), jitter=LOOK.get("ridge_jitter", 0.0),
                                        fork_stagger=LOOK.get("fork_stagger"), depth_var=LOOK.get("ridge_depth_var", 0.0),
                                        cross_n=LOOK.get("cross_n", 10), cross_start=LOOK.get("cross_start", 0.62),
                                        cross_cells=LOOK.get("cross_cells", False), ridge_wob=LOOK.get("ridge_wob"),
                                        gill_fork=LOOK.get("gill_fork"), gill_cross=LOOK.get("gill_cross"))
    gst = shape.get("gill_start_t", 0.0)
    if gst > 0 and LOOK.get("gill_end_soft"):   # free gills: inner ends rounded off over a short distance [p]
        e_ = np.clip((radial_t[under] - gst) / LOOK["gill_end_soft"], 0, 1)
        ridge[under] *= e_ * e_ * (3 - 2 * e_)
    ridge[under & (radial_t < gst)] = 0.0   # free / adnexed gills stop short of the stem
    if LOOK.get("ridge_rim_fade") and kind == "false_gills":   # folds stop just inside a smooth rim (white chanterelle
        # round 1 myco: ridge ends beaded the margin): painted relief faded to 0 over this share of the radial span [p]; off by default
        e_ = np.clip((1 - radial_t[under]) / LOOK["ridge_rim_fade"], 0, 1)
        ridge[under] *= e_ * e_ * (3 - 2 * e_)
# decurrent: the ridges run on down the stem and fade out, each ridge its own length (staggered ends) [p]
stemt = tpart == 0
nostem = not any(p_[2] == 0 for p_ in prof)   # stemless body (truffle ball): height shares run up the whole body [p]
ztop = max([p_[1] for p_ in prof if p_[2] == 0] or ([max(p_[1] for p_ in prof)] if nostem else [1e-6]))
h_t = np.clip(zz / ztop, 0, 1)
dfade = np.zeros(len(P))
ridge_raw = np.zeros(len(P))
if LOOK.get("decurrent_fade") and stemt.any() and kind in ("false_gills", "gills", "teeth"):
    f0, f1 = LOOK["decurrent_fade"]
    angS = np.arctan2(P[stemt, 1], P[stemt, 0])
    ridge_raw[stemt] = fc.underside_pattern(kind, P[stemt], angS, np.zeros(int(stemt.sum())), shape["n"], shape.get("fork", False),
                                            straight_inner=LOOK.get("straight_inner", False), fork_start=LOOK.get("fork_start", 0.45),
                                            fork2=LOOK.get("fork2"), jitter=LOOK.get("ridge_jitter", 0.0),
                                            fork_stagger=LOOK.get("fork_stagger"), depth_var=LOOK.get("ridge_depth_var", 0.0),
                                            ridge_wob=LOOK.get("ridge_wob"))
    if kind == "teeth":   # teeth (red-juice tooth S3 "decurrent"): the same 3D spine field runs on down the stem, so no
        # seam at the join; each patch of spines stops at its own height (noise, not a crest index) [p]
        hsh = fc.vnoise3(P[stemt], 14.0, 24, octaves=2)
    else:
        crest = np.floor(shape["n"] * (0.5 if LOOK.get("fork2") else 1) * angS / np.pi)   # |sin(n a)| crest index
        hsh = np.modf(np.abs(np.sin(crest * 12.9898 + 78.233) * 43758.5453))[0]
    w_ = 1 - np.clip((1 - h_t[stemt]) / (f0 + (f1 - f0) * hsh), 0, 1)
    dfade[stemt] = w_ * w_ * (3 - 2 * w_)
    ridge[stemt] = ridge_raw[stemt] * dfade[stemt]
if LOOK.get("ridge_break") and kind == "false_gills":
    # ridge_break [breaks per unit along the fold, across scale (x n), share broken, stem_k] (blue chanterelle round 1, both
    # critics: unbroken parallel ribs rim to base read as a fluted column, not "smooth to wrinkled"): noise stretched along
    # the folds (fast across them, slow along them), so each fold breaks at its own places and the gaps settle to a low
    # mid height; stem_k < 1 lowers the folds toward the foot (the lower stem reads smooth to wrinkled) [p]; off by default
    bf_, ba_, bs_ = LOOK["ridge_break"][:3]
    bk_ = LOOK["ridge_break"][3] if len(LOOK["ridge_break"]) >= 4 else 1.0
    an_ = np.arctan2(P[:, 1], P[:, 0])
    q_ = np.stack([np.cos(an_) * ba_ * shape["n"] / 6.283, np.sin(an_) * ba_ * shape["n"] / 6.283,
                   np.linalg.norm(P, axis=1) * bf_], -1)
    kp_ = np.clip((fc.vnoise3(q_, 1.0, 31, octaves=2) - bs_) / 0.12 + 0.5, 0, 1)
    kp_ = kp_ * kp_ * (3 - 2 * kp_)
    sel_ = under | stemt
    ridge[sel_] = ridge[sel_] * kp_[sel_] + 0.3 * (1 - kp_[sel_]) * (ridge[sel_] > 0)
    ridge_raw[stemt] = ridge_raw[stemt] * kp_[stemt] + 0.3 * (1 - kp_[stemt])
    if bk_ != 1.0 and stemt.any():
        ridge[stemt] *= bk_ + (1 - bk_) * h_t[stemt]
mask = clayfac.copy()
mask[under] = mask[under] + (1 - mask[under]) * (1 - ridge[under]) * LOOK.get("valley_k", 0.35)
mask[stemt] = mask[stemt] + (1 - mask[stemt]) * (1 - ridge_raw[stemt]) * dfade[stemt] * LOOK.get("valley_k", 0.35)
if "under_mask_mid" in LOOK:   # hymenium sits mid-way along its sourced light->dark range instead of near the light end
    lo_, hi_ = LOOK["under_mask_mid"]
    mask[under] = lo_ + (hi_ - lo_) * mask[under]
if "stem_mask_mid" in LOOK:    # stem + foot held near the cap's golden mid-tone (Luke: stem as the cap or a little paler)
    lo_, hi_ = LOOK["stem_mask_mid"]
    sf_ = (tpart == 0) | (tpart == 3)
    mask[sf_] = lo_ + (hi_ - lo_) * mask[sf_]
stem_streak = np.zeros(len(P))
if LOOK.get("stem_grad") or LOOK.get("stem_streak"):
    sf_ = (tpart == 0) | (tpart == 3)
    if LOOK.get("stem_grad"):   # [apex, foot, pow]: stem mask from paler at the apex to darker toward the foot, the noise
        # kept as +-0.35 variation (bay bolete S13 "pale yellowish to pale brownish near the apex; brown to reddish brown
        # below"); off by default [p]
        g0_, g1_, gp_ = LOOK["stem_grad"][:3]
        if len(LOOK["stem_grad"]) > 4:   # [.., pale top share, ramp share]: apex held pale over the top share, then the
            # change to the foot tone over the ramp share (shiitake round 1: a soft mid-stem blotch, not a pale apex) [p]
            pt_, rp_ = LOOK["stem_grad"][3:5]
            g_ = g0_ + (g1_ - g0_) * np.clip((1 - h_t - pt_) / max(rp_, 1e-3), 0, 1) ** gp_
        else:
            g_ = g0_ + (g1_ - g0_) * (1 - h_t) ** gp_
        mask[sf_] = np.clip(g_[sf_] + 0.35 * (mask[sf_] - 0.5), 0, 1)
    if LOOK.get("stem_streak"):   # [k, streaks round the stem, length share]: lengthwise darker streaks / shallow ridges on
        # a paler ground (bay bolete S11 "lined vertically with shallow brown ridges on a paler background", S8 "fine
        # cottony threads that give it a streaky appearance"); stretched noise, faded out under the cap; off by default [p]
        k_, ns_, ln_ = LOOK["stem_streak"]
        q_ = np.stack([np.cos(th) * ns_ / (2 * np.pi), np.sin(th) * ns_ / (2 * np.pi), h_t / max(ln_, 1e-3)], -1)
        sn_ = fc.vnoise3(q_, 1.0, 97, octaves=3)
        stem_streak = np.clip((sn_ - 0.52) * 4.0, 0, 1) * sf_ * np.clip((1 - h_t) / 0.08, 0, 1)
        mask = np.clip(mask + k_ * stem_streak, 0, 1)
stem_net = np.zeros(len(P))
if LOOK.get("stem_net"):
    # [k, cells per cm, line width (cell units), top share, relief units, stretch]: a fine raised net (reticulum) on the
    # stem, paler lines (mask toward the stem's light hex) on the ground, strongest at the apex and gone below the top
    # share (porcini round 1 myco: S4 "A faint white net pattern (reticulum) ... most noticeably near the apex"); cell
    # size, line width and the lengthwise stretch (> 1: cells longer than wide) are drawing choices [p]; off by default
    k_, nc_, lw_, ts_, nh_ = LOOK["stem_net"][:5]
    st_n = LOOK["stem_net"][5] if len(LOOK["stem_net"]) > 5 else 1.0
    sfn_ = (tpart == 0) | (tpart == 3)
    Pn_ = P * (plan.get("cm_per_unit") or 1.0) * np.array([1.0, 1.0, 1.0 / max(st_n, 1e-3)])
    f1n_, f2n_, _ = fc.voronoi_f12(Pn_, nc_, 141)
    ln_ = np.clip(1 - (f2n_ - f1n_) / max(lw_, 1e-6), 0, 1)
    gn_ = np.clip((h_t - (1 - ts_)) / max(ts_, 1e-6), 0, 1)
    stem_net = ln_ * ln_ * (3 - 2 * ln_) * gn_ ** 1.2 * sfn_
    mask = np.clip(mask - k_ * stem_net, 0, 1)
mask = fc.gblur(mask.reshape(TH, TW), 1.0, wrap).ravel()
# a little soil on the stem foot (Luke) [p]: mask darker, colour soil brown in the stills, rough, crumbly
soil = np.zeros(len(P))
if LOOK.get("soil"):
    ht_s = h_t
    if LOOK.get("soil_wob"):   # [k, per unit]: the soil line wanders up and down (no straight horizontal band; pogie r1) [p]
        ht_s = h_t + LOOK["soil_wob"][0] * (fc.vnoise3(P, LOOK["soil_wob"][1], 35, octaves=2) - 0.5)
    sb = np.clip(1 - ht_s / LOOK["soil"], 0, 1) * ((tpart == 0) | (tpart == 3) | nostem)
    if LOOK.get("soil_pow"):   # soil holds up to near the band top, then breaks up (a sunk foot reads as planted) [p]
        sb = sb ** LOOK["soil_pow"]
    sn = fc.vnoise3(P, LOOK.get("soil_freq", 60.0), 31, octaves=3)   # soil_freq: lower = bigger crust clumps [p]
    soil = np.clip((sb - 0.35 + 0.9 * (sn - 0.5)) * 2.5, 0, 1) * (sb > 0)
    soil[tpart == 3] = np.maximum(soil[tpart == 3], LOOK.get("soil_foot", 0.85))   # foot cap soil [p]
    if LOOK.get("specks"):     # scattered soil specks on the lower stem (R3/R4 show them) [p]
        sp_ = np.clip((fc.vnoise3(P, 180.0, 37, octaves=1) - 0.80) / 0.05, 0, 1)
        sp_ *= (tpart == 0) * np.clip(1 - h_t / LOOK["specks"], 0, 1)
        soil = np.maximum(soil, sp_)
    mask = np.maximum(mask, 0.9 * soil)

top_ = tpart == 2
capr = np.clip(rad / max(shape["cap_d_units"] / 2, 1e-6), 0, 1)
scales = np.zeros(len(P))
sc_c2 = None    # per-scale random + raised-tip profile (look scale_tone / scale_disp_cm; dark honey fungus W20) [p]
sc_tip = None
# radial patterns (fibres, radially tiled photo) converge to a star at the cap apex; pole_fade blends them out there [p]
pole_w = np.ones(len(P))
if LOOK.get("pole_fade"):
    e_p = np.clip((capr - LOOK["pole_fade"][0]) / (LOOK["pole_fade"][1] - LOOK["pole_fade"][0]), 0, 1)
    pole_w = np.where(top_, e_p * e_p * (3 - 2 * e_p), 1.0)
if LOOK.get("scales_k") and top_.any():
    # S6 (button mushroom): "broad, flat scales on a paler background and fading toward the margins" [p] drawing
    Q = np.stack([np.cos(th) * capr, np.sin(th) * capr, np.zeros_like(capr)], -1)
    sc_ = fc.voronoi_f1(Q, LOOK.get("scale_density", 9.0), 51, 0.95)
    sn_ = fc.vnoise3(Q, 22.0, 53, octaves=2)
    cell = np.clip((0.42 - sc_ + 0.25 * (sn_ - 0.5)) / 0.18, 0, 1)          # scale bodies, pale cracks between
    if LOOK.get("scale_fibril"):   # broad flat scales made of radial fibrils, ragged edges (S6; R1 look) [p]
        st_ = fc.vnoise3(np.stack([np.cos(th) * 60, np.sin(th) * 60, capr * 5], -1), 1.0, 55, octaves=2)
        cell = np.clip((0.5 - sc_ + 0.45 * (sn_ - 0.5)) / 0.3, 0, 1)
        fib_ = np.clip(1.6 * st_ - 0.3, 0, 1) * pole_w + 0.6 * (1 - pole_w)      # plain scales at the apex, no star
        cell = cell * (1 - LOOK["scale_fibril"] + LOOK["scale_fibril"] * fib_)
    fadeout = np.clip(1 - (capr - LOOK.get("scale_fade", [0.55, 0.98])[0]) /
                      (LOOK.get("scale_fade", [0.55, 0.98])[1] - LOOK.get("scale_fade", [0.55, 0.98])[0]), 0, 1)
    if LOOK.get("scale_patch"):
        # S6 "broad, flat scales on a paler background and fading toward the margins": crisp, irregular flat patches
        # (cracked cells with ragged edges, pale gaps between), densest at the centre, each its own shade [p]
        cpu_ = plan.get("cm_per_unit") or 1.0
        Rc = shape["cap_d_units"] / 2 * cpu_                                   # cap radius in cm
        Qc = np.stack([np.cos(th) * capr * Rc, np.sin(th) * capr * Rc, np.zeros_like(capr)], -1)
        if LOOK.get("scale_arc"):   # shiitake round 2 (realism: long vertical drip streaks on the steep sides of a bun
            # cap): cells laid out by the surface distance from the apex, not the plan-view radius, so they stay round
            # where the cap side drops steeply; off by default [p]
            arc_ = np.interp(vv, ARC, np.concatenate([[0], np.cumsum(seg_len)])) * cpu_
            dap_ = np.where(top_, arc_[top_].max() - arc_, 0.0)
            Qc = np.stack([np.cos(th) * dap_, np.sin(th) * dap_, np.zeros_like(capr)], -1)
        wq = np.stack([fc.vnoise3(Qc, 2.2, 61, octaves=2), fc.vnoise3(Qc, 2.2, 62, octaves=2), np.zeros_like(capr)], -1)
        Qw = Qc + 0.9 * LOOK["scale_patch"] * (wq - 0.5)                       # ragged, not round
        f1, f2, cid = fc.voronoi_f12(Qw, 1.0 / LOOK["scale_patch"], 63)
        c2 = np.modf(cid * 97.13)[0]                                           # a second per-scale random
        sft_ = LOOK.get("scale_soft", 1.0)                                    # >1: soft scale edges, not cut-outs [p]
        g0_, g1_ = LOOK.get("scale_gap", [0.08, 0.18])                        # crack width base + per-cell spread (blue knight FIX2: [0.03, 0.04] thin areolate cracks) [p]
        gap = np.clip(((f2 - f1) - (g0_ + g1_ * c2)) / (0.05 * sft_), 0, 1)           # pale gaps, each scale its own size
        k0_, k1_ = LOOK.get("scale_keep", [1.05, 0.8])                        # share of cells kept: centre -> margin [p]
        pk = np.clip(k0_ - (capr - 0.1) / k1_, 0, 1)                          # fewer scales toward the margin
        keep = cid < pk
        edge_n = fc.vnoise3(Qc, 1.6 / LOOK["scale_patch"], 64, octaves=3)
        e0_ = LOOK.get("scale_edge", 0.22)                                    # noise cut that drops whole patches; -1 keeps every cell (blue knight FIX2) [p]
        cell = gap * keep * (0.7 + 0.4 * np.modf(cid * 31.7)[0]) * np.clip((edge_n - e0_) / (0.08 * sft_), 0, 1)
        sc_c2 = c2
        # tip profile: 1 at the scale's core falling to 0 at tip_r of the cell (cell units), so a scale reads as a small
        # raised point with its apex in the middle (dark honey fungus W20 myco: "raised small cap scales") [p]
        sc_tip = np.clip(1 - f1 / (LOOK.get("scale_tone") or [0, 0, 0, 0, 0.32])[4], 0, 1) ** 1.5 * (cell > 0)
    scales = cell * fadeout * top_
    if LOOK.get("scale_blur"):   # soft, anti-aliased scale edges in texels (no stair-stepped decal edge) [p]
        scales = fc.gblur(scales.reshape(TH, TW), LOOK["scale_blur"], wrap).ravel() * top_
    disc = np.clip(1 - capr / 0.35, 0, 1) * top_                            # the centre reads darker (R3)
    lo_, hi_ = LOOK.get("top_mask_mid", [0.0, 1.0])
    if LOOK.get("fibril_mask"):   # fine radial brownish fibrils between the scales (R1/R2 look) [p]
        fq_ = np.stack([np.cos(th) * LOOK.get("fibril_n", 160) / (2 * np.pi), np.sin(th) * LOOK.get("fibril_n", 160) / (2 * np.pi), capr * 3], -1)
        fz_ = np.clip((fc.vnoise3(fq_, 1.0, 65, octaves=2) - 0.55) / 0.15, 0, 1) * pole_w * np.clip(capr / 0.3, 0, 1)
        disc = disc + LOOK["fibril_mask"] * fz_ * top_
    mask[top_] = lo_ + (hi_ - lo_) * np.clip(LOOK.get("scale_bg", 0.55) * mask[top_] + LOOK["scales_k"] * scales[top_]
                                             + LOOK.get("disc_k", 0.25) * disc[top_], 0, 1)
mgroove = np.zeros(len(P))
mstri = np.zeros(len(P))
shag = np.zeros(len(P))
if LOOK.get("top_striate") and LOOK.get("scales_k") and top_.any():
    # the same striate margin on a SCALED cap (dark honey fungus round 1 myco: S1 "margin becomes virtually scaleless and
    # noticeably striate"); bald caps use the block further down; off by default [p]
    sn_, sd_, so_, sk_ = LOOK["top_striate"]
    sw_ = fc.vnoise3(P * (plan.get("cm_per_unit") or 1.0), 3.0, 79, octaves=2) - 0.5
    sg_ = (0.5 + 0.5 * np.cos(sn_ * th + 1.5 * sw_)) ** 4
    mstri = sg_ * np.clip((capr - (1 - so_)) / max(so_, 1e-6), 0, 1) ** 1.2 * top_
    mask[top_] = np.clip(mask[top_] + sk_ * mstri[top_], 0, 1)
if LOOK.get("shag_cm") and top_.any():
    # shaggy cap (inkcap preset; shaggy ink cap S1 "pale brown area at the top that breaks up into large recurved
    # scales", S10 "pale flaking scales that stand out from the cap surface", S6 "large, shaggy scales"): overlapping
    # tongue-shaped scales in staggered rows down the cap, each lifting toward its free lower tip (recurved), a shadow
    # crevice under each tip, an unbroken pale-brown skin at the apex. Scale size and counts are drawing choices [p].
    cpu_ = plan.get("cm_per_unit") or 1.0
    arcu_ = np.interp(vv, ARC, np.concatenate([[0], np.cumsum(seg_len)]))
    s_cm = (arcu_.max() - arcu_) * cpu_                                       # distance down the cap from the apex, cm
    tp_ = np.array([(p_[0], p_[1]) for p_ in prof])
    cum_ = np.concatenate([[0], np.cumsum(seg_len)])
    s_prof = (cum_[-1] - cum_) * cpu_
    sz = LOOK["shag_cm"]
    sP = P * cpu_
    jr_, jc_ = LOOK.get("shag_jit", [0.3, 0.35])                              # row / column irregularity [p]
    s_j = s_cm + jr_ * sz * (fc.vnoise3(sP, 1.2 / sz, 71, octaves=2) - 0.5)
    k_ = np.floor(s_j / sz)
    v_ = s_j / sz - k_                                                        # 0 at a scale's root, 1 at its tip
    rad_row = np.interp((k_ + 0.5) * sz, s_prof[::-1], tp_[::-1, 0]) * cpu_
    ncol = np.maximum(4, np.round(2 * np.pi * rad_row / (LOOK.get("shag_w", 0.85) * sz)))
    cu_ = th / (2 * np.pi) * ncol + 0.5 * k_ + jc_ * (fc.vnoise3(sP, 0.8 / sz, 72, octaves=2) - 0.5)
    j_ = np.floor(cu_)
    u_ = cu_ - j_ - 0.5
    hs_ = np.modf(np.abs(np.sin(k_ * 12.9898 + j_ * 78.233) * 43758.5453))[0]   # one random per scale
    hs2 = np.modf(hs_ * 917.31)[0]
    half_w = 0.5 * (0.7 + 0.4 * hs_) * np.sqrt(np.clip(1 - v_ ** 2.2, 0, 1)) + 0.04
    edge_ = fc.vnoise3(sP, 7.0 / sz, 73, octaves=3) - 0.5                      # ragged, fibrous scale outlines
    inside = np.clip((half_w + LOOK.get("shag_rag", 0.25) * edge_ - np.abs(u_)) / 0.06, 0, 1)
    inside *= (0.55 + 0.75 * hs2) * (hs2 > LOOK.get("shag_gap", 0.12))            # each scale its own lift; some gone
    apex_cm = LOOK.get("shag_apex_cm", 0.8)                                   # unbroken skin at the apex [p]
    on_ = np.clip((s_cm - apex_cm) / (0.6 * sz), 0, 1) * top_
    lift = v_ ** 1.4 * inside                                                 # rises toward the recurved tip
    shag = lift * on_
    crev = np.clip(1 - v_ / 0.12, 0, 1) * on_ * (1 - inside * 0.5)            # shadow under the tip of the row above
    hmax_cm = max(float(s_prof[[i_ for i_, p_ in enumerate(prof) if p_[2] == 2][0]]), 1e-6)   # margin -> apex, cm
    upper = np.clip(1 - s_cm / (LOOK.get("shag_brown_frac", 0.45) * hmax_cm), 0, 1)
    disc_ = np.clip(1 - s_cm / apex_cm, 0, 1) ** 0.7 * top_
    if LOOK.get("shag_scatter"):
        # shaggy ink cap critic round 1: the row grid read as a pine cone. Scattered scales instead: jittered Voronoi
        # cells (no rows), mixed sizes (big and coarse near the top, small lower down: shag_sizes cm per band, band
        # breaks shag_bands as fractions of the cap height, jittered), each scale a tongue pointing down the cap with
        # its own rotation (shag_rot deg), lifting toward its free tip (recurved: a hard drop and a shadow under the
        # tip), fine woolly fibres on the lower cap (shag_wool [k, fibres per cm]). Sizes, counts, angles [p].
        sfrac = s_cm / hmax_cm + 0.08 * (fc.vnoise3(sP, 0.9, 74, octaves=2) - 0.5) * 2
        dr_ = np.gradient(rad.reshape(TH, TW), axis=0).ravel()
        dz_ = np.gradient(zz.reshape(TH, TW), axis=0).ravel()
        nd_ = np.maximum(np.hypot(dr_, dz_), 1e-9)
        e_dn = -np.stack([dr_ / nd_ * np.cos(th), dr_ / nd_ * np.sin(th), dz_ / nd_], -1)   # down the cap surface
        e_lt = np.stack([-np.sin(th), np.cos(th), np.zeros_like(th)], -1)                  # round the cap
        sizes, breaks = LOOK.get("shag_sizes", [1.3, 0.8, 0.45]), LOOK.get("shag_bands", [0.35, 0.65])
        hmul = LOOK.get("shag_hmul", [1.0, 0.7, 0.4])
        band = np.searchsorted(np.array(breaks), sfrac)
        shag = np.zeros(len(P))
        crev = np.zeros(len(P))
        cov = np.zeros(len(P))     # flock cover 0..1 (shag_skin) [p]
        tipm = np.zeros(len(P))    # flock tips (shag_tip_brown) [p]
        # shag_radial (grey inkcap round 1; off by default): cells stretched this many times down the cap, so the veil
        # splits into long, thin, pointed radial flocks (S2 "radially splitting up into hairy to fibrillose, often
        # pointed and adpressed ... flocks"), not round blobs. Cells in (round the cap, distance down / stretch) [p]
        srad_ = LOOK.get("shag_radial")
        if srad_:
            Qr_ = np.stack([np.cos(th) * rad * cpu_, np.sin(th) * rad * cpu_, s_cm / srad_], -1)
        rot_ = np.radians(LOOK.get("shag_rot", 25.0))
        for b_, sz_b in enumerate(sizes):
            m_ = top_ & (band == b_)
            if not m_.any():
                continue
            if srad_:
                off, cid_ = fc.voronoi_near(Qr_[m_], 1.0 / sz_b, 75 + b_, 1.0)
                al_ = off[:, 2]
                lt_ = np.einsum("ij,ij->i", off[:, :2], e_lt[m_][:, :2])
            else:
                off, cid_ = fc.voronoi_near(sP[m_], 1.0 / sz_b, 75 + b_, 1.0)
                al_ = np.einsum("ij,ij->i", off, e_dn[m_])
                lt_ = np.einsum("ij,ij->i", off, e_lt[m_])
            a0 = (cid_ - 0.5) * 2 * rot_
            al, lt = al_ * np.cos(a0) - lt_ * np.sin(a0), al_ * np.sin(a0) + lt_ * np.cos(a0)
            h2_ = np.modf(cid_ * 917.31)[0]
            vb = np.clip((al + 0.45 + 0.15 * (h2_ - 0.5)) / 0.95, 0, 1)                        # 0 root, 1 free tip
            hw = (0.5 * (0.6 + 0.5 * cid_) * np.sqrt(np.clip(1 - vb ** 2.2, 0, 1)) + 0.05) * LOOK.get("shag_narrow", 1.0)
            ed = fc.vnoise3(sP[m_], 7.0 / sz_b, 73, octaves=3) - 0.5
            ins = np.clip((hw + LOOK.get("shag_rag", 0.25) * ed - np.abs(lt)) / 0.08, 0, 1) * (vb < 0.999)
            ins *= (0.5 + 0.8 * h2_) * (h2_ > LOOK.get("shag_gap", 0.12))
            shag[m_] = hmul[b_] * vb ** 1.6 * ins
            cov[m_] = np.clip(ins, 0, 1)
            tipm[m_] = np.clip(ins, 0, 1) * np.clip((vb - 0.7) / 0.25, 0, 1)
            crev[m_] = np.clip(1 - vb / 0.18, 0, 1) * (1 - 0.5 * ins) + 0.5 * (1 - ins) * (vb > 0.1)
        if LOOK.get("disc_frac"):    # pale-brown apex over the top disc_frac of the cap height, fading out (S1, S6)
            dfc_ = LOOK["disc_frac"] * hmax_cm
            hold_ = LOOK.get("disc_hold", 0.0)   # full brown over the top hold_ share of the zone, then fading [p]
            disc_ = np.clip((1 - s_cm / dfc_) / max(1 - hold_, 1e-6), 0, 1) ** 0.6 * top_
            on_ = np.clip((s_cm - 0.5 * dfc_) / (0.6 * sz), 0, 1) * top_
        shag *= on_
        crev *= on_
        cov *= on_
        tipm *= on_
        wool = LOOK.get("shag_wool")
        if wool:
            fw_ = wool[1]
            Fq = np.stack([np.cos(th) * rad * cpu_ * fw_, np.sin(th) * rad * cpu_ * fw_, zz * cpu_ * fw_ / 5], -1)
            wl_ = (fc.vnoise3(Fq, 1.0, 76, octaves=2) - 0.5) * np.clip((sfrac - 0.3) / 0.3, 0, 1) * on_
            shag += wool[0] * wl_
    tlo_, thi_ = LOOK.get("top_mask_mid", [0.0, 1.0])
    if LOOK.get("shag_tip_all"):   # every scale tip a little toward top_dark, not only in the brown upper zone [p]
        upper = np.clip(upper + LOOK["shag_tip_all"], 0, 1)
    if LOOK.get("top_val_noise"):  # [k, per cm]: low-contrast blotchy value variation on the cap, toward top_dark [p]
        vn_ = fc.vnoise3(sP, LOOK["top_val_noise"][1], 77, octaves=3)
        mask[top_] += LOOK["top_val_noise"][0] * vn_[top_]
    # shag_skin (grey inkcap 30 Oct; off by default): pale veil flocks over a darker skin (S1 "grey-brown ... beneath
    # the whitish to silvery grey veil"): the skin between flocks sits at this share toward top_dark; a flock covers it
    # (shag_scatter only) [p]
    skin_ = LOOK.get("shag_skin", 0.0) * (1 - cov) if LOOK.get("shag_skin") and LOOK.get("shag_scatter") else 0.0
    if LOOK.get("shag_skin") and LOOK.get("shag_scatter"):
        # shag_skin_fade (grey inkcap round 1; off by default): the skin between flocks pales toward the margin by this
        # share (S1 "grey-brown ... at centre ... paler to margin"); shag_tip_brown: flock tips toward top_dark (S2 "the
        # tips becoming brown on drying") [p]
        skin_ = skin_ * (1 - LOOK.get("shag_skin_fade", 0.0) * np.clip(sfrac, 0, 1))
        skin_ = skin_ + LOOK.get("shag_tip_brown", 0.0) * tipm
    mask[top_] = tlo_ + (thi_ - tlo_) * np.clip(LOOK.get("shag_bg", 0.12) * mask[top_] + LOOK.get("shag_tip_k", 0.55) * (shag * upper)[top_]
                         + LOOK.get("shag_crev_k", 0.25) * crev[top_] + LOOK.get("disc_k", 0.9) * disc_[top_]
                         + (skin_[top_] if LOOK.get("shag_skin") and LOOK.get("shag_scatter") else 0.0), 0, 1)
    if LOOK.get("margin_grooves"):
        # margin_grooves [count, depth, outer share, mask k] (grey inkcap round 2; off by default): radial grooves on
        # the outer part of the cap, deepening toward the margin, a little darker in the furrows (R1, R4 grooved
        # margin; count and depth are drawing choices, no sourced striation count) [p]
        gn_, gd_, go_, gk_ = LOOK["margin_grooves"]
        gw_ = fc.vnoise3(sP, 2.5, 78, octaves=2) - 0.5
        g_ = (0.5 + 0.5 * np.cos(gn_ * th + 2.2 * gw_)) ** 6
        sfr_ = np.clip(s_cm / hmax_cm, 0, 1)
        w_ = np.clip((sfr_ - (1 - go_)) / max(go_, 1e-6), 0, 1) ** 1.3 * top_
        mgroove = g_ * w_
        mask[top_] = np.clip(mask[top_] + gk_ * mgroove[top_], 0, 1)
if top_.any() and not LOOK.get("scales_k") and not LOOK.get("shag_cm"):
    # bald caps (oyster preset; off by default, so every earlier species rebuilds unchanged) [p]:
    # top_streak [k, streaks round the cap]: faint radial streaks (R3/R4 caps: innate radial lines), faded at the pole;
    # top_disc [k, radius share]: darker toward the cap centre over the stem (S2 "fading ... becoming two-toned");
    # top_mask_hold [lo, hi]: the cap sits at this share of its sourced light -> dark range (the scale / shag blocks
    # above have their own top_mask_mid)
    if LOOK.get("top_grad"):   # [centre, margin, pow]: cap mask from the centre to the margin along the plan radius, the
        # noise kept as +-0.35 variation (enoki round 1 myco: S2 "centre chestnut ... paler toward the edge"); off by default [p]
        c_, m_, gp_ = LOOK["top_grad"]
        mask[top_] = np.clip(c_ + (m_ - c_) * capr[top_] ** gp_ + 0.35 * (mask[top_] - 0.5), 0, 1)
    if LOOK.get("top_striate"):   # [count, depth units, outer share, mask k] (fir-cone mushroom 30 Oct; off by default):
        # fine radial lines over the outer share of a bald cap, deepening toward the margin, a little darker in the
        # furrows (S1 "striate margin"; count and depth are drawing choices, no sourced striation count) [p]
        sn_, sd_, so_, sk_ = LOOK["top_striate"]
        sw_ = fc.vnoise3(P * (plan.get("cm_per_unit") or 1.0), 3.0, 79, octaves=2) - 0.5
        sg_ = (0.5 + 0.5 * np.cos(sn_ * th + 1.5 * sw_)) ** 4
        mstri = sg_ * np.clip((capr - (1 - so_)) / max(so_, 1e-6), 0, 1) ** 1.2 * top_
        mask[top_] = np.clip(mask[top_] + sk_ * mstri[top_], 0, 1)
    if LOOK.get("top_streak"):
        k_, n_ = LOOK["top_streak"]
        fq_ = np.stack([np.cos(th) * n_ / (2 * np.pi), np.sin(th) * n_ / (2 * np.pi), capr * 2.5], -1)
        st_ = fc.vnoise3(fq_, 1.0, 91, octaves=3) - 0.5
        mask[top_] += k_ * st_[top_] * pole_w[top_]
    if LOOK.get("top_val_noise"):   # [k, per cm]: soft blotchy light/dark patches inside the cap's sourced hexes (bay
        # bolete round 2 realism: a uniform dome reads as clay); off by default [p]
        vn_ = fc.vnoise3(P * (plan.get("cm_per_unit") or 1.0), LOOK["top_val_noise"][1], 77, octaves=3)
        mask[top_] += LOOK["top_val_noise"][0] * (vn_[top_] - 0.5)
    if LOOK.get("top_marble"):
        # [k, per cm, fade radius share] (beech mushroom round 1 myco, S9 "darker marbled spots spreading from the
        # centre"): darker patches toward top_dark, separated by paler veins (ridged noise), strongest at the cap centre
        # and gone by the fade radius; off by default [p]
        mk_, mf_, mr_ = LOOK["top_marble"]
        mn_ = fc.vnoise3(P * (plan.get("cm_per_unit") or 1.0), mf_, 79, octaves=3)
        spot_ = np.clip((mn_ - 0.45) / 0.15, 0, 1) * np.clip(np.abs(mn_ - 0.5) / 0.04, 0, 1)   # veins where mn ~ 0.5
        mask[top_] += mk_ * (spot_ * np.clip(1 - capr / mr_, 0, 1) ** 1.2)[top_]
    if LOOK.get("top_disc"):
        k_, fr_ = LOOK["top_disc"]
        mask[top_] += k_ * np.clip(1 - capr[top_] / fr_, 0, 1) ** 1.5
    if LOOK.get("top_mask_hold"):
        lo_, hi_ = LOOK["top_mask_hold"]
        mask[top_] = lo_ + (hi_ - lo_) * np.clip(mask[top_], 0, 1)
if LOOK.get("top_rings") and top_.any():
    # top_rings [count, k, inner share, outer share, sharpness, wobble, break, per cm] (saffron milk cap WEAK5, 30 Oct;
    # off by default): concentric darker zones round the cap centre between the inner and outer share of the plan
    # radius, in the game mask (toward the cap's dark hex) so the game tint shows them too; wobble = uneven ring
    # outlines, break 0..1 = rings broken into flecks by noise at `per cm` (R1: zones of darker flecks on a paler ground;
    # R2: many fine rings). Counts and widths are drawing choices [p]
    tr_ = list(LOOK["top_rings"]) + [None] * 8
    rn_, rk_, ri_, ro_ = tr_[0], tr_[1], tr_[2] or 0.2, tr_[3] or 0.95
    rsh_, rwb_, rbk_, rpc_ = tr_[4] or 3.0, tr_[5] or 0.0, tr_[6] or 0.0, tr_[7] or 3.0
    cpu_r = plan.get("cm_per_unit") or 1.0
    s_ = np.clip((capr - ri_) / max(ro_ - ri_, 1e-6), 0, 1)
    ph_r = rn_ * s_ + rwb_ * (fc.vnoise3(P * cpu_r, 0.6, 141, octaves=2) - 0.5) * 2
    band_ = (0.5 + 0.5 * np.cos(2 * np.pi * ph_r)) ** rsh_
    ew_ = np.clip(np.minimum(capr - ri_, ro_ - capr) / 0.06, 0, 1)
    band_ = band_ * ew_ * ew_ * (3 - 2 * ew_)
    if rbk_:
        fn_r = fc.vnoise3(P * cpu_r, rpc_, 143, octaves=2)
        band_ = band_ * np.clip(1 - rbk_ + rbk_ * 2.2 * (fn_r - 0.35), 0, 1)
    mask[top_] = np.clip(mask[top_] + rk_ * band_[top_], 0, 1)
zone_t = None
TZ = LOOK.get("top_zones")
if TZ and isinstance(TZ, list) and top_.any():
    # shelf (northern red belt S2: "orange to red, varnished zones of color toward the margin ... red to dark brownish
    # red or gray-brown toward the point of attachment ... a fairly thick white to pale yellowish marginal zone"):
    # concentric colour zones following the outline, from the rim (0, the lightest sampled hex) to the wood (1, the
    # darkest); zone_rim = share held in the rim hex (pale marginal zone), zone_wob = wavy zone boundaries, zone_lines
    # [k, count] = thin darker growth lines between zones. The game mask = the zone position (base = rim hex, dark =
    # wood hex); the stills colour runs through every sampled hex. Widths and wobble [p]
    zr_ = LOOK.get("zone_rim", 0.12)
    zt_ = np.clip(1 - capr, 0, 1)
    if LOOK.get("zone_wood") and shape.get("theta") is not None:
        # zone_wood 0..1 (shelf round 2, myco: "centre the bands on the attached edge so they run parallel to the
        # margin"): zone position = share of the way from the wood line to the margin along the bracket's depth, so the
        # darkest zone lies along the whole attachment, not as a bullseye round its middle; blended with 1 - capr [p]
        R_ = shape["cap_d_units"] / 2
        xw_, yw_ = rad * np.cos(th), rad * np.sin(th)
        u_ = np.clip(xw_ / np.sqrt(np.maximum(R_ * R_ - yw_ * yw_, 1e-6 * R_ * R_)), 0, 1)
        u_ = np.where(capr > 0.999, 1.0, u_)
        zt_ = (1 - LOOK["zone_wood"]) * zt_ + LOOK["zone_wood"] * (1 - u_)
    zt_ = zt_ + LOOK.get("zone_wob", 0.0) * (fc.vnoise3(P * 6.0, 1.0, 95, octaves=2) - 0.5) * 2 * np.clip(zt_ / 0.1, 0, 1)
    zone_t = np.clip((zt_ - zr_) / max(1 - zr_, 1e-6), 0, 1) ** LOOK.get("zone_pow", 1.0)   # <1: darker zones wider [p]
    zl_ = LOOK.get("zone_lines")
    if zl_:
        ln_ = np.abs(np.sin(np.pi * zl_[1] * zone_t + 1.5 * fc.vnoise3(P * 4.0, 1.0, 96)))
        zone_t = np.clip(zone_t + zl_[0] * (1 - ln_) ** 6 * (zone_t > 0), 0, 1)
    mask[top_] = zone_t[top_]
flakes = np.zeros(len(P))
if LOOK.get("flakes_k") and shape.get("ring_z"):
    # S3: "Below the insubstantial membranous double ring, the surface of the stem is flaky" [p] drawing
    below = (zz < shape["ring_z"] - 0.002) & ((tpart == 0) | (tpart == 3))
    if LOOK.get("flake_cm"):   # isotropic raised flakes / wool tufts ~flake_cm across, no vertical direction [p]
        Pc = P * (plan.get("cm_per_unit") or 1.0)
        fl = fc.voronoi_f1(Pc + 0.08 * (np.stack([fc.vnoise3(Pc, 6.0, 58 + i_) for i_ in range(3)], -1) - 0.5),
                           1.0 / LOOK["flake_cm"], 57, 1.0)
        fn = fc.vnoise3(Pc, 1.0 / LOOK["flake_cm"] * 2.5, 59, octaves=2)
        flakes = np.clip((0.42 - fl + 0.5 * (fn - 0.5)) / 0.08, 0, 1) * below
    else:
        fq = np.stack([np.cos(th) * 3.0, np.sin(th) * 3.0, zz * 9.0], -1)
        fl = fc.voronoi_f1(fq, 7.0, 57, 0.9)
        flakes = np.clip((0.5 - fl) / 0.25, 0, 1) ** 2 * below
    mask = np.clip(mask + LOOK.get("flake_mask", 0.12) * flakes * below, 0, 1)
ring_top = ring_und = np.zeros(len(P), bool)
ring_dust = np.zeros(len(P))
ring_hgt = np.zeros(len(P))
ring_gv = np.zeros(len(P))
ring_udark = np.zeros(len(P))
RL = LOOK.get("ring_look")
if RL and shape.get("ring_idx"):
    # ring_look {hex, k, grooves [count, depth], slits [count, depth], dust [k, hex], dust_grooves, groove_shade}
    # (off by default) [p]:
    # wine cap S8 "thick, white to yellowish ring that is finely grooved on its upper surface (and often blackened by
    # spores) and radially split or 'cogwheeled' on its underside". Ring paler toward hex (stills colour; the game mask
    # only lightens it), fine radial grooves on the top face, deeper radial slits on the underside, spore dust on the
    # top face strongest next to the stem. Counts, depths and hexes are drawing choices [p]
    i0_, ie_, iend_ = shape["ring_idx"]
    ring_und = (tpart == 0) & (seg > i0_) & (seg <= ie_)
    ring_top = (tpart == 0) & (seg > ie_) & (seg <= iend_)
    ring_all = ring_und | ring_top
    if RL.get("grooves"):
        gn_, gd_ = RL["grooves"]
        g_ = np.abs(np.sin(0.5 * gn_ * th + 0.6 * fc.vnoise3(P, 300.0, 81)))
        ring_hgt[ring_top] -= gd_ * (1 - g_[ring_top]) ** 4
        ring_gv = (1 - g_) ** 4 * ring_top     # groove valley weight on the top face (dust_grooves, groove_shade)
    if RL.get("slits"):
        sn_, sd_ = RL["slits"]
        sl_ = np.abs(np.sin(0.5 * sn_ * th + 0.8 * fc.vnoise3(P, 200.0, 82)))
        cut_ = np.clip((0.25 - sl_) / 0.2, 0, 1)
        ring_hgt[ring_und] -= sd_ * cut_[ring_und]
        mask[ring_und] = np.clip(mask[ring_und] + 0.5 * cut_[ring_und], 0, 1)
    if RL.get("dust"):
        segt_ = np.clip((vv - np.interp(ie_, np.arange(len(ARC)), ARC)) /
                        max(np.interp(iend_, np.arange(len(ARC)), ARC) - np.interp(ie_, np.arange(len(ARC)), ARC), 1e-6), 0, 1)
        dn_ = fc.vnoise3(P, 160.0, 83, octaves=3)
        if RL.get("dust_grooves") and RL.get("grooves"):
            # wine cap round 2 (myco): spore dust settles into the fine grooves as a dusting, patchy, strongest next
            # to the stem, instead of random specks [p]
            pn_ = np.clip((fc.vnoise3(P, 40.0, 84, octaves=2) - 0.3) / 0.35, 0, 1)
            ring_dust[ring_top] = (np.clip(1.6 * ring_gv[ring_top] ** 0.5, 0, 1) * (0.35 + 0.65 * (1 - segt_[ring_top]))
                                   * pn_[ring_top] * RL["dust"][0])
        elif RL.get("dust_band"):
            # spring fieldcap round 1 (myco: S3 "a brown upper edge"): a soft spore-brown band on the upper part of the
            # ring's top face, from the stem out over dust_band of it; the hanging edge stays white [p]
            bw_ = RL["dust_band"]
            bt_ = np.clip((segt_[ring_top] - (1 - bw_)) / max(bw_, 1e-6), 0, 1)
            pn_ = 0.55 + 0.45 * np.clip((fc.vnoise3(P, 60.0, 84, octaves=3)[ring_top] - 0.25) / 0.5, 0, 1)
            ring_dust[ring_top] = bt_ ** 0.6 * pn_ * RL["dust"][0]
        else:
            ring_dust[ring_top] = np.clip((dn_[ring_top] - 0.72 + 0.4 * segt_[ring_top]) / 0.14, 0, 1) * RL["dust"][0]
    mask[ring_all] *= 1 - RL.get("k", 0.6)
    if RL.get("under_dark"):   # [k, patches per cm] (dark honey fungus 30 Oct; off by default): S4 "a whitish double
        # ring with distinctive dark brown or black scales on its underside": ragged dark patches on the ring's underside
        # (and its hanging edge), toward the stem's dark tone, after the ring is paled [p]
        uk_, uf_ = RL["under_dark"][:2]
        un_ = fc.vnoise3(P * (plan.get("cm_per_unit") or 1.0), uf_, 86, octaves=3)
        ring_udark[ring_und] = uk_ * np.clip((un_[ring_und] - 0.45) / 0.15, 0, 1)
        mask[ring_und] = np.clip(mask[ring_und] + ring_udark[ring_und], 0, 1)
    mask = np.clip(mask + 0.8 * ring_dust, 0, 1)
if LOOK.get("edge_pale") and under.any():   # S7: gills "with a whitish edge": crests paler [p]
    mask[under] = np.clip(mask[under] - LOOK["edge_pale"] * ridge[under] ** 3, 0, 1)
dent = fc.voronoi_f1(P, 1 / 0.03, 13)
hgt = 0.6 * 0.0015 / 0.14 * dent
if "stem_dent_k" in LOOK:      # stem and foot thumbprint dents scaled (e.g. a smooth stem)
    hgt[(tpart == 0) | (tpart == 3)] *= LOOK["stem_dent_k"]
if "top_dent_k" in LOOK:       # cap-top thumbprint dents scaled (less hammered)
    hgt[tpart == 2] *= LOOK["top_dent_k"]
if "under_dent_k" in LOOK:     # underside thumbprint dents scaled (pore surface: ~5 mm dents read as a hammered stucco,
    hgt[under] *= LOOK["under_dent_k"]   # northern red belt round 1 myco: S3 "3-5 round pores per mm") [p]
amp = {"false_gills": 0.8 * 0.004, "gills": 0.8 * 0.006, "pores": 0.8 * 0.002, "teeth": 0.8 * 0.005}.get(kind, 0.0) / 0.14
rk = LOOK.get("ridge_taper", 0.0)   # ridges deepest at the margin, shallower toward and down the stem [p]
hgt[under] += LOOK.get("under_relief_k", 1.0) * amp * ridge[under] * (1 - rk * (1 - radial_t[under]))
hgt[stemt] += (LOOK.get("under_relief_k", 1.0) if LOOK.get("relief_match") else 1.0) * amp * ridge[stemt] * (1 - rk)
# relief_match: the folds keep their underside depth where they run onto the stem, so no step (hard ring) at the join [p]
if LOOK.get("fibre_k"):         # fine fibres along the profile on cap top, stem and foot (S12 "finely velutinous") [p]
    arc_ = np.interp(vv, ARC, np.concatenate([[0], np.cumsum(seg_len)]))
    fib = fc.vnoise3(np.stack([np.cos(th) * 25, np.sin(th) * 25, arc_ * 6], -1), 1.0, 41, octaves=2)
    fk_ = np.full(len(P), LOOK["fibre_k"])
    if "stem_fibre" in LOOK:      # stem fibres scaled: [above the ring, below it] (S3 flaky below, not combed) [p]
        sf2 = (tpart == 0) | (tpart == 3)
        rz_ = shape.get("ring_z") or 1e9
        fk_[sf2 & (zz >= rz_)] *= LOOK["stem_fibre"][0]
        fk_[sf2 & (zz < rz_)] *= LOOK["stem_fibre"][1]
    if "top_fibre" in LOOK:       # cap-top fibres scaled on their own (oyster round 1 myco: S2 "bald", streaks too strong) [p]
        fk_[tpart == 2] *= LOOK["top_fibre"]
    hgt[~under] += fk_[~under] * 0.0023 * (fib[~under] - 0.5) * pole_w[~under]
if stem_streak.any():   # the streaks as shallow lengthwise ridges too (S11) [p]
    hgt += LOOK.get("stem_streak_h", 0.0006) * stem_streak
if stem_net.any():   # the net as raised ridges (relief units = model units) [p]
    hgt += LOOK["stem_net"][4] * stem_net
if scales.any():
    hgt += LOOK.get("scale_h", 0.0006) * scales
if flakes.any():
    hgt += LOOK.get("flake_h", 0.0008) * flakes
hgt += ring_hgt
if shag.any():
    hgt += LOOK.get("shag_h", 0.008) * shag
if mgroove.any():
    hgt -= LOOK["margin_grooves"][1] * mgroove
if mstri.any():
    hgt -= LOOK["top_striate"][1] * mstri
if soil.any():
    hgt += soil * 0.0012 / 0.14 * fc.vnoise3(P, 120.0, 33, octaves=2)
if LOOK.get("top_nap") and top_.any():
    # top_nap [nap h, nap per cm, wrinkle h, wrinkle count, wrinkle reach] (bitter oyster round 1 myco: S1 "dry; finely
    # velvety to woolly; often becoming wrinkled"): a fine woolly bump over the cap top plus low radial wrinkles that
    # fade out from the stem side by reach x R; heights in model units [p]; off by default
    nh_, npc_, wh_, wn_, wr_ = LOOK["top_nap"]
    cpn_ = plan.get("cm_per_unit") or 1.0
    nap_ = fc.vnoise3(P * cpn_, npc_, 93, octaves=2) - 0.5
    ww_ = fc.vnoise3(P * cpn_, 3.0, 94, octaves=2) - 0.5
    wrk_ = (0.5 + 0.5 * np.cos(wn_ * th + 5.0 * ww_)) ** 3 * np.clip(1 - capr / max(wr_, 1e-6), 0, 1) ** 1.2
    hgt[top_] += (nh_ * nap_[top_] - wh_ * wrk_[top_]) * pole_w[top_]
rough = np.where(tpart == 2, LOOK.get("top_rough", 0.45), np.where(under, LOOK.get("under_rough", 0.55), LOOK.get("stem_rough", 0.6))) + 0.1 * (clayfac - 0.5)   # M1 still's roughness [p]
rough = rough * (1 - soil) + 0.95 * soil
if zone_t is not None and LOOK.get("zone_rough"):
    # [rim, varnished middle, wood]: matte pale rim, varnished-looking zones (S2 "varnished zones"), duller old base [p]
    zr0, zr1, zr2 = LOOK["zone_rough"]
    zz_r = np.where(zone_t < 0.5, zr0 + (zr1 - zr0) * np.clip(zone_t / 0.25, 0, 1), zr1 + (zr2 - zr1) * (zone_t - 0.5) / 0.5)
    rough[top_] = zz_r[top_] + 0.08 * (clayfac[top_] - 0.5)
if LOOK.get("top_rough_var"):   # cap roughness broken up by noise, +- top_rough_var (no even vinyl glint) [p]
    rough[tpart == 2] += LOOK["top_rough_var"] * 2 * (fc.vnoise3(P, 40.0, 78, octaves=2)[tpart == 2] - 0.5)

# photo maps (local-materials output) blended in as detail: height added, roughness and light/dark multiplied
tex = plan.get("texture", {})
PART_IDS = {"stem": [0, 3], "under": [1], "top": [2], "foot": [3], "all": [0, 1, 2, 3]}
jobs = []
if tex.get("source") == "photo" and tex.get("parts"):          # one photo per part (texture.parts.<part>)
    jobs = [(PART_IDS[k], dict(tex, **v)) for k, v in tex["parts"].items()]
elif tex.get("source") == "photo" and tex.get("maps_dir"):
    jobs = [(PART_IDS["all"], tex)]
for pids, tj in jobs:
    md = tj["maps_dir"]
    sel = np.isin(tpart, pids)

    def find(suffix):
        for f in sorted(os.listdir(md)):
            if f.endswith(suffix):
                return os.path.join(md, f)
    cpu = plan.get("cm_per_unit") or 1.0
    patch_u = tj.get("patch_cm", 2.0) / cpu                     # one photo tile in model units
    s_ = (th * rad) / patch_u % 1.0
    t_ = np.interp(vv, ARC, np.concatenate([[0], np.cumsum(seg_len)])) / patch_u % 1.0
    if tj.get("radial"):   # cap top: tile along the radius so photo fibrils run radially, as on a cap
        s_ = (th / (2 * np.pi)) * tj.get("radial_repeat", 12) % 1.0
    elif shape.get("tex_warp"):   # flat-ish warped sheets (shelf): plan projection, no pinch toward the pole [p]
        s_, t_ = P[:, 0] / patch_u % 1.0, P[:, 1] / patch_u % 1.0

    tri_ = None
    if tj.get("proj") == "triplanar":
        # round bodies (truffle balls): three plane projections blended by the surface normal, so the photo has no
        # rings round the pole and no seam down the u wrap (wine-colored pogie, 30 Oct 2026); off by default [p]
        g_r = np.gradient(rad.reshape(TH, TW), axis=0).ravel()
        g_z = np.gradient(zz.reshape(TH, TW), axis=0).ravel()
        nrm_ = np.abs(np.stack([g_z * np.cos(th), g_z * np.sin(th), -g_r], -1))
        nrm_ /= np.maximum(nrm_.sum(1, keepdims=True), 1e-12)
        w3_ = nrm_ ** 4
        w3_ /= np.maximum(w3_.sum(1, keepdims=True), 1e-12)
        Pu_ = P / patch_u
        tri_ = (w3_, [(Pu_[:, 1], Pu_[:, 2]), (Pu_[:, 0], Pu_[:, 2]), (Pu_[:, 0] + 0.37, Pu_[:, 1] + 0.61)])

    def sample(path):
        img = fc.load_png(path)
        h_, w_ = img.shape[:2]
        if tri_ is not None:
            return sum(tri_[0][:, i] * img[((b % 1.0) * h_).astype(int) % h_, ((a % 1.0) * w_).astype(int) % w_, 0]
                       for i, (a, b) in enumerate(tri_[1]))
        return img[(t_ * h_).astype(int) % h_, (s_ * w_).astype(int) % w_, 0]
    k = tj.get("detail_k", 0.5)
    if tj.get("radial"):
        sel = sel & (pole_w > 0.001)
        kw_ = pole_w
    else:
        kw_ = np.ones(len(P))
        if LOOK.get("photo_pole_fade"):   # u-tiled photo pinches to a star at the cap apex: fade it out there [p]
            kw_ = pole_w.copy()
    hp, rp, cp = find("_height.png"), find("_roughness.png"), find("_base_color.png")
    if hp:
        hs = sample(hp)
        hgt[sel] += tj.get("height_units", 0.0004) * (hs[sel] - hs[sel].mean()) * kw_[sel]
    if rp:
        rs = sample(rp)
        rough[sel] *= 1 + k * kw_[sel] * (rs[sel] / max(rs[sel].mean(), 1e-4) - 1)
    if cp:   # colour_mode detail: only the photo's light/dark variation, never its hue
        cs = sample(cp)
        mask[sel] = np.clip(mask[sel] - k * kw_[sel] * 0.5 * (cs[sel] / max(cs[sel].mean(), 1e-4) - 1), 0, 1)
    log("photo maps blended from", md, "on parts", pids)

if LOOK.get("flush"):
    # [k, patch cm, cover share]: patchy flush toward each part's dark hex over ~cover of the surface, pale base between
    # (wine-colored pogie r1 myco: S1 "becoming vinaceous red"; the hex stays the profile's dark one); off by default [p]
    k_, pcm_, cov_ = LOOK["flush"][:3]
    sft_ = LOOK["flush"][3] if len(LOOK["flush"]) > 3 else 0.06   # 4th value: edge softness (noise units) [p]
    fq_ = (plan.get("cm_per_unit") or 1.0) / pcm_
    Pw_ = P + 0.6 / fq_ * (np.stack([fc.vnoise3(P, 2 * fq_, 82 + i_, octaves=2) for i_ in range(3)], -1) - 0.5)   # ragged
    fn_ = fc.vnoise3(Pw_, fq_, 81, octaves=3)
    nf_ = ~((tpart == 3) | under) if not nostem else np.ones(len(P), bool)
    if len(LOOK["flush"]) > 4:   # 5th value: only these part ids (saffron milk cap: granular cap only, the stem has its
        # own pits); default top + stem [p]
        nf_ = nf_ & np.isin(tpart, LOOK["flush"][4])
    thr_ = np.quantile(fn_[nf_], 1 - cov_)
    fl_ = np.clip((fn_ - thr_) / sft_ + 0.3, 0, 1) * nf_ * (1 - soil)
    mask = mask + k_ * fl_ * (1 - mask)
if LOOK.get("stem_pits"):
    # [k, pit cm, cover share, depth cm, foot bias] (saffron milk cap, S5 "a random sprinkling of shallow bright-orange
    # pits (known as scrobiculations), especially near the base", S6 "pot-holes on the stem surface"): round shallow
    # pits of mixed size on stem + foot, mask toward the stem's dark hex, a small dip in the height; foot bias > 0 keeps
    # more of them toward the foot. Sizes and counts are drawing choices [p]; off by default
    sp_v = list(LOOK["stem_pits"]) + [0.0]
    pk_, pcm_, pcov_, pdep_, pfb_ = sp_v[:5]
    cpu3_ = plan.get("cm_per_unit") or 1.0
    sfp_ = ((tpart == 0) | (tpart == 3)) & (h_t < 0.85)
    if len(LOOK["stem_pits"]) > 5:
        # 6th value count [, oval]: that many pits scattered on the stem surface itself (saffron milk cap round 1 myco:
        # the 3D Voronoi cells mostly miss a thin stem, so only 2-3 pits showed). Height share h = 0.85 u^(1 + 2 bias):
        # denser toward the foot; distance measured round the stem (arc) and along it, pits oval (7th value, along x
        # across, default 1.4) [p]
        rs_ = np.random.RandomState(143)
        npit_ = int(LOOK["stem_pits"][5])
        ov_ = LOOK["stem_pits"][6] if len(LOOK["stem_pits"]) > 6 else 1.4
        # 8th / 9th values [h lo, h hi] (saffron milk cap round 2 myco: pits at the very foot read as a flat orange end
        # disc and two sat just under the gills): pits only between these height shares; default 0 / 0.85 [p]
        phl_ = LOOK["stem_pits"][7] if len(LOOK["stem_pits"]) > 7 else 0.0
        phh_ = LOOK["stem_pits"][8] if len(LOOK["stem_pits"]) > 8 else 0.85
        ph_ = phl_ + (phh_ - phl_) * rs_.rand(npit_) ** (1 + 2 * pfb_)
        pth_ = rs_.rand(npit_) * 2 * np.pi
        prr_ = 0.5 * pcm_ * (0.6 + 0.8 * rs_.rand(npit_))                 # each pit its own radius, cm
        pit_ = np.zeros(len(P))
        ids_ = np.nonzero(sfp_)[0]
        zc_, rc_, tc_ = zz[ids_] * cpu3_, rad[ids_] * cpu3_, th[ids_]
        for i_ in range(npit_):
            dth_ = np.angle(np.exp(1j * (tc_ - pth_[i_])))
            dz_ = (zc_ - ph_[i_] * ztop * cpu3_) / ov_
            d_ = np.sqrt((rc_ * dth_) ** 2 + dz_ ** 2) / prr_[i_]
            pit_[ids_] = np.maximum(pit_[ids_], np.clip(1 - d_, 0, 1) ** 0.6)
        pit_ *= (1 - soil)
    else:
        f1_, _f2, cid_ = fc.voronoi_f12(P * cpu3_, 1.0 / (2.6 * pcm_), 143, 1.0)
        keep_ = cid_ < pcov_ * (1 + pfb_ * (1 - 2 * h_t))
        rr_ = (0.5 / 2.6) * (0.6 + 0.8 * np.modf(cid_ * 97.31)[0])           # each pit its own radius, cell units
        pit_ = np.clip(1 - f1_ / rr_, 0, 1) ** 0.6 * keep_ * sfp_ * (1 - soil)
    mask = np.clip(mask + pk_ * np.clip(pit_ * 3, 0, 1) * (1 - mask), 0, 1)
    hgt -= (pdep_ / cpu3_) * pit_
    stem_pit_ = pit_
    log("stem pits:", int((pit_ > 0.2).sum()), "texels")
if LOOK.get("fibril"):
    # [k, per cm]: fine appressed fibrils in random directions (S2 pogie "fibrillosae"): three noises stretched along
    # three fixed directions, the strongest wins; low amplitude relief; fibril_pale lightens the crests (default 0) [p]
    k_, pc_ = LOOK["fibril"]
    Pc_ = P * (plan.get("cm_per_unit") or 1.0) * pc_
    fb_ = np.zeros(len(P))
    for i_, d_ in enumerate(([0.8, 0.6, 0.0], [-0.3, 0.5, 0.81], [0.5, -0.4, 0.77])):
        d_ = np.array(d_) / np.linalg.norm(d_)
        Q_ = Pc_ + (0.1 - 1) * (Pc_ @ d_)[:, None] * d_[None, :]
        fb_ = np.maximum(fb_, fc.vnoise3(Q_, 1.0, 95 + i_, octaves=2))
    fb_ = np.clip((fb_ - 0.55) / 0.3, 0, 1) * (1 - soil)
    if LOOK.get("fibril_parts"):   # only these part ids (bird's nest: fibrous outside, bald inside); default all [p]
        fb_ = fb_ * np.isin(tpart, LOOK["fibril_parts"])
    hgt += k_ * 0.0023 * fb_
    mask = np.clip(mask - LOOK.get("fibril_pale", 0.0) * fb_, 0, 1)
lumps_ = None
if LOOK.get("top_lumps") and top_.any():
    # [height cm, cell cm, centre pow, smooth rim share, hollow mask k, game share] (red-juice tooth round 1, both
    # critics: S1 "bumpy surface", S6 "develops knobs"; off by default): low rounded knobs on the cap top (smooth Voronoi
    # cells, broken by noise), strongest toward the centre, fading to 0 over the outer rim share so the thin margin stays
    # smooth. Stills + hero: lifted as real relief (the cap-top displacement, as shag_disp_cm); the game maps get
    # `game share` of it in the normal map. hollow k darkens the mask in the hollows between knobs, so the dark / red
    # zones sit in the relief, not as an airbrushed blush. Sizes [p]
    tl_ = list(LOOK["top_lumps"]) + [0.0] * 6
    hcm_, ccm_, cp_, rs_, hk_ = tl_[0], tl_[1], tl_[2] or 1.0, tl_[3] or 0.15, tl_[4]
    gsh_ = LOOK["top_lumps"][5] if len(LOOK["top_lumps"]) > 5 else 0.25
    cpu2_ = plan.get("cm_per_unit") or 1.0
    Pc_ = P * cpu2_
    Pw_ = Pc_ + 0.35 * ccm_ * (np.stack([fc.vnoise3(Pc_, 1.0 / ccm_, 131 + i_) for i_ in range(3)], -1) - 0.5)
    f1_ = fc.voronoi_f1(Pw_, 1.0 / ccm_, 133, 0.9)
    kb_ = np.clip(1 - f1_ / 0.62, 0, 1)
    kb_ = kb_ * kb_ * (3 - 2 * kb_) * (0.6 + 0.8 * fc.vnoise3(Pc_, 0.5 / ccm_, 135))
    rw_ = np.clip((1 - capr) / rs_, 0, 1)
    wt_ = top_ * (rw_ * rw_ * (3 - 2 * rw_)) * np.clip(1 - capr, 0, 1) ** (cp_ - 1)
    lumps_ = kb_ * wt_
    hgt += gsh_ * (hcm_ / cpu2_) * lumps_
    if hk_:   # hollows further along the colour zones (stills colour) and the mask (game) [p]
        inc_ = hk_ * (1 - kb_[top_]) * wt_[top_] * (0.4 + 0.6 * mask[top_])
        mask[top_] = np.clip(mask[top_] + inc_, 0, 1)
        if zone_t is not None:
            zone_t[top_] = np.clip(zone_t[top_] + inc_, 0, 1)
if LOOK.get("pole_flat") and top_.any():
    # relief fades out toward the cap apex: texel columns crowd there, so any relief turns into a dark normal-map dot
    # (oyster round 0) [p]; off by default
    w_ = np.clip(capr / LOOK["pole_flat"], 0, 1)
    hgt[top_] *= (w_ * w_ * (3 - 2 * w_))[top_]
if LOOK.get("under_pole_even") and under.any():
    # underside mask and roughness evened out where its texel columns crowd (shelf: the middle of the wood line), so
    # map filtering draws no radial fan there (northern red belt round 1 realism: "texture-pinch singularity") [p]
    w_ = np.clip(radial_t[under] / LOOK["under_pole_even"], 0, 1)
    w_ = w_ * w_ * (3 - 2 * w_)
    mask[under] = mask[under].mean() + (mask[under] - mask[under].mean()) * w_
    rough[under] = rough[under].mean() + (rough[under] - rough[under].mean()) * w_
if LOOK.get("under_pole_flat") and under.any():
    # underside relief fades out where its texel columns crowd together (shelf: the middle of the wood line) [p]
    w_ = np.clip(radial_t / LOOK["under_pole_flat"], 0, 1)
    hgt[under] *= (w_ * w_ * (3 - 2 * w_))[under]
H = fc.gblur(hgt.reshape(TH, TW), 1.5, wrap)
if LOOK.get("under_blur") and under.any():
    # under_blur (grey inkcap round 1; off by default): a smaller height blur (texels) on the underside only, so crowded
    # gills with short gills between them (S3 L = 45-60, l = 3-7: ~5 texels apart at 1024 px) are not blurred into
    # one ridge [p]
    H = np.where(under.reshape(TH, TW), fc.gblur(hgt.reshape(TH, TW), LOOK["under_blur"], wrap), H)
du = np.maximum((2 * np.pi if wrap else (shape["theta"][1] - shape["theta"][0])) * rad.reshape(TH, TW) / TW, 1e-4)
dv = seg_len.sum() / TH
if shape.get("tex_warp"):   # texel sizes measured on the true (warped) surface [p]
    Pg_ = P.reshape(TH, TW, 3)
    du = np.linalg.norm(np.gradient(Pg_, axis=1), axis=-1)
    dv = np.linalg.norm(np.gradient(Pg_, axis=0), axis=-1)
    du = np.maximum(du, 0.25 * np.median(du))   # texel columns crowd at a pole: no exploding slopes (starburst) [p]
    dv = np.maximum(dv, 0.25 * np.median(dv))
elif VW:   # rows are not evenly spread along the arc: real arc length per texel row, row by row
    cum_r = np.concatenate([[0], np.cumsum(seg_len)])
    vr_ = (np.arange(TH) + 0.5) / TH
    dv = np.maximum(np.gradient(np.interp(vr_, ARC, cum_r)), 1e-6)[:, None] * np.ones((1, TW))
if LOOK.get("blur_iso") and wrap:
    # round bodies: texel columns crowd toward a pole, so the fixed 1.5-texel blur leaves relief stretched along the
    # meridians: radial streaks converging on the apex (wine-colored pogie r2, both critics). Each row gets an extra u
    # blur so the blur is the same width on the surface (blur_iso = width in v texels); off by default [p]
    dvr_ = (dv if np.ndim(dv) else dv * np.ones_like(du))
    sg_ = np.sqrt(np.maximum((LOOK["blur_iso"] * dvr_[:, :1] / du[:, :1]) ** 2 - 1.5 ** 2, 0))   # extra sigma, texels
    fk_ = np.fft.rfftfreq(TW)[None, :]
    gk_ = np.exp(-2 * (np.pi * sg_ * fk_) ** 2)
    H = np.fft.irfft(np.fft.rfft(H, axis=1) * gk_, n=TW, axis=1)
    mask = np.clip(np.fft.irfft(np.fft.rfft(mask.reshape(TH, TW), axis=1) * gk_, n=TW, axis=1), 0, 1).ravel()
if wrap:
    gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * du)
else:
    gx = np.gradient(H, axis=1) / du
gy = np.zeros_like(H)
gy[1:-1] = (H[2:] - H[:-2]) / (2 * (dv[1:-1] if np.ndim(dv) else dv))
nrm = np.stack([-gx, -gy, np.ones_like(H)], -1)
nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)

for pid_x, v0_, v1_, mv_, rv_ in EXTRA_TONE:   # extra meshes with their own tone (bird's nest eggs); none for earlier shapes
    sel_x = (tpart == pid_x) & (vv >= v0_) & (vv <= v1_)
    mask[sel_x] = mv_
    if rv_ is not None:   # flat normals in the band: an own-tone mesh has one uv, so no tangent frame; any relief
        # there tilts its rim normals (bird's nest round 2: a brown outline round each egg) [p]
        nrm.reshape(-1, 3)[sel_x] = (0.0, 0.0, 1.0)
    if rv_ is not None:   # own roughness (eggs 5th value; bird's nest round 2 realism: matte, not ball bearings) [p]
        rough[sel_x] = rv_
# colour preview: base -> dark by the mask, per part (linear), saved as sRGB
C = plan["colours"]
keys = fc.PART_KEYS
base = np.array([fc.hexc(C.get(k, C["top"])) for k in keys])
dark = np.array([fc.hexc(C.get(k + "_dark", C.get(k, C["top"]))) for k in keys])
col = base[tpart] * (1 - mask[:, None]) + dark[tpart] * mask[:, None]
if zone_t is not None:
    # stills colour through every sampled cap hex, rim -> wood (linear mix between neighbours), light/dark detail kept
    zh_ = np.array([fc.hexc(h_) for h_ in TZ])
    zi_ = zone_t[top_] * (len(TZ) - 1)
    i0_ = np.clip(np.floor(zi_).astype(int), 0, len(TZ) - 2)
    f_ = (zi_ - i0_)[:, None]
    f_ = f_ * f_ * (3 - 2 * f_)
    det_ = (1 + 0.25 * (clayfac[top_, None] - 0.5)) * (1 - np.clip(mask[top_] - zone_t[top_], -0.4, 0.4)[:, None])   # photo detail
    col[top_] = np.clip((zh_[i0_] * (1 - f_) + zh_[i0_ + 1] * f_) * det_, 0, 1)
if LOOK.get("top_rim") and top_.any():
    # [hex, width share, pow]: stills colour only, the cap's outer band (width share of the plan radius) fades to a paler
    # margin hex (enoki round 2 myco: S2 "margin pale yellow or cream"; the two-tone game mask cannot go paler than the
    # lightest cap hex) [p]; off by default
    hx_, wd_, pw_ = LOOK["top_rim"][:3]
    wr_ = np.clip((capr[top_] - (1 - wd_)) / max(wd_, 1e-6), 0, 1) ** pw_
    wr_ = (wr_ * wr_ * (3 - 2 * wr_))[:, None]
    col[top_] = col[top_] * (1 - wr_) + np.array(fc.hexc(hx_)) * wr_
if LOOK.get("scale_hex") and scales.any():
    # [hex, k]: stills colour only, cap scales toward this hex (dark honey fungus round 1 myco: S6 "small, tan to brown or
    # blackish scales" read paler than a dark cap when they only reach top_dark); off by default [p]
    sw2_ = np.clip(LOOK["scale_hex"][1] * scales[top_], 0, 1)[:, None]
    col[top_] = col[top_] * (1 - sw2_) + np.array(fc.hexc(LOOK["scale_hex"][0])) * sw2_
if LOOK.get("scale_tone") and scales.any() and sc_c2 is not None:
    # [tan hex, blackish hex, tip hex, tip k, tip radius] (dark honey fungus W20 myco: S6 "small, tan to brown or
    # blackish scales"; S1 "covered in brown scales"): stills colour only, each scale its own tone from tan to blackish
    # (per-scale random), the raised core paler (pale tips, critic ask from R2); off by default [p]
    t_ = sc_c2[top_][:, None] ** 0.8
    tone_ = np.array(fc.hexc(LOOK["scale_tone"][0])) * (1 - t_) + np.array(fc.hexc(LOOK["scale_tone"][1])) * t_
    sw3_ = np.clip(scales[top_], 0, 1)[:, None]
    col[top_] = col[top_] * (1 - sw3_) + tone_ * sw3_
    tw_ = np.clip(LOOK["scale_tone"][3] * sc_tip[top_] * scales[top_], 0, 1)[:, None]
    col[top_] = col[top_] * (1 - tw_) + np.array(fc.hexc(LOOK["scale_tone"][2])) * tw_
if LOOK.get("top_stain") and top_.any():
    # [count, size cm, hex, k] (saffron milk cap round 1 myco: S2 "they often develop faint pistachio-green irregular
    # patches"): stills colour only (the game mask is one hue), `count` ragged patches blended k toward hex, the first
    # one in the cap centre, the rest at random radii; sizes, count and k are drawing choices [p]; off by default
    n_s, cm_s, hx_s, k_s = LOOK["top_stain"][:4]
    cpu4_ = plan.get("cm_per_unit") or 1.0
    rs4_ = np.random.RandomState(171)
    R4_ = shape["cap_d_units"] / 2 * cpu4_
    xy_ = np.stack([capr * np.cos(th), capr * np.sin(th)], -1)[top_] * R4_
    wn_ = cm_s * 0.6 * (fc.vnoise3(P[top_] * cpu4_, 1.2 / cm_s, 173, octaves=3) - 0.5)   # ragged edges
    ws_ = np.zeros(int(top_.sum()))
    for i_ in range(int(n_s)):
        r_i = 0.0 if i_ == 0 else (0.25 + 0.6 * rs4_.rand()) * R4_
        a_i = rs4_.rand() * 2 * np.pi
        s_i = cm_s * (1.0 if i_ == 0 else 0.5 + 0.5 * rs4_.rand())
        d_i = np.linalg.norm(xy_ - [r_i * np.cos(a_i), r_i * np.sin(a_i)], axis=1) + wn_
        e_i = np.clip(1 - d_i / s_i, 0, 1)
        ws_ = np.maximum(ws_, e_i * e_i * (3 - 2 * e_i))
    ws_ = (k_s * ws_ * (0.7 + 0.6 * fc.vnoise3(P[top_] * cpu4_, 3.0, 175)))[:, None]
    col[top_] = col[top_] * (1 - ws_) + np.array(fc.hexc(hx_s)) * ws_
if LOOK.get("join_blend") and stemt.any():   # stem top blends into the hymenium colour: no hard line (S6 "merging into the cap")
    wj = np.clip(1 - (1 - h_t[stemt]) / LOOK["join_blend"], 0, 1)
    wj = LOOK.get("join_max", 0.85) * wj * wj * (3 - 2 * wj)
    mu = mask[stemt]
    if "under_mask_mid" in LOOK:
        mu = LOOK["under_mask_mid"][0] + (LOOK["under_mask_mid"][1] - LOOK["under_mask_mid"][0]) * mu
    cu = base[1] * (1 - mu[:, None]) + dark[1] * mu[:, None]
    col[stemt] = col[stemt] * (1 - wj[:, None]) + cu * wj[:, None]
if LOOK.get("gap_blend") and under.any() and gst > 0:
    # free gills: the groove round the stem apex is stem flesh, so it takes the stem colour and blends into the
    # hymenium where the gills start (no hard line where the underside meets the stem) [p]
    wg = np.clip(radial_t[under] / max(gst + LOOK.get("gill_end_soft", 0.0), 1e-6), 0, 1)
    wg = wg * wg * (3 - 2 * wg)
    cs_ = base[0] * (1 - mask[under][:, None]) + dark[0] * mask[under][:, None]
    col[under] = cs_ * (1 - wg[:, None]) + col[under] * wg[:, None]
if LOOK.get("margin_pale") and under.any():
    # the cap margin overhangs the gill ends as a pale sterile band (R2), so no thin dark line at the rim [p]
    wm = np.clip((radial_t[under] - LOOK["margin_pale"]) / max(1 - LOOK["margin_pale"], 1e-6), 0, 1) ** 0.7
    wm = wm * (0.8 + 0.4 * fc.vnoise3(P[under], 400.0, 66)[:, None].ravel())
    ct_ = base[2] * (1 - 0.1) + dark[2] * 0.1
    col[under] = col[under] * (1 - wm[:, None].clip(0, 1)) + ct_ * wm[:, None].clip(0, 1)
if LOOK.get("edge_white") and under.any():
    # S7 gills "with a whitish edge": a thin whitish line along each gill's free edge (crest), stills colour only;
    # the game mask carries it as edge_pale [p]. edge_white = [hex, weight, sharpness]
    hx_, wk_, pw_ = LOOK["edge_white"][:3]
    we_ = (wk_ * ridge[under] ** pw_ * (radial_t[under] >= shape.get("gill_start_t", 0.0)))[:, None]
    if len(LOOK["edge_white"]) > 3:   # 4th value: fade the white edges out over this share of the radius next to the
        # stem, so adnate gills do not end in a pale toothed collar round the stem top (questionable stropharia) [p]
        fe_ = np.clip((radial_t[under] - shape.get("gill_start_t", 0.0)) / max(LOOK["edge_white"][3], 1e-6), 0, 1)
        we_ = we_ * (fe_ * fe_ * (3 - 2 * fe_))[:, None]
    col[under] = col[under] * (1 - we_) + np.array(fc.hexc(hx_)) * we_
if LOOK.get("top_rim") and len(LOOK["top_rim"]) > 3 and under.any():
    # 4th value k: the same pale margin band also on the underside's outer edge at weight k (blue chanterelle round 2
    # myco: S1 "wavy margin that is initially whitish"; a funnel's rim is seen from below and the side too) [p]
    hx_, wd_, pw_, uk_ = LOOK["top_rim"][:4]
    wu_ = np.clip((capr[under] - (1 - wd_)) / max(wd_, 1e-6), 0, 1) ** pw_
    wu_ = (uk_ * wu_ * wu_ * (3 - 2 * wu_))[:, None]
    col[under] = col[under] * (1 - wu_) + np.array(fc.hexc(hx_)) * wu_
if RL and (ring_top.any() or ring_und.any()):
    rk_ = RL.get("k", 0.6)
    ra_ = ring_top | ring_und
    rc_ = np.array(fc.hexc(RL.get("hex", "#EDE4CC")))
    col[ra_] = col[ra_] * (1 - rk_) + rc_ * rk_ * (1 - 0.35 * mask[ra_][:, None])
    if RL.get("groove_shade"):   # groove valleys a little darker, so the fine grooves read at still size [p]
        col = col * (1 - RL["groove_shade"] * ring_gv[:, None])
    if ring_udark.any():   # under_dark patches keep their dark tone in the stills colour too [p]
        ud_ = ring_udark[:, None]
        # optional 3rd value: the fleck hex (dark honey fungus round 2: S4 "dark brown or black" read as near-black) [p]
        uh_ = RL["under_dark"][2] if len(RL["under_dark"]) > 2 else plan["colours"]["stem_dark"]
        col = col * (1 - ud_) + np.array(fc.hexc(uh_)) * ud_
    if RL.get("dust"):
        dd_ = ring_dust[:, None]
        col = col * (1 - dd_) + np.array(fc.hexc(RL["dust"][1])) * dd_
if soil.any():
    sc2 = fc.vnoise3(P, 25.0, 35, octaves=2)[:, None]
    sh_ = LOOK.get("soil_hex", ["#4A3626", "#2A1F17"])   # [light, dark] soil (Pacific golden round 2 realism: the
    # default reads as a burnt black tip; a paler earth brown reads as soil) [p]
    soil_c = np.array(fc.hexc(sh_[0])) * (1 - sc2) + np.array(fc.hexc(sh_[1])) * sc2
    col = col * (1 - soil[:, None]) + soil_c * soil[:, None]

fc.save_png(os.path.join(OUT, f"{SP}_mask.png"), mask, TW, TH)
fc.save_png(os.path.join(OUT, f"{SP}_normal.png"), nrm.reshape(-1, 3) * 0.5 + 0.5, TW, TH)
hmin, hmax = float(H.min()), float(H.max())
fc.save_png(os.path.join(OUT, f"{SP}_height.png"), (H.ravel() - hmin) / max(hmax - hmin, 1e-9), TW, TH)
fc.save_png(os.path.join(OUT, f"{SP}_rough.png"), np.clip(rough, 0, 1), TW, TH)
fc.save_png(os.path.join(OUT, f"{SP}_colour.png"), fc.lin_to_srgb(col), TW, TH)
disp_units = None
if LOOK.get("shag_disp_cm") and shag.any():
    # stills only (lights.py displaces the cap-top mesh with it; the game USDZ above never carries it): the shaggy
    # scales as real relief, free tips lifted up to ~shag_disp_cm off the cap so they break the silhouette (shaggy ink
    # cap critic round 2: "scales never lift off the surface"). Faded out at the margin so top and underside still meet [p]
    dsp = np.clip(shag, 0, None) * top_ * np.clip((1 - s_cm / hmax_cm) / 0.06, 0, 1)
    dsp = fc.gblur(dsp.reshape(TH, TW), 1.0, wrap).ravel()
    dmax_ = max(float(dsp.max()), 1e-6)
    fc.save_png(os.path.join(OUT, f"{SP}_disp.png"), dsp / dmax_, TW, TH)
    disp_units = LOOK["shag_disp_cm"] / (plan.get("cm_per_unit") or 1.0) * dmax_

if LOOK.get("scale_disp_cm") and disp_units is None and scales.any() and sc_tip is not None:
    # stills + hero only (lights.py displaces the cap-top mesh; never in the USDZ): the cap scales as real raised points,
    # a low plateau with a peak at each scale's core, faded out before the margin (dark honey fungus W20 myco: "raised
    # small cap scales (0.5-1 mm relief)"; height [p]); off by default
    dsp = np.clip(scales, 0, 1) * (0.35 + 0.65 * sc_tip) * top_
    dsp = fc.gblur(dsp.reshape(TH, TW), 0.6, wrap).ravel()
    dmax_ = max(float(dsp.max()), 1e-6)
    fc.save_png(os.path.join(OUT, f"{SP}_disp.png"), dsp / dmax_, TW, TH)
    disp_units = LOOK["scale_disp_cm"] / (plan.get("cm_per_unit") or 1.0)

if lumps_ is not None and disp_units is None and LOOK["top_lumps"][0]:
    # top_lumps: the knobs as real cap-top relief in stills + hero (lights.py _stills_disp; never in the USDZ) [p]
    dsp = fc.gblur(lumps_.reshape(TH, TW), 1.0, wrap).ravel()
    dmax_ = max(float(dsp.max()), 1e-6)
    fc.save_png(os.path.join(OUT, f"{SP}_disp.png"), dsp / dmax_, TW, TH)
    disp_units = LOOK["top_lumps"][0] / (plan.get("cm_per_unit") or 1.0) * dmax_

disp_under_units = None
if LOOK.get("under_disp_cm") and under.any():
    # stills only (lights.py displaces the underside mesh with it; the game USDZ never carries it): the folds as real
    # relief, so they shade as blunt ridges, not painted stripes (Pacific golden round 1, both critics). Faded to 0 at the
    # stem join (the stem mesh is not displaced: no crack) and at the rim (the cap top is not displaced) [p]
    rim_ = LOOK.get("under_disp_rim", 0.0)   # share of the fold height kept right at the rim (Pacific golden round 2 myco:
    # folds run to the edge, not into a smooth band) [p]; 0 = fade to nothing (round 1)
    # under_disp_in: share of the underside's radial span over which the relief ramps up from the stem join (default
    # 0.12); white chanterelle 30 Oct: 0.12 left a visible line where displaced folds met the painted stem folds [p]
    # under_disp_rim_w: share of the radial span over which the relief fades out before the rim (default 0.04); white
    # chanterelle round 1: 0.04 left the fold ends sticking out past the rim as a sawtooth bead; ~0.1 = 2-4 mm [p]
    rw_ = LOOK.get("under_disp_rim_w", 0.04)
    dsu = ridge * under * np.clip(radial_t / LOOK.get("under_disp_in", 0.12), 0, 1) * (rim_ + (1 - rim_) * np.clip((1 - radial_t) / rw_, 0, 1))
    dsu = fc.gblur(dsu.reshape(TH, TW), 0.6, wrap).ravel()
    fc.save_png(os.path.join(OUT, f"{SP}_disp_under.png"), dsu / max(float(dsu.max()), 1e-6), TW, TH)
    disp_under_units = LOOK["under_disp_cm"] / (plan.get("cm_per_unit") or 1.0) * max(float(dsu.max()), 1e-6)

disp_stem_units = None
if LOOK.get("stem_pit_disp_cm") and LOOK.get("stem_pits"):
    # stills only (lights.py subdivides + displaces stem and foot inward with it; the game USDZ never carries it): the
    # stem_pits as real shallow dents, so they shade as pot-holes, not decals (saffron milk cap round 2 myco: S6
    # "conspicuous pot-holes on the stem surface"; depth ~0.5-1 mm asked) [p]; off by default
    dss_ = fc.gblur(stem_pit_.reshape(TH, TW), 0.6, wrap).ravel()
    fc.save_png(os.path.join(OUT, f"{SP}_disp_stem.png"), dss_ / max(float(dss_.max()), 1e-6), TW, TH)
    disp_stem_units = -LOOK["stem_pit_disp_cm"] / (plan.get("cm_per_unit") or 1.0) * max(float(dss_.max()), 1e-6)

# texture rows of the underside near the stem and near the rim (for the gills check)
rows_under = np.where(under.reshape(TH, TW)[:, 0])[0]
rt = radial_t.reshape(TH, TW)[:, 0]
inner_rows = [int(r) for r in rows_under if 0.2 <= rt[r] <= 0.35]
outer_rows = [int(r) for r in rows_under if 0.85 <= rt[r] <= 0.97]

# ------------------------------------------------------------------ export
usdz = os.path.join(OUT, f"{SP}.usdz")
fc.export_usdz(usdz)
build_s = round(time.time() - T0, 2)
report = {"species": SP, "shape": plan["shape"], "proven": mod.PROVEN, "params": shape["params"], "seed": plan["seed"],
          "verts_lathe": int(len(V)), "cluster_main_verts": MAIN_VERTS, "tris": tris, "tris_total": int(sum(tris.values())), "tex_px": [TW, TH],
          "usdz": usdz, "usdz_kb": round(os.path.getsize(usdz) / 1024, 1), "build_s": build_s,
          "model_s": round(t_model, 2), "cm_per_unit": plan.get("cm_per_unit"), "cap_d_units": shape["cap_d_units"],
          "under_kind": kind, "n": shape["n"], "fork": shape.get("fork", False), "gill_start_t": shape.get("gill_start_t", 0),
          "height_range_units": [hmin, hmax], "under_rows_inner": inner_rows, "under_rows_outer": outer_rows,
          "wrap": wrap, "z_rim_u": shape.get("z_rim"), "colour_source": plan.get("colour_source"), "texture_source": tex.get("source", "procedural"), "look": LOOK, "disp_units": disp_units, "disp_under_units": disp_under_units, "disp_stem_units": disp_stem_units,
          "swell_u": shape.get("swell")}
json.dump(report, open(os.path.join(OUT, "report.json"), "w"), indent=1)
log("wrote", usdz, report["usdz_kb"], "KB; build", build_s, "s")

# ------------------------------------------------------------------ (e) stills: day / night / rain
if a.stills:
    import lights
    if MAIN_VERTS:   # cluster model: the hero seats the log on the MAIN body's foot + stem only (bitter oyster gate 1) [p]
        LOOK["_main_verts"] = MAIN_VERTS
    lights.render_stills(parts, OUT, SP, plan, log)
    if a.hero:
        lights.render_hero(parts, OUT, SP, plan, a.hero, log)
    log("stills done", round(time.time() - T0, 1), "s")
print("FMB_DONE", flush=True)
