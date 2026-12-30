"""Shared helpers for the fungi-mushroom-builder (run inside Blender's Python: bpy + numpy).

Grown from Art/finds3d/build_m1.py (the M1 golden chanterelle, 26 Oct 2026). `grid_faces`, `lathe`, `vnoise3`,
`voronoi_f1` and the blur are copied from it as text; the funnel shape with its default parameters rebuilds M1 exactly.
Nothing here is a fungus fact: every shape number lives in a shape module or the plan, and every plan number has a source.

Part ids per face row (as M1): 0 stem, 1 underside (gills / pores / teeth), 2 cap top, 3 foot.
"""
import math
import os
import random

import bpy
import numpy as np

PART_KEYS = ["stem", "under", "top", "foot"]


# ------------------------------------------------------------------ geometry (copied from build_m1.py / crisp_forest.py:244-274)
def grid_faces(rows, cols, wrap):
    i = np.arange(rows - 1)[:, None]
    k = np.arange(cols if wrap else cols - 1)[None, :]
    k1 = (k + 1) % cols
    return np.stack([i * cols + k, i * cols + k1, (i + 1) * cols + k1, (i + 1) * cols + k], -1).reshape(-1, 4)


def lathe(r, z, segs, warp=None, theta=None):
    """theta=None: full turn (wraps, as M1). theta=(a, b): open sheet from a to b (shelves), segs points inclusive."""
    r = np.maximum(np.asarray(r, float), 1e-4)
    z = np.asarray(z, float)
    wrap = theta is None
    th = np.linspace(0, 2 * np.pi, segs, endpoint=False) if wrap else np.linspace(theta[0], theta[1], segs)
    X = r[:, None] * np.cos(th)[None, :]
    Y = r[:, None] * np.sin(th)[None, :]
    Z = z[:, None] + 0 * th[None, :]
    if warp:
        X, Y, Z = warp(X, Y, Z, th[None, :], r[:, None], z[:, None])
    return np.stack([X, Y, Z], -1).reshape(-1, 3), grid_faces(len(r), segs, wrap)


def profile_arc(prof, v_w=None):
    """seg_len = real arc length per profile segment; ARC = texture v at each profile point (0..1). v_w (optional, one
    weight per part id [stem, under, top, foot]) gives a part more texture rows than its arc length (e.g. the tall inkcap
    cap: square texels instead of 4:1 stretched ones). None = by arc length (M1)."""
    pr = np.array([[p[0], p[1]] for p in prof], float)
    seg_len = np.hypot(*np.diff(pr, axis=0).T)
    w_len = seg_len if not v_w else seg_len * np.array([v_w[p[2]] for p in prof[1:]], float)
    return pr, seg_len, np.concatenate([[0], np.cumsum(w_len)]) / w_len.sum()


def build_geom(shape):
    """shape: dict from a shape module's build(): prof [(r, z, part)], segs, warp, theta."""
    prof, segs = shape["prof"], shape.get("segs", 64)
    rr = np.array([p[0] for p in prof])
    zz = np.array([p[1] for p in prof])
    part = np.array([p[2] for p in prof])
    V, F = lathe(rr, zz, segs, shape.get("warp"), shape.get("theta"))
    cols = segs if shape.get("theta") is None else segs - 1
    mi = np.repeat(part[1:], cols).astype(np.int32)  # a face row takes the part of its upper profile point
    return V, F, mi


