#!/usr/bin/env python3
"""check_paths.py: does every path named in the six forest skills still exist?
  python3 -I check_paths.py [--branch ls/ground-13] [--plant]
Reads the .md files of the skill drafts. Looks up W/... and bare tools/, Art/, Kit/, FungiForage/, V5Rules/, FungiV5/, Audio/ paths on the branch, then on the side branches; B/... on the board;
G/... in the game's folder; references/ and scripts/ inside the skills. Names with < > or * are left out, { , } is written out. --plant adds a path that does not exist: it has to be RED.
Writes nothing. Lists only file names on the hub, never opens art."""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); B = os.path.dirname(os.path.dirname(ROOT)); G = os.path.dirname(os.path.dirname(os.path.dirname(B)))
HUB = "/Users/you/git/fungi-app.git"; a = sys.argv; BR = a[a.index("--branch") + 1] if "--branch" in a else "ls/ground-13"
SIDE = ["ls/forest-rebuild", "ls/real-feet", "ls/real-log-new-growth", "ls/no-doubles", "ls/bark-logs", "ls/candidate-9", "ls/candidate-10-stamp"]
SKILLS = ["new-forest", "forest-floor-facts", "forest-floor-build", "forest-wood", "forest-look", "forest-floor-check"]
TOP = "tools|Art|Kit|FungiForage|V5Rules|FungiV5|Audio|EngineLab"


def tree(b):
    out = subprocess.run(["git", "--git-dir=" + HUB, "ls-tree", "-r", "--name-only", b], capture_output=True, text=True)
    if out.returncode: print("no branch", b); return set()
    s = set(out.stdout.splitlines())
    for p in list(s):
        while "/" in p: p = p.rsplit("/", 1)[0]; s.add(p)
    return s


def spread(p):
    m = re.search(r"\{([^{}]*)\}", p)
    return [q for x in m[1].split(",") for q in spread(p[:m.start()] + x.strip() + p[m.end():])] if m else [p]


main = tree(BR); side = {b: tree(b) for b in SIDE}; miss = []; onside = {}; n = 0; seen = set()
pat = re.compile(r"(?<![\w./<>\-$])((?:(?:W|B|G)/)?(?:[\w.\-]+/|\{[\w.,\- ]+\}/)*(?:\{[\w.,\- ]+\}|[\w.\-]+)(?:\{[\w.,\- ]+\})?[\w.]*)")
for s in SKILLS:
    for d, _, fs in os.walk(os.path.join(ROOT, s)):
        for f in fs:
            if not f.endswith(".md"): continue
            t = open(os.path.join(d, f), encoding="utf-8").read()
            for m in pat.finditer(t):
                if t[m.end():m.end() + 1] in "<*$" and t[m.end():m.end() + 1]: continue
                for p in spread(m[1].rstrip(".,")):
                    p = p.rstrip("/")
                    if "/" not in p: continue
                    k = re.match(rf"(W|B|G)/(.+)|((?:{TOP})/.+)|((?:sheets|tasks)/.+)|((?:references|scripts|forests|golden)/.+)|((?:{'|'.join(SKILLS)})/.+)", p)
                    if not k: continue
                    key = (s if k[5] else "", p)
                    if key in seen: continue
                    seen.add(key); n += 1; w = f"{s}/{f}"
                    if k[1] == "B" or k[4]: ok = os.path.exists(os.path.join(B, k[2] or k[4]))
                    elif k[1] == "G": ok = os.path.exists(os.path.join(G, k[2]))
                    elif k[5]: ok = os.path.exists(os.path.join(ROOT, s, k[5]))
                    elif k[6]: ok = os.path.exists(os.path.join(ROOT, k[6]))
                    else:
                        q = k[2] or k[3]; ok = q in main
                        if not ok:
                            on = [b for b in SIDE if q in side[b]]
                            if on: onside[q] = on; ok = True
                            elif os.path.exists(os.path.join(B, q)): ok = True
                    if not ok: miss.append((p, w))
if "--plant" in a: miss.append(("tools/planted/does_not_exist.py", "planted")) if "tools/planted/does_not_exist.py" not in main else None
for q, b in sorted(onside.items()): print(f"side branch  {q}  ({', '.join(b[:3])})")
for p, w in miss: print(f"MISSING  {p}  named in {w}")
print(f"{n} paths looked up on {BR}, {len(onside)} only on side branches, {len(miss)} missing: {'RED' if miss else 'GREEN'}"); sys.exit(bool(miss))
