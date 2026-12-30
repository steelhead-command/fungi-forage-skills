"""Shared forest kit (30 Oct 2026, MINI-FOREST-KIT-1030): the tree builder every asset module uses, foliage
instancing, LODs, the preview scene (the Spruce and moss pano's moss, light and fog) and the stats.

Reused from the Spruce and moss pano method via pano_look.py / forest_lib.py (the importable copies of
Art/forest/f1-pano/crisp_forest_pano.py): Acc / tube / lathe / leaf_mesh / frame, the two-moss ground shader
(LOOK["conifer"] = the pano's own numbers), the root-flare trunk warp, the pano barks (pine and birch from the
use:texture photo sets copied to Art/forest/kit/_tex: pine_ridge floor_45_03 CC0 bark, birch_slope ground_closeup_02
CC0 birch), bilberry / grass / cone prototypes, the day light (sun 4.6, fill 0.35, world #B9C9C0) and the fog box.
New here [p]: a branching skeleton (trunk -> limbs -> shoots -> twigs) with per-species rules, foliage as GN instances
of needle-tuft / shoot / leaf-spray prototypes, three LODs, crown modes (full / sky gaps / crown above frame).
Every size, count, angle and hex is a drawing choice [p]; the species tells are species.py's (Content/trees.json)."""
import math
import os
import random
import resource
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.dirname(HERE)
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, HERE)
os.environ.pop("FFS_PHOTO_TEX", None)

import numpy as np  # noqa: E402

import ffs_common as fc  # noqa: E402
import forest_lib as fl  # noqa: E402
import pano_look as pl  # noqa: E402

bpy, ck = fl.bpy, fl.ck
from mathutils import Vector  # noqa: E402

_n, _m, hexc = fl._n, fl._m, fl.hexc
Acc, tube, lathe, leaf_mesh, frame, xform = fl.Acc, fl.tube, fl.lathe, fl.leaf_mesh, fl.frame, fl.xform
mixc, ramp01, attr_node, principled = fl.mixc, fl.ramp01, fl.attr_node, fl.principled

APP = fc.APP
KIT_ART = os.path.join(APP, "Art", "forest", "kit")
TEX = os.path.join(KIT_ART, "_tex")
NIGHT = os.path.abspath(os.path.join(APP, "..", "night-run-mini", "forest-kit"))
T0 = time.time()


def log(*a):
    print(*a, flush=True)


def peak_mb():
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return r / 1e6 if sys.platform == "darwin" else r / 1e3


# ------------------------------------------------------------------ small vector helpers
def nrm(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-9)


def perp(d):
    a = np.array([0, 0, 1.0]) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
    p = np.cross(d, a)
    return nrm(p)


def rot_about(v, axis, ang):
    axis = nrm(axis)
    return v * math.cos(ang) + np.cross(axis, v) * math.sin(ang) + axis * np.dot(axis, v) * (1 - math.cos(ang))


def arc(P):
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return s


def at(P, R, s, S=None):
    """point, tangent and radius at arc length s along a polyline"""
    S = arc(P) if S is None else S
    s = min(max(s, 0.0), S[-1] - 1e-6)
    i = int(np.searchsorted(S, s, side="right") - 1)
    i = min(max(i, 0), len(P) - 2)
    t = (s - S[i]) / max(S[i + 1] - S[i], 1e-9)
    return P[i] + (P[i + 1] - P[i]) * t, nrm(P[i + 1] - P[i]), R[i] + (R[i + 1] - R[i]) * t


def grow(p0, d0, length, nseg, rng, bend, wobble=0.08, kink=0.0):
    """a branch path: each step turns by bend(u) (vertical bias), a little noise and the odd kink [p]"""
    pts = [np.asarray(p0, float)]
    d = nrm(d0)
    step = length / nseg
    for i in range(nseg):
        u = (i + 0.5) / nseg
        d = d + np.array([0, 0, bend(u)]) + np.array([rng.gauss(0, wobble), rng.gauss(0, wobble), rng.gauss(0, wobble * 0.6)])
        if kink and rng.random() < kink:
            d = d + perp(d) * rng.uniform(-0.6, 0.6)
        d = nrm(d)
        pts.append(pts[-1] + d * step)
    return np.array(pts)


def euler_from(d, roll=0.0):
    return ck.dir_euler(Vector(tuple(d)), roll=roll)


