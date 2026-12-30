"""Kit asset: silver birch (Betula pendula). species.py tell (Content/trees.json): narrow crown, white bark, black and
rugged at the base with dark fissures. Drawn here [p all].
r1 (blind judge pass 7, 5/10: "crown built like a conifer"): no whorls: limbs one at a time up the stem with 0.3-1.0 m
gaps and random turns; the leader fades / splits into 2-3 thin leads in the upper third (oval to narrow-conical
crown); main limbs 30-50 deg up, arching out; only the fine end twigs hang straight down as long weeping strands
(curtains 0.5-1.5 m) of small triangular toothed leaves (3-5 cm), ~2x leaves on the outer shell, yellow-green
#7FA04A-#A3B85A with backlight translucency; bark with black lenticel dashes, peeling patches, a dark fissured base
0.5-2 m (per tree / copy, kit_common.birch_bark_kit) and black chevron / diamond scars under branches (geometry);
slight kinks, varied girth, a twin stem from the base (B); clear trunk 40-50 % of the height.
Variants: A tall single stem, B 3-stem clump from one base (r2), C slim leaning, sparser. LOD 0 hero, 1 mid, 2 far.
r2 (blind judge pass 7 again 6/10: "fuzzy willow / palm-frond streaks, lollipop crown"): strands fewer and grouped in
curtains with sky gaps between, on visible dark grey-brown twigs; leaves 2-3x larger (7-10 cm drawn) and fewer per
strand; ovoid crown widest at mid-crown, plus a few short lower side branches below the crown; fresher yellow-green
with tree-to-tree shift; denser lenticels, black base 1-3.5 m with a jagged noise edge; trunk sweep [p all]."""
import math
import random

import numpy as np

import kit_common as kc

VARIANTS = {
    "A": dict(seed=51, H=18.0, r0=0.21, cb=0.44, limb_L=5.0, stems=1, lean=(1, 3), dens=1.0, kinks=3),
    "B": dict(seed=63, H=16.5, r0=0.14, cb=0.42, limb_L=4.2, stems=3, lean=(5, 9), dens=0.8, kinks=2),
    "C": dict(seed=77, H=15.0, r0=0.13, cb=0.46, limb_L=3.8, stems=1, lean=(4, 7), dens=0.8, kinks=4),
}
LOD = {0: dict(tsegs=18, lsides=6, k=1.0, step=0.095), 1: dict(tsegs=10, lsides=5, k=1.3, step=0.15),
       2: dict(tsegs=6, lsides=4, k=2.0, step=0.26)}   # r2: strand step 0.048 -> 0.11 (curtains, not haze)
MATS = {}


def tri_leaf(rng, teeth=6):
    """a small triangular-ovate (deltoid) birch blade along +x from the stalk end, double-toothed edge, slight cup;
    a fan of triangles around a centre point [p]"""
    out = []
    n = teeth * 2
    for side in (1, -1):
        for k in range(n + 1):
            x = k / n
            w = 0.62 * (x / 0.28) ** 0.7 if x < 0.28 else 0.62 * ((1 - x) / 0.72) ** 1.15
            w *= 0.5 * (1.0 + (0.12 if k % 2 else -0.05))        # teeth
            out.append((x if side > 0 else 1 - x, side * w))
    pts = np.array(out[: n + 1] + out[n + 2: -1])
    c = np.array([[0.38, 0.0]])
    P2 = np.concatenate([c, pts])
    V = np.zeros((len(P2), 3))
    V[:, 0], V[:, 1] = P2[:, 0], P2[:, 1]
    V[:, 2] = 0.12 * (V[:, 1] / 0.31) ** 2 * 0.31 - 0.06 * V[:, 0] ** 2
    m = len(pts)
    # quads (Acc wants 4-index faces): pairs of fan triangles share the centre [p]
    F = [(0, 1 + i, 1 + (i + 1) % m, 1 + (i + 2) % m) for i in range(0, m, 2)]
    return V, np.array(F)


