#!/usr/bin/env python3
"""contact_number.py - ground-shadows skill: does the wood sit ON the floor, in the picture the game draws?

For every log, stump and chunk near a camera place it prints four numbers:

  CONTACT number  what the SCREEN draws on the floor 2 to 20 cm beside the wood, divided by what it
                  draws 50 to 100 cm out. The drawn value is colour x light^2.2 (linear), read at the
                  dots of the floor's light picture. 1.00 = no darkening at all. Over 1 = the floor is
                  BRIGHTER beside the wood (moss glow). The pass mark is in PASS below.
  CREASE number   the same, for the first 6 cm beside the wood only: the thin dark line where wood meets
                  ground. In Luke's reference video (IMG_2217) this is the part that is dark; the wider
                  strip is not. Reported, not yet part of the pass.
  SHADE number    the contact number's two strips, the floor's LIGHT picture alone (light^2.2). It is kept apart
                  because on some floors the light picture also holds the floor's colour, and on others
                  the colour picture holds the contact darkening; the two numbers show which.
  GAP number      how far the underside of the wood is over the floor, slice by slice along its length.
  FROM THE MEETING LINE (W1064)  the wide strip and the crease again, with the distance taken from the line where
                  the wood's surface crosses the floor, not from the wood's outline seen from above. A stump's outline
                  seen from above is its buried flare, up to 20 cm outside the line the eye sees; a barely sunk log's
                  is its widest part, with visible floor under the curve. These two are the numbers a crease is judged on.

Use:
  python3 contact_number.py --selftest
  python3 contact_number.py <forest folder, .usdz, or a forest_dump folder> [--work DIR] [--json F] [--md F]

Reads only. A forest file is first dumped by forest_dump.py into --work (never next to the forest).
Run it niced on one thread:  OMP_NUM_THREADS=1 nice -n 15 python3 contact_number.py ...

Memory: it measures one wood object at a time and keeps only that object's row. A guard stops the
process itself over 2 GB (--max-gb). The last line it prints is its peak memory.
"""
import argparse, json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forest_dump as fd

Image.MAX_IMAGE_PIXELS = None

# ---- the numbers of the measure. Every one is a placeholder [p] until Luke's pick sets the targets. ----
NEAR = (0.02, 0.20)      # [p] m beside the wood: the strip that should be dark
FAR = (0.50, 1.00)       # [p] m out: the strip it is compared with
CREASE = (0.0, 0.06)     # [p] m beside the wood: the meeting line itself (look target: Luke's video IMG_2217)
PASS = 0.85              # [p] contact number at or under this = grounded
REACH_M = 9.0            # [p] an object is listed when any part of it is within this of a camera place
LARGE_M = fd.LARGE_M     # [p] 0.40 m: shorter wood pieces are chips and are not listed
SAME_OBJECT_M = 0.15     # [p] pieces whose centres, seen from above, are this close are one object (a stump and its lids)
SLENDER = 3.0            # [p] length / width at or over this = a log; under it = a stump (has lids) or a chunk
SLICE_M = 0.25           # [p] gap number: slice length along a log (the log is cut into equal slices about this long)
SECTORS = 12             # [p] gap number: slices round a stump
GAP_FLAG_M = 0.03        # [p] a slice over this is "in the air"
GAP_FLAG_SHARE = 0.05    # [p] flagged when over this share of the slices is in the air
OTHER_WOOD_M = 0.20      # [p] far-strip dots this close to OTHER wood are left out (their own moss and shade)
LOW_WOOD_M = 0.50        # [p] trunk bark counts as "other wood" only this close to the floor
CARD_BAND_M = 0.60       # [p] floor-lying leaf cards are counted within this of the wood
CARD_UP = 0.866          # [p] a card face is "lying" when it is within 30 degrees of flat ...
CARD_LIFT_M = 0.10       # [p] ... and its centre is within this of the floor
MIN_DOTS = 200           # [p] fewer dots than this in a strip = no number
CELL = 0.01              # m, the grid the distance to the wood is measured on
MEET_LIFT_M = 0.004      # m over the floor where "is this floor inside the wood" is asked (the meeting line)
WOOD_STEP = 0.007        # m between sample points on the measured wood
OTHER_STEP = 0.012       # m between sample points on trunk bark (other wood)
MAX_GB = 2.0             # the memory guard: the process stops itself over this (RSS or footprint)
LUM = np.array([0.2126, 0.7152, 0.0722])


GUARD = fd.GUARD            # the memory guard lives in forest_dump.py, shared by every script of the skill


# --------------------------------------------------------------------------- pictures
class Picture:
    def __init__(self, path):
        im = Image.open(path)
        a = np.asarray(im)
        if a.dtype == np.uint16:
            a = (a / 257.0).round().astype(np.uint8)
        if a.ndim == 2:
            a = np.repeat(a[..., None], 3, 2)
        self.a = a[..., :3]
        self.h, self.w = self.a.shape[:2]

    def texel(self, uv, wrap):
        u, v = uv[:, 0], uv[:, 1]
        if wrap == "repeat":
            u, v = u % 1.0, v % 1.0
        x = np.clip(np.floor(u * self.w).astype(np.int64), 0, self.w - 1)
        y = np.clip(np.floor((1.0 - v) * self.h).astype(np.int64), 0, self.h - 1)
        return x, y

    def light(self, x, y):                       # stored value ^2.2 = the light the game multiplies in
        return (self.a[y, x].astype(np.float64) / 255.0) ** 2.2

    def colour(self, x, y):                      # sRGB picture -> linear
        c = self.a[y, x].astype(np.float64) / 255.0
        return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# --------------------------------------------------------------------------- floor
