"""(d) CHECK: measure the EXPORTED model against the profile's sourced ranges, check the gills, compare the silhouette.

  zsh run_heavy.zsh check-<sp> check.py -- --dir Art/finds3d/<sp> [--plan plan.json] [--ref-mask ref_mask.png]
                                             [--golden App/Resources/Finds3D/m1_chanterelle.usdz]
Reads <dir>/<sp>.usdz (re-imported, so this is what the game gets), <dir>/report.json and <dir>/<sp>_height.png.
Prints PASS / WARN / FAIL / SKIP lines and writes <dir>/check.json. Exit 1 on any FAIL.

Measures (model units x the plan's cm_per_unit):
  cap diameter   mean horizontal extent of cap top + underside over 18 directions (shelf: the widest extent)
  stem length    foot to the top of the stem part;  stem width: mean extent of the stem in its 40-60 % height band
                 (with a ring: the 30-70 % band minus the ring skirt)
  proportions    stem length / cap diameter, stem width / cap diameter, against the ratios of the range midpoints and ends
  gills          crests round the underside near the rim / (pi x cap diameter) = per cm at the margin; forking = rim
                 crests / crests near the stem (> 1.3 reads as forked); attachment from the underside's slope at the stem
  silhouette     LEVEL side-view mask of the model (best of 16 turns) vs a reference photo mask (white = mushroom; the
                 photo must be a level side view, not from above), both
                 cropped to their box and fitted to 256 px: IoU
WARN = within 10 % outside a range. A range with no source is SKIP, never a pass (no invented facts).
"""
import argparse
import json
import math
import re
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import fmb_common as fc  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--dir", required=True)
ap.add_argument("--plan")
ap.add_argument("--ref-floor", type=float, default=0.0, help="share of the model height below the reference's ground line")
ap.add_argument("--ref-mask")
ap.add_argument("--golden")
ap.add_argument("--ref-skip", help="why no reference mask can be made (printed with the SKIP)")
ap.add_argument("--iou-pass", type=float, default=0.80)   # [p] tune after the chanterelle
a = ap.parse_args(argv)
D = os.path.abspath(a.dir)
rep = json.load(open(os.path.join(D, "report.json")))
SP = rep["species"]
plan = json.load(open(a.plan)) if a.plan else {}
ranges = plan.get("ranges", {})
cpu = rep.get("cm_per_unit")
results = []


def res(name, status, value=None, want=None, note=""):
    results.append(dict(check=name, status=status, value=value, want=want, note=note))
    print(f"{status:5} {name}: {value if value is not None else ''} {('want ' + str(want)) if want is not None else ''} {note}",
          flush=True)


def import_parts(path, tag):
    bpy.ops.wm.read_factory_settings(use_empty=True) if tag == "model" else None
    before = set(bpy.data.objects)
    bpy.ops.wm.usd_import(filepath=path)
    out = {}
    for o in set(bpy.data.objects) - before:
        if o.type == "MESH":
            M = np.array(o.matrix_world)
            v = np.array([tuple(x.co) for x in o.data.vertices])
            out[o.name.split("_")[-1].split(".")[0]] = (v @ M[:3, :3].T) + M[:3, 3]
    return out


P = import_parts(rep["usdz"], "model")
CLU = rep.get("cluster_main_verts")
if CLU:   # cluster model (look model_cluster): the main body's vertices come first in each part; measure it alone
    n_all = {k: len(v) for k, v in P.items()}
    P = {k: v[:CLU[k]] if k in CLU else v for k, v in P.items()}
    print(f"note cluster model: measuring the main body only ({CLU} of {n_all} vertices)", flush=True)
allv = np.concatenate(list(P.values()))
z0 = allv[:, 2].min()
for k in P:
    P[k] = P[k] - np.array([0, 0, z0])
res("parts", "PASS" if set(P) >= {"top", "under"} else "FAIL", sorted(P))
tris_total = rep["tris_total"]


