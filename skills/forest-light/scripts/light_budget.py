#!/usr/bin/env python3
"""light_budget.py - forest-light skill: the memory table of a forest's light pictures.

Read-only on the forest file. For each light picture: its size, PNG or JPEG, who reads it (colour-read or grey-read,
by the rule of light_rule.py), the memory it takes as the game holds it, and its empty share (dots that hold no light).
Then the sums, the cap's own sum beside them, and the what-if rows (what a grey-read picture would cost in colour).

Memory as held: MiB = dots x bytes / 2^20. A colour-read picture is held at 4 bytes a dot, a grey-read one at
1 byte a dot (the Simulator's pixel format; on the phone that is still a GUESS, settled by W1096's table in W1111).
The cap counts every picture at 4 bytes a dot.

Use (plain python3, not `python3 -I`):
    python3 light_budget.py <forest file> [more] [--floor-colour off] [--rule <json>] [--json <file>]
    python3 light_budget.py --selftest

Exit: 0 measured, 2 NOTHING MEASURED, 3 the memory guard stopped it.
"""
import json, os, shutil, sys, tempfile, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import light_rule as LR


def mib(dots, bytes_a_dot):
    return dots * bytes_a_dot / 2 ** 20


def cap_from_scene(usdz):
    scene = usdz.replace("_patch.usdz", "_scene.json")
    if not os.path.isfile(scene):
        return None
    try:
        return (json.load(open(scene)).get("patch") or {}).get("textures_mb")
    except Exception:
        return None


def budget(path, rule, floor="on"):
    """Returns (lines, data). One picture is unpacked at a time."""
    np, Image = LR.need_numpy()
    forest = LR.read_forest(path)
    rows, t = LR.classify(forest, rule, floor)
    cls = LR.picture_classes(rows)
    out, pics = [], []
    out.append("== %s (%s), %s, sha256 %s. Floor colour %s." % (t["forest"], rule["forests"][t["forest"]]["name"], os.path.basename(forest["file"]), forest["sha256"][:12], floor))
    out.append("   %-46s %-11s %-5s %-12s %9s %9s %7s  %s" % ("light picture", "size", "kind", "read as", "held MiB", "x4 MiB", "empty", "dots measured"))
    sums = dict(colour=0.0, grey=0.0, x4=0.0)
    for name in LR.light_pictures(forest, rows):
        a, info = LR.open_rgb(forest["file"], name)
        w, h = info["size"]
        dots = w * h
        empty = int((a.max(axis=2) == 0).sum())
        del a
        c = (cls.get(name) or dict(cls="not read"))["cls"]
        held_colour = mib(dots, 4) if c in ("colour-read", "both") else 0.0
        held_grey = mib(dots, 1) if c in ("grey-read", "both") else 0.0
        sums["colour"] += held_colour
        sums["grey"] += held_grey
        sums["x4"] += mib(dots, 4)
        pics.append(dict(name=name, width=w, height=h, kind=info["format"], cls=c, held_mib=held_colour + held_grey, x4_mib=mib(dots, 4),
                         empty_share=empty / dots, dots=dots, file_bytes=info["file_bytes"]))
        out.append("   %-46s %-11s %-5s %-12s %9.2f %9.2f %6.1f%%  %d" % (os.path.basename(name), "%dx%d" % (w, h), info["format"], c,
                                                                       held_colour + held_grey, mib(dots, 4), 100.0 * empty / dots, dots))
    # every picture of the forest file at 4 bytes a dot: the cap's own count
    all4, count = 0.0, 0
    with zipfile.ZipFile(forest["file"]) as z:
        for n in z.namelist():
            if n.lower().endswith((".png", ".jpg", ".jpeg")):
                with z.open(n) as f:
                    w, h = Image.open(f).size
                all4 += w * h * 4
                count += 1
    held = sums["colour"] + sums["grey"]
    out.append("   SUMS: colour-read light %.2f MiB + grey-read light %.2f MiB = %.2f MiB as held. By the cap's count (every light picture x4): %.2f MiB."
               % (sums["colour"], sums["grey"], held, sums["x4"]))
    cap = cap_from_scene(forest["file"])
    out.append("   THE CAP'S SUM: all %d pictures of the forest file x4 = %.1f MiB = %.1f MB%s"
               % (count, all4 / 2 ** 20, all4 / 1e6, "; the scene file says %.1f MB -> %s" % (cap, "the same" if abs(cap - all4 / 1e6) < 0.06 else "DIFFERS") if cap is not None else "; no scene file beside it"))
    whatif = []
    for p in pics:
        if p["cls"] == "grey-read" and p["dots"] >= 1 << 20:
            whatif.append("   WHAT IF %s went to colour: +%.0f MiB if the grey copy is let go, +%.0f MiB if it is kept (GUESS until the phone says, W1111)"
                          % (os.path.basename(p["name"]), mib(p["dots"], 3), mib(p["dots"], 4)))
    out += whatif or ["   WHAT IF: no grey-read light picture of 1 MiB or more here"]
    n = len(pics)
    if n == 0:
        out.append("   CHECK budget: 0 light pictures measured -> NOTHING MEASURED")
    else:
        out.append("   CHECK budget: %d light pictures measured, %d dots -> MEASURED (a table, not a pass mark: nobody adds coloured light without this count)" % (n, sum(p["dots"] for p in pics)))
    return out, dict(forest=t["forest"], floor_colour=floor, pictures=pics, colour_mib=sums["colour"], grey_mib=sums["grey"], held_mib=held,
                     light_x4_mib=sums["x4"], all_x4_mib=all4 / 2 ** 20, all_x4_mb=all4 / 1e6, scene_mb=cap, measured=n)