def make_object(name_prefix, V, F, MI, prof, segs, wrap=True, subsurf=1, weld_normals=False, v_w=None):
    """Mesh with M1's UVs (u round, v down the profile arc), subsurf, split into part objects. Returns {part_key: obj}.
    weld_normals: give every part the smooth normals of the whole mesh, so the seams between parts (stem / underside)
    shade as one continuous surface (off for the M1 golden, which must stay byte-exact)."""
    sc = bpy.context.scene
    _, seg_len, ARC = profile_arc(prof, v_w)
    me = bpy.data.meshes.new(name_prefix)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    nf = len(F)
    me.loops.add(nf * 4)
    me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32))
    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", np.arange(0, nf * 4, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("material_index", MI)
    me.polygons.foreach_set("use_smooth", np.ones(nf, bool))
    uv = me.uv_layers.new(name="st")
    row = F // segs
    col = F % segs
    if wrap:
        ucol = col.astype(float) / segs
        for fi in range(nf):
            if col[fi, 0] == segs - 1:   # the face that wraps: its k1 corners sit at u = 1 (as M1)
                ucol[fi, 1] = ucol[fi, 2] = 1.0
    else:
        ucol = col.astype(float) / (segs - 1)
    uvs = np.stack([ucol, ARC[row]], -1).reshape(-1, 2)
    uv.data.foreach_set("uv", uvs.astype(np.float32).ravel())
    me.update()
    for k in PART_KEYS:
        me.materials.append(bpy.data.materials.new(f"{name_prefix}_{k}_mat"))
    ob = bpy.data.objects.new(name_prefix, me)
    sc.collection.objects.link(ob)
    if subsurf:
        md = ob.modifiers.new("subsurf", "SUBSURF")
        md.levels = md.render_levels = subsurf
    for o in sc.objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    if subsurf:
        bpy.ops.object.modifier_apply(modifier="subsurf")
    if weld_normals:
        n0 = len(ob.data.vertices)
        co0 = np.empty(n0 * 3)
        ob.data.vertices.foreach_get("co", co0)
        vn0 = np.empty(n0 * 3)
        ob.data.vertices.foreach_get("normal", vn0)
        whole = {tuple(np.round(c, 6)): tuple(v) for c, v in zip(co0.reshape(-1, 3), vn0.reshape(-1, 3))}
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="MATERIAL")
    bpy.ops.object.mode_set(mode="OBJECT")
    parts = {}
    for o in list(sc.collection.objects):
        if o.type != "MESH" or not len(o.data.polygons):
            continue
        keep = o.data.materials[o.data.polygons[0].material_index]
        name = keep.name.replace("_mat", "")
        o.name = o.data.name = name
        o.data.materials.clear()
        o.data.materials.append(keep)
        parts[name.split("_")[-1]] = o
    if weld_normals:
        for o in parts.values():
            n = len(o.data.vertices)
            co = np.empty(n * 3)
            o.data.vertices.foreach_get("co", co)
            own = np.empty(n * 3)
            o.data.vertices.foreach_get("normal", own)
            nn = [whole.get(tuple(np.round(c, 6)), tuple(v)) for c, v in zip(co.reshape(-1, 3), own.reshape(-1, 3))]
            o.data.normals_split_custom_set_from_vertices(nn)
    return parts


def tri_count(parts):
    return {k: sum(len(p.vertices) - 2 for p in o.data.polygons) for k, o in parts.items()}


def export_usdz(path):
    """Same form as m1_chanterelle.usdz: root Xform, one Xform+Mesh per part, triangles, st UVs, normals, Y up, no
    materials (the game tints from its own colours)."""
    for o in bpy.context.scene.collection.objects:
        o.select_set(o.type == "MESH")
    bpy.ops.wm.usd_export(filepath=path, selected_objects_only=False, export_materials=False, export_uvmaps=True,
                          export_normals=True, export_textures_mode="NEW", convert_orientation=True,
                          export_global_forward_selection="NEGATIVE_Z", export_global_up_selection="Y",
                          export_animation=False, triangulate_meshes=True, export_lights=False, export_cameras=False)


# ------------------------------------------------------------------ noise (copied from build_m1.py)
def vnoise3(P, scale, seed, octaves=1):
    rs = np.random.RandomState(seed)
    tab = rs.rand(256)
    perm = rs.permutation(256)
    out = np.zeros(len(P))
    amp, tot, sc_ = 1.0, 0.0, scale
    for _ in range(octaves):
        Q = P * sc_
        i = np.floor(Q).astype(np.int64)
        f = Q - i
        f = f * f * (3 - 2 * f)
        acc = np.zeros(len(P))
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    h = perm[(perm[(perm[(i[:, 0] + dx) & 255] + i[:, 1] + dy) & 255] + i[:, 2] + dz) & 255]
                    w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                    acc += w * tab[h]
        out += amp * acc
        tot += amp
        amp *= 0.5
        sc_ *= 2
    return out / tot


