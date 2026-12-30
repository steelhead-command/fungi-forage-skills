#!/usr/bin/env python3
"""(a) PLAN: one species' build plan, before any modelling. Plain Python 3 (no numpy, no Blender).

  python3 plan.py <species_id> [--profile <profile.json>] [--shape <body shape>] [--photos-dir <dir>]
Default profile: Art/finds3d/<species>/profile.json (written by fungi-species-profile). Writes Art/finds3d/<species>/plan.json
and prints the plan in plain words. Exit 2 (and no plan) when a number the model needs has no source: no invented facts.

Reads the profile written by fungi-species-profile (schema 1: measurements.*.{min,max,cites}, hymenium.{type,attachment,
forking}.text, cap.shape.text, colours[].hex_range, photos[].use, photos_needed, ledger). A measurement counts only when
min and max are set AND it cites ledger ids that exist (Luke's field notes are ledger rows of kind luke_field).
Words from the profile (attachment, forking, cap shape) are matched to the shape generator's options by keyword; each
match is printed so a person can confirm it.
"""
import argparse
import datetime
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from presets import PRESETS  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
M1 = {"tris": 9216, "tex_px": [1024, 512], "usdz_kb": 519.4, "mask_kb": 255.3, "normal_kb": 846.4, "build_s": 3.3}
# Budgets from the current M1 numbers (measured 29 Oct 2026: m1_chanterelle.usdz 531,899 B, 512+3072+3584+2048 triangles,
# two 1024x512 RGBA PNGs); target = M1, hard cap 1.5x M1 [p] until the phone performance test sets them.
BUDGETS = {"tris_target": M1["tris"], "tris_max": int(M1["tris"] * 1.5), "tex_px": M1["tex_px"],
           "usdz_kb_target": M1["usdz_kb"], "usdz_kb_max": round(M1["usdz_kb"] * 1.5), "build_s_m1": M1["build_s"]}
# A suggestion only, from the game's own look shapes (Content/species.json art.shape); the profile's body_shape wins.
ART_TO_SHAPE = {"funnel": "funnel", "inkcap": "inkcap", "dome": "gilled", "flat": "gilled", "fan": "oyster_fan"}
BOLETES = {"porcini", "bay_bolete"}
SHELVES = {"noble_polypore", "northern_red_belt"}
TEETH = {"red_juice_tooth"}

ap = argparse.ArgumentParser()
ap.add_argument("species")
ap.add_argument("--profile")
ap.add_argument("--shape")
ap.add_argument("--photos-dir")
ap.add_argument("--cap-at-max", action="store_true", help="profile sources only a maximum cap size: draw it at that max")
ap.add_argument("--stem-w-at-max", action="store_true",
                help="profile sources only a maximum stem width ('up to <n> cm in diameter'): bound the stem by it")
a = ap.parse_args()
sp = a.species
OUT = os.path.join(APP, "Art", "finds3d", sp)
prof_path = a.profile or os.path.join(OUT, "profile.json")
species = {s["id"]: s for s in json.load(open(os.path.join(APP, "Content", "species.json")))}
if sp not in species:
    sys.exit(f"STOP unknown species id {sp!r} (Content/species.json)")
S = species[sp]
art = S.get("art", {})
if not os.path.exists(prof_path):
    print(f"STOP no profile at {prof_path}. Run fungi-species-profile for {sp} first: the builder never guesses sizes.")
    sys.exit(2)
P = json.load(open(prof_path))
LEDGER = {row.get("id") for row in P.get("ledger", []) if row.get("quote")}
MEAS = P.get("measurements", {})
ALIAS = {"gills_per_cm": "gill_spacing_per_cm", "vesicle_height_cm": "swell_height_cm", "vesicle_width_cm": "swell_width_cm"}
R = {}
for k, m in MEAS.items():
    cites = [c for c in (m.get("cites") or []) if c in LEDGER]
    R[ALIAS.get(k, k)] = {"min": m.get("min"), "max": m.get("max"), "typical": m.get("typical"), "sources": cites,
                          "derivation": m.get("derivation", "")}


def sourced(key):
    r = R.get(ALIAS.get(key, key))
    return r if r and r.get("sources") and r.get("min") is not None and r.get("max") is not None else None


