"""Shared parts of the Cascade lowland broadleaf kit trees (red_alder, bigleaf_maple), new 31 Oct 2026 for alder_creek
(second gen). Built on the beech builder (beech.build: a bole that forks into ascending leads, limbs, side shoots,
flat leaf sprays): this module adds the leaf shapes, a spray maker with per-species leaf count / size, and a bark
shader with a photo or procedural base plus moss (the alder_creek photos: moss up the alder boles, eye_level_01; the
maple stems covered in moss, canopy_01/04 looked at only). All numbers are drawing choices [p]."""
import math
import os
import random

import numpy as np

import kit_common as kc
import beech as B

fl, pl, bpy = kc.fl, kc.pl, kc.bpy
_n, _m, mixc, ramp01, attr_node, principled = kc._n, kc._m, kc.mixc, kc.ramp01, kc.attr_node, kc.principled


def alder_leaf(rng):
    """ovate blade (L:W ~1.45), finely toothed edge, the margin rolled under, cupped and bent: not a flat card [p]"""
    V, F = kc.leaf_mesh(1.0, 0.68, cup=0.16, bend=0.12, segs=8, rings=4)
    x, y = V[:, 0], V[:, 1]
    edge = np.clip(np.abs(y) / 0.33, 0, 1)
    V[:, 2] += 0.018 * np.sin(x * math.pi * rng.uniform(26, 32)) * edge ** 3     # teeth
    V[:, 2] -= 0.07 * edge ** 4                                                  # rolled-under margin
    V[:, 2] += 0.04 * np.abs(y) + 0.03 * np.sin(x * math.pi) * rng.uniform(-1, 1)  # midrib fold + twist
    return V, F


def maple_leaf(rng):
    """palmate 5-lobed blade (the tell: huge 5-lobed leaves), unit width ~1, joined to the stalk at its palm; lobes
    at 0 / +-72 / +-144 deg, deep sinuses, the lobe tips drooping and the blade cupped, a little twisted [p]"""
    nth, nr = 31, 5
    th = np.linspace(-math.radians(158), math.radians(158), nth)
    lobe = np.abs(np.cos(2.5 * th)) ** 0.8
    rout = 0.5 * (0.42 + 0.58 * lobe) * (1.0 - 0.18 * (np.abs(th) / math.pi) ** 2)
    pts = []
    for k in range(nr + 1):
        f = 0.05 + 0.95 * k / nr
        r = rout * f
        z = 0.10 * f ** 2 - 0.16 * (f ** 3) * lobe + 0.03 * np.sin(th * 3 + rng.uniform(0, 6)) * f
        pts += list(np.stack([r * np.cos(th), r * np.sin(th), z], 1))
    V = np.array(pts)
    F = []          # quads only (Acc wants one face size): a tiny inner ring instead of a centre fan
    for k in range(nr):
        a, b = k * nth, (k + 1) * nth
        F += [(a + j, a + j + 1, b + j + 1, b + j) for j in range(nth - 1)]
    tw = rng.uniform(-0.25, 0.25)
    V[:, 2] += tw * V[:, 1] * V[:, 0]
    V[:, 0] += 0.32                       # the palm sits a stalk's length out from the shoot
    return V, F


def spray_maker(prefix, leaf_fn, n_q, sz_q, L_rng, opposite=False, cull=0.0):
    """B.spray_proto with this species' leaf, count and size: a thin twig (+X) with alternate (or opposite) leaves
    lying near one plane, facing up, sizes rising to the tip [p]"""
    def proto(seed, quality):
        def make(coll):
            r = random.Random(seed)
            A = kc.Acc()
            L = r.uniform(*L_rng)
            n = n_q[quality]
            sz = sz_q[quality]
            P = [np.zeros(3)]
            side = 1
            for k in range(n):
                P.append(P[-1] + np.array([L / n, side * 0.012, -0.006 * k]))
                side = -side
            P = np.array(P)
            Vt, Ft = kc.tube(P, np.linspace(0.0032, 0.0012, len(P)), 4 if quality == 0 else 3)
            A.add(Vt, Ft, 1, tip=np.zeros(len(Vt)))
            side = 1
            for k in range(n):
                for sd in ((side, -side) if opposite else (side,)):
                    if cull and r.random() < cull:
                        continue
                    p = P[k + 1]
                    a = sd * math.radians(r.uniform(42, 70))
                    d = np.array([math.cos(a), math.sin(a), r.uniform(-0.15, 0.05)])
                    lf, lfF = leaf_fn(r)
                    M = kc.frame(p + d * 0.006, tuple(d), roll=r.uniform(-0.35, 0.35))
                    s = r.uniform(*sz) * (0.75 + 0.25 * k / max(n - 1, 1))
                    A.add(kc.xform(lf * s, M), lfF, 0, tip=np.full(len(lf), r.uniform(0.0, 1.0)))
                side = -side
            lf, lfF = leaf_fn(r)
            M = kc.frame(P[-1], (1.0, 0.0, -0.08), roll=r.uniform(-0.3, 0.3))
            A.add(kc.xform(lf * sz[1], M), lfF, 0, tip=np.ones(len(lf)))
            return A.build(f"{prefix}_spray_{seed}_{quality}", coll, [B.MATS["leaf"], B.MATS["twig"]])
        return make
    return proto