def voronoi_f1(P, scale, seed, randomness=0.9):
    rs = np.random.RandomState(seed)
    jit = rs.rand(4096, 3)
    Q = P * scale
    i = np.floor(Q).astype(np.int64)
    best = np.full(len(P), 9.0)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + np.array([dx, dy, dz])
                h = ((c[:, 0] * 73856093) ^ (c[:, 1] * 19349663) ^ (c[:, 2] * 83492791)) & 4095
                pt = c + 0.5 + (jit[h] - 0.5) * randomness
                best = np.minimum(best, np.linalg.norm(Q - pt, axis=1))
    return best


def voronoi_near(P, scale, seed, randomness=1.0):
    """Nearest jittered feature point: (offset P*scale - point, in cell units; a 0..1 random per cell)."""
    rs = np.random.RandomState(seed)
    jit = rs.rand(4096, 3)
    tab = rs.rand(4096)
    Q = P * scale
    i = np.floor(Q).astype(np.int64)
    best = np.full(len(P), 9.0)
    off = np.zeros_like(Q)
    cid = np.zeros(len(P))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + np.array([dx, dy, dz])
                h = ((c[:, 0] * 73856093) ^ (c[:, 1] * 19349663) ^ (c[:, 2] * 83492791)) & 4095
                d = Q - (c + 0.5 + (jit[h] - 0.5) * randomness)
                dd = np.linalg.norm(d, axis=1)
                b = dd < best
                best[b], off[b], cid[b] = dd[b], d[b], tab[h[b]]
    return off, cid


def gblur(a, r, wrap_u=True):
    k = int(3 * r + 0.5)
    w = np.exp(-0.5 * (np.arange(-k, k + 1) / r) ** 2)
    w /= w.sum()
    if wrap_u:
        a = sum(wi * np.roll(a, i - k, 1) for i, wi in enumerate(w))
    else:
        p_ = np.pad(a, [(0, 0), (k, k)], mode="edge")
        a = sum(wi * p_[:, i:i + a.shape[1]] for i, wi in enumerate(w))
    p_ = np.pad(a, [(k, k), (0, 0)], mode="edge")
    return sum(wi * p_[i:i + a.shape[0]] for i, wi in enumerate(w))


