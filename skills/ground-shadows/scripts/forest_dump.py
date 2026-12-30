#!/usr/bin/env python3
"""forest_dump.py - ground-shadows skill, step "List" (read-only on the forest file).

Turns a shipped forest file (<forest>_patch.usdz) into a small folder the other
scripts read with plain numpy:

    <out>/geo.npz    every mesh: corners in the file's own frame (x east, y up, z south),
                     faces, and both sets of picture coordinates (st = colour, st1 = light)
    <out>/meta.json  the file's sha256, each mesh's colour and light picture and how they wrap,
                     the camera places (turned into the file's frame), the light gain
    <out>/tex/       the floor's colour and light pictures, copied out byte for byte

Use:
    python3 forest_dump.py <forest folder or .usdz> <out folder>

It needs the USD library, which lives in Blender's own Python. Started with any other
Python it starts itself again under Blender's Python. No Blender window is opened.
It never writes next to the forest file. Run it niced, one thread (the caller does this).

Also holds the helpers the other scripts share (the memory guard, pieces, even points on triangles, bearings).
"""
import ctypes, glob, hashlib, json, os, resource, subprocess, sys, threading, time, zipfile
import numpy as np

BLENDER_PY = "/Applications/Blender.app/Contents/Resources/*/python/bin/python3*"
FLOOR_PREFIX = "ground_"          # floor meshes
WOOD_MESH = "logs"                # fallen logs, stumps, lids and chips, one mesh
LARGE_M = 0.40                    # [p] a wood piece this long or longer is listed; shorter ones are chips


# --------------------------------------------------------------------------- dump (Blender's Python)
def find_usdz(path):
    if os.path.isdir(path):
        hits = sorted(glob.glob(os.path.join(path, "*_patch.usdz")))
        if len(hits) != 1:
            sys.exit("forest_dump: expected one *_patch.usdz in %s, found %d" % (path, len(hits)))
        return hits[0]
    return path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def dump(src, out):
    try:
        from pxr import Usd, UsdGeom, UsdShade
    except ImportError:
        py = sorted(glob.glob(BLENDER_PY))
        if not py:
            sys.exit("forest_dump: no USD library and no Blender Python at " + BLENDER_PY)
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")
        sys.exit(subprocess.call(["nice", "-n", "15", py[-1], os.path.abspath(__file__), src, out], env=env))
    usdz = find_usdz(src)
    os.makedirs(os.path.join(out, "tex"), exist_ok=True)
    stage = Usd.Stage.Open(usdz)
    arrays, meshes = {}, {}
    for prim in stage.Traverse():
        if not prim.IsA(UsdGeom.Mesh):
            continue
        name = prim.GetPath().GetParentPath().name
        if name in meshes:
            name = prim.GetName()
        m = UsdGeom.Mesh(prim)
        xf = np.array(UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default()))
        P = np.array(m.GetPointsAttr().Get(), np.float64)
        P = (np.c_[P, np.ones(len(P))] @ xf)[:, :3]
        arrays[name + "|P"] = P.astype(np.float32)
        arrays[name + "|n"] = np.array(m.GetFaceVertexCountsAttr().Get(), np.int32)
        arrays[name + "|i"] = np.array(m.GetFaceVertexIndicesAttr().Get(), np.int32)
        info = dict(faces=int(len(arrays[name + "|n"])), corners=int(len(P)))
        for uv in ("st", "st1"):
            pv = UsdGeom.PrimvarsAPI(prim).GetPrimvar(uv)
            if not pv or pv.Get() is None:
                continue
            arrays[name + "|" + uv] = np.array(pv.Get(), np.float32)
            idx = pv.GetIndices()
            arrays[name + "|" + uv + "i"] = np.array(idx, np.int32) if idx else np.zeros(0, np.int32)
            info[uv + "_interpolation"] = pv.GetInterpolation()
        mat = UsdShade.MaterialBindingAPI(prim).ComputeBoundMaterial()[0]
        if mat:
            info["material"] = mat.GetPrim().GetName()
            for c in Usd.PrimRange(mat.GetPrim()):
                if not c.IsA(UsdShade.Shader):
                    continue
                sh = UsdShade.Shader(c)
                if sh.GetIdAttr().Get() != "UsdUVTexture":
                    continue
                f = sh.GetInput("file").Get()
                slot = {"colour": "colour", "lightmap": "light"}.get(c.GetName())
                if slot is None or f is None:
                    continue
                uvsrc = sh.GetInput("st").GetConnectedSources()[0][0].source.GetPrim()
                info[slot] = dict(file=f.path, wrap=sh.GetInput("wrapS").Get(),
                                  space=sh.GetInput("sourceColorSpace").Get(),
                                  uv=UsdShade.Shader(uvsrc).GetInput("varname").Get())
        meshes[name] = info
    np.savez(os.path.join(out, "geo.npz"), **arrays)
    # pictures of the floor and the wood, byte for byte
    want = set()
    for name, info in meshes.items():
        if name.startswith(FLOOR_PREFIX) or name == WOOD_MESH:
            for slot in ("colour", "light"):
                if slot in info:
                    want.add(info[slot]["file"])
    with zipfile.ZipFile(usdz) as z:
        for f in sorted(want):
            with open(os.path.join(out, "tex", os.path.basename(f)), "wb") as o:
                o.write(z.read(f))
    meta = dict(forest_file=os.path.abspath(usdz), bytes=os.path.getsize(usdz), sha256=sha256(usdz),
                frame="file frame: x east, y up, z south, metres", meshes=meshes)
    scene = sorted(glob.glob(os.path.join(os.path.dirname(usdz), "*_scene.json")))
    if scene:
        j = json.load(open(scene[0]))
        meta["stand"] = j.get("stand")
        # the scene note keeps z north; the file keeps z south
        meta["places"] = [dict(place=v["view"] + 1, x=v["x"], y=v["y"], z=-v["z"], yaw=v.get("yaw")) for v in j.get("viewpoints", [])]
        meta["lightmap_max"] = j.get("bake", {}).get("lightmap_max")
        meta["exposure_stops"] = j.get("bake", {}).get("exposure_stops")
        meta["triangles"] = j.get("patch", {}).get("triangles")
        meta["textures_mb"] = j.get("patch", {}).get("textures_mb")
    json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1)
    print("forest_dump: %s  sha256 %s  meshes %d  -> %s" % (os.path.basename(usdz), meta["sha256"][:12], len(meshes), out))