# ------------------------------------------------------------------ the tree object being built
class Tree:
    """Accumulates wood tubes (per material key) and foliage points (per prototype set)."""

    def __init__(s, name, lod):
        s.name, s.lod = name, lod
        s.wood = {}                 # key -> Acc
        s.fol = {}                  # key -> dict(P, E, S, V, shade)
        s.wood_tris = 0

    def acc(s, key):
        return s.wood.setdefault(key, Acc())

    def add_tube(s, key, P, R, sides, **attrs):
        V, F = tube(P, R, sides)
        s.acc(key).add(V, F, 0, **attrs)
        s.wood_tris += 2 * len(F)

    def add_mesh(s, key, V, F, **attrs):
        s.acc(key).add(V, F, 0, **attrs)
        s.wood_tris += 2 * len(F)

    def leaf(s, key, p, d, scale, var, shade=0.5, roll=0.0):
        f = s.fol.setdefault(key, dict(P=[], E=[], S=[], V=[], shade=[]))
        f["P"].append(p)
        f["E"].append(euler_from(d, roll))
        f["S"].append(scale)
        f["V"].append(var)
        f["shade"].append(shade)

    def build(s, coll, mats, protos):
        """mats: wood key -> material; protos: foliage key -> (source collection, tris per variant list)"""
        obs, tris = [], s.wood_tris
        for key, A in s.wood.items():
            ob = A.build(f"{s.name}_{key}", coll, [mats[key]])
            if ob:
                obs.append(ob)
        for key, f in s.fol.items():
            if not f["P"]:
                continue
            src, ptris = protos[key]
            V = np.asarray(f["V"], np.int32) % len(ptris)
            ob = ck.instances(f"{s.name}_{key}", np.asarray(f["P"]), np.asarray(f["E"]), np.asarray(f["S"]), V, src, coll)
            a = ob.data.attributes.new("shade", "FLOAT", "POINT")
            a.data.foreach_set("value", np.asarray(f["shade"], np.float32))
            # r2: one tree-variation value per tree (tree-to-tree colour shift in foliage_mat tv_col) [p]
            a = ob.data.attributes.new("tv", "FLOAT", "POINT")
            a.data.foreach_set("value", np.full(len(f["P"]), getattr(s, "tv", 0.5), np.float32))
            ob.data.update()
            obs.append(ob)
            tris += int(sum(ptris[v] for v in V))
        s.tris = tris
        s.n_fol = sum(len(f["P"]) for f in s.fol.values())
        return obs


def mesh_tris(ob):
    me = ob.data
    me.calc_loop_triangles()
    return len(me.loop_triangles)


def source(name, builders):
    """a hidden source collection of prototype variants (sorted names = instance index) + tris per variant"""
    c = ck.source_collection(name)
    tris = []
    for i, fn in enumerate(builders):
        ob = fn(c)
        ob.name = f"{name}_{i:02d}"
        tris.append(mesh_tris(ob))
    return c, tris


