"""Kit asset: European beech (Fagus sylvatica), new 31 Oct 2026 for broadleaf_pocket (second gen). species.py tell
(Content/trees.json): huge domed crown; smooth, thin grey bark; wavy leaf edge and torpedo-shaped buds.
Drawn from the broadleaf_pocket photos (photo-library/nordic_woods/broadleaf_pocket: eye_level_02/03/04, light_01/03/04,
floor_45_01/04/05; looked at only, except eye_level_01 CC0): tall straight grey boles clear to ~half height, the stem
forking into 3-5 steep ascending leads (a V / fan, not a whorl), secondary limbs spreading out to a broad dome, the
leaves in flat, layered sprays on fine zig-zag twigs (two-ranked, alternate), the elliptic blade with a wavy edge
(the tell; eye_level_01 shows the summer leaf); in autumn (the folder's season: 15 of 21 photos) golden-yellow to
orange-copper; mossy green-grey lower bole (floor_45_04), a smooth flared foot with low buttress roots (eye_level_04).
The canopy_01-04 photos are copper beech cultivars in American streets: not used for colour.
Variants: A tall forest beech, B old spreading beech (low fork, big flare), C slim pole beech (closed stand,
eye_level_03), D understorey sapling 2-3.5 m with flat layered sprays (eye_level_01, floor_45_05, light_04).
LOD 0 hero, 1 mid, 2 far. Season: KIT_SEASON env (autumn default, summer = fresh green) [p all]."""
import math
import os
import random

import numpy as np

import kit_common as kc

fl, pl, ck, bpy = kc.fl, kc.pl, kc.ck, kc.bpy
_n, _m, mixc, ramp01, attr_node, principled = kc._n, kc._m, kc.mixc, kc.ramp01, kc.attr_node, kc.principled
SEASON = os.environ.get("KIT_SEASON", "autumn")

VARIANTS = {
    "A": dict(seed=81, H=25.0, r0=0.27, fork=0.50, leads=(3, 4), Rc=5.6, flare=0.55, dens=1.0, lean=(0.3, 2.0)),
    "B": dict(seed=93, H=23.0, r0=0.42, fork=0.34, leads=(4, 5), Rc=7.4, flare=0.85, dens=1.0, lean=(0.5, 3.0)),
    "C": dict(seed=97, H=21.0, r0=0.16, fork=0.62, leads=(2, 3), Rc=3.3, flare=0.40, dens=0.85, lean=(0.5, 3.5)),
    "D": dict(seed=105, H=3.0, r0=0.028, fork=1.0, leads=(1, 1), Rc=1.4, flare=0.2, dens=1.0, lean=(1.0, 6.0), sapling=True),
}
LOD = {0: dict(tsegs=20, lsides=6, k=1.0, step=0.065), 1: dict(tsegs=10, lsides=5, k=1.3, step=0.10),
       2: dict(tsegs=6, lsides=4, k=1.9, step=0.19)}   # t2 (preview t1: crowns read bare / sparse): 2.3x denser
MATS = {}


def beech_leaf(rng):
    """an elliptic blade (L:W ~1.65, pointed tip) from its stalk end along +x, blade facing +z, with the tell's wavy
    edge: the margin rises and falls 5-6 times along each side; a faint fold at the midrib [p]"""
    V, F = kc.leaf_mesh(1.0, 0.60, cup=0.10, bend=0.06, segs=6, rings=3)
    x, y = V[:, 0], V[:, 1]
    edge = np.clip(np.abs(y) / 0.30, 0, 1) ** 2
    V[:, 2] += 0.035 * np.sin(x * math.pi * rng.uniform(10, 12) + rng.uniform(0, 6.28)) * edge
    V[:, 2] += 0.05 * np.abs(y)                               # midrib fold (sides a little up)
    return V, F


