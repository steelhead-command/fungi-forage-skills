"""Shelf / bracket (polypores and other sessile brackets on wood: northern red belt, noble polypore). Built 29 Oct 2026
(northern red belt); not PROVEN until its first species passes both critics and Luke.

Grown from funnel.py (a lathe profile of (r, z, part) rows, M1's wavy rim, the same seed use) and oyster_fan.py (an
outline warped away from a circle, lobes, lumps). The lathe runs a half turn (theta -90..90 deg) round a vertical axis
that lies IN the wood surface: the open back of the sheet (its two side edges at theta +-90 deg) closes into the lens-
shaped attachment on the wood (thickest in the middle, rim-thin at the two ends), the bracket stands out along +x.
No stem: part ids 1 (pore / gill / tooth underside) and 2 (cap top) only. Back face left open (it sits in the wood).

Measured from the wall: r = 0 is the attachment line, r = R the rim; width (across, along y) = 2 R = 1 unit (the plan's
cap diameter = the sourced "across" size), depth (front to back, along x) = depth_over_cap x width (from a sourced depth
when the profile has one; the outline is a half ellipse, the rim's own roll keeps its thickness all round).

Parameters (ratios to the width unless said; every one a drawing choice [p] unless the plan sourced it):
  depth_over_cap   front-to-back depth / width (sourced when the profile gives a depth; else 0.5 = half disc)
  thick_over_cap   thickness at the wood (centre of the attachment)
  margin_over_cap  thickness of the rounded rim (marginal roll)
  rim_w            how far the rounded rim rolls out beyond the top/under surfaces (share of the margin thickness)
  hoof             0 flat convex shelf .. 1 hoof: top steeper near the rim, underside dropping toward the wood
  under_drop       how far the underside falls toward the wood (x width; a fillet into the wood, no hard seam)
  top_p            convexity of the top (higher = fuller shoulder)
  wav, lobes, lumps, droop, asym, tilt   M1 rim waves, low lobes round the outline, whole-surface undulation, front edge
                   hanging down, one side wider than the other, the whole bracket tipped (slight upward angle)
  n                underside parameter (pores per model unit: plan.py sets it from a sourced pore density)
  segs, top_rows, under_rows, rim_rows   mesh resolution
"""
import numpy as np

from shapes._lib import phases, wavy_rim

NAME = "shelf"
PROVEN = False
R = 0.5
DEFAULTS = dict(depth_over_cap=0.5, thick_over_cap=0.3, margin_over_cap=0.06, rim_w=0.45, hoof=0.0, under_drop=0.05,
                top_p=1.6, n=60, under_kind="pores", wav=0.5, lobes=0.0, lumps=0.0, droop=0.0, asym=0.0, tilt=0.0,
                segs=48, top_rows=9, under_rows=7, rim_rows=7)


def build(p, seed):
    q = dict(DEFAULTS, **(p or {}))
    D = 2 * R
    T = q["thick_over_cap"] * D
    m = q["margin_over_cap"] * D
    rw = q["rim_w"] * m                                   # rim roll beyond the surfaces
    R_in = R - rw                                         # where the flat surfaces meet the rim roll
    hoof = q["hoof"]
    drop = q["under_drop"] * D * (1 + 1.5 * hoof)
    prof = []
    # underside: from the wood (r 0, lowest: it curves down into the wood, no hard step) out to the rim roll
    for t in np.linspace(0.0, 1.0, q["under_rows"], endpoint=False):
        prof.append((float(R_in * t), float(-drop * (1 - t) ** (2.0 - hoof)), 1))
    # rounded rim roll: a half superellipse round the margin, lower half in the underside part, upper half in the top
    for a in np.linspace(-np.pi / 2, np.pi / 2, q["rim_rows"]):
        c, s = np.cos(a), np.sin(a)
        prof.append((float(R_in + rw * abs(c) ** 0.8), float(m / 2 + m / 2 * np.sign(s) * abs(s) ** 0.9),
                     1 if a < -1e-9 else 2))
    # top: convex from the rim back up to the wood; hoof = fuller shoulder near the rim
    ex = q["top_p"] + 1.2 * hoof
    for t in np.linspace(1.0, 0.0, q["top_rows"])[1:]:
        prof.append((float(R_in * t), float(m + (T - m) * (1 - t ** ex) ** (0.85 - 0.35 * hoof)), 2))
    ph = phases(seed, 5)
    a_ = max(q["depth_over_cap"] * D - rw, 1e-3)          # half-ellipse outline (inside the rim roll): semi-axes a_, R_in
    b_ = R_in
    rim_w = wavy_rim(R, ph, q["wav"])
    lobes, lumps, droop, asym, tilt = q["lobes"], q["lumps"], q["droop"], q["asym"], q["tilt"]

    def warp(X, Y, Z, th, rad, z):
        s = (a_ * b_ / np.sqrt((b_ * np.cos(th)) ** 2 + (a_ * np.sin(th)) ** 2)) / R_in
        s = s * (1 + asym * np.sin(th)) * (1 + lobes * (0.6 * np.sin(3 * th + ph[3]) + 0.4 * np.sin(5 * th + ph[4]))
                                            * np.clip(rad / R_in, 0, 1) ** 2)
        r2 = rad + (s - 1) * np.minimum(rad, R_in)          # stretch inside the rim roll only: the roll keeps its size
        X2, Y2 = r2 * np.cos(th), r2 * np.sin(th)
        w = np.clip(rad / R, 0, 1)
        Z2 = Z - droop * D * w ** 2.5 * np.cos(th) ** 2     # front edge hangs a little
        if lumps:   # whole-bracket undulation: top and underside move together
            Z2 = Z2 + lumps * D * w * (np.sin(2.3 * th * 2 + ph[0] + 3 * w) * 0.6 + np.sin(5.1 * w + th * 3 + ph[1]) * 0.4)
        if tilt:    # tipped up (or down) away from the wood
            Z2 = Z2 + tilt * X2
        # M1's wavy margin (radial wobble + vertical ripple growing toward the rim)
        X3, Y3, Z3 = rim_w(X2, Y2, Z2, th, rad, z)
        return X3, Y3, Z3

    return dict(prof=prof, segs=q["segs"], warp=warp, theta=(-np.pi / 2, np.pi / 2), under_kind=q["under_kind"],
                n=q["n"], fork=False, gill_start_t=0.0, cap_d_units=D, phases=ph, params=q, tex_warp=True,
                z_rim=m / 2, rim_in=R_in)