# ------------------------------------------------------------------ materials
def foliage_mat(name, dark, light, tip="#9AA65A", trans=0.35, rough=0.55, sss=0.0, gaps=None, spec=0.35, shade_k=0.6,
                inner="#0E140C", tv_col=None, tv_k=0.0):
    """Needles / leaves: colour dark -> light by per-instance random and a 1-2 m noise, lighter tips (mesh attribute
    `tip`), darker inside the crown (instancer attribute `shade`, 1 = deep inside), thin-leaf translucency [p].
    gaps=(hole, scale): the pano's dithered crown gaps (sky holes, dappled sun) when a stand wants them."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    oi = _n(nt, "ShaderNodeObjectInfo")
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Generated"]
    gpos = _n(nt, "ShaderNodeNewGeometry").outputs["Position"]
    nz = fl.noise_tex(nt, gpos, 0.6, 2.0)
    fac = _m(nt, "MULTIPLY_ADD", oi.outputs["Random"], 0.55, _m(nt, "MULTIPLY", nz, 0.45))
    col = mixc(nt, ramp01(nt, fac, 0.25, 0.85), dark, light)
    if tv_col:   # r2: tree-to-tree colour variation (instancer attribute tv, one value per tree) [p]
        tv = _n(nt, "ShaderNodeAttribute", attribute_name="tv", attribute_type="INSTANCER").outputs["Fac"]
        col = mixc(nt, _m(nt, "MULTIPLY", tv, tv_k), col, tv_col)
    tipa = attr_node(nt, "tip")
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, tipa, 0.55, 1.0), 0.55), col, tip)
    sh = _n(nt, "ShaderNodeAttribute", attribute_name="shade", attribute_type="INSTANCER").outputs["Fac"]
    col = mixc(nt, _m(nt, "MULTIPLY", sh, shade_k), col, ck.mixhex(dark, inner, 0.55))
    nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = spec
    if sss:
        bs.inputs["Subsurface Weight"].default_value = sss
        bs.inputs["Subsurface Radius"].default_value = (0.4, 1.0, 0.25)
        bs.inputs["Subsurface Scale"].default_value = 0.01
    tr = _n(nt, "ShaderNodeBsdfTranslucent")
    nt.links.new(mixc(nt, 0.5, col, light), tr.inputs["Color"])
    mx = _n(nt, "ShaderNodeMixShader")
    mx.inputs[0].default_value = trans
    nt.links.new(bs.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    surf = mx.outputs[0]
    if gaps:
        g = ramp01(nt, fl.noise_tex(nt, gpos, gaps[1], 3.0), gaps[0] - 0.02, gaps[0] + 0.02)
        mx2 = _n(nt, "ShaderNodeMixShader")
        nt.links.new(g, mx2.inputs[0])
        nt.links.new(surf, mx2.inputs[1])
        nt.links.new(_n(nt, "ShaderNodeBsdfTransparent").outputs[0], mx2.inputs[2])
        surf = mx2.outputs[0]
        for k, v in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True)):
            try:
                setattr(m, k, v)
            except Exception as e:  # noqa: BLE001
                log("WARN gaps", k, e)
    nt.links.new(surf, out.inputs["Surface"])
    return m


def wood_mat(name, a, b, rough=0.85):
    return ck.clay(name, a, b, rough=rough, dent=0.02, depth=0.0006)


def pine_bark_kit(name="kit_pine_bark"):
    """Mature Scots pine bark (species.py tell: orange-red flaking bark above, thick grey-brown plates below): the
    CC0 floor_45_03 plate photo (kit _tex/bark_*) lifted to grey-brown for the lower trunk, with deep dark furrows
    from its height map; above a per-tree 5-8 m line (ragged flame-shaped tongues) thin papery flakes as Voronoi
    cells in copper / pale orange / grey-brown with dark crack lines between them [p]."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    tid, zl = attr_node(nt, "tid"), attr_node(nt, "zl")
    off = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nt.links.new(tid, off.inputs[0])
    off.inputs[1].default_value = (3.1, 7.3, 11.7)
    nt.links.new(pos, off.inputs[2])
    vlo = pl._map(nt, off.outputs[0], (1 / 0.3, 1 / 0.3, 1 / 2.2))
    cl = pl._img(nt, os.path.join(TEX, "bark_col.png"), vlo, proj="BOX", blend=0.3).outputs["Color"]
    hl = pl._img(nt, os.path.join(TEX, "bark_h.png"), vlo, data=True, proj="BOX", blend=0.3).outputs["Color"]
    low = pl._blend(nt, "MULTIPLY", 0.8, cl, "#E0B892")
    low = pl._hsv(nt, low, 2.6)
    low = pl._blend(nt, "MIX", 0.70, low, "#76675A")                                          # r3 warmer grey-brown plates
    low = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, hl, 0.55, 0.22), 0.9), low, "#2A201A")       # r3 deep vertical furrows
    low = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, hl, 0.62, 0.85), 0.6), low, "#A09282")       # r3 plate tops catch light
    low = mixc(nt, _m(nt, "MULTIPLY", tid, 0.5), pl._hsv(nt, low, 0.88), pl._hsv(nt, low, 1.1))
    vf = _n(nt, "ShaderNodeTexVoronoi", feature="F1")
    vf.inputs["Randomness"].default_value = 1.0
    nt.links.new(pl._vmap(nt, pos, (1 / 0.035, 1 / 0.035, 1 / 0.07)), vf.inputs["Vector"])
    ve = _n(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    nt.links.new(pl._vmap(nt, pos, (1 / 0.035, 1 / 0.035, 1 / 0.07)), ve.inputs["Vector"])
    sep = _n(nt, "ShaderNodeSeparateColor")
    nt.links.new(vf.outputs["Color"], sep.inputs[0])
    cr = sep.outputs[0]
    up = mixc(nt, ramp01(nt, cr, 0.2, 0.8), "#A8482A", "#D06E3E")   # r3 orange-red flakes
    up = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, sep.outputs[1], 0.75, 0.95), 0.8), up, "#E0B08A")   # fresh pale flakes
    up = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, fl.noise_tex(nt, pos, 1.6, 3.0), 0.55, 0.75), 0.25), up, "#8A6A58")  # grey wash (r3 0.55 -> 0.25)
    crack = ramp01(nt, ve.outputs["Distance"], 0.07, 0.0)
    up = mixc(nt, _m(nt, "MULTIPLY", crack, 0.85), up, "#4A2A1C")
    # r1 (judge pass 7: one hard line at the same height on every tree): the change height is 40-65 % of the stem,
    # per tree (tid) and per placed copy (Object Info random), blended over ~3 m with ragged noise tongues and a
    # patchy flake mask, so grey plates run up in fingers and orange flakes start in islands below [p]
    hz = attr_node(nt, "hz")
    oi = _n(nt, "ShaderNodeObjectInfo")
    # r3: change at 32-50 % of the stem, so the orange shows on the bare trunk under the crown (upper third) [p]
    frac = _m(nt, "MULTIPLY_ADD", _m(nt, "MULTIPLY_ADD", oi.outputs["Random"], 0.5, _m(nt, "MULTIPLY", tid, 0.5)), 0.18, 0.32)
    tongue = _m(nt, "SUBTRACT", fl.noise_tex(nt, pl._vmap(nt, pos, (2.6, 2.6, 0.32)), 1.0, 3.0, 0.55), 0.5)
    broad = _m(nt, "SUBTRACT", fl.noise_tex(nt, pos, 0.35, 2.0), 0.5)
    patchy = _m(nt, "SUBTRACT", fl.noise_tex(nt, pl._vmap(nt, pos, (1.0, 1.0, 0.6)), 4.0, 3.0, 0.6), 0.5)
    zc = _m(nt, "SUBTRACT", hz, frac)
    zc = _m(nt, "MULTIPLY_ADD", tongue, 0.10, zc)
    zc = _m(nt, "MULTIPLY_ADD", broad, 0.10, zc)
    zc = _m(nt, "MULTIPLY_ADD", patchy, 0.12, zc)
    u = ramp01(nt, zc, -0.10, 0.10)
    col = mixc(nt, u, low, up)
    # lower plates: furrow depth x3 (bump distance 0.025 -> 0.075); the thin upper flakes keep the old depth [p]
    h = mixc(nt, u, hl, _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", 1.0, crack), 0.30))   # r3 flakier upper bark
    pl._finish(nt, bs, col, h, 1.0, 0.11)   # r2 bump 0.075 -> 0.11
    bs.inputs["Roughness"].default_value = 0.85
    bs.inputs["Specular IOR Level"].default_value = 0.2
    return m


def spruce_bark_kit(name="kit_spruce_bark"):
    """r1 (judge pass 7: pale grey-white stem read as birch): thin reddish-brown to grey-brown scaly bark (#6B4A35
    base), small scale dents [p]."""
    # r2 (judge: red trunk showing mid-crown like a pole): grey-brown, only slightly reddish [p]
    return ck.clay(name, "#54483E", "#76665A", rough=0.88, dent=0.012, depth=0.0012, vary=0.7, rnd=0.3, sss=0.0)


def birch_bark_kit(name="kit_birch_bark"):
    """r1 silver birch bark (judge pass 7: clean white and too smooth; only one tree had a dark base): the CC0 photo
    bark (white + lenticels) as pl.birch_bark_photo, plus black horizontal lenticel dashes, cream / peach peeling
    patches with dark rims, and a dark deeply fissured base 0.5-2 m up that differs per tree and per placed copy and
    rises in uneven tongues; diamond scars under branches are geometry (silver_birch.scar) [p]."""
    d = TEX
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    tid, zl = attr_node(nt, "tid"), attr_node(nt, "zl")
    oi = _n(nt, "ShaderNodeObjectInfo")
    off = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nt.links.new(tid, off.inputs[0])
    off.inputs[1].default_value = (3.1, 7.3, 11.7)
    nt.links.new(pos, off.inputs[2])
    vw = pl._map(nt, off.outputs[0], (1 / 0.55, 1 / 0.55, 1 / 0.42))
    vd = pl._map(nt, off.outputs[0], (1 / 0.22, 1 / 0.22, 1 / 0.9))
    wc = pl._img(nt, os.path.join(d, "birch_col.png"), vw, proj="BOX", blend=0.3).outputs["Color"]
    wh = pl._img(nt, os.path.join(d, "birch_h.png"), vw, data=True, proj="BOX", blend=0.3).outputs["Color"]
    dc = pl._img(nt, os.path.join(d, "birchdark_col.png"), vd, proj="BOX", blend=0.3).outputs["Color"]
    dh = pl._img(nt, os.path.join(d, "birchdark_h.png"), vd, data=True, proj="BOX", blend=0.3).outputs["Color"]
    white = pl._hsv(nt, wc, 0.78)
    white = mixc(nt, _m(nt, "MULTIPLY", tid, 0.35), white, pl._hsv(nt, white, 0.86))
    # lenticels: short black horizontal dashes (Voronoi cells 5 cm across, 1.2 cm tall, kept where a noise allows)
    vl = _n(nt, "ShaderNodeTexVoronoi", feature="F1")
    nt.links.new(pl._vmap(nt, off.outputs[0], (1 / 0.035, 1 / 0.035, 1 / 0.009)), vl.inputs["Vector"])
    # r2 (judge: lenticels too sparse and regular): smaller cells, wider dashes, a looser mask -> dense dashes all up
    dash = _m(nt, "MULTIPLY", ramp01(nt, vl.outputs["Distance"], 0.38, 0.2),
              ramp01(nt, fl.noise_tex(nt, pl._vmap(nt, pos, (1.0, 1.0, 3.0)), 3.0, 2.0), 0.25, 0.45))
    white = mixc(nt, _m(nt, "MULTIPLY", dash, 0.85), white, "#2A2522")
    # peeling patches: papery cream / peach with a dark rim [p]
    pn = fl.noise_tex(nt, pl._vmap(nt, pos, (1.0, 1.0, 0.45)), 5.0, 3.0, 0.6)
    peel = ramp01(nt, pn, 0.66, 0.70)
    rim = _m(nt, "MULTIPLY", ramp01(nt, pn, 0.62, 0.655), _m(nt, "SUBTRACT", 1.0, peel))
    white = mixc(nt, _m(nt, "MULTIPLY", peel, 0.8), white, "#D8BC9C")
    white = mixc(nt, _m(nt, "MULTIPLY", rim, 0.7), white, "#4A3C34")
    # dark rugged base: 0.5-2.0 m per tree / copy, uneven tongues and fissure islands above it
    # r2 (judge: raise the rough black base to 1-2 m, up to 3-4 m on older trees, jagged edge): 1.0-3.5 m per tree
    # / copy (tid 0.3 weight so thick trees, which get higher tid via the variant, vary too), noise-masked edge [p]
    bh = _m(nt, "MULTIPLY_ADD", _m(nt, "MULTIPLY_ADD", oi.outputs["Random"], 0.5, _m(nt, "MULTIPLY", tid, 0.5)), 2.5, 1.0)
    edge = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pl._vmap(nt, pos, (3.0, 3.0, 0.7)), 2.0, 3.0), 0.5), 1.6, bh)
    edge = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pos, 9.0, 3.0), 0.5), 0.6, edge)
    edge = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pl._vmap(nt, pos, (1.0, 1.0, 0.25)), 14.0, 2.0), 0.5), 0.5, edge)
    dark = ramp01(nt, _m(nt, "SUBTRACT", zl, edge), 0.25, -0.25)
    patch = _m(nt, "MULTIPLY", ramp01(nt, fl.noise_tex(nt, pl._vmap(nt, pos, (1.0, 1.0, 2.5)), 7.0, 3.0), 0.62, 0.68),
               ramp01(nt, _m(nt, "SUBTRACT", zl, bh), 2.2, 0.3))
    dark = _m(nt, "MAXIMUM", dark, patch)
    col = mixc(nt, dark, white, pl._hsv(nt, dc, 0.7))
    h = mixc(nt, dark, _m(nt, "MULTIPLY_ADD", dash, -0.3, wh), _m(nt, "MULTIPLY", dh, 1.0))
    pl._finish(nt, bs, col, h, 1.0, 0.03)
    bs.inputs["Roughness"].default_value = 0.7
    bs.inputs["Specular IOR Level"].default_value = 0.25
    return m


