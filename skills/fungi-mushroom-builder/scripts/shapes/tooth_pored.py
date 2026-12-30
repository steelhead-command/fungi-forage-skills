"""Tooth / pored cap on a stem: a top-shaped (obconic) fruit body whose underside of teeth (spines) or pores runs from a
short stem out to a thin margin, under a flat-topped to shallowly depressed, bumpy cap (red-juice tooth Hydnellum peckii,
first species, 30 Oct 2026; later Hydnum, Sarcodon, Albatrellus-type stalked pored caps). Grown from funnel.py (lathe,
part ids, M1 wavy rim, the flaring underside of a decurrent hymenium) and bolete.py (rounded foot bowl, stem bent near
the base, apex-safe cap lumps, tilt). Not PROVEN until a species passes both critics and Luke's OK.

Profile, foot to cap centre (r, z, part): foot (3, rounded bowl, no cut disc) -> stem (0, roughly cylindrical, optionally
narrower toward the base) -> hymenium (1, teeth / pores: leaves the stem steeply and flares out to the margin, so it is
one continuous surface with the stem, no seam) -> thin margin lip + cap top (2, superellipse: flat-topped at top_p ~4,
domed at ~2, a shallow central pit = "slightly funnel-shaped").
Units: cap diameter D = 0.7 model units (plan.py CAP_UNITS); cm_per_unit makes them centimetres. Every ratio is a drawing
choice [p] unless the plan sets it from the profile's sourced ranges (stem_len_over_cap, stem_w_over_cap, and
cap_h_over_cap when a cap height is sourced).

  stem_len_over_cap  foot to the stem top (where the hymenium leaves the stem), from the profile
  stem_w_over_cap    stem width at mid height (40-60 % band, as check.py measures), from the profile
  under_h            rise of the hymenium from the stem top to the margin, x D [p] (top-shaped body: large)
  under_q            hymenium curve: z ~ s^q, < 1 steeper next to the stem (decurrent, obconic), 1 a straight cone [p]
  cap_h_over_cap     margin to the highest point of the cap top, x D [p] unless sourced
  top_p              cap-top profile z = H (1 - u^top_p): 2 domed, ~4 flat-topped, edge always a slanted wedge [p]
  pit, pit_r         central depression (x D) over pit_r of the radius: "slightly funnel-shaped" [p]
  rim_t              margin thickness x D ("thin margin") [p]
  lobes              oval / multi-lobed outline (2-, 3- and 5-lobed radius waves on the cap only) [p]
  lumps, knobs       cap-top undulation (x D): broad lumps and smaller knobs ("bumpy surface"), apex-safe [p]
  taper              stem narrower toward the BASE (x stem radius at the foot) [p]
  apex_flare         stem widens into the hymenium (x stem radius) [p]
  foot_round 0..1    rounded foot bowl [p]
  bend, bend_dir_deg, bend_pow, irreg   Luke's "stem not ruler-straight" (bend kept near the base) [p]
  tilt               cap tilted against the stem axis (radians) [p]
  wav, wav_odd       margin waves as funnel.py [p]
  stem_n, under_n, top_n   profile rows per part [p]
  edge_share, edge_t outer share of the radius over which the cap top comes down to edge_t x D above the hymenium:
                     a thin, tapered margin, no rounded rim (red-juice tooth round 1 myco: S1 "thin margin"); 0 = off [p]
  rim_lift           margin raised by rim_lift x D over the same outer share (flares slightly up, no down-curl) [p]
  edge_rows          extra cap-top rows inside the edge share, so subsurf keeps the taper sharp [p]
  bead               [thick x D, curl x D, share]: blunt rounded margin instead of a wedge or a flat lip: the margin is
                     `thick` deep, rounded over in a half-round bead, and the outer `share` of the radius curls down by
                     `curl` (enrolled / incurved margin; blue knight round 2 myco: S2 "margin at first enrolled", R3).
                     Not with edge_share (the thin wedge wins); uses edge_rows for the curl rows. None = off [p]
  pole_fix           tiny last rings at the cap apex and the foot: no texture starburst [p]
  n, under_kind      teeth / pore cells per model unit (texture), "teeth" or "pores"; the teeth's length comes from the
                     plan (look teeth_mesh, from the profile's sourced spine length) and is drawn in stills / hero only
"""
import math

