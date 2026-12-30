#!/usr/bin/env python3
"""check_pick.py: read one pick's tension log (EngineLab, -pickLog) and check the anticipation curve (V21).

Usage: python3 check_pick.py <pick_*.json | folder> [--cues stretch,shake,...] [--all]
A folder checks its newest log per style (or every log with --all). Exit 0 = every log passes.

Checks (pick-feel SKILL.md):
  1. touch to pop 0.8-1.5 s
  2. no jump over 0.15 tension between frames from the touch to the pop (the build-up; the release after the pop
     may drop at once: the critic's round 1 asked for every cue gone in 1-2 frames at the pop)
  3. a clear peak just before the pop: tension >= 0.95 in the 0.3 s before it, the pull's highest point,
     and down to <= 0.5 within 0.4 s after it
  4. every cue present: each cue moves during the pull and follows the tension (Pearson r >= 0.6 on |cue|) over the
     ramp (frames below 0.97, so the hush at the top, where the sound is ducked on purpose, does not count against it)
"""
import json, math, os, sys

DEFAULT_CUES = ["stretch", "shake", "pitch", "volume", "blur", "edges", "haptic", "rim"]  # rim: lookbook A, 6 Nov


def pearson(a, b):
    n = len(a)
    if n < 3:
        return float("nan")
    ma, mb = sum(a) / n, sum(b) / n
    va = sum((x - ma) ** 2 for x in a)
    vb = sum((y - mb) ** 2 for y in b)
    if va <= 1e-12 or vb <= 1e-12:
        return float("nan")
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb)


def check(path, cues):
    d = json.load(open(path))
    frames, events = d["frames"], {e["name"]: e["t"] for e in d["events"]}
    out, ok = [], True

    def line(passed, text):
        nonlocal ok
        ok &= passed
        out.append(("PASS " if passed else "FAIL ") + text)

    out.append(f"{os.path.basename(path)}: style {d['style']}, {len(frames)} frames, ended {d['ended']}")
    touch, pop = events.get("touch"), events.get("pop")
    if touch is None or pop is None:
        line(False, f"touch and pop events (have {sorted(events)})")
        return ok, out
    dt = pop - touch
    line(0.8 <= dt <= 1.5, f"touch to pop {dt:.2f} s (0.8-1.5)")

    build = [f for f in frames if f["t"] <= pop]
    ts = [f["cues"]["tension"] for f in build]
    jumps = [abs(b - a) for a, b in zip(ts, ts[1:])]
    big = max(jumps) if jumps else 0
    at = build[jumps.index(big) + 1]["t"] if jumps else 0
    line(big <= 0.15, f"largest frame jump touch to pop {big:.3f} at {at:.2f} s (<= 0.15)")

    pull = [f for f in frames if f["t"] <= pop]
    before = [f["cues"]["tension"] for f in frames if pop - 0.3 <= f["t"] <= pop]
    after = [f["cues"]["tension"] for f in frames if pop + 0.4 - 1e-6 <= f["t"] <= pop + 0.45]
    peak = max(before) if before else 0
    top = max(f["cues"]["tension"] for f in pull) if pull else 0
    fall = after[0] if after else (frames[-1]["cues"]["tension"] if frames[-1]["t"] > pop else None)
    clear = peak >= 0.95 and peak >= top - 1e-9 and (fall is None or fall <= 0.5)
    line(clear, f"peak {peak:.2f} in the 0.3 s before the pop (pull max {top:.2f}), "
                f"{'no frames after' if fall is None else f'{fall:.2f}'} at pop+0.4 s (<= 0.5)")

    ramp = [f for f in pull if f["cues"]["tension"] < 0.97]
    tens = [f["cues"]["tension"] for f in ramp]
    for c in cues:
        vals = [abs(f["cues"].get(c, float("nan"))) for f in ramp]
        if not ramp or any(math.isnan(v) for v in vals):
            line(False, f"cue {c}: not in the log")
            continue
        span = max(vals) - min(vals)
        r = pearson(tens, vals)
        line(span > 1e-3 and r >= 0.6, f"cue {c}: moves {min(vals):.3f}->{max(vals):.3f}, follows tension r={r:.2f} (>= 0.6)")
    return ok, out


def main(argv):
    cues, every, paths = DEFAULT_CUES, False, []
    i = 0
    while i < len(argv):
        if argv[i] == "--cues":
            cues = argv[i + 1].split(","); i += 2; continue
        if argv[i] == "--all":
            every = True; i += 1; continue
        paths.append(argv[i]); i += 1
    if not paths:
        print(__doc__); return 2
    files = []
    for p in paths:
        if os.path.isdir(p):
            logs = sorted(f for f in os.listdir(p) if f.startswith("pick_") and f.endswith(".json"))
            if not every:
                newest = {}
                for f in logs:
                    newest[f.split("_")[1]] = f   # pick_<style>_<ms>.json, sorted so the last is the newest
                logs = sorted(newest.values())
            files += [os.path.join(p, f) for f in logs]
        else:
            files.append(p)
    all_ok = True
    for f in files:
        ok, out = check(f, cues)
        all_ok &= ok
        print("\n".join(out))
        print("RESULT", "PASS" if ok else "FAIL", "\n")
    return 0 if all_ok and files else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
