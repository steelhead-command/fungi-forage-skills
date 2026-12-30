#!/bin/zsh
# smoke: the cheap golden checks (no Blender, no lock, ~5 s). Run before keeping any edit to a script (SELF-IMPROVE 3).
#  1. every script compiles (python3 -m py_compile; the bpy ones are only compiled, not run);
#  2. the RNG port matches the game: labHash("hunt/spruce_moss") = 384210954 and its first draw 0.9478769088163972
#     (checked against the Swift Mulberry32 / labHash on 30 Oct 2026);
#  3. every stand of the three forest maps lays out (stand_layout.py into a temp folder): views = PLAN 6 (9 + 8 + 7 = 24);
#  4. every kit species has a table row whose tell matches Content/trees.json (species.py).
HERE=${0:A:h}
tmp=$(mktemp -d)
fail=0
for f in $HERE/*.py; do python3 -m py_compile $f 2>&1 || fail=1; done
rm -rf $HERE/__pycache__
python3 -I -c "
import sys; sys.path.insert(0, '$HERE'); import ffs_common as fc
h = fc.lab_hash('hunt/spruce_moss'); r = fc.Mulberry32(h)()
ok = h == 384210954 and abs(r - 0.9478769088163972) < 1e-15
print(('PASS' if ok else 'FAIL'), 'rng port', h, r)
sys.exit(0 if ok else 1)" || fail=1
views=0
for s in pine_ridge birch_slope spruce_moss broadleaf_pocket chanterelle_slope douglas_fir_stand alder_creek \
         silver_fir_slope snowmelt_hollow noble_fir_stand; do
  out=$(FFS_STANDS=$tmp python3 -I $HERE/stand_layout.py $s 2>&1) || { echo "FAIL layout $s"; echo $out | tail -3; fail=1; continue; }
  n=$(echo $out | grep -c '^LAYOUT view')
  views=$((views + n))
  echo "PASS layout $s: $n views, $(echo $out | grep '^PHOTOS' | cut -c8-)"
done
(( views == 24 )) && echo "PASS views $views (PLAN 6: 24)" || { echo "FAIL views $views, PLAN 6 says 24"; fail=1; }
FFS_STANDS=$tmp python3 -I $HERE/stand_layout.py silver_fir_slope --snow >/dev/null && echo "PASS snow layout" || { echo "FAIL snow layout"; fail=1; }
python3 -I $HERE/species.py | grep -v '^PASS' && fail=1 || echo "PASS species table (12 kit rows)"
# 5. zoom (Luke, 30 Oct): zoom_check passes a true 2x of a synthetic frame (whole and as 2 x 2 tiles) and fails a plain
#    upscale; pano_2x.py's substitutions still hit crisp_forest_pano.py once each.
BPY=${FFS_BPY:-/Applications/Blender.app/Contents/Resources/5.2/python/bin/python3.13}
if [[ -x $BPY ]]; then
  $BPY -I - $HERE $tmp <<'EOF' || fail=1
import sys, json, io, contextlib, numpy as np
H_, T = sys.argv[1], sys.argv[2]
sys.path.insert(0, H_); import zoom_check as zc; ctr = zc.ctr
r = np.random.RandomState(1); H, W = 200, 120
two = np.clip(np.linspace(0.2, 0.7, 2 * H)[:, None, None] * np.ones((2 * H, 2 * W, 3)) * [1, 0.9, 0.6] + 0.15 * r.rand(2 * H, 2 * W, 1), 0, 1)
one = two.reshape(H, 2, W, 2, 3).mean((1, 3))
import os; os.makedirs(T + "/tl", exist_ok=True)
ctr.write_png(T + "/one.png", one); ctr.write_png(T + "/two.png", two); ctr.write_png(T + "/up.png", ctr.resize(one, 2 * W, 2 * H))
tiles = []
for rr in range(2):
    for c in range(2):
        x0, x1, y0, y1 = W * c, W * (c + 1), H * rr, H * (rr + 1)
        ctr.write_png(T + "/tl/t%d%d.png" % (c, rr), two[y0:y1, x0:x1]); tiles.append(dict(file="t%d%d.png" % (c, rr), box=[x0, y0, x1, y1]))
json.dump(dict(size_2x=[2 * W, 2 * H], grid=[2, 2], region=[0, 0, 1, 1], tiles=tiles), open(T + "/tl/tiles.json", "w"))
with contextlib.redirect_stdout(io.StringIO()):
    a = zc.run(T + "/one.png", two=T + "/two.png", out=T + "/z1")["verdict"]["ok"]
    b = zc.run(T + "/one.png", tiles=T + "/tl", out=T + "/z2")["verdict"]["ok"]
    c = zc.run(T + "/one.png", two=T + "/up.png", out=T + "/z3")["verdict"]["sharp"]
ok = a and b and not c
print(("PASS" if ok else "FAIL"), "zoom_check: true 2x %s, tiles %s, plain upscale caught %s" % (a, b, not c))
sys.exit(0 if ok else 1)
EOF
else
  echo "WARN no Blender python at $BPY: zoom_check self-test skipped"
fi
PANO=1 PANO2X_DRY=1 python3 -I $HERE/pano_2x.py || fail=1
PANO=1 PANO2X_DRY=1 PANO2X_TILES=2 python3 -I $HERE/pano_2x.py >/dev/null || fail=1
rm -rf $tmp
(( fail )) && { echo "SMOKE FAIL"; exit 1; }
echo "SMOKE PASS"
