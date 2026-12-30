"""Kit asset: ferns as in Luke's 30 Oct spruce-moss photos (luke_1030_floor_45_02 / 03, ground_closeup_02): lady fern
(Athyrium filix-femina) shuttlecock crowns of arching, twice-cut fronds tapering at both ends, green and turning
yellow-tan in late October; and bracken (Pteridium aquilinum), one stalk per frond rising from the ground with a
broad triangular blade, three times cut, held near level. Drawn here [p all]: lady fern fronds 0.45-0.8 m, 6-10 per
crown, 18-26 pinna pairs, lobed pinnules; bracken stalks 0.35-0.6 m, blades 0.4-0.6 m, 8-11 pinna pairs.
Variants: A lady fern green, B lady fern autumn (yellow-tan, fronds slumped), C bracken (2-3 fronds, green going
yellow-brown at the edges). LOD 0 hero, 1 mid (every 2nd pinnule, bigger), 2 far (every 3rd).
g1 (31 Oct, judge 3: palm / tree-fern form, smeared pinnae, muddy colour): every frond now rises from the crown at
ground level (no bare stalk), 55-75 deg at the base arching out with drooping tips; 14-20 pinna pairs with gaps and
clearly cut pinnules, pinnae shortening to the tip; fresh green #6FA046 with straw-yellow fronds mixed in (10-20 %
of fronds, more in B); old brown stipe stubs in the crown; translucency + crown occlusion; the preview clusters the
ferns by a log and a stump. Bracken (C) replaced by a male-fern-like (Dryopteris) crown: darker, more upright, blunter
pinnules.
g2 (31 Oct, judge 6: far ferns read as grass tufts, bare log / stump, one mid green, no lace): fronds 50-80 cm,
wider (pinnae 0.22x the frond) and flatter, arching outward from a steep base into a shuttlecock; mid / far LODs
draw each pinna as one lobed, lightly divided blade (a flat lacy frond, not spiky pinnule sticks); hero pinnules on a
finer grid with deeper lobes, see-through (trans 0.5, backlit glow); per-frond colour +-10 % (instancer attribute),
straw-yellow and brown autumn fronds mixed in; the log and stump dressing is gone from the preview.
Variants now: A lady fern green (12 % straw fronds), B lady fern turning (45 % straw), C Dryopteris (8 % straw).
"""
import math
import random

import numpy as np

import ground_kit as gk
import kit_common as kc

VARIANTS = {
    "A": dict(seed=3, kind="lady", n=(10, 13), L=(0.6, 0.8), pal="pin_g", yel=0.15, slump=0.0, el=(36, 50)),
    "B": dict(seed=9, kind="lady", n=(9, 11), L=(0.5, 0.75), pal="pin_g", yel=0.5, slump=0.3, el=(30, 46)),
    "C": dict(seed=21, kind="dryo", n=(8, 11), L=(0.55, 0.8), pal="pin_d", yel=0.12, slump=0.0, el=(42, 56)),
}
LOD = {0: dict(nu=14, nv=7, every=1, sides=4), 1: dict(nu=6, nv=3, every=2, sides=3), 2: dict(nu=4, nv=3, every=3, sides=3)}
MATS = {}