def bark_sets():
    """the pano barks: pine and birch from the kit's photo textures (use:texture photos), spruce procedural"""
    pine_lk = dict(pl.LOOK["pine"], photo=TEX, r5=False, r4=True, bark_val=2.5, bark_warm=0.75)
    birch_lk = dict(pl.LOOK["birch"], photo=TEX)
    pl._LK.clear()
    pl._LK.update(pl.LOOK["conifer"])
    return dict(pine=pine_bark_kit(), birch=birch_bark_kit(), spruce=spruce_bark_kit())


# ------------------------------------------------------------------ trunk (the pano lathe with root flares)
def trunk(T, key, x0, y0, z0, r0, H, rng, segs, tid, lean_deg=(0.5, 2.5), flare=0.5, taper=0.65, zs=None, sweep=0.0,
          top_r=0.0, lean_a=None, sbend=0.0, kinks=0):
    """r1 (judge pass 7): lean_a fixes the lean direction (twin stems), sbend = a gentle S (m, full sine over the
    stem, sideways to the lean), kinks = that many small bends (2-4 deg) at random heights [p]."""
    la = rng.uniform(0, 6.28) if lean_a is None else lean_a
    lm = math.tan(math.radians(rng.uniform(*lean_deg)))
    lean = np.array([lm * math.cos(la), lm * math.sin(la)])
    nb = rng.choice((4, 5, 6))
    ph = rng.uniform(0, 6.28)
    sw_a = rng.uniform(0, 6.28)
    sb_a = la + math.pi / 2
    KK = [(rng.uniform(0.2, 0.85) * H, math.tan(math.radians(rng.uniform(2, 4))), rng.uniform(0, 6.28)) for _ in range(kinks)]
    if zs is None:
        zs = np.concatenate([np.linspace(-0.3, 1.0, 7), np.linspace(1.3, H, max(8, int(H * 1.2)))])

    def off(z):
        zc = np.maximum(z, 0)
        s_ = sweep * np.sin(np.pi * np.clip(zc / H, 0, 1) * 1.3)
        b_ = sbend * np.sin(2 * np.pi * np.clip(zc / H, 0, 1))
        ox = lean[0] * zc + s_ * math.cos(sw_a) + b_ * math.cos(sb_a)
        oy = lean[1] * zc + s_ * math.sin(sw_a) + b_ * math.sin(sb_a)
        for zk, mk, ak in KK:
            dz = np.maximum(zc - zk, 0)
            ox, oy = ox + mk * dz * math.cos(ak), oy + mk * dz * math.sin(ak)
        return ox, oy

    def rad(z):
        zc = np.maximum(z, 0)
        return np.maximum(r0 * (1 - taper * (zc / H) ** 1.1), top_r) * (1 + 0.15 * np.exp(-zc / 1.5))

    def warp(X, Y, Z, th, r, z):
        zc = np.maximum(z, 0)
        fk = 1 + flare * np.exp(-zc / 0.3) * (0.6 + 0.4 * np.maximum(0, np.cos(nb * th + ph)) ** 2)
        wob = 1 + 0.035 * np.sin(3 * th + ph + z * 0.7) + 0.02 * np.sin(7 * th + z * 2.1)
        R = rad(z) * fk * wob
        ox, oy = off(z)
        return x0 + R * np.cos(th) + ox, y0 + R * np.sin(th) + oy, z0 + Z
    V, F = lathe(np.ones(len(zs)), zs, segs, warp)
    zl = np.repeat(np.maximum(zs, 0), segs)
    T.add_mesh(key, V, F, tid=tid, hz=zl / H, zl=zl)

    def axis(z):
        ox, oy = off(np.array([z]))
        return np.array([x0 + ox[0], y0 + oy[0], z0 + z])
    return axis, (lambda z: float(rad(np.array([z]))[0]))


