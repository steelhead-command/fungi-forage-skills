"""fungi-forest-stand shared helpers (plain python 3, no numpy, no bpy): paths, the game's stand list, the photo library
and an exact port of the game's stand layout (App/Sources/HuntLayout.swift `HuntLayout.stand`, with labHash and
Mulberry32 from App/Sources/ClayKit.swift), so the Blender trees stand where the game's trees stand and finds hide.

Paths: APP = the repo checkout this skill lives in (app/ or a worktree), HUB = its parent (Mushroom-Game/), which holds
photo-library/ and night-run-mini/. FFS_HUB overrides HUB."""
import csv
import glob
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
HUB = os.environ.get("FFS_HUB") or os.path.dirname(APP)
PHOTOS = os.path.join(HUB, "photo-library")
GATE = os.environ.get("FFS_GATE") or os.path.join(HUB, "night-run-mini", "stand-gate")
STANDS = os.environ.get("FFS_STANDS") or os.path.join(APP, "Art", "forest", "stands")
FINDS3D = os.path.join(APP, "Art", "finds3d")
CONTENT = os.path.join(APP, "Content")
BLENDER_RENDER = os.path.expanduser("~/.claude/skills/blender-render/scripts")
BPY_PYTHON = "/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13"


def content(name):
    with open(os.path.join(CONTENT, name)) as f:
        return json.load(f)


def find_stand(stand):
    """(map dict, zone dict) for a stand id; `_snow` under silver_fir_heights means its snow version of silver_fir_slope."""
    for m in content("maps.json"):
        for z in m["zones"]:
            if z["id"] == stand:
                return m, z
    raise SystemExit("STOP no stand '%s' in Content/maps.json" % stand)


def stand_dir(stand, *more):
    d = os.path.join(STANDS, stand, *more)
    os.makedirs(d, exist_ok=True)
    return d


# ------------------------------------------------------------------ photo library
IMG = (".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff", ".webp")


def ledger_rows():
    """Every ledger row: photo-library/LEDGER.csv if it exists, plus the per-stand files in photo-library/_ledger/."""
    rows = []
    for p in [os.path.join(PHOTOS, "LEDGER.csv")] + sorted(glob.glob(os.path.join(PHOTOS, "_ledger", "*.csv"))):
        if os.path.exists(p):
            with open(p, newline="") as f:
                rows += list(csv.DictReader(f))
    return {r["file"]: r for r in rows if r.get("file")}


def stand_photos(map_id, stand, snow=False):
    """The stand's photos, ranked: Luke's own first, then texture-licensed, then look-only. Each: path, rel, kind, use,
    licence, luke. A photo with no ledger row is look-only (never a texture) and flagged."""
    led = ledger_rows()
    folder = os.path.join(PHOTOS, map_id, "_snow" if snow else stand)
    out = []
    for p in sorted(glob.glob(os.path.join(folder, "*"))):
        if not p.lower().endswith(IMG):
            continue
        rel = os.path.relpath(p, PHOTOS)
        r = led.get(rel, {})
        lic = r.get("licence", "")
        luke = r.get("author", "").strip().lower() == "luke" or lic.lower() == "own" or "_luke" in os.path.basename(p).lower()
        use = r.get("use", "look-only") or "look-only"
        if lic.upper().startswith(("CC BY-NC", "CC BY-ND")) or "-NC" in lic.upper() or "-ND" in lic.upper():
            continue                                      # non-commercial / no-derivatives: left out (PLAN 6a)
        kind = r.get("kind") or os.path.splitext(os.path.basename(p))[0].rstrip("0123456789_")
        out.append(dict(path=p, rel=rel, kind=kind, use=use, licence=lic or "UNLOGGED", luke=luke,
                        source=r.get("source_url", ""), author=r.get("author", "")))
    out.sort(key=lambda d: (not d["luke"], d["use"] != "texture", d["rel"]))
    return out


# ------------------------------------------------------------------ the game's seeded numbers (ClayKit.swift, exact)
M32 = 0xFFFFFFFF


def lab_hash(s):
    """The lab's FNV-1a over UTF-16 code units."""
    h = 2166136261
    data = s.encode("utf-16-le")
    for i in range(0, len(data), 2):
        h ^= data[i] | (data[i + 1] << 8)
        h = (h * 16777619) & M32
    return h