def text(*path):
    d = P
    for p in path:
        d = d.get(p, {}) if isinstance(d, dict) else {}
    return (d.get("text") or "").lower() if isinstance(d, dict) else ""


def kw(t, table):
    for word, val in table:
        if word in t:
            return val
    return None


shape = a.shape or P.get("body_shape")
shape_note = "from the profile"
if not shape:
    shape = ("bolete" if sp in BOLETES else "shelf" if sp in SHELVES else "tooth_pored" if sp in TEETH
             else ART_TO_SHAPE.get(art.get("shape")))
    shape_note = f"suggested from the game look ({art.get('shape')}); confirm"
if not shape:
    print(f"STOP no body shape for {sp}: an odd form (made by hand, SKILL.md 'Odd forms') or set body_shape in the profile.")
    sys.exit(2)

# odd forms with no stem at all (truffles): the profile's cited stem text says so ("No stem; ..." S1), so stem 0 is a
# sourced absence, not an invented number (wine-colored pogie, 30 Oct 2026); any sourced stem range still wins
_st_cites = [c for c in ((P.get("stem", {}).get("shape", {}) or {}).get("cites") or []) if c in LEDGER]
no_stem = (shape == "odd_form" and not sourced("stem_length_cm") and bool(_st_cites)
           and bool(re.search(r"\bno (separate )?stem\b|\bstemless\b|\bsessile\b", text("stem", "shape"))))
need = ["cap_diameter_cm"] + ([] if shape == "shelf" or no_stem else ["stem_length_cm", "stem_width_cm"])
# --cap-at-max (off by default; grey inkcap 30 Oct 2026): the profile sources only a MAXIMUM cap size (Uljé: "up to c.
# 30 mm when expanded"; the minimum is MISSING). The cap is then drawn at that sourced maximum, read from a cited ledger
# quote of cap_diameter_cm ("up to [c.] <n> mm|cm", not an "<a> x <b>" pair); min stays None (check.py: max-only)
if a.cap_at_max and not sourced("cap_diameter_cm"):
    _cm = MEAS.get("cap_diameter_cm", {}) or {}
    _cc = [c for c in (_cm.get("cites") or []) if c in LEDGER]
    _mx = []
    for r_ in P.get("ledger", []):
        if r_.get("id") in _cc:
            for m_ in re.finditer(r"up to (?:c\.\s*)?(\d+(?:\.\d+)?)\s*(mm|cm)\b(?!\s*x)", r_.get("quote", "")):
                if not re.match(r"\s*x", r_["quote"][m_.end():]):
                    _mx.append((float(m_.group(1)) / (10 if m_.group(2) == "mm" else 1), r_["id"]))
    if _mx:
        _v, _id = max(_mx)
        R["cap_diameter_cm"] = {"min": None, "max": _v, "typical": None, "sources": [_id], "max_only": True,
                                "derivation": f"sourced maximum only ('up to' in {_id}); minimum MISSING; drawn at the max"}
# --stem-w-at-max (off by default; porcini 31 Oct 2026): the profile sources only a MAXIMUM stem width (S5 "up to 10cm in
# diameter at its widest point"; the minimum is MISSING). Read from a cited ledger quote of stem_width_cm or stem.shape
# ("up to <n> mm|cm in diameter|across|thick|wide"); min stays None, so check.py checks the width against the max only.
# The plan target is that max; a species' plan_overrides may draw the mid width below it (a drawing choice [p])
if a.stem_w_at_max and not sourced("stem_width_cm"):
    _sc = [c for c in ((MEAS.get("stem_width_cm", {}) or {}).get("cites") or []) +
           ((P.get("stem", {}).get("shape", {}) or {}).get("cites") or []) if c in LEDGER]
    _mx = []
    for r_ in P.get("ledger", []):
        if r_.get("id") in _sc:
            for m_ in re.finditer(r"up to (?:c\.\s*)?(\d+(?:\.\d+)?)\s*(mm|cm)\s*(?:in diameter|across|thick|wide)",
                                  r_.get("quote", "")):
                _mx.append((float(m_.group(1)) / (10 if m_.group(2) == "mm" else 1), r_["id"]))
    if _mx:
        _v, _id = max(_mx)
        R["stem_width_cm"] = {"min": None, "max": _v, "typical": None, "sources": [_id], "max_only": True,
                              "derivation": f"sourced maximum only ('up to' in {_id}); minimum MISSING"}
