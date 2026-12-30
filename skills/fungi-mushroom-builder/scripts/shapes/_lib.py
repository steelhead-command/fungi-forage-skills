"""Small helpers shared by the shape modules (pure numpy, no bpy)."""
import random

import numpy as np


def phases(seed, k=3):
    r = random.Random(seed)
    return [r.uniform(0, 6.28) for _ in range(k)]


def wavy_rim(rim, ph, wav=1.0):
    """M1's wavy margin (copied from build_m1.py mushroom_geom.warp): grows with (r/rim)^2."""
    def warp(X, Y, Z, th, rad, z):
        w = (rad / rim) ** 2
        k = 1 + wav * w * (0.025 * np.sin(3 * th + ph[0]) + 0.028 * np.sin(5 * th + ph[1]) + 0.018 * np.sin(8 * th + ph[2])
                           + 0.01 * np.sin(13 * th + ph[0] * 2))
        return X * k, Y * k, Z + wav * w * (0.03 * np.sin(4 * th + ph[2]) + 0.015 * np.sin(7 * th + ph[1]))
    return warp


def cap_dome(R, z_rim, H, shape="convex", n=8, umbo=0.0, pole_gap=0.0, e=None, dip=None):
    """Points from just inside the rim up to the cap centre: superellipse arcs. Shapes are drawing words, not data.
    pole_gap (radians) > 0: the last ring sits that close to the apex, so the pole fan is tiny (no texture wedges /
    starburst at the cap centre) [p]. e: superellipse exponent instead of the shape's (2 = round shoulder, 4 = flat top
    with near-vertical sides); dip [depth x H, radius x R]: central depression for "depressed" caps instead of the old
    fixed [0.25, 0.35] (saffron milk cap: e 4 made a pillow with a tall side band) [p]; None = the old values."""
    e = e or {"convex": 2.0, "hemispherical": 2.0, "flat": 4.0, "plane": 4.0, "conical": 1.15, "campanulate": 1.5,
         "umbonate": 3.0, "depressed": 4.0}.get(shape, 2.0)
    out = []
    phis = np.linspace(0.12, np.pi / 2, n)
    if pole_gap:
        phis = np.append(np.linspace(0.12, np.pi / 2 - pole_gap, n - 1), np.pi / 2)
    for phi in phis:
        c, s = np.cos(phi), np.sin(phi)
        r = R * np.sign(c) * abs(c) ** (2 / e)
        z = z_rim + H * abs(s) ** (2 / e)
        if umbo:
            z += umbo * H * np.exp(-(r / (0.25 * R)) ** 2)
        if shape == "depressed":
            dd_, dr_ = dip or (0.25, 0.35)
            z -= dd_ * H * np.exp(-(r / (dr_ * R)) ** 2)
        out.append((float(max(r, 0.0)), float(z), 2))
    out[-1] = (0.0, out[-1][1], 2)
    return out


def stem(ws, L, bulb=1.0, club=0.0, n=5):
    """Foot point, then stem points up to height L. bulb: foot swelling x stem radius; club: extra base widening."""
    pts = [(0.0, 0.0, 3), (ws * max(bulb, 0.9) * 0.9, 0.004, 3)]
    for t in np.linspace(0.04, 1.0, n):
        r = ws * (1 + (bulb - 1) * max(0, 1 - t / 0.25) + club * (1 - t))
        pts.append((float(r), float(t * L), 0))
    return pts


def bent_stem_warp(base, ztop, ph, bend=0.0, bend_dir_deg=0.0, irreg=0.0):
    """Luke's chanterelle correction for every species (29 Oct 2026): a stem that is not ruler-straight. Wraps a warp:
    bend = sideways offset of the foot (model units, quadratic, tangent to the cap at the stem top), irreg = uneven
    cross-section (low-frequency radial wobble, stronger toward the foot). Same formulas as funnel.py (kept there
    verbatim so the M1 golden stays byte-exact). Drawing choices [p]."""
    import math
    if not (bend or irreg):
        return base
    cd, sd = math.cos(math.radians(bend_dir_deg)), math.sin(math.radians(bend_dir_deg))

    def warp(X, Y, Z, th, rad, z):
        if base:
            X, Y, Z = base(X, Y, Z, th, rad, z)
        h = np.clip(z / ztop, 0, 1)
        if irreg:
            amp = irreg * (1 - 0.6 * h) * (z <= ztop * 1.001)
            k = 1 + amp * (0.6 * np.sin(2 * th + ph[0] + 2.5 * np.pi * h) + 0.4 * np.sin(3 * th + ph[1] - 4 * h)
                           + 0.25 * np.sin(5 * th + ph[2] + 7 * h))
            X, Y = X * k, Y * k
        d = bend * (1 - h) ** 2
        return X + d * cd, Y + d * sd, Z
    return warp
