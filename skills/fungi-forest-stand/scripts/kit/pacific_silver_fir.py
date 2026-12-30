"""Kit asset: Pacific silver fir (Abies amabilis), built 31 Oct 2026 for silver_fir_slope gen2 (the kit had no true
fir). species.py tell (Content/trees.json): "A spire, becoming flat-topped; light grey smooth bark with resin blisters;
short stiff branches at right angles and upright cones". Checked against the stand's photos (photo-library/
silver_fir_heights/silver_fir_slope: eye_level_01/04 smooth pale grey trunks with lichen blotches, floor_45_01 tall
straight clear boles over a dense young-fir layer, eye_level_03 a young fir spire with upright dark cones on its top
whorls, canopy_02/03 dark blue-green spires from above).
Drawn here [p all]: a straight stem to a leader; whorls of 4-6 short stiff limbs held level (right angles to the
stem) with a slight upturn at the tips; side shoots in flat two-ranked sprays in the limb's plane; foliage = flat
needle sprays (needles spread to both sides, the upper ones shorter and swept forward), dark green above, silvery
below (backfacing tint); mature trees: a clear bole with short dead stubs and a few long grey dead limbs below the
live crown, the top whorls nearly as long as the ones below (flat-topped); young trees: a narrow cone to a leader, the
bigger one with upright purple-black cones on the top whorls; suppressed shade saplings: few wide flat tiers.
f1 (builder look at the first preview: young firs read as sparse skeleton tiers like a Norfolk pine, pale
near-white trunks, lowest limbs lying on the moss as spikes): denser, bigger sprays on young trees (side shoots
0.65x apart, 1.5x foliage, 1.3x spray), bark mid-grey #8E8B84, young whorls from 12 % of the height [p].
Variants: A mature 30 m, E mature 24 m (lower crown), B young 4.2 m (cones), C young 2.5 m, D suppressed 1.5 m.
noble_fir.py reuses this builder (its own variants, needles and the PD noble-fir bark photo).
  zsh run_heavy.zsh kit-pacific_silver_fir kit/build_asset.py -- pacific_silver_fir"""
import math
import os
import random

import numpy as np

import kit_common as kc

pl, fl, ck = kc.pl, kc.fl, kc.ck
_n, _m, mixc, ramp01, attr_node = kc._n, kc._m, kc.mixc, kc.ramp01, kc.attr_node

SP = dict(name="silver_fir", bark=("#8E8B84", "#7E7B74"), lichen=("#C6C2B6", "#D2CEC2"), lichen_amt=0.6,
          needle=("#35512F", "#4A6A3E"), tip="#7E9A55", under="#9FB2A6", photo_bark=False)
VARIANTS = {
    "A": dict(seed=11, H=30.0, r0=0.28, cb=0.42, Rk=0.13, whorl=(0.55, 0.85), flat=0.7, dens=0.5, mature=True),
    "E": dict(seed=17, H=24.0, r0=0.22, cb=0.30, Rk=0.14, whorl=(0.5, 0.8), flat=0.4, dens=0.5, mature=True),
    "B": dict(seed=23, H=4.2, r0=0.065, cb=0.03, Rk=0.30, whorl=(0.28, 0.42), flat=0.0, dens=0.9, cones=7),
    "C": dict(seed=29, H=2.5, r0=0.042, cb=0.02, Rk=0.32, whorl=(0.22, 0.34), flat=0.0, dens=0.95),
    "D": dict(seed=31, H=1.5, r0=0.03, cb=0.05, Rk=0.55, whorl=(0.17, 0.27), flat=1.0, dens=0.75, nb=(3, 5)),
}
LOD = {0: dict(tsegs=12, lsides=5, k=1.0, step=0.05), 1: dict(tsegs=9, lsides=4, k=1.35, step=0.085),
       2: dict(tsegs=6, lsides=3, k=2.0, step=0.18)}
MATS = {}


