#!/usr/bin/env python3
"""light_lint.py - forest-light skill: the lost-colour check.

"A tint painted into a light picture the game reads as grey is refused."

Read-only on both forest files. It holds a changed forest file (after) against the one it came from (before), and for
each light picture that changed asks the rule (light_rule.py): does the game read this picture in colour, or as one
channel of grey? In a grey-read picture any colour is thrown away by the game, so a tint painted there is lost.

For each changed light picture it prints:
  - read as colour or grey, and by which pieces;
  - how many dots were written into room that was EMPTY before, and how many over dots that already held light
    (a plain before/after count cannot judge a tint: both moss rounds of 19 Dec wrote only into empty room);
  - the colour a grey read would drop from the new dots (at the 95th dot in 100), against the picture's own;
  - the share of green dots among the new dots (green = G over 1.04 R and over 1.15 B), against the picture's own;
  - for dots over held light: whether the dropped colour rose (a plain darkening keeps the cast);
  - brighter dots and new black dots.
A light picture whose SIZE changed cannot be held dot against dot. It is measured as a whole picture: every dot that
holds light after, against the picture's own numbers before, with the marks of the new-dots check (W1114's case,
2048 to 3584, was flagged and left unmeasured until Sun 20 Dec 2026).
Then PASS, LOST COLOUR or NOTHING MEASURED.

Pass marks [p] (light_rule.json, from numbers seen on 19 Dec; the improve loop never changes them):
  new dots in empty room:  dropped colour at the 95th dot <= the picture's own + 2 levels, and green dots <= own share + 5 points;
  dots over held light:    dropped colour at the 95th dot does not rise by more than 1 level.

THIS CHECK REPORTS AND FLAGS. When another card uses it, LOST COLOUR is reported to the front desk; it does not stop
that card by itself. It becomes a hard stop only after its pass marks have held on two more deliveries (front desk,
Sat 19 Dec 2026, V362).

It holds one light picture at a time: that picture's before copy and after copy (it has to compare them dot for dot),
then lets both go before the next.

Use (plain python3, not `python3 -I`; MacBook only: the mini's Pythons lack numpy or PIL):
    python3 light_lint.py <before forest file> <after forest file> [--floor-colour off] [--rule <json>] [--json <file>]
    python3 light_lint.py --selftest

Exit: 0 PASS, 1 LOST COLOUR, 2 NOTHING MEASURED or a wrong call, 3 the memory guard stopped it.
"""
import json, os, shutil, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import light_rule as LR

FLAG_NOTE = ("This check reports and flags. It does not stop a card by itself; it becomes a hard stop only after its pass marks "
             "have held on two more deliveries (front desk, V362). Report LOST COLOUR to the front desk before any Simulator time.")


