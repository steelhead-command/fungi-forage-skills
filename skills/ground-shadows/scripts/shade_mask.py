#!/usr/bin/env python3
"""shade_mask.py - ground-shadows skill, job loop step 4: the mask. Reads only.

For every dot of the floor's light picture close to the CHOSEN wood it works out the BLOCKED SHARE:
how much of the sky straight above and around that dot the chosen wood hides, counting only wood
within REACH (15 cm [p]). That is a contact shade, not a sun shadow and not a wide grey halo: wood
further away than REACH casts nothing, so the shade is gone within REACH of the wood by construction
(the look target, Luke's videos IMG_2217 / IMG_2223: a dark crease a few centimetres wide).

  how      the chosen wood is turned into columns 5 mm across (its top and its underside in each column).
           From each floor dot 96 rays go up and out (more of them near straight up, as light falls);
           each is walked in 5 mm steps for REACH. A ray that meets wood within FULL (5 cm [p]) counts
           fully (the floor under the curve of a log is dark); further out its weight falls evenly, and
           wood at REACH counts nothing.
  where    dots are found through the floor's own light coordinates (st1), never by assumed position.
           A floor dot that lies inside the wood (the floor runs on under a sunk log) reads 1.0.
  cards    leaf cards lying on the floor get the blocked share of the floor under them, dot by dot of
           their own light picture.
  nothing else: wood that was not chosen blocks nothing; no picture is written.

Use:
  python3 shade_mask.py --selftest
  python3 shade_mask.py <forest_dump folder> <out folder> --wood 250 289-291 [--trunk bark_PSME:2153] [--reach 0.15] [--full 0.05]
        --wood   object names as contact_number.py prints them (pieces joined by shared corners)
        --trunk  a standing trunk: <bark mesh>:<piece number in that mesh>; only its foot is used

Writes <out>/mask.npz (for each light picture: the dots, their blocked share, their distance from the wood, which object; "d" is the distance from the MEETING LINE, where the wood's surface crosses the floor) and <out>/mask.json (counts, the profile by distance, seconds).
Run it niced on one thread. A memory guard stops the process itself over 2 GB.
"""
import argparse, json, os, sys, time, zipfile
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forest_dump as fd
import contact_number as cn

REACH = 0.15          # [p] m: wood further than this from a floor dot casts no contact shade
FULL = 0.05           # [p] m: wood this close counts fully; from here its weight falls evenly to nothing at REACH
COL = 0.005           # m, the wood's columns
RAY_STEP = 0.005      # m, the walk along a ray
N_RAYS = 96           # rays a dot
LIFT = 0.004          # m, a ray starts this far over the floor
WOOD_STEP = 0.003     # m between sample points on the chosen wood
TRUNK_FOOT_M = 0.60   # [p] m of a standing trunk above its lowest floor that is read (REACH never looks higher)
CARD_UP, CARD_LIFT_M = cn.CARD_UP, cn.CARD_LIFT_M   # a leaf card "lies on the floor": flat within 30 degrees, within 10 cm of it
KEEP_B = 0.004        # blocked shares under this are no shade at all (under half a level at any strength)
PROFILE_CM = (0, 2, 4, 6, 8, 10, 15, 20)
GUARD = fd.GUARD


def rays(n=N_RAYS):
    """n directions over the upper half, more of them near straight up (cosine weighted), each worth 1/n."""
    i = np.arange(n) + 0.5
    u, v = i / n, (i * 0.6180339887498949) % 1.0
    r, phi = np.sqrt(u), 2 * np.pi * v
    return np.stack([r * np.cos(phi), np.sqrt(1 - u), r * np.sin(phi)], 1)