def whip_proto(seed, quality):
    """r1: a long hanging twig (+X, pointing down once placed) 0.6-1.3 m, thin and a little wavy, with 36-44 small
    triangular toothed leaves 3-5 cm on short stalks, blades hanging off it; quality 1 fewer, 2 a few bigger [p]."""
    def make(coll):
        r = random.Random(seed)
        A = kc.Acc()
        L = r.uniform(0.6, 1.3)
        pts = [np.array([L * u, 0.04 * math.sin(u * 4 + seed), 0.05 * u * u]) for u in np.linspace(0, 1, 7)]
        V, F = kc.tube(pts, np.linspace(0.0045, 0.0016, 7), 4 if quality == 0 else 3)   # r2: visible twig
        A.add(V, F, 1, tip=np.zeros(len(V)))
        lf, lfF = tri_leaf(r)
        n = int({0: 17, 1: 11, 2: 6}[quality] * L / 0.95)       # r2: fewer, 2-3x bigger leaves
        sz = {0: (0.07, 0.10), 1: (0.08, 0.11), 2: (0.11, 0.14)}[quality]
        P = np.array(pts)
        S = kc.arc(P)
        for k in range(n):
            s = S[-1] * (0.04 + 0.96 * (k + r.random() * 0.6) / n)
            p, t, _ = kc.at(P, np.zeros(len(P)), s, S)
            a = k * 2.6 + r.uniform(-0.5, 0.5)
            side = kc.rot_about(kc.perp(t), t, a)
            d = kc.nrm(t * 0.7 + side * 0.7)
            M = kc.frame(p + side * 0.005, tuple(d), roll=r.uniform(-1.0, 1.0))
            Vl = kc.xform(lf * r.uniform(*sz), M)
            A.add(Vl, lfF, 0, tip=np.full(len(Vl), r.uniform(0.0, 1.0)))
        return A.build(f"birch_whip_{seed}_{quality}", coll, [MATS["leaf"], MATS["twig"]])
    return make


def materials(barks, gaps=None):
    MATS.update(
        leaf=kc.foliage_mat("birch_leaf", "#7AA436", "#B0C64E", tip="#C4D266", trans=0.6, rough=0.5, sss=0.18, gaps=gaps,
                            spec=0.25, shade_k=0.5, inner="#2E3E14", tv_col="#9AB83A", tv_k=0.4),
        twig=kc.wood_mat("birch_twig", "#2E2622", "#4A3C32", rough=0.7),
        bark=barks["birch"],
        limb=kc.wood_mat("birch_limb", "#9A948C", "#C4BEB4", rough=0.75),
        branch=kc.wood_mat("birch_branch", "#4A3A30", "#6A5444", rough=0.7),
        scar=kc.wood_mat("birch_scar", "#1A1715", "#2C2622", rough=0.9),
    )
    return MATS


def protos(quality):
    return kc.source(f"src_birch_whip_q{quality}", [whip_proto(200 + i, quality) for i in range(4)])


def scar(T, axis, rad, z, a, rng, size=1.0):
    """black chevron / diamond scar on the trunk surface under a branch (or a shed one): two arms sloping down and
    out from the branch base, a ribbon 2-4 cm tall, curved on the bark [p]"""
    w = rng.uniform(0.08, 0.16) * size
    h = rng.uniform(0.05, 0.12) * size
    hw = rng.uniform(0.012, 0.022) * size
    for arm in (-1, 1):
        V = []
        for k in range(5):
            u = k / 4
            zz = z - h * u ** 1.3
            r = rad(zz) * 1.06 + 0.002
            th = a + arm * (w * u) / max(r, 0.03)
            c = axis(zz)
            n = np.array([math.cos(th), math.sin(th), 0.0])
            ww = hw * (1.0 - 0.6 * u)
            V += [c + n * r + np.array([0, 0, ww]), c + n * r - np.array([0, 0, ww])]
        V = np.array(V)
        F = np.array([[2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2] for k in range(4)])
        T.add_mesh("scar", V, F)