def roots(T, key, x0, y0, z0, r0, rng, tid, n=(4, 6)):
    """root flares diving into the moss (pano_look / trees.py _roots) [p]"""
    for k in range(rng.randint(*n)):
        a = rng.uniform(0, 6.28)
        L_ = r0 * rng.uniform(2.2, 3.6)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        pts = [np.array([x0, y0, z0 + 0.25]) + d * r0 * 0.5]
        for s_ in range(1, 5):
            u = s_ / 4
            pts.append(np.array([x0, y0, z0]) + d * (r0 * 0.6 + L_ * u) + np.array([0, 0, 0.22 * (1 - u) ** 1.5 - 0.06 * u]))
        V, F = tube(pts, np.geomspace(r0 * 0.42, r0 * 0.08, 5), 7)
        T.add_mesh(key, V, F, tid=tid, hz=np.zeros(len(V)), zl=np.zeros(len(V)))


# ------------------------------------------------------------------ crown modes for stands
def apply_crown_mode(T, mode, z_frame_top=None, seed=0, hole=0.62, scale=0.55):
    """mode 'full': as built; 'gaps': sky gaps cut out of the foliage (whole instances removed where a 3D noise is
    high, so sun patches fall through, as the pano's crown gaps); 'above': foliage below z_frame_top dropped (crowns
    stay above the frame, only trunks show, the Spruce and moss rule) [p]."""
    if mode == "full":
        return
    nz = fl.Noise2(900 + seed)
    for key, f in T.fol.items():
        P = np.asarray(f["P"])
        if not len(P):
            continue
        keep = np.ones(len(P), bool)
        if mode == "gaps":
            v = 0.5 + 0.5 * nz(P[:, 0] * scale + P[:, 2] * 0.21, P[:, 1] * scale - P[:, 2] * 0.17)
            keep = v < hole
        elif mode == "above" and z_frame_top is not None:
            keep = P[:, 2] > z_frame_top
        for k in ("P", "E", "S", "V", "shade"):
            f[k] = [x for x, kk in zip(f[k], keep) if kk]


