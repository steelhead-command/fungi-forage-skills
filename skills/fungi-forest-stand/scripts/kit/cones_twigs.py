"""Kit asset: cones, fallen twigs and needle litter of the Nordic floor, as in Luke's 30 Oct photos (luke_1030_floor_45_01
/ 02, ground_closeup_02: long brown Norway spruce cones lying in the moss, bare grey twigs, rust-brown needle duff).
Norway spruce cone: long, cylindrical, of thin overlapping scales with a rounded, slightly ragged free edge. Scots pine
cone: small, ovoid-conical, of woody scales with a diamond-shaped end and a dark central knob, opened when fallen.
Drawn here [p all]: spruce cones 10-15 cm, pine cones 3.5-5.5 cm, twigs 12-38 cm, spruce needles 1-1.6 cm, pine
needle pairs 4-6 cm, a thin duff patch under each group.
Variants: A spruce litter (cones + needled twig + needle duff), B pine litter (open cones + needle pairs), C twig pile
(bare and needled twigs, mixed needles). LOD 0 hero, 1 mid (fewer scales / needles), 2 far (coarse cones, 15 %
needles).
g2 (31 Oct, judge 6: dark square dirt patch under every cone, cones as even dark specks, pine needles with spruce
cones, thin uniform twigs): the dense dark needle disc is gone (needles now sparse, paler and spread wide with no
edge); cones paler (#8A5A35 tan-brown mix, few dark), 2-5 per group clustered as under one crown, open and
squirrel-chewed cores in every spruce group with loose scales; spruce groups carry only short 1-2 cm spruce needles
(pine needles only with the pine cones of B, which the spruce preview leaves out); thicker forked dead twigs with
brown-grey bark and fallen spruce sprigs with green needles.
Variants: A spruce cone group + sprig, B pine cones + pine needles (pine stands), C twigs + chewed cones."""
import math
import random

import numpy as np

import ground_kit as gk
import kit_common as kc

VARIANTS = {   # g1: cones scattered singly [p]
    "A": dict(seed=6, spruce=(3, 5), pine=(0, 0), twigs=(1, 2), needled=1.0, sn=260, pn=0, R=0.45, eaten=1, thick=0.2),
    "B": dict(seed=16, spruce=(0, 0), pine=(2, 4), twigs=(0, 1), needled=0.0, sn=0, pn=300, R=0.4, eaten=0, thick=0.0),
    "C": dict(seed=26, spruce=(2, 3), pine=(0, 0), twigs=(1, 3), needled=0.5, sn=200, pn=0, R=0.5, eaten=2, thick=0.35),
}
LOD = {0: dict(ks=1.0, kn=1.0, nu=7, sides=5), 1: dict(ks=0.55, kn=0.45, nu=4, sides=4), 2: dict(ks=0.3, kn=0.06, nu=3, sides=3)}
MATS = {}