def extent(v, angs=18, widest=False):
    e = []
    for t in np.linspace(0, np.pi, angs, endpoint=False):
        d = v[:, 0] * math.cos(t) + v[:, 1] * math.sin(t)
        e.append(d.max() - d.min())
    return max(e) if widest else float(np.mean(e))


cap = np.concatenate([P[k] for k in ("top", "under") if k in P])
shelf = rep["shape"] == "shelf"
cap_d = extent(cap, widest=shelf)
wall_dir = None
if shelf:
    # the open back (edges used by one face of the whole fruit body) lies on the wood: its horizontal main axis is the
    # "across" direction (sourced cap diameter), square to it is the front-to-back depth. ("widest" is unstable on a
    # half ellipse: many directions give nearly the same extent)
    cnt, pos = {}, {}
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        M4 = np.array(o.matrix_world)
        v = np.array([tuple(x.co) for x in o.data.vertices]) @ M4[:3, :3].T + M4[:3, 3] - np.array([0, 0, z0])
        key = [tuple(np.round(c, 5)) for c in v]
        for poly in o.data.polygons:
            vs = list(poly.vertices)
            for i_ in range(len(vs)):
                e_ = tuple(sorted((key[vs[i_]], key[vs[(i_ + 1) % len(vs)]])))
                cnt[e_] = cnt.get(e_, 0) + 1
    bnd = np.array([p_ for e_, n_ in cnt.items() if n_ == 1 for p_ in e_])
    if len(bnd) > 6:
        xy = bnd[:, :2] - bnd[:, :2].mean(0)
        wall_dir = np.linalg.eigh(xy.T @ xy)[1][:, -1]
        cap_d = float(np.ptp(cap[:, :2] @ wall_dir))
stemv = np.concatenate([P[k] for k in ("stem", "foot") if k in P]) if "stem" in P else None
M = {"cap_d_u": cap_d, "height_u": float(allv[:, 2].max() - z0)}
if stemv is not None:
    L = float(P["stem"][:, 2].max())
    z_ = stemv[:, 2]
    band = stemv[(z_ > 0.4 * L) & (z_ < 0.6 * L)]
    pr = rep.get("params") or {}
    if pr.get("ring"):   # a hanging ring is not stem width: widen the band to 30-70 % and leave the ring skirt out
        r_lo, r_hi = (pr["ring_h"] - pr["ring_drop"] - 0.04) * L, (pr["ring_h"] + 0.05) * L
        band = stemv[(z_ > 0.3 * L) & (z_ < 0.7 * L) & ((z_ < r_lo) | (z_ > r_hi))]
    W = extent(band) if len(band) else float("nan")
    if not len(band):   # unsubdivided models (look subsurf 0) may have no profile row in 40-60 %: the stem rows just
        # below and above mid height, their widths interpolated to 0.5 L
        lo_, hi_ = stemv[z_ < 0.5 * L], stemv[z_ > 0.5 * L]
        if len(lo_) and len(hi_):
            rl_ = lo_[lo_[:, 2] > lo_[:, 2].max() - 0.05 * L]
            rh_ = hi_[hi_[:, 2] < hi_[:, 2].min() + 0.05 * L]
            zl_, zh_ = rl_[:, 2].mean(), rh_[:, 2].mean()
            W = float(np.interp(0.5 * L, [zl_, zh_], [extent(rl_), extent(rh_)]))
    M.update(stem_len_u=L, stem_w_u=W)


def cm(u):   # 2 decimals for mushrooms; 4 significant digits below 1 mm (pin moulds: a 0.03 cm capsule)
    if cpu is None or u is None:
        return None
    v = u * cpu
    return round(v, 2) if abs(v) >= 0.1 else float("%.4g" % v)


