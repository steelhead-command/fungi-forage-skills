#!/usr/bin/env python3
"""find-placement v1.0 (table-aware plan + check): plan which species may grow on each spot of a stand, and check a built stand's finds.

  plan  <spots.json> --habitat H [--stand D1S2] [--elev M] [--host-match] [--out placement.json]
        Per spot: substrate, the species pool it may grow (V41/V43/V69), chance per 48 h [p], seasons.
        The output's `stand_table` block is shaped for V5Rules StandTable (spotIDs, spotPools, spotChances).
  check <scene.json> [<scene.json> ...] [--host-match] [--sheet-dir DIR]
        Rule breaks for every find and spot (exit 1 on any FAIL) and a pin-map sheet per stand
        (spots coloured by substrate, finds labelled, breaks in red), plus an overview grid when given several.

Species placement for the species.v1 species is read live from the board file (no copied table, W19 lesson);
every other species comes from ../references/species-substrate.json (candidate rows for species.v2).
Python 3.9, Pillow only."""
import argparse, hashlib, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, "..", "references", "species-substrate.json")
MG = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))          # repo worktree root
BOARD_SPECIES_CANDIDATES = [
    os.path.join(MG, "..", "handoff", "v5", "board", "species", "v5-species.json"),
    os.path.join(MG, "V5Rules", "Sources", "V5Rules", "Resources", "v5-species.json"),
]
SURFACE_SUBSTRATE = {"ground": "soil_litter", "moss": "moss", "trunk_foot": "tree_base", "log_side": "fallen_log",
                     "log_top": "fallen_log", "stump_top": "stump", "stump_side": "stump", "substrate_bed": "wood_chips"}
COLOURS = {"soil_litter": (150, 95, 45), "moss": (70, 160, 50), "tree_base": (150, 70, 190), "stump": (235, 130, 30),
           "fallen_log": (225, 185, 20), "wood_chips": (150, 150, 150), "bracket": (0, 220, 230)}
DEFAULT_CHANCE = 0.5          # V5Rules Tuning.defaultChance [p]
PLACE = ("yes", "if_logs")


def load_species(species_file=None):
    tab = json.load(open(TABLE))
    path = species_file or next((p for p in BOARD_SPECIES_CANDIDATES if os.path.exists(p)), None)
    v1, sha = {}, None
    if path:
        raw = open(path, "rb").read()
        sha = hashlib.sha256(raw).hexdigest()
        for s in json.loads(raw)["species"]:
            v1[s["id"]] = {h: v["grows"] for h, v in s["habitats"].items()}
    sp = {}
    for s in tab["species"]:
        s = dict(s)
        grows = {h: v["grows"] for h, v in s["habitats"].items()}
        if s.get("from_species_v1") and s["id"] in v1:
            grows = v1[s["id"]]                      # the contract wins over the reading copy
        s["grows"] = grows
        s["in_file"] = s["id"] in v1                 # False = a species.v2 candidate: the app cannot roll it yet
        sp[s["id"]] = s
    for sid in v1:
        if sid not in sp:
            sys.stderr.write("WARN species.v1 has %s but the skill table has no substrate row for it\n" % sid)
    return sp, path, sha, tab


def placeable(level, strict):
    return level in PLACE or (level == "host_match" and not strict)


def spot_pool(s, habitat, SP, strict, elev=None):
    """Species ids that may grow on this spot, with notes on what was left out and why."""
    notes = []
    if s.get("setting") == "open":
        return [], ["open spot: no find (V69)"]
    surf = s.get("surface")
    pool = []
    for sid, sp in SP.items():
        lvl = sp["grows"].get(habitat, "no_source")
        if not placeable(lvl, strict) or surf not in sp.get("surfaces", []):
            continue
        if lvl == "if_logs" and surf not in ("log_side", "log_top"):
            continue
        if sp.get("needs_bracket_spot") != bool(s.get("bracket")) and (sp.get("needs_bracket_spot") or s.get("bracket")):
            continue                                  # bracket spots are for shelf brackets only (C3), and vice versa
        if s.get("host", "ground") != "ground" and surf == "moss":
            continue
        need = sp.get("needs_object")
        if need:
            if sid == "questionable_stropharia" and (s.get("setting") == "by_log" or surf == "substrate_bed"):
                notes.append("%s: woody debris read from by_log [p]" % sid)
            elif not s.get(need.split()[0].lower(), False):
                notes.append("%s left out: needs %s at the spot (gap)" % (sid, need))
                continue
        if elev is not None and sp.get("elevation_m") and sp["elevation_m"][0] and elev < sp["elevation_m"][0]:
            notes.append("%s: stand at %.0f m is below the source's %s m [warn]" % (sid, elev, sp["elevation_m"][0]))
        pool.append(sid)
    return sorted(pool), notes