def _mats():
    if not MATS:
        ck = dict(rand_attr="cv", rough=0.78, spec=0.25, trans=0.0, ao=0.05, ao_k=0.6, bump=0.0006, bump_scale=300.0)
        MATS["cone_s"] = gk.leaf_mat("cone_spruce", ["#8A5A35", "#94663E", "#7E5232", "#A07448", "#8A5A35", "#6E4E34",
                                                     "#5E4A3A"],
                                     vein="#4A2C1A", vein_k=0.0, edge="#B08A60", edge_k=0.25, edge_noise=0.5,
                                     mottle=0.3, mottle_hex="#3A2C22", mottle_scale=140.0, **ck)
        MATS["cone_p"] = gk.leaf_mat("cone_pine", ["#7A6248", "#6A5640", "#5E5246", "#4A3E34"], vein="#3A2C22",
                                     vein_k=0.0, mottle=0.3, mottle_hex="#3E3026", mottle_scale=160.0, **ck)
        MATS["umbo"] = gk.plain("cone_umbo", "#3A2C22", "#4E3E30", rough=0.7)
        MATS["core"] = gk.plain("cone_core", "#6E4E34", "#8A6A48", rough=0.85)
        MATS["twig"] = gk.leaf_mat("twig_grey", ["#4E453C", "#5C5248", "#5A4A3C", "#625A50", "#6A5646"], vein="#4E453C",
                                   vein_k=0.0, trans=0.0, rough=0.85, spec=0.2, mottle=0.75, mottle_hex="#A8B29A",
                                   mottle_scale=55.0, ao=0.04, bump=0.0005, bump_scale=200.0)
        MATS["duff"] = gk.leaf_mat("needle_duff", ["#5A3A22", "#6E4A2A", "#7A5432", "#4E3420"], vein="#5A3A22",
                                   vein_k=0.0, trans=0.0, rough=0.9, spec=0.15, mottle=0.4, mottle_hex="#2E2016",
                                   bump=0.002)
        MATS["needle_s"] = gk.leaf_mat("needle_spruce", ["#8A6A4A", "#9A7A56", "#7E5E42", "#A68660", "#8E7458"],
                                       vein="#5A3A20", vein_k=0.0, trans=0.0, rough=0.65, spec=0.3, mottle=0.0, ao=0.0,
                                       inst_rand=True)   # g2: paler, no occlusion (no dark patch) [p]
        MATS["needle_g"] = gk.leaf_mat("needle_green", ["#3F6B3A", "#4E7A43", "#5A8048", "#6A7A40", "#7A6A3A"],
                                       vein="#3F6B3A", vein_k=0.0, trans=0.15, rough=0.6, spec=0.3, mottle=0.0,
                                       ao=0.02, inst_rand=True)   # g2: a fresh fallen spruce sprig, some browning [p]
        MATS["bark"] = gk.leaf_mat("twig_bark", ["#5E5448", "#6A5E50", "#544A40", "#4A4038"], vein="#5A4636",
                                   vein_k=0.0, trans=0.0, rough=0.9, spec=0.15, mottle=0.6, mottle_hex="#8E9A84",
                                   mottle_scale=40.0, ao=0.04, bump=0.0012, bump_scale=120.0)   # thick dead twig [p]
        MATS["needle_p"] = gk.leaf_mat("needle_pine", ["#8A6A48", "#96764E", "#7A5E40", "#A0825A", "#6E5640"],
                                       vein="#5A3A20", vein_k=0.0, trans=0.0, rough=0.6, spec=0.3, mottle=0.0, ao=0.03)
    return MATS


def spruce_scale_w(u):
    return 0.42 * min(1.0, u / 0.55) ** 0.7 if u < 0.62 else 0.42 * math.sqrt(max(0.0, 1 - ((u - 0.62) / 0.38) ** 2)) + 0.01


