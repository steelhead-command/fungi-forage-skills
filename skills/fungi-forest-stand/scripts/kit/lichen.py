"""Kit asset: reindeer lichens (Cladonia rangiferina / C. stellaris type) and flat crusts, as on dry Nordic pine and
spruce floors (white tufts in Luke's luke_1030_floor_45_01): tufts of fine, much-branched hollow stalks, grey-white to
pale grey-green, the tips nodding one way (rangiferina) or packed into rounded heads (stellaris); and flat grey-green
crust and leafy lichens on a stone and on the ground beside it [p]. Drawn here [p all]: tufts 8-20 cm across, 4-8 cm
high; stalks branching 3-5 times; crust rosettes 2-8 cm.
Variants: A rangiferina-like grey tuft (nodding tips), B stellaris-like pale cushion (rounded heads), C a half-buried
stone with crusts + leafy rosettes and two small tufts. LOD 0 hero, 1 mid (one branching level less, 50 % stalks),
2 far (two levels less, 25 %).
g1 (31 Oct, judge 3): the smooth camo-dome stone is now a rough boulder with a crustose lichen texture (grey and
pale crusts, orange patches, black apothecia dots); Cladonia pale grey-white to mint grey (#D6DDD6), denser and
rounder cushions with fine many-forked tips, slight subsurface + occlusion; tufts in small clusters (A: 3-5 small
cushions), and the preview puts them in a few dry patches, not evenly over the moss.
Variants: A cluster of small reindeer-lichen cushions, B one big stellaris-like cushion + 2 small, C a lichen-
crusted boulder with tufts at its foot.
g2 (31 Oct, judge 4: camo paint blobs on smooth domes, grey puffs, too many even rocks): the stone is an angular,
faceted granite block (a cut polytope with flat faces and sharp edges) with dark cracks, half buried, moss-green at
its foot; the crust lichens are irregular rosettes of many sizes (two cell scales, ~45 % of the cells), grey-green
to near-white, covering far less of the stone, with few small orange Xanthoria spots; Cladonia drawn as coral-like
branched tufts (thicker, fewer stalks, more open forks) in pale grey-white to cream, 6-10 cm tall; the preview has
a third of the rocks and keeps the lichen in a few dry clusters.
Variants: A cluster of small reindeer-lichen cushions, B one big stellaris-like dome + 2 small, C a crusted boulder
with tufts at its foot."""
import math
import random

import numpy as np

import ground_kit as gk
import kit_common as kc

bpy = kc.bpy
_m, mixc, ramp01, principled, _n = kc._m, kc.mixc, kc.ramp01, kc.principled, kc._n
fl = kc.fl

VARIANTS = {
    "A": dict(seed=7, kind="rang", R=0.075, H=0.075, n=170, rock=False, tufts=(3, 5)),    # g2 [p]
    "B": dict(seed=19, kind="stel", R=0.12, H=0.09, n=380, rock=False, tufts=(1, 1)),
    "C": dict(seed=31, kind="rang", R=0.06, H=0.06, n=130, rock=True, tufts=(2, 3)),
}
LOD = {0: dict(drop=0, k=1.0, sides=4), 1: dict(drop=1, k=0.5, sides=3), 2: dict(drop=2, k=0.25, sides=3)}
MATS = {}


