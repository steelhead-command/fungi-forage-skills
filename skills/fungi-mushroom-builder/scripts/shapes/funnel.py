"""Funnel (chanterelles, saffron milk cap): PROVEN. With DEFAULTS it rebuilds M1 (Art/finds3d/build_m1.py) exactly:
the same profile PROF, the same wavy rim, the same seed use. Profile parameters stretch the stem and funnel as ratios
of the M1 golden: they are proportions taken from the species' sourced ranges by the plan, never invented here.

Real funnel species get `presets.FUNNEL` through plan.py (Luke, 29 Oct 2026: curved, off-axis, irregular stem that
tapers downwards, S10/S7). Those stem parameters are drawing choices [p] and all default to 0 here, so M1 stays exact:
  bend          sideways offset of the stem foot (model units), quadratic: curved, tangent to the cap at the stem top
  bend_dir_deg  direction of that offset round the axis
  taper         stem narrower toward the foot: radius x (1 - taper (1 - h)^1.5), h = height / stem height
  irreg         uneven stem cross-section (low-frequency radial wobble), stronger toward the foot
  stem_rows     extra profile rows split into the longest stem gaps so the curve and wobble are smooth
"""
import math

import numpy as np

from shapes._lib import phases, wavy_rim

NAME = "funnel"
PROVEN = True
# copied from build_m1.py (the reference's pacific_golden_chanterelle profile); every number there is a placeholder [p]
PROF = [(0.0, 0.0, 3), (0.045, 0.004, 3), (0.06, 0.03, 0), (0.064, 0.12, 0), (0.07, 0.25, 0), (0.08, 0.37, 0),
        (0.10, 0.46, 1), (0.15, 0.57, 1), (0.22, 0.68, 1), (0.29, 0.78, 1), (0.335, 0.855, 1), (0.356, 0.895, 1),
        (0.366, 0.925, 2), (0.36, 0.95, 2), (0.335, 0.965, 2), (0.27, 0.95, 2), (0.17, 0.915, 2), (0.08, 0.885, 2),
        (0.0, 0.875, 2)]
RIM = 0.366
Z_STEM = 0.37                      # top of the M1 stem rows (the false gills start here)
GOLD = {"cap_d": 2 * RIM, "stem_len": Z_STEM, "stem_w": 2 * 0.067}   # stem_w: M1 radius at mid-stem (z 0.185)
GOLD["stem_len_over_cap"] = GOLD["stem_len"] / GOLD["cap_d"]
GOLD["stem_w_over_cap"] = GOLD["stem_w"] / GOLD["cap_d"]
DEFAULTS = dict(stem_len_over_cap=GOLD["stem_len_over_cap"], stem_w_over_cap=GOLD["stem_w_over_cap"], depth=1.0,
                wav=1.0, n=34, fork=False, under_kind="false_gills", segs=64,
                bend=0.0, bend_dir_deg=0.0, taper=0.0, irreg=0.0, stem_rows=0, wav_odd=0.0, pole_fix=False, pit=0.0, pit_r=0.75, edge_thin=0.0,
                droop=0.0, droop_r=0.3, notch=None, ruffle=None)


def _split_stem_rows(prof, k):
    prof = list(prof)
    for _ in range(int(k)):
        gaps = [(prof[i + 1][1] - prof[i][1], i) for i in range(len(prof) - 1)
                if prof[i][2] == 0 and prof[i + 1][2] == 0]
        if not gaps:
            break
        _, i = max(gaps)
        a, b = prof[i], prof[i + 1]
        prof.insert(i + 1, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0))
    return prof


