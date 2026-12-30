"""The stand at one viewpoint, built in Blender from layout.json (used by look_test.py and place_mushrooms.py).

Frame: the viewpoint's view frame (ffs_common.to_view; Art/forest/pano/pano.json): +y = its facing, +x = screen right,
origin = the viewpoint pivot, camera = HuntCamera.viewpoint (pitch 24, d 5.4, L 4.6, cy 0.6). Contents:
  - the game's own trees (HuntLayout.stand: where finds hide behind trunks), logs, stumps and props, at their places;
  - fill trees darted OUTSIDE the game stand (> 11 m from its middle, as the ring) so the forest reads as a real stand
    without adding trunks the game's hide checks do not know about [p];
  - ground relief + moss / litter by the zone's `ground` (species.GROUND), snow when asked;
  - the Spruce and moss day light and fog (forest_lib.day_light).
Every placement beyond the game's, and every size, is a drawing choice [p]."""
import math
import os
import random

import numpy as np

import forest_lib as fl
import trees as tr
from species import GROUND, SNOW, SPECIES

NZ = [fl.Noise2(100 + i) for i in range(8)]


def make_ground_fn(game_trees_v, moss, relief_k=1.0):
    """relief_k (round 1, pine_ridge: rolling felt hills) scales the broad / hummock / cushion relief; a 2-5 cm
    micro-relief is added under it [p]."""
    TX = np.array([t[0] for t in game_trees_v] or [99.0])
    TY = np.array([t[1] for t in game_trees_v] or [99.0])
    TR = np.array([t[2] for t in game_trees_v] or [0.1])
    hum_k = (0.12 + 0.25 * moss) * relief_k                         # mossy ground: bigger hummocks [p]
    cush_k = 0.11 * relief_k

    def parts(x, y):
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        broad = 0.30 * relief_k * NZ[0](x / 8.0, y / 8.0)
        hum = hum_k * fl.softplus(NZ[1](x / 1.9, y / 1.9), 5.0)
        cush = cush_k * moss * fl.softplus(NZ[2](x / 0.75, y / 0.75), 6.0)
        lump = 0.012 * NZ[3](x / 0.22, y / 0.22) + (0.022 * NZ[5](x / 0.45, y / 0.45) if relief_k < 1 else 0.0)
        mound = np.zeros_like(x)
        for tx, ty, trr in zip(TX, TY, TR):
            mound = mound + (0.10 + 0.5 * trr) * np.exp(-((x - tx) ** 2 + (y - ty) ** 2) / 0.85 ** 2)
        return broad, hum, cush, lump, mound

    def h(x, y):
        return sum(parts(x, y))

    def relief(x, y):
        b, hm, c, l, m = parts(x, y)
        return np.clip((hm / max(hum_k, 1e-3) * 0.65 + c / cush_k * 0.35 - 0.08) / 0.75, 0, 1)
    return h, relief


def contact_of(X, Y, trunks):
    """ffs round 1: 0..1 darkening around trunk feet (contact shadow + litter; AO is gone in Blender 5.2) [p]."""
    c = np.zeros_like(X)
    x0, x1, y0, y1 = X.min() - 2, X.max() + 2, Y.min() - 2, Y.max() + 2
    for tx, ty, r in trunks:
        if x0 < tx < x1 and y0 < ty < y1:
            d = np.hypot(X - tx, Y - ty) - r * 1.3
            c = np.maximum(c, np.exp(-np.maximum(d, 0) / 0.3))
    return c


def build_ground(coll, mat, ground_h, relief, moss_share, mode, trunks=()):
    out = []
    for name, (x0, x1, y0, y1, step) in (("ground_near", (-9, 9, -2.5, 16, 0.05 if mode == "final" else 0.08)),
                                         ("ground_far", (-70, 70, -15, 110, 0.6))):
        xs = np.arange(x0, x1 + 1e-6, step)
        ys = np.arange(y0, y1 + 1e-6, step)
        X, Y = np.meshgrid(xs, ys)
        Z = ground_h(X, Y) - (0.03 if name == "ground_far" else 0.0)
        mossmask = np.clip((NZ[4](X / 1.3, Y / 1.3) * 0.5 + 0.5) + (moss_share - 0.5) * 1.6, 0, 1)
        A = fl.Acc()
        A.add(np.stack([X, Y, Z], -1).reshape(-1, 3), fl.grid_faces(len(ys), len(xs), False), 0,
              relief=relief(X, Y).ravel(), litter=(1 - mossmask).ravel(), contact=contact_of(X, Y, trunks).ravel())
        out.append(A.build(name, coll, [mat]))
    return out


