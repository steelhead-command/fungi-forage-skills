"""Kit asset: bilberry (Vaccinium myrtillus), the low shrub of the spruce-moss floor: many green, angular (4-sided),
zig-zag stems from the ground, much branched, with small oval pointed leaves set alternately along the twigs, fine
teeth on the margin. Late October (Luke's photos are 30 Oct): some shrubs still green, some turning red / orange,
some half bare [p]. Drawn here [p all]: 18-38 cm tall, 3-7 stems, leaves 1.3-2.6 cm, every 1.4-2.2 cm on the twig.
g1 (31 Oct, judge 5: a generic shrub): small oval finely toothed leaves 0.9-1.7 cm (L:W ~1.6), fresh yellow-green
(Luke-like photo 3) with red only as a 5-10 % edge blush and ~3 % whole red leaves; 3-6 ridged green angular zig-zag
stems per plant leaning out 30-45 deg and branching densely at 30-45 deg; a few dark blue-black berries (7 mm, matt
bloom) hanging under the leaves; translucency + a little gloss; the preview packs them into connected low mats.
g2 (31 Oct, judge 5: round disc leaves = box / clover, no zig-zag stems, one saturated green, no berries, grass tufts
at game distance): ovate leaves with a pointed tip, 2-3 cm, finely toothed, a visible paler midrib, alternate along
the twigs; thick angular (4-sided) bright green stems #6E9A3A, zig-zag at every node, branching at sharp 45-65 deg and
showing between the leaves; yellow-green new growth, reddish edges / tips on ~25 % of leaves and ~4 % whole red or
orange autumn leaves, per-leaf colour; B carries ~20 blue-black berries under the leaves; plants 30-40 cm tall with
rounded tops (outer stems lower and leaning out), packed into big continuous mats.
Variants: A green bushy shrub, B green with berries and edge blush, C lower, sparser (55 % leaves).
LOD 0 hero, 1 mid (55 % leaves, 3-sided stems, no fine twigs), 2 far (30 % leaves, coarse blades)."""
import math
import random

import numpy as np

import ground_kit as gk
import kit_common as kc

VARIANTS = {
    "A": dict(seed=5, H=(0.3, 0.4), stems=(6, 8), leaf=1.0, red=0.02, R=0.16, berries=0),    # g2 [p]
    "B": dict(seed=17, H=(0.28, 0.38), stems=(6, 8), leaf=0.85, red=0.03, R=0.15, berries=22),
    "C": dict(seed=29, H=(0.22, 0.32), stems=(5, 7), leaf=0.6, red=0.04, R=0.14, berries=4),
}
LOD = {0: dict(nu=12, nv=5, k=1.0, sides=4, twigs=True), 1: dict(nu=7, nv=3, k=0.55, sides=4, twigs=True),
       2: dict(nu=5, nv=3, k=0.3, sides=3, twigs=False)}
MATS = {}


def _mats():
    if not MATS:
        MATS["stem"] = gk.plain("bil_stem", "#6E9A3A", "#82AC44", rough=0.42, dent=0.003, depth=0.0002)
        # g2: per-leaf colour (inst_rand): mid green, darker older leaves, yellow-green new growth; midrib paler [p]
        lk = dict(vein="#C4DA82", vein_k=0.55, trans=0.35, back=0.25, rough=0.38, spec=0.45, mottle=0.08,
                  mottle_hex="#4E7A2C", sss=0.15, hue=0.025, val=0.08, coat=0.12, ao=0.06, ao_k=0.5, inst_rand=True,
                  base_dark=("#4E7A2E", 0.25))
        MATS["leaf"] = gk.leaf_mat("bil_leaf", ["#6E9E38", "#7AA83E", "#5E8E32", "#86B246", "#A4C452", "#B2CC5C",
                                                "#689A36", "#94BA4A"], **lk)
        MATS["leaf_b"] = gk.leaf_mat("bil_leaf_b", ["#7AA83E", "#6E9E38", "#86B246", "#94B448"], edge="#A8402A",
                                     edge_k=0.5, edge_noise=0.6, **lk)   # reddish edges and tips [p]
        MATS["leaf_r"] = gk.leaf_mat("bil_leaf_r", ["#B0442A", "#C4642C", "#9A3C26", "#D0822E"], vein="#D09A5A",
                                     vein_k=0.35, trans=0.35, back=0.25, rough=0.4, spec=0.4, mottle=0.2,
                                     mottle_hex="#6A3020", ao=0.06, inst_rand=True)
        MATS["berry"] = gk.plain("bil_berry", "#1C2236", "#3A4462", rough=0.8, dent=0.002, depth=0.0001)
    return MATS