# ------------------------------------------------------------------ underside relief patterns (height 0..1)
def underside_pattern(kind, P, ang, radial_t, n, fork=False, wob_seed=12, straight_inner=False, fork_start=0.45, cross=0.0,
                      tiers=1, gill_pow=6, gill_wob=0.5, lam_ends=None, fork2=None, jitter=0.0, fork_stagger=None,
                      depth_var=0.0, cross_n=10, cross_start=0.62, cross_cells=False, ridge_wob=None,
                      gill_fork=None, gill_cross=None):
    """kind: false_gills (M1 chanterelle ridges), gills (blades + short lamellulae), pores, teeth, none.
    n: blade/ridge parameter as M1 (crests round the cap = 2n, because of |sin|). radial_t: 0 at stem, 1 at rim.
    straight_inner: waviness fades in from mid-radius (ridges straight near the stem, sinuous toward the rim).
    fork_start: radial_t where Y forks begin. Defaults (False, 0.45) rebuild M1 exactly."""
    if kind == "none" or n <= 0:
        return np.zeros(len(P))
    wob = vnoise3(P, 9.0, wob_seed, octaves=2)
    if straight_inner:
        wt = np.clip((radial_t - 0.4) / 0.4, 0, 1)
        wob = wob * wt * wt * (3 - 2 * wt)
    # ridge_wob: sideways sway of false-gill ridges (radians of noise); None = M1's 0.5, which at n ~14 turns the folds
    # into a maze of sideways loops (littlefoot round 1 myco: ridges should run radially) [p]
    a = ang + (gill_wob if kind == "gills" else (0.5 if ridge_wob is None else ridge_wob)) * wob
    if kind == "false_gills":
        if jitter:   # uneven fold spacing and width: a slow angular warp of about +-jitter of a rim crest, varying round the
            # cap and a little along the radius (Pacific golden round 1, both critics: "perfectly regular comb") [p]; off by default
            q_ = np.stack([np.cos(ang) * n / 5, np.sin(ang) * n / 5, radial_t * 1.2], -1)
            a = a + jitter * np.pi / (2 * n) * 2 * (vnoise3(q_, 1.0, wob_seed + 9) - 0.5)
        r = np.abs(np.sin(n * a)) ** 0.5
        if fork and fork2 and fork_stagger:
            # fork_stagger [s1, s2, w] (Pacific golden round 2 myco: forks evenly at one radius read as fluting): each fold
            # forks at its own hashed radius, level 1 in fork2[0] +- s1, level 2 from fork2[1] - s2 to fork2[1] + s2 (after
            # level 1 is done), over w. Blending is per fold cell, and both patterns are 0 at the cell edges, so the map
            # stays continuous; the rim still ends at 4n crests (sourced spacing). depth_var: fold height down to 1 - depth_var
            # per fold [p]; off by default
            s1_, s2_, w_ = fork_stagger

            def hsh(i, k):
                return np.modf(np.abs(np.sin(i * 12.9898 + k * 7.13 + 4.1) * 43758.5453))[0]

            def sm(x):
                x = np.clip(x, 0, 1)
                return x * x * (3 - 2 * x)
            i0, i1, i2 = np.floor(n / 2 * a / np.pi), np.floor(n * a / np.pi), np.floor(2 * n * a / np.pi)
            r0 = np.abs(np.sin(n / 2 * a)) ** 0.5 * (1 - depth_var * hsh(i0, 1))
            r1 = np.abs(np.sin(n * a)) ** 0.5 * (1 - depth_var * hsh(i1, 2))
            r2 = np.abs(np.sin(2 * n * a)) ** 0.5 * (1 - 0.3 * depth_var * hsh(i2, 3))   # rim folds vary less: at ~6 px
            # apart a shallow fold blurs into its neighbour's shoulder and the sourced rim spacing would read low
            f1 = sm((radial_t - (fork2[0] + s1_ * (2 * hsh(i0, 4) - 1))) / w_)
            f2 = sm((radial_t - (fork2[1] + s2_ * (2 * hsh(i1, 5) - 1))) / w_)
            r = (1 - f2) * ((1 - f1) * r0 + f1 * r1) + f2 * r2
        elif fork and fork2:   # two fork levels [t1, t2]: n/2 primaries at the stem fork to n by t1 and to 2n by t2, so the
            # crests at the rim stay 4n (the sourced spacing) with half as many folds near the stem (S3 "tending to fork
            # towards the margins"; Pacific golden round 1 myco: forks 1-2x in the outer part) [p]; off by default
            t1_ = np.clip((radial_t - fork2[0]) / 0.2, 0, 1)
            t1_ = t1_ * t1_ * (3 - 2 * t1_)
            t2_ = np.clip((radial_t - fork2[1]) / 0.2, 0, 1)
            t2_ = t2_ * t2_ * (3 - 2 * t2_)
            r = (1 - t1_) * np.abs(np.sin(n / 2 * a)) ** 0.5 + t1_ * ((1 - t2_) * r + t2_ * np.abs(np.sin(2 * n * a)) ** 0.5)
        elif fork:   # each crest splits in two toward the rim (Y forks), crossover at mid-radius
            t = np.clip((radial_t - fork_start) / 0.25, 0, 1)
            t = t * t * (3 - 2 * t)
            r = (1 - t) * r + t * np.abs(np.sin(2 * n * a)) ** 0.5
        if cross:  # short anastomosing cross-veins between ridges in the outer third (S9 "forked veins that later join up")
            if cross_cells:   # one short vein per gap between neighbouring folds, each at its own radius (Pacific golden
                # round 2 myco: "short, shallow cross-ridges between neighbours near the rim"); cells centred on the
                # valleys, so a vein never runs past the folds either side [p]; off by default
                ci = np.floor(2 * n * a / np.pi + 0.5)
                hc = np.modf(np.abs(np.sin(ci * 78.233 + 1.3) * 43758.5453))[0]
                s = radial_t * cross_n + 3.0 * hc
                g = (np.modf(np.abs(np.sin(ci * 39.346 + np.round(s) * 11.135) * 23421.631))[0] < 0.5).astype(float)
            else:
                s = radial_t * cross_n + 1.5 * vnoise3(P, 6.0, wob_seed + 5)
                g = np.clip((vnoise3(P, 10.0, wob_seed + 6) - 0.55) / 0.15, 0, 1)
            line = np.clip(1 - np.abs(s - np.round(s)) / 0.12, 0, 1)
            r = np.maximum(r, cross * line * g * np.clip((radial_t - cross_start) / 0.1, 0, 1))
        return r
    if kind == "gills":
        if tiers > 1 and lam_ends:
            # lam_ends [t1, t2, jitter, ramp]: each short gill (lamellula) starts at its own radius (hashed per gill, so
            # the inner ends are staggered and readable), tier 1 near t1, tier 2 near t2 (oyster round 2 myco: "short
            # gills frequent", ends at ~1/3 and ~2/3 of the radius) [p]; off by default (every earlier species unchanged)
            t1_, t2_, jit_, rp_ = lam_ends
            g = gill_pow
            out = np.abs(np.sin(n * a)) ** g
            i1 = np.floor((n * a + np.pi / 2) / np.pi)
            h1 = np.modf(np.abs(np.sin(i1 * 12.9898 + 4.1) * 43758.5453))[0]
            m1 = np.clip((radial_t - (t1_ + jit_ * (2 * h1 - 1))) / rp_, 0, 1)
            lam1 = 0.92 * np.abs(np.sin(n * a + np.pi / 2)) ** g * m1 * m1 * (3 - 2 * m1)
            if gill_fork:
                # gill_fork [share, t_join, jitter] (bitter oyster round 1 myco: S2 "often forked"): that share of the
                # tier-1 short gills do not start free but branch off a neighbouring full gill at t_join (+- jitter),
                # swinging over to their own slot within 0.18 of the radius: a Y fork [p]; off by default
                fs_, tj_, fj_ = gill_fork
                v_ = n * a - i1 * np.pi                    # offset from this short gill's slot; full gills at +-pi/2
                hk_ = lambda k: np.modf(np.abs(np.sin(i1 * 12.9898 + k * 7.13 + 4.1) * 43758.5453))[0]
                side_ = np.where(hk_(7) < 0.5, -1.0, 1.0)
                mf_ = np.clip((radial_t - (tj_ + fj_ * (2 * hk_(8) - 1))) / 0.18, 0, 1)
                c_ = side_ * np.pi / 2 * (1 - mf_ * mf_ * (3 - 2 * mf_))
                br_ = 0.92 * np.cos(np.clip(v_ - c_, -np.pi / 2, np.pi / 2)) ** g
                lam1 = np.where(hk_(6) < fs_, br_, lam1)
            out = np.maximum(out, lam1)
            if tiers > 2:
                # tier 2 sits between each full gill and its tier-1 neighbour: |sin(2 n a)| crests at n a = pi/4 + k pi/2
                # (the older tiers > 2 term below, sin(2 n a + pi/2), lands on the existing crests and adds none)
                i2 = np.floor(2 * n * a / np.pi)
                h2 = np.modf(np.abs(np.sin(i2 * 7.233 + 1.7) * 23421.631))[0]
                m2 = np.clip((radial_t - (t2_ + jit_ * (2 * h2 - 1))) / rp_, 0, 1)
                out = np.maximum(out, 0.85 * np.abs(np.sin(2 * n * a)) ** (2 * g) * m2 * m2 * (3 - 2 * m2))
            if gill_cross:
                # gill_cross [k, rows, t_lo, t_hi] (bitter oyster round 1 myco: S2 "with cross-veins", S6 "strong cross
                # veins"): low bridging veins across each gap between full gills, about half of rows radii per gap
                # (hashed), from t_lo out to t_hi, strongest toward the stem [p]; off by default
                k_, rows_, tlo_, thi_ = gill_cross
                ci_ = np.round(n * a / np.pi)
                hc_ = np.modf(np.abs(np.sin(ci_ * 78.233 + 1.3) * 43758.5453))[0]
                s_ = radial_t * rows_ + 3.0 * hc_
                gt_ = (np.modf(np.abs(np.sin(ci_ * 39.346 + np.round(s_) * 11.135) * 23421.631))[0] < 0.5).astype(float)
                ln_ = np.clip(1 - np.abs(s_ - np.round(s_)) / 0.14, 0, 1)
                wt_ = np.clip((radial_t - tlo_) / 0.05, 0, 1) * np.clip((thi_ - radial_t) / 0.2, 0, 1) * (1 - 0.5 * radial_t)
                out = np.maximum(out, k_ * ln_ * ln_ * (3 - 2 * ln_) * gt_ * wt_)
            return out
        if tiers > 1:   # full gills + lamellulae tiers starting further out, each ending at its own radius [p]
            g = gill_pow
            lam = vnoise3(P, 23.0, wob_seed + 9)
            out = np.abs(np.sin(n * a)) ** g
            t1 = np.clip((radial_t - (0.42 + 0.12 * lam)) / 0.08, 0, 1)
            out = np.maximum(out, np.abs(np.sin(n * a + np.pi / 2)) ** g * t1)
            if tiers > 2:
                t2 = np.clip((radial_t - (0.68 + 0.1 * lam)) / 0.06, 0, 1)
                out = np.maximum(out, np.abs(np.sin(2 * n * a + np.pi / 2)) ** (2 * g) * t2)
            return out
        full = np.abs(np.sin(n * a)) ** 6           # thin blades
        half = np.abs(np.sin(n * a + np.pi / 2)) ** 6
        outer = np.clip((radial_t - 0.5) / 0.15, 0, 1)
        return np.maximum(full, half * outer)       # lamellulae only in the outer half
    if kind == "pores":
        return np.clip(voronoi_f1(P, n, 21, 1.0) * 1.6, 0, 1)        # cell walls high, tubes low
    if kind == "teeth":
        return np.clip(1 - voronoi_f1(P, n, 22, 0.8) * 2.2, 0, 1) ** 2  # spines high
    raise ValueError(kind)


