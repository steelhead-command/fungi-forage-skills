"""Gilled cap on a central stem (button mushroom, shiitake, deceiver, wine cap, blue knight ...): the generator every gilled
species reuses. Grown from funnel.py (same lathe, same part ids, same bent / tapering / irregular stem from Luke's
chanterelle corrections) and the first real gilled species, the button mushroom (29 Oct 2026). Not PROVEN until a
species passes both critics and Luke's OK.

Profile, foot to cap apex (r, z, part): foot (3) -> stem (0, with an optional thin hanging ring) -> underside (1: the
gill-edge surface; free / adnexed gills leave a groove round the stem apex) -> incurved margin + cap top (2).
Units: cap diameter D = 0.7 model units; the plan's cm_per_unit makes them centimetres. Every ratio below is a drawing
choice [p] unless the plan sets it from the profile's sourced ranges (stem_len_over_cap, stem_w_over_cap, attachment,
cap_shape, and cap_h_over_cap when a cap height is sourced).

  stem_len_over_cap, stem_w_over_cap   from the profile (plan.py: middle of the sourced ranges)
  cap_h_over_cap   apex height above the stem top / D [p] unless sourced
  cap_shape        convex | hemispherical | flat | conical | campanulate | umbonate | depressed (+ umbo)
  incurve          0..1 margin rolled in under the cap (young convex caps) [p]
  attachment       free | adnexed | adnate | decurrent (from the profile)
  gill_depth       gill breadth / D [p] (the underside's relief and the free groove)
  gill_gap         free gills: how far the gills stop short of the stem, x stem radius [p]
  bulb, club       foot swelling / base widening [p]; taper, bend, bend_dir_deg, irreg as funnel.py [p]
  ring, ring_h, ring_w, ring_drop, ring_t   thin hanging ring: on/off (profile), height on the stem [p], reach x stem
                   radius [p], hang x stem length [p], thickness x D [p]; ring_rag 0..1 torn, uneven lower edge [p];
                   ring_double: a thin drooping skirt plus a narrower lower rim (two stacked edges, a "double ring"),
                   stem the same width above and below; ring_pleat 0..1 how much the edge wobbles in and out [p];
                   ring_teeth [count, depth]: notched, toothed lower edge (a "cogwheel" ring), depth x ring_drop;
                   [0, 0] = off [p]. The build gets ring_idx (attach, edge, end rows of prof) for ring_look (single
                   and double rings)
  stem_top_row     0 = off; else an extra stem row at (1 - x) * stem length: crisp adnate join on tall stems [p]
  margin_thin      0..1 cap flesh tapers toward a thin margin and the gill surface runs out to near the rim (no
                   bare pillow-rolled band between the gill ends and the edge); 0 = off [p]
  club_mid         0..1 with foot_round: club also widens the 0.13 L row, so the stem widens steadily downward (no waist
                   above the foot bowl; snowbank fairy helmet round 2, S6 "enlarged downward") [p]; 0 = as before
  foot_round       0..1 rounded, swollen foot: a bowl-shaped underside up to the bulb's widest row (no flat end disc) [p]
  inroll           [share, depth]: the outer share of R curls down and in under the gill ends (inrolled margin; the
                   lip hides the outer gills), depth x gill_depth below the gill end; None = off [p] (shiitake round 1)
  rim_shell        [share, rim t x D, curl x D]: the outer share of R becomes a thin shell that follows the gill surface,
                   thinning to rim t at the edge, and the edge tip hangs curl below the gill ends, tucked slightly in (a
                   thin, slightly inrolled margin, not a rounded pillow edge); None = off [p] (beech mushroom round 2)
  dec_run          decurrent gills: share of the stem length they run down (default 0.12) [p]
  apex_flare       stem widens by this share of its radius into the cap (default 0.05, the old fixed flare) [p]
  sinuate          0..1 adnate gills rise in a small notch just before the stem (sinuate attachment); 0 = off [p]
  dome_e, dip      cap dome superellipse exponent (None = the cap_shape's) and depressed-centre [depth x H, radius x R]
                   (None = [0.25, 0.35]); saffron milk cap: low round-shouldered cap with a wide central dip [p]
  vase             [rise x D, pow]: underside + cap lifted outward from the stem (vase / funnel-shaped mature cap,
                   gills climbing from the stem); None = off [p]
  pole_fix         tiny last rings at the cap apex and the stem foot: no texture wedges (starburst) there [p]
  n, wav           gill parameter (crests at the rim = 2n per tier, see fmb_common.underside_pattern), rim waviness
"""
import math

