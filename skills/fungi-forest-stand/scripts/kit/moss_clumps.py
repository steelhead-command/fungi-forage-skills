"""Kit asset: feather-moss clumps as in Luke's 30 Oct photos (luke_1030_ground_closeup_01, floor_45_01 / 02): stair-step
moss (Hylocomium splendens) - each year's feathery, twice-cut frond rising from the middle of last year's, golden to
yellow-green on red-brown stems - and red-stemmed feather moss (Pleurozium schreberi) - red stems with short blunt,
worm-like green branches set in one plane - in cushions and low mats over the duff. Drawn here [p all]: Hylocomium
tiers 3-5 cm, 2-3 tiers; Pleurozium shoots 5-9 cm; cushions 0.15-0.3 m across, 5-10 cm high.
Variants: A Hylocomium cushion, B Pleurozium low mat, C mixed small hummock. LOD 0 hero, 1 mid (45 % fronds),
2 far (18 % fronds over the dome).
g1 (31 Oct, judge 3: hard round discs / domes, mini-fern cards, dull olive, too tall): no dome or base mesh any more;
each variant is a large, noise-shaped, wavy LOW carpet (0.45-0.6 m across, 2-4.5 cm high) whose shoot density fades
out over its outer ~15 cm into the photo moss floor, so it has no outline; shoots are fine, small (2.5-4 cm),
twice / thrice pinnate (toothed pinnae 3-6 mm), lying near flat and overlapping in tiers; yellow-green to lime
(#9DBB3E-#C3D45A) over a dark green under-layer (hollows), red-brown Hylocomium stems; soft sheen, wet highlights
(coat) and occlusion between strands.
Variants: A Hylocomium carpet, B Pleurozium carpet, C mixed. LOD 1: 45 % shoots, 2: 18 %.
g2 (31 Oct, judge 5: flat lime stains at game distance, flat comb fronds, uniform yellow, hard edges): raised soft
cushions 0.35-0.55 m across and 4-8 cm tall, the top rounded ((1 - e^2)^0.6 with noise) and easing down into the
floor; three layers of shoots (bright top, olive mid, dark base #4A6224-#5C7A2E) so the cushion has body and shadow
at its foot; every shoot tilted 30-60 deg up from the ground (outer ones leaning out), Hylocomium in 3 stair-step
tiers, overlapping in clusters; pinna bases darker olive, tips brighter; the edge broken by noise with single
shoots scattered out around it.
Variants: A Hylocomium cushion, B Pleurozium cushion (lower, wider), C mixed small cushion."""

import math
import random

import numpy as np

import ground_kit as gk
import kit_common as kc

VARIANTS = {
    "A": dict(seed=4, R=0.26, H=0.055, mix=0.15, step=0.0075),    # g2 [p]
    "B": dict(seed=14, R=0.3, H=0.04, mix=0.9, step=0.0075),
    "C": dict(seed=24, R=0.2, H=0.05, mix=0.5, step=0.0075),
}
LOD = {0: dict(k=1.0, nu=5, sides=3), 1: dict(k=0.45, nu=4, sides=3), 2: dict(k=0.18, nu=3, sides=3)}
MATS = {}


def _mats():
    if not MATS:
        kw = dict(trans=0.15, back=0.2, rough=0.45, spec=0.4, coat=0.2, sss=0.12, ao=0.04, ao_k=0.4, hue=0.02, val=0.1,
                  inst_rand=True, base_dark=("#5C7A2E", 0.55))
        MATS["hylo"] = gk.leaf_mat("moss_hylo", ["#B4CC50", "#C3D85A", "#A8C24A", "#CEE066", "#9CB644", "#D2E06A"],
                                   vein="#8A6A2C", vein_k=0.3, mottle=0.15, mottle_hex="#6E8A2E", **kw)
        MATS["mid"] = gk.leaf_mat("moss_mid", ["#7E9A38", "#8AA640", "#748E34", "#93AC46"], vein="#6A5428",
                                  vein_k=0.3, mottle=0.2, mottle_hex="#4A6424", **kw)
        MATS["dark"] = gk.leaf_mat("moss_dark", ["#4A6224", "#5C7A2E", "#52702A", "#44601E"], vein="#5A3A22",
                                   vein_k=0.3, mottle=0.25, mottle_hex="#2C3E16", **dict(kw, base_dark=None, back=0.0))
        MATS["red"] = gk.plain("moss_redstem", "#7A3E24", "#8E5230", rough=0.45)
        MATS["pleuro"] = gk.leaf_mat("moss_pleuro", ["#B0CA50", "#BCD456", "#C8DC60", "#A4C04A"], vein="#9AB43E",
                                     vein_k=0.0, mottle=0.15, mottle_hex="#7A9432", **kw)
    return MATS


def feather_w(u):
    return 0.16 * (1.0 - u) ** 0.7 + 0.01