need_ok = lambda k: sourced(k) or (k in ("cap_diameter_cm", "stem_width_cm") and (R.get(k) or {}).get("max_only"))
missing = [k for k in need if not need_ok(k)]
if missing:
    print("STOP these ranges have no source, so nothing is modelled (no invented facts):")
    for k in missing:
        print(f"  NEED SOURCE {k}")
    print("Ask fungi-species-profile to find them, or add Luke's field note as a labelled source.")
    sys.exit(2)


def mid(k):
    r = sourced(k) or R[k]
    return r["max"] if r.get("max_only") else (r["min"] + r["max"]) / 2


cap_cm = mid("cap_diameter_cm")
params = {}
words = []
if no_stem:
    params["stem_len_over_cap"] = 0.0
    params["stem_w_over_cap"] = 0.0
    words.append(f"stem '{text('stem', 'shape')[:60]}' ({', '.join(_st_cites)}) -> no stem (a closed ball on a small foot, or a goblet when the cap text names one)")
elif shape != "shelf":
    params["stem_len_over_cap"] = round(mid("stem_length_cm") / cap_cm, 4)
    params["stem_w_over_cap"] = round(mid("stem_width_cm") / cap_cm, 4)
if sourced("cap_height_cm"):
    params["cap_h_over_cap"] = round(mid("cap_height_cm") / cap_cm, 4)


def _quoted_range(t_, unit_word, cites_of):
    """'<a>-<b> mm <unit_word>' in a cited profile text, kept only when a cited ledger quote carries the same numbers
    ('<a> to <b>mm <unit_word>' or '<a>-<b> mm ...'); returns (min cm, max cm, [ledger ids]) or None"""
    m_ = re.search(r"(\d+(?:\.\d+)?)\s*[-\u2013]\s*(\d+(?:\.\d+)?)\s*mm\s*" + unit_word, t_)
    if not m_:
        return None
    ids_ = [r_["id"] for r_ in P.get("ledger", []) if r_.get("id") in cites_of and re.search(
        m_.group(1) + r"\s*(?:-|\u2013|to)\s*" + m_.group(2) + r"\s*mm\s*" + unit_word, r_.get("quote", ""))]
    return (float(m_.group(1)) / 10, float(m_.group(2)) / 10, ids_) if ids_ else None


# bird's nests (dung-loving bird's nest, 30 Oct 2026): no stem and a goblet / nest / cup in the cited cap text -> an open
# goblet (odd_form _goblet). Its whole height from the cited "<a>-<b> mm tall" (quote checked) -> cap_h_over_cap and a
# body_height_cm range for check.py; the eggs (peridioles) from the cited "<a>-<b> mm across" after "eggs" / "peridiol"
# and a cited count in words ("four or five" -> the lower number) [p for count choice]
_cap_cites = [c for c in ((P.get("cap", {}).get("shape", {}) or {}).get("cites") or []) if c in LEDGER]
if no_stem and re.search(r"goblet|\bnest\b|\bcup\b|inverted cone", text("cap", "shape")):
    params["cup"] = 0.62
    words.append(f"cap shape '{text('cap', 'shape')[:60]}' -> open goblet (cup), no stem")
    ht_ = _quoted_range(text("cap", "shape"), "tall", _cap_cites)
    if ht_:
        R["body_height_cm"] = {"min": ht_[0], "max": ht_[1], "typical": None, "sources": ht_[2],
                               "derivation": "whole fruit body height, cap.shape text, quote checked"}
        params["cap_h_over_cap"] = round((ht_[0] + ht_[1]) / 2 / cap_cm, 4)
        words.append(f"height {ht_[0]:g}-{ht_[1]:g} cm ({', '.join(ht_[2])}) -> cap_h_over_cap {params['cap_h_over_cap']} (whole body / mouth)")
    else:
        flags.append("goblet height has no source: cap_h_over_cap is the preset's [p]")
    _et = text("cap", "shape")
    _ei = max(_et.find("egg"), _et.find("peridiol"))
    eg_ = _quoted_range(_et[_ei:], "across", _cap_cites) if _ei >= 0 else None
    NUMW = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8}
    cw_ = re.search(r"\b(two|three|four|five|six|seven|eight)(?: or (two|three|four|five|six|seven|eight))?\b[^.]*?(?:egg|peridiol)", _et)
    cq_ = cw_ and any(cw_.group(0).split(" ")[0] in (r_.get("quote", "").lower()) for r_ in P.get("ledger", []) if r_.get("id") in _cap_cites)
    if eg_:
        R["egg_diameter_cm"] = {"min": eg_[0], "max": eg_[1], "typical": None, "sources": eg_[2],
                                "derivation": "peridiole width, cap.shape text, quote checked"}
        params["_eggs_cm"] = [NUMW[cw_.group(1)] if cq_ else 0, round((eg_[0] + eg_[1]) / 2, 4)]
        words.append(f"eggs {eg_[0]:g}-{eg_[1]:g} cm ({', '.join(eg_[2])})" + (f", {cw_.group(0)[:30]} -> {NUMW[cw_.group(1)]} eggs" if cq_ else ", count MISSING"))
    else:
        flags.append("egg (peridiole) size has no source: no eggs drawn")
