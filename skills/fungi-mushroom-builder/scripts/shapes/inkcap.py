"""Inkcap: a tall egg- / bell-shaped cap hanging round the upper stem, the gills inside it (shaggy ink cap and every
later "inkcap" species). Grown from funnel.py / gilled.py (same lathe, part ids, pole_fix, bent / irregular stem from
Luke's chanterelle corrections) and the first real inkcap species, the shaggy ink cap (29 Oct 2026). Not PROVEN until a
species passes both critics and Luke's OK.

Profile, foot to cap apex (r, z, part): foot (3) -> stem (0, optional loose ring low down) -> the stem runs on up INSIDE
the cap to its inner apex -> underside (1: the gill-edge surface, folding back DOWN the inside of the cap; free gills
stand a little off the stem, a narrow groove where the cap flesh meets the stem top) -> the margin -> cap outside (2) up
to the apex. Units: cap diameter D = 0.4 model units; the plan's cm_per_unit makes them centimetres. Every ratio below
is a drawing choice [p] unless the plan sets it from the profile's sourced ranges.

  stem_len_over_cap   foot to the cap's INSIDE apex / D (the sourced stem length: most of it sits inside a young cap)
  stem_w_over_cap     stem width / D (sourced)
  cap_h_over_cap      cap height, margin to apex / D (sourced when the profile has cap_height_cm)
  open                0 = closed egg / cylinder, the margin hugging the stem; 1 = bell, margin lifted and flared [p]
  egg                 how much the lower cap narrows in toward the margin (egg shape) [p]
  top_p               blunt-ness of the cap top (superellipse power; 2 = round, 3 = flat-topped cylinder) [p]
  flesh               cap flesh above the stem top / D [p]
  gill_gap            free gills: gill edges stand this far off the stem, x stem radius [p]
  apex_taper          stem narrower toward the cap ("frequently tapering to apex") [p]
  bulb                swollen stem base, x stem radius [p]
  bulb_h, bulb_pow    height of the swelling as a share of the stem (0.14) and its falloff power (2 = gradual widening;
                      < 1 = a distinct club that holds its width, then narrows quickly: grey inkcap round 2, S4 "clavate
                      to bulbous base"); bulb_h other than 0.14 adds stem rows through the club [p]
  ring, ring_h, ring_w, ring_drop, ring_t, ring_rag   loose ring band: on/off (profile), height as a fraction of the
                      stem length (low: a movable ring that slips down), reach x stem radius, band height x stem length,
                      shell x D, torn / uneven edge 0..1 [p] (same keys as gilled.py, so check.py leaves it out of width)
  hug                 closed young cap: the inner margin curls in toward the stem, 0..1 of the way from the default
                      margin to just outside the gill edges (a rounded lip, so little open gill shows from below) [p]
  flare, flare_pow    opened bell: margin flares out by flare x (1 - t)^flare_pow of the cap height (0.12, 2 = default) [p]
  rim_follow          0..1: gill surface runs out toward the flared cap edge (thin margin, no lip band from below) [p]
  fit_d               scale cap + gill surface so the widest point is D (flared, opened bells) [p]
  shag                low-frequency lumps on the cap outside so the silhouette is not lathe-perfect (scales) [p]
  taper, bend, bend_dir_deg, irreg, pole_fix, n, wav   as gilled.py
"""
import numpy as np

from shapes._lib import bent_stem_warp, phases, wavy_rim
from shapes.gilled import ring_rag_warp

NAME = "inkcap"
PROVEN = False
R = 0.2
DEFAULTS = dict(stem_len_over_cap=2.5, stem_w_over_cap=0.28, cap_h_over_cap=1.6, cap_shape="ovoid", open=0.15,
                egg=0.14, top_p=2.4, flesh=0.08, gill_gap=0.35, apex_taper=0.12, bulb=1.2, bulb_h=0.14, bulb_pow=2.0, taper=0.0,
                bend=0.0, bend_dir_deg=0.0, irreg=0.0,
                ring=False, ring_h=0.12, ring_w=0.22, ring_drop=0.04, ring_t=0.012, ring_rag=0.5, ring_pleat=0.6,
                shag=0.03, hug=0.0, fit_d=False, rim_follow=False, flare=0.12, flare_pow=2.0, pole_fix=True, n=40, under_kind="gills", fork=False, wav=0.25, cap_n=7, segs=64)


