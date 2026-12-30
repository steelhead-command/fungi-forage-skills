"""Shared helpers for the forest-floor kit assets (30-31 Oct 2026): wood sorrel, bilberry, ferns, moss clumps, cones
and twigs, leaf litter, lichen. Each asset module keeps build_asset.py's interface (VARIANTS, PREVIEW, materials,
protos, build) and builds small clumps / patches that the preview scatters by the hundred on the pano moss patch.
New here [p]: a grid leaf blade with an outline function (teeth, notch, cup, fold, curl), a leaf / litter material
(per-copy colour from a list of hexes, vein and edge tint, backlight), a scatter helper for the preview rows and the
game / close cameras for ground things (the hunt camera's 5.4 m at 24 deg pitch). Every size, count, angle and hex is
a drawing choice from the reference photos [p]."""
import math
import os
import random

import numpy as np

import kit_common as kc

bpy = kc.bpy
_n, _m, mixc, ramp01, attr_node, principled = kc._n, kc._m, kc.mixc, kc.ramp01, kc.attr_node, kc.principled
fl = kc.fl


# ------------------------------------------------------------------ geometry
def blade(width, nu=16, nv=5, notch=0.0, cup=0.15, fold=0.0, curl=0.0, roll=0.0, twist=0.0, wave=0.0, seed=0):
    """A leaf blade from its stalk end at the origin along +x (length 1), face +z. width(u) = half width / length at
    u in 0..1 (teeth go in there). notch: the middle of the tip pulled back (heart / obcordate tips). cup: edges up;
    fold: V-fold along the midrib; curl: lengthwise bend (+ = tip down); roll: the edges roll in (dry litter);
    twist: radians tip vs base; wave: edge ripple. Returns V, F (quads), attrs (vein = |v|, u) [p]."""
    r = random.Random(seed)
    u = np.linspace(0.0, 1.0, nu)
    v = np.linspace(-1.0, 1.0, nv)
    U, Vv = np.meshgrid(u, v, indexing="ij")
    W = np.asarray([width(x) for x in u])[:, None] * np.ones_like(Vv)
    L = 1.0 - notch * (1.0 - np.abs(Vv)) ** 1.6 * U ** 6
    X = U * L
    Y = Vv * W
    Z = fold * np.abs(Y) + cup * Vv ** 2 * W
    if roll:
        Z = Z + roll * np.abs(Vv) ** 3 * W * 2.0
        Y = Y * (1.0 - 0.35 * roll * np.abs(Vv) ** 2)
    if wave:
        ph = r.uniform(0, 6.28)
        Z = Z + wave * np.sin(U * 9.0 + ph) * np.abs(Vv) * W
    if twist:
        a = twist * U
        Y, Z = Y * np.cos(a) - Z * np.sin(a), Y * np.sin(a) + Z * np.cos(a)
    if curl:
        # bend about the y axis: arc of angle curl over the length
        k = curl
        th = k * X
        X, Z = np.sin(th) / k + Z * np.sin(th), -(1.0 - np.cos(th)) / k + Z * np.cos(th)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    F = fl.grid_faces(nu, nv, False)
    return V, F, dict(vein=np.abs(Vv).ravel(), u=U.ravel())


def teeth(base, n, depth, double=0.0, sharp=1.0):
    """width function with saw teeth: base(u) * (1 - depth * saw), saw rising toward the tip [p]"""
    def w(x):
        t = (x * n) % 1.0
        s = t ** sharp
        if double:
            s = 0.65 * s + double * ((x * n * 2) % 1.0)
        return max(0.0, base(x) * (1.0 - depth * (1.0 - s)))
    return w


def place_mesh(V, M):
    return kc.xform(V, M)


def rot_z(V, a):
    c, s = math.cos(a), math.sin(a)
    V = np.asarray(V, float)
    return np.stack([V[:, 0] * c - V[:, 1] * s, V[:, 0] * s + V[:, 1] * c, V[:, 2]], -1)


def disc_points(rng, n, R, clump=0.0, centres=3):
    """n points in a disc of radius R; clump > 0 pulls them toward a few centres [p]"""
    cs = [(rng.uniform(-R, R) * 0.6, rng.uniform(-R, R) * 0.6) for _ in range(centres)]
    out = []
    while len(out) < n:
        x, y = rng.uniform(-R, R), rng.uniform(-R, R)
        if x * x + y * y > R * R:
            continue
        if clump:
            cx, cy = cs[rng.randrange(len(cs))]
            x, y = x + (cx - x) * clump * rng.random(), y + (cy - y) * clump * rng.random()
        out.append((x, y))
    return out