def _mats():
    if not MATS:
        MATS["rachis"] = gk.plain("fern_rachis", "#7A9A44", "#8EA852", rough=0.55, sss=0.2)
        MATS["stipe"] = gk.plain("fern_stipe", "#4A3424", "#6E5A3A", rough=0.7)
        MATS["pin_g"] = gk.leaf_mat("fern_g", ["#6FA046", "#66983E", "#78A84E", "#5E9038", "#82AE52"], vein="#9CC266",
                                    vein_k=0.3, trans=0.5, back=0.3, rough=0.5, spec=0.3, mottle=0.06,
                                    mottle_hex="#4E7A30", sss=0.2, hue=0.03, val=0.1, ao=0.15, ao_k=0.65,
                                    inst_rand=True)
        MATS["pin_y"] = gk.leaf_mat("fern_y", ["#C8B460", "#D2BE6E", "#B8A452", "#C4B068", "#A8A050"], vein="#DCCC86",
                                    vein_k=0.25, edge="#8A6A38", edge_k=0.35, edge_noise=0.4, trans=0.5, back=0.3,
                                    rough=0.6, spec=0.25, mottle=0.15, mottle_hex="#9A7E40", sss=0.15, ao=0.15,
                                    ao_k=0.6, inst_rand=True, val=0.1)
        MATS["pin_b"] = gk.leaf_mat("fern_b", ["#9A6E3E", "#8A5E34", "#A87C48", "#7A5432"], vein="#B08A58",
                                    vein_k=0.2, edge="#5A3A22", edge_k=0.5, edge_noise=0.5, trans=0.35, rough=0.7,
                                    spec=0.2, mottle=0.25, mottle_hex="#5E4028", ao=0.15, ao_k=0.6, inst_rand=True,
                                    val=0.1, holes=0.25)   # g2: browning dead fronds [p]
        MATS["pin_d"] = gk.leaf_mat("fern_d", ["#5E9440", "#689C46", "#58883A", "#72A44C"], vein="#8EB860",
                                    vein_k=0.3, trans=0.45, back=0.3, rough=0.45, spec=0.35, mottle=0.06,
                                    mottle_hex="#46702C", sss=0.2, hue=0.03, val=0.1, ao=0.15, ao_k=0.65,
                                    inst_rand=True)
        MATS["log"] = gk.plain("fern_log_bark", "#4E4236", "#6E6254", rough=0.85, dent=0.012, depth=0.002)
        MATS["wood"] = gk.plain("fern_stump_top", "#7A6A54", "#5A4A3A", rough=0.8, dent=0.01, depth=0.001)
    return MATS


def pinnule_w(u):
    return 0.30 * (1.0 - u ** 2.2) ** 0.6 * (0.75 + 0.25 * math.sin(math.pi * min(u * 1.6, 1.0))) + 0.01


def seg_w(u):
    return 0.2 * (1.0 - u ** 4) ** 0.5 + 0.01


def pinna_w(u):
    """g2: a whole pinna (far LODs): narrow lance tapering to a fine tip [p]"""
    return 0.13 * (1.0 - u ** 1.6) ** 0.8 * (0.7 + 0.3 * math.sin(math.pi * min(u * 2.0, 1.0))) + 0.006


def pinna_proto(seed, q, pal, kind):
    """g2: one lightly divided pinna as a single lobed blade (LOD 1 / 2): flat lacy outline at distance [p]"""
    def make(coll):
        r = random.Random(seed)
        nl = 11 if kind == "lady" else 13
        w = gk.teeth(pinna_w, nl, 0.5 if kind == "lady" else 0.32, sharp=0.5)
        V, F, at = gk.blade(w, 4 * nl if q == 1 else 2 * nl, 5 if q == 1 else 3, cup=0.06, fold=0.03,
                            curl=r.uniform(0.2, 0.6), seed=seed)
        return gk.proto_obj(f"pinna_{pal}_{seed}", coll, [(V, F, 0, at)], [_mats()[pal]])
    return make


def pin_proto(seed, q, pal, kind):
    def make(coll):
        r = random.Random(seed)
        L = LOD[q]
        if kind == "lady":
            w = gk.teeth(pinnule_w, 5, 0.38, sharp=0.5) if q == 0 else pinnule_w
        elif kind == "dryo":
            w = gk.teeth(pinnule_w, 7, 0.14, sharp=0.5) if q == 0 else pinnule_w
        else:
            w = seg_w
        V, F, at = gk.blade(w, L["nu"], L["nv"], cup=0.1, fold=0.05, curl=r.uniform(0.2, 0.8),
                            roll=0.25 if kind != "lady" else 0.0, seed=seed)
        return gk.proto_obj(f"pin_{pal}_{seed}", coll, [(V, F, 0, at)], [_mats()[pal]])
    return make


def materials(barks):
    m = _mats()
    return {"rachis": m["rachis"], "stipe": m["stipe"]}


PALS = ("pin_g", "pin_y", "pin_d", "pin_b")


