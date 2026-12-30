"""Odd form (fruit bodies that are not cap-on-stem mushrooms: pin moulds, bird's nests, truffles). NOT PROVEN.
First species: dung cannon (Pilobolus crystallinus), 29 Oct 2026. Grown from funnel.py: the same lathe contract
(prof [(r, z, part)], segs, warp), the same stem drawing choices (bend / bend_dir_deg / taper / irreg / stem_rows,
Luke's chanterelle corrections: no ruler-straight stem) through _lib.bent_stem_warp, and the same part ids
(0 stem, 1 underside, 2 top, 3 foot), so build.py, check.py and lights.py treat it like any other shape.

The body is a stack from the foot up. Sizes are ratios to the head ("cap") diameter, set by plan.py from the
profile's sourced ranges; everything else is a drawing choice [p]:
  stem_len_over_cap  foot to the top of the stem part (with a swell: to the top of the swell). 0 = no stem (truffle)
  stem_w_over_cap    stalk width below the swell
  swell_h_over_cap   optional swollen part at the stalk top (pin moulds: the subsporangial vesicle), its height
  swell_w_over_cap   its widest width; swell_peak (0..1) where it is widest, swell_p (2 = ellipse, higher = fuller),
                     swell_p_lo (lower arc; < 2 tapers into the stalk like a pear)
  neck               radius where the swell meets the head, x head radius [p]
  cap_h_over_cap     head height / head diameter (capsule, ball, goblet) [p unless sourced]
  head_p             superellipse exponent of the head's dome (2 = round, < 2 pointed, > 2 boxy) [p]
  under_drop         how far the head's underside rim hangs below the neck, x head height [p]
  cup                0 = closed head; > 0 = open goblet (bird's nest): inner wall depth x head height, the inside is the
                       'under' part (it takes the hymenium / inside colours), wall thickness cup_wall x head radius
  lumps              truffle-like lumpy surface on the head (radial bumps, x head radius) [p]; with no stem the whole
                       ball is knobbly (_ball: ball_eq, ball_foot, ball_flat, ball_n_lo / ball_n_hi) [p]
  foot_r             foot (base) radius x stem radius [p]
  neck_h             optional waist between the swell and the head: a short neck of radius `neck` over the top
                       neck_h x head height of the stem part (pin moulds: the constriction the sporangium sits on);
                       0 = none (the swell domes straight into the head) [p]
  pole_fix           a tiny last ring at the head apex: no pucker / texture starburst at the pole [p]
cap_d_units: head diameter in model units; plan.py sets it so the whole body is about 1 unit tall (the noise and
dent scales in build.py are tuned for a ~1 unit model) and uses the same number for cm_per_unit.
"""
import numpy as np

from shapes._lib import bent_stem_warp, phases

NAME = "odd_form"
PROVEN = False
DEFAULTS = dict(stem_len_over_cap=2.0, stem_w_over_cap=0.3, swell_h_over_cap=0.0, swell_w_over_cap=0.0,
                swell_peak=0.55, swell_p=2.0, swell_p_lo=None, neck=0.75, cap_h_over_cap=0.7, head_p=2.0, under_drop=0.15,
                cup=0.0, cup_wall=0.12, neck_h=0.0, pole_fix=False, lumps=0.0, foot_r=1.1, cap_d_units=0.3, n=0, under_kind="none", segs=48,
                bend=0.0, bend_dir_deg=0.0, taper=0.0, irreg=0.0, stem_rows=0, stem_n=7, swell_n=9, head_n=9)


def _swell(r0, Rw, neck_r, z0, z1, peak, p, n, p_lo=None):
    """Points up a swollen part from the stalk radius r0 (at z0) through its widest Rw (at peak) to neck_r (at z1):
    two superellipse quarter-arcs, so it joins the stalk and the neck without a kink. p_lo (< p): the lower arc
    tapers into the stalk like a pear / teardrop instead of sitting on it like a bubble [p]."""
    p_lo = p_lo or p
    pts = []
    zp = z0 + peak * (z1 - z0)
    for t in np.linspace(0, 1, n)[1:]:
        z = z0 + t * (z1 - z0)
        if z <= zp:
            s = (zp - z) / max(zp - z0, 1e-9)
            r = r0 + (Rw - r0) * max(1 - s ** p_lo, 0) ** (1 / p_lo)
        else:
            s = (z - zp) / max(z1 - zp, 1e-9)
            r = neck_r + (Rw - neck_r) * max(1 - s ** p, 0) ** (1 / p)
        pts.append((float(r), float(z), 0))
    return pts


