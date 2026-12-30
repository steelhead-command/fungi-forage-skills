"""Step 2: one parametric tree per species, from the species.py table (Blender 5.2, numpy meshes into forest_lib.Acc).

Grown from crisp_forest_pano.build_trees (lathe trunks with root flare, lobes and wobble; tiered conifer skirts; dead
twig whorls; root flares into the moss) and kit.py (pine_crown puffs, puff_crown limbs and leaf clusters, cedar spike,
drooping hemlock leader, birch weeping strands, maple multi-stems). Every shape number is a drawing choice [p]; the
sourced tells each shape follows are quoted in species.py.

add_tree(K, sp, x, y, z0, r0, seed, dist, snow=0.0) adds one tree to the kit accumulators K[sp] = {trunk, crown, twig}
(attributes: tid = per-tree shade, hz = height share up the trunk, zm = metres above the ground)."""
import math
import random

import numpy as np

import forest_lib as fl
from species import SPECIES


def kit_accs():
    return {sp: dict(trunk=fl.Acc(), crown=fl.Acc(), twig=fl.Acc()) for sp in SPECIES}


def _trunk(A, p, x0, y0, z0, r0, H, rng, segs, tid):
    bark = p["bark"]
    zs = np.concatenate([np.linspace(-0.35, 1.2, 9), np.linspace(1.6, H, 16)])
    lean = (rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02))
    nb = rng.choice((4, 5, 6))
    ph = rng.uniform(0, 6.28)
    g0, g1 = bark.get("grooves", (0, 1))
    grooves = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.05, 0.12)) for _ in range(rng.randint(g0, max(g0, g1)))]
    gd = bark.get("gdepth", 0.0)
    flare_k = 0.55 + bark.get("buttress", 0.0)

    def warp(X, Y, Z, th, r, z):
        zc = np.maximum(z, 0)
        taper = 1 - 0.55 * zc / H
        flare = 1 + flare_k * np.exp(-zc / 0.42) * (0.55 + 0.45 * np.maximum(0, np.cos(nb * th + ph)) ** 2)  # round 1: softer [p]
        wob = 1 + 0.035 * np.sin(3 * th + ph + z * 0.7) + 0.02 * np.sin(7 * th + z * 2.1)
        g = 0.0
        for a, w in grooves:
            da = (th - a + math.pi) % (2 * math.pi) - math.pi
            g = g + gd * np.exp(-(da / w) ** 2)
        R = r0 * taper * flare * wob * (1 - g)
        return x0 + R * np.cos(th) + lean[0] * zc, y0 + R * np.sin(th) + lean[1] * zc, z0 + Z
    V, F = fl.lathe(np.ones(len(zs)), zs, segs, warp)
    zz = V[:, 2] - z0
    A["trunk"].add(V, F, 0, tid=tid, hz=np.clip(zz / H, 0, 1), zm=np.maximum(zz, 0))
    return lean, ph


def _roots(A, x0, y0, z0, r0, ph, rng, ground_h, tid):
    """ffs round 1 (critic 30 Oct: "thin black spikes that splay out on the surface like spider legs"): shorter, fatter
    swellings that start inside the trunk flare and dive under the ground within their length [p]."""
    nr = rng.randint(4, 6)
    for k in range(nr):
        a = ph + 2 * math.pi * k / nr + rng.uniform(-0.35, 0.35)
        Lr = rng.uniform(0.10, 0.26) * (0.6 + 2.5 * r0)
        u = np.linspace(0, 1, 9)
        px = x0 + math.cos(a) * (r0 * 0.6 + Lr * u)
        py = y0 + math.sin(a) * (r0 * 0.6 + Lr * u)
        rr = r0 * 0.62 * (1 - u) ** 1.5 + 0.006
        pz = ground_h(px, py) - 0.55 * rr - 0.08 * u ** 1.5
        pz[0] = max(pz[0], z0 + 0.08)
        V, F = fl.tube(np.c_[px, py, pz], rr, 7)
        A["trunk"].add(V, F, 0, tid=tid, hz=0.0, zm=0.0)