import numpy as np

from shapes._lib import bent_stem_warp, cap_dome, phases, wavy_rim

NAME = "gilled"
PROVEN = False
R = 0.35
DEFAULTS = dict(stem_len_over_cap=0.7, stem_w_over_cap=0.18, cap_h_over_cap=0.38, cap_shape="convex", umbo=0.0,
                incurve=0.5, attachment="adnate", gill_depth=0.08, gill_gap=0.45, bulb=1.0, club=0.0, club_mid=0.0,
                taper=0.0, bend=0.0, bend_dir_deg=0.0, irreg=0.0,
                ring=False, ring_h=0.62, ring_w=0.35, ring_drop=0.08, ring_t=0.009, ring_rag=0.5, ring_double=False,
                ring_pleat=1.0, ring_teeth=(0, 0.0), pole_fix=False, stem_top_row=0.0, margin_thin=0.0, foot_round=0.0, inroll=None, sinuate=0.0,
                rim_shell=None, apex_flare=0.05, dec_run=0.12, dome_e=None, dip=None, dome_hmin=0.2, vase=None,
                n=40, under_kind="gills", fork=False, wav=0.4, dome_n=6, segs=64)


def ring_rag_warp(base, ws, zr, rw, dr, ph, rag, pleat=1.0, below=1.5, teeth=(0, 0.0)):
    """A real ring is not a lathe-perfect sleeve: its lower edge hangs unevenly and is torn in places [p]."""
    import numpy as np

    def warp(X, Y, Z, th, rad, z):
        if base:
            X, Y, Z = base(X, Y, Z, th, rad, z)
        on = (z > zr - below * dr) & (z < zr + 0.5 * dr) & (rad > ws * 1.03)
        w = np.clip((rad - ws) / max(rw, 1e-6), 0, 1) * on
        n1 = 0.5 * np.sin(7 * th + ph[0]) + 0.3 * np.sin(13 * th + ph[1]) + 0.2 * np.sin(23 * th + ph[2])
        n2 = 0.6 * np.sin(5 * th + ph[2]) + 0.4 * np.sin(11 * th + ph[0])
        k = 1 + pleat * rag * 0.12 * w * n1
        dz = rag * 0.6 * dr * w * (0.5 + 0.5 * n2)
        if teeth[0]:   # cogwheel: the lower edge pulled up between teeth (notches), teeth hang down [p]
            tw = 0.5 + 0.5 * np.cos(teeth[0] * th + ph[1])
            dz = dz + teeth[1] * dr * w * w * (tw ** 2 - 0.5)
        return X * k, Y * k, Z - dz
    return warp