class Floor:
    """All floor meshes of one forest, ready to hand out the light picture's dots inside a window."""

    def __init__(self, meta, geo, texdir):
        self.parts, self.pics = [], {}
        for name, info in sorted(meta["meshes"].items()):
            if not name.startswith(fd.FLOOR_PREFIX) or "light" not in info or "colour" not in info:
                continue
            m = fd.Mesh(geo, name)
            for slot in ("colour", "light"):
                f = os.path.basename(info[slot]["file"])
                if f not in self.pics:
                    self.pics[f] = Picture(os.path.join(texdir, f))
            lp = self.pics[os.path.basename(info["light"]["file"])]
            A, B, C = m.P[m.tri[:, 0]], m.P[m.tri[:, 1]], m.P[m.tri[:, 2]]
            uvc = m.uv if info["colour"]["uv"] == "st" else m.uv1
            uvl = m.uv1 if info["light"]["uv"] == "st1" else m.uv
            ew = np.linalg.norm(B - A, axis=1)
            et = np.linalg.norm((uvl[:, 1] - uvl[:, 0]) * [lp.w, lp.h], axis=1)
            ok = et > 1e-9
            dot = float(np.median(ew[ok] / et[ok]))                  # metres a light dot
            self.parts.append(dict(name=name, A=A, B=B, C=C, uvc=uvc, uvl=uvl, dot=dot, step=max(0.005, 0.7 * dot),
                                   lo=np.minimum.reduce([A, B, C]), hi=np.maximum.reduce([A, B, C]),
                                   colour=os.path.basename(info["colour"]["file"]), cwrap=info["colour"]["wrap"],
                                   light=os.path.basename(info["light"]["file"]), lwrap=info["light"]["wrap"]))
        self.light_files = sorted({p["light"] for p in self.parts})

    def dots(self, x0, x1, z0, z1, near=None, keep=None):
        """Every light-picture dot of the floor inside the window, once. Returns a dict of arrays.
        near(lo, hi) -> which triangles can matter; keep(x, z) -> which points to keep. Both optional.
        Triangles are sampled in bounded runs; only the kept dots stay in memory."""
        X, Y, Z, L, D, M, PX, PY = [], [], [], [], [], [], [], []
        seen = {}
        for pi, p in enumerate(self.parts):
            ok = (p["hi"][:, 0] >= x0) & (p["lo"][:, 0] <= x1) & (p["hi"][:, 2] >= z0) & (p["lo"][:, 2] <= z1)
            if near is not None and ok.any():
                idx = np.flatnonzero(ok)
                ok[idx] = near(p["lo"][idx], p["hi"][idx])
            sel = np.flatnonzero(ok)
            if not len(sel):
                continue
            lp, cp = self.pics[p["light"]], self.pics[p["colour"]]
            got = seen.setdefault(p["light"], np.zeros(0, np.int64))
            for run in fd.chunks(p["A"][sel], p["B"][sel], p["C"][sel], p["step"]):
                q = sel[run]
                pts, _, (uc, ul) = fd.sample_tris(p["A"][q], p["B"][q], p["C"][q], p["step"], (p["uvc"][q], p["uvl"][q]))
                ins = (pts[:, 0] >= x0) & (pts[:, 0] <= x1) & (pts[:, 2] >= z0) & (pts[:, 2] <= z1)
                if keep is not None:
                    ins &= keep(pts[:, 0], pts[:, 2])
                pts, uc, ul = pts[ins], uc[ins], ul[ins]
                lx, ly = lp.texel(ul, p["lwrap"])
                key = ly * lp.w + lx
                _, first = np.unique(key, return_index=True)         # one sample a dot
                first = first[~np.isin(key[first], got)]             # runs, and meshes, can share dots
                got = np.concatenate([got, key[first]])
                pts, uc, lx, ly = pts[first], uc[first], lx[first], ly[first]
                cx, cy = cp.texel(uc, p["cwrap"])
                light = lp.light(lx, ly)
                drawn = cp.colour(cx, cy) * light
                X.append(pts[:, 0]); Y.append(pts[:, 1]); Z.append(pts[:, 2])
                L.append(light @ LUM); D.append(drawn @ LUM); M.append(np.full(len(pts), pi))
                PX.append(lx); PY.append(ly)                         # the light picture's dot (column, row from the top): shade_mask.py
                GUARD.check()
            seen[p["light"]] = got
        cat = lambda v: np.concatenate(v) if v else np.zeros(0)
        return dict(x=cat(X), y=cat(Y), z=cat(Z), light=cat(L), drawn=cat(D), part=cat(M).astype(int),
                    px=cat(PX).astype(np.int64), py=cat(PY).astype(np.int64))