def rng_check(key, value_cm, label):
    r = ranges.get(key)
    if value_cm is None:
        res(label, "SKIP", None, None, "no cm_per_unit (golden run: proportions only)")
        return
    if not r:
        res(label, "SKIP", value_cm, None, "no sourced range in the profile")
        return
    if not r.get("sources"):
        res(label, "SKIP", value_cm, (r.get("min"), r.get("max")), "range has no source: not checked")
        return
    lo, hi = r["min"], r["max"]
    if lo is None:   # only a sourced maximum (plan.py --cap-at-max): checked against the max, minimum MISSING
        st = "PASS" if value_cm <= hi else ("WARN" if value_cm <= hi * 1.1 else "FAIL")
        res(label, st, value_cm, (lo, hi), "cm; only a sourced maximum, minimum MISSING")
        return
    st = "PASS" if lo <= value_cm <= hi else ("WARN" if lo * 0.9 <= value_cm <= hi * 1.1 else "FAIL")
    res(label, st, value_cm, (lo, hi), "cm")


rng_check("cap_diameter_cm", cm(M["cap_d_u"]), "cap diameter")
if shelf:
    # bracket depth (front to back): extent square to the widest ("across") direction; the back sits on the wood
    if wall_dir is None:
        angs_ = np.linspace(0, np.pi, 36, endpoint=False)
        ex_ = [np.ptp(cap[:, 0] * math.cos(t) + cap[:, 1] * math.sin(t)) for t in angs_]
        wall_dir = np.array([math.cos(angs_[int(np.argmax(ex_))]), math.sin(angs_[int(np.argmax(ex_))])])
    M["depth_u"] = float(np.ptp(cap[:, :2] @ np.array([-wall_dir[1], wall_dir[0]])))
    M["thick_u"] = M["height_u"]
    rng_check("cap_depth_cm", cm(M["depth_u"]), "bracket depth (front to back)")
if stemv is not None:
    rng_check("stem_length_cm", cm(M["stem_len_u"]), "stem length")
    rng_check("stem_width_cm", cm(M["stem_w_u"]), "stem width")
    for num, den, label in (("stem_length_cm", "cap_diameter_cm", "stem length / cap"),
                            ("stem_width_cm", "cap_diameter_cm", "stem width / cap")):
        val = round((M["stem_len_u"] if num == "stem_length_cm" else M["stem_w_u"]) / M["cap_d_u"], 3)
        rn, rd = ranges.get(num), ranges.get(den)
        if rn and rd and rn.get("sources") and rd.get("sources"):
            if rn["min"] is None and rd["min"] is not None:   # numerator max only (--stem-w-at-max): upper bound only
                hi = rn["max"] / rd["min"]
                res(label, "PASS" if val <= hi else ("WARN" if val <= hi * 1.1 else "FAIL"), val, (None, round(hi, 3)),
                    "ratio; upper bound only (minimum MISSING)")
                continue
            if rd["min"] is None:   # cap max only: the ratio has a sourced lower bound only
                lo = rn["min"] / rd["max"]
                res(label, "PASS" if val >= lo else ("WARN" if val >= lo * 0.9 else "FAIL"), val, (round(lo, 3), None),
                    "ratio; lower bound only (cap minimum MISSING)")
                continue
            lo, hi = rn["min"] / rd["max"], rn["max"] / rd["min"]          # widest sourced ratio window
            st = "PASS" if lo <= val <= hi else ("WARN" if lo * 0.9 <= val <= hi * 1.1 else "FAIL")
            res(label, st, val, (round(lo, 3), round(hi, 3)), "ratio")
        else:
            res(label, "SKIP", val, None, "needs both sourced ranges")
else:
    res("stem", "SKIP", None, None, "no stem part (shelf)" if shelf else
        "no stem part (stem_len_over_cap 0: the profile's stem text says there is none)")
