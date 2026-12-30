"""Kit asset: fallen leaf litter of silver birch and beech, the real leaf shapes (no discs): birch - small triangular
(deltoid) blades with a long drawn-out tip and a double-toothed edge, yellow to ochre and brown; beech - larger oval
blades with a short point, a wavy, near-untoothed edge and straight parallel side veins, copper-russet to tan. Dry
leaves lie curled, rolled at the edges, cupped or twisted, some flat, colour varying leaf to leaf [p]. r1: curl, roll and cup cut ~2x (first try stood the leaves on edge like shells). Drawn here
[p all]: birch 3-6 cm, beech 5-9 cm, 60-140 leaves per patch.
Variants: A birch patch, B beech patch, C mixed (both, sparser). LOD 0 hero (fine teeth), 1 mid (55 % leaves,
coarse blades), 2 far (25 %).
g1 (31 Oct, judge 3: cartoon paper cut-outs, beech piles wrong under spruce): no painted vein lines / hard edge bands;
soft mottled colour with ragged edge browning, decay holes (alpha), fine wrinkle bump, translucency and wet sheen;
80 % lie flat or gently cupped; mostly spruce-needle litter with scattered single small yellow toothed birch leaves
and a few rounder aspen leaves (no beech mats); yellow / ochre / brown / dark decayed mix; contact occlusion. No
use:texture leaf scan was in the library (the USFS birch photo is a whole-scene shot, not a cut-out), so the leaves
stay procedural.
Variants: A needle litter + scattered birch, B birch + aspen, C mostly needles with 2-4 leaves.
g2 (31 Oct, judge 3: flat orange blobs with no outline, far too sparse, one flat orange, needle litter not modelled):
birch leaves bigger (3.5-6 cm) with the toothed triangular outline on a finer grid, a visible midrib, edges curled up
on most leaves; ~10x the leaves (100-170 per patch) in clumped drifts (accumulations in hollows) plus rowan-like
narrow leaflets; colour per leaf (instancer attribute) from lemon yellow through ochre, tan, brown to grey-brown and
dark decayed, some see-through skeleton leaves (holes, more translucency); a brown needle mat of short 1-2 cm spruce
needles under them, dense in the middle and thinning out to nothing at the edge.
Variants: A birch drift over needle mat, B birch + aspen + rowan drift, C needle mat with a few leaves."""

import math
import random

import numpy as np

import ground_kit as gk
import kit_common as kc

VARIANTS = {
    "A": dict(seed=8, n=170, aspen=0.1, rowan=0.0, R=0.4, needles=2600),    # g2 [p]
    "B": dict(seed=18, n=140, aspen=0.3, rowan=0.15, R=0.4, needles=1600),
    "C": dict(seed=28, n=30, aspen=0.2, rowan=0.1, R=0.38, needles=3200),
}
LOD = {0: dict(k=1.0, nu=26, nv=11, kn=1.0), 1: dict(k=0.7, nu=10, nv=5, kn=0.45), 2: dict(k=0.5, nu=6, nv=3, kn=0.15)}
MATS = {}


def _mats():
    if not MATS:
        kw = dict(vein_k=0.45, edge_k=0.35, edge_noise=0.3, trans=0.35, back=0.2, rough=0.42, spec=0.35, coat=0.2,
                  holes=0.4, bump=0.0015, bump_scale=35.0, ao=0.03, ao_k=0.6, val=0.1, mottle_scale=28.0,
                  inst_rand=True)
        MATS["birch"] = gk.leaf_mat("litter_birch", ["#E0CC5A", "#D2B44A", "#C49A44", "#B0884A", "#9A7A54", "#866C52",
                                                     "#7E705E", "#5E4E3E", "#D8C468", "#A89470"], vein="#E8D27A",
                                    edge="#5E3E22", mottle=0.45, mottle_hex="#6A5030", **kw)
        MATS["aspen"] = gk.leaf_mat("litter_aspen", ["#D4A84E", "#B88A48", "#A07048", "#8A6A52", "#CCB066", "#6E5E4A"],
                                    vein="#E0B860", edge="#5A3620", mottle=0.45, mottle_hex="#6A4A2E", **kw)
        MATS["rowan"] = gk.leaf_mat("litter_rowan", ["#C4602E", "#B0582E", "#A06A3A", "#8A5A3A", "#D08A3A"],
                                    vein="#D89A5A", edge="#5A3020", mottle=0.4, mottle_hex="#6A3A22", **kw)
        MATS["needle"] = gk.leaf_mat("litter_needle", ["#8A6A4A", "#9A7854", "#7A5A40", "#A88A62", "#6E5440", "#8C7050",
                                                       "#7E6A58"], vein="#5A3A20", vein_k=0.0, trans=0.0, rough=0.6,
                                     spec=0.3, mottle=0.0, ao=0.0, inst_rand=True)   # g2: rust-brown, per needle [p]
    return MATS


def birch_w(u):
    """deltoid: broad, nearly straight across the base, widest at ~30 %, then a long tapering point [p]"""
    return (0.44 * (u / 0.22) ** 0.3 if u < 0.22 else 0.44 * ((1 - u) / 0.78) ** 1.15) + 0.004   # g2: broad base


def aspen_w(u):
    """near round with a short point [p]"""
    return 0.46 * math.sin(math.pi * min(u, 0.999) ** 0.85) ** 0.75 + 0.004


