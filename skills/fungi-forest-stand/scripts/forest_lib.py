"""fungi-forest-stand Blender helpers (Blender 5.2, headless). Imported by trees.py, stand_scene.py and the step scripts.

Grown from the scripts that built the Spruce and moss forest, copied with attribution because those scripts build their
scene at import time and cannot be imported:
  - Noise2, softplus, Acc, grid_faces, tube, lathe, ellipsoid, leaf_mesh, frame, principled, attr_node, mixc, ramp01,
    moss_mat, bark_mat, hunt_camera, sun, the fog box and the EEVEE settings: Art/forest/f1-pano/crisp_forest_pano.py
    (F1, 26-27 Oct 2026), unchanged except where marked "ffs:".
  - _n, _math, hexc: Art/forest/clay_kit.py (imported, not copied).
  - Render and colour habits: ~/.claude/skills/blender-render (SKILL.md traps; Standard view; DONE marker last).
Every number in a material or light is a drawing choice [p]."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(APP, "Art", "forest"))
import clay_kit as ck  # noqa: E402

_n, _m, hexc = ck._n, ck._math, ck.hexc


def log(*a):
    print(*a, flush=True)


# ------------------------------------------------------------------ scene + render (crisp_forest_pano.py 50-90)
def reset(mode="preview", samples=None, pct=None, size=(1179, 2556)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = pct or (50 if mode == "preview" else 100)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.color_depth = "8"
    ee = sc.eevee
    for k, v in (("taa_render_samples", samples or (16 if mode == "preview" else 64)), ("use_shadows", True),
                 ("shadow_ray_count", 2), ("shadow_step_count", 8), ("use_raytracing", True),
                 ("ray_tracing_method", "SCREEN"), ("use_gtao", True), ("gtao_distance", 0.5),
                 ("fast_gi_method", "GLOBAL_ILLUMINATION"), ("use_fast_gi", True), ("volumetric_start", 0.3),
                 ("volumetric_end", 140.0), ("volumetric_tile_size", "8" if mode == "preview" else "4"),
                 ("volumetric_samples", 48 if mode == "preview" else 96), ("volumetric_sample_distribution", 0.85),
                 ("use_volumetric_shadows", True), ("volumetric_shadow_samples", 16), ("shadow_pool_size", "1024")):
        try:
            setattr(ee, k, v)
        except Exception as e:  # noqa: BLE001
            log("WARN eevee", k, e)
    sc.view_settings.view_transform = "Standard"
    try:
        sc.view_settings.look = "None"
    except Exception:
        pass
    sc.render.dither_intensity = 1.0
    return sc


def collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


# ------------------------------------------------------------------ noise (crisp_forest_pano.py 92-125)
class Noise2:
    """2D gradient noise in numpy, about -1..1."""

    def __init__(s, seed):
        r = np.random.RandomState(seed)
        s.p = np.tile(r.permutation(256), 2)
        a = r.uniform(0, 2 * np.pi, 256)
        s.g = np.stack([np.cos(a), np.sin(a)], 1)

    def __call__(s, x, y):
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        xi = np.floor(x).astype(np.int64)
        yi = np.floor(y).astype(np.int64)
        xf, yf = x - xi, y - yi
        xi &= 255
        yi &= 255

        def gr(ix, iy, dx, dy):
            g = s.g[s.p[s.p[ix] + iy]]
            return g[..., 0] * dx + g[..., 1] * dy
        u = xf ** 3 * (xf * (xf * 6 - 15) + 10)
        v = yf ** 3 * (yf * (yf * 6 - 15) + 10)
        n00, n10 = gr(xi, yi, xf, yf), gr(xi + 1, yi, xf - 1, yf)
        n01, n11 = gr(xi, yi + 1, xf, yf - 1), gr(xi + 1, yi + 1, xf - 1, yf - 1)
        a = n00 + u * (n10 - n00)
        b = n01 + u * (n11 - n01)
        return 1.4 * (a + v * (b - a))


def softplus(n, k):
    return np.log1p(np.exp(k * n)) / k


# ------------------------------------------------------------------ mesh building (crisp_forest_pano.py 252-360)
class Acc:
    def __init__(s):
        s.V, s.F, s.M, s.n = [], [], [], 0
        s.attr = {}

    def add(s, V, F, mi=0, **attrs):
        V = np.asarray(V, np.float32).reshape(-1, 3)
        for k, v in attrs.items():     # ffs: (start, values) per part, so a part without an attribute gets 0, no crash
            s.attr.setdefault(k, []).append((s.n, np.full(len(V), v, np.float32) if np.isscalar(v) else np.asarray(v, np.float32)))
        s.V.append(V)
        s.F.append(np.asarray(F, np.int64) + s.n)
        s.M.append(np.full(len(F), mi, np.int32))
        s.n += len(V)

    def build(s, name, coll, mats, smooth=True):
        if not s.V:
            return None
        V = np.concatenate(s.V)
        F = np.concatenate(s.F)
        M = np.concatenate(s.M)
        me = bpy.data.meshes.new(name)
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", V.ravel())
        nf, k = F.shape
        me.loops.add(nf * k)
        me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
        me.polygons.add(nf)
        me.polygons.foreach_set("loop_start", np.arange(0, nf * k, k, dtype=np.int32))
        me.update(calc_edges=True)
        me.polygons.foreach_set("material_index", M)
        if smooth:
            me.polygons.foreach_set("use_smooth", np.ones(nf, bool))
        for kname, parts in s.attr.items():
            full = np.zeros(len(V), np.float32)
            for start, vals in parts:
                full[start:start + len(vals)] = vals
            a = me.attributes.new(kname, "FLOAT", "POINT")
            a.data.foreach_set("value", full)
        for m in mats:
            me.materials.append(m)
        me.update()
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        return ob


def grid_faces(rows, cols, wrap):
    i = np.arange(rows - 1)[:, None]
    k = np.arange(cols if wrap else cols - 1)[None, :]
    k1 = (k + 1) % cols
    return np.stack([i * cols + k, i * cols + k1, (i + 1) * cols + k1, (i + 1) * cols + k], -1).reshape(-1, 4)


def tube(P, R, sides=5):
    P = np.asarray(P, float)
    R = np.asarray(R, float)
    n = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    a = np.array([0, 0, 1.0]) if abs(T[0, 2]) < 0.9 else np.array([1.0, 0, 0])
    N = [np.cross(T[0], a)]
    N[0] /= np.linalg.norm(N[0])
    for i in range(1, n):
        v = N[-1] - T[i] * np.dot(N[-1], T[i])
        N.append(v / (np.linalg.norm(v) + 1e-9))
    N = np.array(N)
    B = np.cross(T, N)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    V = P[:, None, :] + R[:, None, None] * (np.cos(ang)[None, :, None] * N[:, None, :] + np.sin(ang)[None, :, None] * B[:, None, :])
    return V.reshape(-1, 3), grid_faces(n, sides, True)


def lathe(r, z, segs, warp=None):
    r = np.maximum(np.asarray(r, float), 1e-4)
    z = np.asarray(z, float)
    th = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    X = r[:, None] * np.cos(th)[None, :]
    Y = r[:, None] * np.sin(th)[None, :]
    Z = z[:, None] + 0 * th[None, :]
    if warp:
        X, Y, Z = warp(X, Y, Z, th[None, :], r[:, None], z[:, None])
    return np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(len(r), segs, True)


def ellipsoid(segs=8, rings=5):
    a = np.linspace(0, np.pi, rings + 1)
    return lathe(np.sin(a), -np.cos(a), segs)


def leaf_mesh(L, Wd, cup=0.25, bend=0.25, segs=8, rings=5):
    """A leaf from its stalk end at the origin along +x (length L), blade facing +z; Wd is width / length."""
    V, F = ellipsoid(segs, rings)
    x = (V[:, 2] + 1) * 0.5
    y = V[:, 0] * 0.5 * Wd * (1.15 - 0.45 * x)
    t = V[:, 1] * 0.5 * Wd * 0.12
    z = t + cup * (y / (0.5 * Wd)) ** 2 * 0.5 * Wd - bend * x ** 2
    return np.stack([x, y, z], -1) * L, F


def frame(origin, d, roll=0.0):
    d = Vector(d).normalized()
    M = d.to_track_quat("X", "Z").to_matrix().to_4x4()
    if roll:
        M = M @ Matrix.Rotation(roll, 4, "X")
    M.translation = Vector(origin)
    return np.array(M)


def xform(V, M):
    V = np.asarray(V, float)
    M = np.asarray(M, float)
    return V @ M[:3, :3].T + M[:3, 3]


# ------------------------------------------------------------------ material nodes (crisp_forest_pano.py 363-390)
def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, principled(m)


def attr_node(nt, name):
    return _n(nt, "ShaderNodeAttribute", attribute_name=name).outputs["Fac"]


def mixc(nt, fac, a, b):
    mx = _n(nt, "ShaderNodeMix", data_type="RGBA", clamp_factor=True)
    nt.links.new(fac, mx.inputs[0]) if not isinstance(fac, (int, float)) else setattr(mx.inputs[0], "default_value", fac)
    for i, c in ((6, a), (7, b)):
        if isinstance(c, str):
            mx.inputs[i].default_value = hexc(c)
        else:
            nt.links.new(c, mx.inputs[i])
    return mx.outputs[2]


def ramp01(nt, v, lo, hi):
    mr = _n(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    nt.links.new(v, mr.inputs["Value"])
    mr.inputs["From Min"].default_value = lo
    mr.inputs["From Max"].default_value = hi
    return mr.outputs["Result"]


def noise_tex(nt, vec, scale, detail=2.0, rough=0.5):
    n = _n(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs[0]


def snow_on_top(nt, col, amount, hexes=("#F4F5F2", "#E3E8EE")):
    """ffs: snow where the surface faces up (normal z), `amount` 0..1 [p]."""
    if not amount:
        return col
    geo = _n(nt, "ShaderNodeNewGeometry")
    sep = _n(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    up = ramp01(nt, sep.outputs["Z"], 0.75 - 0.45 * amount, 0.95 - 0.35 * amount)
    return mixc(nt, up, col, mixc(nt, noise_tex(nt, geo.outputs["Position"], 3.0), hexes[0], hexes[1]))


# ------------------------------------------------------------------ the two Spruce and moss materials (pano 391-512)
def moss_mat(name="moss", litter=("#5E4430", "#7E5C3D"), moss=("#7F9E33", "#BFD44C"), snow=0.0, sat=1.0, sheen=1.0,
             lichen=0.0, hi=1.0, bare=0.0):
    """Two mosses at two scales under an irregular ~1 m mask, colour drift over metres, darker crevices, bright hummock
    tops and a pale velvet sheen (Luke's Spruce and moss photos). ffs: litter, moss hexes and snow are parameters;
    attributes `relief`, `litter` and `contact` (0..1) come from the ground mesh. ffs round 1 (pine_ridge, 30 Oct):
    sat / sheen mute the moss [p], the grazing velvet no longer lands on litter, `contact` darkens around trunk feet,
    `lichen` = share of pale lichen patches [p]."""
    m, nt, bs = new_mat(name)
    L = nt.links
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    big = noise_tex(nt, pos, 0.09)
    mid = noise_tex(nt, pos, 0.45, 3.0)
    kind = ramp01(nt, noise_tex(nt, pos, 1.1, 3.0, 0.55), 0.40, 0.60)
    col = mixc(nt, ramp01(nt, big, 0.38, 0.64), moss[0], moss[1])
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, mid, 0.5, 0.75), 0.45 * hi), col, "#CFDA5E")   # ffs round 2: hi [p]
    col = mixc(nt, _m(nt, "MULTIPLY", kind, 0.35 * hi), col, "#C9C95A")
    relief = attr_node(nt, "relief")
    col = mixc(nt, ramp01(nt, relief, 0.45, 0.0), col, "#3F5A1E")
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, relief, 0.5, 1.0), 0.6 * hi), col, "#D8E46C")
    vo = _n(nt, "ShaderNodeTexVoronoi", feature="SMOOTH_F1")
    vo.inputs["Scale"].default_value = 1 / 0.05
    vo.inputs["Randomness"].default_value = 1.0
    vo.inputs["Smoothness"].default_value = 0.6
    L.new(pos, vo.inputs["Vector"])
    sep = _n(nt, "ShaderNodeSeparateColor")
    L.new(vo.outputs["Color"], sep.inputs[0])
    jit = _m(nt, "MULTIPLY_ADD", sep.outputs[0], 0.22, 0.88)
    jit = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", 1.0, jit), kind, jit)
    hsv = _n(nt, "ShaderNodeHueSaturation")
    L.new(col, hsv.inputs["Color"])
    L.new(jit, hsv.inputs["Value"])
    hsv.inputs["Hue"].default_value = 0.5
    col = hsv.outputs[0]
    lit = attr_node(nt, "litter")
    fine = noise_tex(nt, pos, 1 / 0.02, 4.0, 0.6)                    # ffs: needle / leaf-fleck grain in the litter
    lcol = mixc(nt, ramp01(nt, mid, 0.3, 0.7), litter[0], litter[1])
    lcol = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, fine, 0.45, 0.7), 0.5), lcol, "#3A2A1C")
    if sat != 1.0:                                                   # ffs: mute the moss before the litter goes on
        hs2 = _n(nt, "ShaderNodeHueSaturation")
        L.new(col, hs2.inputs["Color"])
        hs2.inputs["Saturation"].default_value = sat
        hs2.inputs["Value"].default_value = 0.85
        col = hs2.outputs[0]
    lw = _n(nt, "ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.3
    col = mixc(nt, _m(nt, "MULTIPLY", _m(nt, "POWER", lw.outputs["Facing"], 2.0), 0.35 * sheen), col, "#E6EE9A")
    col = mixc(nt, ramp01(nt, lit, 0.35, 0.75), col, lcol)
    if bare:                                                         # ffs round 2: bare needle-litter / soil patches [p]
        bm = ramp01(nt, noise_tex(nt, pos, 0.6, 4.0, 0.6), 0.56 - 0.2 * bare, 0.6 - 0.2 * bare)
        col = mixc(nt, bm, col, mixc(nt, ramp01(nt, fine, 0.35, 0.75), lcol, "#3A2C20"))
    if lichen:
        lm = ramp01(nt, noise_tex(nt, pos, 0.8, 3.0, 0.6), 0.66 - 0.12 * lichen, 0.72 - 0.12 * lichen)
        col = mixc(nt, _m(nt, "MULTIPLY", lm, 0.8), col, mixc(nt, ramp01(nt, fine, 0.4, 0.7), "#A7AC92", "#C3C5AE"))
    ao = _n(nt, "ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.15
    col = mixc(nt, _m(nt, "MULTIPLY_ADD", ramp01(nt, ao.outputs["AO"], 0.2, 0.9), 0.55, 0.45), "#2F4416", col)
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, attr_node(nt, "contact"), 0.05, 0.95), 0.75), col, "#271E15")
    col = snow_on_top(nt, col, snow)
    L.new(col, bs.inputs["Base Color"])
    hA = _m(nt, "MULTIPLY_ADD", vo.outputs["Distance"], -1.0, _m(nt, "MULTIPLY", noise_tex(nt, pos, 1 / 0.006, 3.0, 0.6), 0.25))
    bp = _n(nt, "ShaderNodeBump")
    cdat = _n(nt, "ShaderNodeCameraData")
    L.new(_m(nt, "MULTIPLY", ramp01(nt, cdat.outputs["View Distance"], 22.0, 5.0), 0.55), bp.inputs["Strength"])
    bp.inputs["Distance"].default_value = 0.01
    L.new(_m(nt, "ADD", hA, _m(nt, "MULTIPLY", fine, lit)), bp.inputs["Height"])
    L.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.8
    bs.inputs["Specular IOR Level"].default_value = 0.2
    bs.inputs["Sheen Weight"].default_value = sheen
    bs.inputs["Sheen Roughness"].default_value = 0.35
    bs.inputs["Sheen Tint"].default_value = hexc("#EEF3A8")
    return m


def bark_mat(name, bark, snow=0.0):
    """Streaky bark with lichen blots (pano bark_mat). ffs: driven by a species.py `bark` row: upper (second colour above
    a height share, attribute `hz` 0..1 up the trunk), base_dark (dark rugged base up to N m, attribute `zm`), lenticels
    (birch dashes), smooth (fine grain, no streaks), blisters (pale resin bumps)."""
    m, nt, bs = new_mat(name)
    L = nt.links
    tc = _n(nt, "ShaderNodeTexCoord")
    mp = _n(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (5.0, 5.0, 0.9 if not bark.get("smooth") else 2.5)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    streak = noise_tex(nt, mp.outputs[0], 6.0, 4.0)
    blot = noise_tex(nt, tc.outputs["Object"], 11.0, 5.0, 0.62)
    tid = attr_node(nt, "tid")
    base, lich_hex, amt = bark["base"], bark["lichen"], bark.get("lichen_amt", 1.0)
    col = mixc(nt, ramp01(nt, streak, 0.35, 0.7), base[0], base[1])
    col = mixc(nt, _m(nt, "MULTIPLY", tid, 0.4), col, "#5C5A55")
    if bark.get("upper"):
        hexu, share = bark["upper"]
        col = mixc(nt, ramp01(nt, attr_node(nt, "hz"), share - 0.08, share + 0.08), col, hexu)
    if bark.get("lenticels"):
        mp2 = _n(nt, "ShaderNodeMapping")
        mp2.inputs["Scale"].default_value = (3.0, 3.0, 40.0)
        L.new(tc.outputs["Object"], mp2.inputs["Vector"])
        col = mixc(nt, ramp01(nt, noise_tex(nt, mp2.outputs[0], 3.0), 0.66, 0.71), col, bark["lenticels"])
    if bark.get("base_dark"):
        # ffs round 1 (critic 30 Oct: "a hard-edged pure black band cut off at the same height on every tree"): the
        # band top varies per tree (tid: 0.35-1.35 x up_m), its edge is noisy, dark fissures run on above it, and a
        # grey zone sits between black and white [p]
        hexd, up_m = bark["base_dark"]
        zm = attr_node(nt, "zm")
        top = _m(nt, "MULTIPLY_ADD", tid, up_m, up_m * 0.35)

        def band(lo_k, hi_k):
            mr = _n(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
            L.new(zm, mr.inputs["Value"])
            L.new(_m(nt, "MULTIPLY", top, lo_k), mr.inputs["From Min"])
            L.new(_m(nt, "MULTIPLY", top, hi_k), mr.inputs["From Max"])
            return mr.outputs["Result"]
        mpf = _n(nt, "ShaderNodeMapping")
        mpf.inputs["Scale"].default_value = (9.0, 9.0, 0.7)
        L.new(tc.outputs["Object"], mpf.inputs["Vector"])
        fiss = noise_tex(nt, mpf.outputs[0], 4.0, 5.0, 0.6)
        edge = noise_tex(nt, tc.outputs["Object"], 2.5, 3.0)
        d = _m(nt, "SUBTRACT", band(1.0, 0.2), _m(nt, "MULTIPLY_ADD", edge, 0.5, _m(nt, "MULTIPLY", streak, 0.2)))
        d = _m(nt, "MAXIMUM", _m(nt, "ADD", d, 0.25), _m(nt, "MULTIPLY", ramp01(nt, fiss, 0.6, 0.68), band(2.4, 0.6)))
        col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, d, 0.0, 0.2), 0.6), col, "#77726A")
        col = mixc(nt, ramp01(nt, d, 0.18, 0.42), col, hexd)
    thr = _m(nt, "MULTIPLY_ADD", tid, 0.12, 0.58 - 0.1 * amt)
    lich = _n(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    L.new(blot, lich.inputs["Value"])
    L.new(thr, lich.inputs["From Min"])
    L.new(_m(nt, "ADD", thr, 0.12), lich.inputs["From Max"])
    col = mixc(nt, lich.outputs["Result"], col, mixc(nt, ramp01(nt, streak, 0.3, 0.7), lich_hex[0], lich_hex[1]))
    col = snow_on_top(nt, col, snow * 0.5)
    L.new(col, bs.inputs["Base Color"])
    h = _m(nt, "MULTIPLY_ADD", lich.outputs["Result"], 0.6, streak)
    bp = _n(nt, "ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35 if bark.get("smooth") else 0.7
    bp.inputs["Distance"].default_value = 0.012
    L.new(h, bp.inputs["Height"])
    L.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.85
    bs.inputs["Specular IOR Level"].default_value = 0.2
    return m


def foliage_mat(name, hexes, snow=0.0, needle=True):
    """ffs: crown skirts / leaf clusters: two-tone noise clumps, dark gaps, thin-leaf translucency, alpha holes so light
    and sky show through (the pano's crown_gaps idea in the shader). hexes = (light, dark) [p]."""
    m, nt, bs = new_mat(name)
    L = nt.links
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    clump = noise_tex(nt, pos, 2.2 if needle else 1.4, 4.0, 0.6)
    fine = noise_tex(nt, pos, 18.0 if needle else 9.0, 3.0, 0.7)
    col = mixc(nt, ramp01(nt, clump, 0.35, 0.7), hexes[1], hexes[0])
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, fine, 0.55, 0.3), 0.6), col, "#1E2A16")
    col = snow_on_top(nt, col, snow)
    L.new(col, bs.inputs["Base Color"])
    holes = ramp01(nt, _m(nt, "ADD", clump, _m(nt, "MULTIPLY", fine, 0.6)), 0.46, 0.56)   # ffs round 2: more gaps [p]
    L.new(holes, bs.inputs["Alpha"])
    bp = _n(nt, "ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.8
    L.new(fine, bp.inputs["Height"])
    L.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.7
    bs.inputs["Specular IOR Level"].default_value = 0.25
    bs.inputs["Transmission Weight"].default_value = 0.0
    bs.inputs["Subsurface Weight"].default_value = 0.15                 # ffs round 2 [p]
    try:
        m.surface_render_method = "DITHERED"
    except Exception:
        pass
    return m


def plain_mat(name, hexes, rough=0.7, scale=8.0, snow=0.0):
    m, nt, bs = new_mat(name)
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    col = mixc(nt, ramp01(nt, noise_tex(nt, pos, scale, 3.0), 0.3, 0.7), hexes[0], hexes[1])
    col = snow_on_top(nt, col, snow)
    nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    return m


def tint_mat(name, hexes, third=None, rough=0.7, snow=0.0, sss=0.0):
    """ffs round 1: small scattered things (needles, leaves): colour per piece from attribute `tid` (0..1) between
    hexes, the top ~12 % of tid as `third` (old grey needles, red-brown leaves), slight noise darkening [p]."""
    m, nt, bs = new_mat(name)
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    tid = attr_node(nt, "tid")
    col = mixc(nt, tid, hexes[0], hexes[1])
    if third:
        col = mixc(nt, ramp01(nt, tid, 0.86, 0.9), col, third)
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, noise_tex(nt, pos, 3.0, 2.0), 0.4, 0.7), 0.3), col, "#1E1A14")
    col = snow_on_top(nt, col, snow)
    nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = 0.3
    if sss:
        bs.inputs["Subsurface Weight"].default_value = sss
    return m