if shape == "odd_form":   # an optional sourced swelling on the stalk (pin moulds: the subsporangial vesicle)
    for k_, pk_ in (("swell_height_cm", "swell_h_over_cap"), ("swell_width_cm", "swell_w_over_cap")):
        if sourced(k_):
            params[pk_] = round(mid(k_) / cap_cm, 4)
            words.append(f"{k_} {sourced(k_)['min']}-{sourced(k_)['max']} cm ({', '.join(sourced(k_)['sources'])}) -> {pk_} {params[pk_]}")
cap_shape = kw(text("cap", "shape"), [("funnel", "depressed"), ("depressed", "depressed"), ("umbo", "umbonate"),
                                       ("conic", "conical"), ("bell", "campanulate"), ("campanulate", "campanulate"),
                                       ("flat", "flat"), ("plane", "flat"), ("convex", "convex"), ("hemispher", "convex")])
if shape == "inkcap":   # inkcap.py takes egg / bell through its `open` parameter; young egg-shaped caps -> ovoid
    cap_shape = kw(text("cap", "shape"), [("egg", "ovoid"), ("oval", "ovoid"), ("cylindr", "ovoid"), ("bell", "campanulate")])
if cap_shape and shape != "funnel":
    params["cap_shape"] = cap_shape
    words.append(f"cap shape '{text('cap', 'shape')[:60]}' -> {cap_shape}")
att = kw(text("hymenium", "attachment"), [("subdecurrent", "subdecurrent"), ("decurrent", "decurrent"), ("running down", "decurrent"),
                                          ("free", "free"), ("adnexed", "adnexed"), ("notched", "adnexed"), ("sinuate", "adnexed"),
                                          ("adnate", "adnate")])
ft = text("hymenium", "forking")
fork = None if not ft else (False if re.search(r"\b(not|never|un|rarely)[ -]?fork", ft) else ("fork" in ft or None))
if fork and re.search(r"\bno (source|reference)[^.]*\bmention|\b(does|do) not mention", ft):   # "No source read mentions forking" / "does not mention forking" = unknown (fir-cone mushroom, 30 Oct)
    fork = None
gills = {"type": text("hymenium", "type"), "attachment": att, "forking": fork,
         "attachment_text": text("hymenium", "attachment"), "forking_text": ft}
if att and shape in ("gilled", "inkcap", "tooth_pored", "oyster_fan"):
    params["attachment"] = "decurrent" if att == "subdecurrent" else att
if att:
    words.append(f"attachment '{gills['attachment_text'][:60]}' -> {att}")
if fork is not None:
    words.append(f"forking '{ft[:60]}' -> {'forked' if fork else 'not forked'}")
if shape == "funnel":
    params["fork"] = bool(fork)
ring_t = text("stem", "shape") + " " + text("stem", "surface")
if shape in ("gilled", "inkcap") and re.search(r"\bring\b|annulus", ring_t) and not re.search(r"\bno ring|\bno (veil|partial veil) (or|nor) ring|without a ring|exannulate|ring absent|\bno annulus", ring_t):
    params["ring"] = True
    words.append(f"ring '{ring_t.strip()[:60]}' -> thin ring (height on the stem is a drawing choice unless sourced)")