def lint(before, after, rule, floor="on"):
    """Returns (lines, data). data['verdict'] is PASS, LOST COLOUR or NOTHING MEASURED."""
    np, Image = LR.need_numpy()
    marks = rule["pass_marks"]
    b = rule["brightness"]
    wr, wg, wb = int(round(b["r"] * 10000)), int(round(b["g"] * 10000)), int(round(b["b"] * 10000))
    A, B = LR.read_forest(before), LR.read_forest(after)
    out = []
    if A["id"] != B["id"]:
        out.append("NOTHING MEASURED: the two files are not the same forest (%s and %s)" % (A["id"], B["id"]))
        return out, dict(verdict="NOTHING MEASURED", pictures=[])
    rows_a, ta = LR.classify(A, rule, floor)
    rows_b, tb = LR.classify(B, rule, floor)
    cls_a, cls_b = LR.picture_classes(rows_a), LR.picture_classes(rows_b)
    names_a = {LR.stem(n): n for n in LR.light_pictures(A, rows_a)}
    names_b = {LR.stem(n): n for n in LR.light_pictures(B, rows_b)}
    out.append("== lost-colour check, %s (%s), Floor colour %s" % (tb["forest"], rule["forests"][tb["forest"]]["name"], floor))
    out.append("   before: %s  sha256 %s" % (A["file"], A["sha256"][:12]))
    out.append("   after:  %s  sha256 %s" % (B["file"], B["sha256"][:12]))
    if (ta["slots"], ta["maps"]) != (tb["slots"], tb["maps"]) or ta["pieces"] != tb["pieces"]:
        out.append("   FLAG the rule reads the two files differently: before %d pieces, %d colour slots, %d light maps; after %d, %d, %d (run light_rule.py on both)"
                   % (ta["pieces"], ta["slots"], ta["maps"], tb["pieces"], tb["slots"], tb["maps"]))
    pics, same = [], 0
    for s in sorted(set(names_a) | set(names_b)):
        na, nb = names_a.get(s), names_b.get(s)
        if na is None or nb is None:
            out.append("   %-28s FLAG %s: not measured dot for dot (run light_budget.py: the light memory changes)" % (s, "a NEW light picture" if na is None else "a light picture was TAKEN OUT"))
            pics.append(dict(name=s, verdict="FLAG", why="new" if na is None else "gone", measured=0))
            continue
        da, db = LR.picture_bytes(A["file"], na), LR.picture_bytes(B["file"], nb)
        if da == db:
            same += 1
            del da, db
            continue
        del da, db
        c = (cls_b.get(nb) or dict(cls="not read", colour=[], grey=[]))
        ca = (cls_a.get(na) or dict(cls="not read"))["cls"]
        a, ia = LR.open_rgb(A["file"], na)
        bb, ib = LR.open_rgb(B["file"], nb)
        base = os.path.basename(nb)
        read_as = {"colour-read": "COLOUR", "grey-read": "GREY (one channel)", "both": "BOTH colour and grey", "not read": "nothing (no piece is wired to it)"}[c["cls"]]
        was = "" if ca == c["cls"] else "   FLAG: before it was %s" % ca
        readers = "; ".join(x for x in ("colour: " + ", ".join(sorted(set(c["colour"]))) if c["colour"] else "", "grey: " + ", ".join(sorted(set(c["grey"]))) if c["grey"] else "") if x)
        if a.shape != bb.shape:
            # The picture changed size (W1114: 2048 to 3584), so no dot can be held against the dot it was. A resize writes
            # every dot again, so every dot that holds light after is measured as a newly written dot, against the picture's
            # own numbers before, with the marks of the new-dots check. It was flagged and left unmeasured before this fix.
            held_a, held_b = a.max(axis=2) > 0, bb.max(axis=2) > 0
            own = LR.measure_dots(a[held_a], rule)
            new = LR.measure_dots(bb[held_b], rule)
            measured = int(held_b.sum())
            del a, bb, held_a, held_b
            LR.GUARD.check()
            out.append("   %s (%s): its size changed (%dx%d to %dx%d), so it is measured as a whole picture, not dot for dot. The game reads it as %s%s"
                       % (base, ib["format"], ia["size"][0], ia["size"][1], ib["size"][0], ib["size"][1], read_as, was))
            out.append("      read by %s" % (readers[:400] or "no piece"))
            if own:
                out.append("      the picture's own (before, %d dots that hold light): a grey read drops %.1f levels at the 95th dot (%.1f on average); green dots %.1f %%"
                           % (own["n"], own["drop_p95"], own["drop_mean"], own["green"]))
            ok = True
            if new:
                lim_d = (own["drop_p95"] if own else 0.0) + marks["new_dots_dropped_p95_over_own"]
                lim_g = (own["green"] if own else 0.0) + marks["new_dots_green_points_over_own"]
                ok = new["drop_p95"] <= lim_d and new["green"] <= lim_g
                out.append("      every dot that holds light after the resize (%d measured): mean colour %.1f %.1f %.1f; a grey read drops %.1f levels at the 95th dot (%.1f on average), mark %.1f; green dots %.1f %%, mark %.1f %%  -> %s"
                           % (new["n"], *new["mean"], new["drop_p95"], new["drop_mean"], lim_d, new["green"], lim_g, "within the marks" if ok else "OVER THE MARK"))
            out.append("      not counted for a resized picture: brighter dots and new black dots (read light_levels.py); its light memory changes with its size (run light_budget.py)")
            if measured == 0:
                verdict = "NOTHING MEASURED"
                out.append("      -> NOTHING MEASURED: the resized picture holds no light (0 dots)")
            elif c["cls"] == "colour-read":
                verdict = "PASS"
                out.append("      -> PASS (%d dots measured): the game reads this picture in colour, so a tint here is drawn. The numbers above are for the record." % measured)
            elif c["cls"] == "not read":
                verdict = "NOTHING MEASURED"
                out.append("      -> NOTHING MEASURED for the game: no piece is wired to this picture, so the change is not drawn (%d dots hold light)" % measured)
            elif ok:
                verdict = "PASS"
                out.append("      -> PASS (%d dots measured): grey only by the whole picture's numbers. No tint the game would drop." % measured)
            else:
                verdict = "LOST COLOUR"
                out.append("      -> LOST COLOUR (%d dots measured): the game reads this picture as grey and throws this colour away. Put the colour into the piece's colour picture or onto its own faces, or have the game read this picture in colour (recipe R6, a held code card); the light may only go darker or lighter (recipe R3)." % measured)
            pics.append(dict(name=s, file=nb, cls=c["cls"], verdict=verdict, why="size", measured=measured, size_before=list(ia["size"]), size_after=list(ib["size"]), own=own, new=new))
            continue
        ch = (a != bb).any(axis=2)
        held = a.max(axis=2) > 0
        n_ch, n_new, n_over = int(ch.sum()), int((ch & ~held).sum()), int((ch & held).sum())
        new_black = int((held & (bb.max(axis=2) == 0)).sum())
        own = LR.measure_dots(a[held], rule)
        new = LR.measure_dots(bb[ch & ~held], rule)
        over_mask = ch & held
        ob = LR.measure_dots(a[over_mask], rule)
        oa = LR.measure_dots(bb[over_mask], rule)
        brighter = brighter_any = 0
        if n_over:
            va, vb = a[over_mask].astype(np.int32), bb[over_mask].astype(np.int32)
            d = (vb[:, 0] * wr + vb[:, 1] * wg + vb[:, 2] * wb) - (va[:, 0] * wr + va[:, 1] * wg + va[:, 2] * wb)
            brighter = int((d > marks["brighter_by_over"] * 10000).sum())
            brighter_any = int((d > 0).sum())
            del va, vb, d
        del a, bb, ch, held, over_mask
        LR.GUARD.check()
        out.append("   %s (%s, %dx%d): the game reads it as %s%s" % (base, ib["format"], ib["size"][0], ib["size"][1], read_as, was))
        out.append("      read by %s" % (readers[:400] or "no piece"))
        out.append("      dots that differ: %d. Written into room that was empty before: %d. Over dots that held light: %d." % (n_ch, n_new, n_over))
        if own:
            out.append("      the picture's own (before, %d dots that hold light): a grey read drops %.1f levels at the 95th dot (%.1f on average); green dots %.1f %%"
                       % (own["n"], own["drop_p95"], own["drop_mean"], own["green"]))
        checks = []
        if new:
            lim_d = (own["drop_p95"] if own else 0.0) + marks["new_dots_dropped_p95_over_own"]
            lim_g = (own["green"] if own else 0.0) + marks["new_dots_green_points_over_own"]
            ok = new["drop_p95"] <= lim_d and new["green"] <= lim_g
            out.append("      new dots in empty room (%d measured): mean colour %.1f %.1f %.1f; a grey read drops %.1f levels at the 95th dot (%.1f on average), mark %.1f; green dots %.1f %%, mark %.1f %%  -> %s"
                       % (new["n"], *new["mean"], new["drop_p95"], new["drop_mean"], lim_d, new["green"], lim_g, "within the marks" if ok else "OVER THE MARK"))
            checks.append(ok)
        if oa:
            rise = oa["drop_p95"] - ob["drop_p95"]
            ok = rise <= marks["held_dots_dropped_p95_rise"]
            out.append("      dots over held light (%d measured): dropped colour at the 95th dot %.1f before, %.1f after (rise %+.1f, mark +%.1f); brightness %.1f before, %.1f after; brighter by over %d levels: %d (brighter at all: %d)  -> %s"
                       % (oa["n"], ob["drop_p95"], oa["drop_p95"], rise, marks["held_dots_dropped_p95_rise"], ob["bw_mean"], oa["bw_mean"], marks["brighter_by_over"], brighter, brighter_any, "within the mark" if ok else "OVER THE MARK"))
            checks.append(ok)
        out.append("      new black dots (held light before, black after): %d" % new_black)
        measured = n_new + n_over
        if measured == 0:
            verdict = "NOTHING MEASURED"
            out.append("      -> NOTHING MEASURED: the file was stored again but 0 dots differ")
        elif c["cls"] == "colour-read":
            verdict = "PASS"
            out.append("      -> PASS (%d dots measured): the game reads this picture in colour, so a tint here is drawn. The numbers above are for the record." % measured)
        elif c["cls"] == "not read":
            verdict = "NOTHING MEASURED"
            out.append("      -> NOTHING MEASURED for the game: no piece is wired to this picture, so the change is not drawn (%d dots differ)" % measured)
        elif all(checks):
            verdict = "PASS"
            out.append("      -> PASS (%d dots measured): grey only. Lighter or darker, no tint the game would drop." % measured)
        else:
            verdict = "LOST COLOUR"
            out.append("      -> LOST COLOUR (%d dots measured): the game reads this picture as grey and throws this colour away. Put the colour into the piece's colour picture or onto its own faces; the light may only go darker or lighter (recipe R3)." % measured)
        pics.append(dict(name=s, file=nb, cls=c["cls"], verdict=verdict, measured=measured, differ=n_ch, new_dots=n_new, over_dots=n_over, new_black=new_black,
                         brighter_over_mark=brighter, brighter_any=brighter_any, own=own, new=new, over_before=ob, over_after=oa))
    verdicts = [p["verdict"] for p in pics]
    total = sum(p["measured"] for p in pics)
    changed = len(pics)
    if "LOST COLOUR" in verdicts:
        word = "LOST COLOUR"
    elif "PASS" in verdicts:
        word = "PASS"
    else:
        word = "NOTHING MEASURED"
    flags = verdicts.count("FLAG")
    out.append("   light pictures: %d the same byte for byte, %d changed. Dots measured: %d.%s" % (same, changed, total, " %d flagged and not measured." % flags if flags else ""))
    if word == "NOTHING MEASURED":
        out.append("light_lint: 0 dots measured in %d changed light pictures -> NOTHING MEASURED (not a pass)" % changed)
    else:
        out.append("light_lint: %d changed light pictures, %d dots measured -> %s" % (changed, total, word))
    out.append("   " + FLAG_NOTE)
    return out, dict(verdict=word, forest=tb["forest"], floor_colour=floor, before=A["file"], before_sha256=A["sha256"], after=B["file"], after_sha256=B["sha256"],
                     pictures=pics, same=same, measured=total)


