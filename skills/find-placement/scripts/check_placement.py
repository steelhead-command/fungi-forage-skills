#!/usr/bin/env python3
"""find-placement check (v0.1, W66 step 0): is every find and spot of a stand where its species really forms?

usage: check_placement.py <stand>_scene.json [--species <species file>] [--stills <dir>] [--out <dir>] [--legacy]

Reads the stand's scene json (scene.v3 forest), its spots file (same folder) and the board species file. Prints PASS / WARN /
FAIL lines and a verdict, writes <stand>_pinmap.png and <stand>_placement.json to --out (default: the scene's folder).
--legacy turns the V69 'open spot' failures into warnings (stands built before V69, D1S1-D1S3). Pure python + PIL.
Rules: V41 / V43 / V47 / V70 (species only where sourced), V69 (never in the open), C3 (<= 3 brackets a log), spots.v1."""
import hashlib, json, math, os, sys
from collections import Counter, defaultdict

KIND_SURFACES = {"ground": {"ground", "moss", "trunk_foot", "substrate_bed"},
                 "bracket": {"log_side", "stump_side", "trunk_foot"},
                 "cluster": {"log_top", "log_side", "stump_top", "stump_side", "trunk_foot"}}
WOOD = {"log_side", "log_top", "stump_top", "stump_side"}
COL = {"ground": (176, 132, 84), "moss": (92, 170, 70), "trunk_foot": (230, 90, 200), "log_side": (240, 150, 40),
       "log_top": (250, 210, 60), "stump_top": (90, 200, 230), "stump_side": (60, 120, 230), "substrate_bed": (200, 200, 200)}