if stemv is not None and rep.get("swell_u"):
    # odd_form swelling on the stalk top (pin moulds: the subsporangial vesicle): measured on the exported stem, per
    # 1 % height slice (centred on the slice, so the stem bend does not count as width): widest width, and height =
    # from the first slice wider than 1.15x the stalk width up to the stem top
    sv = P["stem"]
    zb = np.linspace(0, L, 101)
    wid = []
    for z0_, z1_ in zip(zb[:-1], zb[1:]):
        s_ = sv[(sv[:, 2] >= z0_) & (sv[:, 2] < z1_)]
        wid.append(extent(s_ - np.array([s_[:, 0].mean(), s_[:, 1].mean(), 0])) if len(s_) > 6 else 0.0)
    wid = np.array(wid)
    big = np.where(wid > 1.15 * M["stem_w_u"])[0]
    M.update(swell_w_u=float(wid.max()), swell_h_u=float(L - zb[big[0]]) if len(big) else 0.0)
    rng_check("swell_width_cm", cm(M["swell_w_u"]), "swelling (vesicle) width")
    rng_check("swell_height_cm", cm(M["swell_h_u"]), "swelling (vesicle) height")

if ranges.get("body_height_cm"):   # whole fruit body height (bird's nest: S2 "9 to 15mm tall"; plan.py, quote checked)
    rng_check("body_height_cm", cm(M["height_u"]), "whole body height")
eg_ = (rep.get("params") or {}).get("eggs")
if ranges.get("egg_diameter_cm") and eg_:   # peridioles: drawing parameter from the cited egg size (plan.py)
    rng_check("egg_diameter_cm", cm(eg_[1]), "egg (peridiole) width")
# ------------------------------------------------------------------ gills (from the exported height map)
H = fc.load_png(os.path.join(D, f"{SP}_height.png"))[:, :, 0]
kind = rep["under_kind"]
inner = [fc.crest_count(H[r]) for r in rep["under_rows_inner"]]
outer = [fc.crest_count(H[r]) for r in rep["under_rows_outer"]]
if kind in ("gills", "false_gills") and outer:
    c_out = int(np.median(outer))
    c_in = int(np.median(inner)) if inner else 0
    cap_cm = cm(M["cap_d_u"])
    per_cm = round(c_out / (math.pi * cap_cm), 2) if cap_cm else None
    gr = ranges.get("gill_spacing_per_cm")
    full_ = bool(gr and "full gills" in (gr.get("derivation") or "") and c_in)
    if full_ and cap_cm:
        # the sourced spacing counts FULL gills only (grey inkcap S3 "L = c. 45-60"): count the inner rows, where the
        # lamellulae have not started; the rim count (with lamellulae) goes in the note [grey inkcap round 1]
        per_cm = round(c_in / (math.pi * cap_cm), 2)
    if per_cm is None:
        res("gills per cm at rim", "SKIP", c_out, None, "crests round the rim; no cm scale")
    elif gr and gr.get("sources"):
        st = "PASS" if gr["min"] <= per_cm <= gr["max"] else "FAIL"
        res("gills per cm at rim", st, per_cm, (gr["min"], gr["max"]),
            f"full gills (inner rows, {c_in}); {c_out} edges at the rim incl. short gills, "
            f"{(c_out - c_in) / c_in:.1f} short per full gill" if full_ else "")
    else:
        res("gills per cm at rim", "SKIP", per_cm, None, f"{c_out} crests; no sourced spacing")
    fork_ratio = round(c_out / c_in, 2) if c_in else None
    want_fork = plan.get("gills", {}).get("forking")
    if want_fork is None:
        res("gill forking", "SKIP", fork_ratio, None, "rim/stem crest ratio; forking not in the profile")
    else:
        forked = fork_ratio is not None and fork_ratio > 1.3
        res("gill forking", "PASS" if forked == bool(want_fork) else "FAIL", fork_ratio, "forked" if want_fork else "not forked")