class Columns:
    """The chosen wood as columns: its top and its underside over a grid."""

    def __init__(self, box, col=COL):
        self.x0, self.x1, self.z0, self.z1 = box
        self.col = col
        self.w = int(np.ceil((self.x1 - self.x0) / col)) + 1
        self.h = int(np.ceil((self.z1 - self.z0) / col)) + 1
        self.top = np.full((self.h, self.w), -np.inf, np.float32)
        self.bot = np.full((self.h, self.w), np.inf, np.float32)

    def add(self, pts):
        i = np.floor((pts[:, 0] - self.x0) / self.col).astype(np.int64)
        j = np.floor((pts[:, 2] - self.z0) / self.col).astype(np.int64)
        ok = (i >= 0) & (i < self.w) & (j >= 0) & (j < self.h)
        i, j, y = i[ok], j[ok], pts[ok, 1].astype(np.float32)
        np.maximum.at(self.top, (j, i), y)
        np.minimum.at(self.bot, (j, i), y)

    def close_pinholes(self):
        """A column the sample points missed, ringed by wood, is wood too."""
        have = np.isfinite(self.top)
        p = np.pad(have, 1)
        n = sum(p[a:a + self.h, b:b + self.w] for a in range(3) for b in range(3)) - have
        hole = ~have & (n >= 6)
        if hole.any():
            pt = np.pad(np.where(have, self.top, -np.inf), 1, constant_values=-np.inf)
            pb = np.pad(np.where(have, self.bot, np.inf), 1, constant_values=np.inf)
            self.top[hole] = np.maximum.reduce([pt[a:a + self.h, b:b + self.w] for a in range(3) for b in range(3)])[hole]
            self.bot[hole] = np.minimum.reduce([pb[a:a + self.h, b:b + self.w] for a in range(3) for b in range(3)])[hole]
        return int(hole.sum())

    def footprint(self):
        return np.isfinite(self.top)

    def inside(self, x, y, z):
        i = np.floor((x - self.x0) / self.col).astype(np.int64)
        j = np.floor((z - self.z0) / self.col).astype(np.int64)
        ok = (i >= 0) & (i < self.w) & (j >= 0) & (j < self.h)
        out = np.zeros(len(x), bool)
        t, b = self.top[j[ok], i[ok]], self.bot[j[ok], i[ok]]
        out[ok] = (y[ok] <= t) & (y[ok] >= b)
        return out


def blocked_share(x, y, z, cols, reach=REACH, full=FULL, n_rays=N_RAYS, step=RAY_STEP):
    """The blocked share of every dot (x, y, z = its place on the floor)."""
    n = len(x)
    sy = y + LIFT
    in0 = cols.inside(x, sy, z)
    acc = np.zeros(n, np.float64)
    free = np.flatnonzero(~in0)
    ks = np.arange(1, int(round(reach / step)) + 1)
    for d in rays(n_rays):
        idx = free
        for k in ks:
            t = k * step
            hit = cols.inside(x[idx] + d[0] * t, sy[idx] + d[1] * t, z[idx] + d[2] * t)
            if hit.any():
                acc[idx[hit]] += 1.0 if t <= full or full >= reach else (reach - t) / (reach - full)
                idx = idx[~hit]
                if not len(idx):
                    break
        GUARD.check()
    b = acc / n_rays
    b[in0] = 1.0
    return b, in0


# --------------------------------------------------------------------------- the chosen wood
def chosen_wood(meta, geo, names):
    wood = cn.Wood(geo)
    by = {o["name"]: o for o in wood.objects}
    out = []
    for nm in names:
        if nm not in by:
            sys.exit("shade_mask: no wood object named %s (contact_number.py lists them)" % nm)
        A, B, C = wood.abc(by[nm])
        out.append(dict(name=nm, kind="wood", A=A, B=B, C=C))
    return out


def chosen_trunk(geo, spec):
    mesh, piece = spec.split(":")
    m = fd.Mesh(geo, mesh)
    pc, _ = fd.join_pieces(len(m.P), m.face_n, m.face_i)
    t = m.tri[pc[m.tri[:, 0]] == int(piece)]
    if not len(t):
        sys.exit("shade_mask: %s has no piece %s" % (mesh, piece))
    A, B, C = m.P[t[:, 0]], m.P[t[:, 1]], m.P[t[:, 2]]
    low = np.minimum.reduce([A[:, 1], B[:, 1], C[:, 1]])
    ok = low <= low.min() + TRUNK_FOOT_M + 0.5           # the foot only; the floor is found below
    return dict(name=spec, kind="trunk", A=A[ok], B=B[ok], C=C[ok])