def cmd_plan(a):
    SP, spath, sha, tab = load_species(a.species)
    d = json.load(open(a.spots))
    spots = d["spots"]
    out_spots, ids, pools, chances = [], [], [], []
    for s in spots:
        pool, notes = spot_pool(s, a.habitat, SP, a.strict, a.elev)
        ch = DEFAULT_CHANCE if pool else 0.0
        out_spots.append(dict(id=s["id"], surface=s["surface"], substrate=SURFACE_SUBSTRATE.get(s["surface"]),
                              host=s.get("host"), setting=s.get("setting"), bracket=bool(s.get("bracket")),
                              pool=pool, chance_per_48h=ch, notes=notes))
        ids.append(s["id"]); pools.append(pool); chances.append(ch)
    used = sorted({x for p in pools for x in p})
    hab_all = sorted(sid for sid, sp in SP.items() if placeable(sp["grows"].get(a.habitat, "no_source"), a.strict))
    res = dict(skill="find-placement v1.0", stand=a.stand or d.get("forest"), habitat=a.habitat, strict=a.strict,
               species_file=spath, species_sha256=sha,
               species_placeable=[dict(id=sid, grows=SP[sid]["grows"][a.habitat],
                                       label=("[p host-match]" if SP[sid]["grows"][a.habitat] == "host_match" else "")
                                       + ("" if SP[sid]["in_file"] else "[species.v2 candidate]"),
                                       season=SP[sid].get("season")) for sid in hab_all],
               species_without_a_spot=[x for x in hab_all if x not in used],
               spots=out_spots,
               stand_table=dict(id=a.stand or d.get("forest"), spotIDs=ids, spotPools=pools, spotChances=chances),
               note="chance_per_48h is Tuning.defaultChance [p]; V43 'its own random chance per log spot and per stand' "
                    "is the app's per-spot dice. Seasons are recorded, not applied (the game has no season clock yet).")
    txt = json.dumps(res, indent=1)
    if a.out:
        open(a.out, "w").write(txt)
        print("wrote", a.out)
    print("habitat %s: placeable %s" % (a.habitat, ", ".join(x["id"] + x["label"] for x in res["species_placeable"])))
    print("spots with a pool: %d of %d; open (empty, V69): %d" % (sum(1 for p in pools if p), len(pools),
                                                               sum(1 for s in spots if s.get("setting") == "open")))
    if res["species_without_a_spot"]:
        print("no spot for:", ", ".join(res["species_without_a_spot"]))


# ---------------------------------------------------------------- check
def find_spots_file(scene_path, sc):
    base = os.path.dirname(os.path.abspath(scene_path))
    for c in (sc.get("spots_file"), "%s_spots.json" % sc.get("forest", "")):
        if c:
            for p in (c, os.path.join(base, os.path.basename(c))):
                if os.path.exists(p):
                    return p
    return None