def dart_fill(vp, kinds, game_v, rng, spacing, max_n=600):
    """Fill trees in a wedge in front of the camera (the pano's dart rule, spacing grid), never inside the game stand
    (11 m from its middle, where the game's own trees and hide checks rule)."""
    sy, cy = math.sin(vp["yaw"]), math.cos(vp["yaw"])
    cx_v, cy_v = -vp["x"] * cy + vp["z"] * sy, -vp["x"] * sy - vp["z"] * cy     # the stand middle (game 0, 0)
    cell = {}

    def key(x, y):
        return int(math.floor(x / spacing)), int(math.floor(y / spacing))

    def free(x, y):
        kx, ky = key(x, y)
        return all((x - a) ** 2 + (y - b) ** 2 >= spacing ** 2
                   for ix in (kx - 1, kx, kx + 1) for iy in (ky - 1, ky, ky + 1) for a, b in cell.get((ix, iy), ()))
    for x, y, _ in game_v:
        cell.setdefault(key(x, y), []).append((x, y))
    out = []
    w = [([1.0, 0.7, 0.5][i] if i < 3 else 0.4) for i in range(len(kinds))]
    for _ in range(40000):
        if len(out) >= max_n:
            break
        y = rng.uniform(-12, 70)
        hw = 9 + 0.45 * max(y, 0)
        x = rng.uniform(-hw - 12, hw + 12)
        if math.hypot(x - cx_v, y - cy_v) < 11.0 or (y < 3.6 and abs(x) < 1.8) or not free(x, y):
            continue
        cell.setdefault(key(x, y), []).append((x, y))
        out.append((rng.choices(kinds, w)[0], x, y, rng.uniform(0.15, 0.32)))
    return out