def wood_points(o, step=WOOD_STEP, y_max=None):
    A, B, C = o["A"], o["B"], o["C"]
    for run in fd.chunks(A, B, C, step, budget=600_000):
        n = fd.tri_steps(A[run], B[run], C[run], step, cap=1 << 20)
        pts, _, _ = sample(A[run], B[run], C[run], n)
        GUARD.check()
        yield pts if y_max is None else pts[pts[:, 1] <= y_max]


def sample(A, B, C, steps):
    pts, src = [], []
    for s in np.unique(steps):
        sel = np.where(steps == s)[0]
        W = fd.lattice(int(s))
        p = W[None, :, 0, None] * A[sel, None] + W[None, :, 1, None] * B[sel, None] + W[None, :, 2, None] * C[sel, None]
        pts.append(p.reshape(-1, 3))
        src.append(np.repeat(sel, len(W)))
    return np.concatenate(pts), np.concatenate(src), None


# --------------------------------------------------------------------------- one object
def mask_one(o, floor, reach, full):
    t0 = time.time()
    P = np.concatenate([o["A"], o["B"], o["C"]])
    if o["kind"] == "trunk":                              # only where the trunk meets the floor
        P = P[P[:, 1] <= P[:, 1].min() + TRUNK_FOOT_M + 0.5]
    m = reach + 0.06
    box = (P[:, 0].min() - m, P[:, 0].max() + m, P[:, 2].min() - m, P[:, 2].max() + m)
    cols = Columns(box)
    y_max = None
    if o["kind"] == "trunk":
        y_max = float(P[:, 1].min() + TRUNK_FOOT_M + 0.5)
    n_pts = 0
    for pts in wood_points(o, y_max=y_max):
        cols.add(pts)
        n_pts += len(pts)
    holes = cols.close_pinholes()
    fp = cols.footprint()
    R = int(round((reach + 0.03) / COL))
    dist = cn.edt_cells(fp, R) * COL                      # m from the wood seen from above; 0 under it
    GUARD.check()

    def read(grid, x, z, outside):
        i = np.floor((x - cols.x0) / COL).astype(np.int64)
        j = np.floor((z - cols.z0) / COL).astype(np.int64)
        ok = (i >= 0) & (i < cols.w) & (j >= 0) & (j < cols.h)
        out = np.full(len(x), outside, np.float64)
        out[ok] = grid[j[ok], i[ok]]
        return out

    dots = floor.dots(*box, keep=lambda x, z: read(dist, x, z, 9.0) <= reach + 0.02)
    d = read(dist, dots["x"], dots["z"], 9.0)
    b, in0 = blocked_share(dots["x"], dots["y"], dots["z"], cols, reach, full)
    # the floor under the object as a grid, for the leaf cards: blocked share and floor height
    bg = np.full((cols.h, cols.w), np.nan, np.float32)
    fy = np.full((cols.h, cols.w), np.nan, np.float32)
    i = np.floor((dots["x"] - cols.x0) / COL).astype(np.int64).clip(0, cols.w - 1)
    j = np.floor((dots["z"] - cols.z0) / COL).astype(np.int64).clip(0, cols.h - 1)
    bg[j, i], fy[j, i] = b, dots["y"]
    for _ in range(4):                                    # a light dot is about two columns wide: fill between dots
        for g in (bg, fy):
            e = np.isnan(g)
            p = np.pad(g, 1, constant_values=np.nan)
            nb = np.stack([p[1:-1, :-2], p[1:-1, 2:], p[:-2, 1:-1], p[2:, 1:-1]])
            c = (~np.isnan(nb)).sum(0)
            g[e & (c > 0)] = (np.nansum(nb, 0) / np.maximum(c, 1))[e & (c > 0)]
    # distance from the MEETING LINE (where the wood's surface crosses the floor), not from the outline seen from above
    fl = np.where(np.isnan(fy), np.inf, fy) + LIFT
    meet = fp & (cols.bot <= fl) & (cols.top >= fl)
    dm = read(cn.edt_cells(meet, R) * COL, dots["x"], dots["z"], 9.0) if meet.any() else np.full(len(b), 9.0)
    dm[in0] = 0.0
    prof = []
    for lo, hi in zip(PROFILE_CM[:-1], PROFILE_CM[1:]):
        s = (dm > lo / 100.0) & (dm <= hi / 100.0) & ~in0
        prof.append(dict(cm="%d-%d" % (lo, hi), dots=int(s.sum()), blocked_mean=round(float(b[s].mean()), 3) if s.any() else None))
    rep = dict(object=o["name"], kind=o["kind"], wood_points=n_pts, columns_closed=holes, dots=int(len(b)), dots_under_or_inside_wood=int(in0.sum()),
               dots_shaded=int((b > KEEP_B).sum()), dots_shaded_and_seen=int(((b > KEEP_B) & ~in0).sum()),
               profile_from_the_meeting_line=prof, furthest_shaded_dot_cm=round(float(dm[b > KEEP_B].max()) * 100, 1) if (b > KEEP_B).any() else 0.0,
               seconds=round(time.time() - t0, 1),
               light_pictures=sorted({floor.parts[k]["light"] for k in np.unique(dots["part"])}) if len(b) else [])
    return dict(dots=dots, b=b, d=dm, d_outline=d, cols=cols, bg=bg, fy=fy, rep=rep)