FIND_MIN_CLEAR, FIND_MIN_PX = 0.25, 14.0     # stand_finds.py V69 "still findable" [p]


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        print(__doc__)
        return 2
    sp = os.path.abspath(sys.argv[1])
    D = os.path.dirname(sp)
    S = json.load(open(sp))
    here = os.path.dirname(os.path.abspath(__file__))
    mg = here
    while mg != "/" and not os.path.isdir(os.path.join(mg, "handoff")):
        mg = os.path.dirname(mg)
    spf = arg("--species") or os.path.join(mg, "handoff", "v5", "board", "species", "v5-species.json")
    if not os.path.exists(spf):
        spf = os.path.join(os.path.expanduser("~"), "YOUR-FOLDER/Mushroom-Game/handoff/v5/board/species/v5-species.json")
    raw = open(spf, "rb").read()
    SP = json.loads(raw)
    sha = hashlib.sha256(raw).hexdigest()
    out = arg("--out", D)
    os.makedirs(out, exist_ok=True)
    legacy = "--legacy" in sys.argv
    res = []

    def r(level, msg):
        res.append((level, msg))
        print("%s %s" % (level, msg))

    info = S.get("stand_info", {})
    stand = S.get("stand") or info.get("id") or os.path.basename(sp).split("_scene")[0]
    hab = info.get("habitat") or (S.get("species") or {}).get("habitat")
    if hab not in SP.get("habitats", []):
        r("FAIL", "habitat %r not in the species file habitats %s" % (hab, SP.get("habitats")))
        hab = None
    built = (S.get("species") or {}).get("sha256")
    if built and built != sha:
        r("WARN" if legacy else "FAIL", "species file changed since the stand was built (stand %s.., file now %s..): rebuild or re-run finds" % (built[:12], sha[:12]))
    elif built:
        r("PASS", "species file sha256 matches the stand (%s..)" % sha[:12])
    else:
        r("WARN", "stand json has no species sha256")
    SPEC = {s["id"]: s for s in SP["species"]}

    spfile = os.path.join(D, S.get("spots_file") or ("%s_spots.json" % S.get("forest", stand)))
    SPOTS = json.load(open(spfile))["spots"] if os.path.exists(spfile) else []
    if not SPOTS:
        r("FAIL", "no spots file at %s" % spfile)
    byid = {s["id"]: s for s in SPOTS}
    nviews = len(S.get("viewpoints", []))

    # ---- spots (spots.v1 + V69 + C3)
    if len(SPOTS) != 30:
        r("WARN", "%d spots (V29: 30 per stand)" % len(SPOTS))
    unseen = [s["id"] for s in SPOTS if not s.get("seen")]
    r("FAIL" if unseen else "PASS", "every spot seen from a viewpoint" + (": unseen %s" % unseen if unseen else ""))
    tight = [s["id"] for s in SPOTS if s.get("clearance", 1) < 0.05]
    r("FAIL" if tight else "PASS", "clearance >= 0.05 m" + (": %s" % tight if tight else ""))
    off = [s["id"] for s in SPOTS if s.get("surface_err") is not None and s["surface_err"] >= 0.02]
    r("FAIL" if off else "PASS", "surface_err < 2 cm" + (": %s" % off if off else ""))
    opens = [s["id"] for s in SPOTS if s.get("setting") == "open" and s.get("surface") != "trunk_foot"]
    r(("WARN" if legacy else "FAIL") if opens else "PASS",
      "V69 no spot in the open" + (": %d open spots %s%s" % (len(opens), [o.split("_")[-1] for o in opens],
                                                             " (legacy stand: the app must give them chance 0)" if legacy else "") if opens else ""))
    per_log = Counter(s.get("host") for s in SPOTS if s.get("bracket"))
    over = {h: n for h, n in per_log.items() if n > 3}
    r("FAIL" if over else "PASS", "C3 at most 3 bracket spots a log" + (": %s" % over if over else " (%s)" % dict(per_log)))
    flat = [s["id"] for s in SPOTS if s.get("bracket") and abs(s.get("ny", 0)) > 0.6]
    if flat:
        r("WARN", "bracket spots facing up or down, not on a log side: %s" % flat)

    # ---- finds (V41 / V43 / V47 / V70, kind -> substrate, V69 findable)
    finds = S.get("finds") or []
    placed = Counter()
    for f in finds:
        sid, nm = f.get("species"), os.path.basename(f.get("file", "?"))
        s = SPEC.get(sid)
        if s is None:
            r("FAIL", "%s: species %r not in the species file" % (nm, sid))
            continue
        g = s["habitats"].get(hab, {}).get("grows") if hab else None
        surf = f.get("surface") or byid.get(f.get("spot"), {}).get("surface")
        ok_src = g == "yes" or (g == "if_logs" and surf in WOOD)
        r("PASS" if ok_src else "FAIL", "%s: %s grows %r in %s%s" % (nm, sid, g, hab, "" if ok_src else " (V41: place only where a source says)"))
        kind = f.get("kind") or s.get("kind")
        allowed = KIND_SURFACES.get(s.get("kind"), set())
        r("PASS" if surf in allowed else "FAIL", "%s: %s (%s) on %s" % (nm, sid, s.get("kind"), surf))
        vis = f.get("visibility")
        r("FAIL" if vis == "open" else "PASS", "%s: visibility %s (V69)" % (nm, vis))
        vv = (f.get("visibility_check") or {}).get("views", [])
        fnd = any(v.get("clear", 0) >= FIND_MIN_CLEAR and v.get("px", 0) >= FIND_MIN_PX for v in vv)
        r("PASS" if fnd else "FAIL", "%s: findable from a viewpoint (>= %d %% clear, >= %d px)" % (nm, FIND_MIN_CLEAR * 100, FIND_MIN_PX))
        placed[sid] += 1
    if not finds:
        r("WARN", "no baked finds in this stand")

    # ---- per spot: which species may roll there (step 6)
    may = {}
    for s_ in SPOTS:
        L = []
        for sid, s in SPEC.items():
            g = s["habitats"].get(hab, {}).get("grows") if hab else None
            if g == "yes" and s_["surface"] in KIND_SURFACES.get(s["kind"], ()):
                L.append(sid)
            elif g == "if_logs" and s_["surface"] in WOOD and (s["kind"] != "bracket" or s_.get("bracket")):
                L.append(sid)
        if s_.get("setting") == "open" and s_.get("surface") != "trunk_foot":
            L = []
        may[s_["id"]] = L
    where = defaultdict(list)
    for k, L in may.items():
        for sid in L:
            where[sid].append(k.split("_")[-1])
    sourced = [sid for sid, s in SPEC.items() if hab and s["habitats"][hab]["grows"] in ("yes", "if_logs")]
    for sid in sourced:
        if not where.get(sid):
            r("WARN", "%s is sourced for %s but no spot can hold it" % (sid, hab))
    r("PASS" if sourced else "WARN", "species for %s: %s" % (hab, ", ".join("%s (%d spots, %d baked)" % (x, len(where.get(x, [])), placed[x]) for x in sourced) or "none"))
    json.dump(dict(tool="find-placement check_placement.py v0.1", stand=stand, habitat=hab, species_file=spf, species_sha256=sha,
                   sourced=sourced, baked=dict(placed), may_grow=may, spots_by_species=where,
                   by_surface=dict(Counter(s["surface"] for s in SPOTS)), by_setting=dict(Counter(s.get("setting") for s in SPOTS))),
              open(os.path.join(out, "%s_placement.json" % stand), "w"), indent=1)

    # ---- pin map sheet
    try:
        pinmap(S, SPOTS, finds, stand, hab, out, arg("--stills"), byid)
        r("PASS", "pin map %s" % os.path.join(out, "%s_pinmap.png" % stand))
    except Exception as e:      # the sheet is a look aid; a drawing error must not hide the verdict
        r("WARN", "pin map not drawn: %s" % e)
    nf = sum(1 for l, _ in res if l == "FAIL")
    print("PLACEMENT_VERDICT %s (%d fail, %d warn) %s %s" % ("FAIL" if nf else "PASS", nf, sum(1 for l, _ in res if l == "WARN"), stand, hab))
    return 1 if nf else 0


