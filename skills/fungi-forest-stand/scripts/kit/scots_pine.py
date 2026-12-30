"""Kit asset: mature Scots pine (Pinus sylvestris). species.py tell (Content/trees.json): bare lower trunk under a
crown domed or even flat-topped with age; orange-red flaking bark above, thick grey-brown plates below; needles in
pairs. Drawn here [p all]: a tall bare trunk (pano pine bark from the CC0 floor_45_03 photo: dark plates low, orange
flaking above from a per-tree 3-10 m), dead branch stubs on the bare part, a leader that dissolves into 3-4 ascending
leads (flat top), 12-22 crooked limbs mostly in the top third, side shoots that turn up, and needle tufts (paired
needles on upturned shoots) clustered into irregular pads with sky between them.
Variants: A tall narrow flat top, B broad umbrella, C younger, lop-sided domed crown with an S-bend, D (r1) old wide
flat-topped pine, E (r1) narrow suppressed pine. LOD 0 hero, 1 mid, 2 far.
r1 (blind judge pass 7, 6/10): bark change blended over ~3 m at 40-65 % of the stem per tree; needle clumps 1.5-2x
and gathered into dense shelf pads at the branch tips, umbrella-flattened tops on mature variants, bare branchlet
twigs no longer drawn (the tufts carry their own shoot); blue-grey-green needles with more translucency; lean 2-5 deg,
S-bends, stronger root flare [p all].
r2 (blind judge pass 7 again 6/10: "stone pine / bonsai": wide flat umbrellas of even broccoli tufts): limbs ~30 %
shorter with a random 0.5-1.15 length per limb (ragged, slightly domed outline, no umbrella press except the old D);
no shelf pads; tufts also on short inner shoots along the limbs; 1-2 dead / broken limbs per tree (bare, snapped);
1 in 3 brushes skipped (ragged gaps); lower bark greyer with deeper plates; lighter muted blue-grey-green needles with
more backlight and darker inner needles; lean 2-7 deg, kinks, a forked top on B and E, 2-3x the low stubs; longer
root flare [p all]."""
import math
import random

import numpy as np

import kit_common as kc

VARIANTS = {   # r3 (Luke 31 Oct): straight upright stems (lean <= 2.5 deg, no S-bend / kinks / fork), crown in the
    # upper third (cb 0.66-0.72), denser, flat-topped (flat >= 0.8 presses the top) [p]
    "A": dict(seed=11, H=21.0, r0=0.27, cb=0.68, nlimb=(28, 34), limb_L=(2.4, 3.4), flat=0.9, lop=0.10, lean=(0.3, 1.5), sb=0.0, kinks=0, fork=False),
    "B": dict(seed=23, H=19.0, r0=0.31, cb=0.66, nlimb=(30, 36), limb_L=(2.8, 3.9), flat=1.0, lop=0.15, lean=(0.5, 2.0), sb=0.0, kinks=0, fork=False),
    "C": dict(seed=37, H=16.5, r0=0.22, cb=0.67, nlimb=(24, 30), limb_L=(2.1, 3.0), flat=0.8, lop=0.25, lean=(0.5, 2.5), sb=0.0, kinks=0, fork=False),
    "D": dict(seed=43, H=19.5, r0=0.40, cb=0.68, nlimb=(32, 38), limb_L=(3.4, 4.6), flat=1.0, lop=0.10, lean=(0.3, 1.2), sb=0.0, kinks=0, fork=False),
    "E": dict(seed=59, H=15.0, r0=0.15, cb=0.72, nlimb=(16, 20), limb_L=(1.3, 1.9), flat=0.8, lop=0.20, lean=(0.5, 2.0), sb=0.0, kinks=0, fork=False),
}
LOD = {0: dict(tsegs=18, lsides=6, tuft_k=1.0), 1: dict(tsegs=10, lsides=5, tuft_k=1.3),
       2: dict(tsegs=6, lsides=4, tuft_k=2.1)}