def check_one(scene_path, SP, strict, sha=None):
    sc = json.load(open(scene_path))
    info = sc.get("stand_info") or {}
    hab = info.get("habitat") or sc.get("habitat")
    elev = (info.get("height_m") or {}).get("origin") or info.get("height_origin_m")
    sp_path = find_spots_file(scene_path, sc)
    fails, warns, infos = [], [], []
    spots = {}
    if not sp_path:
        fails.append(("-", "no spots file found next to the scene"))
    else:
        for s in json.load(open(sp_path))["spots"]:
            spots[s["id"]] = s
    if not hab:
        fails.append(("-", "scene has no stand_info.habitat"))
    built_sha = (sc.get("species") or {}).get("sha256")
    if sha and built_sha and built_sha != sha:
        warns.append(("-", "built from species file %s..., the board file is now %s...: re-plan this stand" % (built_sha[:8], sha[:8])))
    # spot-level rules (spots.v1 + C3)
    per_log = {}
    for sid, s in spots.items():
        if s.get("clearance", 1) < 0.05:
            fails.append((sid, "clearance %.3f < 0.05: inside an object (spots.v1)" % s["clearance"]))
        if s.get("surface_err") is not None and s["surface_err"] >= 0.02:
            fails.append((sid, "%.1f cm off its surface (spots.v1)" % (s["surface_err"] * 100)))
        if not s.get("seen"):
            fails.append((sid, "seen from no viewpoint: unfindable (spots.v1 rule 5)"))
        if s.get("bracket"):
            per_log[s["host"]] = per_log.get(s["host"], 0) + 1
            if s.get("surface") != "log_side":
                fails.append((sid, "bracket spot not on a log side (C3)"))
            if abs(s.get("ny", 0)) > 0.42:
                fails.append((sid, "bracket spot normal ny %.2f: shelf would not sit level (C3)" % s["ny"]))
    for h, n in per_log.items():
        if n > 3:
            fails.append((h, "%d bracket spots on one log: 'at most three bracket fungi per log' (C3)" % n))
    n_open = sum(1 for s in spots.values() if s.get("setting") == "open")
    if n_open:
        infos.append(("-", "%d open spots: they must grow nothing (empty pool, V69); plan gives them []" % n_open))
    # find-level rules
    found = set()
    rb_per_log = {}
    for i, f in enumerate(sc.get("finds") or []):
        sid, spid = f.get("species"), f.get("spot")
        tag = "%s@%s" % (sid, spid)
        found.add(sid)
        sp, s = SP.get(sid), spots.get(spid)
        if sp is None:
            fails.append((tag, "species has no row in the skill table: placement unsourced (V41)"))
            continue
        lvl = sp["grows"].get(hab, "no_source")
        if lvl == "host_match":
            (fails if strict else warns).append((tag, "host-match only in %s (V47-style reading) [p host-match]%s" % (hab, ": off unless --host-match (V41)" if strict else "")))
        elif lvl not in PLACE:
            fails.append((tag, "not sourced for %s (grows=%s): 'only place them where sources say' (V41)" % (hab, lvl)))
        if not sp.get("in_file"):
            warns.append((tag, "not in the species file yet (species.v2 candidate): the app cannot roll it on this spot"))
        if s is None:
            fails.append((tag, "spot not in the spots file"))
            continue
        if s["surface"] not in sp.get("surfaces", []):
            fails.append((tag, "on %s (%s); its substrate allows %s" % (s["surface"], SURFACE_SUBSTRATE.get(s["surface"]),
                                                                       "/".join(sp.get("surfaces", [])) or "no surface")))
        if lvl == "if_logs" and s["surface"] not in ("log_side", "log_top"):
            fails.append((tag, "if_logs species off a log (V43)"))
        if sp.get("needs_bracket_spot"):
            if not s.get("bracket"):
                fails.append((tag, "bracket find on a spot not marked bracket (C3)"))
            rb_per_log[s["host"]] = rb_per_log.get(s["host"], 0) + 1
        if s.get("setting") == "open":
            fails.append((tag, "on an open spot: 'finds are never placed in the open on purpose' (V69)"))
        if f.get("visibility") == "open":
            fails.append((tag, "visibility 'open' (placed to be seen easily): V69 replaces V20's 'about 1 in 3 open'; use near_cover"))
        vc = f.get("visibility_check") or {}
        views = vc.get("views") or []
        if views and max(v.get("clear", 0) for v in views) < 0.25:
            warns.append((tag, "best view shows < 25 %% of the cap: may be unfindable [p]"))
        if not s.get("seen"):
            fails.append((tag, "spot seen from no viewpoint"))
        if sp["kind"] in ("ground",) and not f.get("stub_file"):
            fails.append((tag, "ground find with no stub file: contact and litter live there (break-line 7b)"))
        if s["surface"] != "ground" and s["surface"] != "moss" and not f.get("host") and sp["kind"] != "ground":
            warns.append((tag, "wood find names no host mesh (scene.v3 optional `host`)"))
        rng = sp.get("size_cm")
        w = f.get("width_cm")
        if rng and w and sp["kind"] not in ("cluster",) and not (rng[0] * 0.75 <= w <= rng[1] * 1.25):
            warns.append((tag, "width %.1f cm outside the sourced %s-%s cm (true size, C3)" % (w, rng[0], rng[1])))
        if sp.get("elevation_m") and sp["elevation_m"][0] and elev and elev < sp["elevation_m"][0]:
            warns.append((tag, "stand at %.0f m, source says %s m and up" % (elev, sp["elevation_m"][0])))
    for h, n in rb_per_log.items():
        if n > 3:
            fails.append((h, "%d red belt finds on one log (C3: at most three)" % n))
    if hab:
        want = sorted(x for x, sp in SP.items() if placeable(sp["grows"].get(hab, "no_source"), strict))
        miss = [x for x in want if x not in found]
        if miss:
            infos.append(("-", "placeable in %s but not drawn in this stand: %s" % (hab, ", ".join(miss))))
    return dict(scene=scene_path, stand=sc.get("stand") or info.get("id"), habitat=hab, elev=elev, spots=spots,
                viewpoints=sc.get("viewpoints") or [], finds=sc.get("finds") or [], fails=fails, warns=warns, infos=infos)


