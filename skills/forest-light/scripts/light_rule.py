#!/usr/bin/env python3
"""light_rule.py - forest-light skill: which pieces of a forest the game lights in colour, and which in grey.

Read-only on the forest file. It reads the forest file's pieces with their WHOLE paths and the pictures each is
wired to, lays the game's rule over them (light_rule.json = the three names and the per-forest switches of
Kit/Sources/Engine/FullColourLight.swift and FungiV5/Sources/ForageEdition.swift) and prints, for each piece:
colour or grey, which light picture, which rule line. Then the totals in the game's own words
("N floor slots, M light maps") to hold against the game's console line.

Use (plain python3, never `python3 -I`: see RUN below):
    python3 light_rule.py <forest file> [more forest files]
          [--floor-colour off]          new growth with the Floor colour switch off
          [--rule <light_rule.json>]    another rule table (the control test takes a line out of a scratch copy)
          [--console-log <game log>]    also read the game's own console lines out of a unit-test log
          [--check-code <game worktree>]  check that the code lines the rule was read from have not moved
          [--json <file>]               the same table as data
    python3 light_rule.py --selftest

Exit: 0 PASS, 1 FAIL, 2 NOTHING MEASURED or a wrong call, 3 the memory guard stopped it.

RUN. The USD library lives in Blender's own Python, so the part that opens the forest file starts itself again
under Blender's Python (the way ground-shadows' forest_dump.py does). No Blender window is opened. The picture
scripts need numpy and PIL: on this MacBook numpy is in Luke's own Python folder (~/Library/Python/3.14), which
`python3 -I` cannot see, so run them with plain `python3`.

This file also holds what the other forest-light scripts share: the memory guard, the nice step, the rule, the
picture reader and the made-up forest the self-tests use.
"""
import ctypes, glob, hashlib, io, json, os, re, resource, shutil, subprocess, sys, tempfile, threading, time, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
RULE_JSON = os.path.join(os.path.dirname(HERE), "light_rule.json")
BLENDER_PY = "/Applications/Blender.app/Contents/Resources/*/python/bin/python3*"
MAX_GB = 2.0                       # [p] every script stops itself above this


# --------------------------------------------------------------------------- memory guard, nice
class Guard:
    """Stops the script when its memory goes over the limit. A sleeping watcher, so one big step cannot slip past."""

    def __init__(self, limit_gb=MAX_GB):
        self.limit = int(limit_gb * 2 ** 30)
        self.peak = 0
        self.on = False
        try:
            self.lib = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True)
        except OSError:
            self.lib = None
        self.buf = (ctypes.c_uint64 * 64)()

    def now(self):
        if self.lib is not None and self.lib.proc_pid_rusage(os.getpid(), 2, ctypes.byref(self.buf)) == 0:
            return max(int(self.buf[8]), int(self.buf[9]))       # resident size, physical footprint (bytes)
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)

    def check(self):
        m = self.now()
        self.peak = max(self.peak, m)
        if m > self.limit:
            sys.stdout.flush()
            os.write(2, ("\nMEMORY GUARD: stopped myself at %.0f MB (limit %.0f MB). Nothing was written.\n"
                         % (m / 2 ** 20, self.limit / 2 ** 20)).encode())
            os._exit(3)

    def start(self):
        self.on = True

        def watch():
            while self.on:
                self.check()
                time.sleep(0.1)
        threading.Thread(target=watch, daemon=True).start()
        return self

    def report(self):
        self.check()
        return "peak memory %.0f MB (the guard stops it at %.0f MB)" % (self.peak / 2 ** 20, self.limit / 2 ** 20)


GUARD = Guard()


def settle(max_gb=None):
    """Every script calls this first: be nice, one thread, start the memory guard."""
    try:
        if os.nice(0) < 10:
            os.nice(10 - os.nice(0))
    except OSError:
        pass
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        os.environ.setdefault(k, "1")
    if max_gb:
        GUARD.limit = int(float(max_gb) * 2 ** 30)
    return GUARD.start()


def take(argv, flag, default=None):
    """Value of `--flag value` taken out of argv."""
    if flag in argv:
        i = argv.index(flag)
        if i + 1 >= len(argv):
            sys.exit("%s needs a value" % flag)
        v = argv[i + 1]
        del argv[i:i + 2]
        return v
    return default


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def stem(name):
    return os.path.splitext(os.path.basename(name))[0]


def find_usdz(path):
    if os.path.isdir(path):
        hits = sorted(glob.glob(os.path.join(path, "*_patch.usdz")))
        if len(hits) != 1:
            sys.exit("expected one *_patch.usdz in %s, found %d" % (path, len(hits)))
        return hits[0]
    if not os.path.isfile(path):
        sys.exit("MISSING: no forest file at %s" % path)
    return path


def forest_id(usdz):
    m = re.search(r"oregon_(D\dS\d)_patch", os.path.basename(usdz))
    return m.group(1) if m else None


