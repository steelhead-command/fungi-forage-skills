#!/usr/bin/env python3
"""light_levels.py - forest-light skill: how a forest's light pictures use their stored levels.

Read-only on the forest file. For each light picture, over the dots that hold light:
  - the stored brightness at the 5th, 25th, 50th, 75th and 95th dot in 100, and the levels the middle half spans
    (a flag under 20: blender-to-phone asks for more than about 20 brightness steps);
  - the mean colour and its strength, (highest - lowest) / highest of the mean: how coloured the light is;
  - the black share (dots that hold no light);
  - the colour a grey read would drop (mean and at the 95th dot), and the share of green dots: the picture's OWN
    numbers, which the lost-colour check (light_lint.py) holds a change against.

Brightness = 0.2126 R + 0.7152 G + 0.0722 B of the stored values: the one channel the game reads is the light's
brightness, not its red (RESULT-W1082.md line 334). Every sum is made in whole numbers (a single-precision sum over
16 million dots gave wrong means on 19 Dec: PLAN-light-skill-1219.md part 7, C12).

Use (plain python3, not `python3 -I`):
    python3 light_levels.py <forest file> [more] [--floor-colour off] [--rule <json>] [--json <file>]
    python3 light_levels.py --selftest

Exit: 0 measured (flags do not fail it), 2 NOTHING MEASURED, 3 the memory guard stopped it.
"""
import json, os, shutil, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import light_rule as LR


def levels(path, rule, floor="on"):
    """Returns (lines, data). One picture is unpacked at a time."""
    np, Image = LR.need_numpy()
    forest = LR.read_forest(path)
    rows, t = LR.classify(forest, rule, floor)
    cls = LR.picture_classes(rows)
    few = rule["pass_marks"]["few_steps_under"]
    out, pics, flags = [], [], 0
    out.append("== %s (%s), %s, sha256 %s. Floor colour %s." % (t["forest"], rule["forests"][t["forest"]]["name"], os.path.basename(forest["file"]), forest["sha256"][:12], floor))
    for name in LR.light_pictures(forest, rows):
        a, info = LR.open_rgb(forest["file"], name)
        dots = a.shape[0] * a.shape[1]
        held = a.max(axis=2) > 0
        v = a[held]
        del a, held
        m = LR.measure_dots(v, rule)
        del v
        c = (cls.get(name) or dict(cls="not read"))["cls"]
        base = os.path.basename(name)
        if m is None:
            out.append("   %-44s %-11s 0 dots hold light of %d -> NOTHING MEASURED" % (base, c, dots))
            pics.append(dict(name=name, cls=c, dots=dots, held=0))
            continue
        flag = ""
        if m["steps"] < few:
            flag = "   FLAG FEW STEPS (under %d)" % few
            flags += 1
        out.append("   %-44s %-11s %-4s black %5.1f%%  brightness at 5/25/50/75/95: %3.0f %3.0f %3.0f %3.0f %3.0f  middle half spans %4.1f levels (%d whole levels counting both ends)  "
                   "mean %5.1f %5.1f %5.1f  strength %.2f  a grey read drops %.1f on average, %.1f at the 95th dot  green dots %.1f%%  measured %d dots%s"
                   % (base, c, info["format"], 100.0 * (dots - m["n"]) / dots, *m["bw"], m["steps"], m["whole_levels"], *m["mean"], m["strength"], m["drop_mean"], m["drop_p95"], m["green"], m["n"], flag))
        pics.append(dict(name=name, cls=c, kind=info["format"], dots=dots, held=m["n"], black_share=(dots - m["n"]) / dots, **{k: m[k] for k in ("bw", "steps", "whole_levels", "mean", "strength", "drop_mean", "drop_p95", "green")}))
    n = sum(1 for p in pics if p["held"])
    if n == 0:
        out.append("   CHECK levels: 0 light pictures measured -> NOTHING MEASURED")
    else:
        out.append("   CHECK levels: %d light pictures measured, %d dots that hold light, %d flagged for few steps -> MEASURED" % (n, sum(p["held"] for p in pics), flags))
    return out, dict(forest=t["forest"], floor_colour=floor, pictures=pics, measured=n, flags=flags)