def build(p, seed):
    q = dict(DEFAULTS, **(p or {}))
    sL = q["stem_len_over_cap"] / GOLD["stem_len_over_cap"]
    sW = q["stem_w_over_cap"] / GOLD["stem_w_over_cap"]
    sD = q["depth"]
    if abs(sL - 1) < 1e-9 and abs(sW - 1) < 1e-9 and abs(sD - 1) < 1e-9:
        prof = list(PROF)          # the golden: exact M1 profile
    else:
        prof = []
        for r, z, part in PROF:
            if z <= Z_STEM + 1e-9:
                prof.append((r * sW, z * sL, part))
            else:
                b = max(0.0, min(1.0, 1 - (r - 0.08) / 0.1))      # the flare keeps hold of a wider stem
                prof.append((r * (1 + (sW - 1) * b), Z_STEM * sL + (z - Z_STEM) * sD, part))
    ztop = Z_STEM * sL
    if q["pit"]:   # pit: the cap top sinks deeper toward the centre (deep vase / funnel into a hollow stem, littlefoot
        # chanterelle S1 "vase-shaped") without stretching the underside flare as depth does; model units at the
        # centre, smooth to 0 at pit_r x RIM [p]; 0 = M1
        rp = q["pit_r"] * RIM
        prof = [(r, z - q["pit"] * max(0.0, 1 - r / rp) ** 2, part) if part == 2 else (r, z, part)
                for r, z, part in prof]
    if q["edge_thin"]:   # edge_thin 0..1: the cap flesh (top rows above the underside) thins toward the margin, reaching
        # (1 - edge_thin) of its M1 thickness at the rim, so the margin is a near-knife edge, not a rolled lip
        # (littlefoot round 1 myco: S5 "meget tynt kjoett", S4 "insubstantial"); ramp from r 0.1 to the rim [p]; 0 = M1
        und = sorted((r, z) for r, z, part in prof if part == 1)
        ur_, uz_ = np.array([u[0] for u in und]), np.array([u[1] for u in und])
        out = []
        for r, z, part in prof:
            if part == 2 and r > 0.1:
                zu = float(np.interp(r, ur_, uz_))
                k = 1 - q["edge_thin"] * min(1.0, (r - 0.1) / (RIM - 0.1)) ** 0.7
                z = zu + max(z - zu, 0.0) * k
            out.append((r, z, part))
        prof = out
    if q["droop"]:   # droop: the outer droop_r share of the cap radius bends outward and down (mature margin curling
        # out and down, not a flared tulip rim; littlefoot round 2 myco, R2), model units of drop at the rim, both cap
        # faces together so the flesh keeps its thickness; small outward push 0.25 x drop [p]; 0 = M1
        r0 = (1 - q["droop_r"]) * RIM
        out = []
        for r, z, part in prof:
            if part in (1, 2) and r > r0:
                s_ = (r - r0) / (RIM - r0)
                r, z = r + 0.25 * q["droop"] * s_ * s_, z - q["droop"] * s_ * s_
            out.append((r, z, part))
        prof = out
    if q["pole_fix"]:   # two small rings next to the cap apex, so the pole's fan of texture wedges is tiny (no pinwheel
        # at the cap centre; Pacific golden round 2 realism) [p]; off = M1's single wide fan
        (r1, z1, _), (r0, z0, _) = prof[-2], prof[-1]
        prof = prof[:-1] + [(r1 * f, z0 + (z1 - z0) * f * f, 2) for f in (0.5, 0.25)] + [prof[-1]]
    if q["stem_rows"]:
        prof = _split_stem_rows(prof, q["stem_rows"])
    if q["taper"]:
        prof = [(r * (1 - q["taper"] * (1 - min(z / ztop, 1.0)) ** 1.5), z, part) if z <= ztop + 1e-9 else (r, z, part)
                for r, z, part in prof]
    ph = phases(seed)
    warp = wavy_rim(RIM, ph, q["wav"])
    if q["wav_odd"]:   # wav_odd: extra 2- and 3-lobed waves so the margin is not an even 4-lobed crown (Pacific golden
        # round 2 realism) [p]; 0 = M1's waves only
        base_w, wo = warp, q["wav_odd"]

        def warp(X, Y, Z, th, rad, z):
            X, Y, Z = base_w(X, Y, Z, th, rad, z)
            w = (rad / RIM) ** 2
            k = 1 + wo * w * (0.02 * np.sin(2 * th + ph[2]) + 0.012 * np.sin(3 * th + ph[1] * 1.7))
            return X * k, Y * k, Z + wo * w * (0.028 * np.sin(3 * th + ph[1]) + 0.02 * np.sin(2 * th + ph[0] * 1.3))
    if q["notch"]:   # notch [count, depth, width rad]: a few narrow, uneven dips cut into the margin at seeded angles, so
        # the lobes differ in size and number (littlefoot round 2: no even 5-lobed crown) [p]; None = M1
        import random as _rnd
        rg_ = _rnd.Random(seed * 7 + 3)
        nn_, dd_ = int(q["notch"][0]), q["notch"][1]
        wd_ = q["notch"][2] if len(q["notch"]) > 2 else 0.22
        nts_ = [(rg_.uniform(0, 2 * np.pi), dd_ * rg_.uniform(0.5, 1.0)) for _ in range(nn_)]
        base_n = warp

        def warp(X, Y, Z, th, rad, z):
            X, Y, Z = base_n(X, Y, Z, th, rad, z)
            w = np.clip((rad / RIM - 0.55) / 0.45, 0, 1) ** 2
            g = sum(d_ * np.exp(-(np.angle(np.exp(1j * (th - a_))) / wd_) ** 2) for a_, d_ in nts_)
            k = 1 - w * g
            return X * k, Y * k, Z - 0.35 * w * g * RIM
    if q["ruffle"]:   # ruffle [count, amp, z_k]: a second, smaller wave over the big lobes on the outer margin only (white
        # chanterelle round 1 myco: R1/R2/R4 edges finely, irregularly wavy, not 4 smooth lobes); count + an uneven
        # count+3 harmonic, amp in model units, z_k vertical share (rest is in/out) [p]; None = M1
        cnt_, amp_ = int(q["ruffle"][0]), q["ruffle"][1]
        zk_ = q["ruffle"][2] if len(q["ruffle"]) > 2 else 1.0
        base_r = warp

        def warp(X, Y, Z, th, rad, z):
            X, Y, Z = base_r(X, Y, Z, th, rad, z)
            w = np.clip((rad / RIM - 0.7) / 0.3, 0, 1) ** 2
            d = amp_ * w * (np.sin(cnt_ * th + 3 * ph[0]) + 0.5 * np.sin((cnt_ + 3) * th + 2 * ph[1])) / 1.5
            k = 1 + (1 - zk_) * d / RIM
            return X * k, Y * k, Z + zk_ * d
    if q["bend"] or q["irreg"]:
        base, bend, irr = warp, q["bend"], q["irreg"]
        cd, sd = math.cos(math.radians(q["bend_dir_deg"])), math.sin(math.radians(q["bend_dir_deg"]))

        def warp(X, Y, Z, th, rad, z):
            X, Y, Z = base(X, Y, Z, th, rad, z)
            h = np.clip(z / ztop, 0, 1)
            if irr:
                amp = irr * (1 - 0.6 * h) * (z <= ztop * 1.001)
                k = 1 + amp * (0.6 * np.sin(2 * th + ph[0] + 2.5 * np.pi * h) + 0.4 * np.sin(3 * th + ph[1] - 4 * h)
                               + 0.25 * np.sin(5 * th + ph[2] + 7 * h))
                X, Y = X * k, Y * k
            d = bend * (1 - h) ** 2
            return X + d * cd, Y + d * sd, Z
    return dict(prof=prof, segs=q["segs"], warp=warp, theta=None, under_kind=q["under_kind"],
                n=q["n"], fork=q["fork"], gill_start_t=0.0, cap_d_units=2 * RIM, phases=ph, params=q)