def bark(name, base, pale, dark, lichen, moss=("#3A4A1E", "#5A6A2A"), moss_foot=(0.4, 1.6), moss_cover=0.15,
         photo=None, photo_k=0.0, tile=(0.30, 1.0), grooves=0.0):
    """bark: a procedural base (base -> pale / dark mottles, lichen patches) or a photo base (kit _tex/<photo>_*,
    box-projected, tile = metres a tile across / up), optional vertical ridges, then moss: a ragged foot band of
    moss_foot m per tree plus moss patches over moss_cover of the stem (more on one side) [p]"""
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
    col = mixc(nt, ramp01(nt, n1, 0.35, 0.68), dark, base)
    col = mixc(nt, _m(nt, "MULTIPLY", ramp01(nt, n2, 0.58, 0.70), 0.6), col, pale)
    lich = ramp01(nt, fl.noise_tex(nt, pl._vmap(nt, p, (1.0, 1.0, 0.5)), 2.6, 3.0), 0.55, 0.66)
    col = mixc(nt, _m(nt, "MULTIPLY", lich, 0.55), col, lichen)
    h = _m(nt, "MULTIPLY", n3, 0.3)
    if photo:
        v = pl._map(nt, p, (1 / tile[0], 1 / tile[0], 1 / tile[1]))
        pc = pl._img(nt, os.path.join(kc.TEX, photo + "_col.png"), v, proj="BOX", blend=0.3).outputs["Color"]
        ph = pl._img(nt, os.path.join(kc.TEX, photo + "_h.png"), v, data=True, proj="BOX", blend=0.3).outputs["Color"]
        col = mixc(nt, photo_k, col, pc)
        h = _m(nt, "MULTIPLY_ADD", ph, 0.8, _m(nt, "MULTIPLY", n3, 0.1))
    if grooves:
        wv = _n(nt, "ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
        nt.links.new(pl._vmap(nt, p, (1.0, 1.0, 0.12)), wv.inputs["Vector"])
        wv.inputs["Scale"].default_value = 14.0
        wv.inputs["Distortion"].default_value = 9.0
        wv.inputs["Detail"].default_value = 3.0
        g = ramp01(nt, wv.outputs["Fac"], 0.25, 0.6)
        col = mixc(nt, _m(nt, "MULTIPLY", _m(nt, "SUBTRACT", 1.0, g), 0.6 * grooves), col, dark)
        h = _m(nt, "MULTIPLY_ADD", g, grooves, h)
    # moss: foot band + patches, more on one side (the wetter side of the stem) [p]
    fh = _m(nt, "MULTIPLY_ADD", _m(nt, "MULTIPLY_ADD", oi.outputs["Random"], 0.5, _m(nt, "MULTIPLY", tid, 0.5)),
            moss_foot[1] - moss_foot[0], moss_foot[0])
    fe = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", fl.noise_tex(nt, pl._vmap(nt, p, (2.0, 2.0, 0.6)), 3.0, 3.0), 0.5), 1.2, fh)
    foot = ramp01(nt, _m(nt, "SUBTRACT", zl, fe), 0.15, -0.15)
    nrm = _n(nt, "ShaderNodeNewGeometry").outputs["Normal"]
    sep = _n(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(nrm, sep.inputs[0])
    side = _m(nt, "MULTIPLY_ADD", sep.outputs["Y"], 0.25, 0.5)
    pat = ramp01(nt, _m(nt, "ADD", fl.noise_tex(nt, pl._vmap(nt, p, (1.6, 1.6, 0.4)), 1.8, 4.0), _m(nt, "MULTIPLY", side, 0.3)),
                 0.95 - moss_cover, 1.05 - moss_cover)
    mk = _m(nt, "MAXIMUM", foot, pat)
    mcol = mixc(nt, ramp01(nt, n3, 0.3, 0.7), moss[0], moss[1])
    col = mixc(nt, _m(nt, "MULTIPLY", mk, 0.9), col, mcol)
    h = _m(nt, "MULTIPLY_ADD", mk, 0.5, h)
    pl._finish(nt, bs, col, h, 0.35, 0.008)
    bs.inputs["Roughness"].default_value = 0.72
    bs.inputs["Specular IOR Level"].default_value = 0.3
    return m


def build(variants, name, var, lod):
    """beech.build on this species' variant table (the module globals it reads are swapped in, then restored)"""
    keep = B.VARIANTS
    B.VARIANTS = variants
    try:
        return B.build(name, var, lod)
    finally:
        B.VARIANTS = keep


def preview(H):
    """the kit preview, scaled to a tree of about H m (beech's layout scaled) [p]"""
    k = H / 22.0
    return dict(
        hero=[("A", -7.5 * k * 1.4, 0.0), ("B", 1.0 * k * 1.4, 2.5 * k), ("C", 7.5 * k * 1.4, -0.5), ("D", -2.5 * k, -6.0 * k),
              ("D", 3.4 * k, -7.5 * k)],
        back=[("A", 1, -14 * k, 16 * k), ("C", 1, 11 * k, 18 * k), ("B", 1, -3 * k, 26 * k), ("C", 2, -22 * k, 34 * k),
              ("A", 2, 6 * k, 40 * k), ("A", 2, 20 * k, 31 * k), ("C", 2, -9 * k, 48 * k), ("B", 2, 14 * k, 52 * k)]
             + [("ACAB"[i % 4], 2, (-55 + 7 * i + 3 * ((i * 7) % 3)) * k, (60 + 8 * ((i * 5) % 3)) * k) for i in range(17)],
        game=dict(loc=(0.0, -24.0 * k, 1.6), target=(0.0, 0.0, 9.0 * k), lens=24.0, size=(1600, 1200)),
        close=dict(loc=(2.6 * k, -4.6 * k, 1.5), target=(0.5 * k, 1.5 * k, 4.5 * k), lens=20.0, size=(900, 1200)),
        fog=0.004, far=0.012,
    )