def selftest():
    np, Image = LR.need_numpy()
    rule = LR.load_rule()
    fails = []

    def expect(label, got, want):
        ok = got == want
        print("  %-84s %s (got %s, want %s)" % (label, "ok" if ok else "WRONG", got, want))
        if not ok:
            fails.append(label)

    tmp = tempfile.mkdtemp(prefix="forest-light-selftest-")
    try:
        # a ramp: 100 columns, brightness 1..100 on every channel, so the percentiles are known
        ramp = np.zeros((50, 200, 3), np.uint8)
        ramp[:, :100] = np.arange(1, 101, dtype=np.uint8)[None, :, None]          # the other 100 columns are empty
        flat = np.zeros((16, 16, 3), np.uint8)
        flat[:] = (51, 44, 34)                                                     # one warm colour: 0 steps
        big = np.zeros((4096, 4096, 3), np.uint8)
        big[:] = (201, 200, 199)                                                   # 16.7 million dots: the sum must be exact
        pics = {"0/ground_core_lm.png": Image.fromarray(ramp), "0/bark_lm.png": Image.fromarray(flat), "0/cards_lm.png": Image.fromarray(big),
                "0/c.png": Image.new("RGB", (8, 8), (90, 90, 90))}
        del big
        f = LR.make_forest(os.path.join(tmp, "a"), "oregon_D1S1_patch", [
            ("root/ground_core_litter/ground_core_litter_001", "0/c.png", "0/ground_core_lm.png"),
            ("root/bark_PSME/bark_PSME_001", "0/c.png", "0/bark_lm.png"),
            ("root/cards_leaf/cards_leaf_001", "0/c.png", "0/cards_lm.png")], pics)
        pics.clear()
        lines, d = levels(f, rule)
        print("\n".join(l[:250] for l in lines))
        by = {os.path.basename(p["name"]): p for p in d["pictures"]}
        r = by["ground_core_lm.png"]
        expect("ramp 1..100: half the dots are black", r["black_share"], 0.5)
        expect("ramp 1..100: the 50th dot in 100 is level 50.5", round(r["bw"][2], 2), 50.5)
        expect("ramp 1..100: the middle half spans 49.5 levels", round(r["steps"], 2), 49.5)
        expect("ramp 1..100: grey light, so a grey read drops 0 and the strength is 0", (round(r["drop_p95"], 3), round(r["strength"], 3)), (0.0, 0.0))
        b = by["bark_lm.png"]
        expect("one flat colour 51, 44, 34: strength of the mean (51 - 34) / 51 = 0.33", round(b["strength"], 2), 0.33)
        expect("one flat colour: 0 steps, and it is flagged FEW STEPS", (b["steps"], any("bark_lm.png" in l and "FLAG FEW STEPS" in l for l in lines)), (0.0, True))
        expect("one flat colour: a grey read drops max(|51-B|, |44-B|, |34-B|), B = 44.77", round(b["drop_p95"], 2), round(max(abs(51 - 44.7672), abs(34 - 44.7672)), 2))
        c = by["cards_lm.png"]
        expect("16.7 million dots of 201, 200, 199: the mean is exact", tuple(c["mean"]), (201.0, 200.0, 199.0))
        expect("3 light pictures measured", d["measured"], 3)
        g = LR.make_forest(os.path.join(tmp, "b"), "oregon_D1S1_patch", [("root/bark_PSME/bark_PSME_001", "0/c.png", "0/bark_lm.png")],
                           {"0/c.png": Image.new("RGB", (8, 8), (90, 90, 90)), "0/bark_lm.png": Image.new("RGB", (8, 8), (0, 0, 0))})
        lines, d = levels(g, rule)
        expect("a light picture that holds no light prints NOTHING MEASURED", any("NOTHING MEASURED" in l for l in lines) and d["measured"] == 0, True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST light_levels: %s" % ("PASS" if not fails else "FAIL: " + "; ".join(fails)))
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
    data, measured, flags = [], 0, 0
    for f in files:
        lines, d = levels(f, rule, floor)
        print("\n".join(lines))
        data.append(d)
        measured += d["measured"]
        flags += d["flags"]
    if out_json:
        json.dump(data, open(out_json, "w"), indent=1)
    print("light_levels: %d forest files, %d light pictures measured, %d flagged for few steps -> %s" % (len(files), measured, flags, "MEASURED" if measured else "NOTHING MEASURED"))
    print(LR.GUARD.report())
    sys.exit(0 if measured else 2)


if __name__ == "__main__":
    main(sys.argv[1:])