def build(p, seed):
    q = dict(DEFAULTS, **(p or {}))
    D = 2 * R
    L = q["stem_len_over_cap"] * D
    ws = q["stem_w_over_cap"] * D / 2
    g = q["gill_depth"] * D
    att = q["attachment"]
    # ---- foot + stem (part 3, 0)
    fr = q["foot_round"]
    if fr:   # spring fieldcap round 2 (myco: flat dark cut disc, no swollen foot) [p]: the bulb's widest row at ~7% of L,
        # a rounded bowl underneath (quarter ellipse, fr = its height share), easing back to the stem by ~13% of L
        rb, zb = ws * (0.98 * q["bulb"] + q["club"]), 0.07 * L
        bowl = [(rb * math.sin(a_), zb * (1 - fr * math.cos(a_)), 3 if i < 2 else 0)
                for i, a_ in enumerate((0.55, 0.95, 1.3))]
        prof = [(0.0, zb * (1 - fr), 3)] + bowl + [(rb, zb, 0), (ws * (1 + 0.5 * (q["bulb"] - 1) + q["club_mid"] * q["club"]), 0.13 * L, 0),
                                                    (ws * (1 + 0.7 * q["club"] + 0.15 * (q["bulb"] - 1)), 0.30 * L, 0)]
    else:
        prof = [(0.0, 0.0, 3)] + ([(ws * 0.12, 0.0006, 3)] if q["pole_fix"] else []) + [(ws * 0.82 * max(q["bulb"], 0.9), 0.006, 3),
                (ws * (0.98 * q["bulb"] + q["club"]), 0.06 * L, 0), (ws * (1 + 0.7 * q["club"] + 0.15 * (q["bulb"] - 1)), 0.30 * L, 0)]
    if q["ring"] and q["ring_double"]:
        # thin membranous skirt that flares out then droops, with a narrower second rim just below its edge (two
        # stacked edges); the shell is ring_t thick and returns onto the stem at the same radius (no sleeve step) [p]
        zr, rw, dr, t = q["ring_h"] * L, q["ring_w"] * ws, q["ring_drop"] * L, q["ring_t"] * D
        # ring_look rows (dark honey fungus round 2): underside = lower rim + the upper membrane's underside and edge,
        # top face = the membrane's upper face back onto the stem
        ring_idx = (len(prof), len(prof) + 7, len(prof) + 9)
        z2, rw2 = zr - 0.6 * dr, 0.7 * rw
        sw = lambda z: ws * (1 + 0.15 * (q["bulb"] - 1))                       # stem radius, no step
        prof += [(sw(z2), z2, 0),                                                # lower rim: a short thin flange
                 (sw(z2) + rw2, z2 - 1.1 * dr, 0), (sw(z2) + rw2 + t, z2 - 1.1 * dr + 0.7 * t, 0),
                 (sw(z2) + 0.4 * t, z2 + 1.2 * t, 0),
                 (ws, zr, 0), (ws + 0.6 * rw, zr - 0.18 * dr, 0),               # upper membrane: out, then droops
                 (ws + rw, zr - dr, 0), (ws + rw + t, zr - dr + 0.7 * t, 0),
                 (ws + 0.6 * rw + t, zr - 0.18 * dr + t, 0), (ws + 0.4 * t, zr + 1.2 * t, 0)]
    elif q["ring"]:
        zr, rw, dr, t = q["ring_h"] * L, q["ring_w"] * ws, q["ring_drop"] * L, q["ring_t"] * D
        ring_idx = (len(prof), len(prof) + 2, len(prof) + 3)    # attach, edge, end rows (underside, then top face)
        prof += [(ws, zr, 0),                              # skirt attached here; it hangs down and out
                 (ws + rw, zr - dr, 0),                    # inner face down to the lower edge
                 (ws + rw + t, zr - dr + 0.8 * t, 0),      # round the thin edge
                 (ws * 1.02 + t, zr + 1.6 * t, 0)]         # outer face back up onto the stem
    else:
        zr = ring_idx = None
        prof += [(ws, 0.62 * L, 0)]
    prof += [(ws * 1.02, 0.86 * L, 0)]
    if q["stem_top_row"]:   # extra stem row just under the cap: subsurf on a long last stem segment rounds the stem /
        # underside corner into an upward fillet that reads (and measures) as decurrent on tall stems (wine cap) [p]
        prof += [(ws * (1 + 0.9 * q["apex_flare"]), (1 - q["stem_top_row"]) * L, 0)]
    prof += [(ws * (1 + q["apex_flare"]), L, 0)]  # slight flare into the cap
    # ---- underside (part 1): gill edges; free gills leave a groove round the stem apex
    r_in = ws * (1 + q["gill_gap"]) if att in ("free", "adnexed") else ws * 1.12
    if att == "decurrent":
        # dec_run: share of L the gills run down the stem (default 0.12 = the old fixed run; "slightly / weakly
        # decurrent" on a long stem reads better shorter, dark honey fungus 30 Oct) [p]
        dr_ = q["dec_run"]
        prof[-1] = (ws * 1.05, L - dr_ * L, 0)
        under = [(ws * 1.35, L - dr_ / 6 * L, 1), (R * 0.5, L + 0.15 * g, 1), (R * 0.82, L + 0.45 * g, 1), (R * 0.95, L + 0.8 * g, 1)]
    elif att in ("free", "adnexed"):
        top = 0.55 if att == "free" else 0.3
        under = [(ws * 1.10, L + top * g, 1), (r_in, L + 0.3 * g, 1), (R * 0.55, L, 1), (R * 0.85, L + 0.35 * g, 1),
                 (R * 0.95, L + 0.85 * g, 1)]
    else:  # adnate
        under = [(ws * 1.25, L + 0.05 * g, 1), (R * 0.55, L, 1), (R * 0.85, L + 0.35 * g, 1), (R * 0.95, L + 0.85 * g, 1)]
        if q["sinuate"]:   # shiitake round 1 (myco: "sinuate (notched) to adnate"): the gill edge rises just off the
            # stem, then dips back to the stem top: a small notch [p]
            sn_ = q["sinuate"]
            under = [(ws * 1.18, L + 0.55 * sn_ * g, 1), (ws * 1.6, L + 0.2 * sn_ * g, 1), (ws * 2.3, L, 1)] + under[1:]
    prof += under
    # ---- incurved margin and cap top (part 2)
    z_rim = L + 1.25 * g
    inc = q["incurve"]
    H = max(q["cap_h_over_cap"] * D - (z_rim - L), q["dome_hmin"] * D)   # dome_hmin: floor on the dome height x D (0.2 = old) [p]
    dome = cap_dome(R, z_rim, H, q["cap_shape"], n=q["dome_n"], umbo=q["umbo"], pole_gap=0.07 if q["pole_fix"] else 0.0,
                    e=q["dome_e"], dip=q["dip"])
    mt = q["margin_thin"]
    if mt:   # spring fieldcap round 1 (myco: thick blunt margin, bare band past the gill ends) [p]: the outer underside
        # rises toward the cap top so the flesh tapers to ~1/3 (mt 1) at the rim, the gill surface reaches ~0.99 R and
        # the margin row sits just outside it, between the gill ends and the first dome ring
        dr_ = sorted((r_, z_) for r_, z_, _ in dome)
        zd = lambda r_: float(np.interp(r_, [d[0] for d in dr_], [d[1] for d in dr_]))
        n_u = len(under)
        for i in range(len(prof) - n_u, len(prof)):
            r_, z_, pt_ = prof[i]
            if i == len(prof) - 1:
                r_ = R * (0.95 + 0.04 * mt)
            w_ = np.clip((r_ / R - 0.55) / 0.4, 0, 1)
            prof[i] = (r_, z_ + mt * w_ * (2 / 3) * max(zd(min(r_, dr_[-1][0])) - z_, 0.0), pt_)
        under = prof[len(prof) - n_u:]
        zl_ = under[-1][1]
        rim_r = R * (0.985 - 0.04 * inc) * (1 - mt) + R * 0.997 * mt
        prof += [(rim_r, (1 - mt) * (z_rim - (0.15 + 0.45 * inc) * g) + mt * (0.55 * zl_ + 0.45 * dome[0][1]), 2)]
    else:
        prof += [(R * (0.985 - 0.04 * inc), z_rim - (0.15 + 0.45 * inc) * g, 2)]
    if q["inroll"]:   # shiitake round 1 (myco: "incurved margin"; the gill face ran flat out to the edge): replace the
        # rim row with a lip that hangs below the gill ends and curls back in under them, so the outer share of R reads
        # as rolled under; the gill surface ends behind the lip [p]
        sh_, dp_ = q["inroll"]
        prof.pop()
        i_last = len(prof) - 1
        r_g = min(prof[i_last][0], R * (1 - 0.7 * sh_))
        z_g = prof[i_last][1]
        prof[i_last] = (r_g, z_g, 1)
        dz = dp_ * g
        prof += [(R * (1 - 0.95 * sh_), z_g - 0.45 * dz, 2),   # tip, turned in and up under the gills
                 (R * (1 - 0.6 * sh_), z_g - dz, 2),           # bottom of the roll
                 (R * (1 - 0.15 * sh_), z_g - 0.7 * dz, 2),    # outer face
                 (R * 0.995, z_g + 0.1 * g, 2)]                # widest point, into the dome
    if q["rim_shell"]:   # beech mushroom round 2 (myco + realism: every cap a thick pillow with a fat rounded edge; S2
        # "slightly inrolled margin"): the dome's outer share is pulled down onto the gill surface + a thickness that
        # eases to rim t at the edge, and the rim row becomes a thin tip hanging curl below the gill ends [p]
        sh_, tr_, cu_ = q["rim_shell"]
        us_ = sorted((r_, z_) for r_, z_, _ in under)
        zu = lambda r_: float(np.interp(r_, [u[0] for u in us_], [u[1] for u in us_]))
        r0_ = (1 - sh_) * R
        for i, (r_, z_, pt_) in enumerate(dome):
            if r_ > r0_:
                w_ = min((r_ - r0_) / (R - r0_), 1.0)
                b_ = w_ * w_ * (3 - 2 * w_)
                dome[i] = (r_, (1 - b_) * z_ + b_ * min(zu(r_) + tr_ * D, z_), pt_)
        zl_ = under[-1][1]
        rl_ = under[-1][0]
        prof[-1] = (rl_ + 0.2 * (R - rl_), zl_ - cu_ * D, 2)      # tip: turned down, inside the widest point
        dome[0] = (R * 0.998, zl_ - 0.15 * cu_ * D + 0.5 * tr_ * D, 2)             # outer face, thin edge
    prof += dome
    if q["vase"]:   # saffron milk cap (S2 "Older specimens are vase-shaped"; R4 edge-on: the gill surface climbs from the
        # stem to the margin): every underside + cap point beyond the stem is lifted by rise x D x t^pow, t = 0 at the
        # stem wall -> 1 at the rim, so the gills leave the stem at a steep, decurrent-looking angle and the cap top
        # becomes a shallow funnel round its centre; None = off [p]
        rs_, pw_ = q["vase"]
        r0_ = ws * 1.05
        prof = [(r_, z_ + rs_ * D * float(np.clip((r_ - r0_) / (R - r0_), 0, 1)) ** pw_, pt_) if pt_ in (1, 2) else (r_, z_, pt_)
                for r_, z_, pt_ in prof]
    # ---- stem taper toward the foot (as funnel.py)
    if q["taper"]:
        prof = [(r * (1 - q["taper"] * (1 - min(z / L, 1.0)) ** 1.5), z, part) if part in (0, 3) else (r, z, part)
                for r, z, part in prof]
    ph = phases(seed)
    base = wavy_rim(R, ph, q["wav"])
    if q["ring"] and q["ring_rag"]:
        base = ring_rag_warp(base, ws, zr, q["ring_w"] * ws, q["ring_drop"] * L, ph, q["ring_rag"], q["ring_pleat"],
                             2.6 if q["ring_double"] else 1.5, tuple(q["ring_teeth"]))
    warp = bent_stem_warp(base, L, ph, q["bend"], q["bend_dir_deg"], q["irreg"])
    # where the gills start, as the build's radial_t (0 where the underside leaves the stem, 1 at its outer end)
    r0, r1 = ws * 1.05, under[-1][0]
    start = {"free": (r_in - r0) / (r1 - r0) + 0.01, "adnexed": (r_in - r0) / (r1 - r0) * 0.5}.get(att, 0.0)
    return dict(prof=prof, segs=q["segs"], warp=warp, theta=None, under_kind=q["under_kind"],
                n=q["n"], fork=q["fork"], gill_start_t=start, cap_d_units=D, phases=ph, params=q,
                ring_z=zr, stem_top_z=L, ring_idx=ring_idx)