def selftest():
    np, Image = LR.need_numpy()
    rule = LR.load_rule()
    fails = []
    rng = np.random.default_rng(1124)

    def expect(label, got, want):
        ok = got == want
        print("  %-92s %s (got %s, want %s)" % (label, "ok" if ok else "WRONG", got, want))
        if not ok:
            fails.append(label)

    tmp = tempfile.mkdtemp(prefix="forest-light-selftest-")
    try:
        # made-up light pictures 96 x 96: the left half holds a bluish near-neutral light, the right half is empty room
        def cast(h, w):
            g = rng.integers(40, 90, (h, w, 1))
            return np.clip(np.concatenate([g - 3, g + 1, g + 4], axis=2) + rng.integers(-2, 3, (h, w, 3)), 1, 255).astype(np.uint8)

        bark = np.zeros((96, 96, 3), np.uint8)
        bark[:, :48] = cast(96, 48)
        floor = np.clip(cast(96, 96).astype(int) + (12, 2, -8), 1, 255).astype(np.uint8)
        col = Image.new("RGB", (8, 8), (90, 90, 90))
        n = [0]

        def forest(fid, bark_px, floor_px, cards_px=None):
            n[0] += 1
            pics = {"0/bark_lm.png": Image.fromarray(bark_px), "0/ground_core_lm.png": Image.fromarray(floor_px), "0/c.png": col}
            pieces = [("root/ground_core_litter/ground_core_litter_001", "0/c.png", "0/ground_core_lm.png"),
                      ("root/bark_PSME/bark_PSME_001", "0/c.png", "0/bark_lm.png")]
            if cards_px is not None:
                pics["0/cards_lm.png"] = Image.fromarray(cards_px)
                pieces.append(("root/cards_leaf/cards_leaf_001", "0/c.png", "0/cards_lm.png"))
            return LR.make_forest(os.path.join(tmp, "f%d" % n[0]), "oregon_%s_patch" % fid, pieces, pics)

        base = forest("D1S1", bark, floor)

        def run(label, after, want, fid_base=base, show=False):
            lines, d = lint(fid_base, after, rule)
            if show:
                print("\n".join("    | " + l[:230] for l in lines))
            expect(label, d["verdict"], want)
            return lines, d

        moss = bark.copy()
        moss[10:60, 50:90] = np.clip(np.array([38, 86, 30]) + rng.integers(-6, 7, (50, 40, 3)), 1, 255)     # green paint in empty room
        lines, d = run("green moss painted into empty room of the bark light (grey-read): refused", forest("D1S1", moss, floor), "LOST COLOUR", show=True)
        expect("   ... and it counts the dots: 2000 new dots in empty room, 0 over held light", (d["pictures"][0]["new_dots"], d["pictures"][0]["over_dots"]), (2000, 0))
        expect("   ... and its print says it reports and flags", any("reports and flags" in l for l in lines), True)
        grey = bark.copy()
        grey[10:60, 50:90] = cast(50, 40)                                                                    # the picture's own cast in empty room
        run("light of the picture's own cast painted into empty room of the bark light: passes", forest("D1S1", grey, floor), "PASS")
        dark = bark.copy()
        dark[:, :48] = np.maximum(1, np.round(bark[:, :48] * 0.7)).astype(np.uint8)                          # a plain darkening
        lines, d = run("bark light darkened to 0.7 over held dots: passes, grey only", forest("D1S1", dark, floor), "PASS")
        expect("   ... and it says grey only", any("grey only" in l for l in lines), True)
        expect("   ... and 0 dots are brighter", d["pictures"][0]["brighter_any"], 0)
        tint = bark.copy()
        tint[20:40, 0:40, 1] = np.minimum(255, tint[20:40, 0:40, 1].astype(int) + 30)                        # green pushed up over held light
        run("a green tint over dots that already held bark light: refused", forest("D1S1", tint, floor), "LOST COLOUR")
        fl = floor.copy()
        fl[10:60, 10:60] = np.clip(np.array([38, 86, 30]) + rng.integers(-6, 7, (50, 50, 3)), 1, 255)
        lines, d = run("the same green painted into the floor light (colour-read): passes", forest("D1S1", bark, fl), "PASS")
        expect("   ... and it names the picture colour-read", d["pictures"][0]["cls"], "colour-read")
        lines, d = lint(base, base, rule)
        expect("the same file twice: NOTHING MEASURED, never PASS", d["verdict"], "NOTHING MEASURED")
        # the rule is per forest: the cards' light is colour-read in old growth and grey-read in new growth
        cards = np.zeros((96, 96, 3), np.uint8)
        cards[:, :48] = cast(96, 48)
        cmoss = cards.copy()
        cmoss[10:60, 50:90] = np.clip(np.array([38, 86, 30]) + rng.integers(-6, 7, (50, 40, 3)), 1, 255)
        o1, o2 = forest("D1S1", bark, floor, cards), forest("D1S1", bark, floor, cmoss)
        n1, n2 = forest("D1S2", bark, floor, cards), forest("D1S2", bark, floor, cmoss)
        run("green in the cards' light, old growth (cards colour-read there): passes", o2, "PASS", o1)
        run("the same green in the cards' light, new growth (cards grey-read there): refused", n2, "LOST COLOUR", n1)
        lines, d = lint(o1, n1, rule)
        expect("two different forests: NOTHING MEASURED", d["verdict"], "NOTHING MEASURED")
        # W1114: a light picture that changed size was flagged and NOT measured (2048 to 3584: NOTHING MEASURED). It is
        # measured as a whole picture now: every dot that holds light after, against the picture's own before.
        def twice(px):
            return np.repeat(np.repeat(px, 2, axis=0), 2, axis=1)

        big_moss = twice(bark)
        big_moss[20:120, 0:90] = np.clip(np.array([38, 86, 30]) + rng.integers(-6, 7, (100, 90, 3)), 1, 255)   # a resize that also brings green
        lines, d = run("the bark light (grey-read) made twice the size AND tinted green: refused, not left unmeasured", forest("D1S1", big_moss, floor), "LOST COLOUR", show=True)
        expect("   ... and it says how many dots it measured (every dot that holds light after: 96 x 192 = 18432)", d["pictures"][0]["measured"], 18432)
        expect("   ... and its print names the size change", any("its size changed" in l and "96x96 to 192x192" in l for l in lines), True)
        run("the bark light made twice the size with its own cast only: passes, measured", forest("D1S1", twice(bark), floor), "PASS")
        big_fl = twice(floor)
        big_fl[20:120, 20:120] = np.clip(np.array([38, 86, 30]) + rng.integers(-6, 7, (100, 100, 3)), 1, 255)
        lines, d = run("the floor light (colour-read) made twice the size and tinted green: passes, measured", forest("D1S1", bark, big_fl), "PASS")
        expect("   ... and 36864 dots are measured, never 0", d["pictures"][0]["measured"], 36864)
        run("a resized light picture that holds no light at all: NOTHING MEASURED, never PASS", forest("D1S1", np.zeros((192, 192, 3), np.uint8), floor), "NOTHING MEASURED")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST light_lint: %s" % ("PASS" if not fails else "FAIL: " + "; ".join(fails)))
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
    if len(files) != 2:
        sys.exit(__doc__)
    lines, d = lint(files[0], files[1], rule, floor)
    print("\n".join(lines))
    if out_json:
        json.dump(d, open(out_json, "w"), indent=1)
    print(LR.GUARD.report())
    sys.exit({"PASS": 0, "LOST COLOUR": 1}.get(d["verdict"], 2))


if __name__ == "__main__":
    main(sys.argv[1:])