def build(layout, view=0, mode="preview", snow=False, season="summer", fill=True):
    # round 1 pine_ridge (30 Oct): the look is built on the Spruce and moss pano method (pano_look.py); the quick kit
    # below stays only for snow (not ported yet) or FFS_LOOK=kit
    if not snow and os.environ.get("FFS_LOOK", "pano") == "pano":
        import pano_look
        return pano_look.build(layout, view=view, mode=mode, season=season, fill=fill)
    st = layout["stand_layout"]
    vp = next(v for v in st["viewpoints"] if v["index"] == view)
    g = GROUND.get(layout["ground"], GROUND["conifer"])
    snow_k = SNOW["cover"] if snow else 0.0
    sc = fl.bpy.context.scene
    cam, target = fl.hunt_camera("cam_view%d" % view)
    coll = fl.collection("STAND")
    rng = random.Random(1000 + view)
    import ffs_common as fc

    game_v = []
    for t in st["trees"]:
        x, y = fc.to_view(t["x"], t["z"], vp)
        game_v.append((x, y, t["r"]))
    ground_h, relief = make_ground_fn(game_v, g["moss"], g.get("relief_k", 1.0))
    gmat = fl.moss_mat("ground", litter=g["litter"], moss=g.get("moss_hex", ("#7F9E33", "#BFD44C")), snow=snow_k,
                       sat=g.get("sat", 1.0), sheen=g.get("sheen", 1.0), lichen=g.get("lichen_floor", 0.0) if g.get("floor") else 0.0,
                       hi=g.get("hi", 1.0), bare=g.get("bare", 0.0))

    K = tr.kit_accs()
    cam_xy = (0.0, -0.33)
    n_game = 0
    for t, (x, y, r) in zip(st["trees"], game_v):
        if t["kind"] not in SPECIES:
            fl.log("WARN no species row for", t["kind"])
            continue
        dist = math.hypot(x - cam_xy[0], y - cam_xy[1])
        z0 = float(ground_h(np.array([x]), np.array([y]))[0])
        tr.add_tree(K, t["kind"], x, y, z0, r, seed=t["id"] * 7 + 1, dist=dist, ground_h=ground_h, snow=snow_k,
                    season=season, fine=True)
        n_game += 1
    fills = []
    if fill:
        spacing = 2.25 if layout["ground"] == "conifer" else 3.2      # [p]: Spruce and moss used 2.25 m
        fills = dart_fill(vp, [k for k in layout["trees_kinds"] if k in SPECIES], game_v, rng, spacing)
        for i, (k, x, y, r) in enumerate(fills):
            dist = math.hypot(x - cam_xy[0], y - cam_xy[1])
            inview = abs(math.atan2(x, y + 0.33)) < math.radians(40)
            z0 = float(ground_h(np.array([x]), np.array([y]))[0])
            tr.add_tree(K, k, x, y, z0, r, seed=5000 + i, dist=dist, ground_h=ground_h, snow=snow_k, season=season,
                        fine=inview and dist < 40)
    mats = tr.kit_materials(snow=snow_k, season=season)
    tr.build_kit_objects(K, coll, mats)
    trunks = [(x, y, r) for x, y, r in game_v] + [(x, y, r) for _, x, y, r in fills]
    build_ground(coll, gmat, ground_h, relief, g["moss"], mode, trunks)

    # logs and stumps from the game layout (round 1: own deadwood mesh + material, see _log)
    props = fl.Acc()
    logs = fl.Acc()
    logs_v = []
    for i, lg in enumerate(st["logs"]):
        ax, ay = fc.to_view(lg["ax"], lg["az"], vp)
        bx, by = fc.to_view(lg["bx"], lg["bz"], vp)
        logs_v.append(((ax, ay), (bx, by), lg["r"]))
        _log(logs, (ax, ay), (bx, by), lg["r"], ground_h, 300 + i)
    for p in st["props"]:
        x, y = fc.to_view(p["x"], p["z"], vp)
        z0 = float(ground_h(np.array([x]), np.array([y]))[0])
        if p["kind"] == "stump":
            r = 0.22 + 0.1 * p["variant"]
            prof = np.full(10, r) * np.r_[np.linspace(1.25, 1.0, 8), 0.75, 0.05]
            zz = np.r_[np.linspace(-0.2, p["size"], 8), p["size"] - 0.01, p["size"] - 0.03]
            V, F = fl.lathe(prof, zz, 18)
            logs.add(V + [x, y, z0], F, 0, wood=np.r_[np.zeros(8 * 18), np.ones(2 * 18)], moss=0.0)
        elif p["kind"] == "stone":
            V, F = fl.ellipsoid(14, 8)
            nz = fl.Noise2(p["id"])
            V = V * [p["size"] * 1.3, p["size"], p["size"] * 0.6] * (1 + 0.18 * nz(V[:, 0] * 3, V[:, 1] * 3 + V[:, 2]))[:, None]
            props.add(V + [x, y, z0], F, 1)
        elif p["kind"] in ("fern", "shrub", "grass", "sapling"):
            _plant(props, p, x, y, z0, rng, g)
    pm = [fl.bark_mat("log_bark", dict(base=("#6E6458", "#544A40"), lichen=("#5E6838", "#737C48"), lichen_amt=0.8), snow=snow_k),
          fl.plain_mat("stone", ("#8A8780", "#6C6A64"), rough=0.75, scale=4.0, snow=snow_k),
          fl.foliage_mat("understory", ("#6E8C38", "#3F5A24"), snow=snow_k, needle=False)]
    props.build("props", coll, pm)
    logs.build("logs", coll, [fl.log_mat("deadwood", wood=("#8A5A3A", "#A06C46"), snow=snow_k)])  # round 2: decayed orange-brown wood [p]
    n_floor = 0
    if g.get("floor"):
        n_floor = scatter_floor(coll, g, ground_h, trunks, logs_v, view, snow_k)

    fl.day_light(snow=snow)
    fl.log("CHECK stand %s view %d: %d game trees, %d fill trees, %d logs, %d props, %d floor verts, ground %s%s" % (
        layout["stand"], view, n_game, len(fills), len(st["logs"]), len(st["props"]), n_floor, layout["ground"],
        " snow" if snow else ""))
    return dict(camera=cam, target=target, ground_h=ground_h, vp=vp, game_v=game_v, coll=coll)