def protos(q):
    out = {pal: kc.source(f"src_{pal}_q{q}", [pin_proto(300 + i + 10 * k, q, pal, "dryo" if pal == "pin_d" else "lady")
                                               for i in range(4)]) for k, pal in enumerate(PALS)}
    if q > 0:
        out.update({pal + "_p": kc.source(f"src_{pal}p_q{q}", [pinna_proto(360 + i + 10 * k, q, pal,
                                                                           "dryo" if pal == "pin_d" else "lady")
                                                              for i in range(4)]) for k, pal in enumerate(PALS)})
    return out


def frond_plane(t, heading):
    side = kc.nrm(np.cross([0, 0, 1.0], t)) if abs(t[2]) < 0.97 else kc.nrm([-math.sin(heading), math.cos(heading), 0])
    return side


def lady_frond(T, rng, base, heading, Lf, pal, q, slump, el=(55, 72), dryo=False, fs=0.5):
    """g1: a frond from the crown at ground level: steep at the base, arching out, tip drooping; pinnae from 8 % of
    its length, spaced with gaps, pinnules clearly cut [p]"""
    el = math.radians(rng.uniform(*el) - 25 * slump)
    d0 = np.array([math.cos(heading) * math.cos(el), math.sin(heading) * math.cos(el), math.sin(el)])
    P = kc.grow(base, d0, Lf, 14, rng, lambda u: -(0.36 + 0.2 * slump) * u ** 1.1 * (0.85 if dryo else 1.0),
                wobble=0.02)   # g2: arches outward more (shuttlecock) [p]
    P[:, 2] = np.maximum(P[:, 2], base[2] + 0.01)
    S = kc.arc(P)
    T.add_tube("stipe", P[:2], np.linspace(0.0035, 0.003, 2), q["sides"])
    T.add_tube("rachis", P[1:], np.geomspace(0.003, 0.0007, len(P) - 1), q["sides"])
    npair = rng.randint(14, 20) if not dryo else rng.randint(16, 22)
    s0 = 0.08 * S[-1]
    for i in range(npair):
        u = (i + 0.5) / npair
        s = s0 + (S[-1] - s0) * u
        p, t, _ = kc.at(P, np.full(len(P), 0.002), s, S)
        side = frond_plane(t, heading)
        pl_ = (0.26 if not dryo else 0.23) * Lf * (math.sin(math.pi * min(1.0, (u + 0.1) ** 0.7)) ** 1.0) * (1 - 0.55 * u) + 0.006
        for sg in (1, -1):
            pp = p + t * (0.006 * sg)                       # sub-opposite
            dp = kc.nrm(side * sg * 0.9 + t * 0.32 + np.array([0, 0, -0.08 - 0.25 * slump]))
            if q["every"] > 1:   # g2: far LODs: the pinna as one lobed blade [p]
                T.leaf(pal + "_p", pp, kc.nrm(dp + np.array([0, 0, -0.06])), pl_ * 1.05, rng.randrange(4), fs,
                       roll=-sg * 0.15)
                continue
            Pp = kc.grow(pp, dp, pl_, 4, rng, lambda uu: -0.12, wobble=0.03)
            if q["every"] == 1:
                T.add_tube("rachis", Pp, np.geomspace(0.001, 0.0004, len(Pp)), 3)
            Sp = kc.arc(Pp)
            step = 0.0105
            nn = max(2, int(Sp[-1] / step))
            for k in range(0, nn, q["every"]):
                uu = (k + 0.5) / nn
                pk, tk, _ = kc.at(Pp, np.full(len(Pp), 0.001), Sp[-1] * uu, Sp)
                sk = kc.nrm(np.cross(tk, np.cross(side, t)))
                for sg2 in (1, -1):
                    dk = kc.nrm(tk * 0.5 + sk * sg2 * 0.85)
                    ln = (0.17 * pl_ * (1 - 0.6 * uu) + 0.0035) * (1.0 + 0.4 * (q["every"] - 1))
                    T.leaf(pal, pk, dk, ln, rng.randrange(4), fs, roll=rng.uniform(-0.3, 0.3))