def spruce_cone(T, rng, c, yaw, q, eaten=False):
    """g1: one Norway spruce cone lying on the ground, 0.7-1.3x, random roll, sunk ~20 %, colour per cone (cv);
    eaten: a squirrel-stripped core with only the tip scales left and loose scales around it [p]"""
    sc = rng.uniform(0.7, 1.3)
    L = 0.125 * sc
    rmax = L * rng.uniform(0.13, 0.16) * (0.3 if eaten else 1.0)
    cv = rng.random()
    ax = np.array([math.cos(yaw), math.sin(yaw), rng.uniform(-0.04, 0.04)])
    up = np.array([0, 0, 1.0])
    side = kc.nrm(np.cross(up, ax))
    up = np.cross(ax, side)
    rs = rmax / (0.3 if eaten else 1.0)
    base = np.array(c) - ax * L * 0.5 + np.array([0, 0, rs * 0.62 if not eaten else rmax * 0.7])
    T.add_tube("core", [base - ax * 0.012, base, base + ax * L * 0.45, base + ax * L * 0.9],
               [0.0025, rmax * 0.5, rmax * 0.55, rmax * 0.2] if not eaten else [0.002, rmax * 0.8, rmax * 0.7, rmax * 0.5], 8, cv=cv)
    N = int(115 * q["ks"])
    w = gk.teeth(spruce_scale_w, 7, 0.12, sharp=0.6) if q["nu"] > 4 else spruce_scale_w
    V0, F0, at = gk.blade(w, q["nu"] + 2 * (q["nu"] > 4), 5, cup=0.35, wave=0.12 if q["nu"] > 4 else 0.0,
                          seed=rng.randrange(99))
    roll0 = rng.uniform(0, 6.283)
    for k in range(N):
        x = (k + 0.5) / N
        if eaten and x < 0.82:
            continue
        ang = k * 2.39996 + roll0
        rp = rs * math.sin(math.pi * min(0.999, 0.08 + 0.9 * x) ** 0.85) ** 0.7
        rad = side * math.cos(ang) + up * math.sin(ang)
        p = base + ax * L * x + rad * rp * 0.45
        d = kc.nrm(rad * (0.42 + rng.uniform(-0.05, 0.08)) + ax * 0.9)
        sl = (rp * 1.1 + 0.006) * rng.uniform(0.9, 1.08)
        Mx = np.array(kc.frame(p, d, roll=0.0))
        z = kc.nrm(rad - d * np.dot(rad, d))
        Mx[:3, 2] = z
        Mx[:3, 1] = np.cross(z, d)
        T.add_mesh("cone_s", kc.xform(V0 * sl * np.array([1, 1.15, 1]), Mx), F0, vein=at["vein"], u=at["u"], cv=cv)
    if eaten:   # loose stripped scales on the ground around it [p]
        for k in range(int(40 * q["ks"]) + 4):
            a, rr = rng.uniform(0, 6.28), rng.uniform(0.02, 0.16)
            p = np.array(c) + np.array([rr * math.cos(a), rr * math.sin(a), 0.002])
            d = np.array([math.cos(a + rng.uniform(-2, 2)), math.sin(a + rng.uniform(-2, 2)), 0.0])
            Mx = np.array(kc.frame(p, d, roll=rng.choice((0.0, math.pi))))
            T.add_mesh("cone_s", kc.xform(V0 * 0.018 * rng.uniform(0.8, 1.2), Mx), F0, vein=at["vein"], u=at["u"],
                       cv=rng.uniform(0.0, 0.5))


def pine_cone(T, rng, c, yaw, q):
    L = 0.045 * rng.uniform(0.7, 1.3)
    rmax = L * rng.uniform(0.32, 0.4)
    cv = rng.random()
    ax = kc.nrm([math.cos(yaw), math.sin(yaw), rng.uniform(-0.1, 0.15)])
    up = np.array([0, 0, 1.0])
    side = kc.nrm(np.cross(up, ax))
    up2 = np.cross(ax, side)
    base = np.array(c) - ax * L * 0.45 + up * (rmax * 0.7)
    T.add_tube("core", [base - ax * 0.008, base, base + ax * L * 0.85], [0.002, 0.004, 0.002], q["sides"])
    roll0 = rng.uniform(0, 6.283)
    N = int(70 * q["ks"])
    for k in range(N):
        x = (k + 0.5) / N
        ang = k * 2.39996 + roll0
        rp = rmax * math.sin(math.pi * min(0.999, 0.1 + 0.85 * x) ** 1.1) ** 0.8
        rad = side * math.cos(ang) + up2 * math.sin(ang)
        p0 = base + ax * L * x * 0.9 + rad * 0.003
        d = kc.nrm(rad * (0.75 + 0.2 * rng.random()) + ax * 0.55)          # opened: scales stand out [p]
        ls = rp * 1.1 + 0.003
        p1 = p0 + d * ls
        w = 0.0035 + 0.004 * math.sin(math.pi * x)
        T.add_tube("cone_p", [p0, p0 + d * ls * 0.6, p1], np.array([w * 0.5, w, w * 0.8]), 4, cv=cv)       # rhombic end [p]
        if q["ks"] == 1.0:
            T.add_tube("umbo", [p1 - d * 0.001, p1 + d * 0.0012], [0.0014, 0.0006], 4)