def _log(A, a, b, r, ground_h, seed):
    """ffs round 1 (critic 30 Oct: perfect cylinders sitting ON the floor): a fallen log seated 45 % of its radius below
    the LOWEST ground under its width, sagging and bending a little, with bark plates and cracks in the mesh, peeled
    wood patches, raised moss on its upper side and jagged broken ends; attributes wood / moss drive log_mat [p]."""
    rs = np.random.RandomState(seed)
    nz, nz2 = fl.Noise2(seed), fl.Noise2(seed + 1)
    a, b = np.array(a, float), np.array(b, float)
    Lg = float(np.linalg.norm(b - a))
    n, sides = max(24, int(Lg / 0.05)), 32
    t = np.linspace(0, 1, n)
    dxy = (b - a) / (Lg + 1e-9)
    perp = np.array([-dxy[1], dxy[0]])
    xy = a[None] + (b - a)[None] * t[:, None] + perp[None] * (0.05 * np.sin(math.pi * t * 1.3 + rs.uniform(0, 6)))[:, None]
    zg = np.min([ground_h(xy[:, 0] + perp[0] * k * r, xy[:, 1] + perp[1] * k * r) for k in (-0.8, 0.0, 0.8)], 0)
    P = np.c_[xy, zg + 0.55 * r - 0.03 * np.sin(math.pi * t)]
    rr = r * (1 + 0.05 * np.sin(t * 9 + rs.uniform(0, 6))) * (1 - 0.12 * t)
    V, F = fl.tube(P, rr, sides)
    V = V.reshape(n, sides, 3)
    off = V - P[:, None, :]
    up = off[..., 2] / (rr[:, None] + 1e-9)                         # -1 bottom .. 1 top
    s = (t * Lg)[:, None] * np.ones((1, sides))
    th = np.linspace(0, 2 * math.pi, sides, endpoint=False)[None] * np.ones((n, 1))
    u_ = th * r
    plates = nz(s / 0.10, u_ / 0.06)
    crack = np.exp(-(nz2(s / 0.35, u_ / 0.05) / 0.12) ** 2)
    wood = np.clip((nz(s / 0.7 + 40, u_ / 0.4) - 0.35) / 0.15, 0, 1)
    moss = np.clip((nz2(s / 0.5 + 20, u_ / 0.3) + up * 0.9 - 0.25) / 0.3, 0, 1) * (up > -0.1) * (1 - wood)
    k = 1 + 0.035 * plates - 0.05 * crack - 0.03 * wood + (0.012 * moss * (0.7 + 0.3 * nz(s / 0.03, u_ / 0.03))) / r
    V = P[:, None, :] + off * k[..., None]
    end_j = np.zeros((n, sides))                                    # jagged broken ends: per-angle splinter lengths
    for e, sign in ((0, -1), (n - 1, 1)):
        jag = np.abs(fl.Noise2(seed + 7 + e)(th[0] * 2.0, 0.5)) * (0.18 if e else 0.07)
        end_j[e] = jag
        V[e] += sign * np.r_[dxy, 0.0][None] * jag[:, None]
        wood[e] = 1.0
    A.add(V.reshape(-1, 3), F, 0, wood=wood.ravel(), moss=moss.ravel())
    for e, sign in ((0, -1), (n - 1, 1)):                           # recessed end caps of decayed wood
        ring = V[e]
        cen = P[e] + sign * np.r_[dxy, 0.0] * (end_j[e].mean() * 0.3 - 0.02)
        rings = [ring, cen + (ring - cen) * 0.55 - sign * np.r_[dxy, 0.0] * 0.015, cen + (ring - cen) * 0.04]
        Vc = np.concatenate(rings)
        A.add(Vc, fl.grid_faces(3, sides, True), 0, wood=1.0, moss=0.0)