# ------------------------------------------------------------------ foliage prototype: a pine needle tuft
def tuft_proto(seed, quality):
    """An upturned shoot (+X) 14-22 cm with paired needles 4-6.5 cm in a bottlebrush that is fuller near the tip;
    quality 0 full (needle ribbons), 1 half the needles, 2 a few broad needle cards [p]."""
    def make(coll):
        r = random.Random(seed)
        A = kc.Acc()
        L = r.uniform(0.14, 0.22)
        pts = [np.array([L * u, 0, 0.02 * u * u]) for u in np.linspace(0, 1, 5)]
        V, F = kc.tube(pts, np.linspace(0.006, 0.003, 5), 5)
        A.add(V, F, 1, tip=np.zeros(len(V)))
        n = {0: 52, 1: 28, 2: 12}[quality]   # r1: 70 -> 52 (memory headroom with 1.5-2x tufts)
        w = {0: 0.0018, 1: 0.0024, 2: 0.012}[quality]
        for k in range(n):
            u = (k + 0.5) / n
            u = u ** 0.7
            a = k * 2.39996 + r.uniform(-0.3, 0.3)
            base = np.array([L * u, 0, 0.02 * u * u])
            ang = math.radians(r.uniform(35, 62) * (1.0 - 0.35 * u))
            nl = r.uniform(0.04, 0.065) * (0.7 + 0.3 * u)
            for pair in (-0.12, 0.12):
                aa = a + pair
                d = np.array([math.cos(ang), math.sin(ang) * math.cos(aa), math.sin(ang) * math.sin(aa)])
                d = d / np.linalg.norm(d)
                side = np.cross(d, [1, 0, 0])
                side = side / (np.linalg.norm(side) + 1e-9) * w
                p1 = base + d * nl * 0.55 + np.array([0, 0, -0.004])
                p2 = base + d * nl
                Vn = np.array([base - side, base + side, p1 + side * 0.8, p1 - side * 0.8, p2 + side * 0.15, p2 - side * 0.15])
                Fn = np.array([[0, 1, 2, 3], [3, 2, 4, 5]])
                A.add(Vn, Fn, 0, tip=np.array([0.0, 0.0, 0.6, 0.6, 1.0, 1.0]))
        return A.build(f"pine_tuft_{seed}_{quality}", coll, [MATS["needle"], MATS["shoot"]])
    return make


MATS = {}


def materials(barks, gaps=None):
    MATS.update(
        # r2 (judge: too dark, teal-black silhouettes): lighter muted blue-grey green, more backlight, darker inside [p]
        needle=kc.foliage_mat("pine_needle", "#56705F", "#7C9282", tip="#98AC92", trans=0.55, rough=0.55, sss=0.15, gaps=gaps,
                              spec=0.15, shade_k=0.7, inner="#1E2A22", tv_col="#6A7A58", tv_k=0.35),
        shoot=kc.wood_mat("pine_shoot", "#7A5A3A", "#9A7048"),
        bark=barks["pine"],
        limb=kc.wood_mat("pine_limb", "#A0623A", "#C07A48", rough=0.8),
        stub=kc.wood_mat("pine_stub", "#6E665C", "#8C8478", rough=0.9),
    )
    return MATS


def protos(quality):
    return kc.source(f"src_pine_tuft_q{quality}", [tuft_proto(100 + i, quality) for i in range(3)])