# ------------------------------------------------------------------ preview scene
def preview_scene(samples=64, size=(1600, 1200)):
    sc = fl.reset("final", samples=samples, pct=100, size=size)
    # r2 (judge: pine crown has no inner shadow or depth): wider AO reach [p]
    for k, v in (("volumetric_tile_size", "4"), ("volumetric_samples", 96), ("volumetric_end", 120.0), ("fast_gi_distance", 1.4)):
        try:
            setattr(sc.eevee, k, v)
        except Exception as e:  # noqa: BLE001
            log("WARN eevee", k, e)
    return sc


def ground_patch(coll, R=40.0, seed=1, hole=(0.0, 0.0), plants=True, trees_xy=(), amp=1.0, moss_kw=None, litter_cut=0.45):
    """The pano's moss on a softly rolling patch: hummocks + cushions, relief / litter / contact attributes, the
    pano's two-moss shader (LOOK conifer), bilberry / grass / cone instances in noise patches [p]."""
    nzs = [fl.Noise2(seed * 10 + i) for i in range(5)]
    rs = [0.0]
    while rs[-1] < R:
        rs.append(rs[-1] + 0.05 + 0.02 * rs[-1])
    rs = np.array(rs)
    NA = 260
    th = np.linspace(0, 2 * np.pi, NA, endpoint=False)
    X = hole[0] + rs[:, None] * np.sin(th)[None, :]
    Y = hole[1] + rs[:, None] * np.cos(th)[None, :]

    def height(x, y):
        h = 0.22 * nzs[0](x / 3.2, y / 3.2) + 0.09 * nzs[1](x / 0.9, y / 0.9) + 0.035 * nzs[2](x / 0.35, y / 0.35)
        for tx, ty in trees_xy:   # trunk mounds (pano tmound)
            h = h + 0.10 * np.exp(-((x - tx) ** 2 + (y - ty) ** 2) / 0.5 ** 2)
        return h * amp
    Z = height(X, Y)
    relief = np.clip(0.5 + 3.0 * (Z - 0.22 * nzs[0](X / 3.2, Y / 3.2)), 0, 1)
    litter = np.clip((nzs[3](X / 2.6, Y / 2.6) - litter_cut) * 2.5, 0, 1) * 0.8
    contact = np.zeros_like(Z)
    for tx, ty in trees_xy:
        dd = np.sqrt((X - tx) ** 2 + (Y - ty) ** 2)
        litter = np.maximum(litter, np.exp(-dd ** 2 / 0.9 ** 2) * 0.85)
        contact = np.maximum(contact, np.exp(-dd ** 2 / 0.35 ** 2))
    A = Acc()
    A.add(np.stack([X, Y, Z], -1), fl.grid_faces(len(rs), NA, True), 0, relief=relief.ravel(), litter=litter.ravel(),
          contact=contact.ravel())
    pl._LK.clear()
    pl._LK.update(pl.LOOK["conifer"])
    mk = dict(pl.LOOK["conifer"], velvet=0.1, sheen=0.25, moss=("#56702A", "#84A03A", "#96AA44", "#929648"), top="#A2B24E", hollow="#33491A")
    mk.update(moss_kw or {})
    moss = pl.moss_mat("kit_moss", mk)
    ob = A.build("ground", coll, [moss])
    if plants:
        M = dict(stem_g=ck.clay("stem_g", "#5F7D33", "#7C8F3B", rough=0.7, dent=0.01, depth=0.0004),
                 leaf_a=ck.clay("leaf_a", "#5E8A34", "#789E40", rough=0.5, dent=0.012, depth=0.0006, sss=0.15),
                 leaf_b=ck.clay("leaf_b", "#7E9E3E", "#98AC48", rough=0.5, dent=0.012, depth=0.0006, sss=0.15),
                 leaf_r=ck.clay("leaf_r", "#9C3A2C", "#B5503A", rough=0.5, dent=0.012, depth=0.0006, sss=0.15),
                 grass=ck.clay("grass", "#A3AB5C", "#CDBF7E", rough=0.6, dent=0.02, depth=0.0003, vary=0.9),
                 cone=ck.clay("cone", "#6E4A2E", "#8B5F3A", rough=0.65, dent=0.01, depth=0.0008))
        C_SH = ck.source_collection("src_shrub")
        for i in range(5):
            pl.bilberry(10 + i, 0.17 + 0.03 * i, [M["stem_g"], M["leaf_a"], M["leaf_b"], M["leaf_r"]], 0.06 if i == 4 else 0.0, C_SH).name = f"a{i:02d}_bil"
        C_GR = ck.source_collection("src_grass")
        for i in range(3):
            pl.grass_tuft(40 + i, C_GR, M["grass"]).name = f"g{i:02d}"
        C_CO = ck.source_collection("src_cone")
        for i in range(3):
            pl.cone_proto(50 + i, C_CO, M["cone"]).name = f"c{i:02d}"
        rng = random.Random(seed)
        for src, step, cut, nzi, sc_, n_var, rmax in ((C_SH, 0.16, 0.05, 4, (0.8, 1.25), 5, 22.0),
                                                      (C_GR, 0.55, 0.25, 2, (0.8, 1.4), 3, 26.0),
                                                      (C_CO, 0.7, 0.35, 1, (0.9, 1.1), 3, 12.0)):
            xs = np.arange(-rmax, rmax, step)
            gx, gy = np.meshgrid(xs, xs)
            gx = gx.ravel() + np.array([rng.uniform(-0.45, 0.45) * step for _ in range(gx.size)]) + hole[0]
            gy = gy.ravel() + np.array([rng.uniform(-0.45, 0.45) * step for _ in range(gy.size)]) + hole[1]
            dd = np.hypot(gx - hole[0], gy - hole[1])
            k = (dd < rmax) & (nzs[nzi](gx / 1.7, gy / 1.7) > cut)
            for tx, ty in trees_xy:
                k &= np.hypot(gx - tx, gy - ty) > 0.45
            gx, gy = gx[k], gy[k]
            P = np.stack([gx, gy, height(gx, gy) - 0.01], -1)
            E = np.array([(rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), rng.uniform(0, 6.28)) for _ in gx])
            S = np.array([rng.uniform(*sc_) for _ in gx])
            V = np.array([rng.randrange(n_var) for _ in gx])
            if len(P):
                ck.instances(f"plants_{src.name}", P, E, S, V, src, coll)
        log("CHECK ground verts", len(ob.data.vertices))
    return ob, height