# --------------------------------------------------------------------------- distance to the wood
def edt_cells(mask, R):
    """Distance (in cells) from every cell to the nearest True cell, exact up to R; over R reads as over R."""
    H, W = mask.shape
    idx = np.arange(W, dtype=np.int32)[None, :]
    left = np.maximum.accumulate(np.where(mask, idx, np.int32(-10 ** 6)), axis=1)
    right = np.minimum.accumulate(np.where(mask, idx, np.int32(10 ** 6))[:, ::-1], axis=1)[:, ::-1]
    g = np.minimum(idx - left, right - idx).clip(max=R + 1).astype(np.float32)
    pad = np.full((H + 2 * R, W), float((R + 1) ** 2), np.float32)
    pad[R:R + H] = g * g
    out = np.full((H, W), float((R + 1) ** 2), np.float32)
    for dy in range(-R, R + 1):
        np.minimum(out, pad[R + dy:R + dy + H] + float(dy * dy), out=out)
    return np.sqrt(out)


class Window:
    def __init__(self, x0, x1, z0, z1):
        self.x0, self.z0 = x0, z0
        self.w = int(np.ceil((x1 - x0) / CELL)) + 1
        self.h = int(np.ceil((z1 - z0) / CELL)) + 1

    def cells(self, x, z):
        return np.floor((x - self.x0) / CELL).astype(int), np.floor((z - self.z0) / CELL).astype(int)

    def mask(self, x, z, m=None):
        if m is None:
            m = np.zeros((self.h, self.w), bool)
        i, j = self.cells(x, z)
        ok = (i >= 0) & (i < self.w) & (j >= 0) & (j < self.h)
        m[j[ok], i[ok]] = True
        return m

    def read(self, grid, x, z, outside):
        i, j = self.cells(x, z)
        ok = (i >= 0) & (i < self.w) & (j >= 0) & (j < self.h)
        out = np.full(len(x), outside, np.float64)
        out[ok] = grid[j[ok], i[ok]]
        return out


def height_grid(dots, win, cell=0.05):
    """Mean floor height on a coarse grid over the window; empty cells are filled from their neighbours."""
    nx, nz = int(win.w * CELL / cell) + 2, int(win.h * CELL / cell) + 2
    i = np.clip(((dots["x"] - win.x0) / cell).astype(int), 0, nx - 1)
    j = np.clip(((dots["z"] - win.z0) / cell).astype(int), 0, nz - 1)
    s = np.zeros((nz, nx)); c = np.zeros((nz, nx))
    np.add.at(s, (j, i), dots["y"]); np.add.at(c, (j, i), 1)
    H = np.where(c > 0, s / np.maximum(c, 1), np.nan)
    for _ in range(60):
        e = np.isnan(H)
        if not e.any():
            break
        P = np.pad(H, 1, constant_values=np.nan)
        nb = np.stack([P[1:-1, :-2], P[1:-1, 2:], P[:-2, 1:-1], P[2:, 1:-1]])
        cnt = (~np.isnan(nb)).sum(0)
        fill = np.where(cnt > 0, np.nansum(nb, 0) / np.maximum(cnt, 1), np.nan)
        H[e] = fill[e]

    def at(x, z):
        ii = np.clip(((x - win.x0) / cell).astype(int), 0, nx - 1)
        jj = np.clip(((z - win.z0) / cell).astype(int), 0, nz - 1)
        return H[jj, ii]
    return at


# --------------------------------------------------------------------------- objects
class Wood:
    """The wood mesh joined into pieces. Holds corners and triangles only; points are sampled one object
    at a time and let go (never a whole forest's point cloud)."""

    def __init__(self, geo):
        m = fd.Mesh(geo, fd.WOOD_MESH)
        self.P, self.tri = m.P, m.tri
        piece, self.n_pieces = fd.join_pieces(len(m.P), m.face_n, m.face_i)
        tri_piece = piece[m.tri[:, 0]]
        t_order = np.argsort(tri_piece, kind="stable")
        t_bounds = np.searchsorted(tri_piece[t_order], np.arange(self.n_pieces + 1))
        c_order = np.argsort(piece, kind="stable")
        c_bounds = np.searchsorted(piece[c_order], np.arange(self.n_pieces + 1))
        large = []
        for k in range(self.n_pieces):
            Q = m.P[c_order[c_bounds[k]:c_bounds[k + 1]]]
            if len(Q) < 3:
                continue
            c = Q.mean(0)
            w, V = np.linalg.eigh(np.cov((Q - c).T))
            t = (Q - c) @ V[:, -1]
            if t.max() - t.min() < LARGE_M:
                continue
            large.append(dict(piece=k, centre=c, tris=t_order[t_bounds[k]:t_bounds[k + 1]], corners=Q))
        self.n_large = len(large)
        self.objects, used = [], set()
        for a in large:                              # a stump's body and lids share a centre seen from above
            if a["piece"] in used:
                continue
            g = [a]
            used.add(a["piece"])
            for b in large:
                if b["piece"] not in used and np.hypot(*(a["centre"] - b["centre"])[[0, 2]]) <= SAME_OBJECT_M:
                    g.append(b); used.add(b["piece"])
            ids = sorted(p["piece"] for p in g)
            Q = np.concatenate([p["corners"] for p in g])
            self.objects.append(dict(pieces=ids, name=str(ids[0]) if len(ids) == 1 else "%d-%d" % (ids[0], ids[-1]),
                                     tris=np.concatenate([p["tris"] for p in g]), corners=Q, lo=Q.min(0), hi=Q.max(0)))

    def abc(self, o, box=None):
        t = self.tri[o["tris"]]
        A, B, C = self.P[t[:, 0]], self.P[t[:, 1]], self.P[t[:, 2]]
        if box is not None:                          # only the triangles that reach into a window
            x0, x1, z0, z1 = box
            lo, hi = np.minimum.reduce([A, B, C]), np.maximum.reduce([A, B, C])
            ok = (hi[:, 0] >= x0) & (lo[:, 0] <= x1) & (hi[:, 2] >= z0) & (lo[:, 2] <= z1)
            A, B, C = A[ok], B[ok], C[ok]
        return A, B, C

    def stream(self, o, step, box=None):
        """The object's surface as points, a bounded run at a time."""
        A, B, C = self.abc(o, box)
        for run in fd.chunks(A, B, C, step):
            pts, _, _ = fd.sample_tris(A[run], B[run], C[run], step)
            GUARD.check()
            yield pts