def crest_count(row, prominence=0.3):
    """Local maxima of a 1D (wrapping) signal, ignoring bumps smaller than `prominence` x the row's range."""
    row = np.asarray(row, float)
    k = np.array([0.25, 0.5, 0.25])
    s = sum(ki * np.roll(row, i - 1) for i, ki in enumerate(k))
    lo, hi = s.min(), s.max()
    if hi - lo < 1e-9:
        return 0
    th = lo + prominence * (hi - lo)
    up = (s > np.roll(s, 1)) & (s >= np.roll(s, -1)) & (s > th)
    return int(up.sum())


# ------------------------------------------------------------------ PNGs (M1 form: RGBA, Non-Color, rows bottom-up = v up)
def save_png(path, gray_or_rgb, w, h):
    a = np.asarray(gray_or_rgb, np.float32).reshape(h * w, -1)
    if a.shape[1] == 1:
        a = np.repeat(a, 3, 1)
    rgba = np.concatenate([a[:, :3], np.ones((len(a), 1), np.float32)], 1)
    img = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    img.alpha_mode = "STRAIGHT"
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(np.clip(rgba, 0, 1).ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def load_png(path):
    """-> float array (h, w, 4), rows bottom-up as Blender stores them."""
    img = bpy.data.images.load(path, check_existing=False)
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)


def hexc(h):
    """'#RRGGBB' (sRGB) -> linear RGB floats."""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def seed_of(text):
    return sum(map(ord, text))


def rng(seed):
    return random.Random(seed)


def deg(x):
    return math.radians(x)


def voronoi_f12(P, scale, seed, randomness=1.0):
    """F1, F2 distances and a 0..1 random value of the nearest cell (cracked-cell patterns: scales, plates)."""
    rs = np.random.RandomState(seed)
    jit = rs.rand(4096, 3)
    val = rs.rand(4096)
    Q = P * scale
    i = np.floor(Q).astype(np.int64)
    f1 = np.full(len(P), 9.0)
    f2 = np.full(len(P), 9.0)
    cid = np.zeros(len(P))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + np.array([dx, dy, dz])
                h = ((c[:, 0] * 73856093) ^ (c[:, 1] * 19349663) ^ (c[:, 2] * 83492791)) & 4095
                d = np.linalg.norm(Q - (c + 0.5 + (jit[h] - 0.5) * randomness), axis=1)
                nearer = d < f1
                f2 = np.where(nearer, f1, np.minimum(f2, d))
                cid = np.where(nearer, val[h], cid)
                f1 = np.where(nearer, d, f1)
    return f1, f2, cid