def draw_sheet(r, out, SP):
    from PIL import Image, ImageDraw, ImageFont
    W, H, M, TOP = 1100, 1500, 50, 90
    try:
        F = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 17)
        FB = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 24)
        FS = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 14)
    except Exception:
        F = FB = FS = ImageFont.load_default()
    im = Image.new("RGB", (W, H), (28, 30, 28))
    dr = ImageDraw.Draw(im)
    pts = [(s["x"], s["z"]) for s in r["spots"].values()] + [(v["x"], v["z"]) for v in r["viewpoints"]]
    if not pts:
        pts = [(0, 0)]
    x0, x1 = min(p[0] for p in pts) - 3, max(p[0] for p in pts) + 3
    z0, z1 = min(p[1] for p in pts) - 3, max(p[1] for p in pts) + 3
    span = max(x1 - x0, z1 - z0)
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    S = (W - 2 * M) / span

    def P(x, z):
        return (W / 2 + (x - cx) * S, TOP + (W - 2 * M) / 2 + M - (z - cz) * S)
    # grid every 5 m
    g = math.floor((cx - span / 2) / 5) * 5
    while g <= cx + span / 2:
        a, b = P(g, cz - span / 2), P(g, cz + span / 2)
        dr.line([a, b], fill=(45, 48, 45))
        g += 5
    g = math.floor((cz - span / 2) / 5) * 5
    while g <= cz + span / 2:
        a, b = P(cx - span / 2, g), P(cx + span / 2, g)
        dr.line([a, b], fill=(45, 48, 45))
        g += 5
    bad = {}
    for k, msg in r["fails"]:
        bad.setdefault(k.split("@")[-1], []).append(msg)
    finds_at = {f.get("spot"): f for f in r["finds"]}
    for v in r["viewpoints"]:
        x, y = P(v["x"], v["z"])
        yaw = v.get("yaw", 0.0)
        dx, dz = math.sin(yaw), math.cos(yaw)
        dr.line([(x, y), (x + dx * 40, y - dz * 40)], fill=(90, 160, 255), width=3)
        dr.regular_polygon((x, y, 10), 3, fill=(90, 160, 255))
        dr.text((x + 12, y - 8), "v%d" % v["view"], fill=(140, 190, 255), font=F)
    for sid, s in r["spots"].items():
        x, y = P(s["x"], s["z"])
        sub = SURFACE_SUBSTRATE.get(s["surface"], "soil_litter")
        col = COLOURS[sub]
        rad = 8
        if s.get("setting") == "open":
            dr.ellipse([x - rad, y - rad, x + rad, y + rad], outline=col, width=3)          # hollow = no cover
        else:
            dr.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col)
        if s.get("bracket"):
            dr.ellipse([x - rad - 4, y - rad - 4, x + rad + 4, y + rad + 4], outline=COLOURS["bracket"], width=2)
        if sid in finds_at:
            f = finds_at[sid]
            dr.ellipse([x - 16, y - 16, x + 16, y + 16], outline=(255, 255, 255), width=3)
            name = SP.get(f.get("species"), {}).get("name", f.get("species", "?"))
            dr.text((x + 18, y - 9), name, fill=(255, 255, 255), font=F)
        if sid in bad:
            dr.line([(x - 13, y - 13), (x + 13, y + 13)], fill=(255, 40, 40), width=4)
            dr.line([(x - 13, y + 13), (x + 13, y - 13)], fill=(255, 40, 40), width=4)
        dr.text((x - 6, y + 9), sid[-2:], fill=(170, 170, 170), font=FS)
    st = "FAIL" if r["fails"] else "PASS"
    dr.text((M, 18), "%s  %s  (%s, %s m)  find-placement v1.0: %s, %d fail, %d warn" % (
        r["stand"], r["habitat"], len(r["spots"]), ("%.0f" % r["elev"]) if r["elev"] else "?", st, len(r["fails"]), len(r["warns"])),
        fill=(255, 90, 90) if r["fails"] else (140, 230, 140), font=FB)
    dr.text((M, 52), "top-down, north up, grid 5 m. filled = cover, hollow = open spot, cyan ring = bracket (shelf) spot, white ring = find, red X = rule break",
            fill=(200, 200, 200), font=FS)
    ly = W + TOP - 10
    lx = M
    for sub in ("soil_litter", "moss", "tree_base", "stump", "fallen_log", "wood_chips"):
        dr.ellipse([lx, ly, lx + 16, ly + 16], fill=COLOURS[sub])
        dr.text((lx + 22, ly - 1), sub, fill=(220, 220, 220), font=F)
        lx += 165
    y = ly + 34
    for k, msg in (r["fails"] + [(k, "warn: " + m) for k, m in r["warns"]] + [(k, "info: " + m) for k, m in r["infos"]])[:18]:
        line = "%s  %s" % (k, msg)
        colr = (255, 120, 120) if not msg.startswith(("warn", "info")) else (220, 200, 120)
        while line:
            dr.text((M, y), line[:125], fill=colr, font=FS)
            line = ("      " + line[125:]) if len(line) > 125 else ""
            y += 19
    im.save(out, quality=90)
    return out