def meeting_numbers(o, floor):
    """Crease and wide-strip numbers of one chosen object, from the meeting line, on the floor's pictures as they
    are held now. For objects contact_number.py does not list (a standing trunk). Other wood nearby is not left out."""
    P = np.concatenate([o["A"], o["B"], o["C"]])
    y_max = None
    if o["kind"] == "trunk":
        y_max = float(P[:, 1].min() + TRUNK_FOOT_M + 0.5)
        P = P[P[:, 1] <= y_max]
    m = cn.FAR[1] + 0.08
    box = (P[:, 0].min() - m, P[:, 0].max() + m, P[:, 2].min() - m, P[:, 2].max() + m)
    cols = Columns(box)
    for pts in wood_points(o, y_max=y_max):
        cols.add(pts)
    cols.close_pinholes()
    dots = floor.dots(*box)
    fy = np.full((cols.h, cols.w), np.nan, np.float32)
    i = np.floor((dots["x"] - cols.x0) / COL).astype(np.int64).clip(0, cols.w - 1)
    j = np.floor((dots["z"] - cols.z0) / COL).astype(np.int64).clip(0, cols.h - 1)
    fy[j, i] = dots["y"]
    for _ in range(4):
        e = np.isnan(fy)
        pd = np.pad(fy, 1, constant_values=np.nan)
        nb = np.stack([pd[1:-1, :-2], pd[1:-1, 2:], pd[:-2, 1:-1], pd[2:, 1:-1]])
        c = (~np.isnan(nb)).sum(0)
        fy[e & (c > 0)] = (np.nansum(nb, 0) / np.maximum(c, 1))[e & (c > 0)]
    fl = np.where(np.isnan(fy), np.inf, fy) + LIFT
    meet = cols.footprint() & (cols.bot <= fl) & (cols.top >= fl)
    if not meet.any():
        return dict(crease_meet=None, contact_meet=None)
    dm = (cn.edt_cells(meet, int(round((cn.FAR[1] + 0.05) / COL))) * COL)[j, i]
    GUARD.check()
    far = (dm > cn.FAR[0]) & (dm <= cn.FAR[1])
    out = {}
    for key, (a0, a1) in (("crease_meet", cn.CREASE), ("contact_meet", cn.NEAR)):
        v = cn.strip_number(dots["drawn"][(dm > a0) & (dm <= a1)], dots["drawn"][far])
        out[key] = None if v is None else round(v, 2)
    return out