def twig(T, rng, c, yaw, q, needled, thick=False):
    """g1: a bent, forking, tapering dead twig lying on the moss, grey with lichen flecks [p]"""
    L = rng.uniform(0.25, 0.45) if thick else rng.uniform(0.12, 0.38)
    d0 = np.array([math.cos(yaw), math.sin(yaw), 0.0])
    p0 = np.array(c) - d0 * L * 0.5 + np.array([0, 0, 0.003])
    P = kc.grow(p0, d0, L, 9, rng, lambda u: 0.0, wobble=0.13, kink=0.45)
    P[:, 2] = np.clip(P[:, 2], 0.002, 0.025)
    r0 = rng.uniform(0.005, 0.008) if thick else rng.uniform(0.0035, 0.006)
    P[:, 2] = np.clip(P[:, 2], r0 * 0.6, r0 * 0.6 + 0.012)   # lies on the moss [p]
    wk = "bark" if thick else "twig"
    T.add_tube(wk, P, np.geomspace(r0, r0 * 0.35, len(P)), q["sides"] + (3 if thick else 0))
    branches = [P]
    for k in range(rng.randint(2, 5)):
        i = rng.randint(1, len(P) - 2)
        t = kc.nrm(P[i + 1] - P[i])
        db = kc.nrm(t * 0.7 + np.cross([0, 0, 1.0], t) * rng.choice((-1, 1)) * 0.6)
        Pb = kc.grow(P[i], db, L * rng.uniform(0.15, 0.4) * (1 - i / len(P) * 0.5), 5, rng, lambda u: 0.0, wobble=0.14, kink=0.4)
        Pb[:, 2] = np.clip(Pb[:, 2], 0.002, 0.03)
        rb = r0 * (0.6 - 0.3 * i / len(P))
        T.add_tube(wk, Pb, np.geomspace(rb, rb * 0.3, len(Pb)), 5 if thick else 3)
        branches.append(Pb)
        if rng.random() < 0.5:
            j = rng.randint(1, len(Pb) - 2)
            tb = kc.nrm(Pb[j + 1] - Pb[j])
            Pc = kc.grow(Pb[j], kc.nrm(tb + np.cross([0, 0, 1.0], tb) * rng.choice((-1, 1)) * 0.7), L * 0.12, 3, rng,
                         lambda u: 0.0, wobble=0.12)
            Pc[:, 2] = np.clip(Pc[:, 2], 0.002, 0.03)
            T.add_tube("twig", Pc, np.geomspace(rb * 0.5, rb * 0.2, len(Pc)), 3)
    if needled:
        for Pb in branches:
            S = kc.arc(Pb)
            n = int(S[-1] / 0.0028 * max(q["kn"], 0.25))
            for k in range(n):
                p, t, _ = kc.at(Pb, np.full(len(Pb), 0.002), S[-1] * rng.random(), S)
                dn = kc.nrm(t * 0.5 + kc.rot_about(kc.perp(t), t, rng.uniform(0, 6.28)))
                T.leaf("needle_g", p, dn, rng.uniform(0.012, 0.019), rng.randrange(3), rng.random())


def needle_proto(seed, q, key, pair):
    def make(coll):
        r = random.Random(seed)
        parts = []
        for j in range(2 if pair else 1):
            a = (j - 0.5) * r.uniform(0.15, 0.35) if pair else 0.0
            d = np.array([math.cos(a), math.sin(a), 0.0])
            P = np.array([d * t + np.array([0, 0, 0.04 * t * (1 - t) * r.uniform(-1, 1)]) for t in np.linspace(0, 1, 4)])
            rr = 0.012 if pair else 0.045
            parts.append(gk.tube_part(P, np.full(4, rr) * np.array([1.0, 1.0, 0.9, 0.4]), 4 if q == 0 else 3, 0))
        return gk.proto_obj(f"{key}_{seed}", coll, parts, [_mats()[key]])
    return make