elif kind == "pores" and cpu:
    # pore density is a model parameter (n pores per unit); at 1024 px the pores are finer than a texel, so it is
    # checked from the plan's parameter, not counted in the height map
    per_cm = round(rep["n"] / cpu, 2)
    gr = ranges.get("gill_spacing_per_cm") or ranges.get("pores_per_mm")
    if gr and gr.get("sources"):
        lo_, hi_ = (gr["min"], gr["max"]) if "gill_spacing_per_cm" in ranges else (gr["min"] * 10, gr["max"] * 10)
        res("pores per cm", "PASS" if lo_ <= per_cm <= hi_ else "FAIL", per_cm, (lo_, hi_),
            "model parameter; finer than a texel of the maps (reads as a fine grain)")
    else:
        res("pores per cm", "SKIP", per_cm, None, "no sourced pore density")
elif kind == "teeth":
    # teeth (red-juice tooth, 30 Oct 2026): spine length / thickness are drawing parameters set by plan.py from the
    # cited spine text (stills / hero spines); checked against the numbers in that text; spacing per cm is unsourced
    tm_ = (plan.get("look") or {}).get("teeth_mesh") or {}
    mt_ = re.search(r"(\d+(?:\.\d+)?)\s*(?:-|–|to)\s*(\d+(?:\.\d+)?)\s*mm long", plan.get("gills", {}).get("type", ""))
    if tm_.get("len_cm") and mt_:
        lo_, hi_ = float(mt_.group(1)) / 10, float(mt_.group(2)) / 10
        ok_ = all(lo_ - 1e-9 <= v_ <= hi_ + 1e-9 for v_ in tm_["len_cm"]) and tm_.get("dia_cm", 0) <= tm_.get("dia_max_cm", 1e9)
        res("spine length", "PASS" if ok_ else "FAIL", tm_["len_cm"], (lo_, hi_),
            f"cm, stills / hero spines (game maps: texture); base {tm_.get('dia_cm')} cm < {tm_.get('dia_max_cm')} cm")
    else:
        res("spine length", "SKIP", None, None, "no sourced spine length")
    res("teeth per cm", "SKIP", round(rep["n"] / cpu, 1) if cpu else None, None, "no sourced spacing (MISSING); drawn [p]")
else:
    res("gills", "SKIP", kind, None, "underside is not gills" + (": " + plan["gills"]["type"][:70] if plan.get("gills", {}).get("type") else ""))