def bracken_frond(T, rng, base, heading, Lb, pal, q):
    hs = rng.uniform(0.22, 0.42)   # r1: shorter stalk, part hidden in the moss
    Ps = kc.grow(base, [0.05 * math.cos(heading), 0.05 * math.sin(heading), 1.0], hs, 6, rng, lambda u: 0.0, wobble=0.02)
    T.add_tube("stipe", Ps, np.linspace(0.0045, 0.0032, len(Ps)), q["sides"])
    d0 = np.array([math.cos(heading) * 0.85, math.sin(heading) * 0.85, 0.28])   # r3: blade near level
    P = kc.grow(Ps[-1], d0, Lb, 10, rng, lambda u: -0.09 * u, wobble=0.03)   # r1: blade tilts, arches over
    T.add_tube("rachis", P, np.geomspace(0.003, 0.0008, len(P)), q["sides"])
    S = kc.arc(P)
    npair = rng.randint(8, 11)
    for i in range(npair):
        u = (i + 0.3) / npair
        p, t, _ = kc.at(P, np.full(len(P), 0.002), S[-1] * u, S)
        side = frond_plane(t, heading)
        pl_ = Lb * 0.55 * (1 - u) ** 1.1 + 0.02                         # triangular blade [p]
        for sg in (1, -1):
            dp = kc.nrm(side * sg * 0.85 + t * 0.45 + np.array([0, 0, rng.uniform(-0.3, -0.1)]))
            Pp = kc.grow(p, dp, pl_, 5, rng, lambda uu: -0.12, wobble=0.04)   # r1: pinnae droop and arch
            T.add_tube("rachis", Pp, np.geomspace(0.0016, 0.0005, len(Pp)), 3)
            Sp = kc.arc(Pp)
            nn = max(2, int(Sp[-1] / 0.018))
            for k in range(nn):
                uu = (k + 0.5) / nn
                pk, tk, _ = kc.at(Pp, np.full(len(Pp), 0.001), Sp[-1] * uu, Sp)
                sk = kc.nrm(np.cross(tk, np.cross(side, t)))
                pln = (pl_ * 0.28 * (1 - 0.7 * uu) + 0.01)
                for sg2 in (1, -1):
                    dq = kc.nrm(tk * 0.5 + sk * sg2 * 0.85)
                    if q["every"] == 1:
                        T.add_tube("rachis", [pk, pk + dq * pln], [0.0006, 0.0003], 3)
                    ns = max(2, int(pln / 0.008))
                    for j in range(0, ns, q["every"]):
                        uj = (j + 0.5) / ns
                        pj = pk + dq * pln * uj
                        sj = kc.nrm(np.cross(dq, np.cross(side, t)))
                        for sg3 in (1, -1):
                            ln = (0.016 * (1 - 0.5 * uj) + 0.005)   # r2: segments overlap (no chevron gaps) * (1.0 + 0.4 * (q["every"] - 1))
                            T.leaf(pal, pj, kc.nrm(dq * 0.75 + sj * sg3 * 0.65), ln, rng.randrange(4), 0.2,
                                   roll=rng.uniform(-0.2, 0.2))


def build(cname, var, lod):
    v = VARIANTS[var]
    q = LOD[lod]
    rng = random.Random(v["seed"] * 31)
    T = kc.Tree(cname, lod)
    T.tv = rng.random()
    n = rng.randint(*v["n"])
    a0 = rng.uniform(0, 6.28)
    for i in range(n):
        h = a0 + i * 2 * math.pi / n + rng.uniform(-0.3, 0.3)
        base = np.array([0.05 * math.cos(h), 0.05 * math.sin(h), -0.01])
        x = rng.random()
        yel = x < v["yel"]
        pal = ("pin_b" if x < v["yel"] * 0.3 else "pin_y") if yel else v["pal"]
        lady_frond(T, rng, base, h, rng.uniform(*v["L"]) * (0.85 if yel else 1.0), pal, q,
                   (v["slump"] + (0.5 if yel else 0.0)) * rng.uniform(0.5, 1.2), v["el"], v["kind"] == "dryo",
                   fs=rng.random())
    for i in range(rng.randint(5, 9)):   # old brown stipe stubs in the crown [p]
        h = rng.uniform(0, 6.28)
        b = np.array([0.025 * math.cos(h), 0.025 * math.sin(h), -0.01])
        d = kc.nrm([math.cos(h) * 0.5, math.sin(h) * 0.5, 1.0])
        T.add_tube("stipe", [b, b + d * rng.uniform(0.03, 0.07)], [0.003, 0.0018], 4)
    return T