def _twig_whorls(A, x0, y0, z0, r0, H, zb, lean, rng):
    """Dead twig whorls low down (Luke's Spruce and moss photos: grey spiky lower trunks), from the pano."""
    z = rng.uniform(0.35, 0.7)
    ztop = min(zb - 0.3, 9.5)
    while z < ztop:
        low = z < 2.6
        n = rng.randint(4, 7) if low else rng.randint(2, 4)
        a0 = rng.uniform(0, 6.28)
        rz = r0 * (1 - 0.55 * z / H)
        for k in range(n):
            a = a0 + 2 * math.pi * k / n + rng.uniform(-0.5, 0.5)
            Lt = rng.uniform(0.18, 0.75) * (1.0 if low else 1.25) * rng.choice((1.0, 1.0, 0.55))
            dip = math.radians(rng.uniform(2, 38))
            d = np.array([math.cos(a) * math.cos(dip), math.sin(a) * math.cos(dip), -math.sin(dip)])
            p0 = np.array([x0 + lean[0] * z + rz * 0.85 * math.cos(a), y0 + lean[1] * z + rz * 0.85 * math.sin(a), z0 + z])
            pts = [p0] + [p0 + d * Lt * s / 5 + np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 0.6)]) * 0.04 * Lt
                          + np.array([0, 0, -0.12 * Lt * (s / 5) ** 2]) for s in range(1, 6)]
            rb = (0.0045 + 0.007 * Lt) * (0.85 if low else 1.2) * rng.uniform(0.75, 1.25)
            V, F = fl.tube(pts, np.geomspace(rb, 0.0012, 6), 5)
            A["twig"].add(V, F, 0)
        z += rng.uniform(0.09, 0.17) if low else rng.uniform(0.3, 0.55)


def _spire_crown(A, p, x0, y0, z0, lean, ph, rng, H):
    c = p["crown"]
    zb, zt = rng.uniform(*c["zb"]), rng.uniform(*c["zt"])
    Rb = rng.uniform(*c["Rb"])
    tiers = rng.randint(*c["tiers"])
    zz = np.linspace(zb, zt, 34)
    u = (zz - zb) / (zt - zb)
    saw = (u * tiers) % 1.0
    rr = Rb * (1 - u) ** 0.85 * (0.72 + 0.28 * saw ** 1.8) + 0.05
    zz = zz - c["droop"] * saw ** 2 * (1 - u) * Rb                   # skirts droop (or arch up, cedar) toward the tips
    wob = c["wob"]

    def cwarp(X, Y, Z, th, r, z):
        k = 1 + wob * np.sin(5 * th + ph + z) + 0.6 * wob * np.sin(11 * th + 2 * z)
        return x0 + X * k + lean[0] * z, y0 + Y * k + lean[1] * z, z0 + Z
    V, F = fl.lathe(rr, zz, 16, cwarp)
    A["crown"].add(V, F, 0)
    top = np.array([x0 + lean[0] * zt, y0 + lean[1] * zt, z0 + zt])
    if c.get("leader_droop"):                                       # hemlock: drooping leader
        pts = [top - [0, 0, 0.4], top + [0, 0, 0.5], top + [0.35, 0, 0.9], top + [0.8, 0, 0.7]]
        V, F = fl.tube(pts, [0.09, 0.07, 0.05, 0.02], 6)
        A["crown"].add(V, F, 0)
    if c.get("spike") and rng.random() < 0.6:                       # cedar: dead spike top
        pts = [top - [0, 0, 1.0], top + [0.05, 0, 1.2], top + [0.12, 0, 2.6]]
        V, F = fl.tube(pts, [0.12, 0.07, 0.01], 6)
        A["trunk"].add(V, F, 0, tid=0.9, hz=1.0, zm=zt)
    return zb