# attachment: slope of the underside where it leaves the stem (degrees below horizontal, outward)
if "under" in P and stemv is not None:
    u = P["under"].copy()
    # centre on the stem top, not the origin: a bent stem carries the cap off-axis and the radius from the origin then
    # reads the underside's slope wrongly (spring fieldcap, bend 0.12: adnexed measured as decurrent 46 deg)
    top_ = P["stem"][P["stem"][:, 2] > 0.97 * float(P["stem"][:, 2].max())]
    u[:, :2] -= top_[:, :2].mean(0)
    r_ = np.hypot(u[:, 0], u[:, 1])
    # leave out the underside rows still on the stem wall (an adnexed notch rises up the stem before the gill edge
    # turns outward; counted, it read as a decurrent slope)
    ws_ = float(np.median(np.hypot(*(top_[:, :2] - top_[:, :2].mean(0)).T)))
    off_ = r_ > 1.15 * ws_
    if off_.sum() > 0.5 * len(u):
        u, r_ = u[off_], r_[off_]
    near = u[r_ < np.percentile(r_, 15)]
    far = u[(r_ > np.percentile(r_, 25)) & (r_ < np.percentile(r_, 40))]
    dz = far[:, 2].mean() - near[:, 2].mean()
    dr = np.hypot(far[:, 0], far[:, 1]).mean() - np.hypot(near[:, 0], near[:, 1]).mean()
    slope = round(math.degrees(math.atan2(dz, dr)), 1)
    gap = rep.get("gill_start_t", 0) > 0.1
    note_ = ""
    if rep["shape"] == "inkcap":
        # the gill surface hangs down inside the cap round the stem: free = the gill edges stand off the stem
        # (measured: median underside radius in the cap's middle band / stem radius at the same heights)
        zr_ = rep.get("z_rim_u")
        mid_ = u[(u[:, 2] > zr_ + 0.3 * (L - zr_)) & (u[:, 2] < zr_ + 0.8 * (L - zr_))] if zr_ else u[:0]
        sv_ = P["stem"][(P["stem"][:, 2] > zr_ + 0.3 * (L - zr_)) & (P["stem"][:, 2] < zr_ + 0.8 * (L - zr_))] if zr_ else u[:0]
        if len(mid_) and len(sv_):
            ratio_ = float(np.median(np.hypot(mid_[:, 0] - sv_[:, 0].mean(), mid_[:, 1] - sv_[:, 1].mean()))
                           / np.median(np.hypot(sv_[:, 0] - sv_[:, 0].mean(), sv_[:, 1] - sv_[:, 1].mean())))
            gap = ratio_ > 1.08
            note_ = f"gill edges at {ratio_:.2f}x the stem radius"
    seen ="free" if gap else ("decurrent" if slope > 20 else ("adnexed" if slope < -5 else "adnate"))
    want = plan.get("gills", {}).get("attachment")
    if want:
        # the profile often gives a range ("adnate or adnexed to almost free"): every attachment word it names passes
        at_ = plan.get("gills", {}).get("attachment_text") or ""
        named_ = {v_ for w_, v_ in (("subdecurrent", "subdecurrent"), ("decurrent", "decurrent"), ("free", "free"),
                                    ("adnexed", "adnexed"), ("notched", "adnexed"), ("sinuate", "adnexed"),
                                    ("adnate", "adnate")) if w_ in at_} | {want}
        if "subdecurrent" in named_:
            named_ |= {"decurrent", "adnate"}
        if "decurrent" in at_.replace("subdecurrent", ""):
            named_.discard("subdecurrent")
        ok = seen in named_
        want = " / ".join(sorted(named_))
        res("gill attachment", "PASS" if ok else "FAIL", f"{seen} (slope {slope} deg)", want, note_)
    else:
        res("gill attachment", "SKIP", f"{seen} (slope {slope} deg)", None, "attachment not in the profile")


# ------------------------------------------------------------------ silhouette IoU
def raster(xy, tris, n=256):
    lo, hi = xy.min(0), xy.max(0)
    s = (n - 4) / max(hi - lo)
    q = (xy - lo) * s + 2
    img = np.zeros((n, n), bool)
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    for t in tris:
        a_, b_, c_ = q[t[0]], q[t[1]], q[t[2]]
        x0, x1 = int(max(min(a_[0], b_[0], c_[0]), 0)), int(min(max(a_[0], b_[0], c_[0]) + 1, n))
        y0, y1 = int(max(min(a_[1], b_[1], c_[1]), 0)), int(min(max(a_[1], b_[1], c_[1]) + 1, n))
        if x1 <= x0 or y1 <= y0:
            continue
        X, Y = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]

        def e(p, q_):
            return (q_[0] - p[0]) * (Y - p[1]) - (q_[1] - p[1]) * (X - p[0])
        e0, e1, e2 = e(a_, b_), e(b_, c_), e(c_, a_)
        img[y0:y1, x0:x1] |= ((e0 >= 0) & (e1 >= 0) & (e2 >= 0)) | ((e0 <= 0) & (e1 <= 0) & (e2 <= 0))
    return img


def fit(mask, n=256):
    ys, xs = np.where(mask)
    if not len(ys):
        return np.zeros((n, n), bool)
    m = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = m.shape
    s = (n - 4) / max(h, w)
    out = np.zeros((n, n), bool)
    yi = np.clip((np.arange(n) - 2 + 0.5) / s, 0, h - 1).astype(int)
    xi = np.clip((np.arange(n) - 2 + 0.5) / s, 0, w - 1).astype(int)
    ok_y = (np.arange(n) - 2) / s < h
    ok_x = (np.arange(n) - 2) / s < w
    out[np.ix_(ok_y, ok_x)] = m[np.ix_(yi[ok_y], xi[ok_x])]
    return out