def selftest():
    np, Image = LR.need_numpy()
    rule = LR.load_rule()
    fails = []

    def expect(label, got, want):
        ok = got == want
        print("  %-78s %s (got %s, want %s)" % (label, "ok" if ok else "WRONG", got, want))
        if not ok:
            fails.append(label)

    tmp = tempfile.mkdtemp(prefix="forest-light-selftest-")
    try:
        half = np.zeros((1024, 1024, 3), np.uint8)
        half[:, :512] = (63, 68, 71)                                     # half the room is empty
        pics = {"0/ground_core_lm.png": Image.new("RGB", (2048, 2048), (50, 44, 36)), "0/bark_lm.png": Image.fromarray(half),
                "0/c.png": Image.new("RGB", (8, 8), (90, 90, 90))}
        f = LR.make_forest(os.path.join(tmp, "a"), "oregon_D1S1_patch", [
            ("root/ground_core_litter/ground_core_litter_001", "0/c.png", "0/ground_core_lm.png"),
            ("root/bark_PSME/bark_PSME_001", "0/c.png", "0/bark_lm.png")], pics)
        lines, d = budget(f, rule)
        print("\n".join(lines))
        by = {os.path.basename(p["name"]): p for p in d["pictures"]}
        expect("made-up floor light 2048 x 2048, colour-read: 16 MiB as held", by["ground_core_lm.png"]["held_mib"], 16.0)
        expect("made-up bark light 1024 x 1024, grey-read: 1 MiB as held", by["bark_lm.png"]["held_mib"], 1.0)
        expect("made-up bark light: half its room is empty", by["bark_lm.png"]["empty_share"], 0.5)
        expect("sums: 16 colour + 1 grey = 17 MiB as held; 20 MiB by the cap's count", (d["held_mib"], d["light_x4_mib"]), (17.0, 20.0))
        expect("the what-if row is printed for the grey-read picture (+3 or +4 MiB)", any("WHAT IF bark_lm.png went to colour: +3 MiB" in l and "+4 MiB" in l for l in lines), True)
        expect("2 light pictures measured", d["measured"], 2)
        g = LR.make_forest(os.path.join(tmp, "b"), "oregon_D1S1_patch", [("root/bare/bare_001", "0/c.png", None)], {"0/c.png": pics["0/c.png"]})
        lines, d = budget(g, rule)
        expect("a forest with no light picture prints NOTHING MEASURED", any("NOTHING MEASURED" in l for l in lines) and d["measured"] == 0, True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST light_budget: %s" % ("PASS" if not fails else "FAIL: " + "; ".join(fails)))
    print(LR.GUARD.report())
    return 0 if not fails else 1


def main(argv):
    LR.settle(LR.take(argv, "--max-gb"))
    if "--selftest" in argv:
        sys.exit(selftest())
    rule = LR.load_rule(LR.take(argv, "--rule"))
    floor = LR.take(argv, "--floor-colour", "on")
    out_json = LR.take(argv, "--json")
    files = [a for a in argv if not a.startswith("--")]
    if not files:
        sys.exit(__doc__)
    data, measured = [], 0
    for f in files:
        lines, d = budget(f, rule, floor)
        print("\n".join(lines))
        data.append(d)
        measured += d["measured"]
    if out_json:
        json.dump(data, open(out_json, "w"), indent=1)
    print("light_budget: %d forest files, %d light pictures measured -> %s" % (len(files), measured, "MEASURED" if measured else "NOTHING MEASURED"))
    print(LR.GUARD.report())
    sys.exit(0 if measured else 2)


if __name__ == "__main__":
    main(sys.argv[1:])
