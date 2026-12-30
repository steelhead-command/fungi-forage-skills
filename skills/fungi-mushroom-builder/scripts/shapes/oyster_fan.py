"""Oyster / fan (oyster mushroom, Indian oyster, bitter oyster ...): a shell- or kidney-shaped cap on a short stem at its
edge, gills running down into the stem. Grown from funnel.py (a depressed cap whose underside flares smoothly into the
stem, same lathe, same part ids, same bent / tapering / irregular stem from Luke's chanterelle corrections) and the first
real oyster_fan species, the oyster mushroom (29 Oct 2026). Not PROVEN until a species passes both critics and Luke's OK.

How it works: a lathe profile like funnel / gilled (foot 3 -> stem 0 -> decurrent underside 1 -> inrolled margin + top 2),
then a warp that makes the cap eccentric round the stem. Seen from above, the rim follows a limacon round the stem axis,
rho(phi) = 1 + ecc cos(phi) (ecc > 0.5 dents the stem side: kidney / fan outline), scaled so the mean width stays the
cap diameter. Lathe angle theta is re-spaced by arc length round that rim, so the gills (lines of constant theta) leave
the stem as radial lines and end evenly spaced at the margin, the long side getting its share. The stem keeps its own
round section (no remap on the stem), and the warp blends in from the stem top to the rim.

  stem_len_over_cap, stem_w_over_cap   from the profile (plan.py: middle of the sourced ranges)
  cap_h_over_cap   cap top height above the stem top / D [p] unless sourced (cap_height_cm)
  thick            cap flesh thickness at mid radius / D [p] (oyster S5 "Flesh: Thick", no number)
  dip              depth of the dip over the stem / D [p] (S1 "becoming flat or shallowly depressed")
  ecc              how far the stem sits toward the edge: 0 = central, ~0.7 = at the edge (S4 "lateral") [p]
  notch            extra inward dip of the margin beside the stem (kidney sinus) [p]
  lobes            broad low-frequency lobing of the margin (R3/R4 wavy lobed caps) [p]; wav: M1's small rim waves
  squash           width across (perpendicular to the stem side) x [p]
  tilt             far margin up (+) or down (-), x D, growing with distance from the stem [p]
  droop            the margin bends down all round (shell / inrolled look), x D [p]
  lumps            broad up-and-down undulation of the whole cap (top and gills together), x D (R3 lumpy caps) [p]
  incurve          0..1 margin rolled in (S2 "somewhat inrolled when young") [p]
  attachment       decurrent (oyster S3) | adnate | free: where the gill surface meets the stem
  under_drop       how far the decurrent gill surface runs down onto the stem, x stem length [p]
  under_r0, under_rise   adnate / free only: first gill ring radius x stem radius (1.25) and its rise x 0.1 D (1.0):
                   lower + wider = gills leave a narrow stem at a shallow angle, no painted skirt (bitter oyster) [p];
                   under_lift x every underside rise (1.0; < 1 = flatter gill surface: gills end at the stem, not decurrent)
  bend, bend_dir_deg, taper, irreg, stem_rows   as funnel.py (bend_dir 180 = foot out away from the long side) [p]
  dip_core         depth share of the ring at 0.2 R in the dip (0.85: a shallow cone, whose tip pinches the shading;
                   ~0.97: a flat-bottomed dip, no pole dent / pinpoint; oyster round 2 realism) [p]
  margin_k         margin thickness x (1 = as before; 0.5 = a thinner lip) [p]
  lip_under        how many of the margin's lip points take the underside (gill) colour instead of the cap top's (0, 1, 2:
                   no cap-coloured band round the rim seen from below; oyster round 2 realism "pie crust") [p]
  edge_thin        0..1: the cap top runs down to the margin as a straight wedge instead of a rounded shoulder (thick over
                   the stem, thin knife edge; Indian oyster round 2 myco "thin the cap toward the edge") [p]
  rim_lobes        [count, amp, z_k]: a second, tighter wave on the margin only (count lobes round the rim, radial
                   scallop amp x R, vertical ruffle z_k x amp), over the broad lobes / lumps (R4/R5 crimped margins) [p]
  short_flat       k >= 0: on the short (stem) side the cap top is lowered toward the stem top (gills and top together) by
                   (local rim radius / mean)^k, so the full cap rise is not squeezed into a vertical wall beside the stem (Indian oyster
                   round 2 realism: "vertical wall-like side at the left rim") [p]
  inroll           [share, depth x D]: the outer share of R curls down and back in under the gill ends (convex shell
                   with an inrolled margin; the gill surface ends behind the lip; replaces the incurve lip rows). Bitter
                   oyster round 1 myco: S1 "convex with an inrolled margin" [p]; None = off
  foot_rag         ragged, uneven stem-end lip (x D), so the foot reads torn from the wood, not a smooth dome [p]
  pole_fix         tiny last ring at the cap apex and the foot (no texture starburst) [p]
  n                gill parameter (crests round the rim = 2n per tier, fmb_common.underside_pattern)
"""
import math

