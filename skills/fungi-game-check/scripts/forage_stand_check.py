#!/usr/bin/env python3
"""W280 forage stand check [p name]: is one Fungi Forage stand folder ready for the app?

Usage: python3 forage_stand_check.py <stand folder> <species id> [<species id> ...] [--max-finds N]
  e.g. python3 forage_stand_check.py FungiV5/Resources/fern_try/oregon_D1S1 pacific_golden_chanterelle white_chanterelle blue_chanterelle

Reads the folder only; it never writes, bakes, builds or launches anything. Checks, each printed PASS or FAIL:
  1. scene    contracts/check_scene.py (the board's scene check) passes on the folder's <stand>_scene.json
  2. files    every find has its two files (file, stub_file) in the folder and a break (x y z nx ny nz)
  3. spots    every find's spot is in the folder's spots file, or is its own find position (find_position.id == spot)
  4. count    there are at most 16 finds [p] (the cap of the W280 plan's section 4.3)
  5. species  the set of find species equals the species ids given on the command line
Exit 0 when all pass, 1 on any FAIL, 2 on a usage error.
check_scene.py is found from $FSC_CHECK_SCENE, else the first handoff/v5/board/contracts/check_scene.py in this
script's folder or any folder above it (the board worktree sits beside the game worktrees).
"""
import glob, json, os, subprocess, sys

MAX_FINDS = 16   # [p] W280: the cap of section 4.3


def find_check_scene():
    env = os.environ.get("FSC_CHECK_SCENE")
    if env:
        return env
    d = os.path.dirname(os.path.abspath(__file__))
    while True:
        c = os.path.join(d, "handoff", "v5", "board", "contracts", "check_scene.py")
        if os.path.exists(c):
            return c
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def main(argv):
    args, max_finds = [], MAX_FINDS
    i = 0
    while i < len(argv):
        if argv[i] == "--max-finds" and i + 1 < len(argv):
            max_finds = int(argv[i + 1]); i += 2; continue
        args.append(argv[i]); i += 1
    if len(args) < 2:
        print(__doc__); return 2
    folder, want = args[0], set(args[1:])
    scenes = sorted(glob.glob(os.path.join(folder, "*_scene.json")))
    if len(scenes) != 1:
        print(f"FAIL folder: expected one *_scene.json in {folder}, found {len(scenes)}"); return 1
    scene = scenes[0]
    d = json.load(open(scene))
    finds = d.get("finds") or []
    print(f"forage_stand_check {os.path.abspath(folder)}")
    print(f"  scene file {os.path.basename(scene)}, {len(finds)} finds, asked for species {sorted(want)}")
    fails = []

    # 1. the board's scene check
    cs = find_check_scene()
    if not cs:
        fails.append("scene"); print("FAIL scene: check_scene.py not found (set FSC_CHECK_SCENE)")
    else:
        r = subprocess.run([sys.executable, cs, scene], capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip()
        if r.returncode == 0:
            print(f"PASS scene: check_scene.py says {out}")
        else:
            fails.append("scene"); print("FAIL scene: check_scene.py says\n    " + out.replace("\n", "\n    "))

    # 2. every find has its two files and a break
    bad = []
    for k, f in enumerate(finds):
        for key in ("file", "stub_file"):
            if not f.get(key) or not os.path.exists(os.path.join(folder, f[key])):
                bad.append(f"finds[{k}] {key} missing ({f.get(key)})")
        br = f.get("break") or {}
        if not all(c in br for c in ("x", "y", "z", "nx", "ny", "nz")):
            bad.append(f"finds[{k}] break needs x y z nx ny nz")
    if bad:
        fails.append("files"); print("FAIL files: " + "; ".join(bad))
    else:
        print(f"PASS files: {len(finds)} finds, each with its part, its stub and a break")

    # 3. every find's spot is in the spots file or is its own find position
    spot_ids = set()
    sf = d.get("spots_file")
    if sf and os.path.exists(os.path.join(folder, sf)):
        spot_ids = {s.get("id") for s in json.load(open(os.path.join(folder, sf))).get("spots", [])}
    bad, own, listed = [], 0, 0
    for k, f in enumerate(finds):
        sp = f.get("spot")
        if sp and sp in spot_ids:
            listed += 1
        elif sp and (f.get("find_position") or {}).get("id") == sp:
            own += 1
        else:
            bad.append(f"finds[{k}] spot {sp!r} not in {sf} and not its own find position")
    if bad:
        fails.append("spots"); print("FAIL spots: " + "; ".join(bad))
    else:
        print(f"PASS spots: {listed} in {sf}, {own} their own find position")

    # 4. the cap
    if len(finds) > max_finds:
        fails.append("count"); print(f"FAIL count: {len(finds)} finds > {max_finds} [p]")
    else:
        print(f"PASS count: {len(finds)} finds <= {max_finds} [p]")

    # 5. the species set
    have = {f.get("species") for f in finds}
    per = {s: sum(1 for f in finds if f.get("species") == s) for s in sorted(have, key=str)}
    if have != want:
        fails.append("species")
        print(f"FAIL species: the stand holds {per}; missing {sorted(want - have)}, not asked for {sorted(have - want, key=str)}")
    else:
        print(f"PASS species: {per}")

    print(f"forage_stand_check: {'PASS' if not fails else 'FAIL (' + ', '.join(fails) + ')'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