def leaf_w(u):
    """g2: ovate, widest at ~35 %, tapering to a pointed tip, L:W ~2 [p]"""
    return 0.33 * math.sin(math.pi * min(u, 0.999) ** 0.72) ** 0.7 * (1.0 - 0.25 * u) + 0.003


def leaf_proto(seed, q):
    def make(coll):
        r = random.Random(seed)
        L = LOD[q]
        w = gk.teeth(leaf_w, 24, 0.07, sharp=0.6) if q == 0 else leaf_w
        V, F, at = gk.blade(w, L["nu"] + 4 * (q == 0), L["nv"], cup=r.uniform(0.06, 0.14), fold=0.16,
                            curl=r.uniform(-0.2, 0.4), twist=r.uniform(-0.2, 0.2), seed=seed)
        V = V + np.array([0.06, 0, 0])            # a short leaf stalk gap [p]
        return gk.proto_obj(f"bil_{seed}", coll, [(V, F, 0, at)], [_mats()["leaf"]])
    return make


def leaf_k_proto(seed, q, key):
    def make(coll):
        ob = leaf_proto(seed, q)(coll)
        ob.data.materials[0] = _mats()[key]
        return ob
    return make


def berry_proto(seed, q):
    """a 6-8 mm blue-black berry on a 6 mm hanging stalk, stalk end at the origin, hanging along +X [p]"""
    def make(coll):
        r = random.Random(seed)
        rad = r.uniform(0.0033, 0.004)
        segs = 8 if q == 0 else 5
        c = np.array([0.006 + rad, 0, 0])
        P = [c + np.array([rad * math.cos(t), 0, 0]) for t in np.linspace(math.pi, 0, segs)]
        R = [rad * math.sin(t) + 0.0003 for t in np.linspace(math.pi, 0, segs)]
        V, F = kc.tube(P, R, segs + 2)
        st = gk.tube_part([[0, 0, 0], [0.003, 0, 0.0005], [0.0065, 0, 0]], np.array([0.0004, 0.0004, 0.0003]), 3, 1)
        return gk.proto_obj(f"berry_{seed}", coll, [(V, F, 0, {}), st], [_mats()["berry"], _mats()["stem"]])
    return make


def zigzag(p0, d0, L, n, rk, amp):
    """g2: a bilberry stem: straight internodes with a sharp change of direction at every node, alternating side to
    side in one plane (the zig-zag), with a slight upward bias [p]"""
    d0 = kc.nrm(d0)
    side = kc.perp(d0)
    P = [np.asarray(p0, float)]
    step = L / n
    for i in range(n):
        sg = 1 if i % 2 == 0 else -1
        d = kc.nrm(d0 + side * sg * amp * rk.uniform(0.7, 1.3) + np.array([0, 0, 0.04]))
        P.append(P[-1] + d * step * rk.uniform(0.85, 1.15))
    return np.array(P)


def materials(barks):
    return {"stem": _mats()["stem"]}


def protos(q):
    return {"leaf": kc.source(f"src_bil_q{q}", [leaf_proto(200 + i, q) for i in range(5)]),
            "leaf_b": kc.source(f"src_bilb_q{q}", [leaf_k_proto(210 + i, q, "leaf_b") for i in range(5)]),
            "leaf_r": kc.source(f"src_bilr_q{q}", [leaf_k_proto(220 + i, q, "leaf_r") for i in range(5)]),
            "berry": kc.source(f"src_bilberry_q{q}", [berry_proto(240 + i, q) for i in range(3)])}