# --------------------------------------------------------------------------- leaf cards lying on the shaded floor
def card_dots(meta, geo, results):
    """Dots of the cards' light picture that belong to leaf cards lying on the shaded floor, with the floor's
    blocked share under each dot. Dots that another (unshaded) card also uses are left alone and counted."""
    pic = None
    for name, info in meta["meshes"].items():
        if name.startswith("cards_") and "light" in info:
            pic = info["light"]["file"]
            break
    if pic is None:
        return None
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    with zipfile.ZipFile(meta["forest_file"]) as z:
        W, H = Image.open(z.open(pic)).size
    sel_idx, sel_b, sel_obj = [], [], []
    others = []                                           # texel boxes of every card face that is NOT shaded
    faces = 0
    for name, info in sorted(meta["meshes"].items()):
        if not name.startswith("cards_") or "light" not in info or info["light"]["file"] != pic:
            continue
        m = fd.Mesh(geo, name)
        A, B, C = m.P[m.tri[:, 0]], m.P[m.tri[:, 1]], m.P[m.tri[:, 2]]
        uv = m.uv1 if info["light"]["uv"] == "st1" else m.uv
        px = np.stack([uv[..., 0] * W, (1.0 - uv[..., 1]) * H], 2)             # (T,3,2) in dots
        nrm = np.cross(B - A, C - A)
        flat = np.abs(nrm[:, 1]) >= CARD_UP * np.maximum(np.linalg.norm(nrm, axis=1), 1e-12)
        cen = (A + B + C) / 3.0
        took = np.zeros(len(A), bool)
        for oi, r in enumerate(results):
            c = r["cols"]
            near = flat & (cen[:, 0] >= c.x0) & (cen[:, 0] <= c.x1) & (cen[:, 2] >= c.z0) & (cen[:, 2] <= c.z1)
            for t in np.flatnonzero(near):
                p = px[t]
                x0, x1 = int(np.floor(p[:, 0].min() - 0.5)), int(np.ceil(p[:, 0].max() + 0.5))
                y0, y1 = int(np.floor(p[:, 1].min() - 0.5)), int(np.ceil(p[:, 1].max() + 0.5))
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
                q = np.stack([gx.ravel() + 0.5, gy.ravel() + 0.5], 1)
                v0, v1, v2 = p[1] - p[0], p[2] - p[0], q - p[0]
                den = v0[0] * v1[1] - v1[0] * v0[1]
                if abs(den) < 1e-9:
                    continue
                w1 = (v2[:, 0] * v1[1] - v1[0] * v2[:, 1]) / den
                w2 = (v0[0] * v2[:, 1] - v2[:, 0] * v0[1]) / den
                w0 = 1.0 - w1 - w2
                tol = 0.75 / max(np.sqrt(abs(den)), 1e-6)                       # dots that the game's smoothing can touch
                ins = (w0 >= -tol) & (w1 >= -tol) & (w2 >= -tol)
                if not ins.any():
                    continue
                wts = np.clip(np.stack([w0, w1, w2], 1)[ins], 0, 1)
                wts /= wts.sum(1, keepdims=True)
                pos = wts[:, 0, None] * A[t] + wts[:, 1, None] * B[t] + wts[:, 2, None] * C[t]
                i = np.floor((pos[:, 0] - c.x0) / COL).astype(np.int64)
                j = np.floor((pos[:, 2] - c.z0) / COL).astype(np.int64)
                ok = (i >= 0) & (i < c.w) & (j >= 0) & (j < c.h)
                bb = np.zeros(len(pos))
                bb[ok] = np.nan_to_num(r["bg"][j[ok], i[ok]])
                fl = np.full(len(pos), np.inf)
                fl[ok] = r["fy"][j[ok], i[ok]]
                bb[~(np.abs(pos[:, 1] - fl) <= CARD_LIFT_M)] = 0.0             # only where the card is on the floor
                keep = bb > KEEP_B
                if keep.any():
                    took[t] = True
                    xx, yy = gx.ravel()[ins][keep], gy.ravel()[ins][keep]
                    inp = (xx >= 0) & (xx < W) & (yy >= 0) & (yy < H)
                    sel_idx.append(yy[inp] * W + xx[inp]); sel_b.append(bb[keep][inp]); sel_obj.append(np.full(int(inp.sum()), oi))
        faces += int(took.sum())
        rest = ~took
        others.append(np.stack([np.floor(px[rest, :, 0].min(1)), np.floor(px[rest, :, 1].min(1)),
                                np.floor(px[rest, :, 0].max(1)), np.floor(px[rest, :, 1].max(1))], 1).astype(np.int64))
        del m, A, B, C, uv, px
        GUARD.check()
    if not sel_idx:
        return dict(picture=pic, size=[W, H], idx=np.zeros(0, np.int64), b=np.zeros(0), obj=np.zeros(0, int), faces=0, shared_left_alone=0)
    idx, b, obj = np.concatenate(sel_idx), np.concatenate(sel_b), np.concatenate(sel_obj)
    order = np.lexsort((-b, idx))                        # one value a dot: the largest
    idx, b, obj = idx[order], b[order], obj[order]
    first = np.concatenate([[True], idx[1:] != idx[:-1]])
    idx, b, obj = idx[first], b[first], obj[first]
    # a dot that an unshaded card face also covers must not change (it would darken a card somewhere else)
    ys, xs = idx // W, idx % W
    y0, x0 = int(ys.min()), int(xs.min())
    sub = np.zeros((int(ys.max()) - y0 + 2, int(xs.max()) - x0 + 2), np.int32)
    sub[ys - y0 + 1, xs - x0 + 1] = np.arange(len(idx)) + 1
    shared = np.zeros(len(idx), bool)
    for bx in others:
        hit = bx[(bx[:, 2] >= x0) & (bx[:, 0] <= xs.max()) & (bx[:, 3] >= y0) & (bx[:, 1] <= ys.max())]
        for a0, b0, a1, b1 in hit:
            blk = sub[max(b0 - y0 + 1, 0):b1 - y0 + 2, max(a0 - x0 + 1, 0):a1 - x0 + 2]
            k = blk[blk > 0]
            if len(k):
                shared[k - 1] = True
    return dict(picture=pic, size=[W, H], idx=idx[~shared], b=b[~shared], obj=obj[~shared], faces=faces, shared_left_alone=int(shared.sum()))