def duff(T, rng, R, q):
    na, nr = (28, 5) if q["nu"] > 4 else (14, 3)
    lob = [(rng.uniform(0, 6.28), rng.uniform(0.1, 0.3)) for _ in range(4)]
    V = []
    for i in range(nr + 1):
        for j in range(na):
            th = 2 * math.pi * j / na
            rr = R * i / nr * (1 + sum(a * math.cos(2 * th - p) for p, a in lob) * 0.5)
            V.append((rr * math.cos(th), rr * math.sin(th), 0.006 * (1 - (i / nr) ** 2) - 0.003))
    F = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr) for j in range(na)]
    T.add_mesh("duff", np.array(V), np.array(F), vein=0.5)


def materials(barks):
    m = _mats()
    return {k: m[k] for k in ("cone_s", "cone_p", "umbo", "core", "twig", "duff", "bark")}


def protos(q):
    return {"needle_s": kc.source(f"src_ns_q{q}", [needle_proto(500 + i, q, "needle_s", False) for i in range(3)]),
            "needle_p": kc.source(f"src_np_q{q}", [needle_proto(520 + i, q, "needle_p", True) for i in range(3)]),
            "needle_g": kc.source(f"src_ng_q{q}", [needle_proto(540 + i, q, "needle_g", False) for i in range(3)])}


def build(cname, var, lod):
    v = VARIANTS[var]
    q = LOD[lod]
    rk = random.Random(v["seed"])
    T = kc.Tree(cname, lod)
    T.tv = rk.random()
    R = v["R"]
    # r1: no duff disc (read as a brown pancake); the needles alone make the litter [p]
    spots = []

    def spot(rmax, dmin=0.07):   # g2: clustered as under one crown, never stacked [p]
        for _ in range(40):
            a, rr = rk.uniform(0, 6.28), rmax * math.sqrt(rk.random())
            p = (rr * math.cos(a), rr * math.sin(a), 0.0)
            if all(math.hypot(p[0] - x, p[1] - y) > dmin for x, y, _ in spots):
                break
        spots.append(p)
        return p
    for _ in range(rk.randint(*v["spruce"])):
        spruce_cone(T, rk, spot(R * 0.6), rk.uniform(0, 6.28), q)
    for _ in range(v["eaten"]):
        spruce_cone(T, rk, spot(R * 0.5), rk.uniform(0, 6.28), q, eaten=True)
    for _ in range(rk.randint(*v["pine"])):
        pine_cone(T, rk, spot(R * 0.6, 0.15), rk.uniform(0, 6.28), q)
    for _ in range(rk.randint(*v["twigs"])):
        a, rr = rk.uniform(0, 6.28), R * 0.4 * math.sqrt(rk.random())
        thick = rk.random() < v["thick"]
        twig(T, rk, (rr * math.cos(a), rr * math.sin(a), 0.0), rk.uniform(0, 6.28), q,
             (rk.random() < v["needled"]) and not thick, thick=thick)
    if v["needled"] >= 1.0:   # g2: one fallen spruce sprig with green needles per spruce group [p]
        a = rk.uniform(0, 6.28)
        twig(T, rk, (0.2 * R * math.cos(a), 0.2 * R * math.sin(a), 0.0), rk.uniform(0, 6.28), q, True)
    for key, n in (("needle_s", v["sn"]), ("needle_p", v["pn"])):
        if not n:
            continue
        for x, y in gk.disc_points(rk, max(1, int(n * max(q["kn"], 0.2))), R * 1.4, 0.0):   # g2: sparse, wide [p]
            a = rk.uniform(0, 6.28)
            d = (math.cos(a), math.sin(a), rk.uniform(-0.08, 0.08))
            ln = rk.uniform(0.010, 0.019) if key == "needle_s" else rk.uniform(0.04, 0.06)
            T.leaf(key, (x, y, rk.uniform(0.001, 0.004)), d, ln, rk.randrange(3), rk.random())
    return T


# g2: a spruce stand: A / C only, groups clustered under imaginary crowns (noise mask ~30 %) [p]
PREVIEW = gk.preview(["A", "A", "C"], close_at=(-0.45, -1.9), near=(40, 0.55), mid=(50, 0.8), far=(60, 1.4),
                     close_d=0.6, close_h=0.34, extra_close=3, close_min=0.4, mask=gk.patch_mask(21, 1.5, 0.32))