# --------------------------------------------------------------------------- the USD part (Blender's own Python)
def _blender_python():
    py = sorted(glob.glob(BLENDER_PY))
    return py[-1] if py else None


def _child(args):
    py = _blender_python()
    if not py:
        sys.exit("no USD library here and no Blender Python at " + BLENDER_PY)
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1")
    r = subprocess.run(["nice", "-n", "10", py, os.path.abspath(__file__)] + args, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("the USD step failed (%d): %s" % (r.returncode, (r.stderr or r.stdout)[-600:]))
    return r.stdout


def _usd_dump(usdz):
    """Runs under Blender's Python. Prints every mesh with its whole path and the pictures its look is wired to."""
    from pxr import Usd, UsdGeom, UsdShade
    stage = Usd.Stage.Open(usdz)
    out = []

    def wires(mat):
        got = {}
        surf = mat.ComputeSurfaceSource()[0] if mat else None
        if not surf:
            return got
        for inp in surf.GetInputs():
            src = inp.GetConnectedSources()[0]
            if not src:
                continue
            sh = UsdShade.Shader(src[0].source.GetPrim())
            f = sh.GetInput("file").Get() if sh.GetInput("file") else None
            if f is not None:
                got[inp.GetBaseName()] = [f.path, str(src[0].sourceName)]
        return got

    for prim in stage.Traverse():
        if not prim.IsA(UsdGeom.Mesh):
            continue
        looks = []
        subs = [c for c in prim.GetChildren() if c.IsA(UsdGeom.Subset)]
        binds = [prim] + subs
        bound = [c for c in subs if UsdShade.MaterialBindingAPI(c).GetDirectBinding().GetMaterial()]
        if bound:
            # A mesh's own look draws only the faces that no look-bound part takes. Where the parts take every face the
            # game makes one slot a part and none for the mesh itself: old growth's logs since W1134 are one mesh in four
            # parts, and the game's console line counts 4 slots there, not 5 (B/sheets/W1135/checks/console_after.log).
            faces = len(UsdGeom.Mesh(prim).GetFaceVertexCountsAttr().Get() or [])
            taken = set()
            for c in bound:
                taken.update(UsdGeom.Subset(c).GetIndicesAttr().Get() or [])
            if faces and len(taken) >= faces:
                binds = subs
        for b in binds:
            mat = UsdShade.MaterialBindingAPI(b).ComputeBoundMaterial()[0]
            if not mat or (b is not prim and not UsdShade.MaterialBindingAPI(b).GetDirectBinding().GetMaterial()):
                continue
            w = wires(mat)
            looks.append(dict(material=mat.GetPrim().GetName(), colour=(w.get("diffuseColor") or [None])[0],
                              light=(w.get("occlusion") or [None])[0], light_channel=(w.get("occlusion") or [None, None])[1]))
        out.append(dict(path=str(prim.GetPath()), looks=looks))
    print("USD-DUMP-BEGIN")
    print(json.dumps(out))
    print("USD-DUMP-END")


def _usd_make(spec_file):
    """Runs under Blender's Python. Builds a made-up forest file for the self-tests (one triangle a piece, or one a part
    for a piece given `parts`: each part is a face set with its own look, as old growth's logs have since W1134;
    `spare_face` adds one face that no part takes)."""
    from pxr import Usd, UsdGeom, UsdShade, Sdf, UsdUtils, Vt
    spec = json.load(open(spec_file))
    folder = os.path.dirname(os.path.abspath(spec_file))
    usda = os.path.join(folder, spec["name"] + ".usda")
    stage = Usd.Stage.CreateNew(usda)
    stage.SetDefaultPrim(UsdGeom.Xform.Define(stage, "/root").GetPrim())
    for n, p in enumerate(spec["pieces"]):
        parts = p["path"].strip("/").split("/")
        for k in range(1, len(parts)):
            UsdGeom.Xform.Define(stage, "/" + "/".join(parts[:k]))
        mesh = UsdGeom.Mesh.Define(stage, "/" + "/".join(parts))
        parts_of = p.get("parts") or []
        faces = max(1, len(parts_of) + (1 if p.get("spare_face") else 0))
        mesh.CreatePointsAttr([(0, 0, 0), (1, 0, 0), (0, 0, 1)])
        mesh.CreateFaceVertexCountsAttr([3] * faces)
        mesh.CreateFaceVertexIndicesAttr([0, 1, 2] * faces)

        def look(mp, q):
            mat = UsdShade.Material.Define(stage, mp)
            surf = UsdShade.Shader.Define(stage, mp + "/surface")
            surf.CreateIdAttr("UsdPreviewSurface")
            for slot, inp, typ, chan in (("colour", "diffuseColor", Sdf.ValueTypeNames.Color3f, "rgb"),
                                         ("light", "occlusion", Sdf.ValueTypeNames.Float, "r")):
                if not q.get(slot):
                    continue
                tex = UsdShade.Shader.Define(stage, mp + "/" + ("lightmap" if slot == "light" else "colour"))
                tex.CreateIdAttr("UsdUVTexture")
                tex.CreateInput("file", Sdf.ValueTypeNames.Asset).Set(Sdf.AssetPath(q[slot]))
                tex.CreateOutput(chan, Sdf.ValueTypeNames.Float3 if chan == "rgb" else Sdf.ValueTypeNames.Float)
                surf.CreateInput(inp, typ).ConnectToSource(tex.ConnectableAPI(), chan)
            mat.CreateSurfaceOutput().ConnectToSource(surf.ConnectableAPI(), "surface")
            return mat

        UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(look("/root/phone_materials/m%d" % n, p))
        for k, q in enumerate(parts_of):
            sub = UsdGeom.Subset.CreateGeomSubset(mesh, "part%d" % k, UsdGeom.Tokens.face, Vt.IntArray([k]), UsdShade.Tokens.materialBind)
            UsdShade.MaterialBindingAPI.Apply(sub.GetPrim()).Bind(look("/root/phone_materials/m%d_part%d" % (n, k), q))
    stage.GetRootLayer().Save()
    out = os.path.join(folder, spec["name"] + ".usdz")
    if not UsdUtils.CreateNewUsdzPackage(Sdf.AssetPath(usda), out):
        sys.exit("could not pack the made-up forest")
    print("MADE " + out)


def read_forest(path):
    """A forest file as plain data: its id, sha256, the names packed in it, every mesh with its looks."""
    usdz = find_usdz(path)
    out = _child(["--usd-dump", usdz])
    m = re.search(r"USD-DUMP-BEGIN\n(.*)\nUSD-DUMP-END", out, re.S)
    if not m:
        sys.exit("the USD step printed nothing for " + usdz)
    with zipfile.ZipFile(usdz) as z:
        names = z.namelist()
    return dict(file=usdz, id=forest_id(usdz), sha256=sha256(usdz), bytes=os.path.getsize(usdz), names=names,
                meshes=json.loads(m.group(1)))


def make_forest(folder, name, pieces, pictures):
    """A made-up forest file for the self-tests. pieces: [(path, colour picture, light picture or None)], or with a
    fourth item dict(parts=[dict(colour=..., light=...), ...], spare_face=True) for a piece made of look-bound parts;
    pictures: {"0/name.png": PIL image}. Returns the path of <folder>/<name>.usdz."""
    os.makedirs(os.path.join(folder, "0"), exist_ok=True)
    for pname, im in pictures.items():
        im.save(os.path.join(folder, pname))
    spec = dict(name=name, pieces=[dict(path=p[0], colour=p[1], light=p[2], **(p[3] if len(p) > 3 else {})) for p in pieces])
    spec_file = os.path.join(folder, name + ".spec.json")
    json.dump(spec, open(spec_file, "w"))
    _child(["--usd-make", spec_file])
    return os.path.join(folder, name + ".usdz")


# --------------------------------------------------------------------------- the rule
def load_rule(path=None):
    path = path or RULE_JSON
    if not os.path.isfile(path):
        sys.exit("MISSING: no rule table at %s" % path)
    return json.load(open(path))


def switches(rule, fid, floor_colour="on"):
    """Which rule lines the game runs for this forest. Every line sits inside `if fullColourLight` (ForestWorld.swift 526, 562)."""
    spec = rule["forests"].get(fid)
    if spec is None:
        sys.exit("forest %s is not in light_rule.json (it knows %s). Give --forest <id> or add its row." % (fid, ", ".join(sorted(rule["forests"]))))
    full = spec["full_colour"] == "always" or (spec["full_colour"] == "floor colour switch" and floor_colour != "off")
    return dict(full_colour=full, card_light=full and bool(spec.get("card_light")), log_light=full and bool(spec.get("log_light")))


def light_by_name(piece_name, names):
    """FullColourLight.light(for:): ground_core_litter -> ground_core_litter_lm, ground_core_lm, ground_lm; the first the file holds."""
    parts = piece_name.split("_")
    while parts:
        want = "_".join(parts) + "_lm"
        for n in names:
            if stem(n) == want:
                return n
        parts.pop()
    return None


def classify(forest, rule, floor_colour="on", fid=None):
    """Lays the rule over the forest. Returns (rows, totals). One row a look slot of a mesh."""
    fid = fid or forest["id"]
    sw = switches(rule, fid, floor_colour)
    names = forest["names"]
    stems = {stem(n) for n in names}
    live = []
    for line in rule["lines"]:
        if not sw.get(line["needs"]) or not sw["full_colour"]:
            continue
        if line.get("needs_picture") and line["needs_picture"] not in stems:
            continue
        live.append(line)
    rows, maps = [], []
    for mesh in forest["meshes"]:
        parts = mesh["path"].strip("/").split("/")
        named, by = None, None
        for part in parts:                                   # from the root down: the first piece the rule names
            for line in live:
                if (line["kind"] == "prefix" and part.startswith(line["text"])) or (line["kind"] == "exact" and part == line["text"]):
                    named, by = part, line
                    break
            if named:
                break
        piece = parts[-2] if len(parts) > 1 else parts[-1]
        for look in mesh["looks"] or [dict(material=None, colour=None, light=None, light_channel=None)]:
            row = dict(path=mesh["path"], piece=piece, material=look["material"], colour_picture=look["colour"],
                       light_wired=look["light"], light_channel=look.get("light_channel"), named=named,
                       rule=by["id"] if by else None, rule_code=by["code"] if by else None, light_by_name=None, mismatch=False)
            if look["light"] is None:
                row["light"] = "none"                        # the look gives it white and no gain (ForestWorld.swift 361)
            elif named:
                found = light_by_name(named, names)
                row["light_by_name"] = found
                if found is None:
                    row["light"] = "grey"                    # named, but no picture by its name: the slot is left as it was
                    row["note"] = "named by the rule but no light picture is found by its name: it stays grey"
                else:
                    row["light"] = "colour"
                    row["mismatch"] = found != look["light"]
                    if found not in maps:
                        maps.append(found)
            else:
                row["light"] = "grey"
            rows.append(row)
    slots = sum(1 for r in rows if r["light"] == "colour")
    totals = dict(forest=fid, floor_colour=floor_colour, switches=sw, lines=[l["id"] for l in live], pieces=len(forest["meshes"]),
                  slots=slots, maps=len(maps), map_names=maps, grey=sum(1 for r in rows if r["light"] == "grey"),
                  none=sum(1 for r in rows if r["light"] == "none"), mismatches=sum(1 for r in rows if r["mismatch"]))
    return rows, totals


def picture_classes(rows):
    """For each light picture: who reads it. {zip name: dict(colour=[pieces], grey=[pieces], cls=...)}"""
    out = {}
    for r in rows:
        if r["light"] == "colour":
            # the game draws this piece with the picture found by NAME
            out.setdefault(r["light_by_name"], dict(colour=[], grey=[]))["colour"].append(r["piece"])
            if r["mismatch"]:
                out.setdefault(r["light_wired"], dict(colour=[], grey=[]))
        elif r["light"] == "grey":
            out.setdefault(r["light_wired"], dict(colour=[], grey=[]))["grey"].append(r["piece"])
    for name, d in out.items():
        d["cls"] = "both" if d["colour"] and d["grey"] else "colour-read" if d["colour"] else "grey-read" if d["grey"] else "not read"
    return out


def console_from_log(log, fid):
    """The game's own lines 'Kit full-colour light: N floor slots, M light maps' that belong to forest fid in a unit-test
    log: the ones between the line 'W1015 <other>' before and the line 'W1015 <fid>:'."""
    if not os.path.isfile(log):
        return None, "MISSING: no log at %s" % log
    got, cur = [], []
    for n, line in enumerate(open(log, errors="replace"), 1):
        m = re.search(r"Kit full-colour light: (\d+) floor slots, (\d+) light maps", line)
        if m:
            cur.append((n, int(m.group(1)), int(m.group(2))))
        m = re.match(r"W1015 (D\dS\d):", line)
        if m:
            if m.group(1) == fid:
                got += cur
            cur = []
    return got, None


def check_code(rule, worktree):
    """The code lines the rule was read from: still the same text on the same line? Returns (lines printed, measured, bad)."""
    out, bad, measured = [], 0, 0
    for c in rule.get("code_check", []):
        p = os.path.join(worktree, c["file"])
        if not os.path.isfile(p):
            out.append("  MISSING FILE  %s" % c["file"])
            bad += 1
            continue
        lines = open(p, errors="replace").read().split("\n")
        measured += 1
        if c["line"] <= len(lines) and c["text"] in lines[c["line"] - 1]:
            out.append("  same          %s line %d" % (c["file"], c["line"]))
            continue
        hits = [n for n, l in enumerate(lines, 1) if c["text"] in l]
        if hits:
            out.append("  LINE MOVED    %s: the text of line %d is now on line %s (update light_rule.json and the skill's pages): %s"
                       % (c["file"], c["line"], ", ".join(map(str, hits)), c["text"]))
        else:
            out.append("  RULE TEXT GONE  %s line %d no longer says: %s" % (c["file"], c["line"], c["text"]))
        bad += 1
    return out, measured, bad


def gain_beside(usdz):
    """Gain = lightmap_max x 2^exposure_stops, from the scene file beside the forest file (Spots.swift line 63)."""
    scene = usdz.replace("_patch.usdz", "_scene.json")
    if not os.path.isfile(scene):
        return None
    try:
        b = json.load(open(scene)).get("bake") or {}
        return dict(lightmap_max=b.get("lightmap_max", 1), exposure_stops=b.get("exposure_stops", 0),
                    gain=b.get("lightmap_max", 1) * 2 ** b.get("exposure_stops", 0))
    except Exception:
        return None


# --------------------------------------------------------------------------- pictures (numpy and PIL; the other scripts use these)
def need_numpy():
    try:
        import numpy                                             # noqa: F401
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        return numpy, Image
    except ImportError as e:
        sys.exit("this script needs numpy and PIL (%s). Run it with plain `python3`, not `python3 -I`: on this MacBook numpy "
                 "lives in ~/Library/Python/3.14, which -I hides. Nothing may be installed." % e)


def light_pictures(forest, rows):
    """Every light picture of a forest file: those a look is wired to, and any other picture whose name ends _lm."""
    names = []
    for r in rows:
        for n in (r["light_wired"], r["light_by_name"]):
            if n and n not in names:
                names.append(n)
    for n in forest["names"]:
        if stem(n).endswith("_lm") and n not in names and n.lower().endswith((".png", ".jpg", ".jpeg")):
            names.append(n)
    return sorted(names)


def open_rgb(usdz, name):
    """One picture out of a forest file as (height, width, 3) whole numbers 0 to 255. The caller holds one at a time."""
    np, Image = need_numpy()
    with zipfile.ZipFile(usdz) as z:
        data = z.read(name)
    im = Image.open(io.BytesIO(data))
    info = dict(format=im.format, mode=im.mode, size=im.size, file_bytes=len(data))
    if im.mode != "RGB":
        im = im.convert("RGB")
    a = np.asarray(im)
    del data, im
    GUARD.check()
    return a, info


def picture_header(usdz, name):
    """Size and kind of a picture without unpacking its dots."""
    np, Image = need_numpy()
    with zipfile.ZipFile(usdz) as z:
        with z.open(name) as f:
            im = Image.open(f)
            return dict(format=im.format, mode=im.mode, size=im.size, file_bytes=z.getinfo(name).file_size)


def picture_bytes(usdz, name):
    with zipfile.ZipFile(usdz) as z:
        return z.read(name)


def _quantiles(hist, n, qs):
    """Exact percentiles (straight line between neighbouring dots, as numpy does) from a count of every value."""
    np, _ = need_numpy()
    cum = np.cumsum(hist)
    out = []
    for q in qs:
        p = q / 100.0 * (n - 1)
        lo, hi = int(p), min(int(p) + 1, n - 1)
        xlo, xhi = int(np.searchsorted(cum, lo + 1)), int(np.searchsorted(cum, hi + 1))
        out.append(xlo + (xhi - xlo) * (p - lo))
    return out


def measure_dots(v, rule):
    """Numbers of a set of dots v = (n, 3) whole numbers 0..255. Exact: whole-number sums, brightness in 1/10000 levels,
    percentiles from a count of every value (no big copies). Returns None for 0 dots."""
    np, _ = need_numpy()
    n = int(len(v))
    if n == 0:
        return None
    b = rule["brightness"]
    wr, wg, wb = int(round(b["r"] * 10000)), int(round(b["g"] * 10000)), int(round(b["b"] * 10000))
    g = rule["green_rule"]
    gr, gb = int(round(g["g_over_r"] * 100)), int(round(g["g_over_b"] * 100))
    top = 255 * 10000 + 1
    h_bw = np.zeros(top, np.int64)
    h_drop = np.zeros(top, np.int64)
    sums = np.zeros(3, np.int64)
    bw_sum = drop_sum = green = 0
    step = 1 << 20
    for i in range(0, n, step):                                  # in pieces, so a 16-million-dot picture stays small
        c = v[i:i + step].astype(np.int32)
        w = c[:, 0] * wr + c[:, 1] * wg + c[:, 2] * wb          # brightness x 10000
        d = np.abs(c * 10000 - w[:, None]).max(axis=1)          # the colour a grey read drops, x 10000
        h_bw += np.bincount(w, minlength=top)
        h_drop += np.bincount(d, minlength=top)
        sums += c.sum(axis=0, dtype=np.int64)
        bw_sum += int(w.sum(dtype=np.int64))
        drop_sum += int(d.sum(dtype=np.int64))
        green += int(((c[:, 1] * 100 > c[:, 0] * gr) & (c[:, 1] * 100 > c[:, 2] * gb)).sum())
        del c, w, d
    mean = [float(x) / n for x in sums]
    q = [x / 10000.0 for x in _quantiles(h_bw, n, [5, 25, 50, 75, 95])]
    out = dict(n=n, mean=mean, strength=(max(mean) - min(mean)) / max(mean) if max(mean) > 0 else 0.0,
               bw=q, steps=q[3] - q[1], whole_levels=int(round(q[3])) - int(round(q[1])) + 1, bw_mean=bw_sum / n / 10000.0,
               drop_mean=drop_sum / n / 10000.0, drop_p95=_quantiles(h_drop, n, [95])[0] / 10000.0, green=100.0 * green / n)
    del h_bw, h_drop
    GUARD.check()
    return out


# --------------------------------------------------------------------------- the report
def report(path, rule, floor_colour, console_log=None, fid=None, quiet=False):
    forest = read_forest(path)
    fid = fid or forest["id"]
    if fid is None:
        sys.exit("cannot tell which forest %s is (its name is not oregon_<id>_patch.usdz). Give --forest <id>." % path)
    rows, t = classify(forest, rule, floor_colour, fid)
    spec = rule["forests"][fid]

    def say(s=""):
        print(s)

    say("== %s (%s), %s, sha256 %s, %d bytes" % (fid, spec["name"], os.path.basename(forest["file"]), forest["sha256"][:12], forest["bytes"]))
    say("   loader: %s. Floor colour %s. Rule lines the game runs here: %s." % (spec["loader"], floor_colour, ", ".join(t["lines"]) or "none"))
    g = gain_beside(forest["file"])
    if g:
        say("   gain = lightmap_max x 2^exposure_stops = %.6g x 2^%.2f = %.2f (the scene file beside the forest file). Screen = colour x light^2.2 x gain, then fog." % (g["lightmap_max"], g["exposure_stops"], g["gain"]))
    order = dict(colour=0, grey=1, none=2)
    for r in sorted(rows, key=lambda r: (order[r["light"]], r["piece"])):
        if r["light"] == "colour":
            say("   COLOUR  %-34s light %-28s rule %s (%s)%s" % (r["piece"], stem(r["light_by_name"]) + os.path.splitext(r["light_by_name"])[1], r["rule"], r["rule_code"].replace("Kit/Sources/Engine/", ""),
                                                                 "   WIRED TO ANOTHER PICTURE: %s" % r["light_wired"] if r["mismatch"] else ""))
        elif r["light"] == "grey":
            say("   grey    %-34s light %-28s one channel%s" % (r["piece"], os.path.basename(r["light_wired"]), "   (" + r["note"] + ")" if r.get("note") else ""))
        else:
            say("   no light picture  %s (drawn white, no gain)" % r["piece"])
    cls = picture_classes(rows)
    say("   light pictures: " + "; ".join("%s = %s (%d colour, %d grey pieces)" % (os.path.basename(n), d["cls"], len(d["colour"]), len(d["grey"])) for n, d in sorted(cls.items())))
    say("   in the game's own words: Kit full-colour light: %d floor slots, %d light maps" % (t["slots"], t["maps"]))
    verdicts = []
    measured = len(rows)
    if measured == 0:
        say("   CHECK pieces: 0 pieces measured -> NOTHING MEASURED")
        verdicts.append("NOTHING")
    else:
        ok = t["mismatches"] == 0
        say("   CHECK names: %d pieces measured, %d colour-lit; %d of them wired to another picture than the one the game finds by name -> %s"
            % (measured, t["slots"], t["mismatches"], "PASS" if ok else "FAIL"))
        verdicts.append("PASS" if ok else "FAIL")
        want = spec.get("console")
        if floor_colour == "off" and spec["full_colour"] == "floor colour switch":
            ok = t["slots"] == 0
            say("   CHECK console: Floor colour off, so the game runs no colour light here and prints no line; computed %d colour-lit of %d pieces measured -> %s" % (t["slots"], measured, "PASS" if ok else "FAIL"))
            verdicts.append("PASS" if ok else "FAIL")
        elif want:
            ok = (t["slots"], t["maps"]) == (want["slots"], want["maps"])
            say("   CHECK console: computed %d floor slots, %d light maps from %d pieces measured; the game printed %d / %d (%s) -> %s"
                % (t["slots"], t["maps"], measured, want["slots"], want["maps"], want["seen"], "PASS" if ok else "FAIL"))
            verdicts.append("PASS" if ok else "FAIL")
        if console_log and not (floor_colour == "off" and spec["full_colour"] == "floor colour switch"):
            got, err = console_from_log(console_log, fid)
            if err or not got:
                say("   CHECK game log: %s -> NOTHING MEASURED" % (err or "0 console lines found for %s in %s" % (fid, console_log)))
                verdicts.append("NOTHING")
            else:
                ok = all((s, m) == (t["slots"], t["maps"]) for _, s, m in got)
                say("   CHECK game log: %d console lines measured (%s) -> %s"
                    % (len(got), "; ".join("line %d: %d / %d" % x for x in got), "PASS" if ok else "FAIL"))
                verdicts.append("PASS" if ok else "FAIL")
    return dict(forest=fid, totals=t, rows=rows, classes=cls, verdicts=verdicts, file=forest["file"], sha256=forest["sha256"])


def overall(verdicts):
    if "FAIL" in verdicts:
        return "FAIL", 1
    if not verdicts or "NOTHING" in verdicts and "PASS" not in verdicts:
        return "NOTHING MEASURED", 2
    if "NOTHING" in verdicts:
        return "FAIL (a check measured nothing)", 1
    return "PASS", 0


# --------------------------------------------------------------------------- self-test
def selftest():
    rule = load_rule()
    names = ["0/ground_core_lm.png", "0/ground_lm.png", "0/cards_lm.png", "0/bark_lm.png", "0/logs_lm.png", "0/logs_col.jpg"]

    def mesh(path, light, colour="0/c.png"):
        return dict(path=path, looks=[dict(material="m", colour=colour, light=light, light_channel="r")])

    fern = dict(id="D1S1", names=names, meshes=[
        mesh("/root/ground_core_litter/ground_core_litter_001", "0/ground_core_lm.png"),
        mesh("/root/ground_far/ground_far_001", "0/ground_lm.png"),
        mesh("/root/cards_leaf/cards_leaf_001", "0/cards_lm.png"),
        mesh("/root/ground_far/stone/stone_001", "0/ground_lm.png"),          # under a floor piece: inherits
        mesh("/root/bark_PSME/bark_PSME_001", "0/bark_lm.png"),
        mesh("/root/logs/logs_001", "0/logs_lm.png"),
        mesh("/root/fir3d_crowns/fir3d_crowns_001", "0/bark_lm.png"),
        mesh("/root/bare/bare_001", None)])
    fails = []

    def expect(label, got, want):
        ok = got == want
        print("  %-78s %s (got %s, want %s)" % (label, "ok" if ok else "WRONG", got, want))
        if not ok:
            fails.append(label)

    rows, t = classify(fern, rule)
    expect("fern forest: 4 colour slots (2 floor, 1 cards, 1 inherited), 3 light maps", (t["slots"], t["maps"]), (4, 3))
    expect("fern forest: logs with a real colour picture stay grey; bark and crowns grey", t["grey"], 3)
    expect("fern forest: a piece with no light picture is counted apart", t["none"], 1)
    expect("fern forest: no name mismatch", t["mismatches"], 0)
    cls = picture_classes(rows)
    expect("bark light is grey-read, cards light colour-read", (cls["0/bark_lm.png"]["cls"], cls["0/cards_lm.png"]["cls"]), ("grey-read", "colour-read"))
    newg = dict(id="D1S2", names=names + ["0/logs_tile.jpg"], meshes=fern["meshes"])
    rows, t = classify(newg, rule)
    expect("new growth: floor and logs colour (logs_tile is in the file), cards grey", (t["slots"], t["maps"]), (4, 3))
    expect("new growth: the cards piece is grey", [r["light"] for r in rows if r["piece"] == "cards_leaf"], ["grey"])
    rows, t = classify(newg, rule, "off")
    expect("new growth, Floor colour off: 0 colour", (t["slots"], t["maps"]), (0, 0))
    rows, t = classify(fern, rule, "off")
    expect("old growth ignores the Floor colour switch", t["slots"], 4)
    newg2 = dict(id="D1S2", names=names, meshes=fern["meshes"])
    rows, t = classify(newg2, rule)
    expect("new growth without logs_tile: logs stay grey", [r["light"] for r in rows if r["piece"] == "logs"], ["grey"])
    bad = dict(id="D1S1", names=names, meshes=[mesh("/root/cards_x/cards_x_001", "0/bark_lm.png")])
    rows, t = classify(bad, rule)
    expect("a cards_ piece wired to another light picture is caught", t["mismatches"], 1)
    expect("light by name falls back: ground_core_litter -> ground_core_lm", light_by_name("ground_core_litter", names), "0/ground_core_lm.png")
    expect("light by name falls back: ground_far -> ground_lm", light_by_name("ground_far", names), "0/ground_lm.png")
    cut = json.loads(json.dumps(rule))
    cut["lines"] = [l for l in cut["lines"] if l["id"] != "cards"]
    rows, t = classify(fern, cut)
    expect("control: with the cards line taken out the totals fall", (t["slots"], t["maps"]), (3, 2))
    expect("0 pieces is NOTHING MEASURED, not PASS", overall(["NOTHING"])[0], "NOTHING MEASURED")
    expect("no check at all is NOTHING MEASURED", overall([])[0], "NOTHING MEASURED")
    expect("a pass beside a check that measured nothing is not a pass", overall(["PASS", "NOTHING"])[1], 1)
    # the whole way through a made-up forest FILE (the USD part), if Blender's Python is here
    if _blender_python():
        try:
            from PIL import Image
        except ImportError:
            Image = None
        if Image is None:
            print("  made-up forest file: NOT MEASURED (no PIL in this Python)")
            fails.append("no PIL")
        else:
            tmp = tempfile.mkdtemp(prefix="forest-light-selftest-")
            try:
                pics = {"0/%s" % n: Image.new("RGB", (8, 8), (60, 60, 60)) for n in ("ground_core_lm.png", "cards_lm.png", "bark_lm.png", "logs_lm.png", "c.png")}
                f = make_forest(os.path.join(tmp, "a"), "oregon_D1S1_patch", [
                    ("root/ground_core_litter/ground_core_litter_001", "0/c.png", "0/ground_core_lm.png"),
                    ("root/cards_leaf/cards_leaf_001", "0/c.png", "0/cards_lm.png"),
                    ("root/bark_PSME/bark_PSME_001", "0/c.png", "0/bark_lm.png"),
                    ("root/logs/logs_001", "0/c.png", "0/logs_lm.png")], pics)
                forest = read_forest(f)
                rows, t = classify(forest, rule)
                expect("made-up forest file read through the USD library: 4 pieces", t["pieces"], 4)
                expect("made-up forest file: 2 colour slots, 2 light maps", (t["slots"], t["maps"]), (2, 2))
                expect("made-up forest file: the light is wired through channel r", {r["light_channel"] for r in rows}, {"r"})
                # W1135: old growth's sharper logs are ONE mesh in four look-bound parts; the game makes four colour
                # slots, not five (its console line: 14 slots, not 15). The mesh's own look draws only faces no part takes.
                pics2 = {"0/%s" % n: Image.new("RGB", (8, 8), (60, 60, 60)) for n in ("logs_lm.png", "logs_tile.png", "bark_lm.png", "c.png")}
                log_part = dict(colour="0/logs_tile.png", light="0/logs_lm.png")
                f2 = make_forest(os.path.join(tmp, "b"), "oregon_D1S2_patch", [
                    ("root/logs/logs_tw_001", "0/logs_tile.png", "0/logs_lm.png", dict(parts=[log_part, log_part])),
                    ("root/bark_PSME/bark_PSME_001", "0/c.png", "0/bark_lm.png", dict(parts=[dict(colour="0/c.png", light="0/bark_lm.png")], spare_face=True))], pics2)
                forest2 = read_forest(f2)
                looks = {m["path"].split("/")[-1]: len(m["looks"]) for m in forest2["meshes"]}
                expect("a mesh whose every face is in a look-bound part: one look a part, none for the mesh itself (W1135's logs)", looks.get("logs_tw_001"), 2)
                expect("a mesh with a face that no part takes keeps its own look as well", looks.get("bark_PSME_001"), 2)
                rows, t = classify(forest2, rule)
                expect("made-up logs in 2 parts where the file holds logs_tile: 2 colour slots, 1 light map, as the game counts", (t["slots"], t["maps"]), (2, 1))
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
    else:
        print("  made-up forest file: NOT MEASURED (no Blender Python at %s)" % BLENDER_PY)
        fails.append("no Blender Python")
    print("SELFTEST light_rule: %s" % ("PASS" if not fails else "FAIL: " + "; ".join(fails)))
    print(GUARD.report())
    return 0 if not fails else 1


def main(argv):
    if "--usd-dump" in argv:
        return _usd_dump(argv[argv.index("--usd-dump") + 1])
    if "--usd-make" in argv:
        return _usd_make(argv[argv.index("--usd-make") + 1])
    settle(take(argv, "--max-gb"))
    if "--selftest" in argv:
        sys.exit(selftest())
    rule_path = take(argv, "--rule")
    floor = take(argv, "--floor-colour", "on")
    log = take(argv, "--console-log")
    code = take(argv, "--check-code")
    out_json = take(argv, "--json")
    fid = take(argv, "--forest")
    if floor not in ("on", "off"):
        sys.exit("--floor-colour is on or off")
    files = [a for a in argv if not a.startswith("--")]
    if not files and not code:
        sys.exit(__doc__)
    rule = load_rule(rule_path)
    print("light_rule: rule table %s (game line %s)" % (rule_path or RULE_JSON, rule.get("game_line")))
    verdicts, data = [], []
    for f in files:
        d = report(f, rule, floor, log, fid)
        verdicts += d["verdicts"]
        data.append(d)
    if code:
        lines, measured, bad = check_code(rule, code)
        print("== the code the rule was read from, in %s" % code)
        print("\n".join(lines))
        if measured == 0:
            print("   CHECK code: 0 code lines measured -> NOTHING MEASURED")
            verdicts.append("NOTHING")
        else:
            print("   CHECK code: %d code lines measured, %d moved or gone -> %s" % (measured, bad, "PASS" if not bad else "FAIL"))
            verdicts.append("PASS" if not bad else "FAIL")
    if out_json:
        json.dump(data, open(out_json, "w"), indent=1)
    word, code_ = overall(verdicts)
    print("light_rule: %d forest files, %d checks -> %s" % (len(files), len(verdicts), word))
    print(GUARD.report())
    sys.exit(code_)


if __name__ == "__main__":
    main(sys.argv[1:])