# --------------------------------------------------------------------------- memory guard
class Guard:
    """Stops the process itself when its memory goes over the limit. On 19 Dec a run of this tool held a point
    cloud of every large wood piece at once; on old growth that was many GB, the Mac swapped, and free disk
    fell 20 GB. Two things stop that now: contact_number.py streams one wood piece at a time, and this guard.
    It watches the resident size (RSS) and the footprint (which also counts memory the Mac has squeezed or
    swapped out, the part RSS misses)."""

    def __init__(self, limit_gb=2.0):
        self.limit = int(limit_gb * 1024 ** 3)
        self.peak_rss = self.peak_foot = 0
        try:
            self.lib = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
        except OSError:
            self.lib = None
        self.buf = (ctypes.c_uint64 * 64)()
        self.on = False

    def now(self):
        if self.lib is not None and self.lib.proc_pid_rusage(os.getpid(), 2, ctypes.byref(self.buf)) == 0:
            return int(self.buf[8]), int(self.buf[9])            # resident size, physical footprint (bytes)
        r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss   # fallback: the peak so far
        return int(r), int(r)

    def check(self):
        rss, foot = self.now()
        self.peak_rss, self.peak_foot = max(self.peak_rss, rss), max(self.peak_foot, foot)
        if max(rss, foot) > self.limit:
            sys.stdout.flush()
            os.write(2, ("\nMEMORY GUARD: stopped myself. RSS %.0f MB, footprint %.0f MB, limit %.0f MB. Nothing was written.\n"
                         % (rss / 2 ** 20, foot / 2 ** 20, self.limit / 2 ** 20)).encode())
            os._exit(3)

    def start(self):                                             # a sleeping watcher, so one huge step cannot slip past
        self.on = True

        def watch():
            while self.on:
                self.check()
                time.sleep(0.2)
        threading.Thread(target=watch, daemon=True).start()
        return self

    def report(self):
        self.check()
        return "peak memory: RSS %.0f MB, footprint %.0f MB (guard at %.0f MB)" % (self.peak_rss / 2 ** 20, self.peak_foot / 2 ** 20, self.limit / 2 ** 20)


GUARD = Guard()


