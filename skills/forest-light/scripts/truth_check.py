#!/usr/bin/env python3
"""truth_check.py - forest-light skill: does a Blender still tell the truth about the game?

"The kit tells a lying still from a true one."

Read-only. It takes four pictures of ONE view, all the same size:
    the real game before a change, the real game after it  (Simulator stills),
    the Blender still before, the Blender still after,
and named boxes on the picture. It prints, with how many dots each line measured:
  - for each box: the mean colour in the game and in the still, and how many levels of 255 they are apart;
  - for a "green" box (the moss box): only the dots that CHANGED against "before" by more than 14 levels and are green
    (G over 1.04 R and over 1.15 B): their mean colour both sides, and how many there are, game over still;
  - green changed dots in the whole frame, game over still (a green-dot ratio alone did not catch the lying still in
    two of three views on 19 Dec, so the box levels are judged too);
  - the overlap of the two "changed" masks (W1066's way), reported, not judged;
  - what was left out: the game's own buttons and clock, and the far backdrop, which differs between two launches of
    the same build (RESULT-W1086 line 89). With --repeat it also measures that on a second "before" shot.
Then PASS or FAIL for the view.

Pass marks [p] (light_rule.json; the improve loop never changes them):
    every box within 2.5 levels;  green dots, game over still, 0.85 to 1.15 (in the moss box and in the frame).
A line that measured 0 dots prints NOTHING MEASURED and the view cannot pass.

It holds the four stills of one view at a time (it has to compare them), then lets them go.

Use (plain python3, not `python3 -I`; MacBook only):
    python3 truth_check.py <game before> <game after> <still before> <still after> --boxes <boxes.json> --view <name>
                           [--repeat <game before, shot again>] [--json <file>]
    python3 truth_check.py --golden [<golden-case.md>] [--b <board folder>] [--g <game folder>]
    python3 truth_check.py --selftest

The boxes file (a .json, or the golden case page references/golden-case.md, whose json block has this form):
    {"forest": "D1S1", "views": {"<name>": {"hud": [[y0, y1, x0, x1], ...], "backdrop": [[y0, y1, x0, x1], ...],
    "boxes": {"<box>": {"rows": [y0, y1], "cols": [x0, x1], "piece": "<piece name>", "measure": "mean" | "green"}}}}}
"piece" lets the rule table say which light that box's piece gets (colour or grey) in that forest.

Exit: 0 PASS (golden: the lying pair failed AND the true pair passed), 1 FAIL or a MISSING still, 2 NOTHING MEASURED or a
wrong call, 3 the memory guard stopped it.
"""
import json, os, re, shutil, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import light_rule as LR

CHANGED_OVER = 14          # [p] a dot "changed" when any channel moved by more than this (W1085's meas.py line 14)
HERE = os.path.dirname(os.path.abspath(__file__))
GOLDEN_MD = os.path.join(os.path.dirname(HERE), "references", "golden-case.md")


class Missing(Exception):
    pass


def load(path):
    np, Image = LR.need_numpy()
    if not os.path.isfile(path):
        raise Missing(path)
    im = Image.open(path)
    if im.mode != "RGB":
        im = im.convert("RGB")
    a = np.asarray(im).astype(np.int16)
    LR.GUARD.check()
    return a


def rects(shape, lst):
    np, _ = LR.need_numpy()
    m = np.zeros(shape[:2], bool)
    for y0, y1, x0, x1 in lst or []:
        m[y0:y1, x0:x1] = True
    return m


def light_of(piece, rule, fid):
    """Which light the rule gives a piece of this name in this forest (Floor colour on)."""
    if not piece or fid not in rule["forests"]:
        return ""
    sw = LR.switches(rule, fid, "on")
    for line in rule["lines"]:
        hit = piece.startswith(line["text"]) if line["kind"] == "prefix" else piece == line["text"]
        if hit and sw.get(line["needs"]) and sw["full_colour"]:
            return "%s: colour-lit in %s%s" % (piece, rule["forests"][fid]["name"], " (where the file holds %s)" % line["needs_picture"] if line.get("needs_picture") else "")
    return "%s: grey-lit in %s" % (piece, rule["forests"][fid]["name"])