# every species of a body shape inherits its preset (presets.py: drawing / look choices [p]; profile numbers win)
preset = PRESETS.get(shape, {})
params = {**preset.get("params", {}), **params}
look = dict(preset.get("look", {}))

# shape module's cap diameter in units -> cm per unit
CAP_UNITS = {"funnel": 0.732, "gilled": 0.7, "tooth_pored": 0.7, "oyster_fan": 0.7, "inkcap": 0.4, "bolete": 0.8, "shelf": 1.0}
if shape == "odd_form":   # odd forms vary hugely (a 0.3 mm capsule on a 3 mm stalk, a 1 cm goblet): ~1 unit tall [p]
    CAP_UNITS["odd_form"] = round(1.0 / (params.get("stem_len_over_cap", 0) + params.get("cap_h_over_cap", 0.7)), 5)
    params["cap_d_units"] = CAP_UNITS["odd_form"]
cpu = cap_cm / CAP_UNITS[shape]
if "_eggs_cm" in params:   # egg size in model units, now that cm per unit is known
    n_, d_ = params.pop("_eggs_cm")
    if n_:
        params["eggs"] = [n_, round(d_ / cpu, 5), 0.5, 0.0]
flags = []
if (R.get("cap_diameter_cm") or {}).get("max_only"):
    flags.append(f"cap size: only a sourced maximum ({R['cap_diameter_cm']['max']:g} cm, {', '.join(R['cap_diameter_cm']['sources'])}); drawn at that max, minimum MISSING (--cap-at-max)")
if (R.get("stem_width_cm") or {}).get("max_only"):
    flags.append(f"stem width: only a sourced maximum ({R['stem_width_cm']['max']:g} cm, {', '.join(R['stem_width_cm']['sources'])}); "
                 "minimum MISSING; checked against the max only (--stem-w-at-max)")
gpc = sourced("gill_spacing_per_cm")
crests = None
if gpc and shape in ("funnel", "gilled", "inkcap", "oyster_fan"):
    crests = (gpc["min"] + gpc["max"]) / 2 * math.pi * cap_cm
    # |sin| doubles; gills add lamellulae; a forked funnel doubles again at the rim (golden: n 12 -> 49 rim crests)
    params["n"] = max(4, round(crests / ((4 if params.get("fork") else 2) if shape == "funnel" else 4)))
    if shape != "funnel" and "full gills" in (gpc.get("derivation") or ""):
        # the sourced spacing counts FULL gills only (grey inkcap S3 "L = c. 45-60"): full gills = 2n crests, the
        # lamellulae (look gill_tiers / lam_ends) come on top; check.py then counts the inner rows [grey inkcap round 1]
        params["n"] = max(4, round(crests / 2))
elif shape in ("funnel", "gilled", "inkcap", "oyster_fan"):
    flags.append("gill spacing has no source: shape default used [p]; the gills check will SKIP spacing")
pp = sourced("pores_per_mm")
# pored species: the profile may give the pore density as gill_spacing_per_cm with a "pores" derivation (northern red
# belt: S3 '3-5 round pores per mm' -> 30-50 per cm); n = pores per model unit
gpp = gpc if gpc and ("pore" in (gpc.get("derivation") or "").lower() or "pore" in text("hymenium", "type")) else None
if pp and shape in ("bolete", "shelf", "tooth_pored"):
    params["n"] = round((pp["min"] + pp["max"]) / 2 * 10 * cpu, 1)
elif gpp and shape in ("bolete", "shelf", "tooth_pored"):
    params["n"] = round((gpp["min"] + gpp["max"]) / 2 * cpu, 1)
    words.append(f"pores {gpp['min']}-{gpp['max']} per cm ({', '.join(gpp['sources'])}) -> n {params['n']} per unit "
                 f"(finer than a texel of the 1024 px maps at this size: reads as a fine grain, as in life)")
elif shape in ("bolete", "shelf"):
    flags.append("pore size has no source: shape default used [p]")