def light_and_fog(cam, fog=0.006, far=0.0):
    """the pano day light: sun 4.6 warm from the upper left a little in front, cool fill 0.35, world #B9C9C0 0.78,
    ground-dense fog box (crisp_forest_pano set_look('day')) [p]"""
    bpy.context.scene.camera = cam
    pl._LK.clear()
    pl._LK.update(pl.LOOK["conifer"])
    pl.day_light(fog_d=fog, fog_col="#E8EEEC", far=far)


def camera(name, loc, target, lens=35.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start, cd.clip_end = 0.05, 400.0
    o = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def render_to(path, cam):
    sc = bpy.context.scene
    sc.camera = cam
    t = time.time()
    fl.render(path)
    dt = time.time() - t
    mean, p1, p99 = fl.image_stats(path)
    flag = "FAIL" if (mean < 0.04 or mean > 0.93 or p99 - p1 < 0.08) else "PASS"
    log(f"CHECK image {flag} {os.path.basename(path)} {dt:.1f}s mean {mean:.3f} p1 {p1:.3f} p99 {p99:.3f} peak {peak_mb():.0f} MB")
    return dt


def compose(out, paths, labels=None):
    """side by side at equal height (Blender's own image API, no PIL)"""
    imgs = [bpy.data.images.load(p, check_existing=False) for p in paths]
    H = min(i.size[1] for i in imgs)
    parts = []
    for im in imgs:
        w, h = im.size
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(h, w, 4)
        if h != H:
            ys = (np.arange(H) * h / H).astype(int)
            nw = int(w * H / h)
            xs = (np.arange(nw) * w / nw).astype(int)
            a = a[ys][:, xs]
        parts.append(a)
        parts.append(np.ones((H, 8, 4), np.float32))
    full = np.concatenate(parts[:-1], 1)
    o = bpy.data.images.new("compose", full.shape[1], full.shape[0])
    o.pixels.foreach_set(full.ravel())
    o.filepath_raw = out
    o.file_format = "PNG"
    o.save()
    log("CHECK wrote", out)