def bark_tris(meta, geo):
    """Trunk bark as triangles, read once a forest."""
    out = []
    for name in meta["meshes"]:
        if not name.startswith("bark_"):
            continue
        m = fd.Mesh(geo, name)
        A, B, C = m.P[m.tri[:, 0]], m.P[m.tri[:, 1]], m.P[m.tri[:, 2]]
        out.append((A, B, C, np.minimum.reduce([A, B, C]), np.maximum.reduce([A, B, C])))
    return out


def mark_low_bark(bark, win, mask, box, floor_at, y_top):
    """Mark trunk bark close to the floor inside the window into `mask` (it is 'other wood')."""
    x0, x1, z0, z1 = box
    for A, B, C, lo, hi in bark:
        sel = np.flatnonzero((hi[:, 0] >= x0) & (lo[:, 0] <= x1) & (hi[:, 2] >= z0) & (lo[:, 2] <= z1) & (lo[:, 1] <= y_top))
        if not len(sel):
            continue
        for run in fd.chunks(A[sel], B[sel], C[sel], OTHER_STEP):
            q = sel[run]
            pts, _, _ = fd.sample_tris(A[q], B[q], C[q], OTHER_STEP)
            pts = pts[(pts[:, 0] >= x0) & (pts[:, 0] <= x1) & (pts[:, 2] >= z0) & (pts[:, 2] <= z1) & (pts[:, 1] <= y_top)]
            if len(pts):
                pts = pts[pts[:, 1] - floor_at(pts[:, 0], pts[:, 2]) < LOW_WOOD_M]
                win.mask(pts[:, 0], pts[:, 2], mask)
            GUARD.check()


def lying_cards(meta, geo):
    """Centres of leaf-card faces that lie flat (the floor test is done by the caller)."""
    out = []
    for name in meta["meshes"]:
        if not name.startswith("cards_"):
            continue
        m = fd.Mesh(geo, name)
        A, B, C = m.P[m.tri[:, 0]], m.P[m.tri[:, 1]], m.P[m.tri[:, 2]]
        nrm = np.cross(B - A, C - A)
        ln = np.linalg.norm(nrm, axis=1)
        flat = np.abs(nrm[:, 1]) >= CARD_UP * np.maximum(ln, 1e-12)
        out.append(((A + B + C) / 3.0)[flat])
        del m, A, B, C, nrm
    return np.concatenate(out) if out else np.zeros((0, 3))


def strip_number(vals_near, vals_far):
    if len(vals_near) < MIN_DOTS or len(vals_far) < MIN_DOTS:
        return None
    return float(vals_near.mean() / vals_far.mean())