if shape == "tooth_pored" and ("teeth" in text("hymenium", "type") or "spine" in text("hymenium", "type")):
    # teeth (red-juice tooth, 30 Oct 2026): spine length "<a>-<b> mm long" and thickness "under / less than <c> mm" from
    # the cited hymenium text, kept only when a cited ledger quote carries the same numbers ("Spines 1 to 5mm long ...
    # less than 1mm in diameter", S3); "shortest at the margin" -> longest next to the stem. Spacing per cm stays a
    # drawing choice until sourced. Drawn as real spines in stills / hero (lights.py teeth_mesh) [p]
    ht_ = text("hymenium", "type")
    hc_ = [c for c in ((P.get("hymenium", {}).get("type", {}) or {}).get("cites") or []) if c in LEDGER]
    qt_ = " ".join(r_.get("quote", "") for r_ in P.get("ledger", []) if r_.get("id") in hc_).lower()
    ml_ = re.search(r"(\d+(?:\.\d+)?)\s*(?:-|–|to)\s*(\d+(?:\.\d+)?)\s*mm long", ht_)
    if ml_ and re.search(ml_.group(1) + r"\s*(?:-|–|to)\s*" + ml_.group(2) + r"\s*mm\s*long", qt_):
        a_, b_ = float(ml_.group(1)) / 10, float(ml_.group(2)) / 10
        short_m = bool(re.search(r"shortest\s+(?:at|near|toward)[^,;.]*margin", ht_))
        tm_ = {"len_cm": [b_, a_] if short_m else [(a_ + b_) / 2] * 2, "src": ", ".join(hc_)}
        md_ = re.search(r"(?:under|less than)\s*(\d+(?:\.\d+)?)\s*mm\s*(?:thick|in diameter)", ht_ + " " + qt_)
        if md_:
            tm_["dia_max_cm"] = float(md_.group(1)) / 10
            tm_["dia_cm"] = round(0.85 * tm_["dia_max_cm"], 3)   # base width inside the sourced bound [p]
        look["teeth_mesh"] = tm_
        words.append(f"teeth {ml_.group(0)} ({tm_['src']}) -> spines {b_ if short_m else (a_ + b_) / 2:g} cm next to "
                     f"the stem, {a_ if short_m else (a_ + b_) / 2:g} cm at the margin" +
                     (f"; base {tm_['dia_cm']:g} cm (sourced < {tm_['dia_max_cm']:g} cm)" if md_ else ""))
    else:
        flags.append("spine length has no source: teeth drawn in the texture only")
    if not gpc:
        flags.append("teeth per cm has no source: spacing is a drawing choice [p]; the teeth check SKIPs spacing")
if shape == "bolete":
    # stills / hero pore field at the sourced density (the game maps cannot hold pores this fine; SHELF lesson) [p]
    _pd = (pp["min"] + pp["max"]) / 2 * 10 if pp else ((gpp["min"] + gpp["max"]) / 2 if gpp else None)
    if _pd:
        look["under_pore_bump"] = [round(_pd, 1), 1.0, 0.0015, 0.3]
    # overhanging sterile margin: "<a>-<b> mm overhanging" in the cited cap-margin text (bay bolete S1 "margin with a
    # tiny (1-2 mm) overhanging sterile portion"), kept only when a cited ledger quote carries the same numbers
    _mt = re.search(r"(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*mm\)?\s*overhang", text("cap", "margin"))
    _mc = (P.get("cap", {}).get("margin", {}) or {}).get("cites") or []
    _mq = [r_["id"] for r_ in P.get("ledger", []) if _mt and r_.get("id") in _mc and
           re.search(_mt.group(1) + r"\s*[-–]\s*" + _mt.group(2) + r"\s*mm", r_.get("quote", ""))]
    if _mq:
        params["over"] = round((float(_mt.group(1)) + float(_mt.group(2))) / 2 / 10 / cap_cm, 4)
        words.append(f"margin '{_mt.group(0)}' ({', '.join(_mq)}) -> sterile overhang {params['over']} x cap")
    else:
        flags.append("no sourced overhanging margin: shape default used [p]")
    flags.append("tube depth, cap flesh thickness and how the tubes meet the stem have no number in the profile: "
                 "drawing choices [p]")