import numpy as np

from shapes._lib import bent_stem_warp, phases

NAME = "oyster_fan"
PROVEN = False
R = 0.35
DEFAULTS = dict(stem_len_over_cap=0.3, stem_w_over_cap=0.16, cap_h_over_cap=0.3, thick=0.12, dip=0.04, ecc=0.7,
                notch=0.12, lobes=0.06, lumps=0.0, wav=0.3, squash=1.0, tilt=0.0, droop=0.03, incurve=0.5, attachment="decurrent",
                under_drop=0.0, under_r0=1.25, under_rise=1.0, under_lift=1.0, dip_core=0.85, margin_k=1.0, lip_under=0, edge_thin=0.0, rim_lobes=None, short_flat=0.0, inroll=None, foot_rag=0.0, bend=0.08, bend_dir_deg=180.0, taper=0.15, irreg=0.04, stem_rows=1, pole_fix=True,
                n=28, under_kind="gills", fork=False, segs=64)


def _outline(q, ph, k=2048):
    """Unit rim radius round the stem (polar angle phi from the long side, +x), before scaling."""
    phi = np.linspace(0, 2 * np.pi, k, endpoint=False)
    e = q["ecc"]
    rho = 1 + e * np.cos(phi)
    rho -= q["notch"] * np.exp(-((np.angle(np.exp(1j * (phi - np.pi)))) / 0.45) ** 2)       # kidney sinus by the stem
    rho *= 1 + q["lobes"] * (0.6 * np.sin(2 * phi + ph[0]) + 0.5 * np.sin(3 * phi + ph[1]) + 0.3 * np.sin(5 * phi + ph[2])
                             ) * (0.4 + 0.6 * (1 + np.cos(phi)) / 2)                           # lobes mostly on the long side
    return phi, np.maximum(rho, 0.08)