def best_shift(a, b, reach=48, step=4):
    """Whole-dot slide (dy, dx) of mask b that makes it overlap mask a best, searched on a quarter-size copy."""
    np, _ = LR.need_numpy()
    A, Bq = a[::step, ::step], b[::step, ::step]
    best = (-1, 0, 0)
    r = reach // step
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            y0, y1 = max(0, dy), min(A.shape[0], A.shape[0] + dy)
            x0, x1 = max(0, dx), min(A.shape[1], A.shape[1] + dx)
            n = int((A[y0:y1, x0:x1] & Bq[y0 - dy:y1 - dy, x0 - dx:x1 - dx]).sum())
            if n > best[0]:
                best = (n, dy * step, dx * step)
    return best[1], best[2]


def check_view(view, gb, ga, sb, sa, cfg, rule, fid, repeat=None):
    """One view. gb, ga = the game before and after; sb, sa = the still before and after. Returns (lines, data)."""
    np, _ = LR.need_numpy()
    marks = rule["pass_marks"]
    g = rule["green_rule"]
    gr, gbm = int(round(g["g_over_r"] * 100)), int(round(g["g_over_b"] * 100))
    out = []
    if not (gb.shape == ga.shape == sb.shape == sa.shape):
        out.append("   %s: the four pictures are not the same size (%s, %s, %s, %s) -> NOTHING MEASURED" % (view, gb.shape[:2], ga.shape[:2], sb.shape[:2], sa.shape[:2]))
        return out, dict(view=view, verdict="NOTHING MEASURED", lines=[])
    hud = rects(gb.shape, cfg.get("hud"))
    back = rects(gb.shape, cfg.get("backdrop"))
    keep = ~(hud | back)

    def green(img):
        return (img[..., 1].astype(np.int32) * 100 > img[..., 0].astype(np.int32) * gr) & (img[..., 1].astype(np.int32) * 100 > img[..., 2].astype(np.int32) * gbm)

    ch_g = np.abs(ga - gb).max(axis=2) > CHANGED_OVER
    ch_s = np.abs(sa - sb).max(axis=2) > CHANGED_OVER
    gg, gs = ch_g & green(ga), ch_s & green(sa)
    out.append("   view %s, %d x %d dots. Left out of the frame counts: the game's buttons and clock %d dots, the far backdrop %d dots; counted %d dots."
               % (view, gb.shape[1], gb.shape[0], int(hud.sum()), int((back & ~hud).sum()), int(keep.sum())))
    judged, data_lines = [], []

    def judge(label, ok, n):
        word = "NOTHING MEASURED" if n == 0 else ("within" if ok else "OFF THE MARK")
        judged.append(word)
        return word

    for name, bx in cfg["boxes"].items():
        (y0, y1), (x0, x1) = bx["rows"], bx["cols"]
        what = light_of(bx.get("piece"), rule, fid)
        label = "%s%s" % (name, " (%s)" % what if what else "")
        if bx.get("measure", "mean") == "green":
            mg, ms = gg[y0:y1, x0:x1], gs[y0:y1, x0:x1]
            ng, ns = int(mg.sum()), int(ms.sum())
            if ng and ns:
                cg, cs = ga[y0:y1, x0:x1][mg].mean(axis=0), sa[y0:y1, x0:x1][ms].mean(axis=0)
                d = float(np.abs(cg - cs).mean())
                w = judge(label, d <= marks["truth_levels"], min(ng, ns))
                out.append("   box %-58s green changed dots: game %5.1f %5.1f %5.1f | still %5.1f %5.1f %5.1f | %.1f levels apart (mark %.1f) | measured %d + %d dots -> %s"
                           % (label, *cg, *cs, d, marks["truth_levels"], ng, ns, w))
                data_lines.append(dict(box=name, kind="green colour", game=[float(x) for x in cg], still=[float(x) for x in cs], levels=d, n_game=ng, n_still=ns, verdict=w))
            else:
                w = judge(label, False, 0)
                out.append("   box %-58s green changed dots: game %d, still %d: no colour to compare -> %s" % (label, ng, ns, w))
                data_lines.append(dict(box=name, kind="green colour", levels=None, n_game=ng, n_still=ns, verdict=w))
            if ns:
                r = ng / ns
                w = judge(label, marks["truth_green_low"] <= r <= marks["truth_green_high"], ng + ns)
                out.append("   box %-58s green changed dots, game over still: %d / %d = %.2f (mark %.2f to %.2f) | measured %d dots -> %s"
                           % (label, ng, ns, r, marks["truth_green_low"], marks["truth_green_high"], ng + ns, w))
                data_lines.append(dict(box=name, kind="green count", ratio=r, n_game=ng, n_still=ns, verdict=w))
            else:
                w = judge(label, False, ng)
                out.append("   box %-58s green changed dots, game over still: %d / 0 -> %s" % (label, ng, w))
                data_lines.append(dict(box=name, kind="green count", ratio=None, n_game=ng, n_still=0, verdict=w))
        else:
            n = (y1 - y0) * (x1 - x0)
            cg, cs = ga[y0:y1, x0:x1].reshape(-1, 3).mean(axis=0), sa[y0:y1, x0:x1].reshape(-1, 3).mean(axis=0)
            d = float(np.abs(cg - cs).mean())
            w = judge(label, d <= marks["truth_levels"], n)
            out.append("   box %-58s mean colour: game %5.1f %5.1f %5.1f | still %5.1f %5.1f %5.1f | %.1f levels apart (mark %.1f) | measured %d dots -> %s"
                       % (label, *cg, *cs, d, marks["truth_levels"], n, w))
            data_lines.append(dict(box=name, kind="mean", game=[float(x) for x in cg], still=[float(x) for x in cs], levels=d, n=n, verdict=w))
    fg, fs = int((gg & keep).sum()), int((gs & keep).sum())
    if cfg.get("judge_green_frame", True):
        if fs:
            r = fg / fs
            w = judge("frame", marks["truth_green_low"] <= r <= marks["truth_green_high"], fg + fs)
            out.append("   frame: green changed dots, game over still: %d / %d = %.2f (mark %.2f to %.2f) | measured %d dots -> %s"
                       % (fg, fs, r, marks["truth_green_low"], marks["truth_green_high"], fg + fs, w))
        else:
            w = judge("frame", False, fg)
            out.append("   frame: green changed dots, game over still: %d / 0 -> %s" % (fg, w))
        data_lines.append(dict(box="frame", kind="green count", n_game=fg, n_still=fs, ratio=(fg / fs if fs else None), verdict=w))
    # the two "changed" masks (W1066's way): reported, not judged
    mg, ms = ch_g & keep, ch_s & keep
    ng, ns = int(mg.sum()), int(ms.sum())
    if ng and ns:
        dy, dx = best_shift(mg, ms)
        ms2 = np.roll(np.roll(ms, dy, 0), dx, 1) & keep
        both0, both = int((mg & ms).sum()), int((mg & ms2).sum())
        out.append("   changed masks (reported, not judged): the game changed %d dots, the still %d; %.0f %% of the game's dots are in the still's mask as shot, %.0f %% after sliding the still by %d down, %d right | measured %d dots"
                   % (ng, ns, 100.0 * both0 / ng, 100.0 * both / ng, dy, dx, ng + ns))
    else:
        out.append("   changed masks (reported, not judged): the game changed %d dots, the still %d | measured %d dots" % (ng, ns, ng + ns))
    nb = int((ch_g & back & ~hud).sum())
    out.append("   far backdrop: %d of the game's changed dots lie in the masked backdrop and were not counted" % nb)
    if repeat is not None and repeat.shape == gb.shape:
        dr = np.abs(repeat - gb).max(axis=2) > CHANGED_OVER
        out.append("   control (the same game view shot again): %d dots differ in the counted area, %d in the masked backdrop, %d under the buttons and clock"
                   % (int((dr & keep).sum()), int((dr & back & ~hud).sum()), int((dr & hud).sum())))
    if not judged or all(w == "NOTHING MEASURED" for w in judged):
        verdict = "NOTHING MEASURED"
    elif any(w == "OFF THE MARK" for w in judged):
        verdict = "FAIL"
    elif any(w == "NOTHING MEASURED" for w in judged):
        verdict = "FAIL"
        out.append("   a line measured nothing: that is not a pass")
    else:
        verdict = "PASS"
    worst = max([l["levels"] for l in data_lines if l.get("levels") is not None] or [0.0])
    total = sum(l.get("n", 0) + l.get("n_game", 0) + l.get("n_still", 0) for l in data_lines)
    out.append("   -> view %s: %d judged lines, %d off the mark, %d measured nothing; worst box %.1f levels; %d dots measured -> %s"
               % (view, len(judged), judged.count("OFF THE MARK"), judged.count("NOTHING MEASURED"), worst, total, verdict))
    return out, dict(view=view, verdict=verdict, worst_levels=worst, lines=data_lines, frame_green=[fg, fs], changed=[ng, ns], backdrop_changed=nb, dots=total)