def _ball(q, seed, D, R, Hh):
    """No stem (truffles, wine-colored pogie 30 Oct 2026): one closed superellipsoid ball, Hh tall (cap_h_over_cap = the
    whole body's height / width), its equator at ball_eq x Hh (a little below the middle: it sits, it does not balance).
    Parts: a small contact patch at the bottom pole (foot, ball_foot x R across: soil sits there), the lower half
    (under: same skin; there is no hymenium outside), the upper half (top). lumps = an irregular, knobbly surface over
    the whole ball (S2-type "globose or irregular"), from the direction round the ball centre, so it has no seam or
    pole star; ball_flat flattens the resting side a little. All drawing choices [p]."""
    e = q["head_p"]
    zr = q.get("ball_eq", 0.45) * Hh
    hu, hl = Hh - zr, zr
    nl, nu = q.get("ball_n_lo", 10), q.get("ball_n_hi", 12)
    pf = q.get("ball_foot", 0.3)                               # contact patch radius x R
    prof = [(0.0, 0.0, 3)]
    phis = np.linspace(-np.pi / 2, 0, nl + 1)[1:]
    for i, phi in enumerate(phis):                             # bottom pole -> equator
        c, s_ = np.cos(phi), np.sin(phi)
        r = R * abs(c) ** (2 / e)
        z = zr - hl * abs(s_) ** (2 / e)
        part = 3 if r < pf * R * 1.0001 or i == 0 else 1
        prof.append((float(r), float(z), part))
    for phi in np.linspace(0, np.pi / 2, nu + 1)[1:]:          # equator -> apex
        c, s_ = np.cos(phi), np.sin(phi)
        prof.append((float(R * c ** (2 / e)), float(zr + hu * s_ ** (2 / e)), 2))
    prof[-1] = (0.0, prof[-1][1], 2)
    if q["pole_fix"]:
        prof.insert(len(prof) - 1, (float(0.04 * R), float(prof[-1][1] - 0.0008 * Hh), 2))
    ph = phases(seed, 6)
    lk, fl = q["lumps"], q.get("ball_flat", 0.0)
    rng = np.random.default_rng(seed)
    dirs = rng.normal(size=(6, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    freq = [2.0, 2.6, 3.3, 4.1, 5.2, 6.5]
    amp = [0.30, 0.22, 0.17, 0.13, 0.10, 0.08]

    def warp(X, Y, Z, th, rad, z):
        dx, dy, dz = X, Y, Z - zr
        n_ = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
        u = np.stack([dx / n_, dy / n_, dz / n_], -1)
        k = np.ones_like(n_)
        if lk:
            k = k + lk * sum(a_ * np.sin(f_ * 2.0 * (u @ d_) + p_) for a_, f_, d_, p_ in zip(amp, freq, dirs, ph))
        Zn = zr + dz * k
        if fl:   # resting side pressed a little flat (the bottom half only) [p]
            Zn = np.where(Zn < zr, Zn + fl * (zr - Zn) ** 2 / max(zr, 1e-9), Zn)
        return X * k, Y * k, Zn
    return dict(prof=prof, segs=q["segs"], warp=warp, theta=None, under_kind=q["under_kind"], n=q["n"], fork=False,
                gill_start_t=0.0, cap_d_units=D, phases=ph[:3], params=q, z_rim=zr, swell=None)


def _goblet(q, seed, D, R, Hh):
    """No stem + cup (bird's nests, dung-loving bird's nest 30 Oct 2026): the whole fruit body is one goblet / inverted
    cone, Hh tall (cap_h_over_cap = whole height / mouth width, plan.py from a cited "<a>-<b> mm tall"), narrowing to a
    small base (S3-type "inverted cones"; no separate stem). Parts: foot = the small base patch (soil sits there), top =
    the outside wall and the rim lip (the peridium, cap hexes), under = the inside wall and floor (the hymenium hexes:
    S1 "inner surface ... dark brown to black"). eggs [count, diameter units, flatness]: lens-shaped peridioles lying
    on the inside floor (plan.py from the cited egg size), returned as extra meshes for the under part. Drawing choices
    [p]: goblet_base (base radius x R), goblet_pow (> 1: narrow foot, flaring upper half), rim_flare (lip bends
    outward, x R), cup (cavity depth x Hh), cup_wall (wall thickness x R), lean (top offset x Hh), rim_wav (uneven
    rim), irreg (uneven wall), goblet_n / inner_n rows. The same warp moves the eggs, so they stay on the floor."""
    rb, pw = q.get("goblet_base", 0.18) * R, q.get("goblet_pow", 1.3)
    fl, w = q.get("rim_flare", 0.06) * R, q["cup_wall"] * R
    n_o, n_i = q.get("goblet_n", 12), q.get("inner_n", 8)

    fh_, fk_ = q.get("flare_h"), q.get("flare_k", 1.15)

    def r_out(t):
        if fh_:   # bird's nest round 2 myco (S1 "goblet-shaped", R1 flared lips): a bowl that rises quickly from a short
            # base to an upright wall (goblet_pow < 1), then the top flare_h share of the height turns out to the mouth,
            # flare_k x the wall just below it [p]; None = the old trumpet profile
            t1_, rw_ = 1.0 - fh_, R / fk_
            s_ = np.clip((t - t1_) / fh_, 0, 1)
            c1_ = (rw_ - rb) * pw / t1_                        # wall slope at the flare start: no kink there
            return np.where(t < t1_, rb + (rw_ - rb) * np.clip(t / t1_, 0, 1) ** pw,
                            rw_ + c1_ * (t - t1_) + (R - rw_ - c1_ * fh_) * s_ ** 2.5)
        lip = fl * np.clip((t - 0.82) / 0.18, 0, 1) ** 2
        return rb + (R - rb - fl) * t ** pw + lip

    prof = [(0.0, 0.0, 3), (0.55 * rb, 0.006 * Hh, 3), (0.9 * rb, 0.025 * Hh, 3)]
    for t in np.linspace(0.05, 1.0, n_o):                     # outside wall, base -> rim
        prof.append((float(r_out(t)), float(t * Hh), 2))
    ro = r_out(1.0)
    if fh_:   # rounded lip turned outward: a half-round roll over the wall thickness (round 2 realism: no knife rim) [p]
        prof += [(float(ro + 0.12 * w), float(Hh + 0.3 * w), 2), (float(ro - 0.3 * w), float(Hh + 0.55 * w), 2),
                 (float(ro - 0.8 * w), float(Hh + 0.3 * w), 1)]
    else:
        prof += [(float(ro - 0.35 * w), float(Hh + 0.22 * w), 2),   # rounded rim lip
                 (float(ro - 0.8 * w), float(Hh + 0.1 * w), 1)]
    zf = Hh * (1 - q["cup"])
    for t in np.linspace(0.06, 1.0, n_i):                     # inside wall, rim -> floor
        z = Hh - t * (Hh - zf)
        prof.append((float(max(r_out(z / Hh) - w, 0.02 * R)), float(z), 1))
    rf_ = prof[-1][0]
    for s in (0.45, 0.8):                                      # rounded floor to the axis
        prof.append((float(rf_ * (1 - s)), float(zf - 0.25 * rf_ * s * s), 1))
    prof.append((0.0, float(zf - 0.25 * rf_), 1))
    ph = phases(seed, 6)
    lean, wav, irr = q.get("lean", 0.0), q.get("rim_wav", 0.0), q["irreg"]

    def warp(X, Y, Z, th, rad, z):
        h = np.clip(z / Hh, 0, 1.2)
        k = 1 + wav * h ** 3 * (0.6 * np.sin(2 * th + ph[0]) + 0.4 * np.sin(3 * th + ph[1]) + 0.25 * np.sin(5 * th + ph[2]))
        k = k + irr * (0.6 * np.sin(2 * th + ph[3] + 3 * h) + 0.4 * np.sin(3 * th + ph[4] - 5 * h))
        Zn = Z + wav * 0.5 * R * h ** 4 * np.sin(3 * th + ph[5])   # rim not dead level [p]
        return X * k + lean * Hh * h * h, Y * k, Zn
    extras = []
    eg = q.get("eggs")
    if eg:
        n_e, de, fe = int(eg[0]), float(eg[1]), float(eg[2] if len(eg) > 2 else 0.5)
        re_ = de / 2
        rc = re_ / np.sin(np.pi / n_e) * 1.02 if n_e > 1 else 0.0   # ring of touching eggs
        # egg_ring (x the touching ring; < 1 = edges overlap) and egg_stack (share of an egg's thickness every other egg
        # is lifted, so overlapping eggs lie on one another; bird's nest round 2 myco: flat lenses overlapping on the
        # floor) [p]; defaults 1.0 / 0 = as before
        rc *= q.get("egg_ring", 1.0)
        stk = q.get("egg_stack", 0.0)
        prof_in = [(r_, z_) for r_, z_, pt in prof if pt == 1]
        zs_ = np.array([z_ for _, z_ in prof_in])[::-1]
        rs_ = np.array([r_ for r_, _ in prof_in])[::-1]
        ze = float(np.interp(rc + 0.8 * re_, rs_, zs_)) + fe * re_ * 0.9   # they rest where the wall is wide enough
        rr = np.random.default_rng(seed + 7)
        # egg_res [round, pole-to-pole] rows (default 16, 9; bird's nest round 1 realism: faceted egg outlines),
        # egg_tilt (rad, default 0.45: flat face leans on the funnel wall; myco round 1: eggs lie against the wall),
        # egg_jit (0 = the even ring; > 0 breaks the 2x2 grid: per-egg ring radius and angle jitter) [p]
        nu_, nv_ = q.get("egg_res", (16, 9))
        tl0, jit = q.get("egg_tilt", 0.45), q.get("egg_jit", 0.0)
        for i in range(n_e):
            a0 = 2 * np.pi * i / n_e + ph[0] + rr.uniform(-0.25, 0.25)
            sc_ = rr.uniform(0.85, 1.1)
            rci = rc
            if jit:
                a0 += rr.uniform(-1, 1) * jit * np.pi / n_e
                rci = rc * (1 + rr.uniform(-0.5, 0.5) * jit)
            ex, ey = rci * np.cos(a0), rci * np.sin(a0)
            tilt = tl0 + rr.uniform(-0.1, 0.1)               # flat face leans on the funnel wall [p]
            vs, fs = [], []
            for j in range(nv_ + 1):
                ph_ = -np.pi / 2 + np.pi * j / nv_
                for k_ in range(nu_):
                    a_ = 2 * np.pi * k_ / nu_
                    lx, ly, lz = (re_ * sc_ * np.cos(ph_) * np.cos(a_), re_ * sc_ * np.cos(ph_) * np.sin(a_),
                                  fe * re_ * sc_ * np.sin(ph_))
                    # tilt about the tangent axis so the outer edge rises with the wall
                    lr = lx * np.cos(tilt) - lz * np.sin(tilt)
                    lz2 = lx * np.sin(tilt) + lz * np.cos(tilt)
                    vs.append((ex + lr * np.cos(a0) - ly * np.sin(a0), ey + lr * np.sin(a0) + ly * np.cos(a0),
                               ze + lz2 + (i % 2) * stk * 2 * fe * re_))
            for j in range(nv_):
                for k_ in range(nu_):
                    k1 = (k_ + 1) % nu_
                    fs.append((j * nu_ + k_, j * nu_ + k1, (j + 1) * nu_ + k1, (j + 1) * nu_ + k_))
            V_ = np.array(vs)
            th_ = np.arctan2(V_[:, 1], V_[:, 0])
            rad_ = np.hypot(V_[:, 0], V_[:, 1])
            Xw, Yw, Zw = warp(V_[:, 0], V_[:, 1], V_[:, 2], th_, rad_, V_[:, 2])
            extras.append(dict(part="under", verts=np.stack([Xw, Yw, Zw], -1), faces=np.array(fs), name=f"egg{i}",
                               mask=float(eg[3]) if len(eg) > 3 else None, rough=float(eg[4]) if len(eg) > 4 else None))
    return dict(prof=prof, segs=q["segs"], warp=warp, theta=None, under_kind=q["under_kind"], n=q["n"], fork=False,
                gill_start_t=0.0, cap_d_units=D, phases=ph[:3], params=q, z_rim=Hh, swell=None, extras=extras)


def build(p, seed):
    q = dict(DEFAULTS, **(p or {}))
    D = q["cap_d_units"]
    R = D / 2
    L = q["stem_len_over_cap"] * D
    ws = q["stem_w_over_cap"] * D / 2
    Hh = q["cap_h_over_cap"] * D
    sh = q["swell_h_over_cap"] * D if q["swell_h_over_cap"] and L else 0.0
    sw = q["swell_w_over_cap"] * D / 2
    neck = q["neck"] * R
    prof = [(0.0, 0.0, 3)]
    if L:
        prof.append((ws * q["foot_r"], 0.004 * D, 3))
        zs = L - sh                                            # top of the plain stalk
        for t in np.linspace(0.03, 1.0, q["stem_n"]):
            prof.append((float(ws), float(t * zs), 0))
        if sh:
            nh = min(q["neck_h"] * Hh, 0.3 * sh)             # waist rows take the top of the stem part
            prof += _swell(ws, max(sw, ws), neck, zs, L - nh, q["swell_peak"], q["swell_p"], q["swell_n"],
                           q["swell_p_lo"])
            if nh:
                prof += [(float(neck * 0.97), float(L - 0.5 * nh), 0), (float(neck), float(L), 0)]
        z_base = L
    elif q["cup"]:                                             # no stem + cup (bird's nest): a goblet, see _goblet
        return _goblet(q, seed, D, R, Hh)
    else:                                                      # no stem (truffle): a closed ball, see _ball
        return _ball(q, seed, D, R, Hh)
    zr = z_base - q["under_drop"] * Hh                         # head rim height (underside hangs below the neck)
    r_in = prof[-1][0]
    for t in np.linspace(0.33, 1.0, 3):                        # underside: neck -> rim, gently sagging
        prof.append((float(r_in + (R - r_in) * t), float(z_base + (zr - z_base) * t ** 1.5), 1))
    if q["cup"]:
        # open goblet: rim lip, then the inner wall back down to the inside floor (the 'under' part is the outside
        # wall here; the inside is part 2 'top', i.e. what the camera sees from above) [p]
        wall = q["cup_wall"] * R
        zt = zr + Hh
        for t in np.linspace(0.15, 1.0, q["head_n"] - 3):
            prof.append((float(R * (1 + 0.15 * np.sin(np.pi * t)) * (1 - 0.05 * t)), float(zr + t * Hh), 2))
        ri = R * 1.05 - wall
        zf = zt - q["cup"] * Hh
        for t in np.linspace(0.0, 1.0, 5):
            prof.append((float(ri * (1 - t ** 3)), float(zt - (zt - zf) * np.sin(0.5 * np.pi * t)), 2))
    else:
        e = q["head_p"]
        for phi in np.linspace(0.1, np.pi / 2, q["head_n"]):  # dome from the rim to the apex
            c, s = np.cos(phi), np.sin(phi)
            prof.append((float(R * c ** (2 / e)), float(zr + Hh * s ** (2 / e)), 2))
        prof[-1] = (0.0, prof[-1][1], 2)
        if q["pole_fix"]:                                    # tiny last ring: the pole fan is too small to pucker
            prof.insert(len(prof) - 1, (float(0.04 * R), float(prof[-1][1] - 0.0008 * Hh), 2))
    if q["stem_rows"] and L:
        from shapes.funnel import _split_stem_rows
        prof = _split_stem_rows(prof, q["stem_rows"])
    if q["taper"] and L:
        zs_ = L - sh
        prof = [(r * (1 - q["taper"] * (1 - min(z / zs_, 1.0)) ** 1.5), z, pt) if (pt == 0 and z <= zs_ + 1e-9) else (r, z, pt)
                for r, z, pt in prof]
    ph = phases(seed)
    warp = None
    if q["lumps"]:
        lk, z_lo = q["lumps"], zr

        def warp(X, Y, Z, th, rad, z):
            w = np.clip((z - z_lo) / max(Hh, 1e-9), 0, 1) * (rad > 1e-3)
            k = 1 + lk * w * (0.5 * np.sin(5 * th + ph[0] + 7 * z / D) + 0.3 * np.sin(9 * th + ph[1] - 11 * z / D)
                              + 0.2 * np.sin(14 * th + ph[2] + 17 * z / D))
            return X * k, Y * k, Z
    warp = bent_stem_warp(warp, max(L - sh, 1e-6) if L else 1e-6, ph, q["bend"], q["bend_dir_deg"], q["irreg"]) if L else warp
    return dict(prof=prof, segs=q["segs"], warp=warp, theta=None, under_kind=q["under_kind"], n=q["n"], fork=False,
                gill_start_t=0.0, cap_d_units=D, phases=ph, params=q, z_rim=zr,
                swell=[float(L - sh), float(L)] if sh else None)