# --------------------------------------------------------------------------- shared helpers (plain numpy)
class Mesh:
    """One dumped mesh as triangles. tri = corner numbers (T,3); uv / uv1 = per triangle corner (T,3,2)."""

    def __init__(self, geo, name):
        self.name = name
        self.P = geo[name + "|P"].astype(np.float64)
        n, idx = geo[name + "|n"], geo[name + "|i"]
        start = np.concatenate([[0], np.cumsum(n)[:-1]])
        fan = []                                     # faces with over 3 corners become a fan of triangles
        for k in range(1, int(n.max()) - 1):
            ok = n > k + 1
            fan.append(np.stack([start[ok], start[ok] + k, start[ok] + k + 1], 1))
        self.loop = np.concatenate(fan)              # (T,3) positions in the face-corner list
        self.tri = idx[self.loop]
        self.face_n, self.face_i = n, idx
        self.uv = self._uv(geo, "st")
        self.uv1 = self._uv(geo, "st1")

    def _uv(self, geo, key):
        k = self.name + "|" + key
        if k not in geo:
            return None
        val, ind = geo[k], geo[k + "i"]
        lp = self.loop
        if len(ind):                                 # indexed: one index a face corner
            return val[ind[lp]].astype(np.float64)
        if len(val) == len(self.face_i):             # one value a face corner
            return val[lp].astype(np.float64)
        return val[self.tri].astype(np.float64)      # one value a corner


def load_dump(folder):
    meta = json.load(open(os.path.join(folder, "meta.json")))
    geo = np.load(os.path.join(folder, "geo.npz"))
    return meta, geo


def join_pieces(n_points, face_n, face_i):
    """Join faces that share corners. Returns (piece number of each corner, number of pieces).
    Pieces are numbered by their lowest corner number, so the numbering is the same every run."""
    par = np.arange(n_points)

    def find(a):
        r = a
        while par[r] != r:
            r = par[r]
        while par[a] != r:
            par[a], a = r, par[a]
        return r
    o = 0
    fi = face_i.tolist()
    for c in face_n.tolist():
        r = find(fi[o])
        for k in range(1, c):
            q = find(fi[o + k])
            if q != r:
                if q < r:
                    q, r = r, q
                par[q] = r
        o += c
    root = np.array([find(i) for i in range(n_points)])
    ids, inv = np.unique(root, return_inverse=True)
    return inv, len(ids)


def lattice(n):
    """Barycentric weights of an even lattice with n steps a side: (K,3)."""
    i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1), indexing="ij")
    ok = i + j <= n
    i, j = i[ok], j[ok]
    return np.stack([n - i - j, i, j], 1) / float(n)


def tri_steps(A, B, C, step, cap=1024):
    edge = np.maximum.reduce([np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1), np.linalg.norm(A - C, axis=1)])
    return np.clip(np.ceil(edge / step).astype(int), 1, cap)


def chunks(A, B, C, step, budget=1_000_000):
    """Cut a list of triangles into runs whose sample points stay under `budget`, so no caller ever holds
    a whole forest's points in memory. Yields index arrays."""
    n = tri_steps(A, B, C, step)
    cost = np.cumsum((n + 1) * (n + 2) // 2)
    start, base = 0, 0
    while start < len(n):
        end = int(np.searchsorted(cost, base + budget, side="right"))
        end = max(end, start + 1)
        yield np.arange(start, end)
        base, start = cost[end - 1], end


def sample_tris(A, B, C, step, extra=()):
    """Even points on triangles (corners A,B,C: (T,3)) about `step` apart.
    Returns points (N,3), the triangle each came from, and each `extra` (per-corner (T,3,k)) at the points."""
    steps = tri_steps(A, B, C, step)
    pts, src, ext = [], [], [[] for _ in extra]
    for s in np.unique(steps):
        sel = np.where(steps == s)[0]
        W = lattice(int(s))                          # (K,3)
        p = W[None, :, 0, None] * A[sel, None] + W[None, :, 1, None] * B[sel, None] + W[None, :, 2, None] * C[sel, None]
        pts.append(p.reshape(-1, 3))
        src.append(np.repeat(sel, len(W)))
        for e, arr in zip(ext, extra):
            v = np.einsum("kc,tcd->tkd", W, arr[sel])
            e.append(v.reshape(-1, arr.shape[2]))
    cat = lambda L, w: np.concatenate(L) if L else np.zeros((0, w))
    return cat(pts, 3), (np.concatenate(src) if src else np.zeros(0, int)), [cat(e, a.shape[2]) for e, a in zip(ext, extra)]


def bearing_deg(place, x, z):
    """Compass-style bearing from a camera place to a point, in the file's frame, 0 = the place's first
    view direction is NOT assumed: 0 = north (-z), 90 = east (+x), 180 = south (+z)."""
    return float(np.degrees(np.arctan2(x - place["x"], -(z - place["z"]))) % 360.0)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    dump(sys.argv[1], sys.argv[2])