def rowan_w(u):
    """a rowan leaflet: narrow oblong, pointed [p]"""
    return 0.2 * math.sin(math.pi * min(u, 0.999) ** 0.9) ** 0.5 + 0.004


def leaf_proto(seed, q, kind):
    def make(coll):
        r = random.Random(seed)
        L = LOD[q]
        if kind == "birch":
            w = gk.teeth(birch_w, 13, 0.12, double=0.3, sharp=0.7) if q == 0 else birch_w
        elif kind == "rowan":
            w = gk.teeth(rowan_w, 14, 0.1, sharp=0.6) if q == 0 else rowan_w
        else:
            w = gk.teeth(aspen_w, 10, 0.07, sharp=1.6) if q == 0 else aspen_w
        shape = seed % 5                     # 0 flat, 1-3 edges curled up, 4 curled [p]
        V, F, at = gk.blade(w, L["nu"], L["nv"], cup=(0.02, 0.03, 0.1, 0.14, 0.12)[shape], fold=r.uniform(0, 0.04),
                            curl=(r.uniform(-0.1, 0.1), r.uniform(-0.1, 0.1), r.uniform(-0.2, 0.2), 0.15,
                                  r.uniform(0.35, 0.6))[shape],
                            roll=(0.0, 0.03, 0.05, 0.08, 0.12)[shape],   # g2: curled edges [p] twist=r.uniform(-0.12, 0.12),
                            wave=r.uniform(0.02, 0.05), seed=seed)
        stalk = gk.tube_part([[-0.14, 0, 0.0], [-0.07, 0, 0.003], [0.0, 0, 0.0]], np.array([0.006, 0.005, 0.004]), 3, 0)
        V = V - np.array([0.0, 0.0, V[:, 2].min()])           # rests on the ground [p]
        return gk.proto_obj(f"{kind}_{seed}", coll, [(V, F, 0, at), stalk], [_mats()[kind]])
    return make


def needle_proto(seed, q):
    def make(coll):
        r = random.Random(seed)
        P = np.array([[t, 0, 0.04 * t * (1 - t) * r.uniform(-1, 1)] for t in np.linspace(0, 1, 4)])
        return gk.proto_obj(f"lneedle_{seed}", coll, [gk.tube_part(P, np.array([0.045, 0.045, 0.04, 0.018]),
                                                                    4 if q == 0 else 3, 0)], [_mats()["needle"]])
    return make


def materials(barks):
    return {}


def protos(q):
    return {"birch": kc.source(f"src_birchleaf_q{q}", [leaf_proto(600 + i, q, "birch") for i in range(10)]),
            "aspen": kc.source(f"src_aspenleaf_q{q}", [leaf_proto(640 + i, q, "aspen") for i in range(5)]),
            "rowan": kc.source(f"src_rowanleaf_q{q}", [leaf_proto(680 + i, q, "rowan") for i in range(5)]),
            "needle": kc.source(f"src_lneedle_q{q}", [needle_proto(660 + i, q) for i in range(3)])}


def build(cname, var, lod):
    v = VARIANTS[var]
    q = LOD[lod]
    rk = random.Random(v["seed"])
    T = kc.Tree(cname, lod)
    T.tv = rk.random()
    R = v["R"]
    # g2: the needle mat: dense in the middle, thinning to nothing at a noisy edge (no outline) [p]
    nz = kc.fl.Noise2(v["seed"] + 3)
    for x, y in gk.disc_points(rk, max(1, int(v["needles"] * q["kn"])), R * 1.25, 0.0):
        rr = math.hypot(x, y) / (R * 1.25)
        if rk.random() > (1.0 - rr) ** 0.8 * (0.6 + 0.4 * float(nz(np.array([x / 0.12]), np.array([y / 0.12]))[0])) * 1.4:
            continue
        a = rk.uniform(0, 6.28)
        T.leaf("needle", (x, y, rk.uniform(0.0, 0.004)), (math.cos(a), math.sin(a), rk.uniform(-0.08, 0.08)),
               rk.uniform(0.010, 0.019), rk.randrange(3), rk.random())
    # g2: leaves in drifts: clumped toward 3 hollows, stacked a little where they pile [p]
    pts = gk.disc_points(rk, v["n"], R, 0.55, centres=3)
    for i, (x, y) in enumerate(pts):
        if rk.random() > q["k"]:
            continue
        x2 = rk.random()
        kind = "rowan" if x2 < v["rowan"] else ("aspen" if x2 < v["rowan"] + v["aspen"] else "birch")
        a = rk.uniform(0, 6.28)
        d = (math.cos(a), math.sin(a), rk.uniform(-0.06, 0.06))
        sc = {"birch": rk.uniform(0.035, 0.06), "aspen": rk.uniform(0.045, 0.07), "rowan": rk.uniform(0.04, 0.06)}[kind]
        roll = rk.uniform(-0.2, 0.2) + (math.pi if rk.random() < 0.2 else 0.0)
        T.leaf(kind, (x, y, 0.002 + 0.0015 * (i % 4) + rk.uniform(0, 0.002)), d,
               sc * (1.0 if lod == 0 else 1.1), rk.randrange(10), rk.random(), roll=roll)
    return T


PREVIEW = gk.preview(["A", "A", "B", "C"], close_at=(-0.45, -1.9), near=(90, 0.45), mid=(110, 0.65), far=(130, 1.1),
                     close_d=0.6, close_h=0.36, extra_close=3, close_min=0.4, mask=gk.patch_mask(23, 1.6, 0.55))