def side_mask(t):
    side = []
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        M4 = np.array(o.matrix_world)
        v = np.array([tuple(x.co) for x in o.data.vertices]) @ M4[:3, :3].T + M4[:3, 3]
        if a.ref_floor:   # --ref-floor share: geometry below this share of the height is clamped flat onto that line, so a
            # reference traced only to the moss / soil line is compared with the part above ground (red-juice tooth R5;
            # S4 "most of the stem below ground") [p]; off by default
            zl_ = z0 + a.ref_floor * M["height_u"]
            v = v.copy()
            v[:, 2] = np.maximum(v[:, 2], zl_)
        side.append((np.stack([v[:, 0] * math.cos(t) + v[:, 1] * math.sin(t), v[:, 2]], 1),
                     np.array([p.vertices[:3] for p in o.data.polygons])))
    off, tris_all = 0, []
    for xy, tri in side:
        tris_all.append(tri + off)
        off += len(xy)
    return raster(np.concatenate([s[0] for s in side]), np.concatenate(tris_all))[::-1]


# the model's own side view (level camera, turn 0), saved for Luke and the critic: white = mushroom
_m0 = side_mask(0.0)
fc.save_png(os.path.join(D, f"{SP}_side_mask.png"), _m0[::-1].astype(np.float32).ravel(), 256, 256)
if a.ref_mask:
    ref = fc.load_png(a.ref_mask)
    refm = fit(ref[::-1, :, :3].mean(-1) > 0.5)        # PNG rows bottom-up -> top-down
    best = (0, 0)
    for k in range(16):
        sil = fit(side_mask(2 * math.pi * k / 16))
        iou = (sil & refm).sum() / max((sil | refm).sum(), 1)
        best = max(best, (round(float(iou), 3), k))
    res("silhouette IoU", "PASS" if best[0] >= a.iou_pass else "FAIL", best[0], f">= {a.iou_pass}", f"turn {best[1]}/16 [p]")
else:
    res("silhouette IoU", "SKIP", None, None, a.ref_skip or "no reference mask (make one with ref_mask.py)")

# ------------------------------------------------------------------ budgets + golden
B = plan.get("budgets", {})
for key, val, lim in (("tris", tris_total, B.get("tris_max")), ("usdz_kb", rep["usdz_kb"], B.get("usdz_kb_max"))):
    if lim:
        res(f"budget {key}", "PASS" if val <= lim else "FAIL", val, f"<= {lim}")
if a.golden:
    G = import_parts(os.path.abspath(a.golden), "golden")
    diffs = []
    for k in P:
        if k in G and len(G[k]) == len(P[k]):
            diffs.append(float(np.abs((G[k] - G[k][:, 2].min() * 0) - (P[k] + np.array([0, 0, z0]))).max()))
        else:
            diffs.append(float("inf"))
    md = max(diffs) if diffs else float("inf")
    res("golden M1 match", "PASS" if md < 1e-4 else "FAIL", f"max vertex diff {md:.2e}", "< 1e-4",
        f"parts {sorted(P)} vs {sorted(G)}")

meas = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in M.items()}
meas.update({k.replace("_u", "_cm"): cm(v) for k, v in M.items() if k.endswith("_u")})
json.dump({"species": SP, "measured": meas, "results": results}, open(os.path.join(D, "check.json"), "w"), indent=1)
nfail = sum(r["status"] == "FAIL" for r in results)
print(f"CHECK {SP}: {sum(r['status'] == 'PASS' for r in results)} pass, {sum(r['status'] == 'WARN' for r in results)} warn, "
      f"{nfail} fail, {sum(r['status'] == 'SKIP' for r in results)} skip -> {D}/check.json", flush=True)
sys.exit(1 if nfail else 0)