def stem(T, v, q, rng, rk, x0, y0, z0, r0, H, tid, lod, lean_a=None):
    """one birch stem: trunk to ~68 % H, leader splitting into 2-3 thin leads above; limbs one by one [p]"""
    ztr = H * rng.uniform(0.64, 0.72)
    axis, rad = kc.trunk(T, "bark", x0, y0, z0, r0, ztr, rng, q["tsegs"], tid, lean_deg=v["lean"], flare=0.45,
                         taper=0.62, sweep=0.35, lean_a=lean_a, kinks=v["kinks"])
    if lod < 2:
        kc.roots(T, "bark", x0, y0, z0, r0, rng, tid, n=(3, 5))
    leads = []
    a = rng.uniform(0, 6.28)
    nlead = rng.randint(2, 3)
    for k in range(nlead):
        aa = a + 2 * math.pi * k / nlead + rng.uniform(-0.4, 0.4)
        d0 = np.array([math.cos(aa) * 0.28, math.sin(aa) * 0.28, 1.0])
        P = kc.grow(axis(ztr - 0.1), d0, (H - ztr) * rng.uniform(0.85, 1.1), 8, rng, lambda u: 0.02 - 0.04 * u, wobble=0.06, kink=0.15)
        R = np.geomspace(rad(ztr) * (0.8 if k == 0 else 0.55), 0.012, len(P))
        nv = q["lsides"] + 2
        T.add_mesh("bark", *kc.tube(P, R, nv), tid=tid, hz=np.full(len(P) * nv, 0.8), zl=np.full(len(P) * nv, 12.0))
        leads.append((P, R))
    zcb = H * v["cb"]
    z = zcb + rng.uniform(0, 0.3)
    a = rng.uniform(0, 6.28)
    limbs = []
    while z < H * 0.94:
        u = (z - zcb) / (H - zcb)
        a += rng.uniform(1.3, 3.2)                 # random turn, never level whorls
        if z < ztr:
            c, r = axis(z), rad(z)
        else:
            P_, R_ = leads[rng.randrange(len(leads))]
            c, _, r = kc.at(P_, R_, z - ztr)
        if z < ztr and lod == 0:
            scar(T, axis, rad, z - 0.01, a, rng, 0.6 + r / 0.15 * 0.5)
        L = v["limb_L"] * rng.uniform(0.75, 1.15) * (0.75 + 1.6 * u * (1 - u)) * (1.0 - 0.35 * u)   # r2 ovoid
        elev = math.radians(rng.uniform(30, 50) + 10 * u)
        d0 = np.array([math.cos(a) * math.cos(elev), math.sin(a) * math.cos(elev), math.sin(elev)])
        P = kc.grow(c + d0 * r * 0.6, d0, L, 6, rng, lambda uu: 0.02 - 0.10 * uu, wobble=0.07, kink=0.15)
        rb = max(r * rng.uniform(0.3, 0.42), 0.014)
        R = np.geomspace(rb, rb * 0.22, len(P))
        T.add_tube("limb", P, R, q["lsides"])
        limbs.append((P, R))
        z += rng.uniform(0.3, 0.8) * (H / 18.0) * (1.0 - 0.45 * u) / v["dens"] ** 0.5
    # r2: a few short live side branches below the crown (judge: keep a few lower side branches) [p]
    for k in range(rng.randint(2, 4)):
        zz = rng.uniform(0.3, 0.9) * zcb
        aa = rng.uniform(0, 6.28)
        el = math.radians(rng.uniform(15, 35))
        d0 = np.array([math.cos(aa) * math.cos(el), math.sin(aa) * math.cos(el), math.sin(el)])
        P = kc.grow(axis(zz) + d0 * rad(zz) * 0.6, d0, v["limb_L"] * rng.uniform(0.3, 0.5), 5, rng, lambda uu: -0.08 * uu, wobble=0.08)
        rb = max(rad(zz) * 0.22, 0.01)
        R = np.geomspace(rb, rb * 0.25, len(P))
        T.add_tube("limb", P, R, q["lsides"])
        limbs.append((P, R))
    # shed-branch scars on the clear trunk [p]
    if lod == 0:
        for k in range(rng.randint(8, 14)):
            zz = rng.uniform(1.6, zcb)
            scar(T, axis, rad, zz, rng.uniform(0, 6.28), rng, 0.7 + rad(zz) / 0.15 * 0.5)
    # secondary branches angle out and soften down; the hanging strands only from their outer parts and the limb ends
    cxy = np.array([x0, y0])
    hangers = []
    for P, R in limbs + leads:
        S = kc.arc(P)
        hangers.append((P, R, S, 0.2, 0.35))
        for j in range(max(3, int(S[-1] * rng.uniform(3.6, 4.6)))):
            s = S[-1] * rng.uniform(0.2, 0.95)
            p, t, r = kc.at(P, R, s, S)
            side = kc.perp(t) * rng.choice((-1, 1))
            d0 = kc.nrm(t * 0.6 + side * 0.7 + np.array([0, 0, rng.uniform(0.0, 0.3)]))
            P2 = kc.grow(p, d0, rng.uniform(0.8, 1.7) * (1.0 - 0.4 * s / S[-1]), 4, rng, lambda uu: -0.16 * uu, wobble=0.1)
            R2 = np.geomspace(max(r * 0.5, 0.006), 0.003, len(P2))
            if lod < 2:
                T.add_tube("branch", P2, R2, 4)
            hangers.append((P2, R2, kc.arc(P2), 0.0, 0.12))
    for P, R, S, inner, s0 in hangers:
        n = max(1, int(S[-1] * (1 - s0) / q["step"] * v["dens"]))
        ph = rk.uniform(0, 6.28)
        for k in range(n):
            s = S[-1] * (s0 + (1 - s0) * (k + rk.random()) / n)
            if math.sin(s * 5.5 + ph) < -0.35:            # r2: curtain gaps (sky between shoot curtains)
                continue
            p, t, _ = kc.at(P, R, s, S)
            d = kc.nrm(np.array([t[0] * 0.12 + rk.gauss(0, 0.06), t[1] * 0.12 + rk.gauss(0, 0.06), -1.0]))
            dist = np.hypot(*(p[:2] - cxy))
            shade = float(np.clip(inner + 0.4 * (1 - dist / 3.5) + rk.uniform(-0.15, 0.15), 0, 1))
            T.leaf("whip", p, d, rk.uniform(0.8, 1.25) * q["k"], rk.randrange(4), shade, roll=rk.uniform(0, 6.28))