import numpy as np

from shapes._lib import phases, wavy_rim

NAME = "tooth_pored"
PROVEN = False
R = 0.35
DEFAULTS = dict(stem_len_over_cap=0.5, stem_w_over_cap=0.22, under_h=0.2, under_q=0.8, cap_h_over_cap=0.1, top_p=3.0,
                pit=0.015, pit_r=0.45, rim_t=0.025, lobes=0.05, lumps=0.012, knobs=0.006, taper=0.12, apex_flare=0.15,
                foot_round=0.8, bend=0.0, bend_dir_deg=0.0, bend_pow=2.4, irreg=0.0, tilt=0.0, wav=0.35, wav_odd=0.4,
                stem_n=8, under_n=10, top_n=11, pole_fix=True, n=60, under_kind="teeth", segs=80,
                attachment="decurrent", cap_shape=None, edge_share=0.0, edge_t=0.012, rim_lift=0.0, edge_rows=2,
                bead=None)


def build(p, seed):
    q = dict(DEFAULTS, **(p or {}))
    D = 2 * R
    L = q["stem_len_over_cap"] * D
    ws = q["stem_w_over_cap"] * D / 2

    def srad(t):   # stem radius at height share t (0 foot, 1 top); normalised so the 40-60 % band is ws
        w = 1 - q["taper"] * (1 - t) ** 1.5
        w0 = 1 - q["taper"] * 0.5 ** 1.5
        return ws * w / w0

    # ---- foot (3): rounded bowl up to the first stem row (bolete.py)
    fr = q["foot_round"]
    zb = max(0.06 * L, 0.45 * fr * srad(0.06))
    rb = srad(zb / L)
    prof = [(0.0, zb * (1 - fr), 3)]
    if q["pole_fix"]:
        prof.append((rb * 0.1, zb * (1 - fr) + 0.0008, 3))
    for i, a_ in enumerate((0.45, 0.9, 1.3)):
        prof.append((rb * math.sin(a_) * (1 - 0.3 * math.cos(a_) ** 2), zb * (1 - fr * math.cos(a_)), 3 if i < 2 else 0))
    # ---- stem (0): up to the stem top, widening a little into the hymenium (one surface, no seam)
    for t in np.linspace(zb / L, 0.92, q["stem_n"]):
        prof.append((float(srad(t)), float(t * L), 0))
    ft = srad(1.0)
    prof.append((ft * (1 + 0.35 * q["apex_flare"]), 0.965 * L, 0))
    r0 = ft * (1 + q["apex_flare"])
    prof.append((r0, L, 0))
    # ---- hymenium (1): leaves the stem steeply, flares out to the margin
    rim_t = q["rim_t"] * D
    r_m = R - 0.4 * rim_t
    Hu = q["under_h"] * D
    es_, lift_ = q["edge_share"], q["rim_lift"] * D
    bd_ = q["bead"] if (q["bead"] and not es_) else None
    if bd_:   # bead: the lip's outer point is the half-round's outer edge, at R [p]
        rim_t = bd_[0] * D
        r_m = R - 0.5 * rim_t

    def curl(r_):   # bead: 0 inside the curl share, dropping smoothly to bd_[1] x D at the margin [p]
        if not bd_:
            return 0.0
        t_ = min(max((r_ / R - (1 - bd_[2])) / bd_[2], 0.0), 1.0)
        return bd_[1] * D * t_ * t_

    def lift(r_):   # rim_lift: 0 inside the edge share, rising smoothly to lift_ at the margin [p]
        if not es_ or not lift_:
            return 0.0
        t_ = min(max((r_ / R - (1 - es_)) / es_, 0.0), 1.0)
        return lift_ * t_ * t_

    def z_under(r_):   # hymenium height at radius r_ (for the thin edge)
        s_ = min(max((r_ - r0) / max(r_m - r0, 1e-9), 0.0), 1.0)
        return L + Hu * s_ ** q["under_q"] + lift(r_) - curl(r_)
    s_list = list(np.linspace(0, 1, q["under_n"] + 1)[1:])
    if bd_:   # extra hymenium rows inside the curl share, so the curl stays a smooth roll [p]
        s0_ = ((1 - bd_[2]) * R - r0) / max(r_m - r0, 1e-9)
        s_list = sorted(set([float(x) for x in s_list] + [float(s0_ + (1 - s0_) * k / (q["edge_rows"] + 1))
                                                          for k in range(1, q["edge_rows"] + 1) if 0 < s0_ < 1]))
    if es_:   # extra hymenium rows inside the edge share too, so the lifted margin stays a smooth flare [p]
        s0_ = ((1 - es_) * R - r0) / max(r_m - r0, 1e-9)
        s_list = sorted(set([float(x) for x in s_list] + [float(s0_ + (1 - s0_) * k / (q["edge_rows"] + 1))
                                                          for k in range(1, q["edge_rows"] + 1) if 0 < s0_ < 1]))
    for s_ in s_list:
        r_ = r0 + s_ * (r_m - r0)
        prof.append((float(r_), float(z_under(r_)), 1))
    z_m = L + Hu
    # ---- thin margin lip + cap top (2)
    if es_:
        z_m = z_m + lift_
        prof.append((R, z_m + 0.45 * q["edge_t"] * D, 2))
        z_rim_e = z_m + q["edge_t"] * D
        z_rim = L + Hu + rim_t   # the top keeps its unlifted baseline; only the edge share comes down / up [p]
    elif bd_:   # half-round bead from the hymenium's last row round the outer edge to the top's first row [p]
        zu_ = z_under(r_m)
        for a_, pid_ in ((-0.25 * math.pi, 1), (0.0, 1), (0.25 * math.pi, 2)):   # lower half + outer edge in the
            # hymenium colour (S2 "margin ... concolorous or paler"; a cap-coloured band read from below as a thin rim) [p]
            prof.append((r_m + 0.5 * rim_t * math.cos(a_), zu_ + 0.5 * rim_t * (1 + math.sin(a_)), pid_))
        z_rim = z_m + rim_t
    else:
        prof.append((R, z_m + 0.45 * rim_t, 2))
        z_rim = z_m + rim_t
    H = max(q["cap_h_over_cap"] * D, 0.02 * D)
    e = q["top_p"]
    phis = np.linspace(0.06, np.pi / 2, q["top_n"])
    if q["pole_fix"]:
        phis = np.append(np.linspace(0.06, np.pi / 2 - 0.06, q["top_n"] - 1), [np.pi / 2 - 0.025, np.pi / 2])
    if es_:   # extra rows inside the edge share (u from 1 - es_ to 1) so subsurf keeps the taper [p]
        ex_ = [math.acos(1 - es_ * k / (q["edge_rows"] + 1)) for k in range(1, q["edge_rows"] + 1)]
        phis = np.array(sorted(set([float(x) for x in phis] + ex_ + [math.acos(1 - es_)])))
    if bd_:   # extra rows inside the curl share [p]
        ex_ = [math.acos(1 - bd_[2] * k / (q["edge_rows"] + 1)) for k in range(1, q["edge_rows"] + 1)]
        phis = np.array(sorted(set([float(x) for x in phis] + ex_)))
    pr_ = max(q["pit_r"] * R, 1e-6)
    for phi in phis:
        # z = H (1 - u^top_p): the top meets the margin at a slant (slope H top_p / R), so the edge is a thin wedge, not
        # the vertical side wall of a superellipse (round 0: the cap read as a marshmallow) [p]
        u_ = math.cos(phi)
        r_ = r_m * u_
        z_ = z_rim + H * (1 - u_ ** e) - q["pit"] * D * max(0.0, 1 - (r_ / pr_) ** 2) ** 2 - curl(r_)
        if es_ and u_ > 1 - es_:   # thin edge: the top runs straight from the edge share's inner row down to edge_t
            # above the (lifted) margin, never closer than edge_t to the hymenium: a tapered wedge, no gutter [p]
            t_ = (1 - u_) / es_
            ui_ = 1 - es_
            ri_ = r_m * ui_
            z_i = z_rim + H * (1 - ui_ ** e) - q["pit"] * D * max(0.0, 1 - (ri_ / pr_) ** 2) ** 2
            z_ = max(z_rim_e + (z_i - z_rim_e) * t_, z_under(min(r_, r_m)) + q["edge_t"] * D)
        prof.append((float(r_), float(z_), 2))
    prof[-1] = (0.0, prof[-1][1], 2)
    z_top = max(p_[1] for p_ in prof)

    ph = phases(seed)
    warp = wavy_rim(R, ph, q["wav"])
    if q["wav_odd"]:
        base_w, wo = warp, q["wav_odd"]

        def warp(X, Y, Z, th, rad, z):
            X, Y, Z = base_w(X, Y, Z, th, rad, z)
            w = (rad / R) ** 2 * (z > L * 0.98)
            k = 1 + wo * w * (0.02 * np.sin(2 * th + ph[2]) + 0.012 * np.sin(3 * th + ph[1] * 1.7))
            return X * k, Y * k, Z + wo * w * (0.028 * np.sin(3 * th + ph[1]) + 0.02 * np.sin(2 * th + ph[0] * 1.3))
    if q["lobes"] or q["lumps"] or q["knobs"] or q["tilt"]:
        base_l, lb, lm, kn, tl = warp, q["lobes"], q["lumps"], q["knobs"], q["tilt"]
        ct, st_ = math.cos(ph[1]), math.sin(ph[1])

        def warp(X, Y, Z, th, rad, z):
            X, Y, Z = base_l(X, Y, Z, th, rad, z)
            cap_w = np.clip((z - (L - 0.02 * D)) / (0.04 * D), 0, 1)   # 0 on the stem, 1 on the cap (smooth onset)
            out_w = np.clip((rad - r0) / max(R - r0, 1e-6), 0, 1)     # 0 at the stem top, 1 at the margin
            if lb:   # oval / multi-lobed outline: hymenium and top move together, the stem stays round
                g = 0.55 * np.sin(2 * th + ph[0]) + 0.3 * np.sin(3 * th + ph[2] * 1.3) + 0.15 * np.sin(5 * th + ph[1])
                k = 1 + lb * g * out_w ** 1.5
                X, Y = X * k, Y * k
            top_w = np.clip((z - z_m) / max(rim_t, 1e-6), 0, 1)        # cap top only (the margin lip upward)
            if lm or kn:   # bumps on the cap top in plan position (not by angle: no crease star at the apex), fading
                # to 0 at the margin so the thin edge stays thin
                u_, v_ = X / R, Y / R
                g = (lm * (0.6 * np.sin(2.1 * u_ + ph[0]) * np.sin(1.7 * v_ + ph[1]) + 0.4 * np.sin(3.3 * (u_ + v_) + ph[2]))
                     + kn * (np.sin(9.0 * u_ + ph[1]) * np.sin(8.0 * v_ + ph[0]) + 0.6 * np.sin(13.0 * u_ - 11.0 * v_ + ph[2])))
                Z = Z + D * g * top_w * np.clip((1 - rad / R) / 0.12, 0, 1)
            if tl:
                Z = Z + tl * cap_w * (X * ct + Y * st_)
            return X, Y, Z
    if q["bend"] or q["irreg"]:
        base_b, bend, irr, bp = warp, q["bend"], q["irreg"], q["bend_pow"]
        cd, sd = math.cos(math.radians(q["bend_dir_deg"])), math.sin(math.radians(q["bend_dir_deg"]))

        def warp(X, Y, Z, th, rad, z):
            X, Y, Z = base_b(X, Y, Z, th, rad, z)
            h = np.clip(z / L, 0, 1)
            if irr:
                amp = irr * (1 - 0.6 * h) * (z <= L * 1.001)
                k = 1 + amp * (0.6 * np.sin(2 * th + ph[0] + 2.5 * np.pi * h) + 0.4 * np.sin(3 * th + ph[1] - 4 * h)
                               + 0.25 * np.sin(5 * th + ph[2] + 7 * h))
                X, Y = X * k, Y * k
            d = bend * (1 - h) ** bp
            return X + d * cd, Y + d * sd, Z
    return dict(prof=prof, segs=q["segs"], warp=warp, theta=None, under_kind=q["under_kind"], n=q["n"], fork=False,
                gill_start_t=0.0, cap_d_units=D, phases=ph, params=q, z_rim=z_m, stem_top_z=L, z_top=z_top)