if shape == "shelf":
    # front-to-back depth: a sourced measurement if the profile has one, else the "<a>-<b> cm deep" words of the cap
    # shape text, kept only when a cited ledger quote carries the same numbers (S1 "7-24 cm across and 6-17 cm deep")
    dep = sourced("cap_depth_cm")
    if not dep:
        mt = re.search(r"(\d+(?:\.\d+)?)\s*[-\u2013]\s*(\d+(?:\.\d+)?)\s*cm deep", text("cap", "shape"))
        cs_ = (P.get("cap", {}).get("shape", {}) or {}).get("cites") or []
        qs_ = [r_ for r_ in P.get("ledger", []) if r_.get("id") in cs_ and mt and
               re.search(mt.group(1) + r"\s*[-\u2013]\s*" + mt.group(2) + r"\s*cm deep", r_.get("quote", ""))]
        if mt and qs_:
            dep = {"min": float(mt.group(1)), "max": float(mt.group(2)), "typical": None,
                   "sources": [r_["id"] for r_ in qs_], "derivation": "cap.shape text, quote checked"}
            R["cap_depth_cm"] = dep
    if dep:
        params["depth_over_cap"] = round((dep["min"] + dep["max"]) / 2 / cap_cm, 4)
        words.append(f"depth {dep['min']:g}-{dep['max']:g} cm ({', '.join(dep['sources'])}) -> depth_over_cap "
                     f"{params['depth_over_cap']} (front to back / across, range middles)")
    else:
        flags.append("bracket depth has no source: half-disc outline (depth = width / 2) [p]")
    flags.append("bracket thickness at the wood and rim thickness have no number in the profile: drawing choices [p]")

photos = P.get("photos", [])
usable = [p for p in photos if p.get("use") == "texture" and p.get("file")]
if a.photos_dir and os.path.isdir(a.photos_dir):
    usable += [{"file": os.path.join(a.photos_dir, f), "licence": "Luke", "use": "texture", "shows": "?"}
               for f in sorted(os.listdir(a.photos_dir)) if f.lower().endswith((".jpg", ".jpeg", ".png", ".heic"))]
photos_needed = [f"{p.get('shot')} ({p.get('why', '')})" for p in P.get("photos_needed", []) if p.get("shot")]

tint = art.get("tint", "#999999")


def darker(h, k=0.88):
    h = h.lstrip("#")
    return "#" + "".join("%02X" % round(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))


HX = {c.get("part"): [h for h in c.get("hex_range", []) if isinstance(h, str) and h.startswith("#")]
      for c in P.get("colours", []) if c.get("cites") and c.get("hex_range")}


def lum(h):
    return sum(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))


def pick(part, fallback):
    hs = sorted(HX.get(part) or [], key=lum, reverse=True)
    return (hs[0], hs[-1] if len(hs) > 1 else darker(hs[0])) if hs else (fallback, darker(fallback))


top, top_d = pick("cap", tint)
if look.get("top_zones") == "by_lum":
    # shelf: the cap's sampled hexes as concentric zones, lightest at the rim -> darkest at the wood (S2-type words:
    # pale marginal zone, orange to red toward the margin, dark toward the attachment); [] = no zones
    look["top_zones"] = sorted(HX.get("cap") or [], key=lum, reverse=True)
    if look["top_zones"]:
        words.append("cap zones rim -> wood: " + " ".join(look["top_zones"]))
und, und_d = pick("hymenium", art.get("gill", tint))
_st = art.get("stem") if str(art.get("stem", "")).startswith("#") else tint
stm, stm_d = pick("stem", _st)
colours = {"top": top, "top_dark": top_d, "under": und, "under_dark": und_d, "stem": stm, "stem_dark": stm_d,
           "foot": stm, "foot_dark": stm_d}
colour_src = ("profile hex ranges (lightest = base, darkest = dark tone): " + ", ".join(sorted(HX)) if HX else
              "game look tint (Content/species.json art); dark tones x0.88 [p]; art.source: " + str(art.get("source", ""))[:200])
plan = {"species": sp, "name": S["name"], "latin": S.get("latinName"), "date": datetime.date.today().isoformat(),
        "shape": shape, "shape_note": shape_note, "params": params, "seed": sum(map(ord, sp)), "cm_per_unit": round(cpu, 4),
        "target_cm": {"cap_d": cap_cm, **({"stem_len": mid("stem_length_cm"), "stem_w": mid("stem_width_cm")} if shape != "shelf" and not no_stem else {})},
        "ranges": R, "gills": gills, "colours": colours, "look": look,
        "colour_source": colour_src,
        "texture": {"source": "photo" if usable else "procedural", "photos": usable, "patch_cm": 2.0,
                    "note": "run photo_maps.zsh on one usable photo, then set maps_dir" if usable else "procedural until photos come"},
        "photos_needed": photos_needed, "budgets": BUDGETS, "flags": flags, "out_dir": OUT,
        "profile_words": words, "gaps": P.get("gaps", [])}