def build(name, var="A", lod=0, x0=0.0, y0=0.0, z0=0.0, crown_mode="full", z_frame_top=None):
    v = VARIANTS[var]
    q = LOD[lod]
    rng = random.Random(v["seed"])
    rk = random.Random(v["seed"] * 5 + lod)
    T = kc.Tree(name, lod)
    tid = rng.random()
    T.tv = tid
    ns = v["stems"]
    if ns > 1:             # r2: a 2-3 stem clump from one base, leaning apart [p]
        a = rng.uniform(0, 6.28)
        for k, (rr, hh) in enumerate(((v["r0"], v["H"]), (v["r0"] * 0.85, v["H"] * 0.9), (v["r0"] * 0.7, v["H"] * 0.8))[:ns]):
            aa = a + 2 * math.pi * k / ns + rng.uniform(-0.3, 0.3)
            stem(T, v, q, rng, rk, x0 + 0.1 * math.cos(aa), y0 + 0.1 * math.sin(aa), z0, rr, hh, (tid + 0.37 * k) % 1.0, lod, aa)
    else:
        stem(T, v, q, rng, rk, x0, y0, z0, v["r0"], v["H"], tid, lod)
    kc.apply_crown_mode(T, crown_mode, z_frame_top, v["seed"])
    return T


PREVIEW = dict(
    hero=[("A", -6.0, 0.0), ("B", 0.5, 1.0), ("C", 6.5, -0.5)],
    back=[("A", 1, -12, 16), ("B", 1, 10, 19), ("C", 1, -2, 24), ("B", 2, -20, 34), ("A", 2, 5, 38), ("C", 2, 18, 30),
          ("A", 2, -8, 48), ("B", 2, 13, 50), ("C", 2, -27, 46), ("A", 2, 27, 44)]
         + [("ABC"[i % 3], 2, -55 + 7 * i + 3 * ((i * 7) % 3), 58 + 8 * ((i * 5) % 3)) for i in range(17)],
    game=dict(loc=(0.0, -21.0, 1.6), target=(0.0, 0.0, 7.5), lens=24.0, size=(1600, 1200)),
    close=dict(loc=(2.4, -4.2, 1.5), target=(0.5, 1.0, 5.0), lens=20.0, size=(900, 1200)),
    fog=0.004, far=0.012,
)