def cmd_check(a):
    SP, spath, sha, tab = load_species(a.species)
    rs, sheets, any_fail = [], [], False
    for sp in a.scenes:
        r = check_one(sp, SP, a.strict, sha)
        rs.append(r)
        any_fail |= bool(r["fails"])
        print("== %s %s (%s): %s" % (r["stand"], r["habitat"], sp, "FAIL" if r["fails"] else "PASS"))
        for k, m in r["fails"]:
            print("  FAIL %s: %s" % (k, m))
        for k, m in r["warns"]:
            print("  warn %s: %s" % (k, m))
        for k, m in r["infos"]:
            print("  info %s" % m)
        if a.sheet_dir:
            os.makedirs(a.sheet_dir, exist_ok=True)
            sheets.append(draw_sheet(r, os.path.join(a.sheet_dir, "pins_%s.jpg" % r["stand"]), SP))
    if a.sheet_dir and len(sheets) > 1:
        from PIL import Image
        n = len(sheets)
        cols = min(3, n)
        rows = (n + cols - 1) // cols
        tw, th = 550, 750
        grid = Image.new("RGB", (cols * tw, rows * th), (20, 20, 20))
        for i, p in enumerate(sheets):
            grid.paste(Image.open(p).resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
        gp = os.path.join(a.sheet_dir, "pins_overview.jpg")
        grid.save(gp, quality=88)
        sheets.append(gp)
    for p in sheets:
        print("sheet", p)
    print("species file", spath, sha)
    sys.exit(1 if any_fail else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--species", help="species.v1/v2 file (default: the board's, else the app's copy)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("spots")
    p.add_argument("--habitat", required=True, choices=["old_growth", "new_growth", "timber_plantation", "alder_creek", "burn"])
    p.add_argument("--stand")
    p.add_argument("--elev", type=float)
    p.add_argument("--host-match", dest="host_match", action="store_true",
                   help="also place host_match cells, labelled [p host-match] (rough draft only; V41 keeps [p] cells off)")
    p.add_argument("--out")
    c = sub.add_parser("check")
    c.add_argument("scenes", nargs="+")
    c.add_argument("--host-match", dest="host_match", action="store_true")
    c.add_argument("--sheet-dir")
    a = ap.parse_args()
    a.strict = not a.host_match
    cmd_plan(a) if a.cmd == "plan" else cmd_check(a)


if __name__ == "__main__":
    main()
