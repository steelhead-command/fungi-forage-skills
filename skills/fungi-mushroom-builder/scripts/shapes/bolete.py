"""Bolete: thick cushion cap over a tube layer with a pore surface, stout stem enlarged toward the base (bay bolete, porcini,
every later "bolete" species). Grown from funnel.py (same lathe, part ids, M1 wavy rim, the bent / irregular stem of
Luke's chanterelle corrections) and gilled.py (rounded foot). First species: bay bolete (Imleria badia), 30 Oct 2026.
Not PROVEN until a species passes both critics and Luke's OK.

Profile, foot to cap apex (r, z, part): foot (3, a rounded bowl, no flat cut disc) -> stem (0, enlarged toward the base,
slightly curved most near the base) -> pore surface (1: tube mouths; depressed round the stem, bulging down at mid radius,
rising to the margin) -> overhanging sterile margin lip + cushion cap top (2).
Units: cap diameter D = 0.8 model units (plan.py CAP_UNITS); cm_per_unit makes them centimetres. Every ratio is a drawing
choice [p] unless the plan sets it from the profile's sourced ranges (stem_len_over_cap, stem_w_over_cap, and
cap_h_over_cap when a cap height is sourced).

  stem_len_over_cap  foot to the stem top (where the pore surface leaves the stem), from the profile
  stem_w_over_cap    stem width at mid height (40-60 % band, as check.py measures), from the profile
  cap_h_over_cap     lowest point of the pore surface to the cap apex / D [p] unless sourced
  top_p              cap-top superellipse exponent: 2 = elliptic dome, > 2 fuller shoulders (cushion), < 2 more conical [p]
  sag                how far the pore surface bulges below the stem top at mid radius, x D [p]
  sag_at             radius share where the pore surface is lowest [p]
  rim_lift           pore margin above the pore surface's lowest point, x D [p]
  over               overhanging sterile cap margin beyond the pores, x D [p] (bay bolete S1 "a tiny (1-2 mm) overhanging
                     sterile portion": plan sets it from that when it says so; else a drawing choice)
  club               extra stem width toward the base (x stem radius at the foot end, eased in from club_h of the length) [p]
  club_h             share of the stem length over which the base widening fades out [p]
  club_peak          height share of the widest point (0 = widest at the foot, as before); below it the swelling rounds
                     back in toward the foot bowl (barrel / swollen-club stem, porcini round 1 myco: S5 "clavate ... or
                     barrel-shaped", widest about a quarter of the way up) [p]; off by default
  apex_flare         the stem widens a little into the pore surface (x stem radius) [p]: one surface, no hard seam
  foot_round 0..1    rounded foot bowl (no flat end disc) [p]; foot_point: the bowl narrows to a blunt point [p]
  bend, bend_dir_deg sideways offset of the foot (model units); bend_pow > 2 keeps the curve near the base [p]
  irreg              uneven stem cross-section, stronger toward the foot [p]
  taper              stem narrower toward the APEX (boletes: the base is the wide end) [p]
  tilt               cap tilted against the stem axis (radians) [p]
  lumps              low cap-top undulation (whole cap, rim to apex) [p]
  wav, wav_odd       margin waves as funnel.py [p]
  stem_n, top_n, under_n   profile rows per part (smooth bend / dome) [p]
  pole_fix           tiny last rings at the cap apex and the foot: no texture starburst [p]
  n, under_kind      pore cells per model unit (plan.py from a sourced pore density), "pores"
"""
import math

import numpy as np

from shapes._lib import phases, wavy_rim

NAME = "bolete"
PROVEN = False
R = 0.4
DEFAULTS = dict(stem_len_over_cap=0.9, stem_w_over_cap=0.3, cap_h_over_cap=0.42, top_p=2.3, sag=0.035, sag_at=0.5,
                rim_lift=0.05, over=0.017, club=0.25, club_h=0.45, club_peak=0.0, apex_flare=0.08, foot_round=0.8, foot_point=0.3,
                bend=0.0, bend_dir_deg=0.0, bend_pow=2.6, irreg=0.0, taper=0.0, tilt=0.0, lumps=0.0, wav=0.25,
                wav_odd=0.0, stem_n=9, top_n=9, under_n=6, pole_fix=True, n=60, under_kind="pores", segs=64)