def _pine_crown(A, p, x0, y0, z0, rng, H):
    """ffs round 2 (critic 30 Oct: "bright green blobs made of stacked spheres"): each limb ends in a clump of 4-7 small
    needle tufts on short side shoots, flattened on top, with sky between the clumps [p all]."""
    c = p["crown"]
    zb, zt = rng.uniform(*c["zb"]), rng.uniform(*c["zt"])
    n = rng.randint(*c["puffs"])
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-0.3, 0.3)
        rr = rng.uniform(0.35, 1.0) * rng.uniform(*c["Rb"])
        z = rng.uniform(zb + 1.0, zt) - c["flat"] * rr * 0.3
        q = np.array([x0 + rr * math.cos(a), y0 + rr * math.sin(a) * 0.9, z0 + z])
        src = np.array([x0, y0, z0 + z - 0.6 * rr])
        V, F = fl.tube([src, (src + q) / 2 + [0, 0, 0.3], q], [0.12, 0.08, 0.04], 6)
        A["trunk"].add(V, F, 0, tid=0.5, hz=1.0, zm=z)
        out = np.array([math.cos(a), math.sin(a), 0.0])
        for k in range(rng.randint(4, 7)):
            d = out * rng.uniform(0.1, 0.9) + np.array([rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), rng.uniform(-0.15, 0.35)])
            tq = q + d
            V, F = fl.tube([q, (q + tq) / 2 + [0, 0, 0.12], tq], [0.035, 0.025, 0.012], 5)
            A["twig"].add(V, F, 0)
            w = rng.uniform(0.38, 0.7)
            V, F = fl.ellipsoid(10, 6)
            V = V * [w, w * 0.9, w * (1 - c["flat"]) * 0.75] * (1 + 0.25 * fl.Noise2(i * 13 + k)(V[:, 0] * 4, V[:, 1] * 4 + V[:, 2]))[:, None]
            A["crown"].add(V + tq + [0, 0, 0.1], F, 0)


def _broad_crown(A, p, bases, z0, rng, H, season):
    c = p["crown"]
    cz = H * c["cz"]
    rad = c["rad"]
    centre = np.array([bases[0][0], bases[0][1], z0 + cz])
    pts = []
    for i in range(c["puffs"]):
        d = np.array([rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)])
        d /= np.linalg.norm(d) + 1e-9
        rr = 0.42 + 0.58 * rng.random() ** 0.6
        q = centre + d * np.array(rad) * rr * (0.85 if d[2] < 0 else 1.0)
        pts.append((q, c["pr"] * rng.uniform(0.8, 1.2) * (1.0 - 0.25 * (rr - 0.42)), i))
    for j, (q, pr, i) in enumerate(sorted(pts, key=lambda t: -np.linalg.norm(t[0] - centre))[:c["limbs"]]):
        b = bases[j % len(bases)]
        s0 = np.array([b[0], b[1], z0 + cz * rng.uniform(0.45, 0.7)])
        V, F = fl.tube([s0, (s0 + q) / 2 + [0, 0, 0.6], q], [0.12, 0.07, 0.03], 6)
        A["trunk"].add(V, F, 0, tid=0.5, hz=0.9, zm=cz)
        for k in range(c.get("side", 0)):                              # ffs round 2: side branches off each limb [p]
            t = rng.uniform(0.35, 0.85)
            b0 = s0 + (q - s0) * t + np.array([0, 0, 0.6 * 4 * t * (1 - t)])
            b1 = b0 + np.array([rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2), rng.uniform(-0.6, 0.5)])
            V, F = fl.tube([b0, (b0 + b1) / 2 + [0, 0, 0.1], b1], [0.025, 0.014, 0.005], 4)
            A["twig"].add(V, F, 0)
    if season == "winter":
        return
    for q, pr, i in pts:
        V, F = fl.ellipsoid(14, 8)
        nz = fl.Noise2(500 + i)
        V = V * [pr, pr * 0.95, pr * 0.85] * (1 + 0.12 * nz(V[:, 0] * 2, V[:, 1] * 2 + V[:, 2]))[:, None]
        A["crown"].add(V + q, F, 0)
        if c.get("weep") and q[2] < centre[2] + 1.0:                  # birch, ffs round 2: fine drooping twigs [p]
            out = q - centre
            out[2] = 0
            out = out / (np.linalg.norm(out) + 1e-9)
            for k in range(3):
                ln = rng.uniform(0.8, 2.2)
                s0 = q + out * pr * rng.uniform(0.3, 0.8) + np.array([rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), 0])
                pts = [s0 + out * 0.35 * t - np.array([0, 0, ln * t ** 1.6]) for t in np.linspace(0, 1, 6)]
                V2, F2 = fl.tube(pts, np.geomspace(0.012, 0.003, 6), 4)
                A["twig"].add(V2, F2, 0)
                for t in (0.45, 0.7, 0.95):
                    V2, F2 = fl.ellipsoid(6, 4)
                    A["crown"].add(V2 * [0.16, 0.16, 0.24] + pts[0] + out * 0.35 * t - [0, 0, ln * t ** 1.6], F2, 0)