def spray_proto(seed, quality):
    """a flat beech spray: a thin zig-zag twig (+X, 0.25-0.45 m) with alternate two-ranked leaves lying in one plane
    (leaves facing up, layered), the end bud pointed; quality 1/2 fewer, bigger leaves [p]."""
    def make(coll):
        r = random.Random(seed)
        A = kc.Acc()
        L = r.uniform(0.25, 0.45)
        n = {0: 11, 1: 7, 2: 5}[quality]
        sz = {0: (0.085, 0.115), 1: (0.10, 0.135), 2: (0.13, 0.17)}[quality]
        pts = [np.zeros(3)]
        side = 1
        for k in range(n):
            d = np.array([L / n, side * 0.012, -0.004 * k])     # zig-zag at each node
            pts.append(pts[-1] + d)
            side = -side
        P = np.array(pts)
        Vt, Ft = kc.tube(P, np.linspace(0.0028, 0.0011, len(P)), 4 if quality == 0 else 3)
        A.add(Vt, Ft, 1, tip=np.zeros(len(Vt)))
        side = 1
        for k in range(n):
            p = P[k + 1]
            a = side * math.radians(r.uniform(48, 68))
            d = np.array([math.cos(a), math.sin(a), r.uniform(-0.08, 0.06)])
            lf, lfF = beech_leaf(r)
            M = kc.frame(p + d * 0.006, tuple(d), roll=r.uniform(-0.25, 0.25))
            s = r.uniform(*sz) * (0.8 + 0.2 * k / max(n - 1, 1))
            Vl = kc.xform(lf * s, M)
            A.add(Vl, lfF, 0, tip=np.full(len(Vl), r.uniform(0.0, 1.0)))
            side = -side
        lf, lfF = beech_leaf(r)                                  # the end leaf
        M = kc.frame(P[-1], (1.0, 0.0, -0.05), roll=r.uniform(-0.2, 0.2))
        A.add(kc.xform(lf * sz[1], M), lfF, 0, tip=np.ones(len(lf)))
        return A.build(f"beech_spray_{seed}_{quality}", coll, [MATS["leaf"], MATS["twig"]])
    return make