def measure_one(o, wood, floor, bark, cards, places, reach):
    """All the numbers of one object. Everything sampled here is let go when it returns."""
    Q = o["corners"]
    row = dict(place=None, dist_m=None, nearest_m=None, bearing_deg=None, turn=None)
    if places:
        near_d = [float(np.hypot(Q[:, 0] - v["x"], Q[:, 2] - v["z"]).min()) for v in places]
        if min(near_d) > reach:                      # judged on its corners, before anything is sampled
            return None
    margin = FAR[1] + 0.05
    box = (o["lo"][0] - margin, o["hi"][0] + margin, o["lo"][2] - margin, o["hi"][2] + margin)
    x0, x1, z0, z1 = box
    win = Window(x0, x1, z0, z1)
    # pass 1 over the wood: its outline seen from above, and its centre and long axis
    fp = np.zeros((win.h, win.w), bool)
    w_top = np.full((win.h, win.w), -np.inf, np.float32)   # the wood's top and underside in each cell (for the meeting line)
    w_bot = np.full((win.h, win.w), np.inf, np.float32)
    n, s1, s2 = 0, np.zeros(3), np.zeros((2, 2))
    for pts in wood.stream(o, WOOD_STEP):
        win.mask(pts[:, 0], pts[:, 2], fp)
        ci, cj = win.cells(pts[:, 0], pts[:, 2])
        cok = (ci >= 0) & (ci < win.w) & (cj >= 0) & (cj < win.h)
        np.maximum.at(w_top, (cj[cok], ci[cok]), pts[cok, 1].astype(np.float32))
        np.minimum.at(w_bot, (cj[cok], ci[cok]), pts[cok, 1].astype(np.float32))
        n += len(pts); s1 += pts.sum(0); s2 += pts[:, [0, 2]].T @ pts[:, [0, 2]]
    centre = s1 / n
    c2 = centre[[0, 2]]
    w, V = np.linalg.eigh(s2 / n - np.outer(c2, c2))
    ax = V[:, -1] * (1.0 if V[np.argmax(np.abs(V[:, -1])), -1] >= 0 else -1.0)
    t = (Q[:, [0, 2]] - c2) @ ax                     # the ends of a shape are at its corners
    sd = (Q[:, [0, 2]] - c2) @ np.array([-ax[1], ax[0]])
    length, width = float(t.max() - t.min()), float(sd.max() - sd.min())
    kind = "log" if length / max(width, 1e-6) >= SLENDER else ("stump" if len(o["pieces"]) > 1 else "chunk")
    if places:
        cd = [float(np.hypot(centre[0] - v["x"], centre[2] - v["z"])) for v in places]
        pl = places[int(np.argmin(cd))]
        yaw = np.degrees(pl["yaw"]) if pl.get("yaw") is not None else 0.0
        row = dict(place=pl["place"], dist_m=round(min(cd), 1), nearest_m=round(min(near_d), 1),
                   bearing_deg=round((fd.bearing_deg(pl, centre[0], centre[2]) - yaw) % 360.0))
        row["turn"] = round(row["bearing_deg"] / 60.0, 1)
    R = int(round(FAR[1] / CELL)) + 8
    dist = edt_cells(fp, R) * CELL
    GUARD.check()
    # the floor: only triangles that can reach the strips, only dots within the far strip's outer edge
    cw = 0.10
    coarse = fp[:fp.shape[0] // 10 * 10, :fp.shape[1] // 10 * 10].reshape(fp.shape[0] // 10, 10, fp.shape[1] // 10, 10).any((1, 3))
    pad = int(3.2 / cw)
    cdist = edt_cells(np.pad(coarse, pad), int(3.0 / cw)) * cw

    def near(lo, hi):
        half = 0.5 * np.hypot(hi[:, 0] - lo[:, 0], hi[:, 2] - lo[:, 2])
        i = np.floor((0.5 * (lo[:, 0] + hi[:, 0]) - x0) / cw).astype(int) + pad
        j = np.floor((0.5 * (lo[:, 2] + hi[:, 2]) - z0) / cw).astype(int) + pad
        inside = (i >= 0) & (i < cdist.shape[1]) & (j >= 0) & (j < cdist.shape[0])
        d = np.full(len(half), 99.0)
        d[inside] = cdist[j[inside], i[inside]]
        return (half > 1.5) | (d <= FAR[1] + 0.25 + half)       # very large triangles are kept on the window test alone

    reach_d = FAR[1] + 0.05
    dots = floor.dots(x0, x1, z0, z1, near=near, keep=lambda x, z: win.read(dist, x, z, 9.0) <= reach_d)
    d = win.read(dist, dots["x"], dots["z"], 9.0)
    floor_at = height_grid(dots, win)
    # other wood inside the window: other large objects, and trunk bark close to the floor
    om = np.zeros((win.h, win.w), bool)
    for q in wood.objects:
        if q is not o and q["hi"][0] >= x0 and q["lo"][0] <= x1 and q["hi"][2] >= z0 and q["lo"][2] <= z1:
            for pts in wood.stream(q, WOOD_STEP, box):
                win.mask(pts[:, 0], pts[:, 2], om)
    mark_low_bark(bark, win, om, box, floor_at, (dots["y"].max() if len(dots["y"]) else 0.0) + LOW_WOOD_M)
    od = win.read(edt_cells(om, int(round(OTHER_WOOD_M / CELL)) + 2) * CELL, dots["x"], dots["z"], 9.0) if om.any() else np.full(len(d), 9.0)
    del om
    near_s = (d > NEAR[0]) & (d <= NEAR[1]) & (od > 0.005)           # not under other wood
    far_s = (d > FAR[0]) & (d <= FAR[1]) & (od > OTHER_WOOD_M)
    contact = strip_number(dots["drawn"][near_s], dots["drawn"][far_s])
    shade = strip_number(dots["light"][near_s], dots["light"][far_s])
    crease_s = (d > CREASE[0]) & (d <= CREASE[1]) & (od > 0.005)
    crease = strip_number(dots["drawn"][crease_s], dots["drawn"][far_s])
    # the same strips measured from the MEETING LINE: where the wood's surface crosses the floor. Seen from above, a
    # stump's outline is its buried flare and a log's is its widest part, so the outline can sit up to 20 cm outside the
    # line the eye sees. Cells where the floor is inside the wood are the wood here; floor under an overhang counts as floor.
    gx = win.x0 + (np.arange(win.w) + 0.5) * CELL
    gz = win.z0 + (np.arange(win.h) + 0.5) * CELL
    fl = floor_at(np.tile(gx, win.h), np.repeat(gz, win.w)).reshape(win.h, win.w)
    meet = fp & (w_bot <= fl + MEET_LIFT_M) & (w_top >= fl + MEET_LIFT_M)
    crease_m = contact_m = None
    if meet.any():
        dm = win.read(edt_cells(meet, R) * CELL, dots["x"], dots["z"], 9.0)
        far_m = (dm > FAR[0]) & (dm <= FAR[1]) & (od > OTHER_WOOD_M)
        contact_m = strip_number(dots["drawn"][(dm > NEAR[0]) & (dm <= NEAR[1]) & (od > 0.005)], dots["drawn"][far_m])
        crease_m = strip_number(dots["drawn"][(dm > CREASE[0]) & (dm <= CREASE[1]) & (od > 0.005)], dots["drawn"][far_m])
    del w_top, w_bot, meet
    # pass 2 over the wood: the gap number, slice by slice
    nb = max(1, int(round(length / SLICE_M))) if kind == "log" else SECTORS   # equal slices: no thin sliver at an end
    under = np.full(nb, np.inf)
    for pts in wood.stream(o, WOOD_STEP):
        clear = pts[:, 1] - floor_at(pts[:, 0], pts[:, 2])
        if kind == "log":
            b = np.floor(((pts[:, [0, 2]] - c2) @ ax - t.min()) / length * nb).astype(int).clip(0, nb - 1)
        else:
            ang = np.arctan2(pts[:, 2] - centre[2], pts[:, 0] - centre[0])
            b = np.floor((ang + np.pi) / (2 * np.pi) * SECTORS).astype(int) % SECTORS
        np.fmin.at(under, b, clear)                  # fmin: a point with no floor under it is skipped, not spread
    under = under[np.isfinite(under)]
    share = float((under > GAP_FLAG_M).mean())
    cd_ = win.read(dist, cards[:, 0], cards[:, 2], 9.0) if len(cards) else np.zeros(0)
    sel = cd_ <= CARD_BAND_M
    n_cards = int((np.abs(cards[sel, 1] - floor_at(cards[sel, 0], cards[sel, 2])) <= CARD_LIFT_M).sum()) if sel.any() else 0
    row.update(object=o["name"], pieces=o["pieces"], kind=kind, length_m=round(length, 1), width_m=round(width, 2),
               centre=[round(float(v), 2) for v in centre],
               contact=None if contact is None else round(contact, 2), shade=None if shade is None else round(shade, 2),
               contact_raw=contact, shade_raw=shade, crease=None if crease is None else round(crease, 2), crease_raw=crease,
               crease_meet=None if crease_m is None else round(crease_m, 2), contact_meet=None if contact_m is None else round(contact_m, 2),
               crease_meet_raw=crease_m, contact_meet_raw=contact_m,
               verdict="no number" if contact is None else ("grounded" if contact <= PASS else "NOT GROUNDED"),
               gap_worst_cm=round(float(under.max()) * 100, 1), gap_median_cm=round(float(np.median(under)) * 100, 1),
               gap_share_in_air=round(share, 2), gap_flag=bool(share > GAP_FLAG_SHARE),
               near_dots=int(near_s.sum()), far_dots=int(far_s.sum()), lying_cards=n_cards,
               floor_parts=sorted({floor.parts[k]["name"] for k in np.unique(dots["part"][near_s | far_s])}) if (near_s | far_s).any() else [])
    return row


def measure(meta, geo, texdir, reach=REACH_M, quiet=False, edit=None, only=None):
    """edit(floor): change the floor's pictures in memory before measuring (shade_apply.py numbers: a pictures-only
    job measures a shade that was never saved). only: measure just these object names."""
    floor = Floor(meta, geo, texdir)
    if edit is not None:
        edit(floor)
    GUARD.check()
    wood = Wood(geo)
    places = meta.get("places", [])
    cards = lying_cards(meta, geo)
    bark = bark_tris(meta, geo)
    GUARD.check()
    rows = []
    for o in wood.objects:                           # one object at a time; nothing of it is kept but its row
        if only is not None and o["name"] not in only:
            continue
        row = measure_one(o, wood, floor, bark, cards, places, reach)
        GUARD.check()
        if row is None:
            continue
        rows.append(row)
        if not quiet:
            print(line(row), flush=True)
    rows.sort(key=lambda r: (r["place"] or 0, r["dist_m"] or 0))
    return dict(forest=meta.get("stand"), file=meta.get("forest_file"), sha256=meta.get("sha256"), pieces=wood.n_pieces, large_pieces=wood.n_large,
                objects=rows, bands=dict(near_m=NEAR, far_m=FAR, pass_mark=PASS, reach_m=reach))


def num(v):
    return "  - " if v is None else "%.2f" % v


def line(r):
    return ("%-9s %-5s place %s  %4s m  bearing %3s (turn %s)  contact %s  crease %s  shade %s  from the meeting line: wide %s crease %s  %-12s gap worst %5.1f cm, %3.0f%% of slices in the air%s  [%d near, %d far dots]"
            % (r["object"], r["kind"], r["place"], r["dist_m"], r["bearing_deg"], r["turn"], num(r["contact"]), num(r["crease"]), num(r["shade"]),
               num(r.get("contact_meet")), num(r.get("crease_meet")), r["verdict"],
               r["gap_worst_cm"], 100 * r["gap_share_in_air"], " FLAG" if r["gap_flag"] else "", r["near_dots"], r["far_dots"]))


def markdown(res):
    out = ["| Object (pieces) | Kind | Place | Metres | Bearing (turn) | Contact number (drawn) | Crease number (first 6 cm) | Shade number (light only) | Reads as | Gap: worst slice | Slices in the air | Lying leaf cards within 0.6 m |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["objects"]:
        out.append("| %s | %s, %.1f m | %s | %s | %s (%s) | %s | %s | %s | %s | %.0f cm | %.0f %%%s | %d |" % (
            r["object"], r["kind"], r["length_m"], r["place"], r["dist_m"], r["bearing_deg"], r["turn"], num(r["contact"]).strip(), num(r["crease"]).strip(), num(r["shade"]).strip(),
            r["verdict"], r["gap_worst_cm"], 100 * r["gap_share_in_air"], " (flag)" if r["gap_flag"] else "", r["lying_cards"]))
    return "\n".join(out)


def summary(res):
    c = np.array([r["contact_raw"] for r in res["objects"] if r["contact_raw"] is not None])
    s = np.array([r["shade_raw"] for r in res["objects"] if r["shade_raw"] is not None])
    lg = np.array([r["contact_raw"] for r in res["objects"] if r["contact_raw"] is not None and r["kind"] == "log"])
    if not len(c):
        return "no object with a number"
    cr = np.array([r["crease_raw"] for r in res["objects"] if r.get("crease_raw") is not None])
    return ("%d objects with a number: contact median %.2f (%.2f to %.2f), crease median %s, shade median %.2f; logs only: %d, contact median %s; grounded %d, NOT GROUNDED %d"
            % (len(c), np.median(c), c.min(), c.max(), "%.2f" % np.median(cr) if len(cr) else "-", np.median(s), len(lg), "%.2f" % np.median(lg) if len(lg) else "-",
               int((c <= PASS).sum()), int((c > PASS).sum())))


# --------------------------------------------------------------------------- self-test on made-up floors
def made_up(band, where="light", lift=-0.10, tmp=None):
    """A flat 8 x 6 m floor with one 4 m log on it. band = the drawn darkening beside the log (1.0 = none),
    put into the light picture or into the colour picture. lift = underside of the log over the floor, metres."""
    S, W = 8.0, 1024
    xs, zs = np.arange(0, S + 1e-6, 0.1), np.arange(0, 6 + 1e-6, 0.1)
    gx, gz = np.meshgrid(xs, zs)
    P = np.stack([gx.ravel(), np.zeros(gx.size), gz.ravel()], 1)
    nx, nz = len(xs), len(zs)
    quads = [[j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i] for j in range(nz - 1) for i in range(nx - 1)]
    fi = np.array(quads).ravel()
    lay = np.stack([P[:, 0] / S, P[:, 2] / S], 1)                    # the light picture's layout: 0.78 cm a dot
    geo = {"ground_test|P": P.astype(np.float32), "ground_test|n": np.full(len(quads), 4, np.int32), "ground_test|i": fi.astype(np.int32),
           "ground_test|st1": lay[fi].astype(np.float32), "ground_test|st1i": np.zeros(0, np.int32),
           "ground_test|st": (lay[fi] if where == "colour" else P[fi][:, [0, 2]] / 0.5).astype(np.float32), "ground_test|sti": np.zeros(0, np.int32)}
    x0, x1, z0, z1, hgt = 2.0, 6.0, 2.8, 3.2, 0.4                    # the log: a box 4 x 0.4 x 0.4 m
    c = np.array([[x, y, z] for x in (x0, x1) for y in (lift, lift + hgt) for z in (z0, z1)])
    box = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
    chip = c * 0.02 + [7.5, 0.0, 0.5]                                 # a 8 cm chip: must not be listed
    geo["logs|P"] = np.concatenate([c, chip]).astype(np.float32)
    geo["logs|n"] = np.full(12, 4, np.int32)
    geo["logs|i"] = np.concatenate([np.array(box).ravel(), np.array(box).ravel() + 8]).astype(np.int32)
    # distance of every dot to the log's footprint, then the band: full to 25 cm, gone by 45 cm
    px = (np.arange(W) + 0.5) / W * S
    X, Zv = np.meshgrid(px, px[::-1])                                  # row 0 is the top of the picture (v = 1)
    dd = np.hypot(np.maximum.reduce([x0 - X, X - x1, np.zeros_like(X)]), np.maximum.reduce([z0 - Zv, Zv - z1, np.zeros_like(X)]))
    f = 1.0 - (1.0 - band) * np.clip((0.45 - dd) / 0.20, 0, 1)
    rng = np.random.default_rng(7)
    flat_light = np.full((W, W), 0.6)                                 # 0.6 = level 153 exactly, so 8-bit storage does not move the known band
    lin_to_srgb = lambda v: np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)
    if where == "light":
        light = flat_light * f ** (1 / 2.2)                           # stored value; the game raises it to 2.2
        colour = lin_to_srgb(np.clip(0.25 + 0.06 * rng.standard_normal((256, 256)), 0.02, 1))   # a detail tile, mean 0.25
        cwrap = "repeat"
    else:
        light = flat_light
        colour = lin_to_srgb(0.25 * f)                                # the colour picture holds the darkening
        cwrap = "clamp"
    save = lambda a, n: Image.fromarray(np.repeat((np.clip(a, 0, 1) * 255).round().astype(np.uint8)[..., None], 3, 2)).save(os.path.join(tmp, n))
    save(light, "ground_test_lm.png"); save(colour, "ground_test_col.png")
    meta = dict(stand="made-up", places=[dict(place=1, x=4.0, y=1.6, z=0.0, yaw=0.0)],
                meshes={"ground_test": dict(colour=dict(file="ground_test_col.png", wrap=cwrap, uv="st"),
                                            light=dict(file="ground_test_lm.png", wrap="clamp", uv="st1")), "logs": {}})
    return meta, geo


def selftest():
    ok = True

    def check(name, got, want, tol):
        nonlocal ok
        good = got is not None and abs(got - want) <= tol
        ok &= good
        print("  %-66s got %s  want %.2f within %.2f  %s" % (name, "none" if got is None else "%.3f" % got, want, tol, "ok" if good else "FAIL"))

    def says(name, got, want):
        nonlocal ok
        ok &= got == want
        print("  %-66s got %s  want %s  %s" % (name, got, want, "ok" if got == want else "FAIL"))
    with tempfile.TemporaryDirectory() as tmp:
        print("1. a floor with a known 0.70 band in its light picture (a grounded log)")
        r = measure(*made_up(0.70, tmp=tmp), tmp, quiet=True)
        o = r["objects"][0]
        says("objects listed (the 8 cm chip is left out)", len(r["objects"]), 1)
        check("contact number (drawn)", o["contact_raw"], 0.70, 0.02)
        check("shade number (light only)", o["shade_raw"], 0.70, 0.02)
        check("crease number (first 6 cm, drawn)", o["crease_raw"], 0.70, 0.02)
        says("reads as", o["verdict"], "grounded")
        says("gap flag", o["gap_flag"], False)
        check("gap, worst slice, cm (the log is sunk 10 cm)", o["gap_worst_cm"], -10.0, 1.0)
        print("2. the same floor with no band (a floating log)")
        o = measure(*made_up(1.00, tmp=tmp), tmp, quiet=True)["objects"][0]
        check("contact number (drawn)", o["contact_raw"], 1.00, 0.02)
        check("shade number (light only)", o["shade_raw"], 1.00, 0.02)
        says("reads as", o["verdict"], "NOT GROUNDED")
        print("3. the 0.70 band is in the COLOUR picture, the light picture is flat")
        o = measure(*made_up(0.70, where="colour", tmp=tmp), tmp, quiet=True)["objects"][0]
        check("contact number (drawn) sees it", o["contact_raw"], 0.70, 0.02)
        check("shade number (light only) does not", o["shade_raw"], 1.00, 0.02)
        says("reads as", o["verdict"], "grounded")
        print("4. the log lifted 25 cm clear of the floor, no band")
        o = measure(*made_up(1.00, lift=0.25, tmp=tmp), tmp, quiet=True)["objects"][0]
        check("gap, worst slice, cm", o["gap_worst_cm"], 25.0, 1.0)
        says("gap flag", o["gap_flag"], True)
        says("reads as", o["verdict"], "NOT GROUNDED")
    print("SELFTEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


# --------------------------------------------------------------------------- command line
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("forest", nargs="?")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--work", help="folder for the dump (default: the system temp folder)")
    ap.add_argument("--reach", type=float, default=REACH_M)
    ap.add_argument("--json")
    ap.add_argument("--md")
    ap.add_argument("--max-gb", type=float, default=MAX_GB, help="memory guard: stop over this many GB (default %(default)s)")
    a = ap.parse_args()
    GUARD.limit = int(a.max_gb * 1024 ** 3)
    GUARD.start()
    if a.selftest:
        code = selftest()
        print(GUARD.report())
        sys.exit(code)
    if not a.forest:
        ap.error("give a forest folder, or --selftest")
    if os.path.isfile(os.path.join(a.forest, "meta.json")):
        dumpdir = a.forest
    else:
        tag = os.path.basename(os.path.normpath(a.forest)).replace(".usdz", "")
        dumpdir = os.path.join(a.work or os.path.join(tempfile.gettempdir(), "ground-shadows"), tag)
        if subprocess.call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "forest_dump.py"), a.forest, dumpdir]):
            sys.exit("contact_number: the dump failed")
    meta, geo = fd.load_dump(dumpdir)
    print("forest %s  file sha256 %s" % (meta.get("stand"), (meta.get("sha256") or "")[:12]))
    print("strips: near %.2f-%.2f m, far %.2f-%.2f m; pass mark %.2f [p]; reach %.0f m [p]" % (NEAR + FAR + (PASS, a.reach)))
    res = measure(meta, geo, os.path.join(dumpdir, "tex"), a.reach)
    print("wood pieces %d, large %d, objects within reach %d" % (res["pieces"], res["large_pieces"], len(res["objects"])))
    print(summary(res))
    print(GUARD.report())
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    if a.md:
        open(a.md, "w").write(markdown(res) + "\n")


if __name__ == "__main__":
    main()