def run_pair(label, views, cfg_all, rule, fid, repeat=None):
    """views: {view name: (game before, game after, still before, still after)} as paths."""
    out, res = ["== %s" % label], []
    for view, paths in views.items():
        if view not in cfg_all["views"]:
            out.append("   view %s is not in the boxes file -> NOTHING MEASURED" % view)
            res.append(dict(view=view, verdict="NOTHING MEASURED"))
            continue
        try:
            gb, ga, sb, sa = (load(p) for p in paths)
            rp = load(repeat) if repeat else None
        except Missing as e:
            out.append("   view %s: MISSING %s -> FAIL" % (view, e))
            res.append(dict(view=view, verdict="MISSING"))
            continue
        lines, d = check_view(view, gb, ga, sb, sa, cfg_all["views"][view], rule, fid, rp)
        del gb, ga, sb, sa
        out += lines
        res.append(d)
    return out, res


# --------------------------------------------------------------------------- the golden case
def read_golden(md):
    if not os.path.isfile(md):
        sys.exit("MISSING: no golden case page at %s" % md)
    m = re.search(r"```json golden-case\n(.*?)\n```", open(md).read(), re.S)
    if not m:
        sys.exit("the golden case page %s holds no ```json golden-case block" % md)
    return json.loads(m.group(1))


