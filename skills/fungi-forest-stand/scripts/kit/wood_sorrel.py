"""Kit asset: wood sorrel (Oxalis acetosella), as in Luke's 30 Oct spruce-moss photos (luke_1030_ground_closeup_02,
floor_45_02 / 03): low carpets and loose clumps of long-stalked leaves, each of three heart-shaped (notched-tip)
leaflets spreading flat from the stalk top, some leaflets folded down; fresh mid green over the moss. Drawn here
[p all]: r1: leaflet 1.3-2.0 cm, stalks 2.5-6 cm above the moss (3.5 cm sunk), a slight V-fold and droop, pale green-pink stalks.
g1 (31 Oct, judge 6): paler glowing yellow-green (#8FC25A, +-8 % per plant, sss 0.3, trans 0.3, sheen), stalks cut
to 1.2-3.2 cm visible so leaves sit in the moss tips, each leaf tilted 10-30 deg, leaflets V-folded ~20 deg on the
midrib with a clear heart notch, loose noise patches (~40 % cover) with leaves 0.5-1.3x and ~20 % folded down (night
pose), contact occlusion at the base.
g2 (31 Oct, judge 5: invisible at game distance, flat even clover cut-outs, every clump alike, stilt stalks): dense
mats of 20-60 leaves, 3-5x more of them; leaflets 1.5x (1.8-2.8 cm); stalks ~40 % shorter (0.7-1.9 cm visible) so
the leaves sit just above the moss; leaflets V-folded ~27 deg on the midrib with a droop; pale, see-through
yellow-green #8FB85A with light coming through (trans 0.45, backlit glow), darker and yellowing leaves mixed in per
leaf; clumps 0.7-1.3x, hue +-4 %.
Variants: A dense carpet (r 0.22 m), B small clump (r 0.1 m), C loose spread with more folded leaves (r 0.3 m).
LOD 0 hero (fine notched blades), 1 mid (60 % of the leaves, coarser), 2 far (35 %, 6-row blades)."""
import math
import random

import numpy as np

import ground_kit as gk
import kit_common as kc

VARIANTS = {
    "A": dict(seed=11, R=0.15, n=55, clump=0.3, fold=0.12, cover=1.0),    # g2: dense mats [p]
    "B": dict(seed=23, R=0.08, n=24, clump=0.2, fold=0.10, cover=1.0),
    "C": dict(seed=37, R=0.2, n=42, clump=0.45, fold=0.35, cover=1.0),
}
LOD = {0: dict(nu=13, nv=7, k=1.0, segs=6, sides=4), 1: dict(nu=9, nv=5, k=0.6, segs=4, sides=3),
       2: dict(nu=5, nv=3, k=0.35, segs=3, sides=3)}
MATS = {}


def _mats():
    if not MATS:
        MATS["leaf"] = gk.leaf_mat("sorrel_leaf", ["#8FB85A", "#98BE62", "#86AE52", "#9FC46A", "#6E9844", "#5E8638",
                                                   "#8FB85A", "#93BA5E", "#A4C870", "#8AB456", "#B4B45C"],
                                   vein="#B4D67C", vein_k=0.3, trans=0.45, back=0.35, rough=0.45, spec=0.35,
                                   mottle=0.08, mottle_hex="#5E8A34", sss=0.3, hue=0.03, val=0.1, ao=0.05, ao_k=0.6,
                                   coat=0.08, base_dark=("#587E34", 0.4), inst_rand=True)
        MATS["stalk"] = gk.plain("sorrel_stalk", "#A8B07A", "#B48A78", rough=0.55, sss=0.3)
    return MATS


def leaflet_w(u):
    """obcordate: narrow at the stalk, widest near the tip, two rounded lobes either side of the notch [p]"""
    return 0.58 * math.sin(math.pi / 2 * min(u / 0.8, 1.0)) ** 1.3 * (1.0 - 0.25 * max(0.0, (u - 0.8) / 0.2) ** 2) + 0.01


def leaf_proto(seed, q):
    """one leaf: a short stalk up +Z (1.2-3.2 cm above the moss, 3.5 cm buried), three V-folded, heart-notched
    leaflets 120 deg apart at its top, the leaf plane tilted 10-30 deg; ~20 % in the folded-down night pose [p]"""
    def make(coll):
        r = random.Random(seed)
        L = LOD[q]
        h = r.uniform(0.007, 0.019)   # g2: stalks ~40 % shorter: leaves just above the moss [p]
        lean = np.array([r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3)]) * h
        P = np.array([[lean[0] * t * t, lean[1] * t * t, -0.035 + (h + 0.035) * t] for t in np.linspace(0, 1, L["segs"])])
        parts = [gk.tube_part(P, np.linspace(0.0009, 0.0006, len(P)), L["sides"], 1)]
        top = P[-1]
        folded = r.random() < (0.2 + 0.25 * (seed % 3 == 2))
        tilt = math.radians(r.uniform(10, 30))
        tax = r.uniform(0, 6.28)
        axis = np.array([math.cos(tax), math.sin(tax), 0.0])
        a0 = r.uniform(0, 6.28)
        for i in range(3):
            a = a0 + i * 2.094 + r.uniform(-0.2, 0.2)
            ls = r.uniform(0.018, 0.028)   # g2: 1.5x [p]
            dz = r.uniform(-1.2, -0.8) if folded else r.uniform(-0.12, 0.06)
            d = kc.rot_about(kc.nrm([math.cos(a), math.sin(a), dz]), axis, tilt)
            V, F, at = gk.blade(leaflet_w, L["nu"], L["nv"], notch=0.55, cup=-0.02, fold=0.5 + 0.4 * folded,
                                curl=r.uniform(0.3, 0.8), seed=seed + i)   # g2: ~27 deg midrib fold + droop [p]
            M = kc.frame(top, d, roll=r.uniform(-0.15, 0.15))
            parts.append((kc.xform(V * ls, M), F, 0, at))
        return gk.proto_obj(f"sorrel_{seed}", coll, parts, [_mats()["leaf"], _mats()["stalk"]])
    return make


def materials(barks):
    return _mats()


def protos(q):
    return {"leaf": kc.source(f"src_sorrel_q{q}", [leaf_proto(100 + i, q) for i in range(8)])}


def build(cname, var, lod):
    v = VARIANTS[var]
    rng = random.Random(v["seed"] * 7 + lod)
    T = kc.Tree(cname, lod)
    T.tv = rng.random()
    n = max(4, int(v["n"] * LOD[lod]["k"]))
    inside = gk.patch_mask(v["seed"], 0.09, v["cover"], box=0.4) if v["cover"] < 1 else (lambda x, y: True)
    for x, y in gk.disc_points(rng, n * (2 if v["cover"] < 1 else 1), v["R"], v["clump"]):
        if not inside(x, y):
            continue
        T.leaf("leaf", (x, y, 0.0), (math.cos(a := rng.uniform(0, 6.28)), math.sin(a), rng.uniform(-0.05, 0.05)),
               rng.uniform(0.7, 1.3) * (1.0 if lod == 0 else 1.1), rng.randrange(8), rng.random())
    return T


PREVIEW = gk.preview(["A", "A", "B", "C"], close_at=(-0.55, -1.6), near=(480, 0.15), mid=(420, 0.26), far=(480, 0.5),
                     close_d=0.75, close_h=0.42, extra_close=14, close_min=0.12, s=(0.7, 1.3),
                     mask=gk.patch_mask(5, 1.1, 0.48))   # g2: 3-5x more mats, clump size +-30 % [p]