def build(p, seed):
    q = dict(DEFAULTS, **(p or {}))
    D = 2 * R
    L = q["stem_len_over_cap"] * D
    ws = q["stem_w_over_cap"] * D / 2
    club, ch, pk = q["club"], max(q["club_h"], 1e-3), q["club_peak"]

    def bump(t):   # base widening share at height t: 1 at the widest point, 0 from club_h up
        if pk <= 0:
            return max(0.0, 1 - t / ch) ** 2
        if t >= pk:
            return max(0.0, 1 - (t - pk) / max(ch - pk, 1e-3)) ** 2
        return 1 - 0.55 * ((pk - t) / pk) ** 2   # rounds back in below the widest point (no cone into the foot) [p]

    def srad(t):   # stem radius at height share t (0 foot, 1 top); normalised so the 40-60 % band is ws
        w = 1 + club * bump(t) - q["taper"] * t ** 1.5
        w0 = 1 + club * bump(0.5) - q["taper"] * 0.5 ** 1.5
        return ws * w / w0

    # ---- foot (3): rounded bowl, narrowing to a blunt point (no flat end disc), up to the first stem row
    fr = q["foot_round"]
    zb = 0.06 * L
    zb = max(zb, 0.45 * fr * srad(zb / L))   # a stout stem needs a deeper bowl, else the foot reads as a flat cut disc
    rb = srad(zb / L)
    prof = [(0.0, zb * (1 - fr), 3)]
    if q["pole_fix"]:
        prof.append((rb * 0.1, zb * (1 - fr) + 0.0008, 3))
    for i, a_ in enumerate((0.45, 0.9, 1.3)):
        k_ = math.sin(a_) * (1 - q["foot_point"] * math.cos(a_) ** 2)
        prof.append((rb * k_, zb * (1 - fr * math.cos(a_)), 3 if i < 2 else 0))
    # ---- stem (0)
    for t in np.linspace(zb / L, 0.94, q["stem_n"]):
        prof.append((float(srad(t)), float(t * L), 0))
    ft = srad(1.0)
    prof.append((ft * (1 + 0.4 * q["apex_flare"]), 0.975 * L, 0))
    prof.append((ft * (1 + q["apex_flare"]), L, 0))
    # ---- pore surface (1): depressed round the stem, lowest at sag_at of the radius, up to the pore margin
    r_m = R - q["over"] * D                          # pore margin radius: the sterile lip overhangs it by `over` x D
    z_low = L - q["sag"] * D
    z_m = z_low + q["rim_lift"] * D
    r0 = ft * (1 + q["apex_flare"])
    r_lo = r0 + q["sag_at"] * (r_m - r0)
    un = max(q["under_n"], 4)
    for s_ in np.linspace(0, 1, un + 1)[1:]:
        r_ = r0 + s_ * (r_m - r0)
        if r_ <= r_lo:   # stem top down to the lowest point: smooth quarter curve (concave notch next to the stem)
            u_ = (r_ - r0) / max(r_lo - r0, 1e-6)
            z_ = L - (L - z_low) * math.sin(u_ * math.pi / 2) ** 0.8
        else:            # lowest point up to the margin: convex bulge
            u_ = (r_ - r_lo) / max(r_m - r_lo, 1e-6)
            z_ = z_low + (z_m - z_low) * u_ ** 2.2
        prof.append((float(r_), float(z_), 1))
    # ---- sterile margin lip + cushion dome (2)
    ov = q["over"] * D
    prof.append((R - 0.35 * ov, z_m - 0.25 * ov, 2))            # lip hangs a little below the pore margin
    prof.append((R, z_m + 0.6 * ov, 2))                          # outer edge of the lip
    z_rim = z_m + 0.6 * ov
    H = max(z_low + q["cap_h_over_cap"] * D - z_rim, 0.1 * D)
    e = q["top_p"]
    phis = np.linspace(0.1, np.pi / 2, q["top_n"])
    if q["pole_fix"]:
        phis = np.append(np.linspace(0.1, np.pi / 2 - 0.06, q["top_n"] - 1), [np.pi / 2 - 0.025, np.pi / 2])
    for phi in phis:
        c, s = math.cos(phi), math.sin(phi)
        prof.append((float(R * c ** (2 / e)), float(z_rim + H * s ** (2 / e)), 2))
    prof[-1] = (0.0, prof[-1][1], 2)
    z_top = prof[-1][1]

    ph = phases(seed)
    warp = wavy_rim(R, ph, q["wav"])
    if q["wav_odd"]:
        base_w, wo = warp, q["wav_odd"]

        def warp(X, Y, Z, th, rad, z):
            X, Y, Z = base_w(X, Y, Z, th, rad, z)
            w = (rad / R) ** 2 * (z > L * 0.98)
            k = 1 + wo * w * (0.02 * np.sin(2 * th + ph[2]) + 0.012 * np.sin(3 * th + ph[1] * 1.7))
            return X * k, Y * k, Z + wo * w * (0.028 * np.sin(3 * th + ph[1]) + 0.02 * np.sin(2 * th + ph[0] * 1.3))
    if q["lumps"] or q["tilt"]:
        base_l, lm, tl = warp, q["lumps"], q["tilt"]
        ct, st_ = math.cos(ph[1]), math.sin(ph[1])

        def warp(X, Y, Z, th, rad, z):
            X, Y, Z = base_l(X, Y, Z, th, rad, z)
            cap_w = np.clip((z - (L - 0.02 * D)) / (0.04 * D), 0, 1)   # 0 on the stem, 1 on the cap (smooth onset)
            if lm:   # the cushion is not lathe-perfect: low bumps over the whole cap, top and pores together
                g = (0.5 * np.sin(2 * th + ph[0]) + 0.3 * np.sin(3 * th + ph[2] + 2.0 * rad / R)
                     + 0.2 * np.sin(5 * th + ph[1] - 3.0 * rad / R))
                k = 1 + lm * cap_w * g * (rad / R)
                X, Y = X * k, Y * k
                # height bumps vanish as r^2 toward the apex (an angle-only bump there is a crease / star)
                Z = Z + lm * cap_w * D * 0.5 * g * (rad / R) ** 2 * np.clip((z - L) / max(z_top - L, 1e-6), 0, 1)
            if tl:   # tilt the cap about a horizontal axis through the stem top
                d = X * ct + Y * st_
                Z = Z + tl * cap_w * d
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
                gill_start_t=0.0, cap_d_units=D, phases=ph, params=q, z_rim=z_m, stem_top_z=L)