def golden(md, root_b, root_g):
    rule = LR.load_rule()
    gc = read_golden(md)
    fid = gc["forest"]

    def real(p):
        return p.replace("B/", root_b + "/", 1) if p.startswith("B/") else p.replace("G/", root_g + "/", 1) if p.startswith("G/") else p

    print("truth_check golden case: %s" % md)
    print("   B = %s\n   G = %s" % (root_b, root_g))
    bad_files, checked = 0, 0
    for pair in gc["pairs"]:
        for view, files in pair["views"].items():
            for role in ("game_before", "game_after", "still_before", "still_after"):
                f = files[role]
                p = real(f["path"])
                checked += 1
                if not os.path.isfile(p):
                    print("   MISSING  %s" % f["path"])
                    bad_files += 1
                elif LR.sha256(p) != f["sha256"]:
                    print("   CHANGED  %s (sha256 is no longer %s)" % (f["path"], f["sha256"][:12]))
                    bad_files += 1
    print("   CHECK files: %d stored stills looked for, %d missing or changed -> %s" % (checked, bad_files, "PASS" if checked and not bad_files else "NOTHING MEASURED" if not checked else "FAIL"))
    ok_all, results = checked > 0 and bad_files == 0, []
    for pair in gc["pairs"]:
        views = {v: tuple(real(f[r]["path"]) for r in ("game_before", "game_after", "still_before", "still_after")) for v, f in pair["views"].items()}
        lines, res = run_pair(pair["name"], views, gc, rule, fid)
        print("\n".join(lines))
        got = [r["verdict"] for r in res]
        want = pair["expect"]
        ok = len(got) > 0 and all(v == want for v in got)
        n = sum(1 for v in got if v == want)
        print("   -> %s: must print %s in all %d views; printed %s in %d of %d -> %s"
              % (pair["name"], want, len(got), want, n, len(got), "as expected" if ok else "NOT AS EXPECTED"))
        ok_all = ok_all and ok
        results.append(dict(pair=pair["name"], expect=want, views=res, ok=ok))
    print("truth_check golden case: %d pairs, %d views -> %s" % (len(results), sum(len(r["views"]) for r in results),
                                                                "GOLDEN PASS (the lying still failed and the true still passed)" if ok_all else "GOLDEN FAIL"))
    return (0 if ok_all else 1), results