def build(cname, var, lod):
    v = VARIANTS[var]
    q = LOD[lod]
    rng = random.Random(v["seed"] * 13 + lod)
    rk = random.Random(v["seed"])                 # same skeleton at every LOD
    T = kc.Tree(cname, lod)
    T.tv = rk.random()
    twigs = []
    for s in range(rk.randint(*v["stems"])):
        a = rk.uniform(0, 6.28)
        rr = v["R"] * 0.5 * math.sqrt(rk.random())
        base = np.array([rr * math.cos(a), rr * math.sin(a), -0.03])
        H = rk.uniform(*v["H"])
        rr = v["R"] * math.sqrt(rk.random())          # g2: wider base, outer stems lower + leaning: rounded top [p]
        base = np.array([rr * math.cos(a), rr * math.sin(a), -0.03])
        e = rr / v["R"]
        H = H * (1.0 - 0.35 * e * e)
        lean = math.radians(8 + 32 * e + rk.uniform(-5, 5))
        d0 = np.array([math.cos(a) * math.sin(lean), math.sin(a) * math.sin(lean), math.cos(lean)])
        P = zigzag(base, d0, H, 9, rk, 0.32)                                  # g2: zig-zag at every node
        T.add_tube("stem", P, np.geomspace(0.0036, 0.0018, len(P)), q["sides"])
        twigs.append(P)
        for j in range(rk.randint(7, 10)):   # side branches 30-45 deg, alternate, from low on the stem [p]
            k = rk.randint(1, len(P) - 2)
            ab = a + (j % 2 * 2 - 1) * rk.uniform(0.6, 2.4)
            t = kc.nrm(P[k + 1] - P[k])
            side = np.array([math.cos(ab), math.sin(ab), 0.0])
            ang = math.radians(rk.uniform(45, 65))      # g2: sharp angles [p]
            db = kc.nrm(t * math.cos(ang) + side * math.sin(ang))
            Lb = H * rk.uniform(0.3, 0.5) * (1.2 - k / len(P) * 0.6)
            Pb = zigzag(P[k], db, Lb, 5, rk, 0.35)
            T.add_tube("stem", Pb, np.geomspace(0.0024, 0.0013, len(Pb)), q["sides"])
            twigs.append(Pb)
            if q["twigs"]:
                for _ in range(rk.randint(1, 2)):
                    kk = rk.randint(1, len(Pb) - 2)
                    tb = kc.nrm(Pb[kk + 1] - Pb[kk])
                    dt = kc.nrm(tb * 0.8 + kc.perp(tb) * rk.choice((-1, 1)) * 0.6 + np.array([0, 0, 0.15]))
                    Pt = zigzag(Pb[kk], dt, Lb * rk.uniform(0.35, 0.55), 3, rk, 0.35)
                    T.add_tube("stem", Pt, np.geomspace(0.0014, 0.0009, len(Pt)), 4)
                    twigs.append(Pt)
    nb = 0
    for P in twigs:
        S = kc.arc(P)
        n = int(S[-1] / rk.uniform(0.013, 0.017))     # g2: bigger leaves, spaced so the stems show [p]
        for k in range(n):
            s = S[-1] * (0.15 + 0.85 * (k + 0.5) / max(n, 1))
            if rng.random() > v["leaf"] * q["k"]:
                continue
            p, t, _ = kc.at(P, np.full(len(P), 0.001), s, S)
            side = kc.rot_about(kc.perp(t), t, k * math.pi + rk.uniform(-0.35, 0.35))   # g2: alternate, 2 ranks [p]
            d = kc.nrm(side * 0.85 + t * 0.55 + np.array([0, 0, rng.uniform(-0.05, 0.15)]))
            x = rng.random()
            key = "leaf_r" if x < v["red"] else ("leaf_b" if x < v["red"] + 0.15 else "leaf")
            tip = s / S[-1] > 0.75
            T.leaf(key, p, d, rng.uniform(0.019, 0.028) * (0.8 if tip else 1.0) * (1.0 if lod == 0 else 1.15),
                   rng.randrange(5), (0.55 + 0.45 * rng.random()) if tip else 0.6 * rng.random(),
                   roll=rng.uniform(-0.4, 0.4))   # shade -> colour list: tips draw the yellow-green end [p]
            if nb < v["berries"] and lod < 2 and rng.random() < 0.12 and p[2] > 0.05:   # under the leaves [p]
                hd = kc.nrm(side * 0.25 + np.array([0, 0, -1.0]))
                T.leaf("berry", p, hd, 1.0, rng.randrange(3), 0.2)
                nb += 1
    return T


# g1: connected low mats: plants packed closer than their spread inside noise patches with soft edges [p]
PREVIEW = gk.preview(["A", "A", "B", "C"], close_at=(-0.5, -1.5), near=(300, 0.22), mid=(300, 0.3), far=(300, 0.6),
                     close_d=1.0, close_h=0.6, extra_close=10, close_min=0.2, s=(0.8, 1.15),
                     mask=gk.patch_mask(9, 1.8, 0.5))   # g2: big continuous mats [p]