# --------------------------------------------------------------------------- the whole mask
def fill_missed_dots(idx, b, d, obj, W, H):
    """A dot the floor's sample points missed, ringed by dots that were read, gets their mean (no pale pinholes)."""
    ys, xs = idx // W, idx % W
    y0, x0 = int(ys.min()) - 1, int(xs.min()) - 1
    h, w = int(ys.max()) - y0 + 2, int(xs.max()) - x0 + 2
    B = np.full((h, w), np.nan, np.float32); D = np.full((h, w), np.nan, np.float32); O = np.full((h, w), -1, np.int32)
    B[ys - y0, xs - x0], D[ys - y0, xs - x0], O[ys - y0, xs - x0] = b, d, obj
    p = np.pad(B, 1, constant_values=np.nan)
    nb = np.stack([p[a:a + h, c:c + w] for a in range(3) for c in range(3) if (a, c) != (1, 1)])
    cnt = (~np.isnan(nb)).sum(0)
    hole = np.isnan(B) & (cnt >= 5)
    if not hole.any():
        return idx, b, d, obj, 0
    B[hole] = (np.nansum(nb, 0) / np.maximum(cnt, 1))[hole]
    pd = np.pad(D, 1, constant_values=np.nan)
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            D[hole] = np.nanmin(np.stack([pd[a:a + h, c:c + w] for a in range(3) for c in range(3) if (a, c) != (1, 1)]), 0)[hole]
    po = np.pad(O, 1, constant_values=-1)
    O[hole] = np.max(np.stack([po[a:a + h, c:c + w] for a in range(3) for c in range(3)]), 0)[hole]
    yy, xx = np.nonzero(hole)
    yy2, xx2 = yy + y0, xx + x0
    ok = (yy2 >= 0) & (yy2 < H) & (xx2 >= 0) & (xx2 < W)
    return (np.concatenate([idx, yy2[ok] * W + xx2[ok]]), np.concatenate([b, B[yy[ok], xx[ok]]]),
            np.concatenate([d, D[yy[ok], xx[ok]]]), np.concatenate([obj, O[yy[ok], xx[ok]]]), int(ok.sum()))