def scatter_floor(coll, g, ground_h, trunks, logs_v, view, snow_k):
    """ffs round 1 (critic 30 Oct: "one smooth rolling olive-green surface like felt"): the floor in the camera's wedge
    as geometry: Scots pine needles lying in pairs (the pair = trees.json tell; length, colour, density [p]), twigs,
    cones (size and count a drawing choice, unsourced), dwarf-shrub clumps in patches (GROUND shrubs; 15-35 cm [p]) and
    pale lichen cushions (lichen_floor) [p]. Its own seed, so the stand's other draws do not move. Returns vertices."""
    f = g["floor"]
    rs = np.random.RandomState(7000 + view)
    A = fl.Acc()
    near_t = [(x, y, r) for x, y, r in trunks if -3 < y < 34 and abs(x) < 14]

    def wedge(y):
        return 0.3 * (y + 0.33) + 0.6

    def pts(y0, y1, dens, pad):
        n = int((y1 - y0) * 2 * wedge(y1) * dens)
        x = rs.uniform(-wedge(y1), wedge(y1), n)
        y = rs.uniform(y0, y1, n)
        m = np.abs(x) < wedge(y)
        for tx, ty, r in near_t:
            m &= (x - tx) ** 2 + (y - ty) ** 2 > (r * 1.15 + pad) ** 2
        for (ax, ay), (bx, by), r in logs_v:
            dx, dy = bx - ax, by - ay
            tt = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
            m &= (x - ax - tt * dx) ** 2 + (y - ay - tt * dy) ** 2 > (r * 0.85 + pad) ** 2
        return x[m], y[m]

    # needles: two ribbons per pair from one base, 3 points each, following the ground, lifted 3-15 mm (litter layers)
    for y0, y1, dens in f["needles"]:
        x, y = pts(y0, y1, dens / 2, 0.0)
        N = len(x)
        if not N:
            continue
        ang = rs.uniform(0, 2 * math.pi, N)
        ln = rs.uniform(*f["needle_len"], N)
        tid = rs.uniform(0, 1, N)
        lift = rs.uniform(0.003, 0.015, N)
        for spread in (-1, 1):
            a2 = ang + spread * rs.uniform(0.08, 0.3, N)
            d = np.c_[np.cos(a2), np.sin(a2)]
            P = np.stack([np.c_[x + d[:, 0] * ln * k, y + d[:, 1] * ln * k] for k in (0.0, 0.5, 1.0)], 1)
            Z = ground_h(P[..., 0], P[..., 1]) + lift[:, None] + np.c_[0 * ln, 0.004 + 0 * ln, 0.002 + 0 * ln] * rs.uniform(-1, 1.5, (N, 1))
            side = np.c_[-d[:, 1], d[:, 0], 0 * ln] * 0.0008
            C = np.concatenate([P, Z[..., None]], -1)
            V = np.stack([C[:, 0] - side, C[:, 0] + side, C[:, 1] - side, C[:, 1] + side, C[:, 2] - side * 0.4, C[:, 2] + side * 0.4], 1)
            Fb = np.array([[0, 1, 3, 2], [2, 3, 5, 4]])
            F = (Fb[None] + 6 * np.arange(N)[:, None, None]).reshape(-1, 4)
            A.add(V.reshape(-1, 3), F, 0, tid=np.repeat(tid, 6))
    # twigs
    x, y = pts(1.0, 14.0, f["twigs"], 0.05)
    for xi, yi in zip(x, y):
        a = rs.uniform(0, 2 * math.pi)
        L = rs.uniform(0.08, 0.4)
        u = np.linspace(0, 1, 4)
        px, py = xi + math.cos(a) * L * u + rs.normal(0, 0.01, 4), yi + math.sin(a) * L * u + rs.normal(0, 0.01, 4)
        rad = rs.uniform(0.002, 0.006) * np.linspace(1, 0.5, 4)
        V, F = fl.tube(np.c_[px, py, ground_h(px, py) + rad * 0.6], rad, 4)
        A.add(V, F, 1, tid=0.0)
    # cones: ovoid with scale ridges, lying on their side [p]
    x, y = pts(1.0, 10.0, f["cones"], 0.05)
    zc = np.linspace(0, 1, 8)
    for xi, yi in zip(x, y):
        Lc = rs.uniform(0.035, 0.055)
        V, F = fl.lathe(Lc * 0.42 * np.sin(np.pi * np.clip(zc, 0.04, 0.96)) ** 0.7, zc * Lc, 10,
                        warp=lambda X, Y, Z, th, r, z: (X * (1 + 0.15 * np.cos(5 * th + z * 200)), Y * (1 + 0.15 * np.cos(5 * th + z * 200)), Z))
        V = V[:, [2, 0, 1]]
        d = (math.cos(rs.uniform(0, 6.3)), math.sin(rs.uniform(0, 6.3)), 0.1)
        z0 = float(ground_h(np.array([xi]), np.array([yi]))[0])
        A.add(fl.xform(V, fl.frame((xi, yi, z0 + Lc * 0.3), d, rs.uniform(0, 6))), F, 3, tid=0.0)
    # dwarf-shrub clumps in patches (cover noise), finer near the camera
    Vl, Fl = fl.leaf_mesh(1.0, 0.55, segs=4, rings=3)
    for (y0, y1, dens), (nst, nlf) in zip(f["clumps"], ((7, 11), (5, 6))):
        x, y = pts(y0, y1, dens, 0.12)
        keep = NZ[6](x / 1.8, y / 1.8) + 0.25 * NZ[7](x / 0.5, y / 0.5) > f["cover"]
        for xi, yi in zip(x[keep], y[keep]):
            z0 = float(ground_h(np.array([xi]), np.array([yi]))[0])
            s = rs.uniform(0.15, 0.35)
            ctid = rs.uniform(0, 1)
            VS, FS, VL, FL, TL = [], [], [], [], []
            for _ in range(rs.randint(nst - 2, nst + 2)):
                a = rs.uniform(0, 2 * math.pi)
                lean = rs.uniform(0.15, 0.6)
                top = np.array([xi + math.cos(a) * s * lean, yi + math.sin(a) * s * lean, z0 + s * rs.uniform(0.6, 1.0)])
                base = np.array([xi + rs.normal(0, 0.03), yi + rs.normal(0, 0.03), z0 - 0.02])
                mid = (base + top) / 2 + rs.normal(0, 0.02, 3)
                V, F = fl.tube([base, mid, top], [0.0025, 0.0018, 0.001], 4)
                VS.append(V)
                FS.append(F + sum(len(v) for v in VS[:-1]))
                for _l in range(nlf):
                    tt = rs.uniform(0.3, 1.0)
                    q = base + (top - base) * tt
                    L = rs.uniform(0.012, 0.022)
                    M = fl.frame(q, (rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-0.1, 0.6)), rs.uniform(-0.5, 0.5))
                    VL.append(fl.xform(Vl * L, M))
                    FL.append(Fl + len(Vl) * (len(VL) - 1))
                    TL.append(np.clip(ctid + rs.normal(0, 0.12), 0, 1))
            A.add(np.concatenate(VS), np.concatenate(FS), 1, tid=0.0)
            A.add(np.concatenate(VL), np.concatenate(FL), 2, tid=np.repeat(TL, len(Vl)))
    # lichen cushions (Cladonia-like pale clumps) [p]
    if g.get("lichen_floor"):
        x, y = pts(1.0, 12.0, 1.2 * g["lichen_floor"], 0.1)
        x, y = x[NZ[6](x / 1.8, y / 1.8) < f["cover"] + 0.3], y[NZ[6](x / 1.8, y / 1.8) < f["cover"] + 0.3]
        for xi, yi in zip(x, y):
            for _ in range(rs.randint(5, 12)):
                q = np.array([xi + rs.normal(0, 0.06), yi + rs.normal(0, 0.06), 0.0])
                q[2] = float(ground_h(q[:1], q[1:2])[0])
                rr = rs.uniform(0.015, 0.04)
                V, F = fl.ellipsoid(8, 5)
                V = V * [rr, rr, rr * 0.55] * (1 + 0.25 * fl.Noise2(int(rs.randint(1000000)))(V[:, 0] * 4, V[:, 1] * 4 + V[:, 2] * 3))[:, None]
                A.add(V + q, F, 4, tid=0.0)
    nl, nn = f["leaf"], f["needle_hex"]
    mats = [fl.tint_mat("needles", nn[0], nn[1], rough=0.75, snow=snow_k),
            fl.plain_mat("twig_floor", ("#5A4A3A", "#3E3329"), rough=0.85, snow=snow_k),
            fl.tint_mat("shrub_leaf", nl[0], nl[1], rough=0.6, snow=snow_k, sss=0.05),
            fl.plain_mat("cone", ("#7A5638", "#5B3F28"), rough=0.8, scale=60.0, snow=snow_k),
            fl.plain_mat("lichen", ("#B5B89E", "#9DA287"), rough=0.9, scale=30.0, snow=snow_k)]
    A.build("floor_scatter", coll, mats)
    return A.n