def beech_bark(name="kit_beech_bark"):
    """smooth thin grey bark (tell): grey #8F8D87-#A09E97 (species.py) with soft paler and darker mottles, faint
    horizontal wrinkle bands, green-grey algae / lichen patches mostly low, a mossy green foot 0.3-1.2 m that differs
    per tree and per placed copy (floor_45_04), tiny bump only [p]."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = principled(m)
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    tid, zl = attr_node(nt, "tid"), attr_node(nt, "zl")
    oi = _n(nt, "ShaderNodeObjectInfo")
    off = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nt.links.new(tid, off.inputs[0])
    off.inputs[1].default_value = (3.1, 7.3, 11.7)
    nt.links.new(pos, off.inputs[2])
    p = off.outputs[0]
    n1 = fl.noise_tex(nt, pl._vmap(nt, p, (1.0, 1.0, 0.35)), 1.6, 3.0)
    n2 = fl.noise_tex(nt, pl._vmap(nt, p, (1.0, 1.0, 0.6)), 7.0, 3.0)
    n3 = fl.noise_tex(nt, p, 22.0, 2.0)
    col = mixc(nt, ramp01(nt, n1, 0.35, 0.68), "#5E5C56", "#7C7A73")   # t4 (stand scratch 1: still pale in sun); t2: t1 read near white in sun + fog
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, n2, 0.60, 0.70), 0.55), col, "#8E8C84")     # pale mottles
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, n2, 0.36, 0.28), 0.5), col, "#4A4844")     # dark mottles
    # horizontal wrinkle bands (beech 'rings'), faint, only in places
    wv = _n(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z")
    nt.links.new(p, wv.inputs["Vector"])
    wv.inputs["Scale"].default_value = 9.0
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 2.0
    wr = _m(nt, "MULTIPLY", ramp01(nt, wv.outputs["Fac"], 0.08, 0.0), ramp01(nt, n1, 0.5, 0.62))
    col = mixc(nt, _m(nt, "MULTIPLY", wr, 0.45), col, "#5E5C57")
    # algae / lichen: green-grey patches, more low on the stem
    low = ramp01(nt, zl, 6.0, 0.5)
    alg = _m(nt, "MULTIPLY", ramp01(nt, fl.noise_tex(nt, pl._vmap(nt, p, (1.0, 1.0, 0.5)), 2.6, 3.0), 0.52, 0.64),
             _m(nt, "MULTIPLY_ADD", low, 0.7, 0.3))
    col = mixc(nt, _m(nt, "MULTIPLY", alg, 0.6), col, "#8A9474")
    # mossy foot: 0.3-1.2 m per tree / copy, ragged edge
    fh = _m(nt, "MULTIPLY_ADD", _m(nt, "MULTIPLY_ADD", oi.outputs["Random"], 0.5, _m(nt, "MULTIPLY", tid, 0.5)), 0.5, 0.15)
    fe = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pl._vmap(nt, p, (2.0, 2.0, 0.8)), 4.0, 3.0), 0.5), 0.9, fh)
    foot = ramp01(nt, _m(nt, "SUBTRACT", zl, fe), 0.12, -0.12)
    moss = mixc(nt, ramp01(nt, n3, 0.3, 0.7), "#3A4420", "#52602A")
    col = mixc(nt, _m(nt, "MULTIPLY", foot, 0.85), col, moss)
    h = _m(nt, "MULTIPLY_ADD", n3, 0.3, _m(nt, "MULTIPLY_ADD", foot, 0.6, _m(nt, "MULTIPLY", wr, -0.4)))
    pl._finish(nt, bs, col, h, 0.2, 0.006)
    bs.inputs["Roughness"].default_value = 0.62
    bs.inputs["Specular IOR Level"].default_value = 0.3
    return m


def materials(barks, gaps=None):
    if SEASON == "summer":
        leaf = kc.foliage_mat("beech_leaf", "#3E6A26", "#6E9A38", tip="#8AB048", trans=0.5, rough=0.45, sss=0.15,
                              gaps=gaps, spec=0.4, shade_k=0.55, inner="#18260E", tv_col="#56802E", tv_k=0.35)
    else:   # autumn: golden yellow -> orange-copper, some trees still yellow-green (eye_level_02/04, light_01) [p]
        leaf = kc.foliage_mat("beech_leaf", "#B8701C", "#EAB43A", tip="#F0C850", trans=0.55, rough=0.55, sss=0.15,   # t3: t2 read dull red-brown; photos golden
                              gaps=gaps, spec=0.25, shade_k=0.5, inner="#4A2A0A", tv_col="#C8B444", tv_k=0.45)
    MATS.update(
        leaf=leaf,
        twig=kc.wood_mat("beech_twig", "#3A3430", "#5A524A", rough=0.7),
        bark=beech_bark(),
        limb=kc.wood_mat("beech_limb", "#7E7C76", "#9C9A92", rough=0.65),
        branch=kc.wood_mat("beech_branch", "#55524C", "#6E6A62", rough=0.7),
    )
    return MATS



def protos(quality):
    return kc.source(f"src_beech_spray_q{quality}", [spray_proto(300 + i, quality) for i in range(4)])


def sprays_along(T, P, R, s0, q, rk, v, cxy, Rc, zc, flat=0.3):
    """flat leaf sprays along the outer part of a shoot, pointing out from it and from the crown middle, leaves up;
    crown gaps from a sine on arc length (light between layers) [p]"""
    S = kc.arc(P)
    n = max(1, int(S[-1] * (1 - s0) / q["step"] * v["dens"]))
    ph = rk.uniform(0, 6.28)
    for k in range(n):
        s = S[-1] * (s0 + (1 - s0) * (k + rk.random()) / n)
        if math.sin(s * 4.2 + ph) < -0.8:
            continue
        p, t, _ = kc.at(P, R, s, S)
        out = np.array([p[0] - cxy[0], p[1] - cxy[1], 0.0])
        side = kc.perp(t) * rk.choice((-1, 1))
        d = kc.nrm(t * 0.6 + side * 0.55 + kc.nrm(out) * 0.35)
        d[2] = d[2] * flat - rk.uniform(0.02, 0.18)
        d = kc.nrm(d)
        rr = np.hypot(*(p[:2] - cxy)) / max(Rc, 0.5)
        shade = float(np.clip(0.85 - 0.75 * rr + 0.25 * (p[2] < zc) + rk.uniform(-0.15, 0.15), 0, 1))
        T.leaf("spray", p, d, rk.uniform(0.8, 1.2) * q["k"], rk.randrange(4), shade, roll=rk.uniform(-0.35, 0.35))


def build(name, var="A", lod=0, x0=0.0, y0=0.0, z0=0.0, crown_mode="full", z_frame_top=None):
    v = VARIANTS[var]
    q = LOD[lod]
    rng = random.Random(v["seed"])
    rk = random.Random(v["seed"] * 5 + lod)
    T = kc.Tree(name, lod)
    tid = rng.random()
    T.tv = tid
    H, r0 = v["H"], v["r0"]
    cxy = np.array([x0, y0])
    sap = v.get("sapling")
    zf = H * v["fork"] if not sap else H
    axis, rad = kc.trunk(T, "bark", x0, y0, z0, r0, zf if not sap else H, rng, q["tsegs"], tid, lean_deg=v["lean"],
                         flare=v["flare"], taper=0.35 if not sap else 0.85, sweep=0.03 if not sap else 0.12,
                         top_r=r0 * 0.5 if not sap else 0.004, kinks=0 if not sap else 2)
    if lod < 2 and not sap:
        kc.roots(T, "bark", x0, y0, z0, r0, rng, tid, n=(5, 7))
    Rc = v["Rc"]
    zc = zf + 0.45 * (H - zf) if not sap else 0.6 * H
    shoots = []        # (P, R, s0) that carry sprays
    if sap:            # understorey sapling: thin layered near-level branches from 0.35 m, sprays all along [p]
        z = rng.uniform(0.35, 0.55)
        a = rng.uniform(0, 6.28)
        while z < H * 0.92:
            u = z / H
            a += rng.uniform(1.6, 3.0)
            L = Rc * rng.uniform(0.6, 1.0) * (1.05 - 0.75 * u)
            el = math.radians(rng.uniform(-5, 18))
            d0 = np.array([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)])
            P = kc.grow(axis(z), d0, L, 5, rng, lambda uu: -0.04 * uu, wobble=0.06, kink=0.2)
            R = np.geomspace(max(rad(z) * 0.5, 0.004), 0.0015, len(P))
            T.add_tube("branch", P, R, 4)
            shoots.append((P, R, 0.1))
            for j in range(rng.randint(2, 4)):     # t2: flat side shoots, so the layers fill [p]
                p_, t_, _ = kc.at(P, R, rng.uniform(0.2, 0.8) * kc.arc(P)[-1])
                d_ = kc.nrm(t_ * 0.5 + kc.perp(t_) * rng.choice((-1, 1)) * 0.8)
                P2 = kc.grow(p_, d_, L * rng.uniform(0.3, 0.5), 3, rng, lambda uu: -0.03, wobble=0.05)
                shoots.append((P2, np.full(len(P2), 0.002), 0.0))
            z += rng.uniform(0.18, 0.4)
        P = np.array([axis(z_) for z_ in np.linspace(H * 0.7, H, 4)])
        shoots.append((P, np.full(len(P), 0.004), 0.0))
    else:
        nlead = rng.randint(*v["leads"])
        a0 = rng.uniform(0, 6.28)
        leads = []
        for k in range(nlead):
            aa = a0 + 2 * math.pi * k / nlead + rng.uniform(-0.35, 0.35)
            tilt = math.radians(rng.uniform(16, 32) if var != "B" else rng.uniform(26, 44))
            d0 = np.array([math.cos(aa) * math.sin(tilt), math.sin(aa) * math.sin(tilt), math.cos(tilt)])
            Ll = (H - zf) * rng.uniform(0.92, 1.08) / math.cos(tilt * 0.7)
            P = kc.grow(axis(zf - 0.15), d0, Ll, 9, rng, lambda u: 0.015, wobble=0.05, kink=0.1)
            R = np.geomspace(rad(zf) * rng.uniform(0.62, 0.78), 0.02, len(P))
            T.add_tube("bark", P, R, q["lsides"] + 2, tid=tid, hz=np.full(len(P) * (q["lsides"] + 2), 0.8),
                       zl=np.full(len(P) * (q["lsides"] + 2), 12.0))
            leads.append((P, R, aa))
        limbs = []
        for P, R, aa in leads:
            S = kc.arc(P)
            s = S[-1] * rng.uniform(0.08, 0.18)
            while s < S[-1] * 0.96:
                p, t, r = kc.at(P, R, s, S)
                u = (p[2] - z0 - zf) / max(H - zf, 1)
                az = aa + rng.uniform(-1.3, 1.3)
                el = math.radians(rng.uniform(8, 30) + 30 * u)
                d0 = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
                dome = math.sqrt(max(1.0 - ((p[2] - z0 - zc) / (0.62 * (H - zf) + 1.5)) ** 2, 0.08))
                lat = np.hypot(*(p[:2] - cxy))
                L = max(Rc * dome - lat * 0.6, 0.7) * rng.uniform(0.8, 1.15)
                P2 = kc.grow(p, d0, L, 6, rng, lambda uu: -0.05 * uu, wobble=0.06, kink=0.15)
                rb = max(r * rng.uniform(0.38, 0.5), 0.012)
                R2 = np.geomspace(rb, rb * 0.2, len(P2))
                T.add_tube("limb", P2, R2, q["lsides"])
                limbs.append((P2, R2))
                s += rng.uniform(0.45, 0.85) * (1.0 - 0.3 * u) / v["dens"] ** 0.5
            shoots.append((P, R, v.get("lead_s0", 0.55)))   # lead_s0: red_alder 31 Oct (leafy leads); beech default unchanged
        if var == "B":   # old open-grown beech: 3-5 long low limbs below the fork, sweeping out (eye_level_04) [p]
            for k in range(rng.randint(3, 5)):
                zz = rng.uniform(0.55, 0.95) * zf
                az = rng.uniform(0, 6.28)
                el = math.radians(rng.uniform(15, 35))
                d0 = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
                P2 = kc.grow(axis(zz) + d0 * rad(zz) * 0.6, d0, Rc * rng.uniform(0.7, 1.0), 7, rng, lambda uu: -0.03 - 0.05 * uu, wobble=0.05)
                rb = rad(zz) * 0.35
                R2 = np.geomspace(rb, rb * 0.18, len(P2))
                T.add_tube("limb", P2, R2, q["lsides"])
                limbs.append((P2, R2))
        for P, R in limbs:
            S = kc.arc(P)
            shoots.append((P, R, 0.45))
            for j in range(max(2, int(S[-1] * rng.uniform(4.2, 5.2)))):
                s = S[-1] * rng.uniform(0.15, 0.95)
                p, t, r = kc.at(P, R, s, S)
                side = kc.perp(t) * rng.choice((-1, 1))
                d0 = kc.nrm(t * 0.6 + side * 0.75 + np.array([0, 0, rng.uniform(-0.1, 0.2)]))
                P3 = kc.grow(p, d0, rng.uniform(0.5, 1.4) * (1.0 - 0.45 * s / S[-1]), 4, rng, lambda uu: -0.06 * uu, wobble=0.1)
                R3 = np.geomspace(max(r * 0.5, 0.005), 0.0025, len(P3))
                if lod < 2:
                    T.add_tube("branch", P3, R3, 4)
                shoots.append((P3, R3, 0.1))
    for P, R, s0 in shoots:
        sprays_along(T, P, R, s0, q, rk, v, cxy, Rc, z0 + zc)
    kc.apply_crown_mode(T, crown_mode, z_frame_top, v["seed"])
    return T


PREVIEW = dict(
    hero=[("A", -7.5, 0.0), ("B", 1.0, 2.5), ("C", 7.5, -0.5), ("D", -2.5, -6.0), ("D", 3.4, -7.5)],
    back=[("A", 1, -14, 16), ("C", 1, 11, 18), ("B", 1, -3, 26), ("C", 2, -22, 34), ("A", 2, 6, 40), ("A", 2, 20, 31),
          ("C", 2, -9, 48), ("B", 2, 14, 52), ("A", 2, -28, 46), ("C", 2, 28, 45)]
         + [("ACAB"[i % 4], 2, -55 + 7 * i + 3 * ((i * 7) % 3), 60 + 8 * ((i * 5) % 3)) for i in range(17)],
    game=dict(loc=(0.0, -24.0, 1.6), target=(0.0, 0.0, 9.0), lens=24.0, size=(1600, 1200)),
    close=dict(loc=(2.6, -4.6, 1.5), target=(0.5, 1.5, 4.5), lens=20.0, size=(900, 1200)),
    fog=0.004, far=0.012,
)