def shag_warp(base, z_rim, H, ph, amp):
    """Cap outside not lathe-perfect: overlapping lumps where the big scales lift (S1 'large recurved scales'), growing
    toward the outside (rad / R)^2 so the stem and the inner gill surface stay put [p]."""
    def warp(X, Y, Z, th, rad, z):
        if base:
            X, Y, Z = base(X, Y, Z, th, rad, z)
        t = np.clip((z - z_rim) / H, 0, 1)
        w = (rad / R) ** 2 * (z > z_rim - 0.05 * H)
        n = (0.5 * np.sin(9 * th + 19 * t + ph[0]) + 0.35 * np.sin(14 * th - 27 * t + ph[1])
             + 0.25 * np.sin(5 * th + 41 * t + ph[2]))
        k = 1 + amp * w * n
        return X * k, Y * k, Z
    return warp


def build(p, seed):
    q = dict(DEFAULTS, **(p or {}))
    D = 2 * R
    L = q["stem_len_over_cap"] * D                  # stem foot to the cap's inside apex (the sourced stem length)
    ws = q["stem_w_over_cap"] * D / 2
    H = q["cap_h_over_cap"] * D
    op = q["open"]
    z_apex = L + q["flesh"] * D
    z_rim = z_apex - H
    if z_rim < 0.08 * L:
        raise SystemExit(f"inkcap: cap height {H:.3f} leaves no stem below the margin (stem {L:.3f})")

    def sw(z):                                      # stem radius at height z: base bulb, slight taper to the apex
        h = z / L
        return ws * (1 + (q["bulb"] - 1) * max(0.0, 1 - h / q["bulb_h"]) ** q["bulb_pow"]) * (1 - q["apex_taper"] * h)
    # ---- foot + stem (part 3, 0)
    prof = [(0.0, 0.0, 3)] + ([(ws * 0.12, 0.0006, 3)] if q["pole_fix"] else []) + [(sw(0) * 0.86, 0.008, 3)]
    zs = [0.035 * L, 0.14 * L]
    if q["bulb_h"] != 0.14:   # rows through the club so its shoulder is drawn, not smoothed away [p]
        zs = sorted({round(z, 6) for z in [0.025 * L] + [f * q["bulb_h"] * L for f in (0.35, 0.65, 0.88, 1.0, 1.25)]})
    zr = None
    if q["ring"]:
        # a loose, thin collar low on the stem (S5: movable, often slips down): a short band standing off the stem [p]
        zr, rw, dr, t = q["ring_h"] * L, q["ring_w"] * ws, q["ring_drop"] * L, q["ring_t"] * D
        zs = [z for z in zs if z < zr - dr - 0.02 * L]
        prof += [(sw(z), z, 0) for z in zs]
        prof += [(sw(zr - dr) * 1.0, zr - dr - 0.01 * L, 0),
                 (sw(zr) + rw + t, zr - dr, 0),            # lower free edge, flared
                 (sw(zr) + rw * 0.8 + t, zr, 0),          # outer face up
                 (sw(zr) + rw * 0.55, zr + 0.6 * t, 0),    # top lip, leaning in
                 (sw(zr) + 0.3 * t, zr + 1.5 * t, 0)]     # back onto the stem
        zs = []
    zs += [z for z in (0.32 * L, 0.55 * L) if z > (zr or 0) + 0.05 * L and z < z_rim - 0.04 * L]
    zs += [z_rim - 0.02 * L, L]                            # the stem runs on up inside the cap (hidden: 2 rows)
    prof += [(sw(z), z, 0) for z in sorted(zs)]
    # ---- underside (part 1): from the inner apex down the gill edges to the margin. Free gills: a groove at the top.
    rg = lambda z: sw(z) * (1 + q["gill_gap"]) + op * 0.55 * (R - sw(z)) * (1 - (z - z_rim) / H) ** 2
    r_m = R * (1 - q["egg"]) * (1 - 0.15 * (1 - op)) + op * 0.12 * R     # inner margin radius
    if q["rim_follow"]:   # thin flared margin (grey inkcap): the gill surface runs out to just inside the flared cap
        # edge instead of stopping at the unflared radius (a thick lip band seen from below otherwise) [p]
        e0 = q["top_p"]
        t0 = 0.05
        r_out = R * (1 - t0 ** e0) ** (1 / e0) * (1 - q["egg"] * (1 - op) * (1 - t0) ** 3 + op * q["flare"] * (1 - t0) ** q["flare_pow"])
        r_m = max(r_m, r_m + float(q["rim_follow"]) * (r_out - 0.015 * D - r_m))   # 0..1 of the way out [p]
    r_m0 = r_m
    if q["hug"]:
        r_m = r_m + q["hug"] * (rg(z_rim) * 1.12 - r_m)                     # margin curled in toward the stem
    under = [(sw(L) * 1.06, L - 0.004, 1),                                # groove where the cap flesh meets the stem
             (rg(L - 0.08 * H), L - 0.08 * H, 1),
             (rg(z_rim + 0.15 * H), z_rim + 0.15 * H, 1),
             (0.5 * (rg(z_rim) + r_m), z_rim + 0.02 * H, 1),               # gill ends sweep out to the margin
             (r_m, z_rim + 0.005 * H, 1)]
    prof += under
    # ---- margin and cap outside (part 2): egg -> bell superellipse from the margin up to the apex
    lift = op * 0.08 * H
    if q["hug"]:   # the in-curled lip: from the inner margin round and out to the outside of the cap [p]
        prof += [(r_m + 0.025 * D, z_rim - 0.012 * H - lift, 2),
                 (r_m0 + 0.02 * D, z_rim - 0.016 * H - lift, 2)]
    else:
        prof += [(r_m + (0.035 - 0.023 * float(q["rim_follow"])) * D, z_rim - lift, 2)]   # thin rounded margin
    e = q["top_p"]
    ts = np.linspace(0.05, 1.0, q["cap_n"])
    if q["pole_fix"]:
        ts = np.append(ts[:-1], [0.995, 1.0])
    for t in ts:
        r = R * (1 - t ** e) ** (1 / e)
        r *= 1 - q["egg"] * (1 - op) * (1 - t) ** 3 + op * q["flare"] * (1 - t) ** q["flare_pow"]   # egg: narrow margin; bell: flared
        prof.append((float(max(r, 0.0)), float(z_rim + H * t), 2))
    prof[-1] = (0.0, prof[-1][1], 2)
    if q["fit_d"]:   # an opened, flared bell measures wider than D (grey inkcap: 3.5 cm for a 3 cm plan): scale the
        # cap and gill surface in so the widest point is D again; the stem keeps its sourced width (off by default) [p]
        r0_ = sw(L)                                  # scale about the stem-top radius: gill edges stay off the stem
        k_ = (R - r0_) / (max(r for r, z, part in prof if part in (1, 2)) - r0_)
        prof = [(r0_ + (r - r0_) * k_ if r > r0_ else r, z, part) if part in (1, 2) else (r, z, part)
                for r, z, part in prof]
    if q["taper"]:
        prof = [(r * (1 - q["taper"] * (1 - min(z / z_rim, 1.0)) ** 1.5), z, part) if part in (0, 3) else (r, z, part)
                for r, z, part in prof]
    ph = phases(seed)
    base = wavy_rim(R, ph, q["wav"])
    if q["shag"]:
        base = shag_warp(base, z_rim, H, ph, q["shag"])
    if q["ring"] and q["ring_rag"]:
        base = ring_rag_warp(base, ws, zr, q["ring_w"] * ws, q["ring_drop"] * L, ph, q["ring_rag"], q["ring_pleat"], 1.5)
    warp = bent_stem_warp(base, z_rim, ph, q["bend"], q["bend_dir_deg"], q["irreg"])
    # gills start just past the groove at the inner apex (free); build.py runs radial_t along the underside's arc
    # (under_t "arc"): 0 at the stem top, 1 at the margin
    pts = [(sw(L), L)] + [(r, z) for r, z, _ in under]
    arc = np.cumsum([0.0] + [float(np.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])) for i in range(len(pts) - 1)])
    start = float((arc[1] + 0.25 * (arc[2] - arc[1])) / arc[-1]) if q["gill_gap"] > 0 else 0.0
    return dict(prof=prof, segs=q["segs"], warp=warp, theta=None, under_kind=q["under_kind"], under_t="arc",
                n=q["n"], fork=False, gill_start_t=start, cap_d_units=D, phases=ph, params=q,
                ring_z=zr, stem_top_z=L, z_rim=z_rim)