def spray_proto(seed, quality, sp):
    """A flat fir spray (+X, needles in the XY plane): a twig 12-20 cm with 2-3 side twigs at ~45 deg; needles 2-3 cm
    spread to both sides, the upper ones shorter and swept forward over the twig; quality 1 half the needles, 2 a few
    broad cards [p]."""
    def make(coll):
        r = random.Random(seed)
        A = kc.Acc()
        L = r.uniform(0.12, 0.20)
        axes = [(np.zeros(3), np.array([1.0, 0, 0]), L)]
        for k in range(r.randint(2, 3)):
            s = L * r.uniform(0.15, 0.6)
            sd = 1 if k % 2 else -1
            d = kc.nrm(np.array([0.75, 0.66 * sd, 0.02]))
            axes.append((np.array([s, 0, 0]), d, (L - s) * r.uniform(0.45, 0.7)))
        n_per_m = {0: 260, 1: 140, 2: 38}[quality]
        w = {0: 0.0016, 1: 0.0022, 2: 0.007}[quality]
        for p0, d, Lx in axes:
            pts = [p0 + d * Lx * u for u in np.linspace(0, 1, 4)]
            V, F = kc.tube(pts, np.linspace(0.0022, 0.0010, 4), 4)
            A.add(V, F, 1, tip=np.zeros(len(V)))
            side = kc.nrm(np.cross([0, 0, 1.0], d))
            n = max(4, int(Lx * n_per_m))
            for k in range(n):
                u = (k + 0.5) / n
                base = p0 + d * Lx * u
                for sd in (-1, 1):
                    up = r.random() < 0.3                                   # upper needles: short, forward [p]
                    ang = math.radians(r.uniform(25, 45) if up else r.uniform(62, 88))
                    nl = r.uniform(0.014, 0.020) if up else r.uniform(0.020, 0.030)
                    nl *= (1.0 - 0.35 * u) * (1.3 if quality == 2 else 1.0)
                    nl *= sp.get("nlen", 1.0)
                    sv = side
                    if sp.get("radial"):                                    # needles all round the twig [p]
                        ph = r.uniform(-1.35, 1.35)
                        sv = side * math.cos(ph) + kc.nrm(np.cross(d, side)) * math.sin(ph)
                    dd = kc.nrm(d * math.cos(ang) + sv * sd * math.sin(ang) + np.array([0, 0, 0.18 if up else 0.04]))
                    wv = kc.nrm(np.cross(dd, [0, 0, 1.0])) * w
                    p1, p2 = base + dd * nl * 0.65, base + dd * nl
                    Vn = np.array([base - wv, base + wv, p1 + wv, p1 - wv, p2 + wv * 0.25, p2 - wv * 0.25])
                    A.add(Vn, np.array([[0, 1, 2, 3], [3, 2, 4, 5]]), 0, tip=np.array([0, 0, 0.55, 0.55, 1.0, 1.0]))
        return A.build(f"{sp['name']}_spray_{seed}_{quality}", coll, [MATS["needle"], MATS["twig"]])
    return make


def underside(m, hexcol, k=0.6):
    """the needles' silvery underside: the Principled base colour mixed toward hexcol on back faces [p]"""
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    lk = bs.inputs["Base Color"].links[0]
    src = lk.from_socket
    nt.links.remove(lk)
    bf = _n(nt, "ShaderNodeNewGeometry").outputs["Backfacing"]
    nt.links.new(mixc(nt, _m(nt, "MULTIPLY", bf, k), src, hexcol), bs.inputs["Base Color"])
    return m


def smooth_bark(name, base, lichen, lichen_amt):
    """species.py tell: light grey smooth bark with resin blisters. The pano bark base (streaks + lichen) with pale
    lichen blotches (eye_level_01/04), sparse raised resin blisters 1-2.5 cm and a greenish algae / moss wash on the
    lowest metre [p]."""
    m, nt, bs, tc, col, h = pl._bark_base(name, base, lichen, lichen_amt, mscale=(3.0, 3.0, 0.7))
    pos = tc.outputs["Object"]
    blot = ramp01(nt, fl.noise_tex(nt, pl._vmap(nt, pos, (1.0, 1.0, 0.45)), 2.2, 4.0, 0.6), 0.56, 0.66)
    col = mixc(nt, _m(nt, "MULTIPLY", blot, 0.7), col, "#D8D5CB")
    dark = ramp01(nt, fl.noise_tex(nt, pl._vmap(nt, pos, (1.0, 1.0, 0.3)), 3.0, 3.0, 0.6), 0.62, 0.72)
    col = mixc(nt, _m(nt, "MULTIPLY", dark, 0.45), col, "#6E6A62")
    vo = _n(nt, "ShaderNodeTexVoronoi", feature="F1")
    vo.inputs["Randomness"].default_value = 1.0
    nt.links.new(pl._vmap(nt, pos, (1 / 0.06, 1 / 0.06, 1 / 0.09)), vo.inputs["Vector"])
    sep = _n(nt, "ShaderNodeSeparateColor")
    nt.links.new(vo.outputs["Color"], sep.inputs[0])
    keep = ramp01(nt, sep.outputs[0], 0.86, 0.9)                         # ~12 % of cells carry a blister
    blis = _m(nt, "MULTIPLY", keep, ramp01(nt, vo.outputs["Distance"], 0.32, 0.12))
    col = mixc(nt, _m(nt, "MULTIPLY", blis, 0.35), col, "#B8B2A2")
    zl = attr_node(nt, "zl")
    alg = _m(nt, "MULTIPLY", ramp01(nt, zl, 1.2, 0.1), ramp01(nt, fl.noise_tex(nt, pos, 4.0, 3.0), 0.45, 0.6))
    col = mixc(nt, _m(nt, "MULTIPLY", alg, 0.6), col, "#5E6E3A")
    h = _m(nt, "MULTIPLY_ADD", blis, 0.8, _m(nt, "MULTIPLY", h, 0.5))
    pl._finish(nt, bs, col, h, 0.6, 0.006)
    bs.inputs["Roughness"].default_value = 0.75
    return m