def log_mat(name, bark=("#5C5146", "#433A31"), wood=("#8A7A66", "#A69479"), moss=("#4F5931", "#68723F"), snow=0.0):
    """ffs round 1 (critic 30 Oct: flat grey cylinders with lime blotches): deadwood with plated, cracked bark (voronoi
    edges), weathered grey-brown wood where attribute `wood` = 1 (ends, peeled patches) and muted moss where attribute
    `moss` = 1 (raised in the mesh) [p]."""
    m, nt, bs = new_mat(name)
    L = nt.links
    tc = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    streak = noise_tex(nt, tc, 9.0, 4.0)
    col = mixc(nt, ramp01(nt, streak, 0.35, 0.7), bark[0], bark[1])
    vo = _n(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
    vo.inputs["Scale"].default_value = 13.0
    L.new(tc, vo.inputs["Vector"])
    crack = ramp01(nt, vo.outputs["Distance"], 0.05, 0.0)
    col = mixc(nt, _m(nt, "MULTIPLY", crack, 0.85), col, "#1F1A15")
    mpw = _n(nt, "ShaderNodeMapping")
    mpw.inputs["Scale"].default_value = (2.0, 2.0, 2.0)
    L.new(tc, mpw.inputs["Vector"])
    grain = noise_tex(nt, mpw.outputs[0], 30.0, 4.0, 0.7)
    wcol = mixc(nt, ramp01(nt, grain, 0.3, 0.7), wood[0], wood[1])
    wd = ramp01(nt, attr_node(nt, "wood"), 0.4, 0.6)
    col = mixc(nt, wd, col, wcol)
    fine = noise_tex(nt, tc, 70.0, 4.0, 0.65)
    ms = ramp01(nt, attr_node(nt, "moss"), 0.25, 0.65)
    mcol = mixc(nt, ramp01(nt, fine, 0.3, 0.75), moss[0], moss[1])
    col = mixc(nt, ms, col, mcol)
    col = snow_on_top(nt, col, snow)
    L.new(col, bs.inputs["Base Color"])
    h = _m(nt, "ADD", _m(nt, "MULTIPLY", crack, -0.7), _m(nt, "MULTIPLY", fine, ms))
    bp = _n(nt, "ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.7
    bp.inputs["Distance"].default_value = 0.01
    L.new(h, bp.inputs["Height"])
    L.new(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.88
    bs.inputs["Specular IOR Level"].default_value = 0.2
    bs.inputs["Sheen Weight"].default_value = 0.3
    bs.inputs["Sheen Roughness"].default_value = 0.4
    return m


# ------------------------------------------------------------------ camera + light (crisp_forest_pano.py 1381-1475)
def hunt_camera(name, pitch_deg=24.0, d=5.4, L=4.6, cy=0.6, pivot=(0.0, 0.0), size=(1179, 2556)):
    """HuntCamera.viewpoint in the view frame (+y = facing). F = max(0.9 H, 1.2 W) points on the 393 x 852 probe."""
    sc = bpy.context.scene
    camd = bpy.data.cameras.new(name)
    camd.sensor_fit = "VERTICAL"
    camd.sensor_height = 24.0
    Hpt, Wpt = 852.0, 393.0
    F = max(0.9 * Hpt, 1.2 * Wpt)
    camd.lens = 12.0 * F / (Hpt / 2)
    camd.shift_y = cy - 0.5
    camd.clip_start = 0.05
    camd.clip_end = 500
    p = math.radians(pitch_deg)
    target = Vector((pivot[0], pivot[1] + L, 0.0))
    f = Vector((0, math.cos(p), -math.sin(p)))
    ob = bpy.data.objects.new(name, camd)
    sc.collection.objects.link(ob)
    ob.location = target - d * f
    ob.rotation_euler = (math.radians(90 - pitch_deg), 0, 0)
    sc.camera = ob
    return ob, target


def sun(name, frm, energy, col, ang, shadow=True):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = energy
    ld.color = col
    ld.angle = math.radians(ang)
    ld.use_shadow = shadow
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (-Vector(frm).normalized()).to_track_quat("-Z", "Y").to_euler()
    return o


def day_light(world_hex="#B9C9C0", world_k=0.78, fog=0.006, snow=False):
    """The Spruce and moss day rig (pano.json `sun`): key from the upper left a little behind the camera, cool fill, a
    soft world and a ground-dense fog box with no fog in the near 4 m. ffs: snow raises the fill (snow bounce) [p]."""
    sun("SUN", (-0.65, -0.25, 0.72), 4.2, (1.0, 0.93, 0.80), 1.2)
    sun("FILL", (0.5, 0.6, 0.6), 0.6 if snow else 0.35, (0.80, 0.90, 1.0), 20, shadow=False)
    w = bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hexc(world_hex)
    bg.inputs["Strength"].default_value = world_k
    try:                                                             # ffs round 2 (critic: flat grey-cyan sky) [p]
        wt = w.node_tree
        gen = wt.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
        sz = wt.nodes.new("ShaderNodeSeparateXYZ")
        wt.links.new(gen, sz.inputs[0])
        up = ramp01(wt, sz.outputs["Z"], 0.0, 0.6)
        sky = mixc(wt, up, "#D6DCD6", "#9FB4C4")
        cl = ramp01(wt, noise_tex(wt, gen, 3.0, 5.0, 0.6), 0.45, 0.7)
        sky = mixc(wt, _m(wt, "MULTIPLY", cl, 0.6), sky, "#E8EAE6")
        wt.links.new(sky, bg.inputs["Color"])
    except Exception as e:
        log("WARN sky gradient not applied:", e)
    if fog:
        fogbox(fog)


def fogbox(d0, hs=6.0, near=4.0):
    m = bpy.data.materials.new("fog")
    m.use_nodes = True
    fn = m.node_tree
    out = next(n for n in fn.nodes if n.type == "OUTPUT_MATERIAL")
    for n in list(fn.nodes):
        if n is not out:
            fn.nodes.remove(n)
    geo = fn.nodes.new("ShaderNodeNewGeometry")
    sepz = fn.nodes.new("ShaderNodeSeparateXYZ")
    fn.links.new(geo.outputs["Position"], sepz.inputs[0])
    cam = bpy.context.scene.camera
    dvm = fn.nodes.new("ShaderNodeVectorMath")
    dvm.operation = "DISTANCE"
    fn.links.new(geo.outputs["Position"], dvm.inputs[0])
    dvm.inputs[1].default_value = tuple(cam.location) if cam else (0, 0, 2)
    nr = ramp01(fn, dvm.outputs["Value"], near, near + 6.0)
    dz = _m(fn, "EXPONENT", _m(fn, "MULTIPLY", _m(fn, "DIVIDE", sepz.outputs["Z"], hs), -1.0))
    vol = fn.nodes.new("ShaderNodeVolumePrincipled")
    fn.links.new(_m(fn, "MULTIPLY", _m(fn, "MULTIPLY", dz, d0), nr), vol.inputs["Density"])
    # Blender 5.2: the default output node showed NO input sockets (KeyError "Volume", 30 Oct, pine_ridge), and the
    # loop above deleted every other node; so add a fresh output node and match its socket by name or identifier
    if not len(out.inputs):
        fn.nodes.remove(out)
        out = fn.nodes.new("ShaderNodeOutputMaterial")
    vin = next((s for s in out.inputs if "volume" in (s.name + s.identifier).lower()), None)
    if vin is None:
        log("WARN fog: no Volume socket on material output, inputs %s; fog skipped" % [(s.name, s.identifier) for s in out.inputs])
    else:
        fn.links.new(vol.outputs[0], vin)
    me = bpy.data.meshes.new("fogbox")
    fv = [[x, y, z] for z in (-3, 45) for y in (-80, 140) for x in (-110, 110)]
    me.from_pydata(fv, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(m)
    ob = bpy.data.objects.new("fogbox", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def render(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    log("CHECK wrote", path, os.path.exists(path))


def image_stats(path):
    """Mean / 1st / 99th percentile luminance of a written PNG: catches black, blown or flat frames before anyone looks."""
    img = bpy.data.images.load(path, check_existing=False)
    a = np.empty(img.size[0] * img.size[1] * img.channels, np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(-1, img.channels)[:, :3]
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    bpy.data.images.remove(img)
    return float(lum.mean()), float(np.percentile(lum, 1)), float(np.percentile(lum, 99))


def done(path_dir):
    """Last line of every step script (blender-render trap: a script error must not look like a finished render)."""
    open(os.path.join(path_dir, "DONE"), "w").write("ok\n")
    log("FFS_DONE")