# per-species drawing choices kept across re-plans (LESSONS: plan.py used to drop them): <sp>/plan_overrides.json may set
# only params / look / texture (never ranges, colours or targets: those come from the profile)
ov_path = os.path.join(OUT, "plan_overrides.json")
if os.path.exists(ov_path):
    ov = json.load(open(ov_path))
    bad = set(ov) - {"params", "look", "texture", "note"}
    if bad:
        sys.exit(f"STOP plan_overrides.json may only set params / look / texture, not {sorted(bad)}")
    tm_src_ = plan["look"].get("teeth_mesh")
    for k_ in ("params", "look", "texture"):
        plan[k_] = {**plan[k_], **ov.get(k_, {})}
    if tm_src_ and isinstance(plan["look"].get("teeth_mesh"), dict):   # override sets drawing keys only: sourced spine
        plan["look"]["teeth_mesh"] = {**plan["look"]["teeth_mesh"], **tm_src_}   # length / thickness always win
    # look.colour_pick {colour key: hex}: use another of the profile's own sampled hexes for a part (e.g. a shade-cast
    # grey gill sample replaced by the lit stem sample when the source word for both is "whitish"); the hex must be in
    # some profile hex_range, so nothing is invented. Off by default [p]
    allhex = {h.upper() for hs in HX.values() for h in hs}
    for k_, h_ in (plan["look"].get("colour_pick") or {}).items():
        if k_ not in colours or h_.upper() not in allhex:
            sys.exit(f"STOP colour_pick {k_} {h_}: key unknown or hex not in the profile's hex ranges")
        plan["colours"][k_] = h_.upper()
        plan["colour_source"] += f"; {k_} picked {h_.upper()} (profile hex, look.colour_pick)"
    # look.colour_munsell {colour key: "10YR 6/3"}: a part's hex from a Munsell notation that a cited profile quote
    # carries (grey inkcap S1 "grey-brown (Mu. 10 YR 6/3) at centre"). sRGB values are approximate: Munsell renotation
    # xyY (Ill. C), chroma 3 interpolated between 2 and 4, matrix to sRGB, no chromatic adaptation; add a row only with
    # the same method. Off by default [p]
    MUNSELL = {"10YR 6/3": "#A4927D", "10YR 7/3": "#BFAD96"}
    quotes_ = " ".join(re.sub(r"\s+", "", r_.get("quote", "")) for r_ in P.get("ledger", []))
    for k_, m_ in (plan["look"].get("colour_munsell") or {}).items():
        mk_ = m_.replace(" ", "")
        if k_ not in colours or m_ not in MUNSELL or mk_ not in quotes_:
            sys.exit(f"STOP colour_munsell {k_} {m_}: key unknown, notation not in the table, or not in a profile quote")
        plan["colours"][k_] = MUNSELL[m_]
        plan["colour_source"] += f"; {k_} {MUNSELL[m_]} = Munsell {m_} from a profile quote (approx. sRGB, look.colour_munsell)"
    print(f"  overrides merged from plan_overrides.json: {', '.join(k_ for k_ in ov if k_ != 'note')}")
os.makedirs(OUT, exist_ok=True)
json.dump(plan, open(os.path.join(OUT, "plan.json"), "w"), indent=1)
print(f"PLAN {S['name']} ({sp}) -> {OUT}/plan.json")
print(f"  body shape {shape} ({shape_note}); cap {cap_cm:.3g} cm" +
      (f", stem {mid('stem_length_cm'):.3g} x {mid('stem_width_cm'):.3g} cm" if shape != "shelf" and not no_stem else
       (", no stem" if no_stem else "")))
print(f"  texture: {plan['texture']['source']} ({len(usable)} usable photos); budgets: <= {BUDGETS['tris_max']} triangles, "
      f"{BUDGETS['tex_px'][0]}x{BUDGETS['tex_px'][1]} maps, <= {BUDGETS['usdz_kb_max']} KB model")
for w in words:
    print("  CONFIRM", w)
for f in flags:
    print("  FLAG", f)
for p in photos_needed:
    print("  PHOTO NEEDED", p)