# ------------------------------------------------------------------ the tree
def build(name, var="A", lod=0, x0=0.0, y0=0.0, z0=0.0, crown_mode="full", z_frame_top=None):
    v = VARIANTS[var]
    q = LOD[lod]
    rng = random.Random(v["seed"])
    T = kc.Tree(name, lod)
    H, r0 = v["H"], v["r0"]
    tid = rng.random()
    T.tv = tid
    zcb = H * v["cb"]
    ztop_trunk = H * 0.86
    axis, rad = kc.trunk(T, "bark", x0, y0, z0, r0, ztop_trunk, rng, q["tsegs"], tid, lean_deg=v["lean"], flare=0.7,
                         taper=0.72, sweep=0.04, sbend=v["sb"], kinks=v["kinks"])   # r3: no banana sweep [p]
    if lod < 2:   # r2: longer, more root flares where the stem meets the moss
        kc.roots(T, "bark", x0, y0, z0, r0 * 1.25, rng, tid, n=(6, 8))
    zcap = z0 + H * (1.0 - 0.05 * v["flat"])           # umbrella: crown tops pressed flat above this [p]

    def flatten(P):
        if v["flat"] >= 0.8:
            hi = P[:, 2] > zcap
            P[hi, 2] = zcap + (P[hi, 2] - zcap) * (0.45 - 0.15 * min(v["flat"] - 0.8, 1.0))
        return P
    lop_a = rng.uniform(0, 6.28)

    # dead branch stubs on the bare trunk (pine self-prunes; stubs and a few dead limbs below the crown) [p]
    nstub = {0: rng.randint(50, 75), 1: 24, 2: 0}[lod]   # r2: 2-3x stubs
    for k in range(nstub):
        z = rng.uniform(2.2, zcb - 0.4)
        a = rng.uniform(0, 6.28)
        c = axis(z)
        rr = rad(z)
        d = np.array([math.cos(a), math.sin(a), rng.uniform(-0.25, 0.15)])
        L = rng.uniform(0.04, 0.22) if rng.random() < 0.88 else rng.uniform(0.3, 0.7)
        p0 = c + d * rr * 0.8
        pts = [p0, p0 + d * L * 0.5, p0 + d * L + np.array([0, 0, -0.05 * L])]
        rb = rng.uniform(0.018, 0.04) * (1.0 if L < 0.3 else 0.8)
        T.add_tube("stub", pts, np.array([rb, rb * 0.8, rb * 0.45]), 5)

    # the crown: the leader fades out at ~0.86 H into 3-4 ascending leads; limbs crooked, mostly in the top third
    tips = []                       # (point, direction, depth-in-crown 0 outer .. 1 inner, crown-height u)
    leads = []
    for k in range(rng.randint(3, 4)):
        a = rng.uniform(0, 6.28)
        d0 = np.array([math.cos(a) * 0.35, math.sin(a) * 0.35, 1.0])   # r3: leads closer to the axis
        P = flatten(kc.grow(axis(ztop_trunk - 0.2), d0, (H - ztop_trunk + rng.uniform(0.4, 1.4)) * rng.uniform(0.6, 1.15), 6, rng,
                            lambda u: -0.05 * v["flat"] * u, wobble=0.1, kink=0.15))
        R = np.geomspace(rad(ztop_trunk) * 0.75, 0.025, len(P))
        T.add_tube("limb", P, R, q["lsides"])
        leads.append((P, R))
    if v["fork"]:   # r2: a forked stem: a second, bark-clad lead splits off at 70-78 % H [p]
        zf = H * rng.uniform(0.70, 0.78)
        a = rng.uniform(0, 6.28)
        P = kc.grow(axis(zf), np.array([math.cos(a) * 0.45, math.sin(a) * 0.45, 1.0]), (H - zf) * 0.95, 8, rng,
                    lambda u: 0.02, wobble=0.06, kink=0.1)
        R = np.geomspace(rad(zf) * 0.7, 0.03, len(P))
        nv = q["lsides"] + 4
        T.add_mesh("bark", *kc.tube(P, R, nv), tid=tid, hz=np.full(len(P) * nv, 0.95), zl=np.full(len(P) * nv, 15.0))
        leads.append((P, R))
    nl = rng.randint(*v["nlimb"])
    dead_k = set(rng.sample(range(nl // 2), rng.randint(1, 2)))     # r2: 1-2 dead limbs, low in the crown
    limbs = list(leads)
    for k in range(nl):
        u = (k + rng.uniform(0, 0.8)) / nl                 # 0 crown base .. 1 top
        z = zcb + (ztop_trunk - zcb) * u ** 0.8
        a = k * 2.39996 + rng.uniform(-0.5, 0.5)
        if rng.random() < v["lop"]:                        # lop-sided crown: more limbs to one side
            a = lop_a + rng.uniform(-1.0, 1.0)
        # r2: domed, ragged outline: shorter toward the top, each limb 0.5-1.15 x [p]
        # r3: flat-topped: limbs nearly as long up high (widest in the upper middle), flatter angles [p]
        L = rng.uniform(*v["limb_L"]) * (0.8 + 0.3 * math.sin(math.pi * min(1.0, u * 1.2))) * (0.75 if u < 0.08 else 1.0)
        L *= rng.uniform(0.75, 1.1)
        elev = math.radians(rng.uniform(-2, 10) + 14 * u)
        d0 = np.array([math.cos(a) * math.cos(elev), math.sin(a) * math.cos(elev), math.sin(elev)])
        P = flatten(kc.grow(axis(z) + d0 * rad(z) * 0.6, d0, L, 7, rng,
                            lambda uu: 0.03 + 0.08 * uu - 0.06 * (1 - u) - 0.06 * v['flat'] * u * uu, wobble=0.09, kink=0.25))
        rb = max(rad(z) * rng.uniform(0.32, 0.45), 0.03)
        R = np.geomspace(rb, rb * 0.2, len(P))
        if k in dead_k:   # r2: dead / broken limb: grey, snapped short, no needles [p]
            cut = rng.randint(3, 5)
            T.add_tube("stub", P[:cut], R[:cut] * 0.9, q["lsides"])
            continue
        T.add_tube("limb", P, R, q["lsides"])
        limbs.append((P, R))

    # side shoots on the outer 65 % of each limb, turning up, each with 1-3 branchlets; the last 40-60 % of every
    # shoot and branchlet carries a brush of needle tufts pointing out and up (pine foliage sits on the youngest
    # 2-3 years of each shoot, so each branch end reads as a tufted brush, with sky between the brushes) [p]
    rk = random.Random(v["seed"] * 7 + lod)
    cxy = np.array([x0, y0])
    brushes = []                                       # (path, inner)
    for P, R in limbs:
        S = kc.arc(P)
        Ls = S[-1]
        ns = max(3, int(Ls * rng.uniform(3.0, 3.8)))   # r3 denser
        brushes.append((P[-4:], 0.0))
        # r2: short inner shoots on the inner half of the limb, so needles are not only at the tips [p]
        for j in range(max(1, int(Ls * 1.2))):
            p, t, r = kc.at(P, R, Ls * rng.uniform(0.1, 0.45), S)
            d0 = kc.nrm(kc.perp(t) * rng.choice((-1, 1)) + t * 0.4 + np.array([0, 0, rng.uniform(0.2, 0.6)]))
            P2 = kc.grow(p, d0, rng.uniform(0.2, 0.45), 3, rng, lambda uu: 0.12, wobble=0.12)
            brushes.append((P2, 0.55))
        for j in range(ns):
            s = Ls * rng.uniform(0.35, 0.97)
            p, t, r = kc.at(P, R, s, S)
            side = kc.perp(t) * rng.choice((-1, 1))
            d0 = kc.nrm(t * 0.6 + side * 0.75 + np.array([0, 0, rng.uniform(-0.05, 0.3)]))
            L2 = rng.uniform(0.45, 1.1) * (1.0 - 0.3 * s / Ls)   # r2 0.6-1.5 -> 0.45-1.1 (narrower crown)
            P2 = flatten(kc.grow(p, d0, L2, 5, rng, lambda uu: 0.10 + 0.14 * uu, wobble=0.12))
            R2 = np.geomspace(max(r * 0.55, 0.012), 0.007, len(P2))
            if lod < 2:
                T.add_tube("limb", P2, R2, 4)
            brushes.append((P2[2:], 0.15))
            for m in range(rng.randint(1, 3)):
                p3, t3, r3 = kc.at(P2, R2, kc.arc(P2)[-1] * rng.uniform(0.3, 0.75))
                d3 = kc.nrm(t3 * 0.5 + kc.perp(t3) * rng.choice((-1, 1)) * 0.8 + np.array([0, 0, 0.35]))
                P3 = kc.grow(p3, d3, rng.uniform(0.3, 0.65), 3, rng, lambda uu: 0.15, wobble=0.15)
                brushes.append((P3[1:], 0.3))       # r1: no bare branchlet tube; the tufts carry their own shoot

    sp = {0: 0.027, 1: 0.044, 2: 0.088}[lod]   # r3 denser             # tuft spacing along a brush (m); r1 0.055 -> 0.036 (1.5x)
    padn = {0: 5, 1: 3, 2: 1}[lod]                     # r2: 11 -> 3 (no broccoli shelf pads)
    for P, inner in brushes:
        if inner < 0.5 and rk.random() < 0.07:         # r3: 0.2 -> 0.07 (denser crown, still a few gaps)
            continue
        # r1 shelf pad at each brush end: a flattened disc of tufts 0.22-0.4 m across, pointing up and out, so the
        # branch ends read as dense layered shelves instead of separate puffs [p]
        tp, tt = P[-1], kc.nrm(P[-1] - P[-2])
        th = kc.nrm(np.array([tt[0], tt[1], 0.0]) + 1e-6)
        sdh = np.array([-th[1], th[0], 0.0])
        rr = rk.uniform(0.22, 0.4)
        for k in range(padn):
            a_ = rk.uniform(0, 6.28)
            rad_ = rr * math.sqrt(rk.random())
            pp = tp + th * (math.cos(a_) * rad_ * 1.2 - 0.08) + sdh * math.sin(a_) * rad_ + np.array([0, 0, rk.uniform(-0.05, 0.06)])
            dd = kc.nrm(th * 0.5 + sdh * math.sin(a_) * 0.4 + np.array([0, 0, rk.uniform(0.5, 0.9)]))
            dist = np.hypot(*(pp[:2] - cxy))
            shade = float(np.clip(inner * 0.6 + 0.4 * (1 - dist / 4.5) + rk.uniform(-0.12, 0.12), 0, 1))
            T.leaf("tuft", pp, dd, rk.uniform(1.2, 1.7) * q["tuft_k"], rk.randrange(3), shade, roll=rk.uniform(0, 6.28))
        S = kc.arc(P)
        n = max(2, int(S[-1] / sp))
        for k in range(n + 2):
            s = S[-1] * min(1.0, k / n) + rk.uniform(-0.02, 0.02)
            p, t, _ = kc.at(P, np.zeros(len(P)), s, S)
            a = k * 2.39996 + rk.uniform(-0.4, 0.4)
            sd = kc.rot_about(kc.perp(t), t, a)
            dd = kc.nrm(t * 0.55 + sd * 0.55 + np.array([0, 0, rk.uniform(0.25, 0.7)]))
            pp = p + sd * 0.02
            dist = np.hypot(*(pp[:2] - cxy))
            shade = float(np.clip(inner + 0.55 * (1 - dist / 4.5) + 0.25 * (sd[2] < -0.3) + rk.uniform(-0.12, 0.12), 0, 1))
            T.leaf("tuft", pp, dd, rk.uniform(1.15, 1.65) * q["tuft_k"], rk.randrange(3), shade, roll=rk.uniform(0, 6.28))
    kc.apply_crown_mode(T, crown_mode, z_frame_top, v["seed"])
    return T


def stats_line(T):
    return f"{T.name}: tris {T.tris} (wood {T.wood_tris}), tufts {T.n_fol}"


# ------------------------------------------------------------------ preview framing (game distance + closer view) [p]
PREVIEW = dict(
    hero=[("A", -8.5, 0.0), ("B", 0.0, 1.5), ("C", 8.0, -0.5), ("D", -15.5, 5.0), ("E", 14.5, 3.5)],
    back=[("A", 1, -14, 22), ("D", 1, 12, 26), ("E", 1, -3, 30), ("B", 2, -22, 44), ("A", 2, 4, 48), ("C", 2, 20, 40),
          ("A", 2, -9, 60), ("B", 2, 14, 62), ("C", 2, -30, 58), ("A", 2, 30, 55)]
         + [("ABCDE"[i % 5], 2, -60 + 7.5 * i + 3 * ((i * 7) % 3), 66 + 9 * ((i * 5) % 3)) for i in range(17)],
    game=dict(loc=(0.0, -27.0, 1.6), target=(0.0, 0.0, 9.0), lens=24.0, size=(1600, 1200)),
    close=dict(loc=(2.6, -5.0, 1.6), target=(0.0, 1.5, 8.5), lens=20.0, size=(900, 1200)),
    fog=0.004, far=0.012,
)