def pinmap(S, SPOTS, finds, stand, hab, out, stills, byid):
    from PIL import Image, ImageDraw
    W, M = 1000, 40
    R = float((S.get("patch") or {}).get("radius_m", 25.0))
    sc = (W - 2 * M) / (2 * R)

    def px(x, z):                      # game frame: x east (right), z north (up)
        return M + (x + R) * sc, M + (R - z) * sc
    st = []
    if stills and os.path.isdir(stills):
        st = sorted(p for p in os.listdir(stills) if p.startswith("find_close") and p.endswith(".jpg"))[:4]
    H = W + 160 + (260 if st else 0)
    im = Image.new("RGB", (W, H), (24, 26, 24))
    d = ImageDraw.Draw(im)
    c0 = px(-R, R)
    c1 = px(R, -R)
    d.ellipse([c0, c1], outline=(90, 95, 90), width=2)
    for k in range(-int(R) // 5 * 5, int(R) + 1, 5):          # 5 m grid
        a, b = px(k, R), px(k, -R)
        d.line([a, b], fill=(40, 44, 40))
        a, b = px(-R, k), px(R, k)
        d.line([a, b], fill=(40, 44, 40))
    d.text((M, 8), "%s  %s  pin map (north up, 5 m grid, radius %.0f m)" % (stand, hab, R), fill=(230, 230, 230))
    for v in S.get("viewpoints", []):
        x, y = px(v["x"], v["z"])
        a = v.get("yaw", 0.0)
        dx, dy = math.sin(a), -math.cos(a)
        d.polygon([(x + 18 * dx, y + 18 * dy), (x - 7 * dy - 4 * dx, y + 7 * dx - 4 * dy), (x + 7 * dy - 4 * dx, y - 7 * dx - 4 * dy)], fill=(255, 255, 255))
        d.text((x + 8, y + 8), "v%d" % v["view"], fill=(255, 255, 255))
    for s in SPOTS:
        x, y = px(s["x"], s["z"])
        c = COL.get(s["surface"], (255, 0, 0))
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=c, outline=(255, 60, 60) if (s.get("setting") == "open" and s["surface"] != "trunk_foot") else None, width=3)
        if s.get("bracket"):
            d.ellipse([x - 10, y - 10, x + 10, y + 10], outline=(255, 120, 120), width=2)
        d.text((x + 8, y - 6), s["id"].split("_s")[-1], fill=(170, 170, 170))
    for f in finds:
        sp_ = byid.get(f.get("spot"), {})
        x, y = px(f.get("x", sp_.get("x", 0)), f.get("z", sp_.get("z", 0)))
        d.rectangle([x - 9, y - 9, x + 9, y + 9], outline=(255, 255, 255), width=3)
        d.text((x + 12, y + 4), f.get("species", "?"), fill=(255, 255, 255))
    y0 = W + 10
    for i, (k, c) in enumerate(COL.items()):
        x0 = M + (i % 4) * 230
        yy = y0 + (i // 4) * 24
        d.ellipse([x0, yy, x0 + 12, yy + 12], fill=c)
        d.text((x0 + 18, yy), k, fill=(220, 220, 220))
    d.text((M, y0 + 56), "red outline = setting open (V69 fail); pink ring = red belt log spot; white square = baked find; triangle = viewpoint", fill=(220, 220, 220))
    cnt = Counter(s["surface"] for s in SPOTS)
    d.text((M, y0 + 80), "spots %d: %s" % (len(SPOTS), ", ".join("%s %d" % kv for kv in cnt.most_common())), fill=(220, 220, 220))
    d.text((M, y0 + 104), "finds: %s" % ", ".join("%s on %s" % (f.get("species"), f.get("surface")) for f in finds), fill=(220, 220, 220))
    for i, p in enumerate(st):
        t = Image.open(os.path.join(stills, p)).convert("RGB")
        t.thumbnail((240, 240))
        im.paste(t, (M + i * 235, W + 160))
    im.save(os.path.join(out, "%s_pinmap.png" % stand))


if __name__ == "__main__":
    sys.exit(main())