# --------------------------------------------------------------------------- self-test
def selftest():
    np, Image = LR.need_numpy()
    rule = LR.load_rule()
    rng = np.random.default_rng(1125)
    fails = []

    def expect(label, got, want):
        ok = got == want
        print("  %-96s %s (got %s, want %s)" % (label, "ok" if ok else "WRONG", got, want))
        if not ok:
            fails.append(label)

    H, W = 360, 240
    cfg = dict(hud=[[0, 20, 0, W], [340, H, 0, W]], backdrop=[[20, 110, 0, W]],
               boxes=dict(bark=dict(rows=[120, 180], cols=[100, 140], piece="bark_"), floor=dict(rows=[290, 330], cols=[40, 200], piece="ground_core_litter"),
                          moss=dict(rows=[180, 260], cols=[60, 180], piece="bark_G_MOSS", measure="green")))
    allcfg = dict(forest="D1S1", views=dict(v=cfg))
    base = np.clip(rng.integers(70, 110, (H, W, 1)) + np.array([8, 0, -10]) + rng.integers(-3, 4, (H, W, 3)), 0, 255).astype(np.int16)   # a brown scene

    def moss(img, rows=(190, 250), cols=(70, 170), colour=(70, 100, 50)):
        o = img.copy()
        o[rows[0]:rows[1], cols[0]:cols[1]] = np.clip(np.array(colour) + rng.integers(-4, 5, (rows[1] - rows[0], cols[1] - cols[0], 3)), 0, 255)
        return o

    noise = lambda img: np.clip(img + rng.integers(-1, 2, img.shape), 0, 255).astype(np.int16)
    gb, ga = base, moss(base)
    sb, sa = noise(base), noise(ga)
    lines, d = check_view("v", gb, ga, sb, sa, cfg, rule, "D1S1")
    print("\n".join("    | " + l[:250] for l in lines))
    expect("a true still (the game plus 1 level of noise): PASS", d["verdict"], "PASS")
    expect("   ... and it names the light each box gets", any("bark_: grey-lit in old growth" in l for l in lines) and any("ground_core_litter: colour-lit in old growth" in l for l in lines), True)
    expect("   ... and every line says how many dots it measured", all("measured" in l for l in lines if l.startswith("   box") or l.startswith("   frame")), True)
    lie = sa.copy()
    lie[120:180, 100:140] += 6                                      # the still's bark is 6 levels brighter (a coloured-light still)
    lines, d = check_view("v", gb, ga, sb, lie, cfg, rule, "D1S1")
    expect("a still whose bark is 6 levels off, green dots the same: FAIL (the box catches what the green count misses)", d["verdict"], "FAIL")
    expect("   ... the green count alone was within its mark", [l["verdict"] for l in d["lines"] if l["box"] == "frame"], ["within"])
    big = noise(moss(base, rows=(180, 260), cols=(60, 180)))        # the still draws a moss patch 1.6 times the game's
    lines, d = check_view("v", gb, ga, sb, big, cfg, rule, "D1S1")
    expect("a still with a moss patch 1.6 times the game's, same colour: FAIL on the green count", d["verdict"], "FAIL")
    flick = ga.copy()
    flick[30:100, 20:220] = np.clip(flick[30:100, 20:220] + rng.integers(-40, 41, (70, 200, 3)), 0, 255)   # the far backdrop flickers in the game
    lines, d = check_view("v", gb, flick, sb, sa, cfg, rule, "D1S1")
    expect("the far backdrop flickers between launches: still PASS, because it is masked", d["verdict"], "PASS")
    expect("   ... and the flicker is counted apart", d["backdrop_changed"] > 5000, True)
    nomask = dict(cfg, backdrop=[])
    lines, d2 = check_view("v", gb, flick, sb, sa, nomask, rule, "D1S1")
    expect("   ... control: without the mask the changed-dot count of the game grows", d2["changed"][0] > d["changed"][0] + 5000, True)
    lines, d = check_view("v", gb, gb, sb, sb, cfg, rule, "D1S1")
    expect("nothing changed (before twice): the green lines measure nothing, so no PASS", d["verdict"] != "PASS", True)
    onlygreen = dict(hud=cfg["hud"], backdrop=cfg["backdrop"], boxes=dict(moss=cfg["boxes"]["moss"]))
    lines, d = check_view("v", gb, gb, sb, sb, onlygreen, rule, "D1S1")
    expect("nothing changed and only green lines asked: NOTHING MEASURED", d["verdict"], "NOTHING MEASURED")
    lines, d = check_view("v", gb, ga, sb[:100], sa[:100], cfg, rule, "D1S1")
    expect("pictures of different sizes: NOTHING MEASURED", d["verdict"], "NOTHING MEASURED")
    tmp = tempfile.mkdtemp(prefix="forest-light-selftest-")
    try:
        paths = []
        for n, a in (("gb", gb), ("ga", ga), ("sb", sb), ("sa", sa)):
            p = os.path.join(tmp, n + ".png")
            Image.fromarray(a.astype(np.uint8)).save(p)
            paths.append(p)
        lines, res = run_pair("made-up pair from files", dict(v=tuple(paths)), allcfg, rule, "D1S1")
        expect("the same true pair read from picture files: PASS", [r["verdict"] for r in res], ["PASS"])
        lines, res = run_pair("made-up pair, one file gone", dict(v=(paths[0], paths[1], paths[2], os.path.join(tmp, "gone.png"))), allcfg, rule, "D1S1")
        expect("a missing still prints MISSING and does not pass", (any("MISSING" in l for l in lines), [r["verdict"] for r in res]), (True, ["MISSING"]))
        lines, res = run_pair("made-up pair, unknown view", dict(zz=tuple(paths)), allcfg, rule, "D1S1")
        expect("a view that is not in the boxes file: NOTHING MEASURED", [r["verdict"] for r in res], ["NOTHING MEASURED"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # W1135 (Sun 20 Dec 2026): old growth's logs are lit in colour too, where the forest file holds logs_tile. Bark stays grey.
    expect("the rule names a log colour-lit in new growth and in old growth (where the file holds logs_tile), and old-growth bark grey-lit",
           ("colour-lit" in light_of("logs", rule, "D1S2"), "colour-lit" in light_of("logs", rule, "D1S1") and "logs_tile" in light_of("logs", rule, "D1S1"),
            "grey-lit" in light_of("bark_G_PSME", rule, "D1S1")), (True, True, True))
    print("SELFTEST truth_check: %s" % ("PASS" if not fails else "FAIL: " + "; ".join(fails)))
    print(LR.GUARD.report())
    return 0 if not fails else 1


def main(argv):
    LR.settle(LR.take(argv, "--max-gb"))
    if "--selftest" in argv:
        sys.exit(selftest())
    board = os.path.abspath(os.path.join(HERE, "..", "..", ".."))                 # B, while the skill is a draft on the board
    root_b = LR.take(argv, "--b", os.environ.get("FOREST_LIGHT_B", board))
    root_g = LR.take(argv, "--g", os.environ.get("FOREST_LIGHT_G", os.path.abspath(os.path.join(root_b, "..", "..", ".."))))
    out_json = LR.take(argv, "--json")
    if "--golden" in argv:
        argv.remove("--golden")
        md = [a for a in argv if not a.startswith("--")]
        code, results = golden(md[0] if md else GOLDEN_MD, root_b, root_g)
        if out_json:
            json.dump(results, open(out_json, "w"), indent=1)
        print(LR.GUARD.report())
        sys.exit(code)
    boxes = LR.take(argv, "--boxes")
    view = LR.take(argv, "--view")
    repeat = LR.take(argv, "--repeat")
    files = [a for a in argv if not a.startswith("--")]
    if len(files) != 4 or not boxes or not view:
        sys.exit(__doc__)
    if not os.path.isfile(boxes):
        sys.exit("MISSING: no boxes file at %s" % boxes)
    cfg = read_golden(boxes) if boxes.endswith(".md") else json.load(open(boxes))      # the golden case page holds a boxes block too
    rule = LR.load_rule()
    lines, res = run_pair("truth check, view %s" % view, {view: tuple(files)}, cfg, rule, cfg.get("forest"), repeat)
    print("\n".join(lines))
    v = res[0]["verdict"]
    print("truth_check: 1 view, %d dots measured -> %s" % (res[0].get("dots", 0), v if v != "MISSING" else "FAIL (a still is MISSING)"))
    if out_json:
        json.dump(res, open(out_json, "w"), indent=1)
    print(LR.GUARD.report())
    sys.exit({"PASS": 0, "FAIL": 1, "MISSING": 1}.get(v, 2))


if __name__ == "__main__":
    main(sys.argv[1:])