def photo_bark(name, tex_dir, pre="noble_bark"):
    """noble fir (tell: thick bark, deeply furrowed with age): the PD eye_level_02 trunk (make_tex.py ->
    _tex/noble_bark_*), box-projected at ~1.0 x 1.8 m per tile, offset per tree, deep bump from its height [p]."""
    m = kc.bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bs = kc.principled(m)
    pos = _n(nt, "ShaderNodeTexCoord").outputs["Object"]
    tid = attr_node(nt, "tid")
    off = _n(nt, "ShaderNodeVectorMath", operation="MULTIPLY_ADD")
    nt.links.new(tid, off.inputs[0])
    off.inputs[1].default_value = (3.1, 7.3, 11.7)
    nt.links.new(pos, off.inputs[2])
    v = pl._map(nt, off.outputs[0], (1 / 0.55, 1 / 0.55, 1 / 1.0))
    c = pl._img(nt, os.path.join(tex_dir, pre + "_col.png"), v, proj="BOX", blend=0.3).outputs["Color"]
    h = pl._img(nt, os.path.join(tex_dir, pre + "_h.png"), v, data=True, proj="BOX", blend=0.3).outputs["Color"]
    lich = ramp01(nt, fl.noise_tex(nt, pl._vmap(nt, pos, (1.0, 1.0, 0.5)), 1.6, 4.0, 0.6), 0.6, 0.7)
    c = mixc(nt, _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", lich, ramp01(nt, h, 0.4, 0.7)), 0.5), c, "#9EA393")
    c = mixc(nt, _m(nt, "MULTIPLY", tid, 0.5), pl._hsv(nt, c, 0.85), pl._hsv(nt, c, 1.12))
    pl._finish(nt, bs, c, h, 1.0, 0.05)
    bs.inputs["Roughness"].default_value = 0.88
    bs.inputs["Specular IOR Level"].default_value = 0.2
    return m


def make_materials(sp):
    MATS.clear()
    MATS.update(
        needle=underside(kc.foliage_mat(sp["name"] + "_needle", sp["needle"][0], sp["needle"][1], tip=sp["tip"],
                                        trans=0.25, rough=0.62, sss=0.1, spec=0.12, shade_k=0.55, inner="#14221A",
                                        tv_col="#5E7448", tv_k=0.35), sp["under"], 0.65),
        twig=kc.wood_mat(sp["name"] + "_twig", "#5A4C3E", "#6E5E4C", rough=0.8),
        limb=kc.wood_mat(sp["name"] + "_limb", "#6A6458", "#7E776A", rough=0.85),
        deadwood=kc.wood_mat(sp["name"] + "_deadwood", "#6E6A62", "#8E897E", rough=0.92),
        cone=ck.clay(sp["name"] + "_cone", *sp.get("cone", ("#2E2838", "#463C52")), rough=0.45, dent=0.004, depth=0.0006, sss=0.05),
        bark=smooth_bark(sp["name"] + "_bark", sp["bark"], sp["lichen"], sp["lichen_amt"]),
    )
    if sp.get("photo_bark"):
        MATS["bark_old"] = photo_bark(sp["name"] + "_bark_old", kc.TEX, sp.get("photo_pre", "noble_bark"))
    return MATS


def materials(barks):
    return make_materials(SP)


def make_protos(quality, sp):
    return dict(spray=kc.source(f"src_{sp['name']}_spray_q{quality}", [spray_proto(500 + i, quality, sp) for i in range(4)]))


def protos(quality):
    return make_protos(quality, SP)


def build_fir(name, v, lod, bark_key="bark", x0=0.0, y0=0.0, z0=0.0):
    q = LOD[lod]
    rng = random.Random(v["seed"])
    T = kc.Tree(name, lod)
    H, r0 = v["H"], v["r0"]
    mature = v.get("mature", False)
    tid = rng.random()
    T.tv = tid
    zs = np.concatenate([np.linspace(-0.3, 1.0, 7), np.linspace(1.3, H, max(10, int(H * 1.1)))]) if mature else \
        np.concatenate([np.linspace(-0.12, 0.3, 4), np.linspace(0.45, H, 12)])
    axis, rad = kc.trunk(T, bark_key, x0, y0, z0, r0, H, rng, q["tsegs"] + (6 if mature else 0), tid,
                         lean_deg=(0, 1.2), flare=v.get("flare", 0.45 if mature else 0.2), taper=0.97, zs=zs, top_r=0.004)
    if mature and lod < 2:
        kc.roots(T, bark_key, x0, y0, z0, r0, rng, tid)
    rk = random.Random(v["seed"] * 3 + lod)
    zcb = H * v["cb"]
    Rmax = (H - zcb) * v["Rk"]
    branches = []                      # (P, R, inner, kind) kind: live / dead
    # dead stubs and a few long grey dead limbs on the clear bole (mature) [p]
    if mature:
        z = rng.uniform(1.4, 2.4)
        while z < zcb - 0.3:
            for k in range(rng.randint(1, 3)):
                a = rng.uniform(0, 6.28)
                longl = rng.random() < 0.10 and z > 2.5
                Lt = rng.uniform(1.0, 2.4) if longl else rng.uniform(0.08, 0.45)
                dip = math.radians(rng.uniform(5, 35) if longl else rng.uniform(-10, 20))
                d = np.array([math.cos(a) * math.cos(dip), math.sin(a) * math.cos(dip), -math.sin(dip)])
                P = kc.grow(axis(z) + d * rad(z) * 0.8, d, Lt, 5 if longl else 3, rng,
                            lambda uu: -0.06 * uu if longl else 0.0, wobble=0.06, kink=0.15)
                rb = (0.012 + 0.012 * Lt) if longl else 0.012 + 0.03 * Lt
                T.add_tube("deadwood", P, np.geomspace(rb, rb * 0.25, len(P)), q["lsides"])
                if longl and lod < 2:
                    S = kc.arc(P)
                    for j in range(int(S[-1] / 0.22)):
                        p, t, r = kc.at(P, np.geomspace(rb, rb * 0.25, len(P)), S[-1] * (0.2 + 0.75 * j / max(1, int(S[-1] / 0.22))), S)
                        sd = kc.nrm(np.cross(t, [0, 0, 1])) * (1 if j % 2 else -1)
                        P2 = kc.grow(p, kc.nrm(t * 0.5 + sd + np.array([0, 0, -0.3])), rng.uniform(0.12, 0.35), 2, rng,
                                     lambda uu: -0.1, wobble=0.1)
                        T.add_tube("deadwood", P2, np.array([0.004, 0.003, 0.0012]), 3)
            z += rng.uniform(0.35, 0.9)
    # live whorls: short stiff limbs held level (tell: right angles), slight upturn at the tips [p]
    z = max(zcb, rng.uniform(0.06, 0.14), 0.0 if mature else 0.12 * H)   # f1: no limbs lying on the moss
    ztop = H * (1.0 - v.get("spike", 0.0))           # cedar tell: a dead spike top (optional) [p]
    while z < ztop - 0.15:
        uc = (z - zcb) / max(H - zcb, 1e-6)           # 0 crown base .. 1 top
        prof = (1 - uc) ** 0.85
        if v["flat"]:                                  # flat-topped: the top whorls stay long (tell) [p]
            prof = prof * (1 - v["flat"]) + v["flat"] * min(1.0, 1.25 * (1 - uc) ** 0.35)
        nb = rng.randint(*v.get("nb", (4, 6)))
        a0 = rng.uniform(0, 6.28)
        for k in range(nb):
            a = a0 + 2 * math.pi * k / nb + rng.uniform(-0.35, 0.35)
            L = max(0.1, Rmax * prof * rng.uniform(0.8, 1.15) + 0.04)
            el = v.get("elev", (-6, 4))
            elev = math.radians(rng.uniform(*el) + (8 if uc > 0.85 else 0) + v.get("elev_top", 0.0) * max(0.0, uc - 0.5) * 2)
            d0 = np.array([math.cos(a) * math.cos(elev), math.sin(a) * math.cos(elev), math.sin(elev)])
            droop = (0.05 if (mature and uc < 0.3) else 0.0) + v.get("droop", 0.0) * (1 - uc)
            tc = v.get("tipcurve", 0.10)
            P = kc.grow(axis(z) + d0 * rad(z) * 0.6, d0, L, 5, rng,
                        lambda uu, dr=droop, tc=tc: -dr * (1 - uu) + tc * uu ** 2, wobble=0.035)
            if not mature:
                P[:, 2] = np.maximum(P[:, 2], z0 + 0.03)
            R = np.geomspace(max(rad(z) * 0.3, 0.005), 0.0028, len(P))
            dead = (mature and uc < 0.08 and rng.random() < 0.35) or (not mature and z < 0.18 * H and rng.random() < 0.25)
            T.add_tube("deadwood" if dead else "limb", P, R, q["lsides"])
            branches.append((P, R, 0.3, dead))
            S = kc.arc(P)
            step = (0.11 if lod == 0 else 0.16) * (1.0 if mature else 0.65)   # f1: denser young sprays
            ns = int(S[-1] / step)
            for j in range(ns):                          # flat two-ranked side shoots in the limb's plane [p]
                s = S[-1] * (0.1 + 0.85 * j / max(ns, 1))
                p, t, r = kc.at(P, R, s, S)
                sd = kc.nrm(np.cross([0, 0, 1.0], t)) * (1 if j % 2 else -1)
                L2 = min(0.7, (S[-1] - s) * rng.uniform(0.35, 0.55) + 0.05)
                d2 = kc.nrm(t * 0.6 + sd * 0.8 + np.array([0, 0, rng.uniform(-0.04, 0.06)]))
                sdr = v.get("shoot_droop")
                P2 = kc.grow(p, d2, L2, 3, rng, (lambda uu: 0.02) if sdr is None else (lambda uu, sdr=sdr: -sdr * uu),
                             wobble=0.05)
                if lod == 0:
                    T.add_tube("deadwood" if dead else "limb", P2, np.geomspace(0.0035, 0.0015, len(P2)), 3)
                branches.append((P2, np.geomspace(0.0035, 0.0015, len(P2)), 0.0, dead))
        z += rng.uniform(*v["whorl"]) * (1.0 - 0.25 * uc)
    lead = np.array([axis(H - 0.3 + 0.38 * t_) for t_ in np.linspace(0, 1, 5)])
    if v.get("lead_droop"):                      # hemlock tell: a drooping leader [p]
        ld = v["lead_droop"]
        a = rng.uniform(0, 6.28)
        top = axis(H - 0.6)
        lead = np.array([top + np.array([math.cos(a) * ld * t_ ** 1.6, math.sin(a) * ld * t_ ** 1.6,
                                         0.6 * t_ - 0.55 * ld * t_ ** 2.2]) for t_ in np.linspace(0, 1, 5)])
    T.add_tube("limb", lead, np.geomspace(0.009, 0.003, 5), 5)
    if v.get("spike"):                           # bare grey dead top over the live crown [p]
        sp_ = np.array([axis(ztop - 0.2 + (H - ztop + 0.25) * t_) for t_ in np.linspace(0, 1, 5)])
        T.add_tube("deadwood", sp_, np.geomspace(max(rad(ztop) * 1.05, 0.01), 0.004, 5), q["lsides"] + 1)
        for k in range(3 if lod < 2 else 0):
            zz = ztop + (H - ztop) * rng.uniform(0.1, 0.7)
            a = rng.uniform(0, 6.28)
            d = np.array([math.cos(a), math.sin(a), 0.25])
            T.add_tube("deadwood", kc.grow(axis(zz), kc.nrm(d), rng.uniform(0.15, 0.5), 3, rng, lambda uu: -0.05),
                       np.array([0.012, 0.008, 0.005, 0.002]), 3)
    branches.append((lead[:3], np.full(3, 0.004), 0.0, False))
    # upright cones on the top whorls (tell), purple-black (eye_level_03) [p]
    if v.get("cones") and lod < 2:
        tops = [b for b in branches if b[0][0][2] > z0 + H * 0.72 and b[2] > 0.2 and not b[3]]
        for b in rng.sample(tops, min(len(tops), v["cones"])):
            P, R = b[0], b[1]
            S = kc.arc(P)
            p, t, r = kc.at(P, R, S[-1] * rng.uniform(0.25, 0.6), S)
            hc = rng.uniform(0.07, 0.10)
            pts = [p + np.array([0, 0, r * 0.8 + hc * u]) for u in np.linspace(0, 1, 6)]
            T.add_tube("cone", pts, np.array([0.008, 0.024, 0.030, 0.028, 0.019, 0.004]) * hc / 0.09, 7)
    # hanging cones under the outer limbs (Douglas-fir tell: hanging cones) [p]
    if v.get("hang_cones") and lod < 2:
        outs = [b for b in branches if b[2] > 0.2 and not b[3] and b[0][0][2] > z0 + H * 0.35]
        for b in rng.sample(outs, min(len(outs), v["hang_cones"])):
            P, R = b[0], b[1]
            S = kc.arc(P)
            p, t, r = kc.at(P, R, S[-1] * rng.uniform(0.55, 0.9), S)
            hc = rng.uniform(0.06, 0.09)
            pts = [p - np.array([0.0, 0.0, r + hc * u]) for u in np.linspace(0, 1, 6)]
            T.add_tube("cone", pts, np.array([0.004, 0.016, 0.020, 0.019, 0.014, 0.004]) * hc / 0.08, 7)
    cxy = np.array([x0, y0])
    dk = v.get("dens", 1.0) * (0.45 if mature else 1.5)
    for P, R, inner, dead in branches:
        if dead:
            continue
        S = kc.arc(P)
        n = max(1, int(S[-1] / q["step"] * dk))
        for k in range(n + 1):
            s = S[-1] * min(1.0, (k + rk.random() * 0.5) / n)
            p, t, _ = kc.at(P, R, s, S)
            sd = kc.nrm(np.cross([0, 0, 1.0], t)) * rk.choice((-1, 1))
            d = kc.nrm(t * 0.85 + sd * 0.4 + np.array([0, 0, rk.uniform(-0.05, 0.08)]))
            dist = np.hypot(*(p[:2] - cxy))
            hz = (p[2] - z0) / H
            shade = float(np.clip(inner + 0.6 * (1 - dist / max(0.2, Rmax * (1.1 - hz))) + rk.uniform(-0.1, 0.1), 0, 1))
            T.leaf("spray", p, d, rk.uniform(1.0, 1.35) * q["k"] * (1.5 if mature else 1.3), rk.randrange(4), shade,
                   roll=rk.uniform(-0.25, 0.25))
    return T


def build(name, var="A", lod=0):
    v = VARIANTS[var]
    return build_fir(name, v, lod, "bark")


PREVIEW = dict(
    hero=[("B", -2.4, 0.2), ("C", 0.6, 0.9), ("D", 2.6, -0.4), ("A", 5.4, 2.6), ("E", -6.0, 3.4)],
    back=[("B", 1, -6, 9), ("D", 1, 6, 11), ("C", 1, -1, 13), ("A", 1, 1.5, 16), ("B", 2, -11, 20), ("C", 2, 3, 22),
          ("E", 2, 11, 18), ("A", 2, -5, 26), ("B", 2, 8, 30), ("D", 2, -16, 28), ("A", 2, 16, 27)]
         + [("ABECD"[i % 5], 2, -30 + 4 * i + 2 * ((i * 7) % 3), 36 + 5 * ((i * 5) % 3)) for i in range(16)],
    game=dict(loc=(0.6, -9.5, 1.6), target=(0.6, 0.0, 1.9), lens=26.0, size=(1600, 1200)),
    close=dict(loc=(-0.6, -2.6, 1.5), target=(-2.2, 0.0, 1.5), lens=24.0, size=(900, 1200)),
    fog=0.006, far=0.01,
)