class Mulberry32:
    def __init__(self, seed):
        self.a = seed & M32

    def next(self):
        self.a = (self.a + 0x6D2B79F5) & M32
        a = self.a
        t = ((a ^ (a >> 15)) * (1 | a)) & M32
        t = ((t + (((t ^ (t >> 7)) * (61 | t)) & M32)) & M32) ^ t
        return (t ^ (t >> 14)) & M32

    def __call__(self):
        return self.next() / 4294967296.0


TREEKIT_IDS = ["douglas_fir", "western_hemlock", "western_red_cedar", "red_alder", "bigleaf_maple", "norway_spruce",
               "scots_pine", "silver_birch", "beech", "pacific_silver_fir", "noble_fir"]


def seg_dist(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    L2 = max(1e-9, dx * dx + dz * dz)
    t = min(1.0, max(0.0, ((px - ax) * dx + (pz - az) * dz) / L2))
    return math.hypot(px - (ax + dx * t), pz - (az + dz * t))


def hunt_stand(zone):
    """Port of HuntLayout.stand(zone): viewpoints, logs, stumps, trees and props, in game metres (x east, z north).
    Every R() call is in the Swift order; keep it so when the Swift changes (smoke.zsh prints the first numbers)."""
    R = Mulberry32(lab_hash("hunt/%s" % zone["id"]))

    def rnd(a, b):
        return a + (b - a) * R()

    def polar(r0, r1):
        a = R() * 2 * math.pi
        r = math.sqrt(r0 * r0 + (r1 * r1 - r0 * r0) * R())
        return math.sin(a) * r, math.cos(a) * r

    ground = zone["ground"]
    st = dict(zone=zone["id"], ground=ground, trees=[], logs=[], props=[], viewpoints=[])
    uid = [1]
    open_ = ground in ("grass", "chips")
    hosts = [t for t in zone.get("trees", []) if t in TREEKIT_IDS]
    kinds = hosts or ["silver_birch"]

    def pick_kind():
        w = [([1.0, 0.7, 0.5][i] if i < 3 else 0.4) for i in range(len(kinds))]
        u = R() * sum(w)
        for i, k in enumerate(kinds):
            u -= w[i]
            if u <= 0:
                return k
        return kinds[0]

    def clear(x, z, tree, log, vp, stump):
        return (all(math.hypot(x - t["x"], z - t["z"]) >= tree + t["r"] for t in st["trees"])
                and all(seg_dist(x, z, l["ax"], l["az"], l["bx"], l["bz"]) >= log + l["r"] for l in st["logs"])
                and all(math.hypot(x - v["x"], z - v["z"]) >= vp for v in st["viewpoints"])
                and all(math.hypot(x - p["x"], z - p["z"]) >= stump + 0.35 for p in st["props"] if p["kind"] == "stump"))

    # Viewpoints: one per spot, on a ring round the middle, the first on the south side you arrive on.
    n = max(1, zone.get("spots", 1))
    a0 = (R() - 0.5) * 0.5
    for i in range(n):
        a = math.pi - i * 2 * math.pi / n + a0 + (R() - 0.5) * 0.3
        r = rnd(3.6, 4.5)
        x, z = math.sin(a) * r, math.cos(a) * r
        yaw = math.atan2(-x, -z)
        seat = ["stone", "stump", "log"][int(R() * 3) % 3]
        st["viewpoints"].append(dict(index=i, x=x, z=z, yaw=yaw, seat=seat))
    # Logs, never across a viewpoint.
    n_logs = 1 if open_ else 1 + int(R() * 2.6)
    tries = 0
    while len(st["logs"]) < n_logs and tries < 80:
        tries += 1
        cx, cz = polar(1.4, 7.2)
        ang = R() * math.pi
        ln = rnd(2.6, 4.4)
        r = rnd(0.26, 0.34)
        variant = 3 if ground in ("birch", "alder") else 1 + int(R() * 2)
        log = dict(id=uid[0], ax=cx - math.cos(ang) * ln / 2, az=cz - math.sin(ang) * ln / 2, bx=cx + math.cos(ang) * ln / 2,
                   bz=cz + math.sin(ang) * ln / 2, r=r, variant=variant)
        if any(seg_dist(v["x"], v["z"], log["ax"], log["az"], log["bx"], log["bz"]) < 1.3 for v in st["viewpoints"]) or \
                any(seg_dist(cx, cz, l["ax"], l["az"], l["bx"], l["bz"]) < 1.8 for l in st["logs"]):
            continue
        st["logs"].append(log)
        uid[0] += 1
    # Stumps.
    for _ in range(1 if open_ else 2):
        for _ in range(40):
            x, z = polar(1.5, 8.5)
            if not clear(x, z, tree=1.2, log=0.7, vp=1.2, stump=1.0):
                continue
            variant = 1 + int(R() * 2)
            st["props"].append(dict(id=uid[0], kind="stump", variant=variant, x=x, z=z, size=rnd(0.32, 0.5), bump=False))
            uid[0] += 1
            break

    # Trees: the zone's hosts inside the stand, then a ring as the stand's wall.
    def add_tree(kind, r0, r1, gap, ring):
        for _ in range(60):
            x, z = polar(r0, r1)
            tr = rnd(0.12, 0.17) if kind == "silver_birch" else rnd(0.18, 0.28)
            ok = clear(x, z, tree=gap * 0.7, log=0, vp=0, stump=0) if ring else clear(x, z, tree=gap, log=0.6, vp=1.5, stump=0.9)
            if not ok:
                continue
            variant = 1 + int(R() * 3) % 3
            h = rnd(4.5, 7) if ring else rnd(3.6, 5.6)
            st["trees"].append(dict(id=uid[0], kind=kind, variant=variant, x=x, z=z, r=tr, h=h, ring=ring))
            uid[0] += 1
            return

    for _ in range(4 if open_ else 11 + int(R() * 3)):
        add_tree(pick_kind(), 2.2, 10.5, 2.3, False)
    for _ in range(6 if open_ else 13):
        add_tree(pick_kind(), 11.5, 16, 2.4, True)

    def add_prop(kind, r0, r1, size, variants):
        for _ in range(40):
            x, z = polar(r0, r1)
            if not clear(x, z, tree=0.5, log=0.35, vp=0.9, stump=0.5):
                continue
            variant = 1 + int(R() * variants) % variants
            st["props"].append(dict(id=uid[0], kind=kind, variant=variant, x=x, z=z, size=size * rnd(0.85, 1.2), bump=False))
            uid[0] += 1
            return

    ferny = not open_ and ground != "pine"
    if ferny:
        for _ in range(4 + int(R() * 4)):
            add_prop("fern", 1, 10, 0.6, 3)
    for _ in range(14 if open_ else 5):
        add_prop("grass", 0.8, 10, 0.3, 3)
    if not open_:
        for _ in range(2):
            add_prop("shrub", 1.5, 10, 0.5, 2)
    for _ in range(2):
        add_prop("sapling", 2, 10, 1.2, 2)
    for _ in range(6 if open_ else 16):
        add_prop("mound", 0.9, 11, 0.22, 3)
    for _ in range(3):
        add_prop("stone", 1.5, 9, 0.2, 3)
    for _ in range(3 + int(R() * 3)):
        add_prop("leafpile", 1.2, 9, 0.22, 2)
        if R() < 0.45 and st["props"] and st["props"][-1]["kind"] == "leafpile":
            st["props"][-1]["bump"] = True
    return st


# ------------------------------------------------------------------ the view frame (Art/forest/pano/pano.json "about")
def to_view(gx, gz, vp):
    """Game (x, z) -> the viewpoint's Blender frame: +y = its facing, +x = screen right, origin = the viewpoint pivot."""
    sy, cy = math.sin(vp["yaw"]), math.cos(vp["yaw"])
    dx, dz = gx - vp["x"], gz - vp["z"]
    return dx * cy - dz * sy, dx * sy + dz * cy


VIEW_POSE = dict(pitch_deg=24.0, d=5.4, L=4.6, cy=0.6)     # HuntCamera.viewpoint
PHONE_PX = (1179, 2556)                                    # the F1 plate size (Art/forest/pano/pano.json)