def proto_obj(name, coll, parts, mats):
    """parts: list of (V, F, mi, attrs); one mesh object with material slots mats [p]"""
    A = kc.Acc()
    for V, F, mi, at in parts:
        A.add(V, F, mi, **(at or {}))
    return A.build(name, coll, mats)


def tube_part(P, R, sides=4, mi=0, **at):
    V, F = kc.tube(P, R, sides)
    return (V, F, mi, at)


# ------------------------------------------------------------------ materials
def leaf_mat(name, hexes, vein="#C8D27A", vein_k=0.25, edge=None, edge_k=0.0, trans=0.3, rough=0.55, spec=0.3,
             mottle=0.15, mottle_hex="#3A2A18", sss=0.0, bump=0.0, ribs=None, ao=0.0, ao_k=0.7, coat=0.0, hue=0.0,
             val=0.0, rand_attr=None, holes=0.0, edge_noise=0.0, mottle_scale=22.0, bump_scale=60.0, base_dark=None,
             inst_rand=False, back=0.0):
    """g1 (31 Oct, judge pass 7) adds [p]: ao = contact occlusion reach in m (EEVEE AO node, ao_k strength); coat =
    wet sheen; hue / val = per-copy hue and brightness shift (+-); rand_attr = a mesh attribute in place of Object
    Info random (per-part colour inside one mesh, e.g. one cone of several); holes = eaten / decayed holes (alpha);
    edge_noise = a ragged, uneven edge browning instead of an even band; base_dark = (hex, k) darkening toward the
    blade base / low u (attribute u)."""
    """Per-copy colour from the hexes (Object Info random), a 2-5 cm noise mottle, the midrib / veins tinted by mesh
    attribute vein (0 = midrib), an edge tint (dry margins), thin-leaf translucency [p]."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    oi = _n(nt, "ShaderNodeObjectInfo")
    rnd = attr_node(nt, rand_attr) if rand_attr else oi.outputs["Random"]
    if inst_rand:   # g2: per-leaf colour inside one clump: the instancer point attribute `shade` set to a random 0-1 [p]
        sh = _n(nt, "ShaderNodeAttribute", attribute_name="shade", attribute_type="INSTANCER").outputs["Fac"]
        rnd = _m(nt, "FRACT", _m(nt, "ADD", rnd, sh))
    col = hexes[0]
    k = len(hexes)
    for i in range(1, k):
        col = mixc(nt, ramp01(nt, rnd, (i - 0.6) / k, (i + 0.1) / k), col, hexes[i])
    obj = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    if mottle:
        nz = fl.noise_tex(nt, obj, mottle_scale, 3.0)
        col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, nz, 0.55, 0.8), mottle), col, mottle_hex)
    va = attr_node(nt, "vein")
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, va, 0.12, 0.0), vein_k), col, vein)
    if edge:
        ev = va
        if edge_noise:
            ev = _m(nt, "ADD", va, _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", fl.noise_tex(nt, obj, 9.0, 4.0), 0.5), edge_noise))
        col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, ev, 0.55 if edge_noise else 0.7, 1.0), edge_k), col, edge)
    if base_dark:
        col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, attr_node(nt, "u"), 0.35, 0.0), base_dark[1]), col, base_dark[0])
    if hue or val:
        hs = _n(nt, "ShaderNodeHueSaturation")
        r2 = _m(nt, "FRACT", _m(nt, "MULTIPLY", rnd, 7.31))
        nt.links.new(_m(nt, "MULTIPLY_ADD", r2, 2 * hue, 0.5 - hue), hs.inputs["Hue"])
        r3 = _m(nt, "FRACT", _m(nt, "MULTIPLY", rnd, 13.7))
        nt.links.new(_m(nt, "MULTIPLY_ADD", r3, 2 * val, 1.0 - val), hs.inputs["Value"])
        nt.links.new(col, hs.inputs["Color"])
        col = hs.outputs["Color"]
    if ribs:   # (n, hex, k): straight parallel side veins running out from the midrib toward the tip [p]
        ua = attr_node(nt, "u")
        x = _m(nt, "FRACT", _m(nt, "SUBTRACT", _m(nt, "MULTIPLY", ua, ribs[0]), _m(nt, "MULTIPLY", va, 0.9)))
        line = ramp01(nt, _m(nt, "ABSOLUTE", _m(nt, "SUBTRACT", x, 0.5)), 0.38, 0.5)
        col = mixc(nt, _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", line, ramp01(nt, va, 0.95, 0.6)), ribs[2]), col, ribs[1])
    if ao:
        aon = _n(nt, "ShaderNodeAmbientOcclusion")
        aon.inputs["Distance"].default_value = ao
        nt.links.new(col, aon.inputs["Color"])
        col = mixc(nt, ao_k, col, aon.outputs["Color"])
    nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Specular IOR Level"].default_value = spec
    if coat:
        bs.inputs["Coat Weight"].default_value = coat
        bs.inputs["Coat Roughness"].default_value = 0.22
    if holes:
        hn = fl.noise_tex(nt, obj, 14.0, 3.0)
        nt.links.new(ramp01(nt, hn, 0.5 + 0.3 * (1 - holes), 0.48 + 0.3 * (1 - holes)), bs.inputs["Alpha"])
    if sss:
        bs.inputs["Subsurface Weight"].default_value = sss
        bs.inputs["Subsurface Radius"].default_value = (0.4, 1.0, 0.25)
        bs.inputs["Subsurface Scale"].default_value = 0.005
    if bump:
        bm = _n(nt, "ShaderNodeBump")
        bm.inputs["Distance"].default_value = bump
        nt.links.new(fl.noise_tex(nt, obj, bump_scale, 4.0), bm.inputs["Height"])
        nt.links.new(bm.outputs[0], bs.inputs["Normal"])
    surf = bs.outputs[0]
    if trans:
        tr = _n(nt, "ShaderNodeBsdfTranslucent")
        nt.links.new(col, tr.inputs["Color"])
        mx = _n(nt, "ShaderNodeMixShader")
        mx.inputs[0].default_value = trans
        if back:   # g2: backlit glow: the translucent part brighter than the surface colour (light through the leaf) [p]
            bc = _n(nt, "ShaderNodeHueSaturation")
            bc.inputs["Value"].default_value = 1.0 + back
            bc.inputs["Saturation"].default_value = 1.1
            nt.links.new(col, bc.inputs["Color"])
            nt.links.new(bc.outputs["Color"], tr.inputs["Color"])
        nt.links.new(surf, mx.inputs[1])
        nt.links.new(tr.outputs[0], mx.inputs[2])
        surf = mx.outputs[0]
    nt.links.new(surf, out.inputs["Surface"])
    return m


def plain(name, a, b=None, rough=0.7, dent=0.004, depth=0.0003, sss=0.0):
    return kc.ck.clay(name, a, b or a, rough=rough, dent=dent, depth=depth, sss=sss)


# ------------------------------------------------------------------ preview rows
GAME = dict(loc=(0.0, -4.93, 2.2), target=(0.0, 0.0, 0.0), lens=26.0, size=(1600, 1200))   # hunt cam d 5.4, pitch 24


def scatter(vars_, n, x0, x1, y0, y1, seed, min_d=0.2, s=(0.85, 1.15), lod=None, avoid=None):
    """n spots in a box with a minimum spacing; (var, x, y, yaw, scale) or (var, lod, x, y, yaw, scale) [p]"""
    rng = random.Random(seed)
    pts, tries = [], 0
    while len(pts) < n and tries < n * 60:
        tries += 1
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if avoid and avoid(x, y):
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < min_d ** 2 for a, b in pts[-400:]):
            continue
        pts.append((x, y))
    out = []
    for x, y in pts:
        v = vars_[rng.randrange(len(vars_))]
        row = (v, x, y, rng.uniform(0, 6.283), rng.uniform(*s))
        out.append(row if lod is None else (row[0], lod) + row[1:])
    return out


def patch_mask(seed, scale, cover, box=25.0):
    """g1: a noise mask for loose patches: True inside, `cover` = share of the ground inside (quantile of the noise
    over the preview box) [p]"""
    nz, nz2 = fl.Noise2(seed), fl.Noise2(seed + 1)
    g = np.linspace(-box, box, 240)
    X, Y = np.meshgrid(g, g)

    def f(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        return nz(x / scale, y / scale) + 0.45 * nz2(x / (scale * 0.37), y / (scale * 0.37))
    thr = float(np.quantile(f(X, Y), 1.0 - cover))
    return lambda x, y: float(f(np.array([x]), np.array([y]))[0]) >= thr


def preview(vars_, close_at, near=(60, 0.35), mid=(60, 0.6), far=(80, 1.2), close_d=1.0, close_h=0.55, seed=7,
            s=(0.85, 1.15), extra_close=12, close_min=0.15, avoid=None, mask=None):
    """the standard ground preview: a few dozen copies in the near field (LOD 0), more behind (LOD 1, 2), a cluster
    around the close-view spot; game camera = hunt camera distance; close camera close_d from close_at [p]"""
    cx, cy = close_at
    if mask:
        av0 = avoid
        avoid = (lambda x, y: (av0 is not None and av0(x, y)) or not mask(x, y))
    hero = scatter(vars_, near[0], -3.2, 3.2, -2.6, 1.6, seed, near[1], s, avoid=avoid)
    hero += [(vars_[i % len(vars_)], cx + dx, cy + dy, yaw, sc) for i, (_, dx, dy, yaw, sc) in
             enumerate(scatter(vars_, extra_close, -0.45, 0.45, -0.35, 0.45, seed + 1, close_min, s))]
    back = scatter(vars_, mid[0], -5.0, 5.0, 1.6, 7.0, seed + 2, mid[1], s, lod=1, avoid=avoid)
    back += scatter(vars_, far[0], -12.0, 12.0, 7.0, 22.0, seed + 3, far[1], s, lod=2, avoid=avoid)
    close = dict(loc=(cx - 0.25 * close_d, cy - close_d, close_h), target=(cx, cy + 0.05, 0.04), lens=30.0, size=(900, 1200))
    return dict(hero=hero, back=back, game=dict(GAME), close=close, fog=0.006, far=0.01, mounds=False, plants=False,
                amp=0.7, sink=0.0, litter_cut=0.38, photo_ground=True,
                # Luke's spruce-moss floor (luke_1030_floor_45_01 / 02): a deeper olive-to-yellow green than the pano
                # lawn, with brown needle duff between [p]
                moss_kw=dict(moss=("#4C6224", "#6A842C", "#8A9C3A", "#77783A"), top="#94A646", hollow="#2C3B16"))


# ------------------------------------------------------------------ photo ground (local-materials maps of Luke's moss)
LUKE_MOSS = os.path.join(kc.KIT_ART, "_tex", "luke_moss_floor")


def photo_ground(ob, maps=LUKE_MOSS, patch=0.7, bump=0.012, ao=0.12):
    """Swap the preview ground's material for Luke's own spruce-moss floor photo (luke_1030_floor_45_01, own licence,
    use: texture; a 950 px square crop with no mushroom in it, maps by material-lab via the local-materials skill):
    colour + height bump + roughness, sampled at two scales (0.7 m and 1.9 m, turned 37 deg) mixed by a 3 m noise so
    the tile does not repeat visibly [p]."""
    name = os.path.basename(maps)
    m = bpy.data.materials.new("photo_moss")
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    obj = _n(nt, "ShaderNodeTexCoord").outputs["Object"]

    def img(kind, scale, rot, srgb=True):
        mp = _n(nt, "ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0 / scale, 1.0 / scale, 1.0)
        mp.inputs["Rotation"].default_value = (0.0, 0.0, rot)
        nt.links.new(obj, mp.inputs["Vector"])
        tx = _n(nt, "ShaderNodeTexImage")
        tx.image = bpy.data.images.load(os.path.join(maps, f"{name}_{kind}.png"), check_existing=True)
        if not srgb:
            tx.image.colorspace_settings.name = "Non-Color"
        tx.interpolation = "Smart"
        nt.links.new(mp.outputs[0], tx.inputs["Vector"])
        return tx.outputs["Color"]
    k = ramp01(nt, fl.noise_tex(nt, obj, 0.33, 2.0), 0.4, 0.6)
    col = mixc(nt, k, img("base_color", patch, 0.0), img("base_color", patch * 2.7, 0.65))
    hgt = mixc(nt, k, img("height", patch, 0.0, False), img("height", patch * 2.7, 0.65, False))
    rgh = mixc(nt, k, img("roughness", patch, 0.0, False), img("roughness", patch * 2.7, 0.65, False))
    if ao:   # g1: contact occlusion under every small thing on the floor (judge: no contact shadows) [p]
        aon = _n(nt, "ShaderNodeAmbientOcclusion")
        aon.inputs["Distance"].default_value = ao
        nt.links.new(col, aon.inputs["Color"])
        col = mixc(nt, 0.85, col, aon.outputs["Color"])
    nt.links.new(col, bs.inputs["Base Color"])
    nt.links.new(rgh, bs.inputs["Roughness"])
    bs.inputs["Specular IOR Level"].default_value = 0.25
    bm = _n(nt, "ShaderNodeBump")
    bm.inputs["Distance"].default_value = bump
    nt.links.new(hgt, bm.inputs["Height"])
    nt.links.new(bm.outputs[0], bs.inputs["Normal"])
    ob.data.materials.clear()
    ob.data.materials.append(m)
    kc.log("CHECK photo ground", maps, f"patch {patch} m")
    return m