def _plant(A, p, x, y, z0, rng, g):
    """A fern clump (fronds of leaf pinnae), a low shrub (bilberry / heather: twigs + small leaves), grass blades or a
    sapling, at the game prop's size [p]. Material slot 2 = understory foliage, 0 = woody."""
    s = p["size"]
    kind = p["kind"]
    if kind == "fern" or (kind == "shrub" and g.get("shrubs") == "fern"):
        for f in range(rng.randint(6, 10)):
            a = rng.uniform(0, 2 * math.pi)
            L = s * rng.uniform(0.8, 1.2)
            for k in range(14):
                t = (k + 1) / 15
                q = [x + math.cos(a) * L * t * 0.8, y + math.sin(a) * L * t * 0.8, z0 + L * (0.7 * t - 0.6 * t * t)]
                for side in (-1, 1):
                    V, F = fl.leaf_mesh(L * 0.16 * (1 - t * 0.7), 0.35, segs=6, rings=4)
                    M = fl.frame(q, (math.cos(a + side * 1.3), math.sin(a + side * 1.3), -0.2))
                    A.add(fl.xform(V, M), F, 2)
    elif kind == "shrub" or kind == "sapling":
        for b in range(rng.randint(5, 9) if kind == "shrub" else 1):
            a = rng.uniform(0, 2 * math.pi)
            top = [x + math.cos(a) * s * 0.3, y + math.sin(a) * s * 0.3, z0 + s * rng.uniform(0.6, 1.0)]
            V, F = fl.tube([[x, y, z0 - 0.02], [(x + top[0]) / 2, (y + top[1]) / 2, (z0 + top[2]) / 2], top], [0.008, 0.005, 0.002], 4)
            A.add(V, F, 0, tid=0.3, hz=0.5, zm=0.0)
            for l_ in range(10 if kind == "shrub" else 30):
                t = rng.uniform(0.3, 1.0)
                q = [x + (top[0] - x) * t + rng.uniform(-0.05, 0.05) * s, y + (top[1] - y) * t + rng.uniform(-0.05, 0.05) * s,
                     z0 + (top[2] - z0) * t]
                V, F = fl.leaf_mesh(s * 0.06, 0.6, segs=6, rings=4)
                A.add(fl.xform(V, fl.frame(q, (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 0.5)))), F, 2)
    else:
        for b in range(24):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(0, 0.08)
            h = s * rng.uniform(0.6, 1.1)
            base = [x + r * math.cos(a), y + r * math.sin(a), z0 - 0.01]
            tip = [base[0] + math.cos(a) * h * 0.3, base[1] + math.sin(a) * h * 0.3, base[2] + h]
            V, F = fl.tube([base, [(base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2, base[2] + h * 0.55], tip], [0.003, 0.002, 0.0005], 3)
            A.add(V, F, 2)