def build(p, seed):
    q = dict(DEFAULTS, **(p or {}))
    D = 2 * R
    L = q["stem_len_over_cap"] * D
    ws = q["stem_w_over_cap"] * D / 2
    th_ = q["thick"] * D
    # ---- foot + stem (3, 0): widest at the top where it flares into the gills
    prof = [(0.0, 0.0, 3)] + ([(ws * 0.1, 0.0005, 3)] if q["pole_fix"] else []) + [(ws * 0.8, 0.005, 3), (ws * 0.95, 0.05 * L, 0)]
    nst = 3 + int(q["stem_rows"])
    for t in np.linspace(0.25, 1.0, nst):
        prof.append((ws * (1 + 0.12 * t ** 3), t * L * (1 - q["under_drop"]), 0))
    # ---- underside (1): the gill surface flares out of the stem like a funnel and runs out to the margin
    att = q["attachment"]
    zt = L * (1 - q["under_drop"])
    if att == "decurrent":
        U = [(ws * 1.3, zt + 0.03 * D), (ws * 1.8, zt + 0.07 * D), (R * 0.5, zt + 0.115 * D), (R * 0.7, zt + 0.145 * D),
             (R * 0.86, zt + 0.16 * D), (R * 0.96, zt + 0.165 * D)]
    else:
        # under_r0 / under_rise: first gill ring radius (x stem radius) and its rise above the stem top (x 0.1 D); 1.25 / 1
        # = as before. A narrow stem (bitter oyster) made that first step a near-vertical skirt of painted gills; a
        # wider, lower first ring lets the gills leave the stem at a shallow angle and end there [p]
        r0u, ru = q["under_r0"], q["under_rise"]
        k_ = q["under_lift"]   # x every rise above the stem top (1 = as before; < 1 = flatter gill surface, less funnel)
        U = [(ws * r0u, zt + k_ * 0.1 * ru * D), (R * 0.5, zt + k_ * (0.1 + 0.03 * ru) * D), (R * 0.75, zt + k_ * 0.15 * D),
             (R * 0.96, zt + k_ * 0.165 * D)]
    if q["inroll"]:   # gill surface ends behind the rolled lip (bitter oyster round 1 myco) [p]
        sh_ = q["inroll"][0]
        r_g = R * (1 - 0.7 * sh_)
        U = [(r, z) for r, z in U if r < r_g * 0.97] + [(r_g, U[-1][1])]
    prof += [(r, z, 1) for r, z in U]
    # ---- inrolled margin + cap top (2): thick flesh, a shallow dip over the stem
    zr = U[-1][1]
    inc = q["incurve"]
    Ht = max(q["cap_h_over_cap"] * D - (zr - zt), th_)            # top's rise above the rim
    # thin, rounded, slightly inrolled margin; the flesh thickens toward the stem (S5 "thick") [p]
    mk, lu, et = q["margin_k"], int(q["lip_under"]), float(q["edge_thin"])
    if q["inroll"]:   # lip hangs below the gill ends and curls back in under them; the roll shows the cap skin [p]
        sh_, dp_ = q["inroll"]
        dz = dp_ * D
        prof += [(R * (1 - 0.95 * sh_), zr - 0.45 * dz, 2),   # tip, turned in and up under the gills
                 (R * (1 - 0.6 * sh_), zr - dz, 2),           # bottom of the roll
                 (R * (1 - 0.15 * sh_), zr - 0.7 * dz, 2),    # outer face
                 (R * 0.995, zr + 0.1 * dz, 2)]               # widest point, into the dome
    else:
        prof += [(R * (0.995 - 0.03 * inc), zr + mk * (0.01 * D - 0.015 * inc * D), 1 if lu >= 1 else 2),
                 (R * 0.99, zr + mk * 0.022 * D, 1 if lu >= 2 else 2)]
    prof += [(R * 0.95, zr + (1 - et) * (0.5 + 0.5 * mk) * 0.3 * Ht + et * 0.1 * Ht, 2),
             (R * 0.84, zr + ((1 - et) * 0.66 + et * 0.33) * Ht, 2), (R * 0.64, zr + ((1 - et) * 0.92 + et * 0.68) * Ht, 2),
             (R * 0.4, zr + Ht - (1 - et) * 0.35 * q["dip"] * D - et * 0.1 * Ht, 2), (R * 0.2, zr + Ht - q["dip_core"] * q["dip"] * D, 2)]
    if q["pole_fix"]:
        prof.append((R * 0.07, zr + Ht - 0.98 * q["dip"] * D, 2))
    prof.append((0.0, zr + Ht - q["dip"] * D, 2))
    # ---- stem taper toward the foot (as funnel.py)
    if q["taper"]:
        prof = [(r * (1 - q["taper"] * (1 - min(z / L, 1.0)) ** 1.5), z, part) if part in (0, 3) else (r, z, part)
                for r, z, part in prof]
    ph = phases(seed)
    phi, rho = _outline(q, ph)
    # scale so the mean width over 18 directions (check.py's cap diameter) is 2 (x R)
    X0, Y0 = rho * np.cos(phi), rho * np.sin(phi) * q["squash"]
    ext = [np.ptp(X0 * math.cos(a) + Y0 * math.sin(a)) for a in np.linspace(0, np.pi, 18, endpoint=False)]
    rho = rho * 2.0 / float(np.mean(ext))
    # arc length round the rim -> theta re-spacing (gills end evenly spaced at the margin)
    xr, yr = rho * np.cos(phi), rho * np.sin(phi) * q["squash"]
    ds = np.hypot(np.diff(np.append(xr, xr[0])), np.diff(np.append(yr, yr[0])))
    S = np.concatenate([[0], np.cumsum(ds)])
    phig = np.append(phi, 2 * np.pi)
    rhog = np.append(rho, rho[0])
    r0 = ws * 1.12
    stem_w = bent_stem_warp(None, L, ph, q["bend"], q["bend_dir_deg"], q["irreg"]) or (lambda X, Y, Z, *_: (X, Y, Z))

    def warp(X, Y, Z, th, rad, z):
        th = np.broadcast_to(th, X.shape)
        rad = np.broadcast_to(rad, X.shape)
        z = np.broadcast_to(z, X.shape)
        cap = z > zt * 0.999 + 1e-6
        t = np.clip((rad - r0) / (R - r0), 0, 1) * cap
        s = t * t * (3 - 2 * t)
        Phi = np.interp(th / (2 * np.pi) * S[-1], S, phig)
        f = np.interp(Phi, phig, rhog)
        a = th + s * (Phi - th)
        rr = rad * (1 + s * (np.interp(a, phig, rhog) - 1))
        # M1-style small rim waves, growing toward the margin
        w = (rad / R) ** 2 * cap
        rr = rr * (1 + q["wav"] * w * (0.02 * np.sin(5 * th + ph[1]) + 0.012 * np.sin(9 * th + ph[2])))
        if q["rim_lobes"]:   # tighter margin-only wave: scallops in the outline + a vertical ruffle [p]
            nl_, am_, zk_ = q["rim_lobes"]
            wr = np.clip((rad / R - 0.6) / 0.4, 0, 1) ** 2 * cap
            wave = np.sin(nl_ * th + ph[0] + 0.6 * np.sin(2 * th + ph[1])) * (0.75 + 0.25 * np.sin(3 * th + ph[2]))
            rr = rr * (1 + am_ * wr * wave)
            zr_ = zk_ * am_ * R * wr * np.cos(nl_ * th + ph[0] + 0.6 * np.sin(2 * th + ph[1]))
        else:
            zr_ = 0.0
        Xn = rr * np.cos(a)
        Yn = rr * np.sin(a) * (1 + (q["squash"] - 1) * s)
        if q["short_flat"]:   # short side: lower the top's rise above the rim where the rim is close to the stem [p]
            g = np.clip(np.interp(a, phig, rhog) / float(np.mean(rhog)), 0, 1) ** q["short_flat"]
            Z = np.where(cap, zt + (Z - zt) * (1 - s * (1 - g)), Z)
        Zn = Z + zr_ + cap * (q["wav"] * w * (0.025 * np.sin(4 * th + ph[2]) + 0.012 * np.sin(7 * th + ph[0])) * D
                        + q["tilt"] * D * s * np.clip(Xn / (R * f.max()), -1, 1) - q["droop"] * D * s ** 3
                        + q["lumps"] * D * s * (0.5 * np.sin(3 * th + ph[0] + 4 * t) + 0.35 * np.sin(5 * th + ph[1] - 3 * t)
                                                + 0.25 * np.sin(2 * th + ph[2] + 7 * t)))
        Xs, Ys, Zs = stem_w(X, Y, Z, th, rad, z)
        if q["foot_rag"]:   # torn foot lip: the outer foot ring moves up / down round the stem [p]
            lip = (z < 0.0051) & (z < 0.05 * L) & (rad > 1e-6)   # the foot lip point (z 0.005), not the stem
            Zs = Zs + lip * q["foot_rag"] * D * (0.6 * np.sin(3 * th + ph[1]) + 0.4 * np.sin(7 * th + ph[2]) + 0.3 * np.sin(11 * th + ph[0]))
        return np.where(cap, Xn, Xs), np.where(cap, Yn, Ys), np.where(cap, Zn, Zs)
    return dict(prof=prof, segs=q["segs"], warp=warp, theta=None, under_kind=q["under_kind"], n=q["n"],
                fork=q["fork"], gill_start_t=0.0, cap_d_units=D, phases=ph, params=q, stem_top_z=zt)
