#!/bin/zsh
# shade_parity.zsh - ground-shadows skill, checks 5 to 7: nothing but the shade changed.
#
# Two ways to use it.
#
#   shade_parity.zsh pictures <frozen forest file> <its sha256 at the freeze> <proof.json> <numbers.json> [<folder to search> ...]
#       For a PICTURES-ONLY job (nothing saved before Luke's go). Passes when:
#         1. the frozen forest file still has the sha256 it had at the freeze (the input was never written to);
#         2. inside Blender, at every strength, 0 dots changed outside the mask and 0 dots differ from what
#            shade_apply.py works out; "off" changed 0 dots; the pictures were put back exactly (proof.json,
#            written by shade_stills.py);
#         3. in the numbers run, at every strength, 0 dots changed outside the mask, 0 dots got brighter and
#            the count of black dots did not rise (numbers.json, written by shade_apply.py numbers);
#         4. the folders named (the job's OUTPUT folders: stills, mask, sheet) hold no light picture and no forest file at all.
#       Caps: no shape and no picture is added by a shade, so triangles and picture memory are the input's; it prints them.
#
#   shade_parity.zsh file <old forest file> <new forest file> <same_usd.py> [<changed picture> ...]
#       For a HELD job that saved a shaded forest file (after Luke's go). Passes when the same files are inside in
#       the same order, stored the way a forest file must be (plain, each on a 64-byte line); exactly the named
#       pictures differ and each kept its size; every mesh is the same (same_usd.py, under Blender's own Python).
#       With no picture named it is the "off" check: the new forest file must be the old one byte for byte.
#       First run on a real job: W1064, Sat 19 Dec.
#
#   shade_parity.zsh stills <stills drawn from the saved file> <stills with the shade in memory> <strength> [<cap>]
#       Holds <view>-off.png of the first folder (drawn from the saved forest file, nothing added in memory)
#       against <view>-<strength>.png of the second (the stills Luke saw). Says how close. Fails when over
#       0.1 % [p] of a still's dots differ by more than 8 levels of 255.
#
# Prints PARITY PASS or PARITY FAIL and exits 0 or 1.
set -u
mode=${1:-}
fail=0
say() { print -r -- "$1"; }
bad() { print -r -- "  FAIL: $1"; fail=1; }