def build(dump, out, wood_names, trunks, reach=REACH, full=FULL, cards=True):
    t0 = time.time()
    meta, geo = fd.load_dump(dump)
    floor = cn.Floor(meta, geo, os.path.join(dump, "tex"))
    GUARD.check()
    objs = chosen_wood(meta, geo, wood_names) + [chosen_trunk(geo, t) for t in trunks]
    results, per_pic = [], {}
    for oi, o in enumerate(objs):
        r = mask_one(o, floor, reach, full)
        results.append(r)
        print("  %-18s %7d dots, %6d shaded, %5d inside the wood (hidden), furthest %4.1f cm, %4.1f s   blocked share by distance from the meeting line: %s" % (
            o["name"], r["rep"]["dots"], r["rep"]["dots_shaded"], r["rep"]["dots_under_or_inside_wood"], r["rep"]["furthest_shaded_dot_cm"], r["rep"]["seconds"],
            "  ".join("%s cm %s" % (p["cm"], p["blocked_mean"]) for p in r["rep"]["profile_from_the_meeting_line"])), flush=True)
        dots = r["dots"]
        for k in np.unique(dots["part"]):
            s = dots["part"] == k
            f = floor.parts[k]["light"]
            W = floor.pics[f].w
            per_pic.setdefault(f, []).append((dots["py"][s] * W + dots["px"][s], r["b"][s], r["d"][s], np.full(int(s.sum()), oi)))
        GUARD.check()
    arrays, pics = {}, {}
    for f, parts in sorted(per_pic.items()):
        W, H = floor.pics[f].w, floor.pics[f].h
        idx, b, d, obj = (np.concatenate([p[k] for p in parts]) for k in range(4))
        order = np.lexsort((-b, idx))                    # where two objects reach one dot, the larger share
        idx, b, d, obj = idx[order], b[order], d[order], obj[order]
        first = np.concatenate([[True], idx[1:] != idx[:-1]])
        idx, b, d, obj = idx[first], b[first], d[first], obj[first]
        idx, b, d, obj, filled = fill_missed_dots(idx, b, d, obj, W, H)
        keep = b > KEEP_B
        key = os.path.splitext(f)[0]
        arrays[key + "|idx"], arrays[key + "|b"] = idx[keep].astype(np.int64), b[keep].astype(np.float32)
        arrays[key + "|d"], arrays[key + "|obj"] = d[keep].astype(np.float32), obj[keep].astype(np.int16)
        pics[f] = dict(size=[W, H], dots_read=int(len(idx)), dots_shaded=int(keep.sum()), missed_dots_filled=filled, kind="floor")
    card_rep = None
    if cards:
        c = card_dots(meta, geo, results)
        if c is not None:
            key = os.path.splitext(os.path.basename(c["picture"]))[0]
            arrays[key + "|idx"], arrays[key + "|b"] = c["idx"].astype(np.int64), c["b"].astype(np.float32)
            arrays[key + "|d"], arrays[key + "|obj"] = np.zeros(len(c["idx"]), np.float32), c["obj"].astype(np.int16)
            card_rep = dict(picture=os.path.basename(c["picture"]), size=c["size"], card_faces_shaded=c["faces"], dots_shaded=int(len(c["idx"])),
                            dots_shared_with_other_cards_left_alone=c["shared_left_alone"])
            pics[os.path.basename(c["picture"])] = dict(size=c["size"], dots_shaded=int(len(c["idx"])), kind="cards")
    os.makedirs(out, exist_ok=True)
    np.savez(os.path.join(out, "mask.npz"), **arrays)
    rep = dict(forest=meta.get("stand"), forest_sha256=meta.get("sha256"), reach_m=reach, full_m=full, rays=N_RAYS, column_m=COL,
               objects=[r["rep"] for r in results], pictures=pics, cards=card_rep, seconds=round(time.time() - t0, 1), memory=GUARD.report())
    json.dump(rep, open(os.path.join(out, "mask.json"), "w"), indent=1)
    return rep