def _log_dress(coll, height):   # g2: off (bare clay log / stump pulled the score down) [p]
    """g1: a fallen spruce log and a stump for the ferns to cluster by [p]"""
    m = _mats()

    def z(x, y):
        return float(height(np.array([x]), np.array([y]))[0])
    a, b = np.array([0.35, -0.15]), np.array([3.1, 0.5])
    P = [np.array([*(a + (b - a) * t), z(*(a + (b - a) * t)) + 0.11]) for t in np.linspace(0, 1, 9)]
    Rl = np.full(9, 0.17) * np.linspace(1.0, 0.8, 9)
    V, F = kc.tube(P, Rl, 14)
    caps = []
    for e, rr, sgn in ((P[0], Rl[0], -1), (P[-1], Rl[-1], 1)):   # closed sawn ends [p]
        ax = kc.nrm(P[-1] - P[0])
        u1 = kc.nrm(np.cross(ax, [0, 0, 1.0]))
        u2 = np.cross(ax, u1)
        tt = np.linspace(0, 6.283, 15)[:-1]
        Vc = np.array([e + (u1 * math.cos(t) + u2 * math.sin(t)) * r0 for r0 in (0.01, rr * 1.01) for t in tt])
        Fc = np.array([(i, 14 + i, 14 + (i + 1) % 14, (i + 1) % 14) for i in range(14)])
        caps.append((Vc, Fc, 1, {}))
    sx, sy = -1.75, 0.9
    zs = z(sx, sy)
    Vs, Fs = kc.tube([[sx, sy, zs - 0.1], [sx, sy, zs + 0.2], [sx, sy, zs + 0.34]], [0.3, 0.24, 0.23], 16)
    ts = np.linspace(0, 6.283, 17)[:-1]
    Vt = np.array([(sx + rr * math.cos(t), sy + rr * math.sin(t), zs + 0.343) for rr in (0.02, 0.23) for t in ts])
    Ft = np.array([(i, 16 + i, 16 + (i + 1) % 16, (i + 1) % 16) for i in range(16)])
    gk.proto_obj("fern_log", coll, [(V, F, 0, {}), (Vs, Fs, 0, {}), (Vt, Ft, 1, {})] + caps, [m["log"], m["wood"]])


def _rows():
    """ferns clustered by the log and the stump (and a few small groups), LOD 0 near, 1 / 2 behind [p]"""
    r = random.Random(77)
    hero = [("A", -0.6, -0.95, 0.4, 1.0), ("B", -0.05, -0.55, 2.0, 0.9), ("C", 0.9, -0.35, 1.1, 1.0),
            ("A", 1.7, 0.05, 3.0, 1.05), ("A", 2.5, -0.15, 4.1, 0.9), ("C", 1.3, 0.75, 5.0, 0.95),
            ("A", -1.95, 0.45, 0.8, 1.0), ("B", -1.4, 1.35, 2.6, 0.9), ("A", -2.3, 1.25, 1.7, 1.05),
            ("C", -2.7, -1.5, 3.3, 0.9), ("A", -2.35, -1.95, 0.2, 0.85), ("A", 2.6, -1.9, 1.4, 1.0)]
    back = []
    for _ in range(16):
        cx, cy = r.uniform(-11, 11), r.uniform(2.5, 20)
        lod = 1 if cy < 7 else 2
        for k in range(r.randint(2, 4)):
            back.append((r.choice("AAABC"), lod, cx + r.uniform(-0.7, 0.7), cy + r.uniform(-0.5, 0.5),
                         r.uniform(0, 6.28), r.uniform(0.85, 1.1)))
    return hero, back


PREVIEW = gk.preview(list(VARIANTS), close_at=(-0.6, -1.0), near=(1, 0.9), mid=(1, 1.4), far=(1, 2.6),
                     close_d=1.45, close_h=0.95, extra_close=0, close_min=0.9, s=(0.85, 1.1))
PREVIEW["hero"], PREVIEW["back"] = _rows()