def crust_rock_mat(name):
    """g1: grey granite-like stone with crustose lichens: pale grey crusts with fine cracked edges, small orange
    patches, black apothecia dots on the crusts, dark grey-green moss-stain toward the base; rough bump [p]"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    obj = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    grain = fl.noise_tex(nt, obj, 180.0, 6.0, 0.7)
    rock = mixc(nt, ramp01(nt, grain, 0.35, 0.68), "#86847C", "#A8A49A")   # g2b: lighter granite [p]
    rock = mixc(nt, ramp01(nt, fl.noise_tex(nt, obj, 6.0, 3.0), 0.4, 0.62), rock, "#7E7A72")
    n1 = fl.noise_tex(nt, obj, 26.0, 8.0, 0.72)
    vc = _n(nt, "ShaderNodeTexVoronoi")   # g1b: round crust rosettes (cells ~3 cm), wobbly rims [p]
    vc.inputs["Scale"].default_value = 40.0
    wn = _n(nt, "ShaderNodeTexNoise")   # g1c: warp the cells so rosettes are irregular and coalesce (no polka dots)
    wn.inputs["Scale"].default_value = 18.0
    wn.inputs["Detail"].default_value = 6.0
    nt.links.new(obj, wn.inputs["Vector"])
    wv = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nt.links.new(wn.outputs["Color"], wv.inputs[0])
    wv.inputs[1].default_value = (0.05, 0.05, 0.05)
    nt.links.new(obj, wv.inputs[2])
    nt.links.new(wv.outputs[0], vc.inputs["Vector"])
    sep = _n(nt, "ShaderNodeSeparateColor")
    nt.links.new(vc.outputs["Color"], sep.inputs[0])
    rad = _m(nt, "MULTIPLY_ADD", sep.outputs[0], 0.4, 0.06)   # g2: per-rosette size, wider range [p]
    rim = _m(nt, "ADD", vc.outputs["Distance"], _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", n1, 0.5), 0.7))
    crust = _m(nt, "MULTIPLY", _m(nt, "LESS_THAN", rim, rad), ramp01(nt, sep.outputs[1], 0.45, 0.5))
    vb = _n(nt, "ShaderNodeTexVoronoi")   # g2: a second, bigger rosette scale, few cells kept [p]
    vb.inputs["Scale"].default_value = 13.0
    nt.links.new(wv.outputs[0], vb.inputs["Vector"])
    sepb = _n(nt, "ShaderNodeSeparateColor")
    nt.links.new(vb.outputs["Color"], sepb.inputs[0])
    rimb = _m(nt, "ADD", vb.outputs["Distance"], _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", n1, 0.5), 0.5))
    big = _m(nt, "MULTIPLY", _m(nt, "LESS_THAN", rimb, _m(nt, "MULTIPLY_ADD", sepb.outputs[0], 0.3, 0.12)),
             ramp01(nt, sepb.outputs[1], 0.8, 0.84))
    crust = _m(nt, "MAXIMUM", crust, big)
    ccol = mixc(nt, ramp01(nt, fl.noise_tex(nt, obj, 9.0, 4.0, 0.6), 0.35, 0.65), "#98A28A", "#B6BCAA")
    ccol = mixc(nt, ramp01(nt, sepb.outputs[2], 0.7, 0.8), ccol, "#D8DCCE")   # some rosettes near white [p]
    col = mixc(nt, crust, rock, ccol)
    n3 = fl.noise_tex(nt, obj, 48.0, 6.0, 0.7)
    orange = _m(nt, "MULTIPLY", ramp01(nt, n3, 0.7, 0.73), ramp01(nt, fl.noise_tex(nt, obj, 4.0, 2.0), 0.55, 0.6))   # g2: few small spots
    col = mixc(nt, orange, col, mixc(nt, ramp01(nt, grain, 0.3, 0.7), "#C8702A", "#DA9A3E"))
    vor = _n(nt, "ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 220.0
    nt.links.new(obj, vor.inputs["Vector"])
    dots = _m(nt, "MULTIPLY", ramp01(nt, vor.outputs["Distance"], 0.16, 0.11), crust)
    dots = _m(nt, "MULTIPLY", dots, ramp01(nt, fl.noise_tex(nt, obj, 30.0, 2.0), 0.45, 0.55))
    col = mixc(nt, dots, col, "#1A1A18")
    zc = _n(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(obj, zc.inputs[0])
    ck_ = _n(nt, "ShaderNodeTexVoronoi")   # g2: cracks along the stone (distance to cell edge, warped) [p]
    ck_.feature = "DISTANCE_TO_EDGE"
    ck_.inputs["Scale"].default_value = 2.2
    nt.links.new(wv.outputs[0], ck_.inputs["Vector"])
    crack = _m(nt, "MULTIPLY", ramp01(nt, ck_.outputs["Distance"], 0.008, 0.002),
               ramp01(nt, fl.noise_tex(nt, obj, 3.0, 2.0), 0.5, 0.6))   # g2b: a few fine cracks, not a net [p]
    col = mixc(nt, _m(nt, "MULTIPLY", crack, 0.85), col, "#24221E")
    mz = _m(nt, "ADD", zc.outputs["Z"], _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", n1, 0.5), 0.05))
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, mz, 0.03, 0.0), 0.85), col, "#566A28")   # g2: moss at the foot
    aon = _n(nt, "ShaderNodeAmbientOcclusion")
    aon.inputs["Distance"].default_value = 0.08
    nt.links.new(col, aon.inputs["Color"])
    col = mixc(nt, 0.35, col, aon.outputs["Color"])
    nt.links.new(col, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.88
    bs.inputs["Specular IOR Level"].default_value = 0.25
    bm = _n(nt, "ShaderNodeBump")
    bm.inputs["Distance"].default_value = 0.003
    nt.links.new(_m(nt, "SUBTRACT", _m(nt, "ADD", _m(nt, "MULTIPLY", grain, 0.6), _m(nt, "MULTIPLY", crust, 0.4)),
                    _m(nt, "MULTIPLY", crack, 1.2)), bm.inputs["Height"])
    nt.links.new(bm.outputs[0], bs.inputs["Normal"])
    return m


def _mats():
    if not MATS:
        kw = dict(vein_k=0.0, trans=0.3, back=0.3, rough=0.8, spec=0.15, sss=0.5, ao=0.03, ao_k=0.15, val=0.06)
        MATS["rang"] = gk.leaf_mat("clad_rang", ["#E8EEE8", "#ECEAD8", "#F0F0E4", "#DCE2D8", "#E6E4D2"], vein="#7E7058",
                                   mottle=0.1, mottle_hex="#C4C8BC", **kw)
        MATS["stel"] = gk.leaf_mat("clad_stel", ["#F0EEDC", "#F4F2E6", "#E8E8D8", "#ECEAD4"], vein="#9A9470",
                                   mottle=0.08, mottle_hex="#CCCCBC", **kw)
        MATS["tipdark"] = gk.plain("clad_tip", "#B0B2A4", "#BEC0B2", rough=0.8)
        MATS["rock"] = crust_rock_mat("lichen_rock")
        MATS["crust"] = gk.leaf_mat("crust_leafy", ["#8E9A80", "#A2AC92", "#98A488", "#B0B89E", "#7E8A72"],
                                    vein="#C2C8B2", vein_k=0.0, edge="#5A6250", edge_k=0.6, trans=0.0, rough=0.75,
                                    spec=0.2, mottle=0.3, mottle_hex="#6A745E", bump=0.0008)
    return MATS


def podetium(seed, q, kind):
    """one branching stalk up +Z, dichotomous splits, tips nodding toward +X (rang) or bunched (stel) [p]"""
    def make(coll):
        r = random.Random(seed)
        L = LOD[q]
        depth = (5 if kind == "rang" else 6) - L["drop"]
        parts = []

        def br(p, d, ln, rad, lv):
            nod = np.array([1.0, 0, -0.6]) * (0.35 if kind == "rang" else 0.0) * (lv / depth)
            d = kc.nrm(d + nod)
            P = kc.grow(p, d, ln, 2, r, lambda u: 0.0, wobble=0.12)
            last = lv >= depth
            parts.append(gk.tube_part(P, np.array([rad, rad * 0.9, rad * (0.5 if last else 0.85)]), L["sides"],
                                      1 if (last and kind == "rang" and r.random() < 0.5) else 0))
            if last:
                return
            nb = (2 if r.random() < 0.6 else 3) if lv < depth - 2 else (3 if r.random() < 0.6 else 4)   # g1: many-forked tips
            spread = 0.55 if kind == "rang" else 0.42   # g2: open coral-like forks [p]
            for i in range(nb):
                a = r.uniform(0, 6.28)
                dn = kc.nrm(d + kc.rot_about(kc.perp(d), d, a) * spread * r.uniform(0.7, 1.3))
                br(P[-1], dn, ln * r.uniform(0.68, 0.82), rad * 0.74, lv + 1)
        br(np.array([0, 0, -0.008]), np.array([r.uniform(-0.1, 0.1), r.uniform(-0.1, 0.1), 1.0]), 0.016, 0.0014, 0)   # g2: thicker   # r1: finer stalks, 3x as many (a dense cushion, not dead twigs)
        return gk.proto_obj(f"pod_{kind}_{seed}", coll, parts, [_mats()[kind], _mats()["tipdark"]])
    return make


def rosette(seed, q):
    """a flat leafy lichen rosette: lobed disc, edges lifted a little (ground / stone crust) [p]"""
    def make(coll):
        r = random.Random(seed)
        na, nr = (40, 4) if q == 0 else (16, 2)
        lobes = r.randint(6, 10)
        ph = r.uniform(0, 6.28)
        V, at = [], []
        for i in range(nr + 1):
            for j in range(na):
                th = 2 * math.pi * j / na
                rr = (i / nr) * (0.75 + 0.25 * abs(math.cos(lobes * th / 2 + ph)) ** 0.6)
                V.append((rr * math.cos(th), rr * math.sin(th), 0.08 * rr ** 3))
                at.append(i / nr)
        F = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr) for j in range(na)]
        return gk.proto_obj(f"ros_{seed}", coll, [(np.array(V), np.array(F), 0, dict(vein=np.array(at)))], [_mats()["crust"]])
    return make


def materials(barks):
    return {"rock": _mats()["rock"]}


def protos(q):
    return {"rang": kc.source(f"src_rang_q{q}", [podetium(700 + i, q, "rang") for i in range(5)]),
            "stel": kc.source(f"src_stel_q{q}", [podetium(720 + i, q, "stel") for i in range(5)]),
            "ros": kc.source(f"src_ros_q{q}", [rosette(740 + i, q) for i in range(4)])}


def tuft(T, rng, cx, cy, cz, R, H, n, kind):
    """g1: a dense rounded cushion: stalks lean out with the dome, heights (1 - rr^2)^0.5 [p]"""
    for x, y in gk.disc_points(rng, n, R, 0.0):
        rr = math.hypot(x, y) / R
        out = math.atan2(y, x)
        yaw = rng.uniform(0, 6.28) if kind == "stel" else rng.gauss(0.6, 0.6)
        d = kc.nrm([math.cos(out) * 0.6 * rr + 0.25 * math.cos(yaw), math.sin(out) * 0.6 * rr + 0.25 * math.sin(yaw), 0.0])
        d = kc.nrm(d + np.array([0, 0, -(0.1 + 0.55 * rr) * 0.6]))   # tipping +X down leans the stalk (+Z) outward [p]
        h = H * max(0.25, (1 - rr * rr)) ** 0.5 / 0.05
        T.leaf(kind, (cx + x, cy + y, cz - 0.004), d, h * rng.uniform(0.9, 1.08), rng.randrange(5), 0.3 + 0.5 * (1 - rr))


def rock(T, rng, q):
    """g2: an angular granite block: the unit sphere cut by 10-13 random planes (a faceted polytope with flat faces
    and sharp edges), a little surface noise, half buried (its centre 35 % of its half-height below ground) [p]"""
    na, nr = (56, 26) if q["drop"] == 0 else (20, 10)
    s = (rng.uniform(0.3, 0.4), rng.uniform(0.24, 0.32), rng.uniform(0.3, 0.38))
    nz = fl.Noise2(rng.randrange(999))
    planes = []
    for _ in range(rng.randint(10, 13)):
        n = kc.nrm([rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) * 0.8 + 0.3])
        planes.append((n, rng.uniform(0.72, 0.95)))
    planes.append((np.array([0, 0, 1.0]), rng.uniform(0.7, 0.85)))   # a flattish top [p]
    V = []
    for i in range(nr + 1):
        ph = math.pi * i / nr
        for j in range(na):
            th = 2 * math.pi * j / na
            u = np.array([math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)])
            r = 1.15
            for n, d in planes:
                c = float(np.dot(u, n))
                if c > 0.05:
                    r = min(r, d / c)
            r *= 1 + 0.025 * float(nz(np.array([u[0] * 5 + 3]), np.array([u[1] * 5 + u[2] * 5]))[0])
            V.append((u[0] * s[0] * r, u[1] * s[1] * r, u[2] * s[2] * r - s[2] * 0.35))
    F = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr) for j in range(na)]
    T.add_mesh("rock", np.array(V), np.array(F))
    return s


def build(cname, var, lod):
    v = VARIANTS[var]
    q = LOD[lod]
    rk = random.Random(v["seed"])
    T = kc.Tree(cname, lod)
    T.tv = rk.random()
    if v["rock"]:
        s = rock(T, rk, q)
        for k in range(0):   # g1b: flat leafy rosettes removed (read as pancakes); the crust texture carries it [p]
            a = rk.uniform(0, 6.28)
            on = k % 2 == 0
            rr = rk.uniform(0.2, 0.7) if on else rk.uniform(1.1, 1.8)
            x, y = rr * s[0] * math.cos(a), rr * s[1] * math.sin(a)
            z = (s[2] * math.sqrt(max(0.0, 1 - rr * rr)) - s[2] * 0.25 + 0.002) if on else 0.003
            T.leaf("ros", (x, y, z), (math.cos(a), math.sin(a), 0.0), rk.uniform(0.01, 0.03), rk.randrange(4), 0.3)
        for k in range(rk.randint(*v["tufts"])):
            a = rk.uniform(0, 6.28)
            tuft(T, rk, 1.2 * s[0] * math.cos(a), 1.2 * s[1] * math.sin(a), 0.0, v["R"] * rk.uniform(0.8, 1.2), v["H"],
                 int(v["n"] * q["k"]), v["kind"])
    else:
        nt = rk.randint(*v["tufts"])
        for k in range(nt):   # g1: a small cluster of cushions touching [p]
            a = rk.uniform(0, 6.28)
            rr = 0.0 if k == 0 else v["R"] * rk.uniform(1.4, 2.2) * (0.6 if nt == 1 else 1.0)
            sc = 1.0 if k == 0 else rk.uniform(0.55, 0.9)
            tuft(T, rk, rr * math.cos(a), rr * math.sin(a), 0.0, v["R"] * sc, v["H"] * (0.75 + 0.25 * sc),
                 int(v["n"] * q["k"] * sc), v["kind"])
        if nt == 1:
            for k in range(2):
                a = rk.uniform(0, 6.28)
                tuft(T, rk, v["R"] * 1.6 * math.cos(a), v["R"] * 1.6 * math.sin(a), 0.0, v["R"] * 0.45, v["H"] * 0.7,
                     int(v["n"] * q["k"] * 0.25), v["kind"])
    return T


# g1: lichen only in a few dry patches (noise mask ~18 % of the ground), clustered [p]
PREVIEW = gk.preview(["A"] * 5 + ["B"] * 3 + ["C"], close_at=(-0.45, -2.0), near=(45, 0.5), mid=(55, 0.8), far=(70, 1.5),
                     close_d=0.55, close_h=0.33, extra_close=4, close_min=0.3,
                     mask=gk.patch_mask(13, 2.6, 0.2))