if [[ $mode == pictures ]]; then
  [[ $# -ge 5 ]] || { say "use: shade_parity.zsh pictures <frozen forest file> <sha256> <proof.json> <numbers.json> [folders]"; exit 2; }
  forest=$2; want=$3; proof=$4; numbers=$5; shift 5
  got=$(shasum -a 256 "$forest" | cut -d' ' -f1)
  if [[ $got == $want ]]; then say "1. frozen input unchanged: sha256 ${got[1,12]}..., $(stat -f %z "$forest") bytes"; else bad "the frozen input's sha256 is $got, it was $want"; fi
  python3 - "$proof" "$numbers" <<'EOF' || fail=1
import json, sys
proof, numbers = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
ok = True
def bad(msg):
    global ok
    ok = False
    print("  FAIL: " + msg)
n = 0
for s, pics in proof["strengths"].items():
    for f, r in pics.items():
        n += 1
        if r["dots_changed_outside_the_mask"]: bad("%s %s: %d dots changed outside the mask in Blender" % (s, f, r["dots_changed_outside_the_mask"]))
        if r["dots_where_blender_differs_from_shade_apply"]: bad("%s %s: Blender holds %d dots that differ from shade_apply" % (s, f, r["dots_where_blender_differs_from_shade_apply"]))
        if s == "off" and r["dots_changed_in_memory"]: bad("off changed %d dots of %s" % (r["dots_changed_in_memory"], f))
        if s != "off" and not r["dots_changed_in_memory"]: bad("%s changed no dot of %s: the shade was not drawn" % (s, f))
if not all(proof.get("put_back", {}).values()) or not proof.get("put_back"): bad("the pictures were not put back exactly")
print("2. in Blender: %d strength x picture checks; changed outside the mask 0, differing from shade_apply 0, put back exactly: %s" % (n, "yes" if ok else "NO"))
ok2 = ok
for s, o in numbers["strengths"].items():
    for f, c in o["checks"].items():
        if c["dots_changed_outside_the_mask"]: bad("%s %s: %d dots changed outside the mask" % (s, f, c["dots_changed_outside_the_mask"]))
        if c["dots_brighter_than_before"]: bad("%s %s: %d dots got brighter" % (s, f, c["dots_brighter_than_before"]))
        if c["black_dots_after"] > c["black_dots_before"]: bad("%s %s: black dots rose %d -> %d" % (s, f, c["black_dots_before"], c["black_dots_after"]))
        print("3. %-7s %s: changed %d of %d masked dots; outside the mask %d; brighter %d; black %d -> %d" % (
            s, f, c["dots_changed"], c["dots_in_the_mask"], c["dots_changed_outside_the_mask"], c["dots_brighter_than_before"], c["black_dots_before"], c["black_dots_after"]))
if proof.get("forest_sha256") != numbers.get("forest_sha256"): bad("the stills and the numbers were made from different forest files")
sys.exit(0 if ok else 1)
EOF
  found=0
  for d in "$@"; do
    hits=$(find "$d" \( -name '*_lm.jpg' -o -name '*_lm.png' -o -name '*_lm.npy' -o -name '*.usdz' -o -name '*.usdc' \) 2>/dev/null | wc -l | tr -d ' ')
    say "4. $d: light pictures or forest files in it: $hits"
    (( found += hits ))
  done
  (( found > 0 )) && bad "$found light pictures or forest files lie in the job's output folders"
  say "caps: a shade adds no shape and no picture; triangles and picture memory are the input's (see the forest's scene note)."
elif [[ $mode == file ]]; then
  [[ $# -ge 4 ]] || { say "use: shade_parity.zsh file <old forest file> <new forest file> <same_usd.py> [<changed picture> ...]"; exit 2; }
  old=$2; new=$3; same=$4; shift 4
  named=("$@")
  bpy=(/Applications/Blender.app/Contents/Resources/*/python/bin/python3*(N))
  tmp=$(mktemp -d)
  # 1. the same files inside, in the same order; stored the way a forest file must be; only the named ones differ
  python3 - "$old" "$new" "$tmp" "${named[@]}" <<'EOF' || fail=1
import hashlib, os, sys, zipfile
old, new, tmp, named = sys.argv[1], sys.argv[2], sys.argv[3], set(sys.argv[4:])
ok = True
def bad(m):
    global ok
    ok = False
    print("  FAIL: " + m)
A, B = zipfile.ZipFile(old), zipfile.ZipFile(new)
if A.namelist() != B.namelist(): bad("the files inside differ in name or order")
else: print("1. the same %d files inside, in the same order" % len(A.namelist()))
for i in B.infolist():
    if i.compress_type != 0: bad("%s is squeezed; a forest file stores its files plain" % i.filename)
    with open(new, "rb") as f:
        f.seek(i.header_offset + 26)
        n, e = int.from_bytes(f.read(2), "little"), int.from_bytes(f.read(2), "little")
    if (i.header_offset + 30 + n + e) % 64: bad("%s does not start on a 64-byte line" % i.filename)
differ = []
for n in A.namelist():
    a, b = A.read(n), B.read(n)
    if a != b: differ.append(n)
    for z, d in ((a, "a"), (b, "b")):
        path = os.path.join(tmp, d, n)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(z)
base = {os.path.basename(n) for n in differ}
print("2. files that differ: %s" % (", ".join(sorted(differ)) or "none"))
for n in sorted(base - named): bad("%s differs and was not named" % n)
for n in sorted(named - base): bad("%s was named and does not differ" % n)
whole = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
if not named:
    if whole(old) == whole(new): print("   nothing named: the new forest file is the old one byte for byte (sha256 %s...)" % whole(new)[:12])
    else: bad("nothing was named, yet the forest files differ")
sys.exit(0 if ok else 1)
EOF
  # 2. the changed pictures kept their size
  for f in $named; do
    hit=$(cd $tmp/a && find . -type f -name "$f" | head -1)
    [[ -n $hit ]] || { bad "$f is not in the forest file"; continue; }
    a=$(sips -g pixelWidth -g pixelHeight "$tmp/a/$hit" | awk 'NR>1{printf "%s ", $2}')
    b=$(sips -g pixelWidth -g pixelHeight "$tmp/b/$hit" | awk 'NR>1{printf "%s ", $2}')
    if [[ $a == $b ]]; then say "3. $f kept its size: $a"; else bad "$f changed size: $a -> $b"; fi
  done
  # 3. every mesh the same (same_usd.py needs the USD library: Blender's own Python, no Blender window)
  if (( ${#bpy} == 0 )); then bad "no Blender Python found for same_usd.py"
  else
    out=$(nice -n 15 $bpy[-1] "$same" $tmp/a $tmp/b 2>&1)
    print -r -- "$out" | grep -E "^(SAME|DIFF)" | sed 's/^/4. /'
    m=$(print -r -- "$out" | grep "SAME meshes byte for byte")
    [[ $m =~ ': ([0-9]+) of ([0-9]+)' ]] && [[ $match[1] == $match[2] && $match[1] != 0 ]] || bad "a mesh differs (or same_usd.py did not run)"
    print -r -- "$out" | grep -q "^DIFF mesh" && bad "a mesh differs"
    print -r -- "$out" | grep "SAME file" | grep -q "only in one: \[\]" || bad "a mesh is in one forest file only"
    print -r -- "$out" | grep "SAME pictures" | grep -q "only in one: \[\]" || bad "a picture is in one forest file only"
  fi
  say "caps: no shape and no picture added; triangles and picture sizes are the input's."
  rm -rf $tmp
elif [[ $mode == stills ]]; then
  [[ $# -ge 4 ]] || { say "use: shade_parity.zsh stills <stills drawn from the saved file> <stills with the shade in memory> <strength> [<most dots over 8 levels, as a share, default 0.001>]"; exit 2; }
  python3 - "$2" "$3" "$4" "${5:-0.001}" <<'EOF' || fail=1
import glob, os, sys
import numpy as np
from PIL import Image
saved, mem, strength, cap = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
ok, n = True, 0
for p in sorted(glob.glob(os.path.join(saved, "*-off.png"))):
    view = os.path.basename(p)[:-8]
    q = os.path.join(mem, "%s-%s.png" % (view, strength))
    if not os.path.exists(q):
        continue
    a, b = np.asarray(Image.open(p).convert("RGB")).astype(np.int16), np.asarray(Image.open(q).convert("RGB")).astype(np.int16)
    if a.shape != b.shape:
        print("  FAIL: %s: the two stills differ in size" % view); ok = False; continue
    d = np.abs(a - b).max(2)
    t = os.path.join(mem, "%s-off.png" % view)
    extra = ""
    if os.path.exists(t):
        c = np.asarray(Image.open(t).convert("RGB")).astype(np.int16)
        shade = np.abs(b - c).max(2) > 0
        extra = "; the shade itself moves %d dots by up to %d levels" % (int(shade.sum()), int(np.abs(b - c).max()))
    over = float((d > 8).mean())
    n += 1
    print("%-10s %d of %d screen dots differ (%.3f %%), by %.2f levels on average, at most %d; over 8 levels: %d (%.4f %%)%s" % (
        view, int((d > 0).sum()), d.size, 100 * float((d > 0).mean()), float(d[d > 0].mean()) if (d > 0).any() else 0.0, int(d.max()), int((d > 8).sum()), 100 * over, extra))
    if over > cap:
        print("  FAIL: %s: more than %.2f %% of the dots differ by over 8 levels" % (view, 100 * cap)); ok = False
if not n:
    print("  FAIL: no pair of stills found"); ok = False
sys.exit(0 if ok else 1)
EOF
else
  say "use: shade_parity.zsh pictures ... | file ... | stills ...  (read the top of this file)"; exit 2
fi
if (( fail )); then say "PARITY FAIL"; exit 1; fi
say "PARITY PASS"