# --------------------------------------------------------------------------- self-test
def selftest():
    """A long wall on a flat floor: the blocked share has a known answer when every hit counts and the reach is long."""
    ok = True
    h = 0.30
    box = (0.0, 6.0, -1.5, 1.5)
    cols = Columns(box)
    xs, ys = np.meshgrid(np.arange(0.5, 5.5, 0.002), np.arange(-0.05, h + 1e-9, 0.002))
    for zz in np.arange(-0.2, 0.0001, 0.002):                           # the wall: z from -0.2 to 0, y from -0.05 to h
        cols.add(np.stack([xs.ravel(), ys.ravel(), np.full(xs.size, zz)], 1))
    print("1. a wall %.0f cm high, every hit counted, reach 2 m: against the known answer" % (h * 100))
    for d in (0.05, 0.10, 0.20, 0.40):
        b, _ = blocked_share(np.array([3.0]), np.array([0.0]), np.array([d]), cols, reach=2.0, full=2.0, n_rays=2048)
        hh = h - LIFT
        want = 0.5 * (1.0 - d / np.hypot(d, hh))
        good = abs(b[0] - want) <= 0.02
        ok &= good
        print("  %2.0f cm from the wall: got %.3f  want %.3f within 0.02  %s" % (d * 100, b[0], want, "ok" if good else "FAIL"))
    print("2. the contact shade (reach %.0f cm): nothing beyond the reach, all of it under the wood" % (REACH * 100))
    b, in0 = blocked_share(np.array([3.0, 3.0, 3.0, 3.0]), np.zeros(4), np.array([-0.1, 0.008, REACH + 0.01, 0.5]), cols)
    for name, got, test in (("a dot inside the wall", b[0], b[0] == 1.0), ("a dot at the wall's foot", b[1], 0.30 <= b[1] <= 0.55),
                            ("a dot 1 cm beyond the reach", b[2], b[2] == 0.0), ("a dot 50 cm out", b[3], b[3] == 0.0)):
        ok &= bool(test)
        print("  %-30s %.3f  %s" % (name, got, "ok" if test else "FAIL"))
    b, _ = blocked_share(np.full(16, 3.0), np.zeros(16), np.arange(16) * 0.01 + 0.008, cols)
    mono = bool((np.diff(b) <= 1e-9).all())
    ok &= mono
    print("  falls steadily with distance: %s   (%s)" % ("ok" if mono else "FAIL", " ".join("%.2f" % v for v in b)))
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dump", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--wood", nargs="*", default=[])
    ap.add_argument("--trunk", nargs="*", default=[])
    ap.add_argument("--reach", type=float, default=REACH)
    ap.add_argument("--full", type=float, default=FULL)
    ap.add_argument("--no-cards", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    GUARD.start()
    if a.selftest:
        code = selftest()
        print(GUARD.report())
        sys.exit(code)
    if not (a.dump and a.out and (a.wood or a.trunk)):
        ap.error("give a dump folder, an out folder and --wood or --trunk")
    rep = build(a.dump, a.out, a.wood, a.trunk, a.reach, a.full, not a.no_cards)
    for f, p in rep["pictures"].items():
        print("%-22s %s: %d dots shaded%s" % (f, p["kind"], p["dots_shaded"], (", %d missed dots filled" % p["missed_dots_filled"]) if p.get("missed_dots_filled") else ""))
    if rep["cards"]:
        print("leaf cards: %d faces on the shaded floor, %d dots; %d dots shared with other cards were left alone" % (
            rep["cards"]["card_faces_shaded"], rep["cards"]["dots_shaded"], rep["cards"]["dots_shared_with_other_cards_left_alone"]))
    print("mask made in %.1f s. %s" % (rep["seconds"], GUARD.report()))


if __name__ == "__main__":
    main()