def add_tree(K, sp, x0, y0, z0, r0, seed, dist, ground_h, snow=0.0, season="summer", fine=True):
    """One tree of species `sp` with its foot at (x0, y0, z0) in the view frame; r0 = the game trunk radius (m)."""
    p = SPECIES[sp]
    A = K[sp]
    rng = random.Random(seed)
    H = p["H"] * rng.uniform(0.85, 1.1)
    r = r0 * p["r_k"]
    segs = (24 if dist < 14 else 14) if fine else 8
    tid = rng.random()
    bases = [(x0, y0)]
    if p.get("stems"):
        bases = [(x0 + 0.35 * math.cos(a), y0 + 0.35 * math.sin(a)) for a in
                 [2 * math.pi * i / p["stems"] + rng.uniform(-0.3, 0.3) for i in range(p["stems"])]]
    lean, ph = (0.0, 0.0), 0.0
    for bx, by in bases:
        Ht = H * (p["crown"].get("cz", 0.9) if p["kind"] == "broad" else 1.0)
        lean, ph = _trunk(A, p, bx, by, z0, r / math.sqrt(len(bases)), Ht, rng, segs, tid)
    if p["kind"] == "spire":
        zb = _spire_crown(A, p, x0, y0, z0, lean, ph, rng, H)
        if p.get("twigs") and fine and dist < 34:
            _twig_whorls(A, x0, y0, z0, r, H, zb, lean, rng)
    elif p["kind"] == "pine":
        _pine_crown(A, p, x0, y0, z0, rng, H)
    else:
        _broad_crown(A, p, bases, z0, rng, H, season)
    if fine and dist < 22:
        _roots(A, x0, y0, z0, r, ph, rng, ground_h, tid)


def build_kit_objects(K, coll, mats):
    """Turn the accumulators into one trunk, one crown and one twig object per species; returns {sp: [objects]}."""
    out = {}
    for sp, A in K.items():
        obs = []
        for part in ("trunk", "crown", "twig"):
            ob = A[part].build("%s_%s" % (sp, part), coll, [mats[sp][part]])
            if ob:
                obs.append(ob)
        if obs:
            out[sp] = obs
    return out


def kit_materials(snow=0.0, season="summer"):
    mats = {}
    for sp, p in SPECIES.items():
        c = p["crown"]
        hexes = c["fall"] if season == "fall" and c.get("fall") else c["hexes"]
        mats[sp] = dict(trunk=fl.bark_mat("bark_" + sp, p["bark"], snow=snow),
                        crown=fl.foliage_mat("crown_" + sp, hexes, snow=snow, needle=p["kind"] != "broad"),
                        twig=fl.plain_mat("twig_" + sp, ("#6A6660", "#4E4A44"), rough=0.8))
    return mats