def shoot_proto(seed, q, kind):
    """one small feathery shoot along +X lying near flat: a stem with toothed (= finely pinnate) pinnae both sides,
    shortening to the tip; hylo: 2 overlapping tiers on a red-brown stem; pleuro: one tier, blunter pinnae;
    dark: the shaded under-layer [p]"""
    def make(coll):
        r = random.Random(seed)
        L = LOD[q]
        parts = []
        w = gk.teeth(feather_w, 6, 0.6, sharp=0.4) if (q == 0 and kind != "pleuro") else feather_w
        Vb, Fb, at = gk.blade(w, L["nu"], 3, cup=0.08, curl=0.6, seed=seed)
        mi = 0
        p0 = np.zeros(3)
        d = np.array([1.0, 0, 0.12])
        for tier in range(2 if kind == "hylo" else 1):   # g2: stair-step tiers [p]
            Lt = r.uniform(0.022, 0.036) * (1.0 - 0.15 * tier)
            P = kc.grow(p0, d, Lt, 4, r, lambda u: -0.16 * u, wobble=0.05)   # g2: tips nod over [p]
            parts.append(gk.tube_part(P, np.geomspace(0.0004, 0.0002, len(P)), L["sides"], 1))
            S = kc.arc(P)
            n = 14 if q == 0 else 6
            for k in range(n):
                u = (k + 0.5) / n
                p, t, _ = kc.at(P, np.full(len(P), 0.0004), S[-1] * u, S)
                side = kc.nrm(np.cross([0, 0, 1.0], t))
                for sg in (1, -1):
                    dd = kc.nrm(side * sg * 0.75 + t * 0.65)
                    ln = (0.0065 if kind != "pleuro" else 0.0048) * (1 - 0.6 * u) + 0.0016   # g2b: feathery [p]
                    M = kc.frame(p, dd, roll=sg * 0.2)
                    parts.append((kc.xform(Vb * ln, M), Fb, mi, at))
            p0 = P[len(P) // 2] + np.array([0, 0, 0.003])          # next year's shoot from the middle [p]
            d = kc.nrm(t + np.array([0, r.uniform(-0.5, 0.5), 0.3]))
        stem = "red" if (kind not in ("dark", "mid") and q == 0) else kind   # far LODs: no red stems (brown blobs)
        return gk.proto_obj(f"{kind}_{seed}", coll, parts, [_mats()[kind], _mats()[stem]])
    return make


def materials(barks):
    return {}


def protos(q):
    return {k: kc.source(f"src_{k}_q{q}", [shoot_proto(400 + i + 20 * j, q, k) for i in range(5)])
            for j, k in enumerate(("hylo", "pleuro", "dark", "mid"))}


def build(cname, var, lod):
    v = VARIANTS[var]
    q = LOD[lod]
    rk = random.Random(v["seed"])
    rng = random.Random(v["seed"] * 3 + lod)
    T = kc.Tree(cname, lod)
    T.tv = rk.random()
    R, H = v["R"], v["H"]
    nz = kc.fl.Noise2(v["seed"])
    nz2 = kc.fl.Noise2(v["seed"] + 5)

    def edge(x, y):   # 0 inside .. 1 at the wavy outline (noise-shaped) [p]
        th = math.atan2(y, x)
        rad = R * (0.75 + 0.3 * float(nz(np.array([math.cos(th) * 1.6]), np.array([math.sin(th) * 1.6]))[0])
                   + 0.12 * float(nz2(np.array([x / 0.06 + 9]), np.array([y / 0.06]))[0]))
        return math.hypot(x, y) / rad

    def hz(x, y):     # g2: a rounded cushion, (1 - e^2)^0.6 with a little noise, easing into the floor [p]
        e = edge(x, y)
        return H * max(0.0, 1.0 - e * e) ** 0.6 * (0.8 + 0.2 * float(nz2(np.array([x / 0.07]), np.array([y / 0.07]))[0]))

    def shoot(key, x, y, z, tilt, out):
        yaw = (out + rng.gauss(0, 0.9)) if out is not None else rng.uniform(0, 6.28)
        t = math.radians(tilt)
        d = (math.cos(yaw) * math.cos(t), math.sin(yaw) * math.cos(t), math.sin(t))
        sc = rng.uniform(0.45, 0.7) * (1.0 if lod == 0 else 1.25)   # g2b: short shoots: a cushion, not grass [p]
        T.leaf(key, (x, y, z), d, sc, rng.randrange(5), rng.random())
    # three layers: bright top shoots, an olive middle, a dark base (body + shadow at the foot) [p]
    for layer, zk, stepk in (("top", 1.0, 1.0), ("mid", 0.55, 1.3), ("dark", 0.15, 1.6)):
        step = v["step"] * stepk / math.sqrt(q["k"])
        xs = np.arange(-R * 1.6, R * 1.6, step)
        for x in xs:
            for y in xs:
                x1, y1 = x + rng.uniform(-0.5, 0.5) * step, y + rng.uniform(-0.5, 0.5) * step
                e = edge(x1, y1)
                if e > 1.0:
                    # g2: single shoots strewn around the cushion [p]
                    if layer == "top" and e < 1.6 and rng.random() < 0.1 * (1.6 - e):
                        shoot("pleuro" if rng.random() < v["mix"] else "hylo", x1, y1, -0.004, rng.uniform(10, 35), None)
                    continue
                if rng.random() > min(1.0, (1.0 - e) / 0.35):   # density eases out at the noisy edge
                    continue
                z = hz(x1, y1)
                if layer != "top" and z < 0.012:
                    continue
                key = layer if layer != "top" else ("pleuro" if rng.random() < v["mix"] else "hylo")
                shoot(key, x1, y1, z * zk - 0.01, rng.uniform(20, 42), math.atan2(y1, x1) if e > 0.5 else None)
    return T


PREVIEW = gk.preview(["A", "A", "B", "C", "C"], close_at=(-0.5, -1.9), near=(70, 0.42), mid=(90, 0.6), far=(110, 1.1),
                     close_d=0.6, close_h=0.36, extra_close=3, close_min=0.4, s=(0.75, 1.25),
                     mask=gk.patch_mask(17, 1.6, 0.45))   # g2: cushions in clusters [p]
